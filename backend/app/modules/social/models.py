from sqlalchemy import CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Post(Base):
    __tablename__ = "posts"
    __table_args__ = (CheckConstraint("visibility IN ('private','friends','public')"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    caption: Mapped[str] = mapped_column(String(1000))
    media_key: Mapped[str] = mapped_column(String(40))
    dish_id: Mapped[int | None] = mapped_column(ForeignKey("dishes.id"))
    canteen_id: Mapped[int | None] = mapped_column(ForeignKey("canteens.id"))
    created_at: Mapped[int] = mapped_column(Integer)
    visibility: Mapped[str] = mapped_column(String(10), default="private", server_default="private")
    purpose: Mapped[str] = mapped_column(String(12), default="legacy", server_default="legacy")
    shop_id: Mapped[int | None] = mapped_column(ForeignKey("food_shops.id"))
    # Lunch Board receipt stamp for a dish or canteen post: worth_it, okay or skip.
    verdict: Mapped[str | None] = mapped_column(String(8))
    # camera (fresh in-app capture with a ticket) or upload (device library, no rewards).
    photo_source: Mapped[str | None] = mapped_column(String(8))


class PostLike(Base):
    __tablename__ = "post_likes"
    post_id: Mapped[str] = mapped_column(
        ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)


class Comment(Base):
    __tablename__ = "post_comments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    post_id: Mapped[str] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    text: Mapped[str] = mapped_column(String(1000))
    created_at: Mapped[int] = mapped_column(Integer)


class PollOption(Base):
    __tablename__ = "poll_options"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    post_id: Mapped[str] = mapped_column(ForeignKey("posts.id", ondelete="CASCADE"), index=True)
    label: Mapped[str] = mapped_column(String(100))
    position: Mapped[int] = mapped_column(Integer)


class PollVote(Base):
    __tablename__ = "poll_votes"
    post_id: Mapped[str] = mapped_column(
        ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    option_id: Mapped[str] = mapped_column(ForeignKey("poll_options.id", ondelete="CASCADE"))


class FriendCode(Base):
    __tablename__ = "friend_codes"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)


class Friendship(Base):
    __tablename__ = "friendships"
    __table_args__ = (
        CheckConstraint("first_id < second_id"),
        CheckConstraint("requester_id IN (first_id, second_id)"),
        CheckConstraint("status IN ('pending','accepted')"),
    )
    pair_key: Mapped[str] = mapped_column(String(73), primary_key=True)
    first_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    second_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    requester_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(10))
    created_at: Mapped[int] = mapped_column(Integer)


class Follow(Base):
    __tablename__ = "follows"
    __table_args__ = (
        CheckConstraint("owner_id != target_id"),
        CheckConstraint("status IN ('active','pending')", name="ck_follow_status"),
    )
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    target_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True, index=True)
    status: Mapped[str] = mapped_column(String(10), default="active", server_default="active")
    created_at: Mapped[int] = mapped_column(Integer, default=0, server_default="0")


class Restriction(Base):
    __tablename__ = "connection_restrictions"
    __table_args__ = (CheckConstraint("owner_id != target_id"),)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    target_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True, index=True)
    created_at: Mapped[int] = mapped_column(Integer)


class Reconnection(Base):
    __tablename__ = "reconnection_requests"
    __table_args__ = (
        CheckConstraint("owner_id != target_id"),
        CheckConstraint("status IN ('pending','accepted','declined','cancelled')"),
    )
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    target_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True, index=True)
    status: Mapped[str] = mapped_column(String(12))
    created_at: Mapped[int] = mapped_column(Integer)
    updated_at: Mapped[int] = mapped_column(Integer)


class Block(Base):
    __tablename__ = "blocks"
    __table_args__ = (CheckConstraint("owner_id != target_id"),)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    target_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True, index=True)
