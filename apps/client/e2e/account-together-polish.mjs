// Compiled Expo UI + real disposable FastAPI/SQLite; no fabricated success responses.
import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { mkdir, writeFile } from 'node:fs/promises';
import { attachInProcess } from './in-process-transport.mjs';

const output = '../../.cache/account-together-polish-web';
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
const cleanup = process.env.BITE_WEB_HTTP === '1' ? async () => {} : await attachInProcess(context);
const origin = 'http://127.0.0.1:8766', base = 'http://127.0.0.1:8765/api/v1';
const checks = [], errors = [], failedRequests = [];
const button = (scope, name) => scope.getByRole('button', { name, exact: true });
const input = (scope, name) => scope.getByRole('textbox', { name, exact: true });
const record = check => { checks.push(check); console.log('PASS: ' + check); };
const tab = (page, name) => page.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') }).click();
const dialog = page => page.getByRole('dialog').last();
async function person(username) {
  const page = await context.newPage();
  page.on('pageerror', e => errors.push(e.message));
  page.on('requestfailed', request => failedRequests.push({ url: request.url(), error: request.failure()?.errorText }));
  await page.goto(origin);
  await button(page, 'New here? Create account').click();
  await input(page, 'Username').fill(username);
  await page.getByLabel(/^Password/).fill('synthetic-browser-password');
  const response = page.waitForResponse(r => r.url() === base + '/auth/register' && r.request().method() === 'POST');
  await button(page, 'Create account').click();
  const registered = await response;
  assert.equal(registered.status(), 201);
  const account = await registered.json();
  await expect(page.getByText('8 matching dishes', { exact: true })).toBeVisible();
  return { page, id: account.user.id, token: account.access_token };
}
async function call(person, method, path, data, expected = 200) {
  const result = await person.page.evaluate(async ({ base, token, method, path, data }) => {
    const response = await fetch(base + path, { method,
      headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' },
      body: data === undefined ? undefined : JSON.stringify(data) });
    return { status: response.status, body: response.status === 204 ? null : await response.json() };
  }, { base, token: person.token, method, path, data });
  assert.equal(result.status, expected, `${method} ${path}: ${JSON.stringify(result.body)}`);
  return result.body;
}
async function settings(page) { await tab(page, 'Profile'); await button(page, 'Settings').click(); }
async function together(page, section) {
  await tab(page, 'Together'); await button(page, section).first().click();
}
async function findPerson(page, username) {
  await together(page, 'Friends');
  await input(page, 'Find a username').fill(username);
  await button(page, 'Search people').click();
}
try {
  const a = await person('polishalice'), b = await person('polishbobby'), c = await person('polishcarol');
  const catalog = await call(a, 'GET', '/together/matching/catalog');
  const first = catalog.dishes[0], second = catalog.dishes[1];

  await tab(a.page, 'Profile'); await button(a.page, 'Edit profile').click();
  await input(dialog(a.page), 'Display name').fill('Alice at the table');
  await input(dialog(a.page), 'Bio (optional, up to 240 characters)').fill('Good meals and thoughtful company.');
  await button(a.page, 'Save profile').click();
  await expect(button(a.page, 'Save profile')).toHaveCount(0);
  assert.equal((await call(a, 'GET', '/auth/me')).display_name, 'Alice at the table');
  await settings(a.page);
  await a.page.getByRole('switch', { name: 'Reduce motion', exact: true }).click();
  await a.page.getByRole('switch', { name: 'Match introductions', exact: true }).click();
  await button(a.page, 'Friends').click();
  await button(a.page, 'Save preferences').click();
  await expect(a.page.getByText('Your preferences are saved.', { exact: true })).toBeVisible();
  const preferences = await call(a, 'GET', '/auth/preferences');
  assert.equal(preferences.reduced_motion, true);
  assert.equal(preferences.celebrate_matches, false);
  assert.equal(preferences.default_post_visibility, 'friends');
  await a.page.getByRole('switch', { name: 'Bibi suggestions', exact: true }).click();
  await button(a.page, 'Back').click(); await button(a.page, 'Keep editing').click();
  await expect(a.page.getByRole('switch', { name: 'Bibi suggestions', exact: true })).not.toBeChecked();
  await button(a.page, 'Back').click(); await button(a.page, 'Discard preference changes').click();
  await settings(a.page);
  await expect(a.page.getByRole('switch', { name: 'Reduce motion', exact: true })).toBeChecked();
  await expect(a.page.getByRole('switch', { name: 'Bibi suggestions', exact: true })).toBeChecked();
  await button(a.page, 'Switch to private').click(); await button(a.page, 'Confirm privacy change').click();
  await expect(button(a.page, 'Switch to public')).toBeVisible();
  await a.page.screenshot({ path: output + '/settings.png', fullPage: true });
  await button(a.page, 'Back').click();
  record('Account: profile edits, persistent settings, unsaved-change choices and private-account confirmation');

  await button(a.page, 'Edit passport').click();
  await input(dialog(a.page), 'An invitation in your own words').fill('Always happy to share a table.');
  await button(dialog(a.page), first.name).click();
  await button(dialog(a.page), 'My comfort meal').click();
  await input(dialog(a.page), 'My comfort meal').fill('Warm soup on a rainy day.');
  await button(a.page, 'Save passport').click();
  await expect(button(a.page, 'Save passport')).toHaveCount(0);
  assert.equal(await call(b, 'GET', `/social/people/${a.id}/food-profile`), null);
  await button(a.page, 'Edit passport').click(); await button(dialog(a.page), 'Public').click();
  await button(a.page, 'Save passport').click();
  await expect(button(a.page, 'Save passport')).toHaveCount(0);
  assert.equal(await call(b, 'GET', `/social/people/${a.id}/food-profile`), null);
  await settings(a.page); await button(a.page, 'Switch to public').click();
  await button(a.page, 'Confirm privacy change').click();
  await expect(button(a.page, 'Switch to private')).toBeVisible();
  await button(a.page, 'Back').click();
  assert.equal((await call(b, 'GET', `/social/people/${a.id}/food-profile`)).stories[0].answer, 'Warm soup on a rainy day.');
  await findPerson(c.page, 'polishalice');
  await button(c.page, "View Alice at the table's profile").click();
  await expect(c.page.getByText('Warm soup on a rainy day.', { exact: true })).toBeVisible();
  await button(c.page, 'Back').click();
  record('Food Passport: favorite/story editing, private-account precedence and permitted cross-user rendering');

  await call(a, 'POST', `/social/follows/${b.id}`);
  await call(b, 'POST', `/social/follows/${a.id}`);
  const chat = await call(a, 'POST', '/together/conversations/direct', { user_id: b.id });
  await button(a.page, 'Share this story in a chat').click();
  await button(a.page, 'Share with polishbobby').click();
  await expect(input(a.page, 'Message')).toBeVisible();
  await expect(a.page.getByText(/My comfort meal\nWarm soup on a rainy day\./)).toBeVisible();
  await together(b.page, 'Matches'); await button(b.page, 'Open chat').click();
  await expect(b.page.getByText(/My comfort meal\nWarm soup on a rainy day\./)).toBeVisible({ timeout: 15000 });
  record('Food story: explicit sharing reaches the existing authorized chat');

  await button(a.page, 'Call Bibi').click(); await button(a.page, 'Secret Menu').click();
  await button(dialog(a.page), first.name).click();
  await input(dialog(a.page), 'Your private answer').fill('A little comfort for your day.');
  await button(a.page, 'Submit private answer').click();
  const hidden = await call(b, 'GET', `/together/conversations/${chat.id}/activities`);
  assert.ok(!JSON.stringify(hidden).includes('A little comfort for your day.'));
  await button(b.page, 'Call Bibi').click();
  await expect(input(b.page, 'Find a dish for your secret pick')).toBeVisible({ timeout: 15000 });
  await button(dialog(b.page), second.name).click();
  await input(dialog(b.page), 'Your private answer').fill('Something new to try together.');
  await button(b.page, 'Submit private answer').click();
  await expect(b.page.getByText('A little comfort for your day.', { exact: true })).toBeVisible();
  await expect(a.page.getByText('Something new to try together.', { exact: true })).toBeVisible({ timeout: 15000 });
  await a.page.screenshot({ path: output + '/secret-menu.png', fullPage: true });
  await button(a.page, 'Try this together').first().click();
  await input(a.page, 'Date and time · Asia/Taipei (YYYY-MM-DD HH:mm)').fill('2026-02-31 12:00');
  await button(a.page, 'Send meal invitation').click();
  await expect(a.page.getByText('Choose a canteen and a valid date and time: YYYY-MM-DD HH:mm, in Taiwan time.', { exact: true })).toBeVisible();
  const future = new Date(Date.now() + 32 * 3600000).toISOString().slice(0, 16).replace('T', ' ');
  await input(a.page, 'Date and time · Asia/Taipei (YYYY-MM-DD HH:mm)').fill(future);
  await button(a.page, 'Send meal invitation').click();
  await expect(button(a.page, 'Send meal invitation')).toHaveCount(0);
  await button(dialog(b.page), 'Close').first().click();
  await expect(button(b.page, 'Accept meal')).toBeEnabled({ timeout: 15000 });
  await button(b.page, 'Accept meal').click();
  await expect(button(b.page, 'I attended this meal')).toBeDisabled();
  record('Secret Menu: hidden answers reveal together; meal handoff validates real calendar dates and RSVP');

  const soon = await call(a, 'POST', `/together/conversations/${chat.id}/meals`, {
    client_key: 'ticket-browser-fixture', canteen_id: first.canteen_id,
    dish_id: first.id, scheduled_at: Math.floor(Date.now() / 1000) + 5,
    note: 'Ticket browser fixture', timezone: 'Asia/Taipei',
  });
  await call(b, 'POST', `/together/conversations/${chat.id}/meals/${soon.id}/rsvp/accept`);
  for (const p of [a, b]) {
    const card = p.page.getByText('Ticket browser fixture', { exact: true }).locator('..');
    await expect(button(card, 'I attended this meal')).toBeEnabled({ timeout: 20000 });
    await button(card, 'I attended this meal').click();
    await expect(card.getByText('Your attendance is confirmed.', { exact: true })).toBeVisible();
  }
  assert.equal((await call(c, 'GET', `/together/meal-tickets?target=${a.id}`)).items.length, 0);
  for (const p of [a, b]) {
    await button(p.page, 'Back').click(); await tab(p.page, 'Profile');
    await expect(button(p.page, 'Share ticket on profiles')).toBeVisible();
    await button(p.page, 'Share ticket on profiles').click();
    await button(p.page, 'Allow profile sharing').click();
    await expect(button(p.page, 'Allow profile sharing')).toHaveCount(0);
    if (p === a) assert.equal((await call(c, 'GET', `/together/meal-tickets?target=${a.id}`)).items.length, 0);
  }
  assert.equal((await call(c, 'GET', `/together/meal-tickets?target=${a.id}`)).items.length, 1);
  await button(a.page, 'Refresh meal tickets').click();
  await expect(a.page.getByText('2/2 sharing consents. Current account privacy still applies.', { exact: true })).toBeVisible();
  await findPerson(c.page, 'polishalice'); await button(c.page, "View Alice at the table's profile").click();
  await expect(c.page.getByText('Attendance confirmed · Asia/Taipei', { exact: true })).toBeVisible();
  await a.page.screenshot({ path: output + '/passport-ticket.png', fullPage: true });
  await button(a.page, 'Stop sharing this ticket').click(); await button(a.page, 'Stop sharing').click();
  await expect(button(a.page, 'Stop sharing')).toHaveCount(0);
  await button(c.page, 'Refresh profile').click();
  await expect(c.page.getByText('Attendance confirmed · Asia/Taipei', { exact: true })).toHaveCount(0);
  await button(c.page, 'Back').click();
  record('Meal Tickets: two real UI attendance confirmations, unanimous sharing and immediate withdrawal');

  const group = await call(a, 'POST', '/together/groups', { name: 'Polish shared table', friends: [b.id], client_key: 'polish-group-fixture' });
  await call(b, 'POST', `/together/groups/${group.id}/invitations/accept`);
  await together(a.page, 'Groups'); await button(a.page, 'Open chat').click();
  await button(a.page, 'Our table').click(); await button(a.page, 'Edit table details').click();
  await input(a.page, 'What brings this table together?').fill('Friday lunch and new favorites.');
  await button(input(a.page, 'Find a signature dish').locator('../..'), first.name).click();
  await button(a.page, 'Save table details').click();
  await expect(button(a.page, 'Save table details')).toHaveCount(0);
  await button(dialog(a.page), second.name).click();
  await input(a.page, 'Why this one? (optional)').fill('Our next shared adventure.');
  await button(a.page, 'Suggest to the table').click();
  await expect(button(a.page, 'Vote · 0')).toBeVisible(); await button(a.page, 'Vote · 0').click();
  await expect(button(a.page, 'Voted · 1')).toBeVisible();
  await together(b.page, 'Groups'); await button(b.page, 'Open chat').click(); await button(b.page, 'Our table').click();
  await expect(b.page.getByText('Friday lunch and new favorites.', { exact: true })).toBeVisible();
  await expect(button(b.page, 'Edit table details')).toHaveCount(0);
  await button(b.page, 'Vote · 1').click(); await expect(button(b.page, 'Voted · 2')).toBeVisible();
  await button(a.page, 'Refresh table').click(); await expect(button(a.page, 'Voted · 2')).toBeVisible();
  await a.page.screenshot({ path: output + '/our-table.png', fullPage: true });
  await button(a.page, 'Plan a meal here').click();
  await expect(input(a.page, 'Date and time · Asia/Taipei (YYYY-MM-DD HH:mm)')).toBeVisible();
  await expect(button(dialog(a.page), second.name)).toHaveAttribute('aria-pressed', 'true');
  await button(dialog(a.page), 'Close').first().click();
  await button(dialog(b.page), 'Close').first().click();
  record('Our Table: owner details/signature, member voting and selected-dish handoff to ordinary meal planning');

  await button(a.page, 'Back').click(); await button(a.page, 'Matches').click(); await button(a.page, 'Open chat').click();
  await input(a.page, 'Message').fill('Keep this draft during a temporary outage.');
  const chatUrl = base + `/together/conversations/${chat.id}`;
  await a.page.route(chatUrl, route => route.abort('connectionfailed'));
  await expect(a.page.getByRole('alert')).toBeVisible({ timeout: 15000 });
  await expect(input(a.page, 'Message')).toHaveValue('Keep this draft during a temporary outage.');
  await a.page.unroute(chatUrl); await button(a.page, 'Try again').click();
  await expect(a.page.getByRole('alert')).toHaveCount(0);
  await input(a.page, 'Message').fill('');
  await call(b, 'POST', `/social/restrictions/${a.id}`, undefined, 204);
  await expect(input(a.page, 'Message')).toHaveCount(0, { timeout: 15000 });
  await expect(a.page.getByText('Conversation unavailable', { exact: true })).toBeVisible();
  record('Chat resilience: transport-only outage preserves the draft; real server restriction removes chat content');

  await button(a.page, 'Back').click(); await tab(a.page, 'Profile');
  for (const width of [320, 390, 1280]) {
    await a.page.setViewportSize({ width, height: 844 });
    assert.equal(await a.page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
  }
  record('Profile layout at 320/390/1280px has no horizontal page overflow');
  assert.deepEqual(errors, []);
  await writeFile(output + '/result.json', JSON.stringify({ transport: process.env.BITE_WEB_HTTP === '1' ? 'HTTP' : 'stdio TestClient', checks, errors }, null, 2));
  console.log(JSON.stringify({ checks, errors }, null, 2));
} catch (error) {
  await writeFile(output + '/failure.json', JSON.stringify({ message: error.message, checks, errors, failedRequests }, null, 2));
  for (const [index, page] of context.pages().entries()) {
    await page.screenshot({ path: output + `/failure-${index}.png`, fullPage: true }).catch(() => {});
  }
  throw error;
} finally { await cleanup(); await context.close(); await browser.close(); }
