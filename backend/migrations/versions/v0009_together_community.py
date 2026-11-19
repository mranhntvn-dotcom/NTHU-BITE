"""Opt-in matching, chat, Bibi, groups and explicit attendance; additive only."""

from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None

# Frozen SQLite DDL: no imports of live application models.
STATEMENTS = [
    """CREATE TABLE conversations (
    id VARCHAR(36) NOT NULL, 
    kind VARCHAR(12) NOT NULL, 
    name VARCHAR(60) NOT NULL, 
    pair_key VARCHAR(73), 
    owner_id VARCHAR(36) NOT NULL, 
    status VARCHAR(12) NOT NULL, 
    created_at INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    CHECK (kind IN ('direct','group')), 
    CHECK (status IN ('active','closed','archived')), 
    FOREIGN KEY(owner_id) REFERENCES users (id)
)""",
    """CREATE INDEX ix_conversations_pair_key ON conversations (pair_key)""",
    """CREATE TABLE matching_profiles (
    user_id VARCHAR(36) NOT NULL, 
    birth_date VARCHAR(10), 
    age INTEGER NOT NULL, 
    gender VARCHAR(32) NOT NULL, 
    preferred_gender VARCHAR(32) NOT NULL, 
    min_age INTEGER NOT NULL, 
    max_age INTEGER NOT NULL, 
    bio VARCHAR(240) NOT NULL, 
    photo_key VARCHAR(64), 
    preferences JSON NOT NULL, 
    updated_at INTEGER NOT NULL, 
    PRIMARY KEY (user_id), 
    CHECK (age BETWEEN 18 AND 100), 
    CHECK (min_age BETWEEN 18 AND max_age AND max_age <= 100), 
    FOREIGN KEY(user_id) REFERENCES users (id)
)""",
    """CREATE TABLE matching_queue (
    user_id VARCHAR(36) NOT NULL, 
    joined_at INTEGER NOT NULL, 
    expires_at INTEGER NOT NULL, 
    PRIMARY KEY (user_id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
)""",
    """CREATE INDEX ix_matching_queue_expires_at ON matching_queue (expires_at)""",
    """CREATE TABLE bibi_activities (
    id VARCHAR(36) NOT NULL, 
    conversation_id VARCHAR(36) NOT NULL, 
    creator_id VARCHAR(36) NOT NULL, 
    client_key VARCHAR(64) NOT NULL, 
    template_id VARCHAR(40) NOT NULL, 
    participants JSON NOT NULL, 
    status VARCHAR(12) NOT NULL, 
    created_at INTEGER NOT NULL, 
    expires_at INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (conversation_id, creator_id, client_key), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id), 
    FOREIGN KEY(creator_id) REFERENCES users (id)
)""",
    """CREATE INDEX ix_bibi_activities_conversation_id ON bibi_activities (conversation_id)""",
    """CREATE TABLE chat_messages (
    id INTEGER NOT NULL, 
    conversation_id VARCHAR(36) NOT NULL, 
    sender_id VARCHAR(36) NOT NULL, 
    client_key VARCHAR(64) NOT NULL, 
    kind VARCHAR(16) NOT NULL, 
    text VARCHAR(2000) NOT NULL, 
    reference_id VARCHAR(36), 
    created_at INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (conversation_id, sender_id, client_key), 
    CHECK (kind IN ('text','dish','shop','meal','bibi')), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id), 
    FOREIGN KEY(sender_id) REFERENCES users (id)
)""",
    """CREATE INDEX ix_chat_messages_conversation_id ON chat_messages (conversation_id)""",
    """CREATE TABLE conversation_members (
    conversation_id VARCHAR(36) NOT NULL, 
    user_id VARCHAR(36) NOT NULL, 
    role VARCHAR(12) NOT NULL, 
    joined_at INTEGER NOT NULL, 
    left_at INTEGER, 
    last_read_id INTEGER NOT NULL, 
    PRIMARY KEY (conversation_id, user_id), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
)""",
    """CREATE TABLE group_invitations (
    conversation_id VARCHAR(36) NOT NULL, 
    user_id VARCHAR(36) NOT NULL, 
    inviter_id VARCHAR(36) NOT NULL, 
    status VARCHAR(12) NOT NULL, 
    created_at INTEGER NOT NULL, 
    expires_at INTEGER NOT NULL, 
    PRIMARY KEY (conversation_id, user_id), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(inviter_id) REFERENCES users (id)
)""",
    """CREATE TABLE group_streaks (
    conversation_id VARCHAR(36) NOT NULL, 
    count INTEGER NOT NULL, 
    last_credit_at INTEGER, 
    PRIMARY KEY (conversation_id), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id)
)""",
    """CREATE TABLE matching_connections (
    id VARCHAR(36) NOT NULL, 
    first_id VARCHAR(36) NOT NULL, 
    second_id VARCHAR(36) NOT NULL, 
    conversation_id VARCHAR(36) NOT NULL, 
    status VARCHAR(12) NOT NULL, 
    common JSON NOT NULL, 
    created_at INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    CHECK (first_id < second_id), 
    CHECK (status IN ('active','friends','ended')), 
    FOREIGN KEY(first_id) REFERENCES users (id), 
    FOREIGN KEY(second_id) REFERENCES users (id), 
    UNIQUE (conversation_id), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id)
)""",
    """CREATE TABLE meal_events (
    id VARCHAR(36) NOT NULL, 
    conversation_id VARCHAR(36) NOT NULL, 
    creator_id VARCHAR(36) NOT NULL, 
    client_key VARCHAR(64) NOT NULL, 
    previous_id VARCHAR(36), 
    revision INTEGER NOT NULL, 
    status VARCHAR(12) NOT NULL, 
    canteen_id INTEGER NOT NULL, 
    shop_id INTEGER, 
    dish_id INTEGER, 
    scheduled_at INTEGER NOT NULL, 
    timezone VARCHAR(64) NOT NULL, 
    note VARCHAR(300) NOT NULL, 
    created_at INTEGER NOT NULL, 
    PRIMARY KEY (id), 
    UNIQUE (conversation_id, creator_id, client_key), 
    UNIQUE (previous_id), 
    CHECK (status IN ('pending','confirmed','declined','cancelled','completed','superseded')), 
    FOREIGN KEY(conversation_id) REFERENCES conversations (id), 
    FOREIGN KEY(creator_id) REFERENCES users (id), 
    FOREIGN KEY(previous_id) REFERENCES meal_events (id), 
    FOREIGN KEY(canteen_id) REFERENCES canteens (id), 
    FOREIGN KEY(shop_id) REFERENCES food_shops (id), 
    FOREIGN KEY(dish_id) REFERENCES dishes (id)
)""",
    """CREATE INDEX ix_meal_events_conversation_id ON meal_events (conversation_id)""",
    """CREATE TABLE bibi_answers (
    activity_id VARCHAR(36) NOT NULL, 
    user_id VARCHAR(36) NOT NULL, 
    answer VARCHAR(500) NOT NULL, 
    PRIMARY KEY (activity_id, user_id), 
    FOREIGN KEY(activity_id) REFERENCES bibi_activities (id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
)""",
    """CREATE TABLE matching_slots (
    user_id VARCHAR(36) NOT NULL, 
    connection_id VARCHAR(36) NOT NULL, 
    PRIMARY KEY (user_id), 
    FOREIGN KEY(user_id) REFERENCES users (id), 
    FOREIGN KEY(connection_id) REFERENCES matching_connections (id)
)""",
    """CREATE INDEX ix_matching_slots_connection_id ON matching_slots (connection_id)""",
    """CREATE TABLE meal_attendance (
    meal_id VARCHAR(36) NOT NULL, 
    user_id VARCHAR(36) NOT NULL, 
    rsvp VARCHAR(12) NOT NULL, 
    confirmed_at INTEGER, 
    recover INTEGER NOT NULL, 
    PRIMARY KEY (meal_id, user_id), 
    FOREIGN KEY(meal_id) REFERENCES meal_events (id), 
    FOREIGN KEY(user_id) REFERENCES users (id)
)""",
    """CREATE TABLE meal_credit_ledger (
    meal_id VARCHAR(36) NOT NULL, 
    scope_key VARCHAR(110) NOT NULL, 
    credited_at INTEGER NOT NULL, 
    recovery INTEGER NOT NULL, 
    credited INTEGER NOT NULL, 
    attendees JSON NOT NULL, 
    PRIMARY KEY (meal_id, scope_key), 
    FOREIGN KEY(meal_id) REFERENCES meal_events (id)
)""",
]


def upgrade():
    for statement in STATEMENTS:
        op.execute(statement)
    # Add validation without rebuilding or dropping the legacy follows table.
    for event in ("INSERT", "UPDATE OF status"):
        name = "insert" if event == "INSERT" else "update"
        op.execute(f"""CREATE TRIGGER follows_valid_status_{name} BEFORE {event} ON follows
            WHEN NEW.status NOT IN ('active','pending')
            BEGIN SELECT RAISE(ABORT, 'Invalid follow status'); END""")


def downgrade():
    raise RuntimeError(
        "Forward-only: attendance and private conversation history must be preserved"
    )
