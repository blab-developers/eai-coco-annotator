import os

from settings_values import get_bool, read_secret


def get_tag():
    """The release tag the image was built from.

    The image build records it in COCO_ANNOTATOR_TAG (a build argument turned into an environment variable). Nothing
    runs `git describe` here: the image's .git is a submodule gitfile that points outside the image.
    """
    return os.getenv("COCO_ANNOTATOR_TAG", "unknown")


class Config:

    NAME = os.getenv("NAME", "COCO Annotator")
    VERSION = get_tag()

    ### File Watcher
    FILE_WATCHER = True
    # inotify sends no events for files created on a bind mount from a Windows or macOS host (Podman or Docker Desktop):
    # there the watcher must poll the directory tree instead. Polling is slower, so it is an explicit choice.
    FILE_WATCHER_POLLING = get_bool("FILE_WATCHER_POLLING", False)
    # Directory names the file watcher and the dataset scan skip (".thumbnail" is ImageModel.THUMBNAIL_DIRECTORY)
    IGNORE_DIRECTORIES = [".thumbnail", "_settings"]

    # Flask/Gunicorn
    #
    #   LOG_LEVEL - The granularity of log output
    #
    #       A string of "debug", "info", "warning", "error", "critical"
    #
    #   WORKER_CONNECTIONS - limits the maximum number of simultaneous
    #       clients that a single process can handle.
    #
    #       A positive integer generally set to around 1000.
    #
    #   WORKER_TIMEOUT - If a worker does not notify the master process
    #       in this number of seconds it is killed and a new worker is
    #       spawned to replace it.
    #
    SWAGGER_UI_JSONEDITOR = True
    DEBUG = get_bool("DEBUG", False)
    PRELOAD = False

    MAX_CONTENT_LENGTH = os.getenv("MAX_CONTENT_LENGTH", 1 * 1024 * 1024 * 1024)  # 1GB
    MONGODB_HOST = os.getenv("MONGODB_HOST", "mongodb://database/flask")
    SECRET_KEY = read_secret("SECRET_KEY")

    LOG_LEVEL = 'debug'
    WORKER_CONNECTIONS = 1000

    TESTING = get_bool("TESTING", False)

    ### Workers
    CELERY_BROKER_URL = read_secret("CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "mongodb://database/flask")

    ### Dataset Options
    DATASET_DIRECTORY = os.getenv("DATASET_DIRECTORY", "/datasets/")
    INITIALIZE_FROM_FILE = os.getenv("INITIALIZE_FROM_FILE")

    ### User Options
    LOGIN_DISABLED = get_bool("LOGIN_DISABLED", False)
    ALLOW_REGISTRATION = get_bool('ALLOW_REGISTRATION', True)

    ### Models
    MASK_RCNN_FILE = os.getenv("MASK_RCNN_FILE", "")
    MASK_RCNN_CLASSES = os.getenv("MASK_RCNN_CLASSES", "BG")

    DEXTR_FILE = os.getenv("DEXTR_FILE", "/models/dextr_pascal-sbd.h5")


__all__ = ["Config"]
