"""Table privacy and invites, post verdicts and photo source, direct message requests."""

import secrets

import sqlalchemy as sa
from alembic import op

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None

ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def upgrade():
    with op.batch_alter_table("meal_parties") as batch:
        batch.add_column(
            sa.Column("visibility", sa.String(8), nullable=False, server_default="public")
        )
        batch.add_column(sa.Column("room_code", sa.String(6), nullable=True))
        batch.create_check_constraint("ck_party_visibility", "visibility IN ('public','private')")
    connection = op.get_bind()
    used = set()
    for (identifier,) in connection.execute(sa.text("SELECT id FROM meal_parties")).fetchall():
        code = "".join(secrets.choice(ALPHABET) for _ in range(6))
        while code in used:
            code = "".join(secrets.choice(ALPHABET) for _ in range(6))
        used.add(code)
        connection.execute(
            sa.text("UPDATE meal_parties SET room_code = :code WHERE id = :id"),
            {"code": code, "id": identifier},
        )
    op.create_index("ux_meal_parties_room_code", "meal_parties", ["room_code"], unique=True)
    op.create_table(
        "party_invites",
        sa.Column("party_id", sa.String(36), sa.ForeignKey("meal_parties.id"), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("inviter_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False),
    )
    op.create_index("ix_party_invites_user_id", "party_invites", ["user_id"])
    with op.batch_alter_table("posts") as batch:
        batch.add_column(sa.Column("verdict", sa.String(8), nullable=True))
        batch.create_check_constraint(
            "ck_post_verdict", "verdict IS NULL OR verdict IN ('worth_it','okay','skip')"
        )
        # Library uploads are allowed for posts but never count as fresh meal proof.
        batch.add_column(sa.Column("photo_source", sa.String(8), nullable=True))
        batch.create_check_constraint(
            "ck_post_photo_source", "photo_source IS NULL OR photo_source IN ('camera','upload')"
        )
    op.create_table(
        "message_requests",
        sa.Column(
            "conversation_id", sa.String(36), sa.ForeignKey("conversations.id"), primary_key=True
        ),
        sa.Column("requester_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("recipient_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("status", sa.String(10), nullable=False),
        sa.Column("created_at", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "status IN ('pending','accepted','declined')", name="ck_message_request_status"
        ),
    )
    op.create_index("ix_message_requests_requester_id", "message_requests", ["requester_id"])
    op.create_index("ix_message_requests_recipient_id", "message_requests", ["recipient_id"])


def downgrade():
    raise RuntimeError("Forward-only: preserve table invitations, privacy choices and verdicts")
