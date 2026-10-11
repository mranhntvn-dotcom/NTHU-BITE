from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TogetherSession(Base):
    __tablename__ = "together_sessions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    inviter_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    invitee_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    pair_key: Mapped[str] = mapped_column(String(73))
    status: Mapped[str] = mapped_column(String(12), default="invited")
    created_at: Mapped[int] = mapped_column(Integer)
    completed_at: Mapped[int | None] = mapped_column(Integer)
    inviter_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    invitee_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    inviter_method: Mapped[str | None] = mapped_column(String(8))
    invitee_method: Mapped[str | None] = mapped_column(String(8))
    verification: Mapped[str | None] = mapped_column(String(8))
    recovery_requested: Mapped[bool] = mapped_column(Boolean, default=False)


class Streak(Base):
    __tablename__ = "streaks"
    pair_key: Mapped[str] = mapped_column(String(73), primary_key=True)
    count: Mapped[int] = mapped_column(Integer, default=0)
    last_credit_at: Mapped[int | None] = mapped_column(Integer)


class StreakEvent(Base):
    __tablename__ = "streak_events"
    session_id: Mapped[str] = mapped_column(ForeignKey("together_sessions.id"), primary_key=True)
    pair_key: Mapped[str] = mapped_column(String(73))
    credited_at: Mapped[int] = mapped_column(Integer)
    recovery: Mapped[bool] = mapped_column(Boolean, default=False)


class Memory(Base):
    __tablename__ = "memories"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("together_sessions.id"))
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    caption: Mapped[str] = mapped_column(String(1000))
    media_key: Mapped[str] = mapped_column(String(40))
    created_at: Mapped[int] = mapped_column(Integer)
