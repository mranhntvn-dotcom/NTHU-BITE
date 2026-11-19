"""Private meal snapshots and explicit Club ranking preferences."""

import sqlalchemy as sa
from alembic import op

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "club_meal_logs",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("client_key", sa.String(64), nullable=False),
        sa.Column("dish_id", sa.Integer(), sa.ForeignKey("dishes.id"), nullable=False),
        sa.Column("meal_date", sa.String(10), nullable=False),
        sa.Column("actual_spend_twd", sa.Integer(), nullable=True),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False),
        sa.Column("deleted", sa.Boolean(), nullable=False),
        sa.UniqueConstraint("user_id", "client_key", name="uq_club_meal_retry"),
        sa.CheckConstraint("actual_spend_twd IS NULL OR actual_spend_twd BETWEEN 0 AND 100000"),
    )
    op.create_index("ix_club_meal_logs_user_id", "club_meal_logs", ["user_id"])
    op.create_index("ix_club_meal_logs_meal_date", "club_meal_logs", ["meal_date"])
    op.create_table(
        "club_preferences",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("faculty", sa.String(80), nullable=True),
        sa.Column("leaderboard_opt_in", sa.Boolean(), nullable=False),
    )


def downgrade():
    raise RuntimeError("Forward-only: preserve private meal logs and ranking consent")
