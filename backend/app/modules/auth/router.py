import secrets
import time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import RateLimitExceeded, auth_limiter
from app.core.schemas import ErrorResponse
from app.core.security import (
    authenticated_session,
    current_user,
    digest_token,
    dummy_hash,
    password_hasher,
    verify_password,
)
from app.modules.auth.models import AuthSession, User
from app.modules.auth.schemas import (
    Credentials, Profile, ProfileUpdate, Registration, SessionResponse,
)

router = APIRouter(
    prefix="/auth", tags=["auth"],
    responses={
        401: {"model": ErrorResponse, "description": "Authentication rejected"},
        409: {"model": ErrorResponse, "description": "Account already exists"},
        422: {"model": ErrorResponse, "description": "Invalid input"},
        429: {"model": ErrorResponse, "description": "Authentication rate limit"},
    },
)


def check_auth_rate(request: Request):
    try:
        auth_limiter.check(request.client.host if request.client else "local")
    except RateLimitExceeded:
        raise HTTPException(429, "Try again in a minute", headers={"Retry-After": "60"}) from None


def create_session(db: Session, user: User):
    now = int(time.time())
    db.execute(delete(AuthSession).where(AuthSession.expires_at <= now))
    token = secrets.token_urlsafe(32)
    expiry = now + settings.session_hours * 3600
    db.add(AuthSession(token_hash=digest_token(token), user_id=user.id, expires_at=expiry))
    db.commit()
    return SessionResponse(access_token=token, expires_at=expiry, user=Profile.model_validate(user))


@router.post("/register", response_model=SessionResponse, status_code=201)
def register(data: Registration, request: Request, db: Session = Depends(get_db)):
    check_auth_rate(request)
    user = User(
        id=str(uuid.uuid4()),
        email=str(data.email),
        display_name=data.display_name,
        password_hash=password_hasher.hash(data.password),
        created_at=int(time.time()),
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "An account with this email already exists") from None
    return create_session(db, user)


@router.post("/login", response_model=SessionResponse)
def login(data: Credentials, request: Request, db: Session = Depends(get_db)):
    check_auth_rate(request)
    user = db.scalar(select(User).where(User.email == str(data.email)))
    valid = verify_password(user.password_hash if user else dummy_hash, data.password)
    if not valid or user is None:
        raise HTTPException(401, "Email or password is incorrect")
    if password_hasher.check_needs_rehash(user.password_hash):
        user.password_hash = password_hasher.hash(data.password)
    return create_session(db, user)


@router.post("/logout", status_code=204)
def logout(
    session: AuthSession = Depends(authenticated_session), db: Session = Depends(get_db)
):
    db.delete(session)
    db.commit()
    return Response(status_code=204)


@router.get("/me", response_model=Profile)
def profile(user: User = Depends(current_user)):
    return user


@router.patch("/me", response_model=Profile)
def update_profile(
    data: ProfileUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    user.display_name = data.display_name
    user.bio = data.bio
    db.commit()
    return user
