import assert from 'node:assert/strict';
import test from 'node:test';
import { createApiClient } from '../api/client.ts';
import { sameActivityTarget } from './activity.ts';

test('notification targets match by both type and ID', () => {
  const post = { target_type: 'post', target_id: 'first' };
  assert.equal(sameActivityTarget(post, 'post', 'first'), true);
  assert.equal(sameActivityTarget(post, 'conversation', 'first'), false);
  assert.equal(sameActivityTarget(post, 'post', 'second'), false);
});

test('target read sends the exact target and returns the updated badge summary', async () => {
  const summary = { total: 0, social: 0, together: 0, incoming: 0, watermark: 17, targets: [] };
  const client = createApiClient({
    baseUrl: 'https://bite.example/api/v1',
    getToken: async () => 'synthetic-token',
    transport: async (url, options) => {
      assert.equal(url, 'https://bite.example/api/v1/notifications/read-target');
      assert.equal(options.method, 'POST');
      assert.equal(options.headers.get('Authorization'), 'Bearer synthetic-token');
      assert.deepEqual(JSON.parse(options.body), { target_type: 'post', target_id: 'first' });
      return Response.json(summary);
    },
  });
  assert.deepEqual(await client.readNotificationTarget('post', 'first'), summary);
});
