"""Explicit SQLite upgrade with a private backup and preservation verification.

Called by run-local.ps1 only after its occupied-port check, from backend's cwd.
Does not stop processes, create accounts, delete data or downgrade a working DB.
"""
import sqlite3
import uuid
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from alembic import command
from alembic.config import Config

ROOT = Path(__file__).resolve().parents[1]


def quoted(name):
    return '"' + name.replace('"', '""') + '"'


def migrate_database(path, backup_directory):
    path = Path(path).resolve()
    config = Config(str(ROOT / "backend/alembic.ini"))
    config.set_main_option("script_location", str(ROOT / "backend/migrations"))
    config.set_main_option("sqlalchemy.url", "sqlite:///" + path.as_posix())
    baseline = {}
    backup = None
    if path.is_file():
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source:
            revision = source.execute("SELECT version_num FROM alembic_version").fetchone()
            if revision not in {(f"{i:04d}",) for i in range(1, 18)}:
                raise ValueError("Unknown database revision; inspect before migrating")
            if source.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("Database integrity failed; inspect before migrating")
            if source.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Database foreign keys failed; inspect before migrating")
            if revision == ("0017",):
                return None
            tables = [row[0] for row in source.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' AND name != 'alembic_version'"
            )]
            for table in tables:
                cursor = source.execute(f"SELECT * FROM {quoted(table)}")
                baseline[table] = ([column[0] for column in cursor.description],
                                   Counter(cursor.fetchall()))
            directory = Path(backup_directory).resolve()
            directory.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
            backup = directory / f"bite-before-0017-{stamp}-{uuid.uuid4().hex[:8]}.db"
            with closing(sqlite3.connect(backup)) as target:
                source.backup(target)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
    command.upgrade(config, "head")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("SELECT version_num FROM alembic_version").fetchone() != ("0017",):
            raise RuntimeError("Migration revision verification failed; keep backup and inspect")
        for table, (columns, rows) in baseline.items():
            fields = ",".join(quoted(column) for column in columns)
            current = Counter(db.execute(f"SELECT {fields} FROM {quoted(table)}").fetchall())
            if rows - current:
                raise RuntimeError("Row preservation failed; keep backup and inspect")
        if db.execute("PRAGMA foreign_key_check").fetchall():
            raise RuntimeError("Post-migration foreign key check failed; inspect backup")
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise RuntimeError("Post-migration integrity check failed; inspect backup")
    return backup


def main():
    import sys

    from sqlalchemy.engine import make_url

    sys.path.insert(0, str(ROOT / "backend"))
    from app.core.config import settings

    url = make_url(settings.database_url)
    if url.get_backend_name() != "sqlite" or not url.database or url.database == ":memory:":
        raise ValueError("Local migration requires a file-backed SQLite database")
    db_path = Path(url.database)
    if not db_path.is_absolute():
        db_path = ROOT / "backend" / db_path
    backup = migrate_database(db_path, ROOT / ".local/backups")
    print("SQLite 0017 ready; existing rows preserved.")
    if backup:
        print("Private pre-upgrade backup:", backup)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
