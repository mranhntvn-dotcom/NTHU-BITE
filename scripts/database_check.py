"""Read-only smoke check of the existing local SQLite database."""
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', type=Path, default=ROOT / 'backend/data/bite.db')
    path = parser.parse_args().database.resolve()
    if not path.is_file():
        print("BLOCKED: initialize SQLite explicitly before checking it.")
        return 2
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            db.execute("PRAGMA foreign_keys=ON")
            assert db.execute("SELECT version_num FROM alembic_version").fetchall() == [("0018",)]
            assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert db.execute("PRAGMA foreign_key_check").fetchall() == []
            counts = {
                table: db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                for table in ("users", "auth_sessions", "canteens", "dishes", "posts",
                              "together_sessions", "memories", "streak_events")
            }
    except (OSError, sqlite3.Error, AssertionError) as error:
        print("FAILED: SQLite schema/integrity check: " + type(error).__name__)
        return 1
    print("PASS: persisted SQLite revision 0018, integrity and foreign keys; row counts:", counts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
