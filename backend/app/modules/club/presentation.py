"""Canonical social totals and retired banner routes; stored history is preserved."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, get_db
from app.core.schemas import ErrorResponse
from app.core.security import current_user
from app.modules.social.interface import profile_totals

router = APIRouter(
    prefix="/club", tags=["profile-presentation"],
    responses={status: {"model": ErrorResponse} for status in (401, 410)},
)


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


class ProfileTotals(BaseModel):
    following: int = Field(ge=0)
    followers: int = Field(ge=0)
    likes: int = Field(ge=0)


@router.get("/profile-summary", response_model=ProfileTotals)
def summary(db=Depends(get_db), user=Depends(current_user)):
    return profile_totals(db, user.id)


@router.get("/banner")
@router.put("/banner")
@router.patch("/banner/focus")
@router.delete("/banner")
@router.get("/profiles/{identifier}/banner")
@router.get("/banners/{version}/{asset}")
def retired(user=Depends(current_user)):
    raise HTTPException(410, "Profile banners have been removed.")
