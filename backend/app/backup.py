"""Back up and restore the SQLite database.

    python -m app.backup create
    python -m app.backup restore ..\\data\\backups\\valencia-20261226-180000.db

Stop the server before restoring.
"""

import argparse
import sqlite3
import sys
from contextlib import closing
from datetime import datetime
from pathlib import Path

from app.core.config import DATA_DIR
from app.core.database import sqlite_path

BACKUP_DIR = DATA_DIR / "backups"


def _copy(source: Path, target: Path) -> None:
    with closing(sqlite3.connect(source)) as src, closing(sqlite3.connect(target)) as dst:
        src.backup(dst)


def _check(path: Path) -> None:
    try:
        with closing(sqlite3.connect(path)) as db:
            intact = db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master")}
    except sqlite3.DatabaseError:
        intact, tables = False, set()
    if not intact or not {"accounts", "players", "alembic_version"} <= tables:
        raise ValueError(f"{path} is not a valid ValencIA database")


def create_backup(database: Path, folder: Path = BACKUP_DIR) -> Path:
    if not database.is_file():
        raise ValueError(f"Database not found: {database}")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"valencia-{datetime.now():%Y%m%d-%H%M%S-%f}.db"
    _copy(database, target)
    _check(target)
    return target


def restore_backup(backup: Path, database: Path, folder: Path = BACKUP_DIR) -> Path | None:
    """Replace the database. Returns the safety copy of the replaced one, if any."""
    if not backup.is_file():
        raise ValueError(f"Backup not found: {backup}")
    _check(backup)
    safety_copy = create_backup(database, folder) if database.is_file() else None
    database.parent.mkdir(parents=True, exist_ok=True)
    _copy(backup, database)
    return safety_copy


def main() -> None:
    parser = argparse.ArgumentParser(description="Back up or restore the database")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("create")
    commands.add_parser("restore").add_argument("file", type=Path)
    args = parser.parse_args()

    database = sqlite_path()
    if database is None:
        sys.exit("This script supports SQLite only")
    try:
        if args.command == "create":
            print(f"Backup saved: {create_backup(database)}")
        else:
            safety_copy = restore_backup(args.file, database)
            print(f"Restored from {args.file}")
            if safety_copy:
                print(f"The previous database was kept as {safety_copy}")
    except ValueError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
