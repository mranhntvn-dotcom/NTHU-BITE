"""V3 reserves attachment points but accepts no accessories yet."""
import pytest
from test_avatar_v3 import payload
from test_outfits import outfit


@pytest.mark.parametrize('accessories', [
    [{'item': 'cap', 'point': 'head', 'color': 'black'}],
    [{'item': 'tie', 'point': 'neck', 'color': 'wine'}],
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
