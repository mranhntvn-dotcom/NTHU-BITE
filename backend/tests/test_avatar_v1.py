"""Appearance contract: validation, revision safety and exact-height privacy."""
import copy
import time

import pytest

from app.modules.auth.models import User
from app.modules.club.wardrobe import CharacterProfile


def register(client, name='avatar_guest'):
    response = client.post('/api/v1/auth/register', json={
        'username': name, 'password': 'synthetic-avatar-password'})
    assert response.status_code == 201, response.text
    result = response.json()
    return result['user']['id'], {'Authorization': 'Bearer ' + result['access_token']}


def payload():
    return {
        'body': {'height_cm': 172, 'height': 0, 'shoulders': 50, 'chest': 50,
                 'waist': 50, 'hips': 50, 'legs': 50, 'build': 50},
        'skin': 'tone_3', 'hair': {'style': 'short', 'color': 'black'},
        'outfit': {'top': {'item': 'nthu_hoodie', 'color': 'purple'},
                   'bottom': {'item': 'jeans', 'color': 'denim'},
                   'shoes': {'item': 'sneakers', 'color': 'white'}, 'accessory': None},
        'pose': 'Standing', 'revision': 0,
    }


def test_catalog_and_unconfigured_defaults(client, headers):
    assert client.get('/api/v1/club/wardrobe').status_code == 401
    catalog = client.get('/api/v1/club/wardrobe', headers=headers).json()
    assert catalog['model_id'] == 'bite_avatar_v3'
    assert catalog['version'] == 3
    assert catalog['body']['height_cm'] == {'min': 145, 'max': 200, 'default': 170}
    assert [s['id'] for s in catalog['body']['sliders']] == ['width', 'head', 'proportions']
    assert {s['id'] for s in catalog['hair']['styles']} == {
        'short', 'messy', 'part', 'bob', 'long', 'twintails', 'bun'}
    assert len(catalog['hair']['styles']) == 7
    assert catalog['accessories']['items'] == []
    items = {i['id']: i for i in catalog['items']}
    assert len(items) == 22
    assert set(items) == {'tee', 'shirt', 'hoodie', 'stripe_knit', 'cardigan', 'tie',
                          'blazer', 'varsity', 'pleated_skirt', 'ruffle_skirt', 'wide_pants',
                          'straight_pants', 'cargo_pants', 'shorts', 'starry_dress', 'tights',
                          'leg_warmers', 'tights_warmers', 'sneakers', 'high_tops',
                          'boots', 'loafers'}
    assert [slot['id'] for slot in catalog['slots']] == [
        'top', 'neck', 'outer', 'bottom', 'dress', 'legwear', 'shoes']
    assert next(c for c in items['hoodie']['colors'] if c['id'] == 'purple')['color'] == '#6B2C91'
    default = client.get('/api/v1/club/avatar', headers=headers).json()
    assert default['model_id'] == 'bite_avatar_v3'
    assert default['revision'] == 0
    assert default['body'] == {'height_cm': 170, 'height': 45,
                               'width': 50, 'head': 50, 'proportions': 50}
    assert default['clothing']['top'] == {'item': 'tee', 'color': 'white'}
    assert default['pose'] == 'Idle'


def test_save_recomputes_height_and_stale_write_conflicts(client, headers):
    response = client.put('/api/v1/club/avatar', headers=headers, json=payload())
    assert response.status_code == 200, response.text
    saved = response.json()
    assert saved['body']['height'] == 49
    assert saved['body']['height_cm'] == 172
    assert saved['revision'] == 1
    assert client.put('/api/v1/club/avatar', headers=headers, json=payload()).status_code == 409
    assert client.get('/api/v1/club/avatar', headers=headers).json() == saved
    body = payload()
    body['revision'] = 1
    del body['body']['height']
    body['outfit']['top'] = {'item': 'nthu_grad_gown', 'color': 'black'}
    body['outfit']['bottom'] = None
    body['outfit']['accessory'] = {'item': 'nthu_grad_cap', 'color': 'black'}
    assert client.put('/api/v1/club/avatar', headers=headers, json=body).status_code == 200


@pytest.mark.parametrize(('path', 'value'), [
    (('skin',), 'pink'), (('hair', 'style'), 'unknown'), (('hair', 'color'), '#000000'),
    (('outfit', 'top', 'item'), 'unknown'), (('outfit', 'top', 'item'), 'jeans'),
    (('outfit', 'top', 'color'), 'denim'), (('outfit', 'bottom'), None),
    (('outfit', 'accessory'), {'item': 'nthu_grad_cap', 'color': 'black'}),
    (('body', 'height_cm'), 144), (('body', 'height_cm'), 201),
    (('body', 'height_cm'), None), (('body', 'height_cm'), 170.5),
    (('body', 'height'), None), (('body', 'height'), True),
    (('body', 'shoulders'), 101), (('body', 'build'), -1), (('body', 'legs'), True),
    (('body', 'chest'), '50'), (('body', 'extra'), 50), (('hair', 'extra'), 'x'),
    (('outfit', 'shoes', 'extra'), 'x'), (('outfit', 'extra'), None),
    (('model_id',), 'bite_avatar_v1'), (('user_id',), 'someone'),
    (('pose',), 'Dance'), (('revision',), True), (('revision',), -1),
])
def test_invalid_appearance_has_no_side_effect(client, headers, path, value):
    body = copy.deepcopy(payload())
    target = body
    for part in path[:-1]:
        target = target[part]
    target[path[-1]] = value
    response = client.put('/api/v1/club/avatar', headers=headers, json=body)
    assert response.status_code == 422, response.text
    assert client.get('/api/v1/club/avatar', headers=headers).json()['revision'] == 0


def test_gown_requires_null_bottom(client, headers):
    body = payload()
    body['outfit']['top'] = {'item': 'nthu_grad_gown', 'color': 'black'}
    assert client.put('/api/v1/club/avatar', headers=headers, json=body).status_code == 422


@pytest.mark.parametrize('palette', ['original', 'forest', 'amber'])
def test_legacy_row_and_put_convert_without_migration(
    client, headers, account, session_factory, palette
):
    with session_factory() as db:
        db.add(CharacterProfile(user_id=account['user']['id'], model_id='example_robot',
                                appearance={'palette': palette, 'pose': 'Wave'},
                                revision=2, updated_at=int(time.time())))
        db.commit()
    current = client.get('/api/v1/club/avatar', headers=headers).json()
    assert current['model_id'] == 'bite_avatar_v3'
    assert current['clothing']['top'] == {'item': 'tee', 'color': 'white'}
    assert current['clothing']['bottom'] == {'item': 'wide_pants', 'color': 'black'}
    assert current['clothing']['outer'] is None
    assert current['clothing']['neck'] is None
    assert current['clothing']['legwear'] is None
    assert current['pose'] == 'Idle' and current['revision'] == 2
    response = client.put('/api/v1/club/avatar', headers=headers,
                          json={'palette': palette, 'pose': 'Idle', 'revision': 2})
    assert response.status_code == 200, response.text
    assert response.json()['clothing'] == current['clothing']
    assert response.json()['revision'] == 3
    with session_factory() as db:
        assert db.get(CharacterProfile, account['user']['id']).model_id == 'bite_avatar_v3'


def test_public_height_is_redacted_and_private_profile_hidden(
    client, headers, account, session_factory
):
    _, guest = register(client)
    client.put('/api/v1/club/avatar', headers=headers, json=payload())
    url = '/api/v1/club/avatars/' + account['user']['id']
    assert client.get('/api/v1/club/avatar', headers=headers).json()['body']['height_cm'] == 172
    assert client.get(url, headers=headers).json()['body']['height_cm'] is None
    other = client.get(url, headers=guest).json()
    assert other['body']['height_cm'] is None
    assert other['body']['height'] == 49
    with session_factory() as db:
        db.get(User, account['user']['id']).is_private = True
        db.commit()
    assert client.get(url, headers=guest).status_code == 404
    assert client.get(url, headers=headers).status_code == 200
