"""Persist owner-selected sample appearance without replacing photo avatars."""
import sqlalchemy as sa
from alembic import op

revision = '0015'
down_revision = '0014'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('character_profiles',
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id'), primary_key=True),
        sa.Column('model_id', sa.String(40), nullable=False),
        sa.Column('appearance', sa.JSON(), nullable=False),
        sa.Column('revision', sa.Integer(), nullable=False),
        sa.Column('updated_at', sa.Integer(), nullable=False),
        sa.CheckConstraint('revision >= 1'))


def downgrade():
    raise RuntimeError('Forward-only: preserve character appearance selections')
