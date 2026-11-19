"""Add Auth-owned private avatars without changing existing user rows."""
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "CREATE TABLE avatars (user_id VARCHAR(36) PRIMARY KEY NOT NULL "
        "REFERENCES users(id) ON DELETE CASCADE, version VARCHAR(36) NOT NULL UNIQUE, "
        "media_key VARCHAR(64) NOT NULL)"
    )


def downgrade():
    op.drop_table("avatars")
