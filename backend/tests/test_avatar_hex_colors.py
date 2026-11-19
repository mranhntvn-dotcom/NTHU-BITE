"""Custom avatar tints, progression boundaries and portable codes."""
import pytest
from pydantic import ValidationError

from app.modules.club.avatar_catalog import CATALOG, Outfit, default_outfit
from app.modules.club.outfits import decode_code, encode_code


@pytest.mark.parametrize('item', CATALOG['items'], ids=lambda item: item['id'])
def test_every_clothing_item_round_trips_hex(item):
    look = default_outfit('male' if item['set'] == 'boy' else 'female')
    slot = item['slot']
    if slot == 'dress':
        look['clothing'].update(top=None, bottom=None, neck=None)
    elif slot == 'top' and item['id'] != 'shirt':
        look['clothing']['neck'] = None
    look['clothing'][slot] = {'item': item['id'], 'color': '#12abef'}
    if 'accent' in item['tint'].values():
        look['clothing'][slot]['accent'] = '#000000'
    code = encode_code(look)
    assert 44 < len(code) <= 169
    look['clothing'][slot]['color'] = '#12ABEF'
    assert decode_code(code) == look
    assert encode_code(look) == code


@pytest.mark.parametrize('slot', ['top', 'neck', 'outer', 'bottom', 'dress', 'legwear',
                                  'shoes', 'hair', 'eyes', 'accessories'])
def test_malformed_hex_is_rejected_per_slot(slot):
    look = default_outfit('female')
    if slot == 'accessories':
        look[slot] = [{'item': 'rapier', 'point': 'waist', 'color': '#abc'}]
    elif slot in ('hair', 'eyes'):
        look[slot]['color'] = '#abc'
    else:
        item = next(i for i in CATALOG['items'] if i['slot'] == slot and i['set'] != 'boy')
        if slot == 'dress':
            look['clothing'].update(top=None, bottom=None, neck=None)
        elif slot == 'top':
            look['clothing']['neck'] = None
        look['clothing'][slot] = {'item': item['id'], 'color': '#abc'}
    with pytest.raises(ValidationError, match='six hexadecimal digits'):
        Outfit.model_validate(look)


@pytest.mark.parametrize('value', ['123456', '#1234567', '#12G456', '#123456\n', ' #123456'])
def test_hex_requires_the_exact_syntax(value):
    look = default_outfit()
    look['eyes']['color'] = value
    with pytest.raises(ValidationError):
        Outfit.model_validate(look)


@pytest.mark.parametrize('slot,color,accent', [
    ('top', 'white', '#123456'), ('top', '#123456', '#abc'),
    ('bottom', '#123456', '#ABCDEF'),
])
def test_accent_requires_a_valid_hex_base_and_accent_material(slot, color, accent):
    look = default_outfit()
    look['clothing'][slot].update(color=color, accent=accent)
    with pytest.raises(ValidationError, match='[Aa]ccent'):
        Outfit.model_validate(look)


def test_skin_remains_swatch_only():
    with pytest.raises(ValidationError, match='skin tone'):
        Outfit.model_validate({**default_outfit(), 'skin': '#CA946E'})


def test_version_eight_fixture_still_decodes_and_encodes():
    code = 'BITE-0869-JCJ0-0020-0005-G000-2C20-0000-1XGS'
    look = default_outfit()
    look['accessories'] = [{'item': 'rapier', 'color': 'silver', 'point': 'waist'}]
    assert decode_code(code) == look
    assert encode_code(look) == code


def test_version_nine_mixed_color_code_fixture():
    code = 'BITE-0014-S69J-8012-8XBR-044R-M2PC-0000-0000-0P00-0004-R000-0000-0QJ9'
    look = default_outfit()
    look['hair']['color'] = '#123ABC'
    look['clothing']['top'].update(color='#314159', accent='#000000')
    assert decode_code(code) == look
    assert encode_code(look) == code


def test_custom_hair_eyes_and_every_accessory_with_mixed_swatches():
    look = default_outfit()
    look['hair'] = {'style': 'sorcerer', 'color': '#ABCDEF'}
    look['eyes'] = {'color': '#000000'}
    for accessory in CATALOG['accessories']['items']:
        look['accessories'] = [{
            'item': accessory['id'], 'point': accessory['point'], 'color': '#FFFFFF',
        }]
        code = encode_code(look)
        assert decode_code(code) == look
        with pytest.raises(ValueError):
            decode_code(code[:-1] + ('1' if code[-1] == '0' else '0'))
        with pytest.raises(ValueError):
            decode_code(code + '-0000' * 34)


def test_api_saves_custom_tints_but_requires_unlocks_for_reward_names(client, headers):
    outfit = default_outfit()
    outfit['accessories'] = [{'item': 'blindfold', 'point': 'face', 'color': '#aBcDeF'}]
    avatar_path = '/api/v1/club/avatar'
    outfits_path = '/api/v1/club/outfits'
    for item, swatch in [('varsity', 'cyan'), ('hoodie', 'night_market_neon'),
                         ('hoodie', 'golden'), ('hoodie', 'seasonal_2026_11')]:
        look = default_outfit()
        slot = 'outer' if item == 'varsity' else 'top'
        look['clothing'][slot] = {'item': item, 'color': swatch}
        avatar = {k: v for k, v in look.items() if k != 'model_id'}
        avatar.update(body={**look['body'], 'height_cm': 170}, revision=0)
        responses = [
            client.put(avatar_path, headers=headers, json=avatar),
            client.put(outfits_path + '/1', headers=headers,
                       json={'name': 'Locked', 'outfit': look}),
        ]
        for response in responses:
            assert response.status_code == 422, response.text
            assert response.json()['error']['message'].startswith('This item is locked.')

    outfit['clothing']['top'] = {'item': 'hoodie', 'color': '#17122b', 'accent': '#ffc531'}
    avatar = {k: v for k, v in outfit.items() if k != 'model_id'}
    avatar.update(body={**outfit['body'], 'height_cm': 170}, revision=0)
    invalid = client.put(avatar_path, headers=headers, json={**avatar, 'eyes': {'color': '#abc'}})
    assert invalid.status_code == 422
    assert any('six hexadecimal digits' in f['message'] for f in invalid.json()['error']['fields'])
    saved = client.put(avatar_path, headers=headers, json=avatar)
    assert saved.status_code == 200, saved.text
    loaded = client.get(avatar_path, headers=headers).json()
    assert loaded['clothing']['top'] == {'item': 'hoodie', 'color': '#17122B', 'accent': '#FFC531'}
    assert loaded['accessories'][0]['color'] == '#ABCDEF'
    assert 'accent' not in loaded['clothing']['shoes']

    saved = client.put(outfits_path + '/1', headers=headers,
                       json={'name': 'Custom', 'outfit': outfit})
    assert saved.status_code == 200, saved.text
    data = saved.json()
    assert data['outfit']['clothing']['top'] == loaded['clothing']['top']
    assert client.get(outfits_path, headers=headers).json()['slots'][0] == data
    decoded = client.post(outfits_path + '/decode', headers=headers, json={'code': data['code']})
    assert decoded.json() == {'outfit': data['outfit']}
