import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createServer } from 'node:http';
import { once } from 'node:events';
import { ApiError, createApiClient } from '../src/api/client.ts';

const baseUrl = 'http://localhost:8000/api/v1';
const jsonResponse = (payload, status = 200) =>
  new Response(JSON.stringify(payload), { status, headers: { 'Content-Type': 'application/json' } });

test('protected fetch attaches bearer and encodes filters safely', async () => {
  let received;
  const api = createApiClient({
    baseUrl, getToken: async () => 'synthetic-token',
    transport: async (url, init) => {
      received = { url, init };
      return jsonResponse({ items: [], total: 0, offset: 0, limit: 20 });
    },
  });
  await api.dishes({ q: 'rice & noodles', diet: 'vegan', max_price_twd: 80 });
  const url = new URL(received.url);
  assert.equal(url.searchParams.get('q'), 'rice & noodles');
  assert.equal(url.searchParams.get('max_price_twd'), '80');
  assert.equal(received.init.headers.get('Authorization'), 'Bearer synthetic-token');
  assert.equal(received.init.headers.get('Accept'), 'application/json');
});

test('login sends JSON credentials with no prior session header', async () => {
  let received;
  const api = createApiClient({
    baseUrl, getToken: async () => 'old-token',
    transport: async (url, init) => {
      received = { url, init };
      return jsonResponse({ access_token: 'new-token' });
    },
  });
  await api.login({ email: 'synthetic@example.com', password: 'synthetic-test-password' });
  assert.equal(received.url, baseUrl + '/auth/login');
  assert.equal(received.init.method, 'POST');
  assert.equal(received.init.headers.has('Authorization'), false);
  assert.equal(received.init.headers.get('Content-Type'), 'application/json');
  assert.equal(JSON.parse(received.init.body).email, 'synthetic@example.com');
});

test('missing token rejects before transport', async () => {
  let called = false;
  const api = createApiClient({
    baseUrl, transport: async () => { called = true; return jsonResponse({}); },
  });
  await assert.rejects(api.me(), error => error instanceof ApiError && error.status === 401);
  assert.equal(called, false);
});

test('expired session notifies with exactly the token used', async () => {
  let invalidated;
  const api = createApiClient({
    baseUrl, getToken: async () => 'expired-token',
    onUnauthorized: token => { invalidated = token; },
    transport: async () => jsonResponse({ error: { code: '401', message: 'Please sign in again' } }, 401),
  });
  await assert.rejects(api.me(), error => error.status === 401 && error.message === 'Please sign in again');
  assert.equal(invalidated, 'expired-token');
});

test('API validation fields survive transport', async () => {
  const fields = [{ field: 'body.budget_twd', message: 'Invalid budget' }];
  const api = createApiClient({
    baseUrl, getToken: async () => 'synthetic',
    transport: async () => jsonResponse({ error: { code: 'validation', message: 'Invalid input', fields } }, 422),
  });
  await assert.rejects(api.plan({ budget_twd: -1, meals: 1, diet: 'any', preferred_tags: [] }),
    error => error.status === 422 && error.code === 'validation' && error.fields[0].field === 'body.budget_twd');
});

test('logout handles empty 204 response', async () => {
  const api = createApiClient({
    baseUrl, getToken: async () => 'synthetic',
    transport: async () => new Response(null, { status: 204 }),
  });
  assert.equal(await api.logout(), null);
});

test('network errors do not leak transport details', async () => {
  const api = createApiClient({
    baseUrl, transport: async () => { throw new Error('private debug details'); },
  });
  await assert.rejects(api.health(), error => error.code === 'network' && !error.message.includes('private'));
});

test('timeout cancels transport and returns actionable error', async () => {
  const api = createApiClient({
    baseUrl, timeoutMs: 10,
    transport: (_url, init) => new Promise((_resolve, reject) => {
      init.signal.addEventListener('abort', () => reject(new Error('aborted')), { once: true });
    }),
  });
  await assert.rejects(api.health(), error => error.code === 'timeout');
});

test('caller cancellation is distinct from timeout', async () => {
  const controller = new AbortController();
  const api = createApiClient({
    baseUrl, getToken: async () => 'synthetic',
    transport: (_url, init) => new Promise((_resolve, reject) => {
      init.signal.addEventListener('abort', () => reject(new Error('cancelled')), { once: true });
      setTimeout(() => controller.abort(), 5);
    }),
  });
  await assert.rejects(api.canteens(controller.signal), error => error.code === 'cancelled');
});

test('malformed JSON and HTML errors are handled', async () => {
  const success = createApiClient({
    baseUrl, transport: async () => new Response('not JSON', { status: 200 }),
  });
  await assert.rejects(success.health(), error => error.code === 'response');
  const failure = createApiClient({
    baseUrl, transport: async () => new Response('<html>error</html>', { status: 500 }),
  });
  await assert.rejects(failure.health(), error => error.status === 500 && error.code === 'http');
});

test('API configuration requires HTTP or HTTPS', () => {
  assert.throws(() => createApiClient({ baseUrl: 'invalid' }), /http/);
});

test('already cancelled requests do not invoke transport', async () => {
  let called = false;
  const controller = new AbortController();
  controller.abort();
  const api = createApiClient({
    baseUrl, getToken: async () => 'synthetic',
    transport: async () => { called = true; return jsonResponse([]); },
  });
  await assert.rejects(api.canteens(controller.signal), error => error.code === 'cancelled');
  assert.equal(called, false);
});

test('real localhost HTTP round trip sends login JSON and authenticated filters', async () => {
  const received = [];
  const server = createServer(async (req, res) => {
    let body = '';
    for await (const chunk of req) body += chunk;
    received.push({ url: req.url, headers: req.headers, body });
    res.setHeader('Content-Type', 'application/json');
    if (req.url === '/api/v1/auth/login') {
      res.end(JSON.stringify({ access_token: 'roundtrip-token' }));
    } else {
      res.end(JSON.stringify({ items: [], total: 0, offset: 0, limit: 20 }));
    }
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  try {
    const api = createApiClient({
      baseUrl: 'http://127.0.0.1:' + server.address().port + '/api/v1',
      getToken: async () => 'roundtrip-token',
    });
    assert.equal((await api.login({ email: 'synthetic@example.com', password: 'synthetic-test-password' })).access_token,
      'roundtrip-token');
    const result = await api.dishes({ q: 'rice & noodles' });
    assert.equal(result.total, 0);
    assert.equal(JSON.parse(received[0].body).email, 'synthetic@example.com');
    assert.equal(received[0].headers.authorization, undefined);
    assert.equal(received[1].headers.authorization, 'Bearer roundtrip-token');
    assert.equal(new URL(received[1].url, 'http://localhost').searchParams.get('q'), 'rice & noodles');
  } finally {
    await new Promise((resolve, reject) => server.close(error => error ? reject(error) : resolve()));
  }
});
