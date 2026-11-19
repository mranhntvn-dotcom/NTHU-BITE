"""Catalog accessories persist at their declared points and round-trip in codes."""
import pytest
from test_avatar_v3 import payload
from test_outfits import outfit


@pytest.mark.parametrize('accessories', [
    [{'item': 'cap', 'point': 'head', 'color': 'black'}],
    [{'item': 'tie', 'point': 'neck', 'color': 'wine'}],
    [{'item': 'blindfold', 'point': 'back', 'color': 'black'}],
    [{'item': 'blindfold', 'point': 'face', 'color': 'purple'}],
    [{'item': 'blindfold', 'point': 'face', 'color': 'black'},
     {'item': 'curse_marks', 'point': 'face', 'color': 'black'}],
    [{'item': 'blindfold', 'point': 'face', 'color': 'black'}] * 5,
    [{}], [None], None, 'cap',
])
def test_accessories_rejected_without_writes(client, headers, accessories):
    value = payload()
    value['accessories'] = accessories
    assert client.put('/api/v1/club/avatar', headers=headers, json=value).status_code == 422
    portable = outfit()
    portable['accessories'] = accessories
    assert client.put('/api/v1/club/outfits/1', headers=headers,
                      json={'name': 'Invalid', 'outfit': portable}).status_code == 422
    assert client.get('/api/v1/club/avatar', headers=headers).json()['revision'] == 0
    assert client.get('/api/v1/club/outfits', headers=headers).json()['slots'] == [None] * 3


def test_accessories_round_trip_in_avatar_and_outfit_code(client, headers):
    accessories = [{'item': 'rapier', 'point': 'waist', 'color': 'silver'},
                   {'item': 'blindfold', 'point': 'face', 'color': 'black'},
                   {'item': 'black_sword', 'point': 'back', 'color': 'black'}]
    avatar = '/api/v1/club/avatar'
    outfits = '/api/v1/club/outfits'
    result = client.put(avatar, headers=headers, json={**payload(), 'accessories': accessories})
    assert result.status_code == 200, result.text
    assert client.get(avatar, headers=headers).json()['accessories'] == accessories
    look = {**outfit(), 'accessories': accessories}
    saved = client.put(outfits + '/1', headers=headers,
                       json={'name': 'Accessories', 'outfit': look})
    assert saved.status_code == 200, saved.text
    code = saved.json()['code']
    assert len(code) == 44
    decoded = client.post(outfits + '/decode', headers=headers, json={'code': code})
    assert decoded.json() == {'outfit': look}
    assert client.get(outfits, headers=headers).json()['slots'][0] == saved.json()
    corrupt = code[:-1] + ('1' if code[-1] == '0' else '0')
    invalid = client.post(outfits + '/decode', headers=headers, json={'code': corrupt})
    assert invalid.status_code == 422
