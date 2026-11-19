"""Authoritative SQLite v1 DDL, also used by the Alembic revision.

No tables are created silently on API startup. Keeping this module dependency
free allows real SQLite constraint tests in a restricted offline environment.
"""
UPGRADE = (
    """CREATE TABLE users (
        id VARCHAR(36) PRIMARY KEY NOT NULL,
        email VARCHAR(254) NOT NULL UNIQUE,
        display_name VARCHAR(60) NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        bio VARCHAR(240) NOT NULL DEFAULT '',
        created_at INTEGER NOT NULL,
        CONSTRAINT ck_users_name CHECK (length(trim(display_name)) BETWEEN 1 AND 60),
        CONSTRAINT ck_users_bio CHECK (length(bio) <= 240)
    )""",
    """CREATE TABLE auth_sessions (
        token_hash VARCHAR(64) PRIMARY KEY NOT NULL,
        user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        expires_at INTEGER NOT NULL
    )""",
    "CREATE INDEX ix_auth_sessions_user_id ON auth_sessions(user_id)",
    """CREATE TABLE canteens (
        id INTEGER PRIMARY KEY NOT NULL,
        name VARCHAR(100) NOT NULL,
        area VARCHAR(100) NOT NULL,
        description VARCHAR(300) NOT NULL DEFAULT '',
        source VARCHAR(300) NOT NULL,
        is_demo BOOLEAN NOT NULL DEFAULT 0,
        CONSTRAINT ck_canteens_name CHECK (length(trim(name)) BETWEEN 1 AND 100),
        CONSTRAINT ck_canteens_source CHECK (length(trim(source)) BETWEEN 1 AND 300),
        CONSTRAINT ck_canteens_demo CHECK (is_demo IN (0, 1))
    )""",
    """CREATE TABLE dishes (
        id INTEGER PRIMARY KEY NOT NULL,
        canteen_id INTEGER NOT NULL REFERENCES canteens(id) ON DELETE RESTRICT,
        name VARCHAR(100) NOT NULL,
        description VARCHAR(300) NOT NULL DEFAULT '',
        price_twd INTEGER NOT NULL,
        diet VARCHAR(16) NOT NULL,
        tags JSON NOT NULL DEFAULT '[]',
        available BOOLEAN NOT NULL DEFAULT 1,
        source VARCHAR(300) NOT NULL,
        is_demo BOOLEAN NOT NULL DEFAULT 0,
        CONSTRAINT ck_dishes_price CHECK (
            typeof(price_twd) = 'integer' AND price_twd BETWEEN 1 AND 3000
        ),
        CONSTRAINT ck_dishes_diet CHECK (diet IN ('omnivore', 'vegetarian', 'vegan')),
        CONSTRAINT ck_dishes_name CHECK (length(trim(name)) BETWEEN 1 AND 100),
        CONSTRAINT ck_dishes_source CHECK (length(trim(source)) BETWEEN 1 AND 300),
        CONSTRAINT ck_dishes_demo CHECK (is_demo IN (0, 1)),
        CONSTRAINT ck_dishes_available CHECK (available IN (0, 1))
    )""",
    "CREATE INDEX ix_dishes_canteen_id ON dishes(canteen_id)",
)
DOWNGRADE = (
    "DROP TABLE dishes",
    "DROP TABLE canteens",
    "DROP TABLE auth_sessions",
    "DROP TABLE users",
)
