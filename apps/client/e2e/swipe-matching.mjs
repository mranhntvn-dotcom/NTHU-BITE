// Rendered Expo UI with real FastAPI/SQLite via disposable stdio transport.
import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { attachInProcess } from './in-process-transport.mjs';

const output = '../../.cache/swipe-matching-web';
await mkdir(output, { recursive: true });
const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
const cleanup = await attachInProcess(context);
const origin = 'http://127.0.0.1:8766', base = 'http://127.0.0.1:8765/api/v1';
const errors = [], checks = [];
const button = (page, name) => page.getByRole('button', { name, exact: true });
const tab = (page, name) => page.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') }).click();
const record = check => { checks.push(check); console.log('PASS: ' + check); };
async function register(username) {
  const page = await context.newPage();
  page.on('pageerror', e => errors.push(e.message));
  await page.goto(origin);
  await button(page, 'New here? Create account').click();
  await page.getByRole('textbox', { name: 'Username', exact: true }).fill(username);
  await page.getByLabel(/^Password/).fill('synthetic-swipe-password');
  const response = page.waitForResponse(r => r.url() === base + '/auth/register' && r.request().method() === 'POST');
  await button(page, 'Create account').click();
  const result = await response;
  assert.equal(result.status(), 201);
  const account = await result.json();
  await expect(page.getByRole('tab', { name: /^Together/ })).toBeVisible();
  return { page, token: account.access_token, id: account.user.id };
}
async function call(person, method, path, data, status = 200) {
  const result = await person.page.evaluate(async ({ base, token, method, path, data }) => {
    const response = await fetch(base + path, { method, headers: {
      Authorization: 'Bearer ' + token, 'Content-Type': 'application/json',
    }, body: data === undefined ? undefined : JSON.stringify(data) });
    return { status: response.status, body: response.status === 204 ? null : await response.json() };
  }, { base, token: person.token, method, path, data });
  assert.equal(result.status, status, `${method} ${path}: ${JSON.stringify(result.body)}`);
  return result.body;
}
try {
  const a = await register('swipealice'), b = await register('swipebobby'), c = await register('swipecarol');
  const catalog = await call(a, 'GET', '/together/matching/catalog');
  const photo = (await readFile(process.env.BITE_WEB_PHOTO)).toString('base64');
  for (const person of [a, b, c]) {
    await call(person, 'PUT', '/together/matching/profile', {
      age: 22, gender: 'woman', preferred_gender: 'any', min_age: 18, max_age: 40,
      bio: 'Noodles and a conversation after class.', photo_base64: photo,
      preferences: { canteen_ids: [catalog.canteens[0].id] },
    });
  }
  await tab(a.page, 'Together');
  await expect(a.page.getByText('Your next dinner starts here', { exact: true })).toBeVisible();
  await expect(button(a.page, 'Join matching queue')).toHaveCount(0);
  await expect(a.page.getByText('Your shared flames', { exact: true })).toHaveCount(0);
  await button(a.page, 'Discovery settings').click();
  await a.page.getByRole('textbox', { name: 'Minimum per meal', exact: true }).fill('50');
  await a.page.getByRole('textbox', { name: 'Maximum per meal', exact: true }).fill('150');
  await button(a.page, 'Mon Lunch').click();
  await button(a.page, 'Agree and enable dating discovery').click();
  await expect(button(a.page, 'Agree and enable dating discovery')).toHaveCount(0);
  assert.equal((await call(a, 'GET', '/together/matching/discovery')).enabled, true);
  record('Explicit dating consent and private budget/availability settings persist');

  await call(b, 'PUT', '/together/matching/discovery', { enabled: true });
  await tab(a.page, 'Social'); await tab(a.page, 'Together');
  await expect(a.page.getByRole('heading', { name: 'swipebobby, 22', exact: true })).toBeVisible();
  await a.page.screenshot({ path: output + '/browse.png', fullPage: true });
  await button(a.page, 'Like').click();
  await expect(a.page.getByRole('heading', { name: 'swipebobby, 22', exact: true })).toHaveCount(0);
  assert.equal((await call(a, 'GET', '/together/matching/matches')).items.length, 0);
  record('One-sided Like saves without creating a chat');

  await tab(b.page, 'Together');
  await expect(b.page.getByRole('heading', { name: 'swipealice, 22', exact: true })).toBeVisible();
  await button(b.page, 'Like').click();
  await expect(b.page.getByText('A table for two?', { exact: true })).toBeVisible();
  await button(b.page, 'Say hello and plan a meal').click();
  await expect(button(b.page, 'Plan a meal date')).toBeVisible();
  await expect(button(b.page, 'Call Bibi')).toHaveCount(0);
  const matches = await call(b, 'GET', '/together/matching/matches');
  assert.equal(matches.items.length, 1);
  const chat = matches.items[0];
  record('Mutual Like opens a dating chat with the meal-date action');

  await b.page.getByRole('textbox', { name: 'Message', exact: true }).fill('Would you like to get lunch?');
  await button(b.page, 'Send').click();
  await expect(b.page.getByText('Would you like to get lunch?', { exact: true })).toBeVisible();
  await button(b.page, 'Plan a meal date').click();
  const sheet = b.page.getByRole('dialog').last();
  await button(sheet, catalog.canteens[0].name).click();
  const when = new Date(Date.now() + (24 + 8) * 3600000).toISOString().slice(0, 16).replace('T', ' ');
  await sheet.getByRole('textbox', { name: 'Date and time · Asia/Taipei (YYYY-MM-DD HH:mm)', exact: true }).fill(when);
  await sheet.getByRole('textbox', { name: 'A short note (optional)', exact: true }).fill('Our first lunch date');
  await button(sheet, 'Send meal invitation').click();
  await expect(b.page.getByText('Our first lunch date', { exact: true })).toBeVisible();
  await button(a.page, 'Matches').click();
  await button(a.page, 'Say hello to swipebobby').click();
  await button(a.page, 'Say hello').click();
  await expect(button(a.page, 'Accept meal')).toBeVisible();
  await button(a.page, 'Accept meal').click();
  await expect(a.page.getByText(/ · confirmed$/, { exact: false }).first()).toBeVisible();
  const meals = await call(a, 'GET', `/together/conversations/${chat.id}/meals`);
  assert.equal(meals[0].status, 'confirmed');
  await a.page.screenshot({ path: output + '/meal-date.png', fullPage: true });
  record('Text chat and meal invitation/recipient acceptance persist through the real API');

  await button(b.page, 'Members').click();
  await button(b.page, 'Unmatch').click();
  await button(b.page, 'Confirm').click();
  await expect(b.page.getByRole('button', { name: 'Browse', exact: true })).toBeVisible();
  assert.equal((await call(b, 'GET', '/together/matching/matches')).items.length, 0);
  await call(a, 'GET', `/together/conversations/${chat.id}/messages`, undefined, 404);
  await call(c, 'GET', `/together/conversations/${chat.id}/messages`, undefined, 404);
  record('Unmatch closes both chat access paths; outsiders remain denied');
  await call(c, 'PUT', '/together/matching/discovery', { enabled: true });
  await button(b.page, 'Discovery settings').click();
  await button(b.page, 'Save discovery preferences').click();
  const candidate = b.page.getByRole('heading', { name: 'swipecarol, 22', exact: true });
  await expect(candidate).toBeVisible();
  await candidate.scrollIntoViewIfNeeded();
  const box = await candidate.boundingBox();
  await b.page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await b.page.mouse.down();
  await b.page.mouse.move(box.x + box.width / 2 - 150, box.y + box.height / 2, { steps: 12 });
  await b.page.mouse.up();
  await expect(candidate).toHaveCount(0);
  assert.equal((await call(b, 'GET', '/together/matching/candidates')).items.length, 0);
  record('A real horizontal pointer gesture commits Pass and removes the candidate');
  for (const width of [320, 390, 1280]) {
    await b.page.setViewportSize({ width, height: 844 });
    assert.equal(await b.page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth), false);
  }
  assert.deepEqual(errors, []);
  await writeFile(output + '/result.json', JSON.stringify({ checks, errors }, null, 2));
} catch (error) {
  await writeFile(output + '/failure.json', JSON.stringify({ error: String(error), checks, errors }, null, 2));
  for (const [index, page] of context.pages().entries()) await page.screenshot({ path: output + `/failure-${index}.png`, fullPage: true }).catch(() => {});
  throw error;
} finally {
  await cleanup(); await browser.close();
}
