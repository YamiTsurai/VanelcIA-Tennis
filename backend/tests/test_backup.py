import pytest

from app.backup import create_backup, restore_backup
from app.core.database import sqlite_path
from tests.helpers import add, training

DATABASE = sqlite_path()


def test_backup_can_be_restored(client, tmp_path):
    kept = add(client, "training", training())
    backup = create_backup(DATABASE, tmp_path)
    client.delete(f"/api/training/{kept['id']}")
    later = add(client, "training", training(started_at="2026-03-05T10:00"))

    safety_copy = restore_backup(backup, DATABASE, tmp_path)

    assert client.get("/api/training").json() == [kept]
    # The replaced data is still available.
    restore_backup(safety_copy, DATABASE, tmp_path)
    assert client.get("/api/training").json() == [later]


def test_invalid_backup_does_not_touch_the_database(client, tmp_path):
    saved = add(client, "training", training())
    broken = tmp_path / "broken.db"
    broken.write_bytes(b"this is not a database" * 100)
    empty = tmp_path / "empty.db"
    empty.touch()

    for path in (broken, empty, tmp_path / "missing.db"):
        with pytest.raises(ValueError):
            restore_backup(path, DATABASE, tmp_path)

    assert client.get("/api/training").json() == [saved]
