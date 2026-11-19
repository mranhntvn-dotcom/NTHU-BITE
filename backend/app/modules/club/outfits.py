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
    ACCESSORIES,
    EYE_COLORS,
    FACES,
    HAIR_COLORS,
    HAIR_STYLES,
    ITEMS,
    MAX_ACCESSORIES,
    MODEL_ID,
    MORPHS,
    SKINS,
    SLOTS,
    Outfit,
    StrictModel,
    default_value,
    legacy_body_error,
    normalized_value,
    previous_looks,
)

router = APIRouter(prefix='/outfits', tags=['saved-outfits'])
ALPHABET = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'
CODE_ERROR = 'This outfit code is not valid.'
# Keep the exact v7 format for legacy looks. V8 widens hair and adds accessories.
CODE_LAYOUTS = {7: (105, 14, 28), 8: (138, 18, 32)}
V7_HAIR_COUNT, V7_HAIR_COLOR_COUNT, V7_ITEM_COUNT = 7, 6, 22
CODE_PATTERN = re.compile(r'BITE-[0-9A-HJKMNP-TV-Z]{4}(?:-[0-9A-HJKMNP-TV-Z]{4})+')
SlotNumber = Annotated[int, Path(ge=1, le=3)]


def catalog_index(catalog, selected):
    return next(index for index, entry in enumerate(catalog) if entry['id'] == selected)


def equipment_indices(equipped, catalog):
    if equipped is None:
        return 0, 0
    index = catalog_index(catalog, equipped.item)
    return index + 1, catalog_index(catalog[index]['colors'], equipped.color)


def encode_code(value: dict | Outfit) -> str:
    outfit = value if isinstance(value, Outfit) else Outfit.model_validate(value)
    hair = catalog_index(HAIR_STYLES, outfit.hair.style)
    hair_color = catalog_index(HAIR_COLORS, outfit.hair.color)
    clothes = [equipment_indices(getattr(outfit.clothing, slot), ITEMS) for slot in SLOTS]
    extended = (bool(outfit.accessories) or hair >= V7_HAIR_COUNT
                or hair_color >= V7_HAIR_COLOR_COUNT
                or any(index > V7_ITEM_COUNT for index, _ in clothes))
    version = 8 if extended else 7
    _, payload_bytes, digit_count = CODE_LAYOUTS[version]
    fields = [(version, 4), (int(outfit.body_type == 'female'), 1)]
    fields += [(getattr(outfit.body, key), 7) for key in MORPHS]
    fields += [(catalog_index(SKINS, outfit.skin), 3), (catalog_index(FACES, outfit.face), 4),
               (hair, 4 if extended else 3), (hair_color, 3),
               (catalog_index(EYE_COLORS, outfit.eyes.color), 3)]
    for index, color in clothes:
        fields += [(index, 5), (color, 4)]
    if extended:
        entries = [equipment_indices(accessory, ACCESSORIES) for accessory in outfit.accessories]
        entries += [(0, 0)] * (MAX_ACCESSORIES - len(entries))
        for index, color in entries:
            fields += [(index, 4), (color, 4)]
    packed = 0
    for selected, width in fields:
        if selected >= 1 << width:
            raise ValueError(CODE_ERROR)
        packed = (packed << width) | selected
    payload = packed.to_bytes(payload_bytes, 'big')
    number = (packed << 16) | binascii.crc_hqx(payload, 0xFFFF)
    digits = ''.join(ALPHABET[(number >> shift) & 31]
                     for shift in range((digit_count - 1) * 5, -1, -5))
    return 'BITE-' + '-'.join(digits[i:i + 4] for i in range(0, digit_count, 4))


def decode_code(code: str) -> dict:
    """Reject old versions, aliases, padding, checksum/indices and invalid looks."""
    if not isinstance(code, str) or len(code) not in (39, 44) or not CODE_PATTERN.fullmatch(code):
        raise ValueError(CODE_ERROR)
    expected = 7 if len(code) == 39 else 8
    payload_bits, payload_bytes, _ = CODE_LAYOUTS[expected]
    try:
        number = 0
        for char in code[5:].replace('-', ''):
            number = (number << 5) | ALPHABET.index(char)
        raw = number.to_bytes(payload_bytes + 2, 'big')
        payload, checksum = raw[:-2], raw[-2:]
        if binascii.crc_hqx(payload, 0xFFFF) != int.from_bytes(checksum, 'big'):
            raise ValueError(CODE_ERROR)
        packed = int.from_bytes(payload, 'big')
        if packed >> payload_bits:
            raise ValueError(CODE_ERROR)
        remaining = payload_bits

        def take(width):
            nonlocal remaining
            remaining -= width
            return (packed >> remaining) & ((1 << width) - 1)

        def equipment(catalog, width):
            index, color = take(width), take(4)
            if index == 0:
                if color:
                    raise ValueError(CODE_ERROR)
                return None
            entry = catalog[index - 1]
            selected = {'item': entry['id'], 'color': entry['colors'][color]['id']}
            if 'point' in entry:
                selected['point'] = entry['point']
            return selected

        if take(4) != expected:
            raise ValueError(CODE_ERROR)
        extended = expected == 8
        value = {'model_id': MODEL_ID, 'body_type': ('male', 'female')[take(1)],
                 'body': {key: take(7) for key in MORPHS}}
        value['skin'] = SKINS[take(3)]['id']
        value['face'] = FACES[take(4)]['id']
        value['hair'] = {'style': HAIR_STYLES[take(4 if extended else 3)]['id'],
                         'color': HAIR_COLORS[take(3)]['id']}
        value['eyes'] = {'color': EYE_COLORS[take(3)]['id']}
        value['clothing'] = {slot: equipment(ITEMS, 5) for slot in SLOTS}
        value['accessories'] = ([entry for _ in range(MAX_ACCESSORIES)
                                 if (entry := equipment(ACCESSORIES, 4))] if extended else [])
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
    row = _profile(db, user_id)
    if saved is not None:
        from app.modules.progression.interface import require_unlocked
        error = legacy_body_error(saved['outfit'], previous_looks(row.appearance) if row else ())
        if error:
            raise HTTPException(422, error)
        require_unlocked(db, user_id, saved["outfit"])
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
