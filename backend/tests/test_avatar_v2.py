"""Stored v1/v2 rows migrate to v3 on read without changing the database."""
import copy

import pytest
from test_avatar_v3 import payload  # Shared current API fixture for existing imports.

from app.modules.club.avatar_catalog import Outfit
from app.modules.club.outfits import decode_code
from app.modules.club.wardrobe import CharacterProfile


def legacy_value(version, body_type):
    if version == 1:
        from test_avatar_v1 import payload as old_payload
        old = old_payload()
        old.pop('revision')
        old['body'].update(build=27, legs=82, height_cm=191)
    else:
        old = payload()
        old.pop('revision')
        old.update(model_id='bite_avatar_v2', face='smile', eyes={'style': 'lash', 'color': 'blue'})
        old['body'].update(width=27, head=63, proportions=82, height_cm=191, height=0)
        old['clothing'] = {
            'top': {'item': 'nthu_tee', 'color': 'purple'},
            'bottom': {'item': 'pants', 'color': 'white'}, 'dress': None,
            'outer': {'item': 'nthu_hoodie', 'color': 'purple'},
            'shoes': {'item': 'sneakers', 'color': 'white'}}
        old['accessories'] = [{'item': 'cap', 'point': 'head', 'color': 'purple'}]
    old.update(body_type=body_type, skin='tone_6', hair={'style': 'long', 'color': 'silver'},
               pose='Wave')
    return old


@pytest.mark.parametrize('version', [1, 2])
@pytest.mark.parametrize('body_type', ['male', 'female'])
@pytest.mark.parametrize('embedded_model', [False, True])
def test_old_row_and_saved_slot_migrate_on_read(
    client, headers, account, session_factory, version, body_type, embedded_model
):
    old = legacy_value(version, body_type)
    if not embedded_model:
        old.pop('model_id', None)
    else:
        old['model_id'] = f'bite_avatar_v{version}'
    portable = copy.deepcopy(old)
    portable.pop('pose')
    portable['body'].pop('height_cm')
    portable['body'].pop('height', None)
    saved = {'slot': 2, 'name': 'My old look', 'code': 'BITE-01A8-Z8XD-G218-01G7-HKNY',
             'outfit': portable, 'updated_at': 1234}
    old['saved_outfits'] = [None, saved, None]
    original = copy.deepcopy(old)
    with session_factory() as db:
        db.add(CharacterProfile(user_id=account['user']['id'], model_id=f'bite_avatar_v{version}',
                                appearance=old, revision=4, updated_at=1234))
        db.commit()
    response = client.get('/api/v1/club/avatar', headers=headers)
    assert response.status_code == 200, response.text
    value = response.json()
    assert value['model_id'] == 'bite_avatar_v3' and value['revision'] == 4
    assert value['body_type'] == body_type and value['skin'] == 'tone_6'
    assert value['hair'] == {'style': 'short' if body_type == 'male' else 'bob', 'color': 'silver'}
    assert value['body'] == {'width': 27, 'head': 50 if version == 1 else 63,
                             'proportions': 82, 'height_cm': 191, 'height': 84}
    assert value['face'] == ('bright' if body_type == 'male' else 'sweet')
    assert value['eyes'] == {'color': 'brown'} and value['pose'] == 'Idle'
    assert value['accessories'] == [] and 'saved_outfits' not in value
    expected_bottom = 'wide_pants' if body_type == 'male' else 'pleated_skirt'
    assert value['clothing']['bottom']['item'] == expected_bottom
    slots = client.get('/api/v1/club/outfits', headers=headers)
    assert slots.status_code == 200, slots.text
    migrated = slots.json()['slots'][1]
    assert migrated['name'] == saved['name'] and migrated['updated_at'] == 1234
    assert migrated['slot'] == 2 and migrated['code'] != saved['code']
    Outfit.model_validate(migrated['outfit'])
    assert decode_code(migrated['code']) == migrated['outfit']
    assert migrated['outfit']['body'] == {
        k: value['body'][k] for k in ('width', 'head', 'proportions')}
    with session_factory() as db:
        row = db.get(CharacterProfile, account['user']['id'])
        assert row.appearance == original and row.model_id == f'bite_avatar_v{version}'
        assert row.revision == 4 and row.updated_at == 1234
    draft = {k: v for k, v in value.items() if k != 'model_id'}
    draft['body'].pop('height')
    updated = client.put('/api/v1/club/avatar', headers=headers, json=draft)
    assert updated.status_code == 200, updated.text
    assert client.get('/api/v1/club/outfits', headers=headers).json()['slots'][1] == migrated
    with session_factory() as db:
        row = db.get(CharacterProfile, account['user']['id'])
        assert row.model_id == row.appearance['model_id'] == 'bite_avatar_v3'
        assert row.revision == 5


def test_v1_without_body_type_uses_male_default(client, headers, account, session_factory):
    old = legacy_value(1, 'male')
    old.pop('body_type')
    with session_factory() as db:
        db.add(CharacterProfile(user_id=account['user']['id'], model_id='bite_avatar_v1',
                                appearance=old, revision=1, updated_at=1234))
        db.commit()
    value = client.get('/api/v1/club/avatar', headers=headers).json()
    assert value['body_type'] == 'male' and value['face'] == 'bright'


def test_slot_write_persists_v3_for_old_profile_and_other_slots(
    client, headers, account, session_factory
):
    from test_outfits import outfit
    old = legacy_value(2, 'female')
    old_outfit = copy.deepcopy(old)
    old_outfit.pop('pose')
    old_outfit['body'].pop('height_cm')
    old_outfit['body'].pop('height')
    old['saved_outfits'] = [{
        'slot': 1, 'name': 'Legacy', 'outfit': old_outfit,
        'code': 'BITE-01A8-Z8XD-G218-01G7-HKNY', 'updated_at': 1234}, None, None]
    with session_factory() as db:
        db.add(CharacterProfile(user_id=account['user']['id'], model_id='bite_avatar_v2',
                                appearance=old, revision=4, updated_at=1234))
        db.commit()
    result = client.put('/api/v1/club/outfits/2', headers=headers,
                        json={'name': 'New', 'outfit': outfit()})
    assert result.status_code == 200, result.text
    with session_factory() as db:
        row = db.get(CharacterProfile, account['user']['id'])
        assert row.model_id == row.appearance['model_id'] == 'bite_avatar_v3'
        assert row.revision == 4
        assert row.appearance['saved_outfits'][0]['outfit']['model_id'] == 'bite_avatar_v3'
        assert row.appearance['body']['height_cm'] == 191
