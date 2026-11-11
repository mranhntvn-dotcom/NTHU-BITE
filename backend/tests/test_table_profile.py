"""Server-side wardrobe consent and complete Table membership queries."""
import time

from app.modules.food.models import Canteen


def person(client, name):
    r = client.post('/api/v1/auth/register', json={
        'username': name, 'password': 'synthetic-profile-password'}).json()
    return r['user']['id'], {'Authorization': 'Bearer ' + r['access_token']}


def test_wardrobe_owner_revision_and_private_read(client, headers, account, session_factory):
    from app.modules.auth.models import User
    assert client.get('/api/v1/club/avatar').status_code == 401
    catalog = client.get('/api/v1/club/wardrobe', headers=headers)
    assert catalog.status_code == 200
    assert len(catalog.json()['items']) >= 16
    assert client.get('/api/v1/club/avatar', headers=headers).json()['revision'] == 0
    payload = {'palette': 'forest', 'pose': 'Wave', 'revision': 0}
    saved = client.put('/api/v1/club/avatar', headers=headers, json=payload)
    assert saved.status_code == 200, saved.text
    assert saved.json()['revision'] == 1
    assert client.put('/api/v1/club/avatar', headers=headers, json=payload).status_code == 409
    invalid = client.put('/api/v1/club/avatar', headers=headers,
                         json={**payload, 'palette': 'unowned-uniform', 'revision': 1})
    assert invalid.status_code == 422
    _, other = person(client, 'wardrobeviewer')
    url = '/api/v1/club/avatars/' + account['user']['id']
    assert client.get(url, headers=other).json()['clothing']['top'] == {
        'item': 'tee', 'color': 'white'}
    with session_factory() as db:
        db.get(User, account['user']['id']).is_private = True
        db.commit()
    assert client.get(url, headers=other).status_code == 404
    assert client.get(url, headers=headers).status_code == 200
    invalid = client.put('/api/v1/club/avatar', headers=other,
                         json={**payload, 'revision': 0, 'user_id': account['user']['id']})
    assert invalid.status_code == 422
    assert client.get('/api/v1/club/avatar', headers=headers).json()['clothing']['top'] == {
        'item': 'tee', 'color': 'white'}


def test_my_plans_filters_before_pagination_and_keeps_history(client, headers, session_factory):
    from app.modules.together.party_models import Party
    with session_factory() as db:
        db.add(Canteen(
            id=700, name='[DEMO] Table hall', area='Campus', source='fixture', is_demo=True))
        db.commit()
    _, guest = person(client, 'tableplanviewer')
    now = int(time.time())
    ids = []
    for n in range(23):
        r = client.post('/api/v1/together/parties', headers=headers, json={
            'title': f'Lunch {n}', 'canteen_id': 700, 'scheduled_at': now + 3600 + n * 60,
            'capacity': 3, 'client_key': f'profile-table-{n:03}'})
        assert r.status_code == 201, r.text
        ids.append(r.json()['id'])
    joined = client.post('/api/v1/together/parties/' + ids[-1] + '/join', headers=guest)
    assert joined.status_code == 200
    mine = client.get('/api/v1/together/parties?scope=mine', headers=guest).json()
    assert [r['id'] for r in mine['items']] == [ids[-1]]
    assert mine['next_offset'] is None
    summary = client.get('/api/v1/together/parties/overview', headers=guest).json()
    assert summary['next_meal']['id'] == ids[-1]
    assert summary['upcoming_count'] == 1
    detail = client.get('/api/v1/together/parties/' + ids[-1], headers=guest).json()
    assert detail['joined'] is True
    assert detail['attendance_state'] == 'not_open'
    client.post('/api/v1/together/parties/' + ids[-1] + '/leave', headers=guest)
    assert client.get('/api/v1/together/parties?scope=mine', headers=guest).json()['items'] == []
    with session_factory() as db:
        row = db.get(Party, ids[-2])
        row.scheduled_at = now - 86400
        row.status = 'cancelled'
        db.commit()
    history = client.get(
        '/api/v1/together/parties?scope=mine&state=history', headers=headers).json()
    assert any(r['id'] == ids[-2] for r in history['items'])
    assert client.get('/api/v1/together/parties?scope=invalid', headers=headers).status_code == 422
    invalid_day = client.get('/api/v1/together/parties?date=2026-02-30', headers=headers)
    assert invalid_day.status_code == 422


def test_table_time_filters_and_ongoing_attendance_are_consistent(client, headers, session_factory):
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo

    from app.modules.together.party_models import Party
    now = int(time.time())
    tomorrow = datetime.now(ZoneInfo('Asia/Taipei')).replace(
        hour=12, minute=0, second=0, microsecond=0) + timedelta(days=1)
    with session_factory() as db:
        db.add(Canteen(id=701, name='Second hall', area='Campus', source='fixture', is_demo=True))
        db.commit()
    rows = []
    for hour in (12, 18):
        r = client.post('/api/v1/together/parties', headers=headers, json={
            'title': f'Meal at {hour}', 'canteen_id': 701,
            'scheduled_at': int(tomorrow.replace(hour=hour).timestamp()),
            'capacity': 3, 'client_key': f'taipei-boundary-{hour}'})
        assert r.status_code == 201
        rows.append(r.json())
    for meal, row in zip(('lunch', 'dinner'), rows):
        url = f'/api/v1/together/parties?date={tomorrow.date()}&meal={meal}&canteen_id=701'
        assert [r['id'] for r in client.get(url, headers=headers).json()['items']] == [row['id']]
    with session_factory() as db:
        db.get(Party, rows[0]['id']).scheduled_at = now - 3600
        db.commit()
    mine = client.get('/api/v1/together/parties?scope=mine', headers=headers).json()['items']
    ongoing = next(r for r in mine if r['id'] == rows[0]['id'])
    assert ongoing['attendance_state'] == 'open'
    assert ongoing['joinable'] is False
    overview = client.get('/api/v1/together/parties/overview', headers=headers).json()
    assert overview['next_meal']['id'] == ongoing['id']
    explore = client.get('/api/v1/together/parties', headers=headers).json()
    assert ongoing['id'] not in [r['id'] for r in explore['items']]


def test_character_block_and_table_detail_privacy(client, headers, account, session_factory):
    from app.modules.social.models import Block
    other_id, other = person(client, 'blockedcharacter')
    with session_factory() as db:
        db.add(Block(owner_id=account['user']['id'], target_id=other_id))
        db.commit()
    url = '/api/v1/club/avatars/' + account['user']['id']
    assert client.get(url, headers=other).status_code == 404
    missing = client.get(
        '/api/v1/club/avatars/00000000-0000-0000-0000-000000000000', headers=headers)
    assert missing.status_code == 404
    overview = client.get('/api/v1/together/parties/overview', headers=other).json()
    assert overview['next_meal'] is None
