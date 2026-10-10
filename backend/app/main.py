from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from app.core.config import settings
from app.core.database import engine
from app.core.errors import http_error, validation_error
from app.modules.auth.router import router as auth_router
from app.modules.food.router import router as food_router

SCHEMA_VERSION = "0001"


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
        yield

    app = FastAPI(
        title="NTHU BITE Local API", version="0.1.0", lifespan=lifespan,
        description="Local-first auth, food explorer and Python budget planner.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH"],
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
        return {"status": "ok", "schema_version": SCHEMA_VERSION}

    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(food_router, prefix="/api/v1")
    return app


app = create_app()
