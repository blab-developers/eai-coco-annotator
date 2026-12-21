import eventlet

eventlet.monkey_patch()

import tempfile
from pathlib import Path

import pytest

import settings_values

# The app reads its secrets from files when it is imported, so the directory exists before `webserver` is imported.
_SECRETS = tempfile.TemporaryDirectory()
(Path(_SECRETS.name) / "secret_key").write_text("test-secret-key\n")
(Path(_SECRETS.name) / "celery_broker_url").write_text("amqp://user:test@messageq:5672//\n")
settings_values.SECRETS_DIRECTORY = Path(_SECRETS.name)

from database import connect_mongo
from webserver import app


@pytest.fixture
def client():
    connect_mongo('webserver')
    test_client = app.test_client()
    return test_client
