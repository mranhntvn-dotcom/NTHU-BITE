// Real compiled Expo UI and FastAPI; disposable SQLite/media, no mocked API responses.
import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { mkdir, writeFile } from 'node:fs/promises';
import { attachInProcess } from './in-process-transport.mjs';

const output = '../../.cache/accounts-together-web';
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
const cleanup = await attachInProcess(context);
const origin = 'http://127.0.0.1:8766';
const base = 'http://127.0.0.1:8765/api/v1';
const errors = [], checks = [];
function record(check) { checks.push(check); console.log('PASS: ' + check); }
const button = (p, name) => p.getByRole('button', { name, exact: true });
const tab = (p, name) => p.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') }).click();
async function person(name) {
  const page = await context.newPage();
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(origin);
  await button(page, 'New here? Create account').click();
  await page.getByRole('textbox', { name: 'Username', exact: true }).fill(name);
  await page.getByLabel(/^Password/).fill('synthetic-browser-password');
  const registration = page.waitForResponse(r => r.url() === base + '/auth/register' && r.request().method() === 'POST');
  await button(page, 'Create account').click();
  const response = await registration;
  assert.equal(response.status(), 201);
  const account = await response.json();
  await expect(page.getByText('8 matching dishes', { exact: true })).toBeVisible();
  return { page, id: account.user.id, token: account.access_token };
}
async function call(person, method, path, data) {
  return person.page.evaluate(async ({ base, token, method, path, data }) => {
    const result = await fetch(base + path, { method, headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' },
      body: data === undefined ? undefined : JSON.stringify(data) });
    return { status: result.status, body: result.status === 204 ? null : await result.json() };
  }, { base, token: person.token, method, path, data });
}
async function friendsView(p) { await tab(p, 'Together'); await button(p, 'Friends').first().click(); }
async function search(p, name) {
  await p.getByRole('textbox', { name: 'Find a username', exact: true }).fill(name);
  await button(p, 'Search people').click();
}
async function setup(p) {
  await tab(p, 'Together');
  await button(p, 'Find a match').click();
  await p.getByRole('textbox', { name: 'Age (18-100)', exact: true }).fill('22');
  await p.getByRole('textbox', { name: 'Your gender (self-described)', exact: true }).fill('woman');
  await p.getByRole('textbox', { name: 'A little about you', exact: true }).fill('Noodles and new food stories');
  await button(p, '[DEMO] Garden kitchen').click();
  await button(p, 'Save matching preferences').click();
  await expect(button(p, 'Save matching preferences')).toHaveCount(0);
  await button(p, 'I agree to share this matching card').click();
  await button(p, 'Join matching queue').click();
}
try {
  const a = await person('webalice'), b = await person('webbobby');
  const c = await person('webcarol'), d = await person('webdavid');
  await tab(a.page, 'Profile');
  await button(a.page, 'Settings').click();
  await button(a.page, 'Switch to private').click();
  await button(a.page, 'Confirm privacy change').click();
  await expect(button(a.page, 'Switch to public')).toBeVisible();
  await button(a.page, 'Back').click();
  await friendsView(b.page); await search(b.page, 'webalice');
  await button(b.page, 'Follow').click();
  await expect(button(b.page, 'Cancel follow request')).toBeVisible();
  assert.equal((await call(b, 'GET', '/social/counts')).body.friends, 0);
  await friendsView(a.page); await button(a.page, 'Requests').click();
  await button(a.page, 'Accept follow request').click();
  await button(a.page, 'Followers').click();
  await button(a.page, 'Follow back').click();
  assert.equal((await call(a, 'GET', '/social/counts')).body.friends, 1);
  record('Mobile web: private account, username search, pending request, accept and mutual follows');

  await setup(c.page); await expect(c.page.getByText('Looking for your meal buddy...', { exact: true })).toBeVisible();
  await setup(d.page); await expect(button(d.page, 'Open your match')).toBeVisible();
  await button(d.page, 'Open your match').click();
  await button(c.page, 'Open your match').click();
  await button(c.page, 'Say hello').click();
  await button(d.page, 'Say hello').click();
  await expect(button(c.page, 'Invite to a meal')).toBeVisible();
  await c.page.getByRole('textbox', { name: 'Message', exact: true }).fill('Hello from a real chat!');
  await button(c.page, 'Send').click();
  await expect(d.page.getByText('Hello from a real chat!', { exact: true })).toBeVisible({ timeout: 15000 });
  assert.equal((await call(c, 'GET', '/social/counts')).body.friends, 0);
  record('Mobile web: saved matching preferences, two real queue participants, match and polled chat');
  await button(c.page, 'Call Bibi').click();
  await button(c.page, 'Break the ice').click();
  await c.page.getByRole('textbox', { name: 'Your private answer', exact: true }).fill('Secret soup');
  await button(c.page, 'Submit private answer').click();
  await expect(d.page.getByText('Secret soup', { exact: false })).toHaveCount(0);
  await button(d.page, 'Call Bibi').click();
  await d.page.getByRole('textbox', { name: 'Your private answer', exact: true }).fill('Secret rice');
  await button(d.page, 'Submit private answer').click();
  await expect(d.page.getByText('Secret soup', { exact: true })).toBeVisible();
  await button(d.page, 'Close').first().click();
  record('Mobile web: Bibi answers withheld until both submit');
  await c.page.screenshot({ path: output + '/chat-bibi.png', fullPage: true });
  await button(c.page, 'Close').first().click();
  await button(c.page, 'Invite to a meal').click();
  await button(c.page, '[DEMO] Garden kitchen').click();
  const future = new Date(Date.now() + 8 * 3600000 + 86400000).toISOString().slice(0, 16).replace('T', ' ');
  await c.page.getByRole('textbox', { name: 'Date and time · Asia/Taipei (YYYY-MM-DD HH:mm)', exact: true }).fill(future);
  await button(c.page, 'Send meal invitation').click();
  await expect(button(d.page, 'Accept meal')).toBeVisible({ timeout: 15000 });
  await button(d.page, 'Accept meal').click();
  await expect(d.page.getByText('[DEMO] Garden kitchen · confirmed', { exact: true })).toBeVisible();
  record('Mobile web: direct meal invitation and individual RSVP, attendance disabled before start');
  await button(c.page, 'Members').click(); await button(c.page, 'End connection & hide').click();
  await button(c.page, 'Confirm').click();
  await expect(d.page.getByText('Conversation unavailable', { exact: true })).toBeVisible({ timeout: 15000 });
  assert.equal((await call(d, 'GET', '/social/people/' + c.id)).status, 404);
  await friendsView(c.page); await search(c.page, 'webdavid');
  await button(c.page, 'Request reconnection').click(); await button(c.page, 'Confirm').click();
  assert.equal((await call(d, 'GET', '/social/people/' + c.id)).status, 404);
  await button(d.page, 'Back').click(); await friendsView(d.page);
  await button(d.page, 'Accept reconnection and mutual follows').click();
  assert.equal((await call(c, 'GET', '/social/counts')).body.friends, 1);
  record('Mobile web: hide invalidates an open chat, owner can search, reconnect waits for recipient consent');

  await friendsView(a.page); await button(a.page, 'Groups').click();
  await button(a.page, 'Create a friends group').click();
  await a.page.getByRole('textbox', { name: 'Group name (optional)', exact: true }).fill('Browser lunch table');
  const groupChooser = a.page.waitForEvent('filechooser');
  await button(a.page, 'Choose group photo (optional)').click();
  await (await groupChooser).setFiles(process.env.BITE_WEB_PHOTO);
  await button(a.page, 'Use this photo').click();
  await expect(a.page.getByText('Your group photo is ready.', { exact: true })).toBeVisible();
  await button(a.page, 'webbobby').click();
  await button(a.page, 'Create group and send invitations').click();
  await expect(button(a.page, 'Invite to a meal')).toBeVisible();
  await friendsView(b.page); await button(b.page, 'Groups').click();
  await button(b.page, 'Accept group invitation').click();
  await button(b.page, 'Open chat').click();
  await b.page.getByRole('textbox', { name: 'Message', exact: true }).fill('Group lunch sounds good');
  await button(b.page, 'Send').click();
  await expect(a.page.getByText('Group lunch sounds good', { exact: true })).toBeVisible({ timeout: 15000 });
  await a.page.screenshot({ path: output + '/group-chat.png', fullPage: true });
  record('Mobile web: friends group with chosen private photo, invitation acceptance and group chat');
  for (const person of [a, b, c, d]) {
    assert.equal(await person.page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  }
  assert.deepEqual(errors, []);
  await writeFile(output + '/result.json', JSON.stringify({ checks, errors }, null, 2));
  console.log(JSON.stringify({ checks, errors }, null, 2));
} catch (e) {
  for (const [i, p] of context.pages().entries()) await p.screenshot({ path: output + '/failure-' + i + '.png', fullPage: true }).catch(() => {});
  throw e;
} finally { await cleanup(); await context.close(); await browser.close(); }
