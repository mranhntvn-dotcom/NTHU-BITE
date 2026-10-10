from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from app.core.database import Base, build_engine
from app.main import verify_schema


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
            command.downgrade(config, "base")
            assert set(inspect(connection).get_table_names()) == {"alembic_version"}
    finally:
        engine.dispose()


def test_startup_rejects_unmigrated_db(tmp_path):
    engine = build_engine(f"sqlite:///{(tmp_path / 'empty.db').as_posix()}")
    try:
        with pytest.raises(RuntimeError, match="not migrated"):
            verify_schema(engine)
    finally:
        engine.dispose()
