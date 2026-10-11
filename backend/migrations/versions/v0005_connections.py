"""Add relationships and opt-in audiences; existing posts stay private."""
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE posts ADD COLUMN visibility VARCHAR(10) NOT NULL DEFAULT 'private' "
               "CHECK (visibility IN ('private','friends','public'))")
    op.execute("CREATE TABLE friend_codes (user_id VARCHAR(36) PRIMARY KEY NOT NULL "
               "REFERENCES users(id), code VARCHAR(20) NOT NULL UNIQUE)")
    op.execute("CREATE TABLE friendships (pair_key VARCHAR(73) PRIMARY KEY NOT NULL, "
               "first_id VARCHAR(36) NOT NULL REFERENCES users(id), "
               "second_id VARCHAR(36) NOT NULL REFERENCES users(id), "
               "requester_id VARCHAR(36) NOT NULL REFERENCES users(id), "
               "status VARCHAR(10) NOT NULL CHECK (status IN ('pending','accepted')), "
               "created_at INTEGER NOT NULL, CHECK (first_id < second_id), "
               "CHECK (requester_id IN (first_id,second_id)))")
    for column in ("first_id", "second_id"):
        op.create_index(f"ix_friendships_{column}", "friendships", [column])
    for table in ("follows", "blocks"):
        op.execute(f"CREATE TABLE {table} (owner_id VARCHAR(36) NOT NULL REFERENCES users(id), "
                   "target_id VARCHAR(36) NOT NULL REFERENCES users(id), "
                   "PRIMARY KEY (owner_id,target_id), CHECK (owner_id != target_id))")
        op.create_index(f"ix_{table}_target_id", table, ["target_id"])
    op.create_index("ix_posts_visibility_created_at", "posts", ["visibility", "created_at"])


def downgrade():
    for table in ("blocks", "follows", "friendships", "friend_codes"):
        op.drop_table(table)
    op.drop_index("ix_posts_visibility_created_at", table_name="posts")
    op.execute("ALTER TABLE posts DROP COLUMN visibility")
