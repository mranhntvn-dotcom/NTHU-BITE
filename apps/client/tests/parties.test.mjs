import assert from 'node:assert/strict';
import test from 'node:test';
import { createApiClient } from '../src/api/client.ts';

function transportFixture() {
  const requests = [];
  const api = createApiClient({ baseUrl: 'http://bite.test/api/v1', getToken: async () => 'fixture-token',
    transport: async (url, init) => {
      requests.push({ url, init });
      return new Response(JSON.stringify({ items: [], next_offset: null }), {
        status: 200, headers: { 'Content-Type': 'application/json' },
      });
    },
  });
  return { api, requests };
}

test('table browsing preserves canteen pagination, authentication and cancellation', async () => {
  const { api, requests } = transportFixture();
  await api.parties(7, 20);
  assert.equal(requests[0].url, 'http://bite.test/api/v1/together/parties?offset=20&canteen_id=7');
  assert.equal(requests[0].init.headers.get('Authorization'), 'Bearer fixture-token');
  await api.parties();
  assert.equal(requests[1].url, 'http://bite.test/api/v1/together/parties?offset=0');
  const controller = new AbortController();
  controller.abort();
  await assert.rejects(api.parties(undefined, 0, controller.signal), error => error.code === 'cancelled');
  assert.equal(requests.length, 2);
});

test('table creation retries preserve payload identity without sending a claimed actor', async () => {
  const { api, requests } = transportFixture();
  const input = { title: 'Lunch club', note: '', canteen_id: 3, scheduled_at: 1800000000,
    capacity: 4, client_key: 'preserved-table-request' };
  await api.createParty(input);
  await api.createParty(input);
  assert.equal(requests[0].url, 'http://bite.test/api/v1/together/parties');
  assert.equal(requests[0].init.method, 'POST');
  assert.deepEqual(JSON.parse(requests[0].init.body), input);
  assert.equal(requests[0].init.body, requests[1].init.body);
  assert.equal(requests[0].init.headers.get('Authorization'), 'Bearer fixture-token');
});

test('table membership and attendance actions use encoded resources and no claimed proof', async () => {
  const { api, requests } = transportFixture();
  for (const action of ['join', 'leave', 'cancel', 'check-in']) await api.partyAction('a/b', action);
  assert.deepEqual(requests.map(({ url }) => url), [
    'http://bite.test/api/v1/together/parties/a%2Fb/join',
    'http://bite.test/api/v1/together/parties/a%2Fb/leave',
    'http://bite.test/api/v1/together/parties/a%2Fb/cancel',
    'http://bite.test/api/v1/together/parties/a%2Fb/check-in',
  ]);
  for (const { init } of requests) {
    assert.equal(init.method, 'POST');
    assert.equal(init.body, undefined);
    assert.equal(init.headers.get('Authorization'), 'Bearer fixture-token');
  }
});
