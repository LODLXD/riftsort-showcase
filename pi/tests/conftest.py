import os
import time

import pytest
from fastapi.testclient import TestClient

# Same as in production: German time zone, so bugs around day boundaries show up
os.environ["TZ"] = "Europe/Berlin"
time.tzset()

from riftsort.app import create_app  # noqa: E402
from riftsort.db import Database  # noqa: E402


@pytest.fixture
def db():
    # Always close: Python 3.13 reports open connections as ResourceWarning
    d = Database(":memory:")
    yield d
    d.close()


@pytest.fixture
def client(db):
    # raise_server_exceptions=False: tests see the 500 response like a browser does
    with TestClient(create_app(db), raise_server_exceptions=False) as c:
        yield c
