from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer
from watchdog.observers.polling import PollingObserver

from config import Config
from database import ImageModel
from .util.thumbnails import generate_thumbnail

from pathlib import Path

import logging
import re
import threading
import time

logger = logging.getLogger('gunicorn.error')


def is_ignored(path):
    """Whether `path` lies inside one of Config.IGNORE_DIRECTORIES."""
    return any(part in Config.IGNORE_DIRECTORIES for part in path.split("/"))


class ImageFolderHandler(FileSystemEventHandler):
    """Keeps the image records in step with the files.

    A new or changed file may still be being written, so it is read only once its size and modification time have
    stayed the same for Config.FILE_SETTLE_SECONDS. A thread of its own waits for that, until `stop`.
    """

    PREFIX = "[File Watcher]"

    def __init__(self, pattern=None):
        self.pattern = pattern or ImageModel.PATTERN
        # path -> (file signature, when it was first seen), for the files that have not settled yet
        self._arriving = {}
        # Events and settled files are handled one at a time, so a deletion cannot fall between a read and its save
        self._lock = threading.Lock()
        self._stopped = threading.Event()
        self._settler = threading.Thread(target=self._settle, daemon=True)
        self._settler.start()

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
            if event.event_type == 'deleted' and not Path(path).is_dir():
                self._log(f'Deleting images from database {path}')
                # The separator keeps "foo" from matching "foobar/" and "foo.png"
                ImageModel.objects(path__startswith=f'{Path(path)}/').delete()
            return

        if (
            # check if its a hidden file
            bool(re.search(r'\/\..*?\/', path))
            or not path.lower().endswith(self.pattern)
        ):
            return

        self._log(f'File {path} for {event.event_type}')

        # An event tells that something happened; the file system tells what is there now. A polling observer reports
        # a file replaced by a rename as deleted or moved, so a record is only removed or moved away from a path
        # that has no file any more.
        if event.event_type == 'deleted' and not Path(path).exists():
            self._arriving.pop(path, None)
            self._log(f'Deleting image from database {path}')
            ImageModel.objects(path=path).delete()
            return

        if event.event_type == 'moved' and not Path(event.src_path).exists():
            self._arriving.pop(event.src_path, None)
            moved = ImageModel.objects(path=event.src_path).first()
            if moved is not None:
                self._log(f'Moving image from {event.src_path} to {path}')
                moved.update(path=path)
                generate_thumbnail(moved)

        self._arriving.setdefault(path, (None, time.monotonic()))

    def dispatch(self, event):
        """Log a failed event and carry on: an exception that leaves here ends the observer's thread for good."""
        try:
            with self._lock:
                super().dispatch(event)
        except Exception:
            logger.exception(f'{self.PREFIX} Could not handle {event}')

    def stop(self):
        self._stopped.set()
        self._settler.join()

    def _settle(self):
        while not self._stopped.wait(Config.FILE_SETTLE_SECONDS / 5):
            for path in list(self._arriving):
                with self._lock:
                    try:
                        self._register_if_settled(path)
                    except Exception:
                        # A later write brings it back
                        self._arriving.pop(path, None)
                        logger.exception(f'{self.PREFIX} Could not handle {path}')

    def _register_if_settled(self, path):
        if path not in self._arriving:
            return

        seen, since = self._arriving[path]
        signature = ImageModel.file_signature(path)

        if signature is None:
            del self._arriving[path]
        elif signature != seen:
            self._arriving[path] = (signature, time.monotonic())
        elif time.monotonic() - since >= Config.FILE_SETTLE_SECONDS:
            del self._arriving[path]
            image, created = ImageModel.register(path)
            if created:
                self._log(f'Added new file to database: {path}')
            if created or image.reread_file():
                generate_thumbnail(image)

    def _log(self, message):
        print(f'{self.PREFIX} {message}', flush=True)


def run_watcher():
    """Watch the dataset directory. Returns the observer and its handler, each with a `stop`."""
    observer = PollingObserver() if Config.FILE_WATCHER_POLLING else Observer()
    handler = ImageFolderHandler()
    observer.schedule(handler, Config.DATASET_DIRECTORY, recursive=True)
    observer.start()
    return observer, handler
