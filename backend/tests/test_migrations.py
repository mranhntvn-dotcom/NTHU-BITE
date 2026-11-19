import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from app.core.database import Base, build_engine
from app.main import verify_schema
from app.modules.food.import_catalog import import_catalog


def test_alembic_upgrade_downgrade_disposable_db(tmp_path):
    engine = build_engine(f"sqlite:///{(tmp_path / 'migration.db').as_posix()}")
    try:
        config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
        with engine.begin() as connection:
            config.attributes["connection"] = connection
            command.upgrade(config, "head")
            assert {"users", "auth_sessions", "canteens", "dishes"} <= set(
                inspect(connection).get_table_names()
            )
            for name, table in Base.metadata.tables.items():
                assert {c.name for c in table.columns} == {
                    c["name"] for c in inspect(connection).get_columns(name)
                }
        verify_schema(engine)
        with engine.begin() as connection:
            config.attributes["connection"] = connection
            with pytest.raises(RuntimeError, match="Forward-only"):
                command.downgrade(config, "base")
            assert "meal_attendance" in inspect(connection).get_table_names()
            assert (
                connection.scalar(
                    __import__("sqlalchemy").text("SELECT version_num FROM alembic_version")
                )
                == "0019"
            )
    finally:
        engine.dispose()


def test_startup_rejects_unmigrated_db(tmp_path):
    engine = build_engine(f"sqlite:///{(tmp_path / 'empty.db').as_posix()}")
    try:
        with pytest.raises(RuntimeError, match="not migrated"):
            verify_schema(engine)
    finally:
        engine.dispose()


def test_fresh_migration_supports_demo_import_without_overwriting_existing_data(tmp_path):
    backend = Path(__file__).resolve().parents[1]
    database = tmp_path / "new-clone.db"
    config = Config(str(backend / "alembic.ini"))
    config.set_main_option("script_location", str(backend / "migrations"))
    config.set_main_option("sqlalchemy.url", f"sqlite:///{database.as_posix()}")
    command.upgrade(config, "head")
    catalog = json.loads((backend.parent / "docs/data/demo-catalog.json").read_text())
    expected = (len(catalog["canteens"]), len(catalog["dishes"]))
    assert import_catalog(database, catalog) == expected
    with pytest.raises(sqlite3.IntegrityError):
        import_catalog(database, catalog)
    with closing(sqlite3.connect(database)) as connection:
        assert connection.execute("SELECT count(*) FROM canteens").fetchone()[0] == expected[0]
        assert connection.execute("SELECT count(*) FROM dishes").fetchone()[0] == expected[1]
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
