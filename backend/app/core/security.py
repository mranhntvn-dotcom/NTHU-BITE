import hashlib
import secrets
import time

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.models import AuthSession, User

password_hasher = PasswordHasher()
dummy_hash = password_hasher.hash(secrets.token_urlsafe(32))
bearer = HTTPBearer(auto_error=False)


def digest_token(token: str):
    return hashlib.sha256(token.encode()).hexdigest()


def verify_password(encoded: str, password: str):
    try:
        return password_hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError):
        return False


def authenticated_session(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
):
    session = db.get(AuthSession, digest_token(credentials.credentials)) if credentials else None
    if session is None or session.expires_at <= int(time.time()):
        raise HTTPException(401, "Please sign in again", headers={"WWW-Authenticate": "Bearer"})
    return session


def current_user(
    session: AuthSession = Depends(authenticated_session), db: Session = Depends(get_db)
):
    user = db.get(User, session.user_id)
    if user is None:
        raise HTTPException(401, "Please sign in again")
    return user

