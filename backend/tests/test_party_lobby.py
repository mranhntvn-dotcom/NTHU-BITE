"""Member-only seats, public appearances, preview privacy and Taiwan time choices."""
import time
from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from app.modules.auth.models import User
from app.modules.food.models import Canteen
from app.modules.social.models import Block
from app.modules.together import parties
from app.modules.together.community_models import Member


def register(client, name):
    result = client.post('/api/v1/auth/register', json={
        'username': name, 'display_name': name, 'password': 'synthetic-lobby-password'})
    assert result.status_code == 201
    body = result.json()
    return body['user']['id'], {'Authorization': 'Bearer ' + body['access_token']}


@pytest.fixture
def table(client, headers, session_factory):
    with session_factory() as db:
        db.add(Canteen(id=707, name='Lobby hall', area='Test', source='fixture'))
        db.commit()
    response = client.post('/api/v1/together/parties', headers=headers, json={
        'title': 'Lobby lunch', 'canteen_id': 707, 'scheduled_at': int(time.time()) + 60,
        'capacity': 5, 'client_key': 'avatar-lobby-test'})
    assert response.status_code == 201, response.text
    return response.json()


def test_lobby_requires_current_membership_and_seats_follow_join_order(
    client, headers, account, table, session_factory
):
    from test_outfits import outfit
    saved = client.put('/api/v1/club/outfits/1', headers=headers,
                       json={'name': 'Private lobby outfit', 'outfit': outfit()})
    assert saved.status_code == 200, saved.text
    first_id, first = register(client, 'lobby_first')
    second_id, second = register(client, 'lobby_second')
    url = '/api/v1/together/parties/' + table['id']
    assert client.get(url + '/lobby').status_code == 401
    assert client.get(url + '/lobby', headers=first).status_code == 404
    assert client.get(url, headers=first).json()['members_preview'] == []
    for guest in (first, second):
        assert client.post(url + '/join', headers=guest).status_code == 200
    with session_factory() as db:
        # Deliberately move the host after guests to prove host-first ordering.
        for user_id, joined in ((first_id, 1), (second_id, 2), (account['user']['id'], 3)):
            db.get(Member, (table['conversation_id'], user_id)).joined_at = joined
        db.get(User, first_id).is_private = True
        db.commit()
    assert client.post(url + '/check-in', headers=first).status_code == 200
    response = client.get(url + '/lobby', headers=second)
    assert response.status_code == 200, response.text
    lobby = response.json()
    assert lobby['party_id'] == table['id'] and lobby['canteen_name'] == 'Lobby hall'
    assert lobby['attendance_state'] == 'open'
    assert [s['index'] for s in lobby['seats']] == [0, 1, 2, 3, 4]
    people = [s['member'] for s in lobby['seats'][:3]]
    assert [m['user_id'] for m in people] == [account['user']['id'], first_id, second_id]
    assert [m['host'] for m in people] == [True, False, False]
    assert [m['me'] for m in people] == [False, False, True]
    assert [m['checked_in'] for m in people] == [False, True, False]
    assert all(m['appearance']['body']['height_cm'] is None for m in people)
    assert all(m['appearance']['model_id'] == 'bite_avatar_v3' for m in people)
    assert all(m['appearance']['pose'] == 'Idle' for m in people)
    assert 'saved_outfits' not in str(lobby)
    assert saved.json()['code'] not in str(lobby)
    assert 'Private lobby outfit' not in str(lobby)
    assert lobby['seats'][3:] == [{'index': 3, 'member': None}, {'index': 4, 'member': None}]
    assert client.get('/api/v1/club/avatars/' + first_id, headers=second).status_code == 404
    preview = client.get(url, headers=second).json()['members_preview']
    assert [p['display_name'] for p in preview] == [
        'Synthetic student', 'lobby_first', 'lobby_second']
    assert all(set(p) == {'display_name', 'avatar_path'} for p in preview)
    assert client.post(url + '/leave', headers=first).status_code == 200
    assert client.get(url + '/lobby', headers=first).status_code == 404
    seats = client.get(url + '/lobby', headers=headers).json()['seats']
    assert [s['member']['user_id'] for s in seats if s['member']] == [
        account['user']['id'], second_id]
    assert client.get(url, headers=first).json()['members_preview'] == []


def test_block_between_members_denies_lobby(client, headers, table, session_factory):
    first_id, first = register(client, 'blocked_lobby_first')
    second_id, second = register(client, 'blocked_lobby_second')
    url = '/api/v1/together/parties/' + table['id']
    for guest in (first, second):
        assert client.post(url + '/join', headers=guest).status_code == 200
    with session_factory() as db:
        db.add(Block(owner_id=first_id, target_id=second_id))
        db.commit()
    for guest in (first, second):
        assert client.get(url + '/lobby', headers=guest).status_code == 404


@pytest.mark.parametrize('hour', [0, 12, 23])
def test_time_options_are_seven_taiwan_days_and_future_only(
    client, headers, monkeypatch, hour
):
    now = datetime(2026, 11, 8, hour, 15, tzinfo=ZoneInfo('Asia/Taipei'))
    monkeypatch.setattr(parties, 'time', SimpleNamespace(time=lambda: now.timestamp()))
    url = '/api/v1/together/parties/time-options'
    assert client.get(url).status_code == 401
    response = client.get(url, headers=headers)
    assert response.status_code == 200, response.text
    options = response.json()
    assert [d['date'] for d in options['days']] == [
        '2026-11-08', '2026-11-09', '2026-11-10', '2026-11-11',
        '2026-11-12', '2026-11-13', '2026-11-14']
    assert all(d['label'] for d in options['days'])
    for slot in options['slots']:
        candidate = datetime.fromisoformat('2026-11-08T' + slot['time']).replace(tzinfo=now.tzinfo)
        assert candidate > now
        assert slot['meal'] in ('lunch', 'dinner')
    tomorrow = (now + timedelta(days=1)).date().isoformat()
    future = client.get(url, headers=headers, params={'date': tomorrow}).json()
    assert len(future['slots']) >= 4
    assert client.get(url, headers=headers, params={'date': '2026-11-07'}).status_code == 422
