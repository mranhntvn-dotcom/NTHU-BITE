// Actual exported Expo + disposable FastAPI. Only the lost response is simulated.
import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { mkdir, writeFile } from 'node:fs/promises';
import { attachInProcess } from './in-process-transport.mjs';

const output = process.env.BITE_BROWSER_OUTPUT ?? '../../.cache/table-profile-acceptance/browser';
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const context = await browser.newContext({ viewport: { width: 320, height: 640 }, reducedMotion: 'reduce' });
const cleanup = await attachInProcess(context);
const origin = 'http://127.0.0.1:8766', base = 'http://127.0.0.1:8765/api/v1';
const button = (page, name) => page.getByRole('button', { name, exact: true });
const input = (page, name) => page.getByRole('textbox', { name, exact: true });
const ticket = (p, title) => p.getByRole('button', { name: new RegExp('\\. ' + title + ', .*Open lobby$') });
const nextMeal = (p, title) => p.getByRole('button', { name: new RegExp('^Your next meal: ' + title + ', .*Open lobby$') });
const sheet = page => page.getByRole('dialog').last();
const checks = [], errors = [], attempts = [];
let current, failure;
const record = text => { checks.push(text); console.log('PASS: ' + text); };
async function tab(page, name) { current = page; await page.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') }).click(); }
async function register(username) {
  const page = await context.newPage(); current = page;
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(origin);
  await button(page, 'New here? Create account').click();
  await input(page, 'Username').fill(username);
  await page.getByLabel(/^Password/).fill('synthetic-acceptance-password');
  const pending = page.waitForResponse(r => r.url() === base + '/auth/register' && r.request().method() === 'POST');
  await button(page, 'Create account').click();
  const account = await (await pending).json();
  await expect(page.getByRole('tab', { name: /^Table(,|$)/ })).toBeVisible();
  return { page, token: account.access_token, id: account.user.id };
}
async function call(person, method, path, data, expected = 200) {
  const response = await person.page.evaluate(async ({ base, token, method, path, data }) => {
    const r = await fetch(base + path, { method, headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' }, body: data === undefined ? undefined : JSON.stringify(data) });
    return { status: r.status, body: r.status === 204 ? null : await r.json() };
  }, { base, token: person.token, method, path, data });
  assert.equal(response.status, expected, JSON.stringify(response.body));
  return response.body;
}
async function capture(page, name) { await page.screenshot({ path: output + '/' + name + '.png', fullPage: true }); }
async function noOverflow(page) {
  assert.ok(await page.evaluate(() => Math.max(document.body.scrollWidth, document.documentElement.scrollWidth) - innerWidth) <= 1);
  const overflow = await page.locator('[role="dialog"]').evaluateAll(dialogs => dialogs.map(d => d.scrollWidth - d.clientWidth));
  assert.ok(overflow.every(width => width <= 1), 'Dialog content must fit at 320px');
}
try {
  const host = await register('acceptance_host'), guest = await register('acceptance_guest'), outsider = await register('acceptance_outsider');
  const title = 'T'.repeat(60), name = 'N'.repeat(60), bio = 'A'.repeat(240), note = 'Meet at the entrance. '.repeat(12).slice(0, 240);
  await tab(host.page, 'Table');
  await expect(host.page.getByText('Tap + to open one and classmates can take a seat.', { exact: true })).toBeVisible();
  await host.page.setViewportSize({ width: 320, height: 720 }); await noOverflow(host.page); await capture(host.page, 'table-empty-320');
  await host.page.setViewportSize({ width: 390, height: 844 });
  const venues = await call(host, 'GET', '/food/canteens');
  await button(host.page, 'Open a table').click();
  await button(sheet(host.page), venues[0].name.replace(/^\[DEMO\]\s*/, '')).click();
  await button(sheet(host.page), 'Tomorrow').click(); await button(sheet(host.page), 'lunch 12:30').click();
  await button(sheet(host.page), 'Fewer people').click(); await button(sheet(host.page), 'Fewer people').click();
  await input(sheet(host.page), 'Table name (optional)').fill(title);
  await input(sheet(host.page), 'Note (optional)').fill(note);
  // Let the real server commit, then lose its response. Retry must recover that row.
  // The synthetic commit request bypasses this hook and uses the real stdio API.
  let committed;
  await context.route(base + '/together/parties', async route => {
    if (route.request().method() !== 'POST' || route.request().headers()['x-acceptance-commit']) return route.fallback();
    attempts.push(route.request().postDataJSON());
    if (attempts.length === 1) {
      committed = await host.page.evaluate(async ({ base, token, data }) => {
        const r = await fetch(base + '/together/parties', { method: 'POST', headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json', 'X-Acceptance-Commit': '1' }, body: JSON.stringify(data) });
        return { status: r.status, body: await r.json() };
      }, { base, token: host.token, data: attempts[0] });
      assert.equal(committed.status, 201);
      return route.abort('connectionreset');
    }
    return route.fallback();
  });
  await button(sheet(host.page), 'Open table').click();
  await expect(sheet(host.page).getByText('Cannot reach the local API. Check your connection and server.', { exact: true })).toBeVisible();
  await expect(input(sheet(host.page), 'Table name (optional)')).toHaveValue(title);
  await expect(input(sheet(host.page), 'Note (optional)')).toHaveValue(note);
  await button(sheet(host.page), 'Open table').click();
  await expect(sheet(host.page).getByText(title, { exact: true })).toBeVisible();
  assert.equal(attempts.length, 2); assert.deepEqual(attempts[0], attempts[1]);
  const mine = await call(host, 'GET', '/together/parties?scope=mine');
  assert.equal(mine.items.length, 1); assert.equal(mine.items[0].id, committed.body.id);
  await noOverflow(host.page); await capture(host.page, 'table-long-details');
  const party = mine.items[0];
  await button(sheet(host.page), 'Close').click();
  record('Lost create response retains the draft and retry key, recovers the committed table without duplication');

  await tab(guest.page, 'Table'); await button(guest.page, 'Refresh tables').click();
  await ticket(guest.page, title).click();
  await button(sheet(guest.page), 'Join this table').focus(); await guest.page.keyboard.press('Enter');
  await button(sheet(guest.page), 'Confirm join').click();
  await expect(button(sheet(guest.page), 'Show the 3D lobby')).toBeEnabled(); // joined lobby; 3D loads on demand
  await call(outsider, 'POST', '/together/parties/' + party.id + '/join', undefined, 409);
  await call(outsider, 'GET', '/together/conversations/' + party.conversation_id, undefined, 404);
  await button(sheet(guest.page), 'Leave table').click(); await button(sheet(guest.page), 'Confirm leave').click();
  await expect(guest.page.getByRole('dialog')).toHaveCount(0);
  await call(guest, 'GET', '/together/conversations/' + party.conversation_id, undefined, 404);
  await nextMeal(host.page, title).click();
  await button(sheet(host.page), 'Cancel table').click(); await button(sheet(host.page), 'Confirm cancellation').click();
  await expect(host.page.getByRole('dialog')).toHaveCount(0);
  await button(host.page, 'Past').click();
  await expect(ticket(host.page, title)).toBeVisible();
  await noOverflow(host.page); await capture(host.page, 'table-history-long-title');
  record('Keyboard join, full-table rejection, third-account chat denial, leave revocation and cancelled history work');

  await tab(host.page, 'Profile');
  await button(host.page, 'Profile options').click(); await button(sheet(host.page), 'Edit profile').click();
  await input(sheet(host.page), 'Display name').fill(name);
  await input(sheet(host.page), 'Bio (optional, up to 240 characters)').fill(bio);
  await button(sheet(host.page), 'Save profile').click();
  await expect(host.page.getByTestId('profile-hero').getByText(name, { exact: true })).toBeVisible();
  await expect(host.page.getByLabel('3D avatar, drag sideways to turn', { exact: true })).toBeVisible({ timeout: 30000 });
  await noOverflow(host.page); await capture(host.page, 'profile-long-identity');
  await call(host, 'POST', '/social/posts', { caption: 'Acceptance profile link', purpose: 'question', visibility: 'public' }, 201);
  await tab(guest.page, 'Feed'); await button(guest.page, 'For you').click();
  await button(guest.page, 'View ' + name + "'s profile").click();
  await expect(guest.page.getByText(bio, { exact: true })).toBeVisible();
  await noOverflow(guest.page); await capture(guest.page, 'person-long-identity');
  await expect(button(guest.page, 'Only you')).toHaveCount(0);
  await call(host, 'PUT', '/social/privacy', { is_private: true });
  await button(guest.page, 'Refresh profile').click();
  await expect(guest.page.getByText('This account is private. An approved follow is needed to view their bio.', { exact: true })).toBeVisible();
  await expect(guest.page.getByText(bio, { exact: true })).toHaveCount(0);
  await expect(guest.page.getByTestId('character-stage')).toHaveCount(0);
  await noOverflow(guest.page); await capture(guest.page, 'person-private-shell');
  record('Maximum-length identity/bio stay within 320px and refreshing a now-private Profile removes shared content');
  assert.deepEqual(errors, []);
} catch (error) {
  failure = error; console.error(error);
  if (current) { await capture(current, 'failure').catch(() => {}); await writeFile(output + '/failure.txt', await current.locator('body').innerText()).catch(() => {}); }
} finally {
  await writeFile(output + '/report.json', JSON.stringify({ checks, errors, failure: failure?.stack ?? null }, null, 2));
  await cleanup(); await context.close(); await browser.close();
}
if (failure) process.exitCode = 1;
