"""Local v3 wardrobe, strict validation and read-time legacy conversion."""
import re
from copy import deepcopy
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_serializer, model_validator

HEX_COLOR = re.compile(r'#[0-9A-Fa-f]{6}')


def checked_hex(value, label):
    if not HEX_COLOR.fullmatch(value):
        raise ValueError(f'Enter a {label} as #RRGGBB with six hexadecimal digits')
    return value.upper()


def selected_color(value, choices, label):
    if value.startswith('#'):
        return checked_hex(value, label)
    if not any(swatch['id'] == value for swatch in choices):
        raise ValueError(f'Choose a catalog swatch or enter a {label} as #RRGGBB')
    return value


def swatch(identifier, color, label=None, accent=None, *, rarity="Common"):
    value = {'id': identifier, 'label': label or identifier.title(), 'color': color,
             'rarity': rarity}
    if accent:
        value['accent'] = accent
    return value


V1_WHITE = swatch('white', '#F5F3ED')
V1_BLACK = swatch('black', '#25242A')
V1_PURPLE = swatch('purple', '#6B2C91', 'Tsinghua purple', '#F5F3ED')
V1_BASIC = [V1_WHITE, V1_BLACK, swatch('forest', '#24664E'), swatch('amber', '#EFB32F')]


def item(identifier, slot, label, mesh, colors, *, nthu=False, printed=False,
         hides_bottom=False, requires=None, description=None):
    return {'id': identifier, 'slot': slot, 'label': label,
            'collection': 'nthu' if nthu else 'basic', 'mesh': mesh, 'print': printed,
            'hides_bottom': hides_bottom, 'requires': requires, 'colors': colors,
            'description': description or f'{label} for your campus avatar.'}


V1_ITEMS = [
    item('basic_tee', 'top', 'T-shirt', 'Top_tee', V1_BASIC),
    item('basic_shirt', 'top', 'Shirt', 'Top_shirt', V1_BASIC),
    item('basic_hoodie', 'top', 'Hoodie', 'Top_hoodie', V1_BASIC),
    item('basic_jacket', 'top', 'Jacket', 'Top_jacket', V1_BASIC),
    item('jeans', 'bottom', 'Jeans', 'Bottom_pants', [swatch('denim', '#345675'), V1_BLACK]),
    item('chinos', 'bottom', 'Chinos', 'Bottom_pants', [swatch('sand', '#BFA680'), V1_BLACK]),
    item('shorts', 'bottom', 'Shorts', 'Bottom_shorts', [V1_BLACK, swatch('sand', '#BFA680')]),
    item('skirt', 'bottom', 'Skirt', 'Bottom_skirt', [V1_BLACK, V1_PURPLE]),
    item('sneakers', 'shoes', 'Sneakers', 'Shoes_sneakers', [V1_WHITE, V1_BLACK]),
    item('loafers', 'shoes', 'Loafers', 'Shoes_loafers', [V1_BLACK, swatch('brown', '#624635')]),
    item('glasses', 'accessory', 'Glasses', 'Acc_glasses', [V1_BLACK]),
    item('cap', 'accessory', 'Cap', 'Acc_cap', [V1_BLACK, V1_WHITE, V1_PURPLE]),
    item('nthu_hoodie', 'top', 'NTHU hoodie', 'Top_hoodie', [V1_PURPLE, V1_WHITE],
         nthu=True, printed=True),
    item('nthu_dept_jacket', 'top', 'NTHU department jacket', 'Top_jacket', [V1_PURPLE, V1_BLACK],
         nthu=True, printed=True),
    item('nthu_jersey', 'top', 'NTHU jersey', 'Top_tee', [V1_PURPLE, V1_WHITE],
         nthu=True, printed=True),
    item('nthu_tee', 'top', 'NTHU T-shirt', 'Top_tee', [V1_PURPLE, V1_WHITE],
         nthu=True, printed=True),
    item('nthu_grad_gown', 'top', 'NTHU graduation gown', 'Top_gown', [V1_BLACK, V1_PURPLE],
         nthu=True, hides_bottom=True),
    item('nthu_grad_cap', 'accessory', 'NTHU graduation cap', 'Acc_gradcap', [V1_BLACK, V1_PURPLE],
         nthu=True, requires='nthu_grad_gown'),
]
V1_ITEM_BY_ID = {entry['id']: entry for entry in V1_ITEMS}
V1_SKINS = [swatch(f'tone_{i}', color, f'Skin tone {i}') for i, color in enumerate(
    ('#F5DCC8', '#E8BE9B', '#CA946E', '#A76F4E', '#794D37', '#513429'), 1)]
V1_HAIR_COLORS = [V1_BLACK | {'color': '#242126'}, swatch('brown', '#69432E'),
               swatch('blonde', '#CEAD68'), swatch('silver', '#B9BAC2')]
V1_HAIR_STYLES = [{'id': style, 'label': style.title(), 'mesh': 'Hair_' + style}
               for style in ('short', 'long', 'bun', 'buzz')]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Swatch(StrictModel):
    id: str
    label: str
    color: str
    accent: str | None = None
    rarity: Literal["Common", "Rare", "Epic", "Legendary", "Seasonal"] = "Common"



class Hair(StrictModel):
    style: str = Field(max_length=40)
    color: str = Field(max_length=40)


class Equipped(StrictModel):
    item: str = Field(max_length=40)
    color: str = Field(max_length=40)


class Eyes(StrictModel):
    color: str = Field(max_length=40)



class V1Sliders(StrictModel):
    shoulders: int = Field(ge=0, le=100, strict=True)
    chest: int = Field(ge=0, le=100, strict=True)
    waist: int = Field(ge=0, le=100, strict=True)
    hips: int = Field(ge=0, le=100, strict=True)
    legs: int = Field(ge=0, le=100, strict=True)
    build: int = Field(ge=0, le=100, strict=True)


class V1BodyInput(V1Sliders):
    height_cm: int = Field(ge=145, le=200, strict=True)
    height: int = Field(default=0, ge=0, le=100, strict=True)


class V1Clothing(StrictModel):
    top: Equipped
    bottom: Equipped | None
    shoes: Equipped
    accessory: Equipped | None = None


class V1AppearanceInput(StrictModel):
    body: V1BodyInput
    skin: str = Field(max_length=40)
    hair: Hair
    outfit: V1Clothing
    pose: Literal['Standing', 'Wave', 'Idle'] = 'Standing'
    revision: int = Field(ge=0, strict=True)

    @model_validator(mode='after')
    def validate_catalog(self):
        if self.skin not in {s['id'] for s in V1_SKINS}:
            raise ValueError('Choose a skin tone from the catalog')
        if self.hair.style not in {s['id'] for s in V1_HAIR_STYLES}:
            raise ValueError('Choose a hair style from the catalog')
        if self.hair.color not in {s['id'] for s in V1_HAIR_COLORS}:
            raise ValueError('Choose a hair color from the catalog')
        selected = self.outfit.model_dump()
        for slot, equipped in selected.items():
            if equipped is None:
                continue
            entry = V1_ITEM_BY_ID.get(equipped['item'])
            if entry is None or entry['slot'] != slot:
                raise ValueError(f'Choose a catalog item for the {slot} slot')
            if equipped['color'] not in {c['id'] for c in entry['colors']}:
                raise ValueError(f'Choose a catalog color for {entry["label"]}')
            if entry['requires'] and not any(
                other and other['item'] == entry['requires'] for other in selected.values()
            ):
                raise ValueError(f'{entry["label"]} requires {entry["requires"]}')
        hides = V1_ITEM_BY_ID[self.outfit.top.item]['hides_bottom']
        if hides != (self.outfit.bottom is None):
            raise ValueError('Bottom must be null exactly when the top hides the bottom')
        return self

    def appearance_value(self):
        value = self.model_dump(exclude={'revision'})
        value['body']['height'] = round((self.body.height_cm - 145) / 55 * 100)
        return value


class LegacyAppearanceInput(StrictModel):
    palette: Literal['original', 'forest', 'amber']
    pose: Literal['Standing', 'Wave', 'Idle'] = 'Standing'
    revision: int = Field(ge=0, strict=True)


MODEL_ID = 'bite_avatar_v3'
MORPHS = ('width', 'head', 'proportions')
Pose = Literal['Idle', 'Wave', 'Cheer']
BodyType = Literal['male', 'female']
BodySet = Literal['boy', 'girl', 'both']
BODY_SETS = {'male': 'boy', 'female': 'girl'}
Rarity = Literal['Common', 'Rare', 'Epic', 'Legendary', 'Seasonal']
Slot = Literal['top', 'neck', 'outer', 'bottom', 'dress', 'legwear', 'shoes']
SLOTS = ('top', 'neck', 'outer', 'bottom', 'dress', 'legwear', 'shoes')
Point = Literal['head', 'face', 'neck', 'back', 'waist', 'hand', 'tail']
POINTS = ['head', 'face', 'neck', 'back', 'waist', 'hand', 'tail']
MAX_ACCESSORIES = 4
SPECIAL = {'collection': 'special', 'rarity': 'Legendary'}
WHITE = swatch('white', '#FFFFFF')
BLACK = swatch('black', '#25242A')
PURPLE = swatch('purple', '#6B2C91', 'Tsinghua purple', '#FFFFFF')
BROWN = swatch('brown', '#7A5238')
BASIC = [WHITE, BLACK, swatch('grey', '#9CA3AF'), swatch('navy', '#24364B'),
         swatch('forest', '#24664E'), swatch('amber', '#EFB32F'),
         swatch('terracotta', '#BD6951'), swatch('pink', '#E8A6B9')]
GREY, NAVY, FOREST, PINK = BASIC[2], BASIC[3], BASIC[4], BASIC[7]
CREAM = swatch('cream', '#F6EFD8')
SKY = swatch('sky', '#CFE0F2')
LILAC = swatch('lilac', '#8C83D6')
SAND = swatch('sand', '#BFA680')
DENIM = swatch('denim', '#7D93BE')
SKINS = V1_SKINS
FACES = [{'id': name, 'label': name.title(), 'icon': 'face_' + name,
          'mesh': 'Face_' + name, 'set': group}
         for group, names in [('boy', ('bright', 'grin', 'cool', 'wink', 'sleepy')),
                              ('girl', ('sweet', 'joy', 'sparkle', 'cheeky', 'shy'))]
         for name in names]
FACES += [
    {'id': name, 'label': label, 'icon': 'face_' + name, 'mesh': 'Face_' + name,
     'fallback_icon': 'face_' + fallback, 'set': body_set, **SPECIAL}
    for name, label, body_set, fallback in [
        ('sorcerer', 'Sorcerer', 'boy', 'bright'), ('curse_king', 'Curse King', 'boy', 'cool'),
        ('vessel', 'Rookie', 'boy', 'grin'), ('black_swordsman', 'Swordsman', 'boy', 'cool'),
        ('flash_knight', 'Knight', 'girl', 'sweet'),
    ]
]
FACE_BY_ID = {face['id']: face for face in FACES}
# Frozen v3 hair/color indices: append only.
HAIR_STYLES = [{'id': name, 'label': label, 'mesh': 'Hair_' + name,
                'icon': 'hair_' + name, 'set': group}
               for group, entries in [
                   ('boy', [('short', 'Short'), ('messy', 'Wolf cut'), ('part', 'Curtain part')]),
                   ('girl', [('bob', 'Bob'), ('long', 'Long'), ('twintails', 'Twin tails'),
                             ('bun', 'High bun')])]
               for name, label in entries]
HAIR_STYLES += [
    {'id': name, 'label': label, 'mesh': 'Hair_' + name, 'icon': 'hair_' + name,
     'fallback_icon': 'hair_' + fallback, 'set': body_set, **SPECIAL}
    for name, label, body_set, fallback in [
        ('sorcerer', 'Sorcerer sweep', 'boy', 'messy'),
        ('curse_king', 'King’s spikes', 'boy', 'messy'),
        ('vessel', 'Rookie crop', 'boy', 'short'),
        ('black_swordsman', 'Swordsman fringe', 'boy', 'part'),
        ('flash_knight', 'Knight’s braid', 'girl', 'long'),
    ]
]
HAIR_STYLES += [
    {'id': 'knight_long', 'label': 'Braided long', 'mesh': 'Hair_knight_long',
     'icon': 'hair_knight_long', 'fallback_icon': 'hair_long', 'set': 'both'},
    {'id': 'swept_spiky', 'label': 'Swept spikes', 'mesh': 'Hair_swept_spiky',
     'icon': 'hair_swept_spiky', 'fallback_icon': 'hair_messy', 'set': 'both'},
]
HAIR_BY_ID = {style['id']: style for style in HAIR_STYLES}
HAIR_COLORS = [BLACK | {'color': '#242126'}, swatch('brown', '#69432E'),
               swatch('blonde', '#CEAD68'), swatch('silver', '#B9BAC2'),
               swatch('auburn', '#94442B'), swatch('white', '#EDEBF2'),
               swatch('rose', '#E7A1B0'), swatch('chestnut', '#7A4A2E')]
EYE_COLORS = [swatch('brown', '#5A3A2E'), swatch('black', '#2A2228'),
              swatch('hazel', '#8A6A3C'), swatch('blue', '#4F7FB8'),
              swatch('green', '#5E8F55'), swatch('violet', '#7D63B8')]


def clothing_item(identifier, slot, label, meshes, tint, colors, *, nthu=False,
                  requires=None, body_set='both'):
    return {'id': identifier, 'slot': slot, 'label': label,
            'collection': 'nthu' if nthu else 'basic', 'meshes': meshes, 'tint': tint,
            'colors': colors, 'icon': 'item_' + identifier, 'rarity': 'Common', 'set': body_set,
            'description': f'{label} for your campus avatar.', 'requires': requires}


# Frozen v3 catalog order, also used by code version 7: append only.
ITEMS = [
    clothing_item('tee', 'top', 'T-shirt', ['Top_tee'],
                  {'Top': 'color', 'TopAccent': 'accent'}, BASIC),
    clothing_item('shirt', 'top', 'Shirt', ['Top_shirt'],
                  {'Top': 'color', 'TopAccent': 'accent', 'Button': '#F2EFE8'},
                  [WHITE, SKY, swatch('pink', '#F4D6DF'), BLACK]),
    clothing_item('hoodie', 'top', 'NTHU hoodie', ['Top_hoodie'],
                  {'Top': 'color', 'TopAccent': 'accent', 'Print': 'print'},
                  BASIC + [CREAM, PURPLE], nthu=True),
    clothing_item('stripe_knit', 'top', 'Striped knit', ['Top_stripe'],
                  {'TopStripe': 'color'}, [WHITE, CREAM, SKY, swatch('pink', '#F4D6DF')]),
    clothing_item('cardigan', 'top', 'Cardigan', ['Top_cardigan'],
                  {'TopKnit': 'color', 'Button': '#F2EFE8'},
                  [LILAC, CREAM, swatch('pink', '#F4D6DF'), swatch('sage', '#9DB89A'), NAVY]),
    clothing_item('tie', 'neck', 'Tie', ['Neck_tie'], {'Tie': 'color'},
                  [swatch('wine', '#8E2B3E'), NAVY, BLACK, PURPLE],
                  requires={'slot': 'top', 'items': ['shirt']}),
    clothing_item('blazer', 'outer', 'Blazer', ['Outer_blazer'],
                  {'Outer': 'color', 'OuterTrim': 'accent', 'DetailDark': '#2B2630'},
                  [BLACK | {'accent': '#5468B0'}, NAVY, GREY, CREAM]),
    clothing_item('varsity', 'outer', 'Varsity jacket', ['Outer_varsity'],
                  {'Outer': 'color', 'OuterRib': 'accent', 'OuterAccent': '#F4F1EA',
                   'DetailWhite': '#FFFFFF'},
                  [PURPLE | {'accent': '#3E2466'}, NAVY, BLACK, FOREST], nthu=True),
    clothing_item('pleated_skirt', 'bottom', 'Pleated skirt', ['Bottom_pleated'],
                  {'Bottom': 'color'}, [swatch('grey', '#6E6B78'), BLACK, NAVY, PURPLE, PINK],
                  body_set='girl'),
    clothing_item('ruffle_skirt', 'bottom', 'Ruffle skirt', ['Bottom_ruffle'],
                  {'Bottom': 'color'}, [BLACK, WHITE, PINK, LILAC], body_set='girl'),
    clothing_item('wide_pants', 'bottom', 'Wide pants', ['Bottom_wide'],
                  {'Bottom': 'color'}, [BLACK, DENIM, GREY, CREAM, NAVY]),
    clothing_item('straight_pants', 'bottom', 'Straight pants', ['Bottom_straight'],
                  {'Bottom': 'color', 'BottomAccent': 'accent'},
                  [BLACK | {'color': '#1B1B22'}, NAVY | {'color': '#1E2340'}, GREY, SAND]),
    clothing_item('cargo_pants', 'bottom', 'Cargo pants', ['Bottom_cargo'],
                  {'Bottom': 'color', 'BottomAccent': 'accent'},
                  [swatch('khaki', '#6E6A4E', accent='#5F5B43'),
                   BLACK | {'accent': '#201F25'}, GREY | {'accent': '#858D9C'},
                   SAND | {'accent': '#A68F6D'}]),
    clothing_item('shorts', 'bottom', 'Shorts', ['Bottom_shorts'],
                  {'Bottom': 'color'}, [NAVY, BLACK, DENIM, SAND]),
    clothing_item('starry_dress', 'dress', 'Starry dress', ['Dress_starry'],
                  {'Dress': 'color', 'DressBow': 'accent', 'DressAccent': '#E9ECF8'},
                  [swatch('night', '#27306B', accent='#1E2558'), PURPLE, BLACK, PINK],
                  body_set='girl'),
    clothing_item('tights', 'legwear', 'Tights', ['Legs_tights'],
                  {'Legwear': 'color'}, [swatch('black', '#2C2830'), GREY, WHITE]),
    clothing_item('leg_warmers', 'legwear', 'Leg warmers', ['Legs_warmers'],
                  {'Legwear2': 'color'}, [swatch('cream', '#F7F4EE'), GREY, PINK, BLACK]),
    clothing_item('tights_warmers', 'legwear', 'Tights and warmers',
                  ['Legs_tights', 'Legs_warmers'],
                  {'Legwear': 'color', 'Legwear2': 'accent'},
                  [BLACK | {'accent': '#F7F4EE'}, GREY | {'accent': '#FFFFFF'}]),
    clothing_item('sneakers', 'shoes', 'Sneakers', ['Shoes_sneakers'],
                  {'Shoes': 'color', 'ShoesAccent': 'accent', 'DetailWhite': '#FFFFFF'},
                  [WHITE, BLACK, GREY, PURPLE]),
    clothing_item('high_tops', 'shoes', 'High tops', ['Shoes_hightops'],
                  {'Shoes': 'color', 'ShoesAccent': 'accent', 'DetailWhite': '#FFFFFF'},
                  [WHITE, BLACK, NAVY, PURPLE]),
    clothing_item('boots', 'shoes', 'Boots', ['Shoes_boots'],
                  {'Shoes': 'color', 'ShoesAccent': 'accent'},
                  [WHITE, swatch('black', '#1B1B22', accent='#1B1B22'), BROWN]),
    clothing_item('loafers', 'shoes', 'Loafers', ['Shoes_loafers'],
                  {'Shoes': 'color', 'ShoesAccent': 'accent'},
                  [BLACK | {'accent': '#1B1B22'}, BROWN]),
]
KNIGHT_WHITE = swatch('white', '#FFF5FF')
KNIGHT_TRIM = {'SpecialCloth': 'color', 'SpecialTrim': '#B83E45'}
ITEMS += [
    clothing_item(identifier, slot, label, [mesh], tint, [color], body_set=body_set)
    | SPECIAL | {'fallback_icon': 'item_' + fallback}
    for identifier, slot, label, mesh, tint, color, body_set, fallback in [
        ('sorcerer_coat', 'outer', 'High-collar coat', 'Outer_sorcerer',
         {'SpecialCoat': 'color', 'SpecialSash': '#363B59'},
         swatch('navy', '#1E2340'), 'boy', 'blazer'),
        ('curse_robe', 'dress', 'Sashed robe', 'Dress_curse_robe',
         {'SpecialRobe': 'color', 'SpecialSash': '#25242A', 'SpecialTrim': '#D9CFBE',
          'DetailDark': '#48434C'},
         WHITE | {'color': '#F2EEE6'}, 'boy', 'starry_dress'),
        ('vessel_jacket', 'outer', 'Rookie jacket', 'Outer_vessel',
         {'SpecialCoat': 'color', 'SpecialTrim': '#A63D4D',
          'SpecialSash': '#323857', 'SpecialMetal': '#EFC98A', 'DetailDark': '#702736'},
         NAVY | {'color': '#1E2340'}, 'boy', 'varsity'),
        ('black_coat', 'outer', 'Swordsman coat', 'Outer_black_coat',
         {'SpecialCoat': 'color', 'SpecialSash': '#33313C', 'SpecialTrim': '#9EA3AD',
          'SpecialMetal': '#7C818C', 'DetailDark': '#232329'},
         BLACK | {'color': '#15151A'}, 'boy', 'blazer'),
        ('white_knight_dress', 'dress', 'Knight dress', 'Dress_white_knight',
         KNIGHT_TRIM | {'SpecialMetal': '#D2C8D7'}, KNIGHT_WHITE, 'girl', 'starry_dress'),
        ('knight_socks', 'legwear', 'Knight socks', 'Legs_knight_socks',
         KNIGHT_TRIM, KNIGHT_WHITE, 'girl', 'tights'),
        ('knight_boots', 'shoes', 'Knight boots', 'Shoes_knight_boots',
         KNIGHT_TRIM, KNIGHT_WHITE, 'girl', 'boots'),
        ('swordsman_boots', 'shoes', 'Swordsman boots', 'Shoes_swordsman_boots',
         {'Shoes': 'color', 'ShoesAccent': '#111116', 'SpecialMetal': '#7C818C'},
         BLACK | {'color': '#1B1B22'}, 'boy', 'boots'),
    ]
]
ITEMS += [
    clothing_item('nthu_puffer', 'outer', 'NTHU puffer jacket', ['Outer_nthu_puffer'],
                  {'PufferShell': 'color', 'PufferRib': 'accent'},
                  [PURPLE | {'accent': '#44265F'}, NAVY, FOREST, CREAM], nthu=True)
    | {'rarity': 'Epic', 'fallback_icon': 'item_varsity'},
    clothing_item('chef_apron', 'outer', 'Chef apron set', ['Outer_chef_apron'],
                  {'ApronCanvas': 'color', 'ApronBinding': 'accent'},
                  [swatch('paprika', '#AC4137', accent='#692D2D'), FOREST, NAVY, SAND])
    | {'rarity': 'Epic', 'fallback_icon': 'item_hoodie'},
]
LEGACY_BODY_ONLY = {'pleated_skirt', 'ruffle_skirt', 'starry_dress'}

# Append colorways only: existing code-v7 indices and Common ownership stay stable.
PROGRESSION_COLORS = {
    'stripe_knit': [swatch('tomato', '#C4473D', rarity='Rare'),
                    swatch('forest', '#24664E', rarity='Rare')],
    'varsity': [swatch('cyan', '#3BE8D0', rarity='Rare'),
                swatch('tomato', '#C4473D', rarity='Rare')],
    'hoodie': [swatch('night_market_neon', '#17122B', 'Night Market neon', '#FFC531',
                      rarity='Epic'),
               swatch('pair_neon', '#231B3D', 'Pair neon', '#3BE8D0', rarity='Epic'),
               swatch('golden', '#EFB32F', 'Golden', '#FFFFFF', rarity='Legendary'),
               swatch('seasonal_2026_11', '#FF5FA2', 'November lantern', '#FFC531',
                      rarity='Seasonal'),
               swatch('seasonal_2026_12', '#3BE8D0', 'December lantern', '#F5EBDD',
                      rarity='Seasonal')],
    'tee': [swatch('shuimu_stamp', '#F5EBDD', 'Shuimu stamp', '#6B2C91', rarity='Epic')],
    'blazer': [swatch('golden', '#EFB32F', 'Golden', '#FFFFFF', rarity='Legendary')],
    'tie': [swatch('golden', '#EFB32F', 'Golden', rarity='Legendary')],
}
SHOP_COLORS = {
    'tee': [swatch('mint', '#9ED9C0')],
    'shirt': [swatch('butter', '#F3E3A0')],
    'cardigan': [swatch('mocha', '#8B6B58')],
    'blazer': [swatch('burgundy', '#7A2638', rarity='Rare'),
               swatch('midnight_rose', '#3B1F4A', 'Midnight rose', '#FF9EC4', rarity='Epic')],
    'sneakers': [swatch('sunset', '#F28C4A', rarity='Rare')],
    'hoodie': [swatch('ocean', '#2F6FA8', 'Ocean', '#FFFFFF', rarity='Rare')],
    'varsity': [swatch('aurora', '#2C2F6B', 'Aurora', '#7CF0D0', rarity='Epic')],
}
for _item in ITEMS:
    # BASIC is shared by some items; make a fresh list before appending.
    _item['colors'] = _item['colors'] + PROGRESSION_COLORS.get(_item['id'], []) + SHOP_COLORS.get(_item['id'], [])
ITEM_BY_ID = {entry['id']: entry for entry in ITEMS}
# Frozen v8 accessory indices: append only.
ACCESSORIES = [
    {'id': identifier, 'point': point, 'label': label, 'mesh': mesh,
     'tint': tint, 'colors': [color], 'icon': 'item_' + identifier,
     'fallback_icon': 'item_' + fallback, 'description': f'{label} for your campus avatar.',
     **SPECIAL}
    for identifier, point, label, mesh, tint, color, fallback in [
        ('blindfold', 'face', 'Blindfold', 'Acc_blindfold',
         {'DetailDark': 'color'}, BLACK | {'color': '#1B1B22'}, 'tie'),
        ('curse_marks', 'face', 'Curse marks', 'Acc_curse_marks',
         {'SpecialCloth': 'color'}, BLACK, 'tie'),
        ('black_sword', 'back', 'Black sword', 'Acc_black_sword',
         {'SpecialCoat': '#202027', 'SpecialSash': 'color', 'SpecialMetal': '#7C818C',
          'DetailDark': '#33313C'},
         BLACK, 'blazer'),
        ('rapier', 'waist', 'Rapier', 'Acc_rapier',
         {'SpecialMetal': 'color', 'SpecialTrim': KNIGHT_TRIM['SpecialTrim']},
         swatch('silver', '#C2C6D0'), 'tie'),
    ]
]
ACCESSORIES.append({
    'id': 'bubble_tea_beanie', 'point': 'head', 'label': 'Bubble-tea beanie',
    'mesh': 'Acc_bubble_tea_beanie', 'tint': {'TeaKnit': 'color', 'TeaCuff': 'accent'},
    'colors': [swatch('milk_tea', '#DAB080', 'Milk tea', '#E9CCA5'),
               swatch('taro', '#B398CC'), swatch('matcha', '#A8B980'), PINK],
    'icon': 'item_bubble_tea_beanie', 'fallback_icon': 'item_tie',
    'collection': 'special', 'rarity': 'Epic',
    'description': 'A knit bubble-tea beanie with pearl bobbles and a straw pom.',
})
RETIRED_ACCESSORIES = {'curse_marks'}
ACCESSORY_BY_ID = {
    entry['id']: entry for entry in ACCESSORIES if entry['id'] not in RETIRED_ACCESSORIES}
# Hidden Specials stay in the catalog (same position) so old looks and outfit codes decode.
HIDDEN_SPECIALS = {'sorcerer', 'curse_king', 'vessel', 'sorcerer_coat', 'curse_robe',
                   'vessel_jacket', 'blindfold'}
for _entry in [*FACES, *HAIR_STYLES, *ITEMS, *ACCESSORIES]:
    if _entry['id'] in HIDDEN_SPECIALS:
        _entry['retired'] = True


def active_accessories(entries):
    return [entry for entry in entries if entry['item'] not in RETIRED_ACCESSORIES]


def wrong_body(entry, body_type):
    return entry['set'] not in ('both', BODY_SETS[body_type])


def body_error(entry):
    return f'{entry["label"]} is only available for the {entry["set"].title()} body.'


def legacy_body_error(value, previous_looks):
    # v3 permitted these garments on either body. Preserve an owner's existing selections.
    for slot, selected in value['clothing'].items():
        if not selected or selected['item'] not in LEGACY_BODY_ONLY:
            continue
        entry = ITEM_BY_ID[selected['item']]
        if wrong_body(entry, value['body_type']) and not any(
            old.get('body_type') == value['body_type']
            and (old.get('clothing', {}).get(slot) or {}).get('item') == selected['item']
            for old in previous_looks
        ):
            return body_error(entry)
    return None


def previous_looks(appearance):
    slots = appearance.get('saved_outfits', [])
    return [appearance, *(saved['outfit'] for saved in slots if saved)]



class Sliders(StrictModel):
    width: int = Field(ge=0, le=100, strict=True)
    head: int = Field(ge=0, le=100, strict=True)
    proportions: int = Field(ge=0, le=100, strict=True)


class BodyInput(Sliders):
    height_cm: int = Field(ge=145, le=200, strict=True)


class Body(Sliders):
    height_cm: int | None = Field(ge=145, le=200, strict=True)
    height: int = Field(ge=0, le=100, strict=True)


class Garment(Equipped):
    accent: str | None = Field(default=None, max_length=40)

    @model_serializer(mode='wrap')
    def omit_absent_accent(self, serialize):
        value = serialize(self)
        if self.accent is None:
            value.pop('accent', None)
        return value


class Clothing(StrictModel):
    top: Garment | None
    neck: Garment | None
    outer: Garment | None
    bottom: Garment | None
    dress: Garment | None
    legwear: Garment | None
    shoes: Garment


class EquippedAccessory(Equipped):
    point: Point


class AvatarLook(StrictModel):
    body_type: BodyType
    skin: str = Field(max_length=40)
    face: str = Field(max_length=40)
    hair: Hair
    eyes: Eyes
    clothing: Clothing
    accessories: list[EquippedAccessory] = Field(max_length=MAX_ACCESSORIES)

    @model_validator(mode='after')
    def validate_catalog(self):
        for selected, choices, label in [
            (self.skin, SKINS, 'skin tone'), (self.face, FACES, 'face'),
            (self.hair.style, HAIR_STYLES, 'hair style'),
        ]:
            if selected not in {s['id'] for s in choices}:
                raise ValueError(f'Choose a {label} from the catalog')
        self.hair.color = selected_color(self.hair.color, HAIR_COLORS, 'hair color')
        self.eyes.color = selected_color(self.eyes.color, EYE_COLORS, 'eye color')
        for style in (HAIR_BY_ID[self.hair.style], FACE_BY_ID[self.face]):
            if style.get('collection') == 'special' and wrong_body(style, self.body_type):
                raise ValueError(body_error(style))
        points = set()
        for selected in self.accessories:
            entry = ACCESSORY_BY_ID.get(selected.item)
            if entry is None:
                if selected.item in RETIRED_ACCESSORIES:
                    raise ValueError('This accessory has been retired')
                raise ValueError('Choose an accessory from the catalog')
            if selected.point != entry['point']:
                raise ValueError(f'{entry["label"]} belongs on the {entry["point"]}')
            if selected.point in points:
                raise ValueError(f'Wear only one accessory on the {selected.point}')
            selected.color = selected_color(selected.color, entry['colors'], 'color')
            points.add(selected.point)
        clothes = self.clothing
        if clothes.dress is not None:
            if any(getattr(clothes, slot) is not None for slot in ('top', 'bottom', 'neck')):
                raise ValueError('A dress requires top, bottom and neck to be null')
        elif clothes.top is None or clothes.bottom is None:
            raise ValueError('Choose both a top and a bottom, or choose a dress')
        for slot in SLOTS:
            selected = getattr(clothes, slot)
            if selected is None:
                continue
            entry = ITEM_BY_ID.get(selected.item)
            if entry is None or entry['slot'] != slot:
                raise ValueError(f'Choose a catalog item for the {slot} slot')
            if entry['collection'] == 'special' and wrong_body(entry, self.body_type):
                raise ValueError(body_error(entry))
            selected.color = selected_color(selected.color, entry['colors'], 'color')
            if selected.accent is not None:
                if not selected.color.startswith('#') or 'accent' not in entry['tint'].values():
                    raise ValueError('Accent color requires a custom base and an accent material')
                selected.accent = checked_hex(selected.accent, 'custom accent color')
            requires = entry['requires']
            if requires:
                other = getattr(clothes, requires['slot'])
                if other is None or other.item not in requires['items']:
                    raise ValueError(f'{entry["label"]} requires {requires["slot"]} '
                                     f'to be one of: {", ".join(requires["items"])}')
        return self


class AppearanceInput(AvatarLook):
    body: BodyInput
    pose: Pose = 'Idle'
    revision: int = Field(ge=0, strict=True)

    def appearance_value(self):
        value = self.model_dump(exclude={'revision'})
        value['model_id'] = MODEL_ID
        value['body']['height'] = round((self.body.height_cm - 145) / 55 * 100)
        return value


class Appearance(AvatarLook):
    model_id: Literal['bite_avatar_v3'] = MODEL_ID
    body: Body
    pose: Pose = 'Idle'
    revision: int = Field(ge=0, strict=True)


class Outfit(AvatarLook):
    """Portable visual choices; height, pose and revision are deliberately absent."""
    model_id: Literal['bite_avatar_v3'] = MODEL_ID
    body: Sliders


def default_outfit(body_type='male'):
    female = body_type == 'female'
    return {
        'model_id': MODEL_ID, 'body_type': body_type,
        'body': {name: 50 for name in MORPHS},
        'skin': 'tone_2' if female else 'tone_3', 'face': 'sweet' if female else 'bright',
        'hair': {'style': 'bob' if female else 'short', 'color': 'brown' if female else 'black'},
        'eyes': {'color': 'brown'},
        'clothing': {
            'top': {'item': 'shirt' if female else 'tee', 'color': 'white'},
            'neck': {'item': 'tie', 'color': 'wine'} if female else None, 'outer': None,
            'bottom': {'item': 'pleated_skirt' if female else 'wide_pants',
                       'color': 'grey' if female else 'black'},
            'dress': None, 'legwear': None,
            'shoes': {'item': 'high_tops' if female else 'sneakers', 'color': 'white'}},
        'accessories': [],
    }


def default_value(body_type='male'):
    result = default_outfit(body_type)
    result['body'].update(height_cm=170, height=45)
    result['pose'] = 'Idle'
    return result


def convert_legacy(value, *, portable=False):
    """Keep body/skin/hair colour; reset removed looks to the body's v3 default."""
    body_type = value.get('body_type', 'male')
    result = default_outfit(body_type) if portable else default_value(body_type)
    old_body = value.get('body', {})
    for name in MORPHS:
        old_name = {'width': 'build', 'proportions': 'legs'}.get(name, name)
        result['body'][name] = old_body.get(name, old_body.get(old_name, 50))
    if not portable:
        cm = old_body.get('height_cm', 170)
        result['body'].update(height_cm=cm, height=round((cm - 145) / 55 * 100))
    result['skin'] = value.get('skin', result['skin'])
    result['hair']['color'] = value.get('hair', {}).get('color', result['hair']['color'])
    return result


def normalized_value(value, model_id=None, *, portable=False):
    # Private saved slots never belong to an Appearance response.
    clean = {k: deepcopy(v) for k, v in value.items() if k != 'saved_outfits'}
    # v2 JSON often omitted model_id; all v3 saves include it. Portable slots may
    # also be untagged, so the new required clothing slots disambiguate them.
    current = clean.get('model_id', model_id)
    if current == MODEL_ID or (current is None and 'neck' in clean.get('clothing', {})
                               and 'legwear' in clean.get('clothing', {})):
        if 'accessories' in clean:
            clean['accessories'] = active_accessories(clean['accessories'])
        return clean
    return convert_legacy(clean, portable=portable)


class CatalogOption(StrictModel):
    id: str
    label: str


class FaceOption(CatalogOption):
    icon: str
    mesh: str
    set: Literal['boy', 'girl']
    collection: Literal['special'] | None = None
    rarity: Rarity | None = None
    fallback_icon: str | None = None
    retired: bool = False


class HairStyle(FaceOption):
    set: BodySet


class BodyTypeOption(CatalogOption):
    id: BodyType
    asset: Literal['boy', 'girl']
    default: Outfit


class HairCatalog(StrictModel):
    styles: list[HairStyle]
    colors: list[Swatch]


class EyeCatalog(StrictModel):
    colors: list[Swatch]


class Requirement(StrictModel):
    slot: Slot
    items: list[str]


class CatalogItem(CatalogOption):
    rarity: Rarity = 'Common'
    slot: Slot
    set: BodySet
    collection: Literal['basic', 'nthu', 'special']
    fallback_icon: str | None = None
    retired: bool = False
    meshes: list[str]
    tint: dict[str, str]
    icon: str
    colors: list[Swatch]
    description: str
    requires: Requirement | None


class HeightRange(StrictModel):
    min: int
    max: int
    default: int


class SliderOption(CatalogOption):
    id: Literal['width', 'head', 'proportions']
    default: int


class SlotOption(CatalogOption):
    id: Slot
    required: bool


class BodyCatalog(StrictModel):
    height_cm: HeightRange
    sliders: list[SliderOption]


class AccessoryItem(CatalogOption):
    point: Point
    collection: Literal['special']
    rarity: Rarity
    mesh: str
    tint: dict[str, str]
    icon: str
    fallback_icon: str
    retired: bool = False
    colors: list[Swatch]
    description: str


class SpecialOutfit(CatalogOption):
    set: BodySet
    collection: Literal['special']
    rarity: Rarity
    skin: str
    face: str
    eyes: Eyes
    hair: Hair
    clothing: Clothing
    accessories: list[EquippedAccessory] = Field(max_length=MAX_ACCESSORIES)


def special_outfit(identifier, label, body_set, hair, shoes, *,
                   face, eyes, skin='tone_1', accessories=(), shoe_accent=None, **clothes):
    clothing = dict.fromkeys(SLOTS) | clothes | {'shoes': shoes}
    equipped = {slot: {'item': selected[0], 'color': selected[1]} if selected else None
                for slot, selected in clothing.items()}
    if shoe_accent:
        equipped['shoes']['accent'] = shoe_accent
    return {
        'id': identifier, 'label': label, 'set': body_set, **SPECIAL,
        'skin': skin, 'face': face, 'eyes': {'color': eyes},
        'hair': {'style': hair[0], 'color': hair[1]},
        'clothing': equipped,
        'accessories': [{'item': item, 'color': ACCESSORY_BY_ID[item]['colors'][0]['id'],
                         'point': ACCESSORY_BY_ID[item]['point']} for item in accessories],
    }


PRESETS = [
    special_outfit('black_swordsman', 'Black Swordsman', 'boy',
                   ('black_swordsman', '#1B1B22'), ('swordsman_boots', 'black'),
                   face='black_swordsman', eyes='black',
                   top=('tee', 'black'), outer=('black_coat', 'black'),
                   bottom=('straight_pants', 'black'), accessories=('black_sword',)),
    special_outfit('lightning_knight', 'Lightning Knight', 'girl',
                   ('flash_knight', '#F0A868'), ('knight_boots', 'white'),
                   face='flash_knight', eyes='#C27A2C',
                   dress=('white_knight_dress', 'white'), legwear=('knight_socks', 'white'),
                   accessories=('rapier',)),
]


class AccessoryCatalog(StrictModel):
    points: list[Point]
    items: list[AccessoryItem]


class WardrobeCatalog(StrictModel):
    model_id: Literal['bite_avatar_v3'] = MODEL_ID
    version: Literal[3] = 3
    body_types: list[BodyTypeOption]
    body: BodyCatalog
    skins: list[Swatch]
    faces: list[FaceOption]
    hair: HairCatalog
    eyes: EyeCatalog
    slots: list[SlotOption]
    items: list[CatalogItem]
    accessories: AccessoryCatalog
    presets: list[SpecialOutfit]
    poses: list[Pose]


CATALOG = {
    'model_id': MODEL_ID, 'version': 3,
    'body_types': [{'id': body_type, 'label': label, 'asset': asset,
                    'default': default_outfit(body_type)}
                   for body_type, label, asset in [('male', 'Boy', 'boy'),
                                                  ('female', 'Girl', 'girl')]],
    'body': {'height_cm': {'min': 145, 'max': 200, 'default': 170},
             'sliders': [{'id': name, 'label': name.title(), 'default': 50} for name in MORPHS]},
    'skins': SKINS, 'faces': FACES, 'hair': {'styles': HAIR_STYLES, 'colors': HAIR_COLORS},
    'eyes': {'colors': EYE_COLORS},
    'slots': [{'id': name, 'label': name.title(), 'required': name == 'shoes'} for name in SLOTS],
    'items': ITEMS, 'accessories': {'points': POINTS, 'items': list(ACCESSORY_BY_ID.values())},
    'presets': PRESETS,
    'poses': ['Idle', 'Wave', 'Cheer'],
}
