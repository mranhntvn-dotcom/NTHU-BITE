"""Upgrade synthetic saved accounts and Club consent without rewriting their data."""

import importlib.util
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core.database import build_engine

BACKEND = Path(__file__).resolve().parents[1]
LEGACY_TABLES = (
    "users",
    "auth_sessions",
    "canteens",
    "dishes",
    "posts",
    "conversations",
    "conversation_members",
    "chat_messages",
    "matching_discovery",
)


def migration_config(database):
    config = Config(str(BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND / "migrations"))
    config.set_main_option("sqlalchemy.url", "sqlite:///" + database.as_posix())
    return config


def snapshot(database, tables, columns=None):
    """Rows per table; with `columns`, only those columns, so additive migrations still compare."""
    with closing(sqlite3.connect(database)) as db:
        result = {}
        for table in tables:
            names = (columns or {}).get(table) or tuple(
                row[1] for row in db.execute(f'PRAGMA table_info("{table}")')
            )
            selected = ", ".join(f'"{name}"' for name in names)
            rows = db.execute(f'SELECT {selected} FROM "{table}" ORDER BY rowid').fetchall()
            result[table] = (tuple(names), rows)
        return result


def same_columns(before):
    return {table: names for table, (names, _) in before.items()}


def seed_saved_database(database, revision):
    config = migration_config(database)
    command.upgrade(config, revision)
    engine = build_engine("sqlite:///" + database.as_posix())
    try:
        with engine.begin() as db:
            for user_id in ("owner", "guest"):
                db.execute(
                    text(
                        "INSERT INTO users(id,email,display_name,password_hash,bio,created_at) "
                        "VALUES (:id,:id,'Synthetic user','opaque-hash','Original biography',123)"
                    ),
                    {"id": user_id},
                )
            db.execute(text("INSERT INTO auth_sessions VALUES ('opaque-token','owner',9999999999)"))
            db.execute(
                text(
                    "INSERT INTO canteens VALUES (7,'Synthetic canteen','Fixture area','',"
                    "'Synthetic provenance',1)"
                )
            )
            db.execute(
                text(
                    "INSERT INTO dishes VALUES (9,7,'Synthetic noodles','',70,'vegan','[]',1,"
                    "'Original source',1)"
                )
            )
            db.execute(
                text(
                    "INSERT INTO posts(id,owner_id,caption,media_key,dish_id,canteen_id,created_at,"
                    "visibility,purpose) VALUES ('saved-post','owner','Original caption',"
                    "'original-private-photo.jpg',9,7,123,'private','blog')"
                )
            )
            db.execute(
                text(
                    "INSERT INTO conversations(id,kind,name,owner_id,status,created_at) "
                    "VALUES ('saved-chat','group','Original table','owner','active',123)"
                )
            )
            for user_id in ("owner", "guest"):
                db.execute(
                    text(
                        "INSERT INTO conversation_members(conversation_id,user_id,role,joined_at,"
                        "last_read_id) VALUES ('saved-chat',:id,'member',123,0)"
                    ),
                    {"id": user_id},
                )
            db.execute(
                text(
                    "INSERT INTO chat_messages(conversation_id,sender_id,client_key,kind,text,"
                    "created_at) "
                    "VALUES ('saved-chat','owner','original-message','text','Original message',123)"
                )
            )
            db.execute(text("INSERT INTO matching_discovery VALUES ('owner',0,'{}',123)"))
            if revision == "0013":
                meal = {
                    "dish_id": 9,
                    "dish_name": "Historical noodle name",
                    "canteen_id": 7,
                    "canteen_name": "Historical canteen name",
                    "price_twd": 65,
                    "calories_kcal": None,
                    "protein_g": None,
                    "carbs_g": None,
                    "fat_g": None,
                    "nutrition_source": None,
                }
                db.execute(
                    text(
                        "INSERT INTO club_meal_logs(id,user_id,client_key,dish_id,meal_date,"
                        "actual_spend_twd,snapshot,created_at,deleted) VALUES "
                        "('saved-meal','owner','saved-retry',9,'2026-11-07',NULL,:snapshot,123,0)"
                    ),
                    {"snapshot": json.dumps(meal)},
                )
                db.execute(
                    text("INSERT INTO club_preferences VALUES ('owner','Synthetic faculty',1)")
                )
                db.execute(text("INSERT INTO club_preferences VALUES ('guest',NULL,0)"))
    finally:
        engine.dispose()
    tables = LEGACY_TABLES + (("club_meal_logs", "club_preferences") if revision == "0013" else ())
    return tables, snapshot(database, tables)


def verify_upgraded_database(database, tables, before, revision="0017"):
    assert snapshot(database, tables, same_columns(before)) == before
    with closing(sqlite3.connect(database)) as db:
        assert db.execute("SELECT version_num FROM alembic_version").fetchone() == (revision,)
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
        # Existing chat/history must not silently turn into a joinable meal party.
        assert db.execute("SELECT COUNT(*) FROM meal_parties").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM party_attendance").fetchone() == (0,)
        if "club_preferences" not in tables:
            assert db.execute("SELECT COUNT(*) FROM club_preferences").fetchone() == (0,)
            assert db.execute("SELECT COUNT(*) FROM club_meal_logs").fetchone() == (0,)
        db.execute("PRAGMA foreign_keys=ON")
        with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
            db.execute("INSERT INTO party_attendance VALUES ('missing-party','owner',123)")


@pytest.mark.parametrize("revision", ["0012", "0013"])
def test_club_upgrade_preserves_saved_content_snapshots_and_ranking_consent(tmp_path, revision):
    database = tmp_path / (revision + "-upgrade.db")
    tables, before = seed_saved_database(database, revision)
    command.upgrade(migration_config(database), "0017")
    verify_upgraded_database(database, tables, before)


@pytest.mark.parametrize("revision", ["0012", "0013"])
def test_local_upgrade_helper_backs_up_preserves_and_does_not_repeat_migration(tmp_path, revision):
    database = tmp_path / (revision + "-helper.db")
    tables, before = seed_saved_database(database, revision)
    source = BACKEND.parent / "scripts" / "migrate_local.py"
    spec = importlib.util.spec_from_file_location("club_migrate_local_fixture", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    backups = tmp_path / "private-backups"
    backup = module.migrate_database(database, backups)
    assert backup is not None and backup.parent == backups and backup.is_file()
    assert snapshot(backup, tables) == before
    with closing(sqlite3.connect(backup)) as db:
        assert db.execute("SELECT version_num FROM alembic_version").fetchone() == (revision,)
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    verify_upgraded_database(database, tables, before, revision="0019")
    upgraded = snapshot(database, tables)
    assert module.migrate_database(database, backups) is None
    assert snapshot(database, tables) == upgraded
    assert list(backups.iterdir()) == [backup]
