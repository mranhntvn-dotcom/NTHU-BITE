"""Private saved slots and compact portable codes with strict validation."""
import copy
import random
import re

import pytest
from test_avatar_v1 import register
from test_avatar_v3 import payload

from app.modules.club.wardrobe import CharacterProfile


def outfit():
    value = payload()
    for key in ('pose', 'revision'):
        value.pop(key)
    value['body'].pop('height_cm')
    return {'model_id': 'bite_avatar_v3', **value}


def test_outfit_crud_private_and_survives_avatar_writes(client, headers, account, session_factory):
    url = '/api/v1/club/outfits'
    assert client.get(url).status_code == 401
    assert client.put(url + '/1', json={'name': 'Campus', 'outfit': outfit()}).status_code == 401
    assert client.post(url + '/decode', json={'code': 'BITE-X'}).status_code == 401
    assert client.delete(url + '/1').status_code == 401
    assert client.get(url, headers=headers).json() == {'slots': [None, None, None]}
    result = client.put(url + '/2', headers=headers, json={'name': 'Campus', 'outfit': outfit()})
    assert result.status_code == 200, result.text
    saved = result.json()
    assert saved['slot'] == 2 and saved['name'] == 'Campus'
    assert saved['outfit'] == outfit() and isinstance(saved['updated_at'], int)
    assert len(saved['code']) == 39
    alphabet = '[0123456789ABCDEFGHJKMNPQRSTVWXYZ]'
    assert re.fullmatch(r'BITE-' + alphabet + r'{4}(?:-' + alphabet + r'{4})+', saved['code'])
    assert client.get(url, headers=headers).json()['slots'] == [None, saved, None]
    owner = client.get('/api/v1/club/avatar', headers=headers).json()
    assert 'saved_outfits' not in owner and 'slots' not in owner
    _, other = register(client, 'outfit_other')
    assert client.get(url, headers=other).json() == {'slots': [None, None, None]}
    public = client.get('/api/v1/club/avatars/' + account['user']['id'], headers=other).json()
    assert 'saved_outfits' not in public and 'slots' not in public
    assert 'Campus' not in str(public) and saved['code'] not in str(public)
    result = client.post(url + '/decode', headers=other, json={'code': saved['code']})
    assert result.status_code == 200 and result.json() == {'outfit': outfit()}
    value = payload()
    value['revision'] = owner['revision']
    assert client.put('/api/v1/club/avatar', headers=headers, json=value).status_code == 200
    assert client.get(url, headers=headers).json()['slots'][1] == saved
    with session_factory() as db:
        row = db.get(CharacterProfile, account['user']['id'])
        assert len(row.appearance['saved_outfits']) == 3
    overwritten = client.put(url + '/2', headers=headers,
                             json={'name': 'Evening', 'outfit': outfit()})
    assert overwritten.json()['name'] == 'Evening'
    for _ in range(2):
        assert client.delete(url + '/2', headers=headers).status_code == 204
    assert client.get(url, headers=headers).json() == {'slots': [None, None, None]}


@pytest.mark.parametrize('slot', [0, 4, -1, 'bad', 1.5])
def test_outfit_slot_bounds(client, headers, slot):
    url = '/api/v1/club/outfits/' + str(slot)
    result = client.put(url, headers=headers, json={'name': 'A', 'outfit': outfit()})
    assert result.status_code == 422
    assert client.delete(url, headers=headers).status_code == 422


@pytest.mark.parametrize('name', ['', ' ' * 2, 'a' * 31, 123, None])
def test_outfit_name_bounds(client, headers, name):
    response = client.put('/api/v1/club/outfits/1', headers=headers,
                          json={'name': name, 'outfit': outfit()})
    assert response.status_code == 422, response.text


@pytest.mark.parametrize('extra', ['height_cm', 'height', 'pose', 'revision', 'user_id'])
def test_outfits_cannot_carry_private_or_application_fields(client, headers, extra):
    value = outfit()
    if extra in ('height_cm', 'height'):
        value['body'][extra] = 170 if extra == 'height_cm' else 45
    else:
        value[extra] = 'Idle' if extra == 'pose' else 0
    result = client.put('/api/v1/club/outfits/1', headers=headers,
                        json={'name': 'Bad', 'outfit': value})
    assert result.status_code == 422, result.text


def test_outfit_rules_match_avatar(client, headers):
    value = outfit()
    value['clothing']['bottom'] = None
    result = client.put('/api/v1/club/outfits/1', headers=headers,
                        json={'name': 'Invalid', 'outfit': value})
    assert result.status_code == 422
    assert client.get('/api/v1/club/outfits', headers=headers).json() == {'slots': [None] * 3}


def test_all_three_slots_survive_legacy_conversion_and_conflict(client, headers):
    url = '/api/v1/club/outfits'
    # Establish a robot-compatible appearance, then exercise every private slot.
    legacy = {'palette': 'forest', 'pose': 'Wave', 'revision': 0}
    assert client.put('/api/v1/club/avatar', headers=headers, json=legacy).status_code == 200
    for slot in (1, 2, 3):
        result = client.put(url + f'/{slot}', headers=headers,
                            json={'name': f'Outfit {slot}', 'outfit': outfit()})
        assert result.status_code == 200, result.text
    saved = client.get(url, headers=headers).json()
    assert [s['slot'] for s in saved['slots']] == [1, 2, 3]
    # Outfits change neither the saved appearance nor its optimistic revision.
    value = client.get('/api/v1/club/avatar', headers=headers).json()
    assert value['revision'] == 1 and value['pose'] == 'Idle'
    assert client.put('/api/v1/club/avatar', headers=headers, json=legacy).status_code == 409
    assert client.get(url, headers=headers).json() == saved
    legacy['revision'] = 1
    legacy['palette'] = 'amber'
    assert client.put('/api/v1/club/avatar', headers=headers, json=legacy).status_code == 200
    assert client.get(url, headers=headers).json() == saved
    assert client.get('/api/v1/club/avatar', headers=headers).json()['revision'] == 2


def test_empty_delete_preserves_unconfigured_revision(client, headers, account, session_factory):
    assert client.delete('/api/v1/club/outfits/1', headers=headers).status_code == 204
    assert client.get('/api/v1/club/avatar', headers=headers).json()['revision'] == 0
    with session_factory() as db:
        assert db.get(CharacterProfile, account['user']['id']) is None


def test_outfit_code_random_round_trips_and_checksum():
    from app.modules.club.avatar_catalog import CATALOG
    from app.modules.club.outfits import ALPHABET, decode_code, encode_code
    rng = random.Random(20261110)
    items = CATALOG['items'][:22]
    for _ in range(1000):
        value = outfit()
        value['body_type'] = rng.choice(['male', 'female'])
        value['body'] = {key: rng.randrange(101) for key in ('width', 'head', 'proportions')}
        value['skin'] = rng.choice(CATALOG['skins'])['id']
        value['face'] = rng.choice(CATALOG['faces'][:10])['id']
        value['hair'] = {'style': rng.choice(CATALOG['hair']['styles'][:7])['id'],
                         'color': rng.choice(CATALOG['hair']['colors'][:6])['id']}
        value['eyes'] = {'color': rng.choice(CATALOG['eyes']['colors'])['id']}
        dress = rng.choice([False, True])
        for slot in ('top', 'neck', 'outer', 'bottom', 'dress', 'legwear', 'shoes'):
            if ((slot in ('top', 'bottom', 'neck') and dress) or
                    (slot == 'dress' and not dress) or
                    (slot in ('neck', 'outer', 'legwear') and rng.choice([False, True]))):
                value['clothing'][slot] = None
                continue
            entry = rng.choice([i for i in items if i['slot'] == slot])
            value['clothing'][slot] = {
                'item': entry['id'], 'color': rng.choice(entry['colors'])['id']}
        if value['clothing']['neck']:
            value['clothing']['top'] = {'item': 'shirt', 'color': 'white'}
        code = encode_code(value)
        assert len(code) == 39
        assert decode_code(code) == value
        assert encode_code(copy.deepcopy(value)) == code
        index = rng.choice([i for i in range(5, len(code)) if code[i] != '-'])
        replacement = ALPHABET[(ALPHABET.index(code[index]) + 1) % 32]
        corrupted = code[:index] + replacement + code[index + 1:]
        with pytest.raises(ValueError):
            decode_code(corrupted)


@pytest.mark.parametrize('code', [
    'BITE-X', pytest.param('BITE-' + 'Z' * 10000, id='oversized'), '', 'OTHER-1234',
    'BITE-0000-0000-0000-0000-0000', 'BITE-IIII-IIII-IIII-IIII-IIII',
    'BITE-01A8-Z8XD-G218-01G7-HKNY',  # v2
    'BITE-0000-EJ7T-7BC0-GA00-C1W3-3000-0PPY',  # v3
    'BITE-004M-HYHT-V042-G030-F1CG-0000-0MEF',  # v4
    'BITE-02T8-Z8XE-4842-G030-F300-0000-1RC5',  # v5
    'BITE-0000-1HJC-K4G0-0218-0007-G000-0000-1W0G',  # v6
])
def test_invalid_and_old_codes_have_same_english_error(client, headers, code):
    result = client.post('/api/v1/club/outfits/decode', headers=headers, json={'code': code})
    assert result.status_code == 422, result.text
    assert result.json() == {'error': {'code': '422', 'message': 'This outfit code is not valid.'}}


def repack(packed):
    import binascii

    from app.modules.club.outfits import ALPHABET
    data = packed.to_bytes(14, 'big')
    number = (packed << 16) | binascii.crc_hqx(data, 0xFFFF)
    digits = ''.join(ALPHABET[(number >> shift) & 31] for shift in range(135, -1, -5))
    return 'BITE-' + '-'.join(digits[i:i + 4] for i in range(0, 28, 4))


@pytest.mark.parametrize('shift,width,replacement', [
    (105, 1, 1),  # Nonzero payload padding.
    (101, 4, 6),   # Previous code version even at the new length.
    (86, 7, 127), # Out of range slider.
    (76, 3, 7),   # Unknown skin index.
    (72, 4, 15),  # Unknown face index.
    (69, 3, 7),   # Unknown hair style.
    (66, 3, 7),   # Unknown hair color.
    (63, 3, 7),   # Unknown eye color.
    (58, 5, 31),  # Unknown item index.
    (54, 4, 15),  # Unknown color index.
    (58, 5, 22),  # Shoes in the top slot.
    (0, 9, 0),    # Missing shoes.
])
def test_malformed_payload_rejected_with_valid_checksum(shift, width, replacement):
    from app.modules.club.outfits import ALPHABET, decode_code, encode_code
    code = encode_code(outfit())
    number = 0
    for char in code[5:].replace('-', ''):
        number = (number << 5) | ALPHABET.index(char)
    packed = number >> 16
    packed = (packed & ~(((1 << width) - 1) << shift)) | (replacement << shift)
    with pytest.raises(ValueError, match='This outfit code is not valid.'):
        decode_code(repack(packed))


def test_every_catalog_item_color_round_trips():
    from app.modules.club.avatar_catalog import CATALOG
    from app.modules.club.outfits import ALPHABET, decode_code, encode_code
    for entry in CATALOG['items']:
        for color in entry['colors']:
            value = outfit()
            if entry['set'] == 'boy':
                value['body_type'] = 'male'
                value['clothing']['bottom'] = {'item': 'straight_pants', 'color': 'black'}
            slot = entry['slot']
            if slot == 'dress':
                value['clothing'].update(top=None, bottom=None, neck=None)
            elif slot == 'top' and entry['id'] != 'shirt':
                value['clothing']['neck'] = None
            value['clothing'][slot] = {'item': entry['id'], 'color': color['id']}
            assert decode_code(encode_code(value)) == value


def test_every_single_digit_tampering_is_rejected():
    from app.modules.club.outfits import ALPHABET, decode_code, encode_code
    code = encode_code(outfit())
    for index in range(5, len(code)):
        if code[index] == '-':
            continue
        for replacement in ALPHABET:
            if replacement != code[index]:
                with pytest.raises(ValueError):
                    decode_code(code[:index] + replacement + code[index + 1:])


@pytest.mark.parametrize('body_type,code', [
    ('male', 'BITE-0000-WS69-J800-0G00-01C0-000K-0H0R'),
    ('female', 'BITE-0000-YS69-J5B4-1060-0140-000M-1KMQ'),
])
def test_version_seven_default_code_fixtures(body_type, code):
    from app.modules.club.avatar_catalog import default_outfit
    from app.modules.club.outfits import ALPHABET, decode_code, encode_code
    value = default_outfit(body_type)
    assert encode_code(value) == code
    assert decode_code(code) == value


@pytest.mark.parametrize(('item', 'color', 'length'), [
    ('nthu_puffer', 'purple', 44),
    ('chef_apron', 'paprika', 49),
])
def test_campus_outerwear_and_beanie_save_using_smallest_code(client, headers, item, color, length):
    from app.modules.club.avatar_catalog import default_outfit

    value = default_outfit()
    value['clothing']['outer'] = {'item': item, 'color': color}
    value['accessories'] = [{'item': 'bubble_tea_beanie', 'color': 'milk_tea', 'point': 'head'}]
    url = '/api/v1/club/outfits'
    response = client.put(url + '/1', headers=headers, json={'name': 'Campus', 'outfit': value})
    assert response.status_code == 200, response.text
    saved = response.json()
    assert len(saved['code']) == length
    assert client.get(url, headers=headers).json()['slots'][0] == saved
    response = client.post(url + '/decode', headers=headers, json={'code': saved['code']})
    assert response.status_code == 200 and response.json() == {'outfit': value}


def test_wide_clothing_code_preserves_custom_color_and_accent():
    from app.modules.club.avatar_catalog import default_outfit
    from app.modules.club.outfits import ALPHABET, decode_code, encode_code

    value = default_outfit()
    value['clothing']['outer'] = {'item': 'chef_apron', 'color': '#AA4433', 'accent': '#884422'}
    value['hair']['color'] = '#AA5533'
    code = encode_code(value)
    assert decode_code(code) == value
    assert encode_code(decode_code(code)) == code
    with pytest.raises(ValueError):
        decode_code(code[:-1] + ('1' if code[-1] == '0' else '0'))


def _look(body_type, **changes):
    from app.modules.club.avatar_catalog import default_outfit
    value = default_outfit(body_type)
    value['hair'].update(changes.pop('hair', {}))
    value['clothing'].update(changes)
    return value


# Codes below were produced by origin/main's encoder (versions 7, 8, 9) and must never change meaning.
OLD_VERSION_CODES = [
    ('BITE-0000-YS69-J5B4-1060-0180-000M-1EFY',
     _look('female', hair={'style': 'bob'}, bottom={'item': 'ruffle_skirt', 'color': 'black'})),
    ('BITE-0869-JCJ0-M020-05R5-G000-2C00-0000-1211',
     _look('male', hair={'style': 'twintails'}, outer={'item': 'sorcerer_coat', 'color': 'navy'})),
    ('BITE-0016-S69J-59HN-9AK6-080C-0716-DK9K-24H3-6J00-0005-0000-0000-1GJV',
     _look('female', hair={'color': '#AA5533'},
           outer={'item': 'blazer', 'color': '#336699', 'accent': '#112233'})),
]


@pytest.mark.parametrize(('code', 'expected'), OLD_VERSION_CODES, ids=['v7', 'v8', 'v9'])
def test_old_version_codes_decode_unchanged(code, expected):
    from app.modules.club.outfits import decode_code, encode_code
    assert decode_code(code) == expected
    assert encode_code(expected) == code


def _apron_look(color='paprika', **extra):
    value = _look('female', outer={'item': 'chef_apron', 'color': color, **extra})
    value['accessories'] = [{'item': 'bubble_tea_beanie', 'color': 'milk_tea', 'point': 'head'}]
    return value


def test_version_ten_round_trips_and_is_only_used_when_needed():
    from app.modules.club.outfits import decode_code, encode_code
    plain = _apron_look()
    custom = _apron_look('#AA4433', accent='#884422')
    puffer = _look('female', outer={'item': 'nthu_puffer', 'color': 'purple'})
    for value in (plain, custom, puffer):
        code = encode_code(value)
        assert decode_code(code) == value and encode_code(decode_code(code)) == code
    assert len(encode_code(plain)) == 49 and len(encode_code(custom)) > 49
    assert len(encode_code(puffer)) == 44


@pytest.mark.parametrize('custom', [False, True])
def test_version_ten_rejects_tampering_padding_and_bad_length(custom):
    from app.modules.club.outfits import decode_code, encode_code
    code = encode_code(_apron_look('#AA4433', accent='#884422') if custom else _apron_look())
    assert decode_code(code)
    for bad in (code[:-5], code + '-0000', code.lower(), code.replace('0', 'O', 1),
                code.replace('BITE-', 'BITE-0000-', 1)):
        with pytest.raises(ValueError):
            decode_code(bad)
    for index, char in enumerate(code):
        if char not in '-BITE' and index > 4:
            other = '1' if char == '0' else '0'
            with pytest.raises(ValueError):
                decode_code(code[:index] + other + code[index + 1:])
