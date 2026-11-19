"""Owner-controlled local appearance with strict validation and revision-safe saves."""
import time
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import JSON, CheckConstraint, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, get_db
from app.core.security import current_user
from app.modules.club.avatar_catalog import (
    CATALOG,
    MODEL_ID,
    Appearance,
    AppearanceInput,
    LegacyAppearanceInput,
    V1AppearanceInput,
    WardrobeCatalog,
    convert_legacy,
    default_value,
    legacy_body_error,
    normalized_value,
    previous_looks,
)
from app.modules.club.outfits import _slots
from app.modules.club.outfits import router as outfits_router
from app.modules.social.interface import can_view_profile

router = APIRouter(prefix='/club', tags=['character-profile'])
router.include_router(outfits_router)


class CharacterProfile(Base):
    __tablename__ = 'character_profiles'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), primary_key=True)
    model_id: Mapped[str] = mapped_column(String(40), default=MODEL_ID)
    appearance: Mapped[dict] = mapped_column(JSON)
    revision: Mapped[int] = mapped_column(Integer, default=1)
    updated_at: Mapped[int] = mapped_column(Integer)
    __table_args__ = (CheckConstraint('revision >= 1'),)


def appearance_for(db, user_id):
    row = db.get(CharacterProfile, user_id)
    value = normalized_value(row.appearance, row.model_id) if row else default_value()
    # Recompute derived height even when reading an older persisted value.
    value['body']['height'] = round((value['body']['height_cm'] - 145) / 55 * 100)
    return Appearance(**value, revision=row.revision if row else 0)


def public_appearance(db, user_id):
    """Redact exact height; callers must enforce their own profile or lobby gate."""
    value = appearance_for(db, user_id)
    value.body.height_cm = None
    return value


@router.get('/wardrobe', response_model=WardrobeCatalog, response_model_exclude_unset=True)
def catalog(user=Depends(current_user)):
    return CATALOG


@router.get('/avatar', response_model=Appearance)
def own(db=Depends(get_db), user=Depends(current_user)):
    return appearance_for(db, user.id)


@router.put('/character', response_model=Appearance)
@router.put('/avatar', response_model=Appearance)
def equip(data: AppearanceInput | V1AppearanceInput | LegacyAppearanceInput,
          db=Depends(get_db), user=Depends(current_user)):
    user_id = user.id
    db.rollback()
    db.connection().exec_driver_sql('BEGIN IMMEDIATE')
    row = db.get(CharacterProfile, user_id)
    revision = row.revision if row else 0
    if data.revision != revision:
        raise HTTPException(409, 'Your appearance changed on another screen. Reload before saving.')
    if isinstance(data, LegacyAppearanceInput | V1AppearanceInput):
        value = convert_legacy(data.model_dump())
    else:
        value = data.appearance_value()
        error = legacy_body_error(value, previous_looks(row.appearance) if row else ())
        if error:
            raise HTTPException(422, error)
    from app.modules.progression.interface import require_unlocked
    require_unlocked(db, user_id, value)
    if row is None:
        row = CharacterProfile(
            user_id=user_id, model_id=MODEL_ID, appearance=value,
            revision=1, updated_at=int(time.time()))
        db.add(row)
    else:
        if 'saved_outfits' in row.appearance:
            value['saved_outfits'] = _slots(row)
        row.model_id = MODEL_ID
        row.appearance, row.revision, row.updated_at = value, revision + 1, int(time.time())
    db.commit()
    return appearance_for(db, user_id)


@router.get('/avatars/{identifier}', response_model=Appearance)
def visible(identifier: UUID, db=Depends(get_db), user=Depends(current_user)):
    target = str(identifier)
    if not can_view_profile(db, user.id, target):
        raise HTTPException(404, 'Character unavailable')
    return public_appearance(db, target)
