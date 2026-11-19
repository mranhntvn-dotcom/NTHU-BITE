"""Opt-in matching, conversation membership and explicit meal attendance.

Follows in Social remain the only source of friendship.
"""

from sqlalchemy import JSON, Boolean, CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MatchingProfile(Base):
    __tablename__ = "matching_profiles"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    birth_date: Mapped[str | None] = mapped_column(String(10))
    age: Mapped[int] = mapped_column(Integer)
    gender: Mapped[str] = mapped_column(String(32))
    preferred_gender: Mapped[str] = mapped_column(String(32))
    min_age: Mapped[int] = mapped_column(Integer)
    max_age: Mapped[int] = mapped_column(Integer)
    bio: Mapped[str] = mapped_column(String(240))
    photo_key: Mapped[str | None] = mapped_column(String(64))
    preferences: Mapped[dict] = mapped_column(JSON)
    updated_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        CheckConstraint("age BETWEEN 18 AND 100"),
        CheckConstraint("min_age BETWEEN 18 AND max_age AND max_age <= 100"),
    )


class MatchQueue(Base):
    __tablename__ = "matching_queue"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    joined_at: Mapped[int] = mapped_column(Integer)
    expires_at: Mapped[int] = mapped_column(Integer, index=True)


class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    kind: Mapped[str] = mapped_column(String(12))
    name: Mapped[str] = mapped_column(String(60), default="")
    pair_key: Mapped[str | None] = mapped_column(String(73), index=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(12), default="active")
    created_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        CheckConstraint("kind IN ('direct','group')"),
        CheckConstraint("status IN ('active','closed','archived')"),
    )


class Member(Base):
    __tablename__ = "conversation_members"
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    role: Mapped[str] = mapped_column(String(12), default="member")
    joined_at: Mapped[int] = mapped_column(Integer)
    left_at: Mapped[int | None] = mapped_column(Integer)
    last_read_id: Mapped[int] = mapped_column(Integer, default=0)


class MatchConnection(Base):
    __tablename__ = "matching_connections"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    first_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    second_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), unique=True)
    status: Mapped[str] = mapped_column(String(12))
    common: Mapped[list[str]] = mapped_column(JSON)
    created_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        CheckConstraint("first_id < second_id"),
        CheckConstraint("status IN ('active','friends','ended')"),
    )


class MatchSlot(Base):
    __tablename__ = "matching_slots"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    connection_id: Mapped[str] = mapped_column(ForeignKey("matching_connections.id"), index=True)


class Discovery(Base):
    __tablename__ = "matching_discovery"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    settings: Mapped[dict] = mapped_column(JSON)
    consented_at: Mapped[int] = mapped_column(Integer)


class Swipe(Base):
    __tablename__ = "matching_swipes"
    actor_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    target_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    decision: Mapped[str] = mapped_column(String(4))
    client_key: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[int] = mapped_column(Integer)
    invalidated: Mapped[bool] = mapped_column(Boolean, default=False)
    __table_args__ = (
        CheckConstraint("actor_id != target_id"),
        CheckConstraint("decision IN ('like','pass')"),
        UniqueConstraint("actor_id", "client_key"),
    )


class SwipePair(Base):
    __tablename__ = "matching_swipe_pairs"
    first_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    second_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    connection_id: Mapped[str] = mapped_column(ForeignKey("matching_connections.id"), unique=True)
    ended_at: Mapped[int | None] = mapped_column(Integer)
    __table_args__ = (CheckConstraint("first_id < second_id"),)


class CandidateDeck(Base):
    __tablename__ = "matching_candidate_decks"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    candidates: Mapped[list[str]] = mapped_column(JSON)
    created_at: Mapped[int] = mapped_column(Integer, index=True)


class Message(Base):
    __tablename__ = "chat_messages"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    sender_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    client_key: Mapped[str] = mapped_column(String(64))
    kind: Mapped[str] = mapped_column(String(16))
    text: Mapped[str] = mapped_column(String(2000))
    reference_id: Mapped[str | None] = mapped_column(String(36))
    created_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        UniqueConstraint("conversation_id", "sender_id", "client_key"),
        CheckConstraint("kind IN ('text','dish','shop','meal','bibi')"),
    )


class MessageRequest(Base):
    """A direct chat started by someone who is not a friend: one message until the other accepts."""

    __tablename__ = "message_requests"
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), primary_key=True)
    requester_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    recipient_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(10), default="pending")
    created_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (CheckConstraint("status IN ('pending','accepted','declined')"),)


class GroupInvitation(Base):
    __tablename__ = "group_invitations"
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    inviter_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(12))
    created_at: Mapped[int] = mapped_column(Integer)
    expires_at: Mapped[int] = mapped_column(Integer)


class Activity(Base):
    __tablename__ = "bibi_activities"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    creator_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    client_key: Mapped[str] = mapped_column(String(64))
    template_id: Mapped[str] = mapped_column(String(40))
    participants: Mapped[list[str]] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(12))
    created_at: Mapped[int] = mapped_column(Integer)
    expires_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (UniqueConstraint("conversation_id", "creator_id", "client_key"),)


class ActivityAnswer(Base):
    __tablename__ = "bibi_answers"
    activity_id: Mapped[str] = mapped_column(ForeignKey("bibi_activities.id"), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    answer: Mapped[str] = mapped_column(String(500))


class Meal(Base):
    __tablename__ = "meal_events"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    creator_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    client_key: Mapped[str] = mapped_column(String(64))
    previous_id: Mapped[str | None] = mapped_column(ForeignKey("meal_events.id"))
    revision: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(12))
    canteen_id: Mapped[int] = mapped_column(ForeignKey("canteens.id"))
    shop_id: Mapped[int | None] = mapped_column(ForeignKey("food_shops.id"))
    dish_id: Mapped[int | None] = mapped_column(ForeignKey("dishes.id"))
    scheduled_at: Mapped[int] = mapped_column(Integer)
    timezone: Mapped[str] = mapped_column(String(64))
    note: Mapped[str] = mapped_column(String(300))
    created_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (
        UniqueConstraint("conversation_id", "creator_id", "client_key"),
        UniqueConstraint("previous_id"),
        CheckConstraint(
            "status IN ('pending','confirmed','declined','cancelled','completed','superseded')"
        ),
    )


class Attendance(Base):
    __tablename__ = "meal_attendance"
    meal_id: Mapped[str] = mapped_column(ForeignKey("meal_events.id"), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    rsvp: Mapped[str] = mapped_column(String(12))
    confirmed_at: Mapped[int | None] = mapped_column(Integer)
    recover: Mapped[int] = mapped_column(Integer, default=0)


class CreditLedger(Base):
    __tablename__ = "meal_credit_ledger"
    meal_id: Mapped[str] = mapped_column(ForeignKey("meal_events.id"), primary_key=True)
    scope_key: Mapped[str] = mapped_column(String(110), primary_key=True)
    credited_at: Mapped[int] = mapped_column(Integer)
    recovery: Mapped[int] = mapped_column(Integer)
    credited: Mapped[int] = mapped_column(Integer)
    attendees: Mapped[list[str]] = mapped_column(JSON)


class GroupStreak(Base):
    __tablename__ = "group_streaks"
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), primary_key=True)
    count: Mapped[int] = mapped_column(Integer)
    last_credit_at: Mapped[int | None] = mapped_column(Integer)


class GroupPhoto(Base):
    __tablename__ = "group_photos"
    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), primary_key=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    media_key: Mapped[str] = mapped_column(String(64))
