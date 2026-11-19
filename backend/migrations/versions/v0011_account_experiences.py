"""Add account personalization, match receipts, meal consent and group boards."""

import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def user():
    return sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True)


def conversation():
    return sa.Column(
        "conversation_id", sa.String(36), sa.ForeignKey("conversations.id"), primary_key=True
    )


def upgrade():
    op.create_table(
        "account_customizations",
        user(),
        sa.Column("preferences", sa.JSON(), nullable=False),
        sa.Column("food_profile", sa.JSON(), nullable=False),
    )
    op.create_table(
        "match_reveal_receipts",
        conversation(),
        user(),
        sa.Column("seen_at", sa.Integer(), nullable=False),
    )
    op.create_table(
        "meal_ticket_consents",
        sa.Column("meal_id", sa.String(36), sa.ForeignKey("meal_events.id"), primary_key=True),
        user(),
        sa.Column("public", sa.Boolean(), nullable=False),
    )
    op.create_table(
        "group_table_boards",
        conversation(),
        sa.Column("description", sa.String(240), nullable=False),
        sa.Column("signature_dish_id", sa.Integer(), sa.ForeignKey("dishes.id")),
    )
    op.create_table(
        "group_table_suggestions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "conversation_id", sa.String(36), sa.ForeignKey("conversations.id"), nullable=False
        ),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("client_key", sa.String(64), nullable=False),
        sa.Column("kind", sa.String(8), nullable=False),
        sa.Column("reference_id", sa.Integer(), nullable=False),
        sa.Column("note", sa.String(240), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False),
        sa.UniqueConstraint("conversation_id", "user_id", "client_key"),
        sa.CheckConstraint("kind IN ('dish','shop')"),
    )
    op.create_index(
        "ix_group_table_suggestions_conversation_id", "group_table_suggestions", ["conversation_id"]
    )
    op.create_table(
        "group_table_votes",
        sa.Column(
            "suggestion_id",
            sa.String(36),
            sa.ForeignKey("group_table_suggestions.id"),
            primary_key=True,
        ),
        user(),
    )


def downgrade():
    raise RuntimeError("Forward-only: preserve personalization and meal-sharing consent")
