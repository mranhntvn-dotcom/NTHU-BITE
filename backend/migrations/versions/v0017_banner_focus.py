"""Preserve banner files and selections while adding vertical crop focus."""

import sqlalchemy as sa
from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None


def upgrade():
    # An inline CHECK lets SQLite add the column without rebuilding the table.
    op.add_column(
        "profile_banners",
        sa.Column(
            "focus_y",
            sa.Integer(),
            sa.CheckConstraint("focus_y BETWEEN 0 AND 100", name="ck_banner_focus_y"),
            nullable=False,
            server_default=sa.text("50"),
        ),
    )


def downgrade():
    raise RuntimeError("Forward-only: preserve saved banner focus")
