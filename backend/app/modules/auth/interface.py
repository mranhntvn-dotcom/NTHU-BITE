"""Module-facing account lookup; never expose a public account directory."""
from sqlalchemy import select

from app.modules.auth.models import Avatar, User


def account_by_email(db, email):
    return db.scalar(select(User).where(User.email == str(email).lower()))


def account_by_id(db, identifier):
    return db.get(User, identifier)


def account_name(db, identifier):
    account = db.get(User, identifier)
    return account.display_name if account else "Former member"


def own_avatar_path(db, identifier):
    avatar = db.get(Avatar, identifier)
    return f"/auth/avatars/{avatar.version}/image" if avatar else None
