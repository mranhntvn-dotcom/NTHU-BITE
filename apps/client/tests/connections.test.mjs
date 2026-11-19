import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createApiClient } from '../src/api/client.ts';

test('profile/default feed stays own-only; following scope and friend invite are explicit', async () => {
  const calls = [];
  const api = createApiClient({
    baseUrl: 'http://localhost:8000/api/v1', getToken: async () => 'synthetic-session',
    transport: async (url, init) => {
      calls.push({ url: new URL(url), init });
      return new Response(JSON.stringify([]));
    },
  });
  await api.posts();
  await api.posts(20, undefined, 'following');
  await api.inviteFriend('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 1001);
  assert.equal(calls[0].url.searchParams.get('scope'), 'own');
  assert.equal(calls[1].url.searchParams.get('scope'), 'following');
  assert.equal(calls[1].url.searchParams.get('offset'), '20');
  assert.deepEqual(JSON.parse(calls[2].init.body), { friend_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', canteen_id: 1001 });
  assert.ok(calls.every(call => call.init.headers.get('Authorization') === 'Bearer synthetic-session'));
  assert.ok(calls.every(call => !call.url.href.includes('synthetic-session')));
});

test('only the own QR endpoint extends the media allowlist; code generation uses bearer', async () => {
  const calls = [];
  const api = createApiClient({
    baseUrl: 'http://localhost:8000/api/v1', getToken: async () => 'synthetic-qr-session',
    transport: async (url, init) => {
      calls.push({ url, init });
      if (url.endsWith('/image')) return new Response(new Uint8Array([137, 80, 78, 71]), {
        headers: { 'Content-Type': 'image/png' },
      });
      return new Response(JSON.stringify({ code: 'A'.repeat(20), qr_path: '/social/friend-code/image' }));
    },
  });
  await api.friendCode();
  const image = await api.image('/social/friend-code/image');
  assert.equal(image.type, 'image/png');
  assert.ok(calls.every(call => call.init.headers.get('Authorization') === 'Bearer synthetic-qr-session'));
  for (const path of ['/social/friend-code/../../auth/me', '/social/friend-code/another/image',
    '/social/friend-code/image?token=synthetic-qr-session', 'https://qr.example/image']) {
    assert.throws(() => api.image(path), /Photo unavailable/);
  }
  assert.equal(calls.length, 2);
});
