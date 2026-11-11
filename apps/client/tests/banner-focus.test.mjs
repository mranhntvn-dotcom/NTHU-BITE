import test from 'node:test';
import assert from 'node:assert/strict';
import { createPresentationApi, emptyBanner } from '../src/api/presentation.ts';

test('banner saves include the preview focus and focus-only edits use PATCH', async () => {
  const calls = [];
  const api = createPresentationApi(
    async (path, init) => { calls.push({ transport: 'request', path, ...init }); return {}; },
    async (path, init) => { calls.push({ transport: 'upload', path, ...init }); return {}; },
    async () => new Blob(),
  );
  assert.equal(emptyBanner.focus_y, 50);
  await api.saveBanner('original-file', 3, 20);
  assert.equal(calls[0].transport, 'upload');
  assert.equal(calls[0].method, 'PUT');
  assert.deepEqual(JSON.parse(calls[0].body), { data_base64: 'original-file', revision: 3, focus_y: 20 });
  await api.setBannerFocus(80, 4);
  assert.equal(calls[1].transport, 'request');
  assert.equal(calls[1].path, '/club/banner/focus');
  assert.equal(calls[1].method, 'PATCH');
  assert.deepEqual(JSON.parse(calls[1].body), { focus_y: 80, revision: 4 });
});
