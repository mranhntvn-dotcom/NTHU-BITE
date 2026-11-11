// SHARED-AVATAR-LOBBY: rendered Expo UI against disposable real FastAPI/SQLite; no API mocks.
import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { mkdir, writeFile } from 'node:fs/promises';
import { attachInProcess } from './in-process-transport.mjs';
const output = process.env.BITE_BROWSER_OUTPUT ?? '../../.cache/avatar-lobby/browser';
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const context = await browser.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: process.env.BITE_BROWSER_MOTION === 'full' ? 'no-preference' : 'reduce' });
const cleanup = await attachInProcess(context);
const origin = 'http://127.0.0.1:8766', base = 'http://127.0.0.1:8765/api/v1';
const button = (p, name) => p.getByRole('button', { name, exact: true });
const input = (p, name) => p.getByRole('textbox', { name, exact: true });
const sheet = p => p.getByRole('dialog').last();
const checks = [], errors = []; let current, failure;
const record = text => { checks.push(text); console.log('PASS: ' + text); };
const tab = async (p, name) => { current = p; await p.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') }).click(); };
async function register(username, expectedAssetFailure = false) {
  const page = await context.newPage(); current = page;
  page.on('pageerror', e => { if (!expectedAssetFailure) errors.push(e.message); });
  await page.goto(origin); await button(page, 'New here? Create account').click();
  await input(page, 'Username').fill(username); await page.getByLabel(/^Password/).fill('synthetic-avatar-password');
  const pending = page.waitForResponse(r => r.url() === base + '/auth/register' && r.request().method() === 'POST');
  await button(page, 'Create account').click(); const account = await (await pending).json();
  await expect(page.getByRole('tab', { name: /^Table(,|$)/ })).toBeVisible();
  return { page, token: account.access_token, id: account.user.id };
}
async function call(person, method, path, data, expected = 200) {
  const result = await person.page.evaluate(async ({ base, token, method, path, data }) => {
    const r = await fetch(base + path, { method, headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' }, body: data === undefined ? undefined : JSON.stringify(data) });
    return { status: r.status, body: r.status === 204 ? null : await r.json() };
  }, { base, token: person.token, method, path, data });
  assert.equal(result.status, expected, method + ' ' + path + ' ' + JSON.stringify(result.body)); return result.body;
}
const capture = (page, name) => page.screenshot({ path: `${output}/${name}.png`, fullPage: true });
const webgl = page => page.waitForFunction(() => [...document.querySelectorAll('canvas')].some(c => c.width > 0 && (c.getContext('webgl2') || c.getContext('webgl'))));

try {
  const host = await register('avatarhost'), guest = await register('avatarguest');
  const venues = await call(host, 'GET', '/food/canteens'); assert.ok(venues.length);
  const catalog = await call(host, 'GET', '/club/wardrobe');
  const hoodie = catalog.items.find(i => i.id === 'nthu_hoodie'); assert.ok(hoodie && hoodie.slot === 'outer', 'catalog offers the NTHU hoodie as outerwear');
  const female = catalog.body_types.find(t => t.id === 'female'); assert.ok(female);
  const initial = await call(host, 'GET', '/club/avatar');
  assert.equal(initial.model_id, 'bite_avatar_v2');
  assert.deepEqual([initial.clothing.top.item, initial.clothing.top.color, initial.clothing.bottom.item, initial.clothing.bottom.color], ['tee', 'white', 'shorts', 'white']);

  // Profile: hero avatar, Roblox-like studio, layered NTHU outerwear, owner-only height.
  await tab(host.page, 'Profile');
  await expect(host.page.getByTestId('character-stage').first()).toBeVisible();
  await webgl(host.page);
  await expect.poll(() => host.page.evaluate(() => performance.getEntriesByType('resource').filter(r => r.name.includes('bite-avatar-v2')).length)).toBeGreaterThan(0);
  await expect(host.page.getByLabel('3D avatar, drag sideways to turn', { exact: true }).first()).toBeVisible({ timeout: 30000 });
  await capture(host.page, 'profile-hero');
  await button(host.page, 'Profile options').click(); await button(sheet(host.page), 'Customize avatar').click();
  await button(sheet(host.page), female.label).click();
  for (let i = 0; i < 4; i++) await button(sheet(host.page), 'Increase Height').click();
  await button(sheet(host.page), 'Outerwear').click(); await button(sheet(host.page), hoodie.label).click();
  if (hoodie.colors.length > 1) await button(sheet(host.page), hoodie.label + ' color: ' + hoodie.colors[0].label).click();
  const cap = catalog.accessories.items.find(i => i.point === 'head'); assert.ok(cap, 'catalog offers a head accessory');
  assert.deepEqual([...new Set(catalog.accessories.items.map(i => i.point))].sort(), ['back', 'face', 'hand', 'head', 'neck', 'tail', 'waist']);
  await button(sheet(host.page), 'Accessories').click(); await button(sheet(host.page), cap.label).click();
  if (cap.colors.length > 1) await button(sheet(host.page), cap.label + ' color: ' + cap.colors[1].label).click();
  await capture(host.page, 'studio-accessories');
  await button(sheet(host.page), 'Wave').click();
  await capture(host.page, 'studio');
  await button(sheet(host.page), 'Face, hair & eyes').click(); await capture(host.page, 'studio-face');
  await button(sheet(host.page), 'Outfits').click();
  await input(sheet(host.page), 'Name for outfit 1').fill('Campus day');
  await button(sheet(host.page), 'Save current look as outfit 1').click();
  const code = (await sheet(host.page).getByText(/^BITE-/).first().innerText()).trim();
  await capture(host.page, 'studio-outfits');
  await button(sheet(host.page), 'Save avatar').click(); await expect(sheet(host.page)).toHaveCount(0);
  const saved = await call(host, 'GET', '/club/avatar');
  assert.equal(saved.body_type, 'female'); assert.equal(saved.clothing.outer.item, 'nthu_hoodie');
  assert.equal(saved.body.height_cm, catalog.body.height_cm.default + 4); assert.equal(saved.pose, 'Wave');
  assert.deepEqual(saved.accessories, [{ item: cap.id, point: 'head', color: (cap.colors[1] ?? cap.colors[0]).id }]);
  const seen = await call(guest, 'GET', '/club/avatars/' + host.id);
  assert.equal(seen.body.height_cm, null); assert.equal(seen.clothing.outer.item, 'nthu_hoodie');
  const decoded = await call(guest, 'POST', '/club/outfits/decode', { code });
  assert.equal(decoded.outfit.clothing.outer.item, 'nthu_hoodie'); assert.ok(!JSON.stringify(decoded).includes('height_cm'));
  record('Studio saves body type, height, layered NTHU outerwear and an outfit code; others never get centimeters');

  await button(host.page, 'Locker').click(); await expect(host.page.getByText('Currently wearing', { exact: true })).toBeVisible();
  await expect(host.page.getByText(new RegExp('^' + hoodie.label + ' · '))).toBeVisible();
  await button(host.page, 'Only you').click(); await expect(button(host.page, 'My meals')).toBeVisible();
  await expect(button(host.page, 'Log a meal')).toBeVisible();
  await button(host.page, 'Activity').click(); await expect(host.page.getByText('Your campus heatmap', { exact: true })).toBeVisible();
  await button(host.page, 'Profile options').click(); await button(sheet(host.page), 'Preview my profile').click();
  await expect(button(host.page, 'Only you')).toHaveCount(0); await expect(button(host.page, 'Customize avatar')).toHaveCount(0);
  await capture(host.page, 'profile-preview'); await button(host.page, 'Exit preview').click();
  record('Profile tabs Posts · Tables · Locker · Only you work; preview hides private sections');

  // Table: create, join, 3D lobby with both avatars.
  await tab(host.page, 'Table');
  await button(host.page, 'Open a table').click();
  await button(sheet(host.page), venues[0].name).click(); await button(sheet(host.page), 'Continue').click();
  await button(sheet(host.page), 'Tomorrow').click(); await button(sheet(host.page), '12:30').click();
  await button(sheet(host.page), 'Continue').click(); await input(sheet(host.page), 'Table name (optional)').fill('Avatar lunch');
  await button(sheet(host.page), 'Open table').click();
  await expect(sheet(host.page).getByText('Avatar lunch', { exact: true })).toBeVisible();
  await expect(sheet(host.page).getByTestId('table-lobby-stage')).toBeVisible();
  const party = (await call(host, 'GET', '/together/parties?scope=mine')).items[0];
  await button(sheet(host.page), 'Close').click();
  await expect(button(host.page, 'Your next meal: Avatar lunch. Open lobby')).toBeVisible();
  record('Three-step creation with server time slots opens the host lobby');

  await call(guest, 'GET', '/together/parties/' + party.id + '/lobby', undefined, 404);
  await tab(guest.page, 'Table'); await button(guest.page, 'Refresh tables').click();
  await button(guest.page, 'View table: Avatar lunch').click();
  await button(sheet(guest.page), 'Join this table').click(); await button(sheet(guest.page), 'Confirm join').click();
  await expect(sheet(guest.page).getByTestId('table-lobby-stage')).toBeVisible();
  await webgl(guest.page);
  await expect(sheet(guest.page).getByLabel('3D lobby ready, 2 of ' + party.capacity + ' seats filled', { exact: true })).toBeVisible({ timeout: 30000 });
  await expect(sheet(guest.page).getByText('LOBBY · 2/' + party.capacity, { exact: true })).toBeVisible();
  await expect(sheet(guest.page).getByTestId('table-lobby-stage').getByText('You', { exact: true })).toBeVisible();
  await expect(sheet(guest.page).getByTestId('table-lobby-stage').getByText('avatarhost', { exact: true })).toBeVisible();
  const lobby = await call(guest, 'GET', '/together/parties/' + party.id + '/lobby');
  assert.equal(lobby.seats.length, party.capacity); assert.ok(lobby.seats[0].member.host); assert.ok(lobby.seats[1].member.me);
  assert.equal(lobby.seats[0].member.appearance.clothing.outer.item, 'nthu_hoodie'); assert.equal(lobby.seats[0].member.appearance.body.height_cm, null);
  await sheet(guest.page).getByTestId('table-lobby-stage').screenshot({ path: `${output}/lobby.png` });
  await capture(guest.page, 'lobby-sheet');
  record('Joining reveals the 3D lobby with host seat first; outsiders get 404');

  await button(sheet(guest.page), 'Close').click();
  await button(guest.page, 'Find a meal buddy').click(); await expect(guest.page).toHaveURL(/\/match/);
  await button(guest.page, 'Back to Table').click(); await expect(button(guest.page, 'Open a table')).toBeVisible();
  record('Meal buddy matching lives on its own /match route');
  assert.deepEqual(errors, []); record('No page errors');

  const degraded = await register('avatarfallback', true);
  await degraded.page.route('**/*.glb', route => route.fulfill({ status: 404, body: 'asset deliberately unavailable' }));
  await tab(degraded.page, 'Profile');
  await expect(degraded.page.getByLabel('Avatar preview', { exact: true }).first()).toBeVisible({ timeout: 20000 });
  await expect(degraded.page.getByText('Loading avatar…', { exact: true })).toHaveCount(0, { timeout: 20000 });
  await button(degraded.page, 'Profile options').click(); await expect(button(sheet(degraded.page), 'Customize avatar')).toBeEnabled();
  await capture(degraded.page, 'asset-failure-fallback');
  record('A failed GLB load falls back to the 2D avatar and keeps Profile usable');
} catch (e) { failure = e; console.error(e); if (current) { await capture(current, 'failure').catch(() => {}); await writeFile(`${output}/failure.txt`, await current.locator('body').innerText()).catch(() => {}); } }
finally { await writeFile(`${output}/report.json`, JSON.stringify({ checks, errors, failure: failure?.stack ?? null }, null, 2)); await cleanup(); await context.close(); await browser.close(); }
if (failure) process.exitCode = 1;
