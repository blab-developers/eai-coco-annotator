import os
from pathlib import Path
from uuid import uuid4

import numpy as np

from PIL import Image, ImageFile
from mongoengine import *
from mongoengine.errors import NotUniqueError

from .events import Event, SessionEvent
from .datasets import DatasetModel
from .annotations import AnnotationModel
from .categories import CategoryModel


ImageFile.LOAD_TRUNCATED_IMAGES = True


class ImageModel(DynamicDocument):

    COCO_PROPERTIES = ["id", "width", "height", "file_name", "path", "license",\
                       "flickr_url", "coco_url", "date_captured", "dataset_id"]

    # -- Contants
    THUMBNAIL_DIRECTORY = '.thumbnail'
    PATTERN = (".gif", ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".GIF", ".PNG", ".JPG", ".JPEG", ".BMP", ".TIF", ".TIFF")

    # Set maximum thumbnail size (h x w) to use on dataset page
    MAX_THUMBNAIL_DIM = (1024, 1024)

    # -- Private
    _dataset = None

    # -- Database
    id = SequenceField(primary_key=True)
    dataset_id = IntField(required=True)
    category_ids = ListField(default=[])

    # Absolute path to image file
    path = StringField(required=True, unique=True)
    width = IntField(required=True)
    height = IntField(required=True)
    file_name = StringField()
    # The file_signature of the file when width and height were read from it
    file_size = IntField()
    file_mtime_ns = IntField()

    # True if the image is annotated
    annotated = BooleanField(default=False)
    # Poeple currently annotation the image
    annotating = ListField(default=[])
    num_annotations = IntField(default=0)
    
    thumbnail_url = StringField()
    image_url = StringField()
    coco_url = StringField()
    date_captured = DateTimeField()

    metadata = DictField()
    license = IntField()

    deleted = BooleanField(default=False)
    deleted_date = DateTimeField()

    milliseconds = IntField(default=0)
    events = EmbeddedDocumentListField(Event)
    regenerate_thumbnail = BooleanField(default=False)

    @classmethod
    def register(cls, path, dataset_id=None):
        """The record of the file at `path`, created if there is none. Returns (image, created).

        An upload, the file watcher and a dataset scan can all see one new file at once. The unique index on `path`
        lets exactly one of them create the record; the others get that record.
        """
        existing = cls.objects(path=path).first()
        if existing is not None:
            return existing, False

        try:
            return cls.create_from_path(path, dataset_id).save(), True
        except NotUniqueError:
            return cls.objects.get(path=path), False

    @staticmethod
    def file_signature(path):
        """(size, modification time) of the file at `path`, or None if there is none. A write changes it."""
        try:
            status = Path(path).stat()
        except FileNotFoundError:
            return None
        return status.st_size, status.st_mtime_ns

    def reread_file(self):
        """Take in a file that was written to since it was last read. Returns whether it was."""
        signature = self.file_signature(self.path)
        if signature == (self.file_size, self.file_mtime_ns):
            return False

        with Image.open(self.path) as picture:
            width, height = picture.size
        changes = {"width": width, "height": height, "file_size": signature[0], "file_mtime_ns": signature[1],
                   "regenerate_thumbnail": True}
        self.update(**changes)
        for name, value in changes.items():
            setattr(self, name, value)
        return True

    @classmethod
    def create_from_path(cls, path, dataset_id=None):

        # Before reading, so that a write during the read is noticed later
        signature = cls.file_signature(path)
        pil_image = Image.open(path)

        image = cls()
        image.file_size, image.file_mtime_ns = signature
        image.file_name = os.path.basename(path)
        image.path = path
        image.width = pil_image.size[0]
        image.height = pil_image.size[1]
        image.regenerate_thumbnail = True

        if dataset_id is not None:
            image.dataset_id = dataset_id
        else:
            # Get dataset name from path
            folders = path.split('/')
            i = folders.index("datasets")
            dataset_name = folders[i+1]

            dataset = DatasetModel.objects(name=dataset_name).first()
            if dataset is not None:
                image.dataset_id = dataset.id

        pil_image.close()

        return image

    def delete(self, *args, **kwargs):
        self.thumbnail_delete()
        AnnotationModel.objects(image_id=self.id).delete()
        return super(ImageModel, self).delete(*args, **kwargs)

    def thumbnail(self):
        """
        Generates the thumbnail if it is missing or flagged as out of date
        """
        thumbnail_path = self.thumbnail_path()

        if not self.regenerate_thumbnail and thumbnail_path.is_file():
            return None

        # Clear the flag before reading the annotations, so a change made while this draws flags it again
        self.update(regenerate_thumbnail=False)
        self.regenerate_thumbnail = False

        # The web server and a worker may draw the same thumbnail at once: write a private file, then rename it, so
        # that no reader ever sees half a picture
        partial = thumbnail_path.with_name(f".{uuid4().hex}.part")
        try:
            pil_image = self.generate_thumbnail()
            pil_image = pil_image.convert("RGB")

            # Resize image to fit in MAX_THUMBNAIL_DIM envelope as necessary
            pil_image.thumbnail((self.MAX_THUMBNAIL_DIM[1], self.MAX_THUMBNAIL_DIM[0]))

            # Save as a jpeg to improve loading time
            # (note file extension will not match but allows for backwards compatibility)
            pil_image.save(partial, "JPEG", quality=80, optimize=True, progressive=True)
            partial.replace(thumbnail_path)
        except BaseException:
            self.update(regenerate_thumbnail=True)
            raise
        finally:
            partial.unlink(missing_ok=True)

        self.update(is_modified=False)
        return pil_image

    def open_thumbnail(self):
        """
        Return the thumbnail, drawing it now if a worker has not done so yet
        """
        self.thumbnail()
        return Image.open(self.thumbnail_path())

    def thumbnail_path(self):
        image_path = Path(self.path)
        directory = image_path.parent / self.THUMBNAIL_DIRECTORY
        directory.mkdir(parents=True, exist_ok=True)
        return directory / image_path.name

    def thumbnail_delete(self):
        self.thumbnail_path().unlink(missing_ok=True)

    def generate_thumbnail(self):
        """The picture with every annotation drawn in its category's colour."""
        with Image.open(self.path) as picture:
            canvas = np.array(picture.convert("RGB"))

        for annotation in AnnotationModel.objects(image_id=self.id, deleted=False).all():
            category = CategoryModel.objects(id=annotation.category_id).first()
            # An annotation outlives a category that was deleted for good
            if category is not None and not annotation.is_empty():
                annotation.draw(canvas, category.color, category.name)

        return Image.fromarray(canvas)

    def flag_thumbnail(self, flag=True):
        """
        Toggles values to regenerate thumbnail on next thumbnail request
        """
        if self.regenerate_thumbnail != flag:
            self.update(regenerate_thumbnail=flag)

    def copy_annotations(self, annotations):
        """
        Creates a copy of the annotations for this image
        :param annotations: QuerySet of annotation models
        :return: number of annotations
        """
        annotations = annotations.filter(
            width=self.width, height=self.height).exclude('events')

        for annotation in annotations:
            if annotation.area > 0 or len(annotation.keypoints) > 0:
                clone = annotation.clone()

                clone.dataset_id = self.dataset_id
                clone.image_id = self.id

                clone.save(copy=True)

        return annotations.count()

    @property
    def dataset(self):
        if self._dataset is None:
            self._dataset = DatasetModel.objects(id=self.dataset_id).first()
        return self._dataset

    def can_delete(self, user):
        return user.can_delete(self.dataset)
    
    def can_download(self, user):
        return user.can_download(self.dataset)
    
    # TODO: Fix why using the functions throws an error
    def permissions(self, user):
        return {
            'delete': True,
            'download': True
        }
    
    def add_event(self, e):
        u = {
            'push__events': e,
        }
        if isinstance(e, SessionEvent):
            u['inc__milliseconds'] = e.milliseconds

        self.update(**u)


__all__ = ["ImageModel"]
