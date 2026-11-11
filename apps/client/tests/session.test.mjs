import assert from 'node:assert/strict';
import { test } from 'node:test';
import { SessionManager, parseSavedSession } from '../src/auth/session.ts';

const token = 'a'.repeat(43);
const user = { id: 'user-1', username: 'synthetic', display_name: 'Test', bio: '', created_at: 1 };
const response = { access_token: token, expires_at: 2000, token_type: 'bearer', user };
const json = (value, status = 200) => new Response(JSON.stringify(value), { status });

test('avatar updates profile state without persisting profile/media into token storage', async () => {
  const storage = store();
  const profile = { ...user, avatar_path: '/auth/avatars/aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa/image' };
  const auth = manager(storage, async url => json(url.endsWith('/auth/login') ? response : profile));
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  await auth.updateAvatar('synthetic-photo');
  assert.equal(auth.getState().user.avatar_path, profile.avatar_path);
  assert.deepEqual(JSON.parse(await storage.get()), { access_token: token, expires_at: 2000 });
});

test('late avatar response cannot restore a cleared account', async () => {
  let resolveAvatar;
  let markRequested;
  const pending = new Promise(resolve => { resolveAvatar = resolve; });
  const requested = new Promise(resolve => { markRequested = resolve; });
  const auth = manager(store(), async url => {
    if (url.endsWith('/auth/login')) return json(response);
    markRequested();
    return pending;
  });
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  const saving = auth.updateAvatar('synthetic-photo');
  await requested;
  await auth.clear();
  resolveAvatar(json({ ...user, avatar_path: '/auth/avatars/example/image' }));
  await saving;
  assert.equal(auth.getState().phase, 'anonymous');
  assert.equal(auth.getState().user, null);
});
function store(initial = null) {
  let value = initial;
  return { get: async () => value, set: async v => { value = v; }, remove: async () => { value = null; } };
}
function manager(storage, transport, now = () => 1000) {
  return new SessionManager(storage, { baseUrl: 'http://localhost:8000/api/v1', transport }, now);
}

test('persisted session contains token and expiry only, never profile/password', async () => {
  const storage = store();
  const auth = manager(storage, async () => json(response));
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  assert.deepEqual(JSON.parse(await storage.get()), { access_token: token, expires_at: 2000 });
  assert.equal(auth.getState().phase, 'authenticated');
  assert.equal(auth.getState().user.id, user.id);
});

test('invalid, expired or extra-field sessions are rejected', () => {
  for (const value of [null, 'malformed', '{}', JSON.stringify({ access_token: 'short', expires_at: 2000 }),
    JSON.stringify({ access_token: token, expires_at: 1000 }),
    JSON.stringify({ access_token: token, expires_at: 2000, password: 'never-store' })]) {
    assert.equal(parseSavedSession(value, 1000), null);
  }
});

test('expired restoration clears storage before any network access', async () => {
  const storage = store(JSON.stringify({ access_token: token, expires_at: 999 }));
  let calls = 0;
  const auth = manager(storage, async () => { calls += 1; return json(user); });
  await auth.restore();
  assert.equal(calls, 0);
  assert.equal(await storage.get(), null);
  assert.equal(auth.getState().phase, 'anonymous');
});

test('valid restoration gets the profile from the API', async () => {
  const storage = store(JSON.stringify({ access_token: token, expires_at: 2000 }));
  const auth = manager(storage, async (url, init) => {
    assert.equal(url.endsWith('/auth/me'), true);
    assert.equal(init.headers.get('Authorization'), 'Bearer ' + token);
    return json(user);
  });
  await auth.restore();
  assert.equal(auth.getState().phase, 'authenticated');
  assert.deepEqual(auth.getState().user, user);
});

test('network restoration failure preserves token and allows retry', async () => {
  const storage = store(JSON.stringify({ access_token: token, expires_at: 2000 }));
  let reachable = false;
  const auth = manager(storage, async () => {
    if (!reachable) throw new Error('offline');
    return json(user);
  });
  await auth.restore();
  assert.equal(auth.getState().phase, 'connection-error');
  assert.notEqual(await storage.get(), null);
  reachable = true;
  await auth.restore();
  assert.equal(auth.getState().phase, 'authenticated');
});

test('server rejection clears revoked stored session', async () => {
  const storage = store(JSON.stringify({ access_token: token, expires_at: 2000 }));
  const auth = manager(storage, async () => json({ error: { code: '401', message: 'Revoked' } }, 401));
  await auth.restore();
  assert.equal(auth.getState().phase, 'anonymous');
  assert.equal(await storage.get(), null);
});

test('logout keeps session on network failure so revocation can be retried', async () => {
  const storage = store();
  let reachable = true;
  const auth = manager(storage, async url => {
    if (url.endsWith('/auth/login')) return json(response);
    if (!reachable) throw new Error('offline');
    return new Response(null, { status: 204 });
  });
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  reachable = false;
  await assert.rejects(auth.logout(), /Cannot reach/);
  assert.equal(auth.getState().phase, 'authenticated');
  reachable = true;
  await auth.logout();
  assert.equal(auth.getState().phase, 'anonymous');
  assert.equal(await storage.get(), null);
});

test('stale restore cannot resurrect a session after logout/clear', async () => {
  const storage = store(JSON.stringify({ access_token: token, expires_at: 2000 }));
  let resolveProfile;
  const auth = manager(storage, () => new Promise(resolve => { resolveProfile = resolve; }));
  const restore = auth.restore();
  await new Promise(resolve => setImmediate(resolve));
  await auth.clear();
  resolveProfile(json(user));
  await restore;
  assert.equal(auth.getState().phase, 'anonymous');
});

test('storage failure leaves an explicit memory-only session', async () => {
  const storage = store();
  storage.set = async () => { throw new Error('keychain locked'); };
  const auth = manager(storage, async () => json(response));
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  assert.equal(auth.getState().phase, 'authenticated');
  assert.match(auth.getState().message, /Secure storage is unavailable/);
  assert.equal(await storage.get(), null);
});

test('local expiry clears auth state and saved token', async () => {
  let now = 1000;
  const storage = store();
  const auth = manager(storage, async () => json(response), () => now);
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  now = 2000;
  await auth.expireIfNeeded();
  assert.equal(auth.getState().phase, 'anonymous');
  assert.equal(await storage.get(), null);
});

test('stale logout response cannot clear a newly issued session', async () => {
  const storage = store();
  let resolveLogout;
  let loginCount = 0;
  const auth = manager(storage, async url => {
    if (url.endsWith('/auth/logout')) return new Promise(resolve => { resolveLogout = resolve; });
    loginCount += 1;
    return json({ ...response, access_token: (loginCount === 1 ? 'a' : 'b').repeat(43) });
  });
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  const logout = auth.logout();
  await new Promise(resolve => setImmediate(resolve));
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  resolveLogout(new Response(null, { status: 204 }));
  await logout;
  assert.equal(auth.getState().phase, 'authenticated');
  assert.equal(JSON.parse(await storage.get()).access_token, 'b'.repeat(43));
});


test('privacy refresh stays authenticated and does not restart navigation', async () => {
  const storage = store();
  const auth = manager(storage, async url => json(url.endsWith('/auth/login') ? response :
    url.endsWith('/social/privacy') ? { is_private: true } : { ...user, is_private: true }));
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  const phases = [];
  auth.subscribe(() => phases.push(auth.getState().phase));
  await auth.updatePrivacy(true, false);
  assert.deepEqual(phases, ['authenticated']);
  assert.equal(auth.getState().user.is_private, true);
  assert.deepEqual(JSON.parse(await storage.get()), { access_token: token, expires_at: 2000 });
});

test('privacy response arriving after clear cannot restore profile data', async () => {
  let finish;
  let requested;
  const waiting = new Promise(resolve => { requested = resolve; });
  const pending = new Promise(resolve => { finish = resolve; });
  const auth = manager(store(), async url => {
    if (url.endsWith('/auth/login')) return json(response);
    if (url.endsWith('/social/privacy')) return json({ is_private: true });
    requested(); return pending;
  });
  await auth.login({ username: user.username, password: 'synthetic-test-password' });
  const saving = auth.updatePrivacy(true, false);
  await waiting; await auth.clear(); finish(json({ ...user, is_private: true }));
  await saving;
  assert.equal(auth.getState().phase, 'anonymous');
  assert.equal(auth.getState().user, null);
});
