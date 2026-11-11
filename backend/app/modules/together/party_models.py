"""Campus meal parties; membership reuses canonical private conversations."""

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Party(Base):
    __tablename__ = "meal_parties"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), unique=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    client_key: Mapped[str] = mapped_column(String(64))
    title: Mapped[str] = mapped_column(String(60))
    note: Mapped[str] = mapped_column(String(240), default="")
    canteen_id: Mapped[int] = mapped_column(ForeignKey("canteens.id"))
    scheduled_at: Mapped[int] = mapped_column(Integer, index=True)
    capacity: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(12), default="open")
    created_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        UniqueConstraint("owner_id", "client_key"),
        CheckConstraint("capacity BETWEEN 2 AND 5"),
        CheckConstraint("status IN ('open','cancelled')"),
    )


class PartyAttendance(Base):
    __tablename__ = "party_attendance"
    party_id: Mapped[str] = mapped_column(ForeignKey("meal_parties.id"), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    checked_at: Mapped[int] = mapped_column(Integer)
