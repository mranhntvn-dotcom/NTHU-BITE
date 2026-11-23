import assert from 'node:assert/strict';
import { test } from 'node:test';
import { createVisionApi } from '../src/api/vision.ts';

test('receipt requests leave upload time beyond the server provider deadline', async () => {
  const api = createVisionApi(async (path, init, protectedRequest, _format, timeoutMs) => {
    assert.equal(path, '/vision/receipt');
    assert.equal(init.method, 'POST');
    assert.equal(protectedRequest, true);
    assert.ok(timeoutMs > 100_000);
  });

  await api.readReceipt('aW1hZ2U=');
});
