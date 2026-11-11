"""Initial auth and food schema. Explicit migration, never automatic startup DDL."""
from alembic import op

from migrations.schema_v1 import DOWNGRADE, UPGRADE

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    for statement in UPGRADE:
        op.execute(statement)


def downgrade():
    for statement in DOWNGRADE:
        op.execute(statement)
