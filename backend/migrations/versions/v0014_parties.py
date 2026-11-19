"""Add meal parties without converting dating or existing groups."""

import sqlalchemy as sa
from alembic import op

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "meal_parties",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "conversation_id",
            sa.String(36),
            sa.ForeignKey("conversations.id"),
            nullable=False,
            unique=True,
        ),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("client_key", sa.String(64), nullable=False),
        sa.Column("title", sa.String(60), nullable=False),
        sa.Column("note", sa.String(240), nullable=False),
        sa.Column("canteen_id", sa.Integer(), sa.ForeignKey("canteens.id"), nullable=False),
        sa.Column("scheduled_at", sa.Integer(), nullable=False),
        sa.Column("capacity", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(12), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False),
        sa.UniqueConstraint("owner_id", "client_key"),
        sa.CheckConstraint("capacity BETWEEN 2 AND 5"),
        sa.CheckConstraint("status IN ('open','cancelled')"),
    )
    op.create_index("ix_meal_parties_owner_id", "meal_parties", ["owner_id"])
    op.create_index("ix_meal_parties_scheduled_at", "meal_parties", ["scheduled_at"])
    op.create_table(
        "party_attendance",
        sa.Column("party_id", sa.String(36), sa.ForeignKey("meal_parties.id"), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("checked_at", sa.Integer(), nullable=False),
    )


def downgrade():
    raise RuntimeError("Forward-only migration; restore a reviewed backup instead")
