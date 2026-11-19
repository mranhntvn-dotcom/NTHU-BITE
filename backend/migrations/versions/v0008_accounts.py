"""Directed follows, account privacy and persistent directed restrictions.

Revision ID: 0008
Revises: 0007
"""

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("is_private", sa.Boolean, nullable=False, server_default="0"))
    op.add_column(
        "follows", sa.Column("status", sa.String(10), nullable=False, server_default="active")
    )
    op.add_column(
        "follows", sa.Column("created_at", sa.Integer, nullable=False, server_default="0")
    )
    # Preserve records and original one-way follows. Accepted legacy friendship
    # is explicit historical mutual consent. Pending never becomes active here.
    for first, second in (("first_id", "second_id"), ("second_id", "first_id")):
        op.execute(f"""INSERT INTO follows(owner_id,target_id,status,created_at)
            SELECT {first},{second},'active',created_at FROM friendships
            WHERE status='accepted' AND NOT EXISTS (
                SELECT 1 FROM blocks b WHERE
                (b.owner_id=first_id AND b.target_id=second_id) OR
                (b.owner_id=second_id AND b.target_id=first_id))
            ON CONFLICT(owner_id,target_id) DO UPDATE SET status='active'""")
    op.execute("""INSERT OR IGNORE INTO follows(owner_id,target_id,status,created_at)
        SELECT requester_id,CASE WHEN requester_id=first_id THEN second_id ELSE first_id END,
        'pending',created_at FROM friendships f WHERE status='pending' AND NOT EXISTS (
        SELECT 1 FROM blocks b WHERE (b.owner_id=f.first_id AND b.target_id=f.second_id)
        OR (b.owner_id=f.second_id AND b.target_id=f.first_id))""")
    for table in ("connection_restrictions", "reconnection_requests"):
        columns = [
            sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
            sa.Column("target_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
            sa.Column("created_at", sa.Integer, nullable=False),
            sa.CheckConstraint("owner_id != target_id"),
        ]
        if table == "reconnection_requests":
            columns.extend(
                [
                    sa.Column("status", sa.String(12), nullable=False),
                    sa.Column("updated_at", sa.Integer, nullable=False),
                    sa.CheckConstraint("status IN ('pending','accepted','declined','cancelled')"),
                ]
            )
        op.create_table(table, *columns)
        op.create_index(f"ix_{table}_target_id", table, ["target_id"])
    op.create_index("ix_follows_target_status", "follows", ["target_id", "status"])


def downgrade():
    raise RuntimeError("Privacy migration is forward-only; restore a private backup if necessary")
