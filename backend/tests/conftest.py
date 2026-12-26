import os
import tempfile
from pathlib import Path

# The database address must be set before the application is imported.
_folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["DATABASE_URL"] = f"sqlite:///{(Path(_folder.name) / 'test.db').as_posix()}"

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.database import Base, engine  # noqa: E402
from app.core.security import login_throttle  # noqa: E402
from app.main import app  # noqa: E402
from tests.helpers import PASSWORD  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def migrated_database():
    """Build the schema with the real migrations, as in normal use."""
    command.upgrade(Config(Path(__file__).parents[1] / "alembic.ini"), "head")
    yield
    engine.dispose()


@pytest.fixture(autouse=True)
def clean_state(migrated_database):
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
    login_throttle.reset()


@pytest.fixture
def anonymous():
    return TestClient(app)


@pytest.fixture
def client():
    """A signed-in player."""
    client = TestClient(app)
    response = client.post("/api/auth/setup", json={"name": "Test Player", "password": PASSWORD})
    assert response.status_code == 201
    return client
