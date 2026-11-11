"""Private optional group artwork, retaining uploader identity for access policy."""

import sqlalchemy as sa
from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "group_photos",
        sa.Column(
            "conversation_id", sa.String(36), sa.ForeignKey("conversations.id"), primary_key=True
        ),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("media_key", sa.String(64), nullable=False),
    )


def downgrade():
    raise RuntimeError("Forward-only: private group artwork must be preserved")
