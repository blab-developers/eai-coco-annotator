
from config import Config


bind = '0.0.0.0:5000'
backlog = 2048

workers = 1
worker_class = 'eventlet'
worker_connections = Config.WORKER_CONNECTIONS
timeout = 30
keepalive = 2

reload = Config.DEBUG
preload = Config.PRELOAD

errorlog = '-'
loglevel = Config.LOG_LEVEL
accesslog = None

def post_worker_init(worker):
    # The app is built at import without touching MongoDB or the file system; each worker starts its services here.
    from webserver import initialize
    initialize()
