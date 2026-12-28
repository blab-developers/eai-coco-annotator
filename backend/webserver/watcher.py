from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer
from watchdog.observers.polling import PollingObserver

from config import Config
from database import ImageModel
from .util.thumbnails import generate_thumbnail

import logging
import re

logger = logging.getLogger('gunicorn.error')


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

        if event.event_type == 'deleted':
            self._log(f'Deleting image from database {path}')
            ImageModel.objects(path=path).delete()
            return

        # A move from a path without a record (an upload's partial file, say) is a new file
        moved = ImageModel.objects(path=event.src_path).first() if event.event_type == 'moved' else None
        if moved is not None:
            self._log(f'Moving image from {event.src_path} to {path}')
            moved.update(path=path)
            generate_thumbnail(moved)
            return

        image, created = ImageModel.register(path)
        if created:
            self._log(f'Added new file to database: {path}')
            generate_thumbnail(image)

    def dispatch(self, event):
        """Log a failed event and carry on: an exception that leaves here ends the observer's thread for good."""
        try:
            super().dispatch(event)
        except Exception:
            logger.exception(f'{self.PREFIX} Could not handle {event}')

    def _log(self, message):
        print(f'{self.PREFIX} {message}', flush=True)


def run_watcher():
    observer = PollingObserver() if Config.FILE_WATCHER_POLLING else Observer()
    observer.schedule(ImageFolderHandler(), Config.DATASET_DIRECTORY, recursive=True)
    observer.start()
    return observer
