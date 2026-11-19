"""Local versioned profile banners, preserving all earlier tables."""

import sqlalchemy as sa
from alembic import op

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "profile_banners",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("version", sa.String(36), unique=True, nullable=True),
        sa.Column("kind", sa.String(10), nullable=False),
        sa.Column("media_key", sa.String(40), nullable=False),
        sa.Column("poster_key", sa.String(40), nullable=False),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("updated_at", sa.Integer(), nullable=False),
        sa.CheckConstraint("revision >= 1"),
        sa.CheckConstraint("kind IN ('none','image','video')"),
    )


def downgrade():
    raise RuntimeError("Forward-only: preserve uploaded banner selections")
