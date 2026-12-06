import io
import json
import os

from PIL import Image

from config import Config
from database import DatasetModel, ImageModel
from webserver.api import images as images_api


class TestImage:

    def test_get_empty(self, client):
        response = client.get("/api/image/")
        data = json.loads(response.data)

        assert isinstance(data, dict)
        assert data['total'] == 0

    def test_post_no_data(self, client):
        response = client.post("/api/image/")
        assert response.status_code == 400

    def test_post_images(self, client, tmp_path, monkeypatch):
        """An uploaded image is written to its dataset's folder and queued for a thumbnail, which the watcher may not do."""
        queued = []
        monkeypatch.setattr(Config, "DATASET_DIRECTORY", str(tmp_path) + "/")
        monkeypatch.setattr(images_api, "generate_thumbnail", queued.append)

        dataset = DatasetModel(name="upload-test").save()
        picture = io.BytesIO()
        Image.new("RGB", (8, 6)).save(picture, "PNG")
        picture.seek(0)

        try:
            response = client.post("/api/image/", data={"dataset_id": dataset.id, "image": (picture, "upload.png")},
                                   content_type="multipart/form-data")
            assert response.status_code == 200
            image = ImageModel.objects.get(id=json.loads(response.data))
            assert image.path == dataset.directory + "upload.png"
            assert os.path.isfile(image.path)
            assert [queued_image.id for queued_image in queued] == [image.id]
        finally:
            ImageModel.objects(dataset_id=dataset.id).delete()
            dataset.delete()

    def test_post_images_invalid(self, client):
        pass


class TestImageId:
    def test_get_invalid_id(self, client):
        response = client.get("/api/image/1000")
        assert response.status_code == 400

    def test_delete_invalid_id(self, client):
        response = client.delete("/api/image/1000")
        assert response.status_code == 400


class TestImageCoco:
    def test_get_invalid_id(self, client):
        response = client.get("/api/image/1000/coco")
        assert response.status_code == 400



