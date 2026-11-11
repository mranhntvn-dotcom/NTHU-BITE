"""Profile banner persistence, protected local files and canonical social totals."""

import logging
import time
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, select
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, get_db
from app.core.image_policy import BANNER_BASE64_CHARS
from app.core.rate_limit import AuthLimiter, RateLimitExceeded
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.club.banner_media import banner_path, normalize, remove_files
from app.modules.social.interface import can_view_profile, profile_totals

router = APIRouter(
    prefix="/club",
    tags=["profile-presentation"],
    responses={status: {"model": ErrorResponse} for status in (401, 404, 409, 413, 422, 429)},
)
limiter = AuthLimiter(limit=6)


class ProfileBanner(Base):
    __tablename__ = "profile_banners"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    version: Mapped[str | None] = mapped_column(String(36), unique=True)
    kind: Mapped[str] = mapped_column(String(10))
    media_key: Mapped[str] = mapped_column(String(40))
    poster_key: Mapped[str] = mapped_column(String(40))
    duration_ms: Mapped[int | None] = mapped_column(Integer)
    focus_y: Mapped[int] = mapped_column(Integer, default=50, server_default="50")
    revision: Mapped[int] = mapped_column(Integer)
    updated_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        CheckConstraint("revision >= 1"),
        CheckConstraint("kind IN ('none','image','video')"),
        CheckConstraint("focus_y BETWEEN 0 AND 100", name="ck_banner_focus_y"),
    )


class BannerInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    data_base64: str = Field(min_length=4, max_length=BANNER_BASE64_CHARS)
    revision: int = Field(ge=0, strict=True)
    focus_y: int = Field(default=50, ge=0, le=100, strict=True)


class BannerFocusInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    focus_y: int = Field(ge=0, le=100, strict=True)
    revision: int = Field(ge=0, strict=True)


class BannerResponse(BaseModel):
    kind: Literal["none", "image", "video"] = "none"
    media_path: str | None = None
    poster_path: str | None = None
    duration_ms: int | None = None
    revision: int = 0
    focus_y: int = 50


def present(row):
    if row is None:
        return BannerResponse()
    root = "/club/banners/" + row.version if row.version else ""
    return BannerResponse(
        kind=row.kind,
        revision=row.revision,
        focus_y=row.focus_y,
        duration_ms=row.duration_ms,
        media_path=root + "/media" if root else None,
        poster_path=root + "/poster" if root else None,
    )


class ProfileTotals(BaseModel):
    following: int = Field(ge=0)
    followers: int = Field(ge=0)
    likes: int = Field(ge=0)


@router.get("/profile-summary", response_model=ProfileTotals)
def summary(db=Depends(get_db), user=Depends(current_user)):
    return profile_totals(db, user.id)


@router.get("/banner", response_model=BannerResponse)
def read(db=Depends(get_db), user=Depends(current_user)):
    return present(db.get(ProfileBanner, user.id))


@router.get("/profiles/{identifier}/banner", response_model=BannerResponse)
def visible(identifier: UUID, db=Depends(get_db), user=Depends(current_user)):
    target = str(identifier)
    if not can_view_profile(db, user.id, target):
        raise HTTPException(404, "Banner unavailable")
    return present(db.get(ProfileBanner, target))


def persist(db, user_id, expected, values, *, focus_only=False):
    db.rollback()
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    row = db.get(ProfileBanner, user_id)
    if (row.revision if row else 0) != expected:
        raise HTTPException(409, "Your banner changed on another screen. Reload before saving.")
    if focus_only and (row is None or row.kind == "none"):
        raise HTTPException(404, "Choose a banner before changing its position.")
    old = [row.media_key, row.poster_key] if row and not focus_only else []
    if row is None:
        row = ProfileBanner(user_id=user_id, revision=1, updated_at=int(time.time()), **values)
        db.add(row)
    else:
        for key, value in values.items():
            setattr(row, key, value)
        row.revision += 1
        row.updated_at = int(time.time())
    db.commit()
    try:
        remove_files(old)
    except OSError:
        logging.getLogger(__name__).warning("Could not remove retired banner files")
    return present(row)


@router.put("/banner", response_model=BannerResponse)
def replace(data: BannerInput, db=Depends(get_db), user=Depends(current_user)):
    actor = user.id
    try:
        limiter.check(actor)
    except RateLimitExceeded:
        raise HTTPException(429, "Wait a moment before changing your banner again") from None
    current = db.get(ProfileBanner, actor)
    if (current.revision if current else 0) != data.revision:
        raise HTTPException(409, "Your banner changed on another screen. Reload before saving.")
    # Do not hold a SQLite write lock during media decoding/encoding.
    db.rollback()
    media = normalize(data.data_base64)
    try:
        return persist(
            db, actor, data.revision,
            {**media, "version": str(uuid4()), "focus_y": data.focus_y},
        )
    except Exception:
        remove_files([media["media_key"], media["poster_key"]])
        raise


@router.patch("/banner/focus", response_model=BannerResponse)
def focus(data: BannerFocusInput, db=Depends(get_db), user=Depends(current_user)):
    return persist(db, user.id, data.revision, {"focus_y": data.focus_y}, focus_only=True)


@router.delete("/banner", response_model=BannerResponse)
def remove(revision: int = Query(ge=0), db=Depends(get_db), user=Depends(current_user)):
    return persist(
        db,
        user.id,
        revision,
        {
            "kind": "none", "version": None, "media_key": "", "poster_key": "",
            "duration_ms": None, "focus_y": 50,
        },
    )


@router.get(
    "/banners/{version}/{asset}",
    response_class=Response,
    responses={
        200: {
            "content": {
                mime: {"schema": {"type": "string", "format": "binary"}}
                for mime in ("image/jpeg", "video/mp4")
            }
        }
    },
)
def file(version: UUID, asset: str, db=Depends(get_db), user=Depends(current_user)):
    row = db.scalar(select(ProfileBanner).where(ProfileBanner.version == str(version)))
    if (
        row is None
        or not can_view_profile(db, user.id, row.user_id)
        or asset not in {"media", "poster"}
    ):
        raise HTTPException(404, "Banner unavailable")
    key = row.poster_key if asset == "poster" else row.media_key
    try:
        content = banner_path(key).read_bytes()
    except OSError:
        raise HTTPException(404, "Banner unavailable") from None
    return Response(content, media_type="video/mp4" if key.endswith(".mp4") else "image/jpeg")
