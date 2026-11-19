import test from 'node:test';
import assert from 'node:assert/strict';
import { createClubApi } from '../src/api/club.ts';

test('club reads keep date, scope and abort signals on the shared transport', async () => {
  const requests = [];
  const controller = new AbortController();
  const api = createClubApi(async (path, init) => { requests.push({ path, init }); return { items: [] }; });
  await api.mealLogs('2026-11-08', controller.signal);
  await api.clubStats('month', controller.signal);
  await api.clubLeaderboard('faculty', controller.signal);
  assert.deepEqual(requests.map(r => r.path), ['/club/meals?date=2026-11-08&limit=500', '/club/stats?period=month', '/club/leaderboard?scope=faculty']);
  assert.ok(requests.every(r => r.init.signal === controller.signal));
});

test('explicit logging preserves retry identity and nullable actual spend', async () => {
  const calls = [];
  const api = createClubApi(async (path, init) => { calls.push({ path, init }); return {}; });
  const log = { client_key: 'same_retry', dish_id: 1, meal_date: '2026-11-08', actual_spend_twd: null };
  await api.logMeal(log);
  await api.logMeal(log);
  assert.equal(calls[0].path, '/club/meals');
  assert.equal(calls[0].init.method, 'POST');
  assert.equal(calls[0].init.body, calls[1].init.body);
  assert.deepEqual(JSON.parse(calls[0].init.body), log);
  await api.removeMealLog('id/with spaces');
  assert.equal(calls[2].path, '/club/meals/id%2Fwith%20spaces');
  assert.equal(calls[2].init.method, 'DELETE');
});

test('ranking visibility changes only with explicit saved preferences', async () => {
  const calls = [];
  const api = createClubApi(async (path, init) => { calls.push({ path, init }); return {}; });
  await api.clubPreferences();
  await api.saveClubPreferences({ faculty: null, leaderboard_opt_in: false });
  assert.equal(calls[0].path, '/club/preferences');
  assert.equal(calls[0].init.method, undefined);
  assert.equal(calls[1].init.method, 'PUT');
  assert.deepEqual(JSON.parse(calls[1].init.body), { faculty: null, leaderboard_opt_in: false });
});
