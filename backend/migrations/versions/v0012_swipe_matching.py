"""Opt-in dating discovery, mutual swipes and stable candidate decks; preserve history."""

import sqlalchemy as sa
from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def person(name, primary_key=False):
    return sa.Column(
        name, sa.String(36), sa.ForeignKey("users.id"), primary_key=primary_key, nullable=False
    )


def upgrade():
    op.create_table(
        "matching_discovery",
        person("user_id", True),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("settings", sa.JSON(), nullable=False),
        sa.Column("consented_at", sa.Integer(), nullable=False),
    )
    op.create_table(
        "matching_swipes",
        person("actor_id", True),
        person("target_id", True),
        sa.Column("decision", sa.String(4), nullable=False),
        sa.Column("client_key", sa.String(64), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False),
        sa.Column("invalidated", sa.Boolean(), nullable=False),
        sa.CheckConstraint("actor_id != target_id"),
        sa.CheckConstraint("decision IN ('like','pass')"),
        sa.UniqueConstraint("actor_id", "client_key"),
    )
    op.create_table(
        "matching_swipe_pairs",
        person("first_id", True),
        person("second_id", True),
        sa.Column(
            "connection_id",
            sa.String(36),
            sa.ForeignKey("matching_connections.id"),
            nullable=False,
            unique=True,
        ),
        sa.Column("ended_at", sa.Integer(), nullable=True),
        sa.CheckConstraint("first_id < second_id"),
    )
    op.create_table(
        "matching_candidate_decks",
        sa.Column("id", sa.String(36), primary_key=True),
        person("user_id"),
        sa.Column("candidates", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False),
    )
    op.create_index("ix_matching_candidate_decks_user_id", "matching_candidate_decks", ["user_id"])
    op.create_index(
        "ix_matching_candidate_decks_created_at", "matching_candidate_decks", ["created_at"]
    )
    # No inferred discovery consent, Likes, rewritten legacy matches or deletions.


def downgrade():
    raise RuntimeError("Forward-only: preserve dating consent, decisions and match history")
