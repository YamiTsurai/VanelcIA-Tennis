"""Database engine and sessions."""

from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import DATABASE_URL


class Base(DeclarativeBase):
    pass


def sqlite_path() -> Path | None:
    """Return the database file path, or None when the engine is not SQLite."""
    url = make_url(DATABASE_URL)
    if url.get_backend_name() != "sqlite" or not url.database:
        return None
    return Path(url.database)


_path = sqlite_path()
if _path is not None:
    _path.parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


if _path is not None:

    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(connection, _record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def get_db():
    with SessionLocal() as db:
        yield db
