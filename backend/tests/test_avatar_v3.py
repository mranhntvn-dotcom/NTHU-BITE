"""Approved v3 catalog, strict look validation and private height contract."""
import copy
import json
import struct
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.modules.club.avatar_catalog import AppearanceInput, Outfit, WardrobeCatalog

ITEM_IDS = [
    'tee', 'shirt', 'hoodie', 'stripe_knit', 'cardigan', 'tie', 'blazer', 'varsity',
    'pleated_skirt', 'ruffle_skirt', 'wide_pants', 'straight_pants', 'cargo_pants',
    'shorts', 'starry_dress', 'tights', 'leg_warmers', 'tights_warmers', 'sneakers',
    'high_tops', 'boots', 'loafers',
]
SLOT_IDS = ['top', 'neck', 'outer', 'bottom', 'dress', 'legwear', 'shoes']


def payload():
    return {
        'body_type': 'female',
        'body': {'height_cm': 165, 'width': 36, 'head': 62, 'proportions': 71},
        'skin': 'tone_2', 'face': 'sweet', 'hair': {'style': 'bob', 'color': 'brown'},
        'eyes': {'color': 'brown'},
        'clothing': {'top': {'item': 'shirt', 'color': 'white'},
                     'neck': {'item': 'tie', 'color': 'wine'}, 'outer': None,
                     'bottom': {'item': 'pleated_skirt', 'color': 'grey'},
                     'dress': None, 'legwear': None,
                     'shoes': {'item': 'high_tops', 'color': 'white'}},
        'accessories': [], 'pose': 'Idle', 'revision': 0,
    }


def test_catalog_frozen_shape_and_defaults(client, headers):
    response = client.get('/api/v1/club/wardrobe', headers=headers)
    assert response.status_code == 200, response.text
    catalog = response.json()
    assert catalog['model_id'] == 'bite_avatar_v3' and catalog['version'] == 3
    assert [i['id'] for i in catalog['items'][:len(ITEM_IDS)]] == ITEM_IDS
    assert [i['id'] for i in catalog['items'][len(ITEM_IDS):]] == [
        'sorcerer_coat', 'curse_robe', 'vessel_jacket', 'black_coat', 'white_knight_dress',
        'knight_socks', 'knight_boots', 'swordsman_boots', 'nthu_puffer', 'chef_apron']
    assert {i['id'] for i in catalog['items'] if i['set'] == 'girl'} == {
        'pleated_skirt', 'ruffle_skirt', 'starry_dress', 'white_knight_dress',
        'knight_socks', 'knight_boots'}
    assert [s['id'] for s in catalog['slots']] == SLOT_IDS
    assert [s['required'] for s in catalog['slots']] == [False] * 6 + [True]
    assert [f['id'] for f in catalog['faces']] == [
        'bright', 'grin', 'cool', 'wink', 'sleepy', 'sweet', 'joy', 'sparkle', 'cheeky', 'shy',
        'sorcerer', 'curse_king', 'vessel', 'black_swordsman', 'flash_knight']
    assert [f['set'] for f in catalog['faces']] == (
        ['boy'] * 5 + ['girl'] * 5 + ['boy'] * 4 + ['girl'])
    assert [s['id'] for s in catalog['hair']['styles']] == [
        'short', 'messy', 'part', 'bob', 'long', 'twintails', 'bun',
        'sorcerer', 'curse_king', 'vessel', 'black_swordsman', 'flash_knight',
        'knight_long', 'swept_spiky']
    sets = ['boy'] * 3 + ['girl'] * 4 + ['boy'] * 4 + ['girl'] + ['both'] * 2
    assert [s['set'] for s in catalog['hair']['styles']] == sets
    assert [c['id'] for c in catalog['hair']['colors']] == [
        'black', 'brown', 'blonde', 'silver', 'auburn', 'white', 'rose', 'chestnut']
    assert [(c['id'], c['color']) for c in catalog['eyes']['colors']] == [
        ('brown', '#5A3A2E'), ('black', '#2A2228'), ('hazel', '#8A6A3C'),
        ('blue', '#4F7FB8'), ('green', '#5E8F55'), ('violet', '#7D63B8')]
    assert catalog['accessories']['points'] == [
        'head', 'face', 'neck', 'back', 'waist', 'hand', 'tail']
    assert [(i['id'], i['point']) for i in catalog['accessories']['items']] == [
        ('blindfold', 'face'), ('black_sword', 'back'), ('rapier', 'waist'),
        ('bubble_tea_beanie', 'head')]
    assert catalog['poses'] == ['Idle', 'Wave', 'Cheer']
    assert catalog['body']['height_cm'] == {'min': 145, 'max': 200, 'default': 170}
    assert [s['id'] for s in catalog['body']['sliders']] == ['width', 'head', 'proportions']
    assert [(b['id'], b['label'], b['asset']) for b in catalog['body_types']] == [
        ('male', 'Boy', 'boy'), ('female', 'Girl', 'girl')]
    for entry in catalog['items']:
        assert entry['set'] in ('boy', 'girl', 'both')
        if entry['collection'] == 'special':
            assert entry['rarity'] == 'Legendary' and entry['fallback_icon']
        assert entry['meshes'] and entry['tint'] and entry['description']
        assert entry['icon'] == 'item_' + entry['id']
    for body in catalog['body_types']:
        look = Outfit.model_validate(body['default']).model_dump()
        assert look['body_type'] == body['id'] and look['model_id'] == 'bite_avatar_v3'
        assert look['body'] == {'width': 50, 'head': 50, 'proportions': 50}
        assert 'height_cm' not in look['body']
        if body['id'] == 'female':
            expected = payload()
            expected['body'] = look['body']
            expected.pop('pose')
            expected.pop('revision')
            assert look == {'model_id': 'bite_avatar_v3', **expected}
    current = client.get('/api/v1/club/avatar', headers=headers).json()
    assert current['model_id'] == 'bite_avatar_v3' and current['revision'] == 0
    assert current['face'] == 'bright' and current['skin'] == 'tone_3'
    assert current['hair'] == {'style': 'short', 'color': 'black'}
    assert current['clothing']['bottom'] == {'item': 'wide_pants', 'color': 'black'}
    assert current['body'] == {'height_cm': 170, 'height': 45, 'width': 50,
                               'head': 50, 'proportions': 50}
    with pytest.raises(ValidationError):
        WardrobeCatalog.model_validate({**catalog, 'extra': True})
    invalid = copy.deepcopy(catalog)
    invalid['items'][0]['mesh'] = 'obsolete'
    with pytest.raises(ValidationError):
        WardrobeCatalog.model_validate(invalid)


def test_catalog_meshes_and_tint_materials_exist_in_manifest():
    from app.modules.club.avatar_catalog import CATALOG
    root = Path(__file__).resolve().parents[2]
    paths = [root / 'apps/client/assets/avatar/bite-avatar-v3.json',
             root / '.cache/avatar-v3/bite-avatar-v3.json']
    path = next((p for p in paths if p.exists()), None)
    if path is None:
        pytest.skip('Avatar v3 manifest missing from both client assets and .cache/avatar-v3')
    manifest = json.loads(path.read_text())
    names = set(manifest['mesh_names'])
    meshes = {f['mesh'] for f in CATALOG['faces']} | {
        h['mesh'] for h in CATALOG['hair']['styles']}
    assert meshes <= names
    for item in CATALOG['items'] + CATALOG['accessories']['items']:
        assert set(item.get('meshes') or [item['mesh']]) <= names
        assert set(item['tint']) <= set(manifest['material_names'])


@pytest.mark.parametrize(('style', 'body'), [('knight_long', 'boy'), ('swept_spiky', 'girl')])
def test_new_hair_has_a_bundled_icon_and_round_trips_in_an_outfit_code(style, body):
    from app.modules.club.avatar_catalog import HAIR_BY_ID, default_outfit
    from app.modules.club.outfits import decode_code, encode_code

    body_type = 'male' if body == 'boy' else 'female'
    look = default_outfit(body_type)
    look['hair'] = {'style': style, 'color': '#815BA4'}
    assert decode_code(encode_code(look))['hair'] == look['hair']
    icon = Path(__file__).resolve().parents[2] / 'apps/client/assets/avatar/icons' / (
        HAIR_BY_ID[style]['icon'] + '.png')
    raw = icon.read_bytes()
    assert raw[:8] == b'\x89PNG\r\n\x1a\n' and len(raw) <= 40 * 1024
    assert raw[16:24] == b'\x00\x00\x01\x00' * 2


@pytest.mark.parametrize('body', ['male', 'female'])
@pytest.mark.parametrize(('item', 'color'), [
    ('nthu_puffer', 'purple'), ('bubble_tea_beanie', 'milk_tea'), ('chef_apron', 'paprika'),
])
def test_epic_wardrobe_item_round_trips_on_both_bodies(item, color, body):
    from app.modules.club.avatar_catalog import ACCESSORY_BY_ID, ITEM_BY_ID, default_outfit
    from app.modules.club.outfits import decode_code, encode_code

    look = default_outfit(body)
    look['clothing'].update(top={'item': 'tee', 'color': 'white'}, neck=None)
    picked = {'item': item, 'color': color}
    if item == 'bubble_tea_beanie':
        entry = ACCESSORY_BY_ID[item]
        look['accessories'] = [dict(picked, point='head')]
    else:
        entry = ITEM_BY_ID[item]
        look['clothing']['outer'] = picked
    validated = Outfit.model_validate(look).model_dump()
    assert decode_code(encode_code(validated)) == validated
    assert entry['rarity'] == 'Epic'
    assert 3 <= len(entry['colors']) <= 5
    assert color == entry['colors'][0]['id']
    icons = Path(__file__).resolve().parents[2] / 'apps/client/assets/avatar/icons'
    icon = icons / (entry['icon'] + '.png')
    raw = icon.read_bytes()
    assert raw[:8] == b'\x89PNG\r\n\x1a\n' and len(raw) <= 40 * 1024
    assert raw[16:24] == b'\x00\x00\x01\x00' * 2


def test_avatar_trousers_match_blender_01_fit():
    assets = Path(__file__).resolve().parents[2] / 'apps/client/assets/avatar'
    # Seat clearance and knee width difference measured from the BLENDER-01 GLBs.
    for body, waist, knee, seat_clearance, knee_difference in [
        ('boy', .604, .295, .011342, .012757),
        ('girl', .610, .342, .009027, .021577),
    ]:
        raw = (assets / f'bite-avatar-{body}.glb').read_bytes()
        size = int.from_bytes(raw[12:16], 'little')
        doc = json.loads(raw[20:20 + size])
        binary = raw[28 + size:]

        def half_width(mesh, at):
            item = next(m for m in doc['meshes'] if m['name'] == mesh)
            attr = item['primitives'][0]['attributes']['POSITION']
            view = doc['bufferViews'][doc['accessors'][attr]['bufferView']]
            start = view['byteOffset']
            points = struct.iter_unpack('<fff', binary[start:start + view['byteLength']])
            return max(abs(x) for x, y, _ in points if abs(y - at) < .018 and abs(x) < .16)

        seat = waist - .026
        actual_seat = half_width('Bottom_straight', seat) - half_width('Body', seat)
        actual_knee = half_width('Bottom_wide', knee) - half_width('Bottom_straight', knee)
        assert actual_seat == pytest.approx(seat_clearance, abs=.0005)
        assert actual_knee == pytest.approx(knee_difference, abs=.0005)


INVALID = [
    (('body_type',), 'other'), (('body', 'width'), 101), (('body', 'head'), -1),
    (('body', 'proportions'), True), (('body', 'height_cm'), 144),
    (('body', 'height_cm'), 201), (('body', 'height_cm'), 170.5),
    (('body', 'height_cm'), None), (('body', 'height'), 10), (('body', 'extra'), 0),
    (('skin',), '#FFFFFF'), (('face',), 'smile'), (('hair', 'style'), 'crop'),
    (('hair', 'color'), '#00000'), (('hair', 'extra'), 'x'),
    (('eyes', 'color'), 'gray'), (('eyes', 'style'), 'lash'), (('eyes',), {}),
    (('clothing', 'top', 'item'), 'shorts'), (('clothing', 'top', 'item'), 'unknown'),
    (('clothing', 'top', 'color'), 'purple'), (('clothing', 'top', 'extra'), 'x'),
    (('clothing', 'top'), None), (('clothing', 'bottom'), None),
    (('clothing', 'shoes'), None),
    (('clothing', 'dress'), {'item': 'starry_dress', 'color': 'night'}),
    (('clothing', 'outer'), {'item': 'tee', 'color': 'white'}),
    (('clothing', 'neck'), {'item': 'tie', 'color': 'pink'}),
    (('clothing', 'legwear'), {'item': 'tights', 'color': 'purple'}),
    (('clothing', 'extra'), None),
    (('accessories',), [{'item': 'cap', 'color': 'black', 'point': 'head'}]),
    (('pose',), 'Sit'), (('pose',), 'Standing'), (('revision',), True),
    (('revision',), -1), (('model_id',), 'bite_avatar_v3'), (('saved_outfits',), []),
]


@pytest.mark.parametrize('path,invalid', INVALID)
def test_invalid_look_rejected_without_write(client, headers, path, invalid):
    value = payload()
    target = value
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = invalid
    result = client.put('/api/v1/club/avatar', headers=headers, json=value)
    assert result.status_code == 422, result.text
    assert client.get('/api/v1/club/avatar', headers=headers).json()['revision'] == 0


def test_dress_and_neck_rules():
    value = payload()
    value['clothing'].update(
        top=None, bottom=None, dress={'item': 'starry_dress', 'color': 'night'})
    with pytest.raises(ValidationError, match='neck'):
        AppearanceInput.model_validate(value)
    value['clothing']['neck'] = None
    AppearanceInput.model_validate(value)
    value = payload()
    value['clothing']['top'] = {'item': 'tee', 'color': 'white'}
    with pytest.raises(ValidationError, match='shirt'):
        AppearanceInput.model_validate(value)


def test_save_revision_and_public_height(client, headers, account):
    value = payload()
    value.update(body_type='male', face='sparkle', hair={'style': 'twintails', 'color': 'white'})
    value['clothing']['bottom'] = {'item': 'straight_pants', 'color': 'black'}
    saved = client.put('/api/v1/club/avatar', headers=headers, json=value)
    assert saved.status_code == 200, saved.text
    assert saved.json()['body']['height_cm'] == 165 and saved.json()['body']['height'] == 36
    assert saved.json()['revision'] == 1
    assert client.put('/api/v1/club/avatar', headers=headers, json=value).status_code == 409
    public = client.get('/api/v1/club/avatars/' + account['user']['id'], headers=headers).json()
    assert public['body']['height_cm'] is None and public['body']['height'] == 36
    assert client.get('/api/v1/club/avatar', headers=headers).json() == saved.json()


@pytest.mark.parametrize(('slot', 'item', 'color'), [
    ('bottom', 'pleated_skirt', 'grey'), ('bottom', 'ruffle_skirt', 'black'),
    ('dress', 'starry_dress', 'night'),
])
def test_new_cross_body_garment_rejected(client, headers, slot, item, color):
    from app.modules.club.avatar_catalog import default_outfit, default_value

    value = default_value()
    value['clothing'][slot] = {'item': item, 'color': color}
    if slot == 'dress':
        value['clothing'].update(top=None, bottom=None, neck=None)
    value.pop('model_id')
    value['body'].pop('height')
    avatar = client.put('/api/v1/club/avatar', headers=headers, json={**value, 'revision': 0})
    assert avatar.status_code == 422, avatar.text
    assert 'Girl body' in avatar.json()['error']['message']
    saved = client.put('/api/v1/club/outfits/1', headers=headers, json={
        'name': 'Invalid', 'outfit': {**default_outfit(), 'clothing': value['clothing']}})
    assert saved.status_code == 422, saved.text


def test_existing_cross_body_look_and_code_load(client, headers, account, session_factory):
    from app.modules.club.avatar_catalog import default_outfit, default_value
    from app.modules.club.outfits import encode_code
    from app.modules.club.wardrobe import CharacterProfile

    clothing = {**default_value()['clothing'], 'bottom': {'item': 'pleated_skirt', 'color': 'grey'}}
    stored = {**default_value(), 'clothing': clothing}
    portable = {**default_outfit(), 'clothing': clothing}
    code = encode_code(portable)
    stored['saved_outfits'] = [{'slot': 1, 'name': 'Existing', 'outfit': portable,
                               'code': code, 'updated_at': 1}, None, None]
    with session_factory() as db:
        db.add(CharacterProfile(user_id=account['user']['id'], model_id=stored['model_id'],
                                appearance=stored, revision=1, updated_at=1))
        db.commit()
    avatar = '/api/v1/club/avatar'
    outfits = '/api/v1/club/outfits'
    value = client.get(avatar, headers=headers).json()
    assert value['clothing'] == clothing
    assert client.get(outfits, headers=headers).json()['slots'][0]['code'] == code
    assert client.post(outfits + '/decode', headers=headers, json={'code': code}).json() == {
        'outfit': portable}
    value.pop('model_id')
    value['body'].pop('height')
    result = client.put(avatar, headers=headers, json={**value, 'pose': 'Wave'})
    assert result.status_code == 200, result.text
    assert result.json()['clothing'] == clothing


def test_swordsman_boots_keep_old_outfit_codes_compatible():
    from app.modules.club.avatar_catalog import CATALOG, default_outfit
    from app.modules.club.outfits import decode_code, encode_code

    legacy = 'BITE-0869-JCGV-8224-06G6-0000-2M9G-0000-1T2Q'
    old = decode_code(legacy)
    assert old['clothing']['shoes'] == {'item': 'boots', 'color': 'black'}
    assert encode_code(old) == legacy
    item = CATALOG['items'][29]
    assert (item['id'], item['slot'], item['set'], item['collection']) == (
        'swordsman_boots', 'shoes', 'boy', 'special')
    assert item['meshes'] == ['Shoes_swordsman_boots']
    preset = next(p for p in CATALOG['presets'] if p['id'] == 'black_swordsman')
    look = default_outfit() | {key: preset[key] for key in (
        'skin', 'face', 'eyes', 'hair', 'clothing', 'accessories')}
    assert look['clothing']['shoes'] == {'item': 'swordsman_boots', 'color': 'black'}
    assert decode_code(encode_code(look)) == look


def test_special_presets_save_and_reject_the_other_body(client, headers):
    from app.modules.club.avatar_catalog import default_outfit

    catalog = client.get('/api/v1/club/wardrobe', headers=headers).json()
    presets = catalog['presets']
    assert [(p['id'], p['set']) for p in presets] == [
        ('black_swordsman', 'boy'), ('lightning_knight', 'girl')]
    for preset in presets:
        body = 'male' if preset['set'] == 'boy' else 'female'
        look = default_outfit(body)
        choices = ('skin', 'face', 'eyes', 'hair', 'clothing', 'accessories')
        look.update({key: preset[key] for key in choices})
        assert (preset['collection'], preset['rarity']) == ('special', 'Legendary')
        result = client.put('/api/v1/club/outfits/1', headers=headers,
                            json={'name': preset['label'], 'outfit': look})
        assert result.status_code == 200, result.text
        code = result.json()['code']
        assert len(code) == {'lightning_knight': 64}.get(preset['id'], 54)
        assert client.post('/api/v1/club/outfits/decode', headers=headers,
                           json={'code': code}).json() == {'outfit': look}
        opposite = 'female' if body == 'male' else 'male'
        invalid = {**look, 'body_type': opposite}
        result = client.put('/api/v1/club/outfits/1', headers=headers,
                            json={'name': preset['label'], 'outfit': invalid})
        assert result.status_code == 422, result.text


def test_retired_specials_stay_in_catalog_and_old_looks_still_decode(client, headers):
    from app.modules.club.avatar_catalog import CATALOG, default_outfit
    from app.modules.club.outfits import decode_code, encode_code

    catalog = client.get('/api/v1/club/wardrobe', headers=headers).json()
    retired = {e['id'] for e in [*catalog['faces'], *catalog['hair']['styles'], *catalog['items'],
                                 *catalog['accessories']['items']] if e.get('retired')}
    assert retired == {'sorcerer', 'curse_king', 'vessel', 'sorcerer_coat', 'curse_robe',
                       'vessel_jacket', 'blindfold'}
    look = default_outfit()
    look['face'] = 'curse_king'
    look['hair'] = {'style': 'curse_king', 'color': 'white'}
    look['clothing'].update(top=None, bottom=None, dress={'item': 'curse_robe', 'color': 'white'})
    assert decode_code(encode_code(look)) == look
    result = client.put('/api/v1/club/outfits/1', headers=headers,
                        json={'name': 'Old king', 'outfit': look})
    assert result.status_code == 200, result.text
    assert CATALOG['presets'] and all(p['id'] != 'curse_king' for p in CATALOG['presets'])
