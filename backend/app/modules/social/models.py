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


class FriendCode(Base):
    __tablename__ = "friend_codes"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True)


class Friendship(Base):
    __tablename__ = "friendships"
    __table_args__ = (CheckConstraint("first_id < second_id"),
                      CheckConstraint("requester_id IN (first_id, second_id)"),
                      CheckConstraint("status IN ('pending','accepted')"))
    pair_key: Mapped[str] = mapped_column(String(73), primary_key=True)
    first_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    second_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    requester_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(10))
    created_at: Mapped[int] = mapped_column(Integer)


class Follow(Base):
    __tablename__ = "follows"
    __table_args__ = (CheckConstraint("owner_id != target_id"),)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    target_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True, index=True)


class Block(Base):
    __tablename__ = "blocks"
    __table_args__ = (CheckConstraint("owner_id != target_id"),)
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    target_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True, index=True)
