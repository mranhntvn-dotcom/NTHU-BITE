"""Reward persistence. Source facts are server-only immutable ledger payloads."""

from sqlalchemy import JSON, Boolean, CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Ledger(Base):
    __tablename__ = "progression_ledger"
    __table_args__ = (
        UniqueConstraint("user_id", "kind", "ref", name="uq_progression_event"),
        CheckConstraint("xp >= 0", name="ck_progression_xp"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(40))
    ref: Mapped[str] = mapped_column(String(180))
    xp: Mapped[int] = mapped_column(Integer)
    coins: Mapped[int] = mapped_column(Integer, default=0)
    occurred_at: Mapped[int] = mapped_column(Integer, index=True)
    data: Mapped[dict] = mapped_column(JSON, default=dict)


class Unlock(Base):
    __tablename__ = "progression_unlocks"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    source_text: Mapped[str] = mapped_column(String(240))
    unlocked_at: Mapped[int] = mapped_column(Integer)
    seen_at: Mapped[int | None] = mapped_column(Integer)


class QuestClaim(Base):
    __tablename__ = "progression_quests"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    quest_id: Mapped[str] = mapped_column(String(100), primary_key=True)
    completed_at: Mapped[int] = mapped_column(Integer)
    claimed_at: Mapped[int | None] = mapped_column(Integer)


class Visibility(Base):
    __tablename__ = "progression_visibility"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    show_level: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    show_collection: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    show_stamps: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    show_badges: Mapped[bool] = mapped_column(Boolean, default=True, server_default="1")
    show_streaks: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
