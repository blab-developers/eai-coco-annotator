# gunicorn's eventlet worker patches the standard library completely before the app is imported; the tests do the same
# (webserver patches all but threads, and pymongo's monitor threads then fail on the select module without `poll`)
import eventlet
eventlet.monkey_patch()

import pytest

from database import connect_mongo
from webserver import app


@pytest.fixture
def client():
    connect_mongo('webserver')
    test_client = app.test_client()
    return test_client
