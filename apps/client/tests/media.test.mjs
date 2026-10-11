import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createApiClient } from '../src/api/client.ts';

const id = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa';
test('private images fetch binary using bearer headers and never token URLs', async () => {
  let call;
  const api = createApiClient({
    baseUrl: 'http://localhost:8000/api/v1', getToken: async () => 'private-token',
    transport: async (url, init) => {
      call = { url, init };
      return new Response(new Uint8Array([255, 216, 255]), {
        headers: { 'Content-Type': 'image/jpeg' },
      });
    },
  });
  const blob = await api.image('/social/posts/' + id + '/image');
  assert.equal(blob.type, 'image/jpeg');
  assert.equal(blob.size, 3);
  assert.equal(call.init.headers.get('Authorization'), 'Bearer private-token');
  assert.equal(call.url.includes('private-token'), false);
  assert.throws(() => api.image('https://other.test/image'), /Photo unavailable/);
  assert.throws(() => api.image('/social/posts/../../auth/me'), /Photo unavailable/);
});
test('media expiry revokes the token used and preserves actionable error', async () => {
  let expired;
  const api = createApiClient({
    baseUrl: 'http://localhost:8000/api/v1', getToken: async () => 'expired',
    onUnauthorized: token => { expired = token; },
    transport: async () => new Response(JSON.stringify({
      error: { code: '401', message: 'Please sign in again' },
    }), { status: 401 }),
  });
  await assert.rejects(api.image('/together/memories/' + id + '/image'),
    error => error.status === 401);
  assert.equal(expired, 'expired');
});
test('manual confirmation omits coordinates and deletion handles 204', async () => {
  const calls = [];
  const api = createApiClient({
    baseUrl: 'http://localhost:8000/api/v1', getToken: async () => 'synthetic',
    transport: async (url, init) => {
      calls.push({ url, init });
      return new Response(null, { status: 204 });
    },
  });
  await api.confirmSession(id, { method: 'manual', recover: true });
  await api.deletePost(id);
  assert.deepEqual(JSON.parse(calls[0].init.body), { method: 'manual', recover: true });
  assert.equal(calls[1].init.method, 'DELETE');
});

test('avatar image and mutations use bearer headers without owner claims or token URLs', async () => {
  const calls = [];
  const api = createApiClient({
    baseUrl: 'http://localhost:8000/api/v1', getToken: async () => 'avatar-token',
    transport: async (url, init) => {
      calls.push({ url, init });
      if (url.endsWith('/image')) return new Response(new Uint8Array([255, 216, 255]));
      return new Response(JSON.stringify({ avatar_path: null }));
    },
  });
  await api.image('/auth/avatars/' + id + '/image');
  await api.setAvatar('synthetic-image');
  await api.removeAvatar();
  assert.ok(calls.every(call => call.init.headers.get('Authorization') === 'Bearer avatar-token'));
  assert.ok(calls.every(call => !call.url.includes('avatar-token')));
  assert.deepEqual(JSON.parse(calls[1].init.body), { image_base64: 'synthetic-image' });
  assert.equal(calls[2].init.method, 'DELETE');
  assert.throws(() => api.image('/auth/avatars/' + id + '/image?token=avatar-token'), /Photo unavailable/);
});
