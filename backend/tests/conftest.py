import pytest

from database import connect_mongo
from webserver import app


@pytest.fixture
def client():
    connect_mongo('webserver')
    test_client = app.test_client()
    return test_client
