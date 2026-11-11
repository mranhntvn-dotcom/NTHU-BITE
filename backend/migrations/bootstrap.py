"""Explicit, dependency-free bootstrap for the shared Alembic v0001 DDL.

Only initializes an empty SQLite database. It never upgrades existing arbitrary
schemas or deletes data. Future revisions use Alembic after dependencies exist.
"""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

from migrations.schema_v1 import UPGRADE

VERSION = "0001"
TABLES = {"users", "auth_sessions", "canteens", "dishes", "alembic_version"}


def bootstrap(path: Path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=10)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        tables = {
            row[0] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        }
        if tables:
            if tables == TABLES:
                revisions = db.execute("SELECT version_num FROM alembic_version").fetchall()
                if revisions == [(VERSION,)]:
                    return False
            raise ValueError("Existing database is not an empty or known v0001 database; unchanged")
        for statement in UPGRADE:
            db.execute(statement)
        db.execute(
            "CREATE TABLE alembic_version "
            "(version_num VARCHAR(32) NOT NULL PRIMARY KEY)"
        )
        db.execute("INSERT INTO alembic_version VALUES (?)", (VERSION,))
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=Path("data/bite.db"))
    args = parser.parse_args()
    try:
        created = bootstrap(args.database)
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.exit(1, f"Database initialization refused: {error}\n")
    message = "Initialized SQLite revision 0001." if created else "Revision 0001 exists; unchanged."
    print(message)


if __name__ == "__main__":
    main()
