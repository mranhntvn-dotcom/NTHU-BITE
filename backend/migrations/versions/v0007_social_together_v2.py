"""Camera Social, venue-bound two-photo meals and private unread activity.

Revision ID: 0007
Revises: 0006
"""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "canteen_locations",
        sa.Column("canteen_id", sa.Integer, sa.ForeignKey("canteens.id"), primary_key=True),
        sa.Column("latitude", sa.Float, nullable=False),
        sa.Column("longitude", sa.Float, nullable=False),
        sa.Column("radius_m", sa.Integer, nullable=False),
        sa.Column("source", sa.String(500), nullable=False),
        sa.CheckConstraint("latitude BETWEEN -90 AND 90"),
        sa.CheckConstraint("longitude BETWEEN -180 AND 180"),
        sa.CheckConstraint("radius_m BETWEEN 30 AND 300"),
    )
    op.create_table(
        "food_shops",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("canteen_id", sa.Integer, sa.ForeignKey("canteens.id"), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("source", sa.String(500), nullable=False),
        sa.Column("is_demo", sa.Boolean, nullable=False),
    )
    op.create_index("ix_food_shops_canteen_id", "food_shops", ["canteen_id"])
    # All old columns/values are retained, including non-null legacy media_key.
    # New text-only posts use an empty media key; responses expose image_path=null.
    op.add_column(
        "posts", sa.Column("purpose", sa.String(12), nullable=False, server_default="legacy")
    )
    op.execute("ALTER TABLE posts ADD COLUMN shop_id INTEGER REFERENCES food_shops(id)")
    op.add_column(
        "together_sessions",
        sa.Column("policy_version", sa.Integer, nullable=False, server_default="1"),
    )
    op.execute(
        "ALTER TABLE together_sessions ADD COLUMN canteen_id INTEGER REFERENCES canteens(id)"
    )
    op.add_column(
        "together_sessions",
        sa.Column("confirmation_mode", sa.String(8), nullable=False, server_default="gps"),
    )
    for name in ("venue_latitude", "venue_longitude"):
        op.add_column("together_sessions", sa.Column(name, sa.Float))
    for name in ("venue_radius_m", "gps_verified_at"):
        op.add_column("together_sessions", sa.Column(name, sa.Integer))
    op.add_column(
        "together_sessions",
        sa.Column("venue_version", sa.Integer, nullable=False, server_default="1"),
    )
    op.add_column(
        "together_sessions",
        sa.Column("venue_locked", sa.Boolean, nullable=False, server_default="0"),
    )
    op.create_table(
        "post_likes",
        sa.Column(
            "post_id",
            sa.String(36),
            sa.ForeignKey("posts.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
    )
    op.create_table(
        "post_comments",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "post_id", sa.String(36), sa.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("text", sa.String(1000), nullable=False),
        sa.Column("created_at", sa.Integer, nullable=False),
    )
    op.create_index("ix_post_comments_post_id", "post_comments", ["post_id"])
    op.create_table(
        "poll_options",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "post_id", sa.String(36), sa.ForeignKey("posts.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("label", sa.String(100), nullable=False),
        sa.Column("position", sa.Integer, nullable=False),
    )
    op.create_index("ix_poll_options_post_id", "poll_options", ["post_id"])
    op.create_table(
        "poll_votes",
        sa.Column(
            "post_id",
            sa.String(36),
            sa.ForeignKey("posts.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column(
            "option_id",
            sa.String(36),
            sa.ForeignKey("poll_options.id", ondelete="CASCADE"),
            nullable=False,
        ),
    )
    op.create_table(
        "together_venue_changes",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "session_id", sa.String(36), sa.ForeignKey("together_sessions.id"), nullable=False
        ),
        sa.Column("requester_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("canteen_id", sa.Integer, sa.ForeignKey("canteens.id"), nullable=False),
        sa.Column("venue_version", sa.Integer, nullable=False),
        sa.Column("status", sa.String(12), nullable=False),
        sa.Column("created_at", sa.Integer, nullable=False),
    )
    op.create_index(
        "ix_together_venue_changes_session_id", "together_venue_changes", ["session_id"]
    )
    op.create_table(
        "together_meal_photos",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column(
            "session_id", sa.String(36), sa.ForeignKey("together_sessions.id"), nullable=False
        ),
        sa.Column("owner_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("media_key", sa.String(40), nullable=False),
        sa.Column("created_at", sa.Integer, nullable=False),
        sa.UniqueConstraint("session_id", "owner_id"),
    )
    op.create_index("ix_together_meal_photos_session_id", "together_meal_photos", ["session_id"])
    op.create_table(
        "together_meal_shops",
        sa.Column(
            "session_id", sa.String(36), sa.ForeignKey("together_sessions.id"), primary_key=True
        ),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("shop_id", sa.Integer, sa.ForeignKey("food_shops.id"), nullable=False),
    )
    op.create_table(
        "capture_tickets",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("purpose", sa.String(12), nullable=False),
        sa.Column("session_id", sa.String(36), sa.ForeignKey("together_sessions.id")),
        sa.Column("expires_at", sa.Integer, nullable=False),
        sa.Column("target_id", sa.String(36)),
    )
    op.create_index("ix_capture_tickets_user_id", "capture_tickets", ["user_id"])
    op.create_table(
        "notifications",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("recipient_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("actor_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("kind", sa.String(40), nullable=False),
        sa.Column("target_type", sa.String(16), nullable=False),
        sa.Column("target_id", sa.String(100), nullable=False),
        sa.Column("detail_id", sa.String(36)),
        sa.Column("group_key", sa.String(12), nullable=False),
        sa.Column("created_at", sa.Integer, nullable=False),
        sa.Column("read_at", sa.Integer),
        sa.Column("invalidated_at", sa.Integer),
        sqlite_autoincrement=True,
    )
    op.create_index("ix_notifications_recipient_id", "notifications", ["recipient_id"])
    op.create_index("ix_notifications_actor_id", "notifications", ["actor_id"])
    op.create_index(
        "ix_notifications_unread",
        "notifications",
        ["recipient_id", "read_at", "invalidated_at", "id"],
    )


def downgrade():
    for table in (
        "notifications",
        "capture_tickets",
        "together_meal_shops",
        "together_meal_photos",
        "together_venue_changes",
        "poll_votes",
        "poll_options",
        "post_comments",
        "post_likes",
    ):
        op.drop_table(table)
    for name in (
        "confirmation_mode",
        "venue_locked",
        "venue_version",
        "gps_verified_at",
        "venue_radius_m",
        "venue_longitude",
        "venue_latitude",
        "canteen_id",
        "policy_version",
    ):
        op.drop_column("together_sessions", name)
    op.drop_column("posts", "shop_id")
    op.drop_column("posts", "purpose")
    op.drop_table("food_shops")
    op.drop_table("canteen_locations")
