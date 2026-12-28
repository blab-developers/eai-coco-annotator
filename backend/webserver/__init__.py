import sys
import workers

from config import Config
from database import (
    connect_mongo,
    ImageModel,
    create_from_json
)

from flask import Flask
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix

from celery import Celery

from .watcher import run_watcher
from .api import blueprint as api
from .util import query_util, thumbnails
from .authentication import login_manager
from .sockets import client_manager, socketio

import threading
import requests
import logging
import time
import os


def create_app():
    """Build the Flask app. Nothing here connects to MongoDB or starts a thread; `initialize` does that."""

    flask = Flask(__name__,
                  static_url_path='',
                  static_folder='../dist')

    flask.config.from_object(Config)

    CORS(flask)

    flask.register_blueprint(api)

    login_manager.init_app(flask)
    # The development client is proxied, so in development its origin is not this server's
    socketio.init_app(flask, client_manager=client_manager(), async_mode='threading',
                      cors_allowed_origins='*' if Config.DEBUG else None)
    flask.wsgi_app = ProxyFix(flask.wsgi_app, x_for=1, x_proto=1, x_host=1)

    return flask


def initialize():
    """Start the services that need MongoDB and the dataset directory: run once per worker, after the app is built."""

    connect_mongo('webserver')

    if Config.FILE_WATCHER:
        run_watcher()

    # Remove all poeple who were annotating when
    # the server shutdown
    ImageModel.objects.update(annotating=[])
    thumbnails.generate_thumbnails()

    if Config.INITIALIZE_FROM_FILE:
        create_from_json(Config.INITIALIZE_FROM_FILE)


app = create_app()

logger = logging.getLogger('gunicorn.error')
app.logger.handlers = logger.handlers
app.logger.setLevel(logger.level)


@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def index(path):
    
    if app.debug:
        return requests.get('http://frontend:8080/{}'.format(path)).text

    return app.send_static_file('index.html')
