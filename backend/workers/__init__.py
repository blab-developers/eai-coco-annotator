from celery import Celery
from celery.signals import worker_process_init
from config import Config
from database import connect_mongo

celery = Celery(
    Config.NAME,
    backend=Config.CELERY_RESULT_BACKEND,
    broker=Config.CELERY_BROKER_URL
)
celery.autodiscover_tasks(['workers.tasks'])


@worker_process_init.connect
def connect_worker_database(**kwargs):
    """Connect to MongoDB inside each celery worker process, never at import.

    Importing this package (the webserver does, to queue tasks) must not open a connection: pymongo's monitor threads
    would then outlive the import, and under eventlet one of them runs a hub whose thread crashes the interpreter's
    shutdown. The webserver connects in `webserver.initialize`.
    """
    connect_mongo('Celery_Worker')


if __name__ == '__main__':
    celery.start()
