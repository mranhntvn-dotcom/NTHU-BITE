"""Persist confirmation intent, never coordinates; one active session per pair."""
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE together_sessions ADD COLUMN inviter_method VARCHAR(8)")
    op.execute("ALTER TABLE together_sessions ADD COLUMN invitee_method VARCHAR(8)")
    op.execute(
        "ALTER TABLE together_sessions ADD COLUMN recovery_requested BOOLEAN NOT NULL DEFAULT 0"
    )
    op.execute("DROP INDEX ix_pending_pair")
    op.execute(
        "CREATE UNIQUE INDEX ix_pending_pair ON together_sessions(pair_key) "
        "WHERE status IN ('invited','accepted')"
    )


def downgrade():
    op.execute("DROP INDEX ix_pending_pair")
    op.execute(
        "CREATE UNIQUE INDEX ix_pending_pair ON together_sessions(pair_key) WHERE status='invited'"
    )
    for column in ("recovery_requested", "invitee_method", "inviter_method"):
        op.execute(f"ALTER TABLE together_sessions DROP COLUMN {column}")
