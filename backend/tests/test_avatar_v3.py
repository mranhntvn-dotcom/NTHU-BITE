"""Approved v3 catalog, strict look validation and private height contract."""
import copy
import json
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
    assert [i['id'] for i in catalog['items']] == ITEM_IDS
    assert [s['id'] for s in catalog['slots']] == SLOT_IDS
    assert [s['required'] for s in catalog['slots']] == [False] * 6 + [True]
    assert [f['id'] for f in catalog['faces']] == [
        'bright', 'grin', 'cool', 'wink', 'sleepy', 'sweet', 'joy', 'sparkle', 'cheeky', 'shy']
    assert [f['set'] for f in catalog['faces']] == ['boy'] * 5 + ['girl'] * 5
    assert [s['id'] for s in catalog['hair']['styles']] == [
        'short', 'messy', 'part', 'bob', 'long', 'twintails', 'bun']
    assert [s['set'] for s in catalog['hair']['styles']] == ['boy'] * 3 + ['girl'] * 4
    assert [c['id'] for c in catalog['hair']['colors']] == [
        'black', 'brown', 'blonde', 'silver', 'auburn', 'white']
    assert [(c['id'], c['color']) for c in catalog['eyes']['colors']] == [
        ('brown', '#5A3A2E'), ('black', '#2A2228'), ('hazel', '#8A6A3C'),
        ('blue', '#4F7FB8'), ('green', '#5E8F55'), ('violet', '#7D63B8')]
    assert catalog['accessories'] == {
        'points': ['head', 'face', 'neck', 'back', 'waist', 'hand', 'tail'], 'items': []}
    assert catalog['poses'] == ['Idle', 'Wave', 'Cheer']
    assert catalog['body']['height_cm'] == {'min': 145, 'max': 200, 'default': 170}
    assert [s['id'] for s in catalog['body']['sliders']] == ['width', 'head', 'proportions']
    assert [(b['id'], b['label'], b['asset']) for b in catalog['body_types']] == [
        ('male', 'Boy', 'boy'), ('female', 'Girl', 'girl')]
    for entry in catalog['items']:
        assert set(entry) == {'id', 'slot', 'label', 'collection', 'meshes', 'tint',
                              'colors', 'icon', 'description', 'requires', 'rarity'}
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
    meshes = {f['mesh'] for f in CATALOG['faces']} | {
        h['mesh'] for h in CATALOG['hair']['styles']}
    meshes |= {mesh for item in CATALOG['items'] for mesh in item['meshes']}
    assert meshes <= set(manifest['mesh_names'])
    assert {key for i in CATALOG['items'] for key in i['tint']} <= set(manifest['material_names'])


INVALID = [
    (('body_type',), 'other'), (('body', 'width'), 101), (('body', 'head'), -1),
    (('body', 'proportions'), True), (('body', 'height_cm'), 144),
    (('body', 'height_cm'), 201), (('body', 'height_cm'), 170.5),
    (('body', 'height_cm'), None), (('body', 'height'), 10), (('body', 'extra'), 0),
    (('skin',), '#FFFFFF'), (('face',), 'smile'), (('hair', 'style'), 'crop'),
    (('hair', 'color'), '#000000'), (('hair', 'extra'), 'x'),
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
    saved = client.put('/api/v1/club/avatar', headers=headers, json=value)
    assert saved.status_code == 200, saved.text
    assert saved.json()['body']['height_cm'] == 165 and saved.json()['body']['height'] == 36
    assert saved.json()['revision'] == 1
    assert client.put('/api/v1/club/avatar', headers=headers, json=value).status_code == 409
    public = client.get('/api/v1/club/avatars/' + account['user']['id'], headers=headers).json()
    assert public['body']['height_cm'] is None and public['body']['height'] == 36
    assert client.get('/api/v1/club/avatar', headers=headers).json() == saved.json()
