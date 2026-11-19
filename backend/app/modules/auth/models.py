from sqlalchemy import JSON, Boolean, CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, synonym

from app.core.database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("length(trim(display_name)) BETWEEN 1 AND 60", name="ck_users_name"),
        CheckConstraint("length(bio) <= 240", name="ck_users_bio"),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    # Preserve the existing unique identifier column and all legacy accounts.
    username: Mapped[str] = mapped_column("email", String(254), unique=True)
    email = synonym("username")  # Legacy Together email lookup; new users need no email.
    display_name: Mapped[str] = mapped_column(String(60))
    password_hash: Mapped[str] = mapped_column(String(255))
    bio: Mapped[str] = mapped_column(String(240), default="", server_default="")
    created_at: Mapped[int] = mapped_column(Integer)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")


class AuthSession(Base):
    __tablename__ = "auth_sessions"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    expires_at: Mapped[int] = mapped_column(Integer)


class Avatar(Base):
    __tablename__ = "avatars"
    user_id: Mapped[str] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True,
    )
    version: Mapped[str] = mapped_column(String(36), unique=True)
    media_key: Mapped[str] = mapped_column(String(64))


class AccountCustomization(Base):
    __tablename__ = "account_customizations"
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    preferences: Mapped[dict] = mapped_column(JSON, default=dict)
    food_profile: Mapped[dict] = mapped_column(JSON, default=dict)
