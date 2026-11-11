import asyncio
import time
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from app.core.body_limit import BodyLimitMiddleware
from app.core.config import settings
from app.core.database import engine
from app.core.errors import http_error, validation_error
from app.modules.auth.customization import router as customization_router
from app.modules.auth.router import router as auth_router
from app.modules.capture.router import router as capture_router
from app.modules.club.presentation import router as presentation_router
from app.modules.club.router import router as club_router
from app.modules.club.wardrobe import router as wardrobe_router
from app.modules.food.bibi import router as bibi_router
from app.modules.food.router import router as food_router
from app.modules.food.venues import router as venues_router
from app.modules.notifications.router import router as notifications_router
from app.modules.progression.router import router as progression_router
from app.modules.social.connections import router as connections_router
from app.modules.social.router import router as social_router
from app.modules.together.community import router as community_router
from app.modules.together.experiences import router as experiences_router
from app.modules.together.locations import receipts
from app.modules.together.matching import router as matching_router
from app.modules.together.meals import router as meals_router
from app.modules.together.parties import router as parties_router
from app.modules.together.router import router as together_router
from app.modules.together.swiping import router as swiping_router
from app.modules.vision.router import router as vision_router

SCHEMA_VERSION = "0018"


def verify_schema(db_engine: Engine):
    try:
        with db_engine.connect() as connection:
            revision = connection.scalar(text("SELECT version_num FROM alembic_version"))
    except SQLAlchemyError as exc:
        raise RuntimeError(
            "Database is not migrated. From backend run: "
            ".venv/Scripts/python.exe -m alembic upgrade head"
        ) from exc
    if revision != SCHEMA_VERSION:
        raise RuntimeError(f"Database revision must be {SCHEMA_VERSION}; run Alembic migrations")


def create_app(db_engine: Engine = engine):
    @asynccontextmanager
    async def lifespan(_: FastAPI):
        verify_schema(db_engine)

        async def expire_locations():
            while True:
                await asyncio.sleep(15)
                receipts.expire(int(time.time()))

        cleanup = asyncio.create_task(expire_locations())
        try:
            yield
        finally:
            cleanup.cancel()
            with suppress(asyncio.CancelledError):
                await cleanup
            with receipts.lock:
                receipts.values.clear()

    app = FastAPI(
        title="NTHU BITE Local API",
        version="0.1.0",
        lifespan=lifespan,
        description="Local-first auth, food explorer and Python budget planner.",
    )
    app.add_middleware(BodyLimitMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "PUT"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(RequestValidationError, validation_error)

    @app.middleware("http")
    async def private_responses(request: Request, call_next):
        response = await call_next(request)
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get("/api/v1/health", tags=["system"])
    def health():
        verify_schema(db_engine)
        return {
            "status": "ok",
            "schema_version": SCHEMA_VERSION,
            "together_confirmation_mode": "gps" if settings.together_gps_enabled else "test",
        }

    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(customization_router, prefix="/api/v1")
    app.include_router(food_router, prefix="/api/v1")
    app.include_router(bibi_router, prefix="/api/v1")
    app.include_router(club_router, prefix="/api/v1")
    app.include_router(wardrobe_router, prefix="/api/v1")
    app.include_router(presentation_router, prefix="/api/v1")
    app.include_router(parties_router, prefix="/api/v1")
    app.include_router(social_router, prefix="/api/v1")
    app.include_router(connections_router, prefix="/api/v1")
    app.include_router(matching_router, prefix="/api/v1")
    app.include_router(swiping_router, prefix="/api/v1")
    app.include_router(community_router, prefix="/api/v1")
    app.include_router(meals_router, prefix="/api/v1")
    app.include_router(experiences_router, prefix="/api/v1")
    app.include_router(together_router, prefix="/api/v1")
    app.include_router(venues_router, prefix="/api/v1")
    app.include_router(capture_router, prefix="/api/v1")
    app.include_router(notifications_router, prefix="/api/v1")
    app.include_router(vision_router, prefix="/api/v1")
    app.include_router(progression_router, prefix="/api/v1")
    return app


app = create_app()
