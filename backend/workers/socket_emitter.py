from flask_socketio import SocketIO

from config import Config


def create_socket():
    """An emit-only connection to the web server's socket clients, through the broker."""
    return SocketIO(message_queue=Config.CELERY_BROKER_URL, async_mode='threading')
