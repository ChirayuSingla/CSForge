import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Set the location before importing the application. Tests never touch personal data.
TEST_ROOT = tempfile.TemporaryDirectory(prefix="csforge-tests-")
os.environ["CSFORGE_DATABASE_URL"] = "sqlite:///" + str(Path(TEST_ROOT.name) / "tests.db")
os.environ["CSFORGE_AI_ENABLED"] = "false"

from backend.app.database.session import Base, engine  # noqa: E402
from backend.app.main import app  # noqa: E402

HEADERS = {"X-CSForge-Client": "local-workspace"}


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_database():
    yield
    engine.dispose()
    TEST_ROOT.cleanup()


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    with engine.begin() as connection:
        connection.exec_driver_sql("DROP TABLE IF EXISTS alembic_version")
    with TestClient(app, headers=HEADERS) as connection:
        yield connection
