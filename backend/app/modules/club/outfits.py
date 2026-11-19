"""Three private JSON slots and bounded, checksummed catalog-index outfit codes."""
import binascii
import re
import time
from copy import deepcopy
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from pydantic import Field, ValidationError, field_validator

from app.core.database import get_db
from app.core.security import current_user
from app.modules.club.avatar_catalog import (
    EYE_COLORS,
    FACES,
    HAIR_COLORS,
    HAIR_STYLES,
    ITEMS,
    MODEL_ID,
    MORPHS,
    SKINS,
    SLOTS,
    Outfit,
    StrictModel,
    default_value,
    normalized_value,
)

router = APIRouter(prefix='/outfits', tags=['saved-outfits'])
ALPHABET = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'
CODE_ERROR = 'This outfit code is not valid.'
# Version 7 replaces the v2-avatar layouts (code versions 2 through 6). Older
# codes must be rejected: their indices refer to removed assets and palettes.
CODE_VERSION = 7
PAYLOAD_BITS = 105
PAYLOAD_BYTES = 14
CODE_DIGITS = 28
CODE_PATTERN = re.compile(r'BITE-[0-9A-HJKMNP-TV-Z]{4}(?:-[0-9A-HJKMNP-TV-Z]{4}){6}')
SlotNumber = Annotated[int, Path(ge=1, le=3)]


def encode_code(value: dict | Outfit) -> str:
    """Encode v7, MSB first: version4, body_type1, width7, head7, proportions7,
    skin3, face4, hair_style3, hair_color3, eye_color3, then seven (item5,color4)
    pairs in SLOTS order. Item indices are one-based globally; zero means null
    and requires zero color. All other catalog/color indices are zero-based.

    105 bits in 14 bytes plus CRC16-CCITT (initial 0xFFFF) become 28 Crockford
    base32 digits, grouped in fours: 39 characters including BITE-. Padding is
    zero and catalog order is frozen. No height, identity, pose or revision.
    """
    outfit = value if isinstance(value, Outfit) else Outfit.model_validate(value)
    fields = [(CODE_VERSION, 4), (int(outfit.body_type == 'female'), 1)]
    fields += [(getattr(outfit.body, key), 7) for key in MORPHS]
    for catalog, selected, width in [
        (SKINS, outfit.skin, 3), (FACES, outfit.face, 4),
        (HAIR_STYLES, outfit.hair.style, 3), (HAIR_COLORS, outfit.hair.color, 3),
        (EYE_COLORS, outfit.eyes.color, 3),
    ]:
        fields.append(([entry['id'] for entry in catalog].index(selected), width))
    for slot in SLOTS:
        equipped = getattr(outfit.clothing, slot)
        index = next((i for i, entry in enumerate(ITEMS, 1)
                      if equipped and entry['id'] == equipped.item), 0)
        color = ([c['id'] for c in ITEMS[index - 1]['colors']].index(equipped.color)
                 if equipped else 0)
        fields += [(index, 5), (color, 4)]
    packed = 0
    for selected, width in fields:
        if selected >= 1 << width:
            raise ValueError(CODE_ERROR)
        packed = (packed << width) | selected
    payload = packed.to_bytes(PAYLOAD_BYTES, 'big')
    number = (packed << 16) | binascii.crc_hqx(payload, 0xFFFF)
    digits = ''.join(ALPHABET[(number >> shift) & 31]
                     for shift in range((CODE_DIGITS - 1) * 5, -1, -5))
    return 'BITE-' + '-'.join(digits[i:i + 4] for i in range(0, CODE_DIGITS, 4))


def decode_code(code: str) -> dict:
    """Reject old versions, aliases, padding, checksum/indices and invalid looks."""
    if not isinstance(code, str) or len(code) != 39 or not CODE_PATTERN.fullmatch(code):
        raise ValueError(CODE_ERROR)
    try:
        number = 0
        for char in code[5:].replace('-', ''):
            number = (number << 5) | ALPHABET.index(char)
        raw = number.to_bytes(PAYLOAD_BYTES + 2, 'big')
        payload, checksum = raw[:-2], raw[-2:]
        if binascii.crc_hqx(payload, 0xFFFF) != int.from_bytes(checksum, 'big'):
            raise ValueError(CODE_ERROR)
        packed = int.from_bytes(payload, 'big')
        if packed >> PAYLOAD_BITS:
            raise ValueError(CODE_ERROR)
        remaining = PAYLOAD_BITS

        def take(width):
            nonlocal remaining
            remaining -= width
            return (packed >> remaining) & ((1 << width) - 1)

        if take(4) != CODE_VERSION:
            raise ValueError(CODE_ERROR)
        value = {'model_id': MODEL_ID, 'body_type': ('male', 'female')[take(1)],
                 'body': {key: take(7) for key in MORPHS}, 'accessories': []}
        value['skin'] = SKINS[take(3)]['id']
        value['face'] = FACES[take(4)]['id']
        value['hair'] = {'style': HAIR_STYLES[take(3)]['id'], 'color': HAIR_COLORS[take(3)]['id']}
        value['eyes'] = {'color': EYE_COLORS[take(3)]['id']}
        value['clothing'] = {}
        for slot in SLOTS:
            index, color = take(5), take(4)
            if index == 0:
                if color:
                    raise ValueError(CODE_ERROR)
                value['clothing'][slot] = None
            else:
                entry = ITEMS[index - 1]
                value['clothing'][slot] = {
                    'item': entry['id'], 'color': entry['colors'][color]['id']}
        validated = Outfit.model_validate(value)
        if encode_code(validated) != code:
            raise ValueError(CODE_ERROR)
        return validated.model_dump()
    except (IndexError, OverflowError, TypeError, ValueError, ValidationError) as exc:
        raise ValueError(CODE_ERROR) from exc


class SaveOutfit(StrictModel):
    name: str = Field(min_length=1, max_length=30, strict=True)
    outfit: Outfit

    @field_validator('name')
    @classmethod
    def meaningful_name(cls, value):
        if not value.strip():
            raise ValueError('Enter an outfit name between 1 and 30 characters')
        return value


class SavedSlot(SaveOutfit):
    slot: int = Field(ge=1, le=3)
    code: str
    updated_at: int


class SavedOutfits(StrictModel):
    slots: list[SavedSlot | None] = Field(min_length=3, max_length=3)


class DecodeInput(StrictModel):
    # The decoder checks length first and returns the same English error for all
    # invalid strings, including oversized ones; the app already bounds bodies.
    code: str = Field(strict=True)


class DecodedOutfit(StrictModel):
    outfit: Outfit


def _profile(db, user_id):
    # Lazy import avoids a cycle: the existing wardrobe router includes this one.
    from app.modules.club.wardrobe import CharacterProfile
    return db.get(CharacterProfile, user_id)


def _slots(row):
    slots = deepcopy(row.appearance.get('saved_outfits', [None] * 3)) if row else [None] * 3
    for saved in slots:
        if saved is not None:
            saved['outfit'] = Outfit.model_validate(
                normalized_value(saved['outfit'], portable=True)).model_dump()
            saved['code'] = encode_code(saved['outfit'])
    return slots


def _write_slot(db, user_id, slot, saved):
    from app.modules.club.wardrobe import CharacterProfile
    db.rollback()
    db.connection().exec_driver_sql('BEGIN IMMEDIATE')
    if saved is not None:
        from app.modules.progression.interface import require_unlocked
        require_unlocked(db, user_id, saved["outfit"])
    row = _profile(db, user_id)
    # An empty deletion need not create an appearance row.
    if row is None and saved is None:
        db.commit()
        return
    if row is None:
        row = CharacterProfile(user_id=user_id, model_id=MODEL_ID, appearance=default_value(),
                               revision=1, updated_at=int(time.time()))
        db.add(row)
    slots = _slots(row)
    slots[slot - 1] = saved
    row.appearance = {**normalized_value(row.appearance, row.model_id), 'saved_outfits': slots}
    row.model_id = MODEL_ID
    row.updated_at = int(time.time())
    db.commit()


@router.get('', response_model=SavedOutfits)
def list_outfits(db=Depends(get_db), user=Depends(current_user)):
    return {'slots': _slots(_profile(db, user.id))}


@router.post('/decode', response_model=DecodedOutfit)
def try_code(data: DecodeInput, user=Depends(current_user)):
    try:
        return {'outfit': decode_code(data.code)}
    except ValueError:
        raise HTTPException(422, CODE_ERROR) from None


@router.put('/{slot}', response_model=SavedSlot)
def save_outfit(slot: SlotNumber, data: SaveOutfit, db=Depends(get_db), user=Depends(current_user)):
    outfit = data.outfit.model_dump()
    saved = {'slot': slot, 'name': data.name, 'outfit': outfit,
             'code': encode_code(data.outfit), 'updated_at': int(time.time())}
    _write_slot(db, user.id, slot, saved)
    return saved


@router.delete('/{slot}', status_code=204)
def delete_outfit(slot: SlotNumber, db=Depends(get_db), user=Depends(current_user)):
    _write_slot(db, user.id, slot, None)
    return Response(status_code=204)
