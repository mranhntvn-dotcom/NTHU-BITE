import importlib.util
import sqlite3
from contextlib import closing
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text


def test_launcher_migration_backup_preserves_original_database(db_engine, tmp_path):
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with db_engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, "0004")
        connection.execute(
            text("INSERT INTO users VALUES ('one','one@example.com','Student','opaque','',123)")
        )
        connection.execute(
            text("INSERT INTO posts VALUES ('post','one','Original','media',NULL,NULL,123)")
        )
    source = Path(__file__).resolve().parents[2] / "scripts/migrate_local.py"
    spec = importlib.util.spec_from_file_location("bite_local_migration", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    path = Path(db_engine.url.database)
    backup = module.migrate_database(path, tmp_path / "backups")
    assert backup.is_file()
    with closing(sqlite3.connect(backup)) as db:
        assert db.execute("SELECT version_num FROM alembic_version").fetchone() == ("0004",)
        assert len(db.execute("SELECT * FROM posts").fetchone()) == 7
    with db_engine.connect() as connection:
        assert connection.scalar(text("SELECT visibility FROM posts")) == "private"
    assert module.migrate_database(path, tmp_path / "backups") is None
    assert len(list((tmp_path / "backups").glob("*.db"))) == 1


def test_v4_posts_and_pair_history_preserved_and_default_private(db_engine):
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with db_engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, "0004")
        for person in ("one", "two"):
            connection.execute(
                text("INSERT INTO users VALUES (:id,:email,'Student','opaque','',123)"),
                {"id": person, "email": person + "@example.com"},
            )
        connection.execute(
            text("INSERT INTO posts VALUES ('post','one','Old moment','key',NULL,NULL,123)")
        )
        connection.execute(text("INSERT INTO avatars VALUES ('one','version','avatar-key')"))
        tables = (
            "users",
            "auth_sessions",
            "canteens",
            "dishes",
            "avatars",
            "together_sessions",
            "memories",
            "streaks",
            "streak_events",
        )
        before = {
            table: connection.execute(text(f"SELECT * FROM {table}")).fetchall() for table in tables
        }
        post = connection.execute(text("SELECT * FROM posts")).fetchone()
        command.upgrade(config, "head")
        for table, rows in before.items():
            assert connection.execute(text(f"SELECT * FROM {table}")).fetchall() == rows
        assert connection.execute(text("SELECT * FROM posts")).fetchone() == (
            *post,
            "private",
            "legacy",
            None,
        )
        assert connection.execute(text("PRAGMA foreign_key_check")).fetchall() == []
        assert connection.scalar(text("SELECT COUNT(*) FROM friendships")) == 0
