import importlib.util
import sqlite3
from contextlib import closing
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core.database import build_engine


def test_launcher_migration_backup_preserves_original_database(tmp_path):
    db_engine = build_engine(f"sqlite:///{(tmp_path / 'legacy.db').as_posix()}")
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with db_engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "0004")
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


def test_v4_posts_and_pair_history_preserved_and_default_private(tmp_path):
    db_engine = build_engine(f"sqlite:///{(tmp_path / 'legacy.db').as_posix()}")
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    with db_engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "0004")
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
            fields = (
                "id,email,display_name,password_hash,bio,created_at" if table == "users" else "*"
            )
            assert connection.execute(text(f"SELECT {fields} FROM {table}")).fetchall() == rows
        assert connection.execute(text("SELECT * FROM posts")).fetchone() == (
            *post,
            "private",
            "legacy",
            None,
            None,  # verdict (0019)
            None,  # photo_source (0019)
        )
        assert connection.execute(text("PRAGMA foreign_key_check")).fetchall() == []
        assert connection.scalar(text("SELECT COUNT(*) FROM friendships")) == 0


def test_v7_relationship_mapping_preserves_pending_blocks_and_streak(tmp_path):
    engine = build_engine(f"sqlite:///{(tmp_path / 'accounts-upgrade.db').as_posix()}")
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    try:
        with engine.begin() as connection:
            config.attributes["connection"] = connection
            command.upgrade(config, "0007")
            for identifier in ("a", "b", "c", "d"):
                connection.execute(
                    text("INSERT INTO users VALUES (:id,:id,'Student','opaque','',123)"),
                    {"id": identifier},
                )
            connection.execute(
                text("INSERT INTO friendships VALUES ('a:b','a','b','a','accepted',10)")
            )
            connection.execute(
                text("INSERT INTO friendships VALUES ('a:c','a','c','c','pending',11)")
            )
            connection.execute(
                text("INSERT INTO friendships VALUES ('b:d','b','d','b','accepted',12)")
            )
            connection.execute(text("INSERT INTO blocks VALUES ('b','d')"))
            connection.execute(text("INSERT INTO follows VALUES ('a','d')"))
            connection.execute(text("INSERT INTO streaks VALUES ('a:b',7,123456)"))
            before = connection.execute(
                text("SELECT * FROM friendships ORDER BY pair_key")
            ).fetchall()
            command.upgrade(config, "head")
            assert (
                connection.execute(text("SELECT * FROM friendships ORDER BY pair_key")).fetchall()
                == before
            )
            assert connection.execute(text("SELECT * FROM streaks")).fetchall() == [
                ("a:b", 7, 123456)
            ]
            assert connection.execute(text("SELECT * FROM blocks")).fetchall() == [("b", "d")]
            assert set(
                connection.execute(text("SELECT owner_id,target_id,status FROM follows")).fetchall()
            ) == {
                ("a", "b", "active"),
                ("b", "a", "active"),
                ("c", "a", "pending"),
                ("a", "d", "active"),
            }
            assert connection.execute(text("PRAGMA foreign_key_check")).fetchall() == []
    finally:
        engine.dispose()
