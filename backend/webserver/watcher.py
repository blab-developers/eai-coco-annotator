from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer
from watchdog.observers.polling import PollingObserver

from config import Config
from database import ImageModel
from .util.thumbnails import generate_thumbnail

import re


def is_ignored(path):
    """Whether `path` lies inside one of Config.IGNORE_DIRECTORIES."""
    return any(part in Config.IGNORE_DIRECTORIES for part in path.split("/"))


class ImageFolderHandler(FileSystemEventHandler):

    PREFIX = "[File Watcher]"

    def __init__(self, pattern=None):
        self.pattern = pattern or ImageModel.PATTERN

    def on_any_event(self, event):

        # watchdog also reports files being opened and closed, which change nothing here
        if event.event_type not in ("created", "modified", "moved", "deleted"):
            return

        path = event.dest_path if event.event_type == "moved" else event.src_path

        if is_ignored(path):
            return

        if event.is_directory:
            # Listen to directory events as some file systems don't generate
            # per-file `deleted` events when moving/deleting directories
            if event.event_type == 'deleted':
                self._log(f'Deleting images from database {path}')
                ImageModel.objects(path=re.compile('^' + re.escape(path))).delete()
            return

        if (
            # check if its a hidden file
            bool(re.search(r'\/\..*?\/', path))
            or not path.lower().endswith(self.pattern)
        ):
            return
        
        self._log(f'File {path} for {event.event_type}')
        
        image = ImageModel.objects(path=event.src_path).first()

        if image is None and event.event_type != 'deleted':
            self._log(f'Adding new file to database: {path}')
            image = ImageModel.create_from_path(path).save()
            generate_thumbnail(image)

        elif event.event_type == 'moved':
            self._log(f'Moving image from {event.src_path} to {path}')
            image.update(path=path)
            generate_thumbnail(image)

        elif event.event_type == 'deleted':
            self._log(f'Deleting image from database {path}')
            ImageModel.objects(path=path).delete()

    def _log(self, message):
        print(f'{self.PREFIX} {message}', flush=True)


def run_watcher():
    observer = PollingObserver() if Config.FILE_WATCHER_POLLING else Observer()
    observer.schedule(ImageFolderHandler(), Config.DATASET_DIRECTORY, recursive=True)
    observer.start()
