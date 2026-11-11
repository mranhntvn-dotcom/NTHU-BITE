import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createApiClient } from '../src/api/client.ts';
import { requestKey } from '../src/api/together.ts';

function fixture() {
  const calls = [];
  const api = createApiClient({ baseUrl: 'http://localhost:8000/api/v1', getToken: async () => 'test-session',
    transport: async (url, init) => { calls.push({ url: new URL(url), init });
      return new Response(JSON.stringify({ status: 'pending' })); } });
  return { api, calls };
}

test('account mutations keep direction and explicit privacy consent', async () => {
  const { api, calls } = fixture();
  await api.searchPeople('name_with%wildcards');
  await api.follow('person-id'); await api.removeFollower('person-id');
  await api.setPrivacy(false, true); await api.resolveReconnection('person-id', 'accept');
  assert.equal(calls[0].url.searchParams.get('q'), 'name_with%wildcards');
  assert.equal(calls[1].url.pathname, '/api/v1/social/follows/person-id');
  assert.equal(calls[2].url.pathname, '/api/v1/social/followers/person-id');
  assert.equal(calls[2].init.method, 'DELETE');
  assert.deepEqual(JSON.parse(calls[3].init.body), { is_private: false, approve_pending: true });
  assert.equal(calls[4].url.pathname, '/api/v1/social/reconnections/person-id/accept');
});

test('queue, messages and attendance never send a claimed actor or client credit', async () => {
  const { api, calls } = fixture();
  const key = requestKey();
  await api.joinQueue();
  await api.sendMessage('chat-id', { client_key: key, kind: 'text', text: 'Hello' });
  await api.sendMessage('chat-id', { client_key: key, kind: 'text', text: 'Hello' });
  await api.mealAttendance('chat-id', 'meal-id', true);
  assert.deepEqual(JSON.parse(calls[0].init.body), { share_matching_card: true });
  assert.equal(calls[1].init.body, calls[2].init.body);
  assert.deepEqual(JSON.parse(calls[3].init.body), { recover: true });
  for (const call of calls) {
    assert.equal(call.init.headers.get('Authorization'), 'Bearer test-session');
    assert.ok(!call.url.href.includes('test-session'));
    assert.ok(!call.init.body.includes('sender_id'));
  }
});

test('matching photos use authenticated binary transport and reject token URLs', async () => {
  const { api, calls } = fixture();
  const id = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa';
  const photo = await api.image('/together/matching/photos/' + id + '/image');
  assert.ok(photo instanceof Blob);
  assert.equal(calls[0].init.headers.get('Authorization'), 'Bearer test-session');
  assert.throws(() => api.image('/together/matching/photos/' + id + '/image?token=test'), /Photo unavailable/);
});

test('dating swipes preserve retry keys, private settings and candidate cursors', async () => {
  const { api, calls } = fixture();
  const settings = { enabled: true, meal_slots: [1, 4], budget: [60, 150], intent: 'open' };
  await api.saveDiscovery(settings);
  await api.candidates('deck-id:10');
  await api.swipe('target-id', 'like', 'stable-request-key');
  await api.swipe('target-id', 'like', 'stable-request-key');
  await api.unmatch('match-id');
  assert.deepEqual(JSON.parse(calls[0].init.body), settings);
  assert.equal(calls[1].url.searchParams.get('cursor'), 'deck-id:10');
  assert.equal(calls[2].init.body, calls[3].init.body);
  assert.deepEqual(JSON.parse(calls[2].init.body), {
    target_id: 'target-id', decision: 'like', client_key: 'stable-request-key',
  });
  assert.equal(calls[4].url.pathname, '/api/v1/together/matching/matches/match-id/unmatch');
});
