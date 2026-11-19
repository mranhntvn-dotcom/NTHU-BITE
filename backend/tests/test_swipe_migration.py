"""A saved automatic match must never become dating consent during upgrade."""

import json
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core.database import build_engine


def test_0011_upgrade_preserves_legacy_match_messages_and_photo_references(tmp_path):
    engine = build_engine(f"sqlite:///{(tmp_path / 'swipe-upgrade.db').as_posix()}")
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    try:
        with engine.begin() as db:
            config.attributes["connection"] = db
            command.upgrade(config, "0011")
            for identifier in ("a", "b"):
                db.execute(
                    text(
                        "INSERT INTO users (id,email,display_name,password_hash,bio,created_at) "
                        "VALUES (:id,:id,'Synthetic','opaque','Original bio',123)"
                    ),
                    {"id": identifier},
                )
                db.execute(
                    text(
                        "INSERT INTO matching_profiles "
                        "(user_id,age,gender,preferred_gender,min_age,max_age,bio,photo_key,"
                        "preferences,updated_at) VALUES "
                        "(:id,22,'woman','any',18,100,'Original card',:photo,:prefs,123)"
                    ),
                    {
                        "id": identifier,
                        "photo": f"original-{identifier}.jpg",
                        "prefs": json.dumps({"tags": ["noodles"]}),
                    },
                )
            db.execute(
                text(
                    "INSERT INTO conversations (id,kind,name,pair_key,owner_id,status,created_at) "
                    "VALUES ('legacy','direct','','a:b','a','active',123)"
                )
            )
            for identifier in ("a", "b"):
                db.execute(
                    text(
                        "INSERT INTO conversation_members "
                        "(conversation_id,user_id,role,joined_at,last_read_id) "
                        "VALUES ('legacy',:id,'member',123,0)"
                    ),
                    {"id": identifier},
                )
            db.execute(
                text(
                    "INSERT INTO matching_connections "
                    "(id,first_id,second_id,conversation_id,status,common,created_at) "
                    "VALUES ('old-match','a','b','legacy','active','[]',123)"
                )
            )
            db.execute(text("INSERT INTO matching_slots VALUES ('a','old-match')"))
            db.execute(
                text(
                    "INSERT INTO chat_messages "
                    "(conversation_id,sender_id,client_key,kind,text,created_at) "
                    "VALUES ('legacy','a','old-message','text','Original message',123)"
                )
            )
            tables = (
                "users",
                "matching_profiles",
                "conversations",
                "conversation_members",
                "matching_connections",
                "matching_slots",
                "chat_messages",
            )
            before = {
                table: db.execute(text(f"SELECT * FROM {table}")).fetchall() for table in tables
            }
            command.upgrade(config, "head")
            for table, rows in before.items():
                assert db.execute(text(f"SELECT * FROM {table}")).fetchall() == rows
            for table in ("matching_discovery", "matching_swipes", "matching_swipe_pairs"):
                assert db.scalar(text(f"SELECT count(*) FROM {table}")) == 0
            assert db.execute(text("PRAGMA foreign_key_check")).fetchall() == []
    finally:
        engine.dispose()
