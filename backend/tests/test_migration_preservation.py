from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core.database import build_engine
from app.main import SCHEMA_VERSION


def test_v1_to_head_preserves_account_token_catalog_and_provenance(tmp_path):
    db_engine = build_engine(f"sqlite:///{(tmp_path / 'legacy.db').as_posix()}")
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    # Only a disposable fixture is downgraded; seed v1 then exercise forward upgrade.
    with db_engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "0001")
        connection.execute(
            text(
                "INSERT INTO users VALUES ('user-id', 'student@example.com', 'Student', "
                "'opaque-password-hash', 'Biography', 123)"
            )
        )
        connection.execute(
            text("INSERT INTO auth_sessions VALUES ('opaque-token-hash','user-id',999)")
        )
        connection.execute(
            text(
                "INSERT INTO canteens VALUES (1,'Verified venue','Supplied area','',"
                "'Supplied provenance',0)"
            )
        )
        connection.execute(
            text(
                "INSERT INTO dishes VALUES (1,1,'Supplied meal','',60,'vegan','[]',1,'Evidence',0)"
            )
        )
        baseline = {
            name: connection.execute(text(f"SELECT * FROM {name}")).fetchall()
            for name in ("users", "auth_sessions", "canteens", "dishes")
        }
        command.upgrade(config, "head")
        for name, rows in baseline.items():
            fields = (
                "id,email,display_name,password_hash,bio,created_at" if name == "users" else "*"
            )
            assert connection.execute(text(f"SELECT {fields} FROM {name}")).fetchall() == rows
        assert connection.execute(text("PRAGMA foreign_key_check")).fetchall() == []
        assert connection.scalar(text("SELECT version_num FROM alembic_version")) == SCHEMA_VERSION
