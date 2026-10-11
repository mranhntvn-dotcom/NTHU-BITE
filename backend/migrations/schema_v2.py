"""Additive social/together schema. Never modifies existing account/food rows."""
UPGRADE = (
    """CREATE TABLE posts (
        id VARCHAR(36) PRIMARY KEY, owner_id VARCHAR(36) NOT NULL REFERENCES users(id),
        caption VARCHAR(1000) NOT NULL, media_key VARCHAR(40) NOT NULL,
        dish_id INTEGER REFERENCES dishes(id), canteen_id INTEGER REFERENCES canteens(id),
        created_at INTEGER NOT NULL, CHECK(length(caption)<=1000))""",
    "CREATE INDEX ix_posts_owner ON posts(owner_id,created_at)",
    """CREATE TABLE together_sessions (
        id VARCHAR(36) PRIMARY KEY, inviter_id VARCHAR(36) NOT NULL REFERENCES users(id),
        invitee_id VARCHAR(36) NOT NULL REFERENCES users(id), pair_key VARCHAR(73) NOT NULL,
        status VARCHAR(12) NOT NULL DEFAULT 'invited', created_at INTEGER NOT NULL,
        completed_at INTEGER, inviter_confirmed BOOLEAN NOT NULL DEFAULT 0,
        invitee_confirmed BOOLEAN NOT NULL DEFAULT 0, verification VARCHAR(8),
        CHECK(inviter_id!=invitee_id),
        CHECK(status IN ('invited','accepted','completed','cancelled')),
        CHECK(verification IS NULL OR verification IN ('manual','gps')))""",
    "CREATE UNIQUE INDEX ix_pending_pair ON together_sessions(pair_key) WHERE status='invited'",
    """CREATE TABLE streaks (
        pair_key VARCHAR(73) PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0,
        last_credit_at INTEGER, CHECK(count>=0))""",
    """CREATE TABLE streak_events (
        session_id VARCHAR(36) PRIMARY KEY REFERENCES together_sessions(id),
        pair_key VARCHAR(73) NOT NULL, credited_at INTEGER NOT NULL,
        recovery BOOLEAN NOT NULL DEFAULT 0)""",
    "CREATE INDEX ix_streak_pair_time ON streak_events(pair_key,credited_at)",
    """CREATE TABLE memories (
        id VARCHAR(36) PRIMARY KEY, session_id VARCHAR(36) NOT NULL
        REFERENCES together_sessions(id), owner_id VARCHAR(36) NOT NULL REFERENCES users(id),
        caption VARCHAR(1000) NOT NULL, media_key VARCHAR(40) NOT NULL,
        created_at INTEGER NOT NULL, CHECK(length(caption)<=1000))""",
)
DOWNGRADE = (
    "DROP TABLE memories", "DROP TABLE streak_events", "DROP TABLE streaks",
    "DROP TABLE together_sessions", "DROP TABLE posts",
)
