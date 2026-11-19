"""Small extensions to canonical conversations and meal events."""

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MatchReceipt(Base):
    __tablename__ = "match_reveal_receipts"
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    seen_at: Mapped[int] = mapped_column(Integer)


class TicketConsent(Base):
    __tablename__ = "meal_ticket_consents"
    meal_id: Mapped[str] = mapped_column(ForeignKey("meal_events.id"), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    public: Mapped[bool] = mapped_column(Boolean)


class TableBoard(Base):
    __tablename__ = "group_table_boards"
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), primary_key=True)
    description: Mapped[str] = mapped_column(String(240), default="")
    signature_dish_id: Mapped[int | None] = mapped_column(ForeignKey("dishes.id"))


class TableSuggestion(Base):
    __tablename__ = "group_table_suggestions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    client_key: Mapped[str] = mapped_column(String(64))
    kind: Mapped[str] = mapped_column(String(8))
    reference_id: Mapped[int] = mapped_column(Integer)
    note: Mapped[str] = mapped_column(String(240))
    created_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        UniqueConstraint("conversation_id", "user_id", "client_key"),
        CheckConstraint("kind IN ('dish','shop')"),
    )


class TableVote(Base):
    __tablename__ = "group_table_votes"
    suggestion_id: Mapped[str] = mapped_column(
        ForeignKey("group_table_suggestions.id"), primary_key=True
    )
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
