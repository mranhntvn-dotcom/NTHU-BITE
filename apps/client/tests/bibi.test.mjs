import assert from 'node:assert/strict';
import { test } from 'node:test';

test('Bibi searches send only the entered request and preserve cancellation', async () => {
  const { createBibiApi } = await import('../src/api/bibi.ts');
  const controller = new AbortController();
  const calls = [];
  const response = { provider: 'local', dishes: [], total: 0, warnings: ['No matches'] };
  const api = createBibiApi(async (path, init) => {
    calls.push({ path, init });
    return response;
  });
  assert.equal(await api.bibiSearch('vegan rice under 100', controller.signal), response);
  assert.equal(calls[0].path, '/food/bibi');
  assert.equal(calls[0].init.method, 'POST');
  assert.deepEqual(JSON.parse(calls[0].init.body), { prompt: 'vegan rice under 100', limit: 5 });
  assert.equal(calls[0].init.signal, controller.signal);
});

test('Bibi keeps upstream errors actionable', async () => {
  const { createBibiApi } = await import('../src/api/bibi.ts');
  const error = new Error('Try again in a minute.');
  const api = createBibiApi(async () => { throw error; });
  await assert.rejects(api.bibiSearch('rice'), failure => failure === error);
});
