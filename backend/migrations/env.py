from alembic import context

from app.core.config import settings
from app.core.database import Base, build_engine
from app.modules.auth import models as auth_models  # noqa: F401
from app.modules.capture import models as capture_models  # noqa: F401
from app.modules.club import models as club_models  # noqa: F401
from app.modules.club import (
    presentation,  # noqa: F401
    wardrobe,  # noqa: F401
)
from app.modules.food import models as food_models  # noqa: F401
from app.modules.notifications import models as notification_models  # noqa: F401
from app.modules.progression import models as progression_models  # noqa: F401
from app.modules.social import models as social_models  # noqa: F401
from app.modules.together import (
    community_models,  # noqa: F401
    experience_models,  # noqa: F401
    party_models,  # noqa: F401
)
from app.modules.together import models as together_models  # noqa: F401

config = context.config
target_metadata = Base.metadata


def run_migrations_offline():
    context.configure(
        url=config.get_main_option("sqlalchemy.url") or settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    supplied_connection = config.attributes.get("connection")
    if supplied_connection is not None:
        context.configure(connection=supplied_connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()
        return
    engine = build_engine(config.get_main_option("sqlalchemy.url") or settings.database_url)
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection, target_metadata=target_metadata, render_as_batch=True
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
