"""Three private JSON slots and bounded, checksummed outfit codes."""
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
    EquippedAccessory,
    Outfit,
    StrictModel,
    active_accessories,
    default_value,
    legacy_body_error,
    normalized_value,
    previous_looks,
)

router = APIRouter(prefix='/outfits', tags=['saved-outfits'])
ALPHABET = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'
CODE_ERROR = 'This outfit code is not valid.'
# V9 keeps the v8 indices and adds tags for each optional 24-bit RGB.
MAX_CUSTOM_VALUES = 2 + 2 * len(SLOTS) + MAX_ACCESSORIES
CODE_LAYOUTS = {(7, 0): (105, 14, 28), (8, 0): (138, 18, 32)}
for count in range(1, MAX_CUSTOM_VALUES + 1):
    bits = 138 + MAX_CUSTOM_VALUES + 24 * count
    payload_bytes = (bits + 7) // 8
    groups = ((payload_bytes + 2) * 8 + 19) // 20
    CODE_LAYOUTS[9, count] = (bits, payload_bytes, groups * 4)
# V10 = clothing indices 6 bits wide; tagged (v9-style) colours only when count > 0.
for count in range(MAX_CUSTOM_VALUES + 1):
    bits = 145 + (MAX_CUSTOM_VALUES + 24 * count if count else 0)
    payload_bytes = (bits + 7) // 8
    groups = ((payload_bytes + 2) * 8 + 19) // 20
    CODE_LAYOUTS[10, count] = (bits, payload_bytes, groups * 4)
CODE_LENGTHS = {}  # v9 and v10 layouts can share a length; the version nibble tells them apart
for key, (_, _, digits) in CODE_LAYOUTS.items():
    CODE_LENGTHS.setdefault(4 + digits // 4 * 5, []).append(key)
OLD_ITEM_LIMIT = 31
V7_FACE_COUNT, V7_HAIR_COUNT, V7_HAIR_COLOR_COUNT, V7_ITEM_COUNT = 10, 7, 6, 22
CODE_PATTERN = re.compile(r'BITE-[0-9A-HJKMNP-TV-Z]{4}(?:-[0-9A-HJKMNP-TV-Z]{4})+')
SlotNumber = Annotated[int, Path(ge=1, le=3)]


def catalog_index(catalog, selected):
    return next(index for index, entry in enumerate(catalog) if entry['id'] == selected)


def encode_code(value: dict | Outfit) -> str:
    outfit = value if isinstance(value, Outfit) else Outfit.model_validate(value)
    return _pack_code(outfit, outfit.accessories)


def _pack_code(outfit: Outfit, accessories: list[EquippedAccessory]) -> str:
    face = catalog_index(FACES, outfit.face)
    hair = catalog_index(HAIR_STYLES, outfit.hair.style)
    clothes = [getattr(outfit.clothing, slot) for slot in SLOTS]
    rgb_count = sum(entry.color.startswith('#') for entry in (
        outfit.hair, outfit.eyes, *accessories, *(item for item in clothes if item)))
    rgb_count += sum(item.accent is not None for item in clothes if item)
    version = 9 if rgb_count else 7
    if any(catalog_index(ITEMS, item.item) + 1 > OLD_ITEM_LIMIT for item in clothes if item):
        version = 10
    if version == 7 and (accessories or face >= V7_FACE_COUNT or hair >= V7_HAIR_COUNT
                         or catalog_index(HAIR_COLORS, outfit.hair.color) >= V7_HAIR_COLOR_COUNT
                         or any(catalog_index(ITEMS, item.item) >= V7_ITEM_COUNT
                                for item in clothes if item)):
        version = 8
    extended = version >= 8
    tagged = version == 9 or (version == 10 and rgb_count > 0)
    item_width = 6 if version == 10 else 5
    _, payload_bytes, digit_count = CODE_LAYOUTS[version, rgb_count]
    fields = [(version, 4), (int(outfit.body_type == 'female'), 1)]

    def color_fields(value, palette, width):
        custom = value is not None and value.startswith('#')
        index = catalog_index(palette, value) if value is not None and not custom else 0
        fields.append((index, width))
        if tagged:
            fields.append((int(custom), 1))
            if custom:
                fields.append((int(value[1:], 16), 24))

    def equipment_fields(equipped, catalog, width):
        index = catalog_index(catalog, equipped.item) + 1 if equipped else 0
        fields.append((index, width))
        color_fields(equipped.color if equipped else None,
                     catalog[index - 1]['colors'] if index else (), 4)

    fields += [(getattr(outfit.body, key), 7) for key in MORPHS]
    fields += [(catalog_index(SKINS, outfit.skin), 3), (face, 4),
               (hair, 4 if extended else 3)]
    color_fields(outfit.hair.color, HAIR_COLORS, 3)
    color_fields(outfit.eyes.color, EYE_COLORS, 3)
    for item in clothes:
        equipment_fields(item, ITEMS, item_width)
        if tagged:
            accent = item.accent if item else None
            fields.append((int(accent is not None), 1))
            if accent is not None:
                fields.append((int(accent[1:], 16), 24))
    if extended:
        for accessory in [*accessories, *([None] * (MAX_ACCESSORIES - len(accessories)))]:
            equipment_fields(accessory, ACCESSORIES, 4)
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
    if (not isinstance(code, str) or len(code) not in CODE_LENGTHS
            or not CODE_PATTERN.fullmatch(code)):
        raise ValueError(CODE_ERROR)
    for layout in CODE_LENGTHS[len(code)]:
        try:
            return _decode_layout(code, layout)
        except ValueError:
            pass
    raise ValueError(CODE_ERROR)


def _decode_layout(code: str, layout: tuple[int, int]) -> dict:
    expected, count = layout
    tagged = expected == 9 or (expected == 10 and count > 0)
    item_width = 6 if expected == 10 else 5
    payload_bits, payload_bytes, _ = CODE_LAYOUTS[layout]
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

        def color(palette, width):
            index = take(width)
            if tagged and take(1):
                if index or not palette:
                    raise ValueError(CODE_ERROR)
                return f'#{take(24):06X}'
            if palette:
                return palette[index]['id']
            if index:
                raise ValueError(CODE_ERROR)
            return None

        def equipment(catalog, width, *, garment=False):
            index = take(width)
            entry = catalog[index - 1] if index else None
            selected_color = color(entry['colors'] if entry else (), 4)
            accent = f'#{take(24):06X}' if tagged and garment and take(1) else None
            if entry is None:
                if accent is not None:
                    raise ValueError(CODE_ERROR)
                return None
            selected = {'item': entry['id'], 'color': selected_color}
            if accent is not None:
                selected['accent'] = accent
            if 'point' in entry:
                selected['point'] = entry['point']
            return selected

        if take(4) != expected:
            raise ValueError(CODE_ERROR)
        extended = expected >= 8
        value = {'model_id': MODEL_ID, 'body_type': ('male', 'female')[take(1)],
                 'body': {key: take(7) for key in MORPHS}}
        value['skin'] = SKINS[take(3)]['id']
        value['face'] = FACES[take(4)]['id']
        value['hair'] = {'style': HAIR_STYLES[take(4 if extended else 3)]['id'],
                         'color': color(HAIR_COLORS, 3)}
        value['eyes'] = {'color': color(EYE_COLORS, 3)}
        value['clothing'] = {slot: equipment(ITEMS, item_width, garment=True) for slot in SLOTS}
        accessories = ([entry for _ in range(MAX_ACCESSORIES)
                        if (entry := equipment(ACCESSORIES, 4))] if extended else [])
        if len({entry['point'] for entry in accessories}) != len(accessories):
            raise ValueError(CODE_ERROR)
        value['accessories'] = active_accessories(accessories)
        validated = Outfit.model_validate(value)
        # Keep retired entries for the canonical check of the original code.
        packed_accessories = [EquippedAccessory.model_validate(entry) for entry in accessories]
        if remaining or _pack_code(validated, packed_accessories) != code:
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
