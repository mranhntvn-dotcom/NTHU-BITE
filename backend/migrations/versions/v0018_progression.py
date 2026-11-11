"""Server progression ledger, unlock receipts, quest claims and privacy flags."""

import sqlalchemy as sa
from alembic import op

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "progression_ledger",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("kind", sa.String(40), nullable=False),
        sa.Column("ref", sa.String(180), nullable=False),
        sa.Column("xp", sa.Integer(), nullable=False),
        sa.Column("coins", sa.Integer(), nullable=False),
        sa.Column("occurred_at", sa.Integer(), nullable=False),
        sa.Column("data", sa.JSON(), nullable=False),
        sa.UniqueConstraint("user_id", "kind", "ref", name="uq_progression_event"),
        sa.CheckConstraint("xp >= 0", name="ck_progression_xp"),
    )
    op.create_index("ix_progression_ledger_user_id", "progression_ledger", ["user_id"])
    op.create_index("ix_progression_ledger_occurred_at", "progression_ledger", ["occurred_at"])
    op.create_table(
        "progression_unlocks",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("key", sa.String(100), primary_key=True),
        sa.Column("source_text", sa.String(240), nullable=False),
        sa.Column("unlocked_at", sa.Integer(), nullable=False),
        sa.Column("seen_at", sa.Integer(), nullable=True),
    )
    op.create_table(
        "progression_quests",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("quest_id", sa.String(100), primary_key=True),
        sa.Column("completed_at", sa.Integer(), nullable=False),
        sa.Column("claimed_at", sa.Integer(), nullable=True),
    )
    op.create_table(
        "progression_visibility",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        *[
            sa.Column(name, sa.Boolean(), nullable=False, server_default=default)
            for name, default in (
                ("show_level", "1"),
                ("show_collection", "1"),
                ("show_stamps", "1"),
                ("show_badges", "1"),
                ("show_streaks", "0"),
            )
        ],
    )


def downgrade():
    raise RuntimeError("Forward-only: preserve earned progression and privacy choices")
