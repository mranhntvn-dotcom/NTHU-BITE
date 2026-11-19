"""Private social and pair dining; preserve all v1 records."""
from alembic import op

from migrations.schema_v2 import DOWNGRADE, UPGRADE

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    for statement in UPGRADE:
        op.execute(statement)


def downgrade():
    for statement in DOWNGRADE:
        op.execute(statement)
