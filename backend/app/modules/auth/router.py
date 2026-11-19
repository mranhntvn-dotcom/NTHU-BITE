import secrets
import time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.media import delete_image, media_path, save_image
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
from app.modules.auth.interface import own_avatar_path, visible_avatar_path
from app.modules.auth.models import AuthSession, Avatar, User
from app.modules.auth.schemas import (
    AvatarInput,
    Credentials,
    Profile,
    ProfileUpdate,
    Registration,
    SessionResponse,
)


def present_profile(db, user):
    from app.modules.auth.customization import Preferences, preferences_for

    profile = Profile.model_validate(user)
    profile.avatar_path = own_avatar_path(db, user.id)
    profile.preferences = Preferences.model_validate(preferences_for(db, user.id))
    return profile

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
    return SessionResponse(access_token=token, expires_at=expiry, user=present_profile(db, user))


@router.post("/register", response_model=SessionResponse, status_code=201)
def register(data: Registration, request: Request, db: Session = Depends(get_db)):
    check_auth_rate(request)
    user = User(
        id=str(uuid.uuid4()),
        username=data.username,
        display_name=data.display_name or data.username,
        password_hash=password_hasher.hash(data.password),
        created_at=int(time.time()),
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This username is already taken") from None
    return create_session(db, user)


@router.post("/login", response_model=SessionResponse)
def login(data: Credentials, request: Request, db: Session = Depends(get_db)):
    check_auth_rate(request)
    user = db.scalar(select(User).where(User.username == data.username))
    valid = verify_password(user.password_hash if user else dummy_hash, data.password)
    if not valid or user is None:
        raise HTTPException(401, "Username or password is incorrect")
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
def profile(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return present_profile(db, user)


@router.patch("/me", response_model=Profile)
def update_profile(
    data: ProfileUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    user.display_name = data.display_name
    user.bio = data.bio
    db.commit()
    return present_profile(db, user)


@router.post("/me/avatar", response_model=Profile)
def replace_avatar(data: AvatarInput, user=Depends(current_user), db: Session = Depends(get_db)):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    avatar = db.get(Avatar, user.id)
    old_key = avatar.media_key if avatar else None
    key = save_image(data.image_base64)
    if avatar is None:
        avatar = Avatar(user_id=user.id, version=str(uuid.uuid4()), media_key=key)
        db.add(avatar)
    else:
        avatar.version, avatar.media_key = str(uuid.uuid4()), key
    try:
        db.commit()
    except Exception:
        db.rollback()
        delete_image(key)
        raise
    if old_key:
        delete_image(old_key)
    return present_profile(db, user)


@router.delete("/me/avatar", response_model=Profile)
def remove_avatar(user=Depends(current_user), db: Session = Depends(get_db)):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    avatar = db.get(Avatar, user.id)
    key = avatar.media_key if avatar else None
    if avatar:
        db.delete(avatar)
    db.commit()
    if key:
        delete_image(key)
    return present_profile(db, user)


@router.get("/avatars/{version}/image")
def avatar_image(version: str, user=Depends(current_user), db: Session = Depends(get_db)):
    avatar = db.scalar(select(Avatar).where(Avatar.version == version))
    if avatar is None or visible_avatar_path(db, user.id, avatar.user_id) is None:
        raise HTTPException(404, "Avatar unavailable")
    path = media_path(avatar.media_key)
    try:
        image = path.read_bytes()
    except OSError:
        raise HTTPException(404, "Avatar unavailable")
    # Read before responding so a concurrent replace/remove cannot break file streaming.
    return Response(content=image, media_type="image/jpeg")
