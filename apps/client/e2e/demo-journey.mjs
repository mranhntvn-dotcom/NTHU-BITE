// Pitch demo journey on exported Expo + real disposable FastAPI/SQLite over stdio, Day then Night Market.
import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { mkdir, writeFile } from 'node:fs/promises';
import { attachInProcess } from './in-process-transport.mjs';

const output = process.env.BITE_BROWSER_OUTPUT ?? '../../.cache/demo-journey/browser';
await mkdir(output, { recursive: true });
process.env.BIBI_ENABLED = 'false';
const origin = 'http://127.0.0.1:8766', base = 'http://127.0.0.1:8765/api/v1';
const checks = [], errors = [], failedRequests = [], findings = [];
let currentPage, failure = null;
const button = (scope, name) => scope.getByRole('button', { name, exact: true });
const input = (scope, name) => scope.getByRole('textbox', { name, exact: true });
const sheet = page => page.getByRole('dialog').last();
const tabs = ['Discover', 'Planner', 'Feed', 'Table', 'Chat', 'Profile'];
const tabRole = (page, name) => page.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') });
const record = value => { checks.push(value); console.log('PASS: ' + value); };

// Chat is a tab only on the desktop rail; on phones it is the header Chat button.
async function tab(page, name) {
  currentPage = page;
  if (name === 'Chat' && (page.viewportSize()?.width ?? 0) < 1000) await page.getByRole('button', { name: /^Chat(,|$)/ }).first().click();
  else await tabRole(page, name).click();
}
async function register(context, theme, username) {
  const page = await context.newPage(); currentPage = page;
  page.on('pageerror', error => errors.push(`[${theme}] ${error.message}`));
  page.on('requestfailed', request => failedRequests.push({ theme, url: request.url(), error: request.failure()?.errorText }));
  await page.goto(origin);
  await button(page, 'New here? Create account').click();
  await input(page, 'Username').fill(username);
  await page.getByLabel(/^Password/).fill('synthetic-demo-journey-password');
  const pending = page.waitForResponse(r => r.url() === base + '/auth/register' && r.request().method() === 'POST');
  await button(page, 'Create account').click();
  const response = await pending;
  assert.equal(response.status(), 201);
  const account = await response.json();
  await expect(tabRole(page, 'Table')).toBeVisible();
  return { page, token: account.access_token, id: account.user.id };
}
async function call(person, method, path, data, expected = 200) {
  const result = await person.page.evaluate(async ({ base, token, method, path, data }) => {
    const response = await fetch(base + path, { method, headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' },
      body: data === undefined ? undefined : JSON.stringify(data) });
    return { status: response.status, body: response.status === 204 ? null : await response.json() };
  }, { base, token: person.token, method, path, data });
  assert.equal(result.status, expected, `${method} ${path}: ${JSON.stringify(result.body)}`);
  return result.body;
}
async function screenshot(page, name) {
  const dismiss = button(page, 'Dismiss notification');
  if (await page.getByRole('dialog').count() === 0 && await dismiss.isVisible()) {
    try { await dismiss.click({ timeout: 1000 }); } catch { await expect(dismiss).toBeHidden({ timeout: 5000 }); }
  }
  await page.screenshot({ path: `${output}/${name}.png`, fullPage: true });
}

async function journey(browser, theme) {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
  await context.addInitScript(mode => localStorage.setItem('nthu-bite.theme.v1', mode), theme);
  const cleanup = await attachInProcess(context);
  try {
    const host = await register(context, theme, 'demohost'), guest = await register(context, theme, 'demoguest');
    record(`[${theme}] Two accounts register through the rendered UI`);

    const dish = (await call(host, 'GET', '/food/dishes?limit=20')).items[0];
    assert.ok(dish);
    await tab(host.page, 'Discover');
    await input(host.page, 'Ask Bibi for a meal').fill(dish.name.replace(/^\[[^\]]+\]\s*/, '').split(' ')[0]);
    const searched = host.page.waitForResponse(r => r.url() === base + '/food/bibi' && r.request().method() === 'POST');
    await button(host.page, 'Ask Bibi').click();
    const bibi = await searched;
    assert.equal(bibi.status(), 200);
    await expect(host.page.getByText(/Only real catalog dishes\./)).toBeVisible();
    await screenshot(host.page, `${theme}-bibi-results`);
    record(`[${theme}] Discover: Bibi answers and the results area renders`);

    await tab(host.page, 'Planner');
    await expect(button(host.page, 'Log a meal')).toBeVisible();
    await screenshot(host.page, `${theme}-planner`);
    record(`[${theme}] Planner renders with the Log a meal action`);

    await tab(host.page, 'Table');
    // The picker offers meal slots only; a table 10 minutes away (attendance open) is created through the real API.
    const title = 'Demo lunch table';
    await call(host, 'POST', '/together/parties', { title, note: 'Synthetic demo journey', canteen_id: dish.canteen.id,
      scheduled_at: Math.floor(Date.now() / 1000) + 600, capacity: 2, client_key: 'demo-journey-' + theme }, 201);
    await button(host.page, 'Refresh tables').click();
    const party = (await call(host, 'GET', '/together/parties')).items[0];
    await tab(guest.page, 'Table'); await button(guest.page, 'Refresh tables').click();
    await guest.page.getByRole('button', { name: new RegExp('\\. ' + title + ', .*Open lobby$') }).click();
    await button(sheet(guest.page), 'Join this table').click();
    await button(sheet(guest.page), 'Confirm join').click();
    await expect(button(sheet(guest.page), 'Show the 3D lobby')).toBeEnabled();
    await screenshot(guest.page, `${theme}-table-lobby`);
    await button(sheet(guest.page), 'Close').click();
    await button(host.page, 'Refresh tables').click();
    await expect(host.page.getByLabel('2 of 2 seats taken', { exact: true }).first()).toBeVisible();
    record(`[${theme}] Table: create, second account joins, lobby opens`);

    await tab(host.page, 'Feed');
    await expect(host.page.getByRole('tab', { name: /^Feed(,|$)/ })).toHaveAttribute('aria-selected', 'true');
    await call(host, 'POST', '/social/posts', { caption: 'Demo journey post', purpose: 'question', visibility: 'public' }, 201);
    await button(host.page, 'For you').click();
    await expect(host.page.getByText('Demo journey post', { exact: true })).toBeVisible();
    record(`[${theme}] Feed shows a published post`);

    await tab(guest.page, 'Chat');
    await guest.page.getByRole('button', { name: new RegExp('^' + title) }).first().click();
    await input(guest.page, 'Message').fill('See you at the lunch table.');
    await button(guest.page, 'Send').click();
    await expect(guest.page.getByText('See you at the lunch table.', { exact: true })).toBeVisible();
    const messages = await call(host, 'GET', `/together/conversations/${party.conversation_id}/messages`);
    assert.ok(messages.items.some(message => message.text === 'See you at the lunch table.'));
    await screenshot(guest.page, `${theme}-chat`);
    const box = input(guest.page, 'Message');
    const boxHeight = async () => (await box.boundingBox()).height;
    await box.fill(Array.from({ length: 6 }, (_, i) => `line ${i + 1}`).join('\n'));
    await expect.poll(boxHeight).toBeGreaterThan(60);
    await box.fill(Array.from({ length: 30 }, (_, i) => `line ${i + 1}`).join('\n'));
    await expect.poll(boxHeight).toBeLessThanOrEqual(124);
    await screenshot(guest.page, `${theme}-chat-composer-long`);
    await box.fill('');
    await expect.poll(boxHeight).toBeLessThan(60);
    await box.pressSequentially('first line');
    await box.press('Shift+Enter');
    await box.pressSequentially('second line');
    await expect.poll(boxHeight).toBeGreaterThan(55);
    assert.equal(await guest.page.getByText('first line', { exact: false }).count(), 1);
    await box.press('Enter');
    await expect(guest.page.getByText(/first line\s*second line/)).toBeVisible();
    await expect(box).toHaveValue('');
    await expect.poll(boxHeight).toBeLessThan(60);
    record(`[${theme}] Chat: table conversation delivers a message`);

    await tab(host.page, 'Profile');
    await expect(host.page.getByTestId('profile-hero')).toBeVisible();
    record(`[${theme}] Profile renders`);

    for (const width of [320, 390, 1280]) {
      await host.page.setViewportSize({ width, height: 900 });
      for (const name of tabs) {
        await tab(host.page, name);
        if (name !== 'Chat' || width >= 1000) await expect(tabRole(host.page, name)).toHaveAttribute('aria-selected', 'true');
        const overflow = await host.page.evaluate(() => ({ viewport: innerWidth,
          root: document.documentElement.scrollWidth, body: document.body.scrollWidth }));
        const label = `${theme}-${name.toLowerCase()}-${width}`;
        await screenshot(host.page, label);
        if (Math.max(overflow.root, overflow.body) > overflow.viewport + 1) {
          findings.push({ tab: name, width, theme, overflow, screenshot: `${output}/${label}.png` });
          console.error(`FAIL: overflow ${label} ${JSON.stringify(overflow)}`);
        }
      }
    }
    record(`[${theme}] Every tab swept at 320/390/1280`);
  } finally { await context.close(); await cleanup(); }
}

const browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
try {
  await journey(browser, 'day');
  await journey(browser, 'night');
  const hard = failedRequests.filter(request => request.error !== 'net::ERR_ABORTED');
  assert.deepEqual(errors, []);
  assert.deepEqual(hard, []);
  assert.deepEqual(findings, [], 'Horizontal overflow found');
} catch (error) {
  failure = String(error.stack);
  console.error(error.stack);
  await currentPage?.screenshot({ path: output + '/failure.png', fullPage: true }).catch(() => {});
  process.exitCode = 1;
} finally {
  await writeFile(output + '/results.json', JSON.stringify({ passed: failure === null, checks, errors, overflowFindings: findings,
    failedRequests: failedRequests.filter(request => request.error !== 'net::ERR_ABORTED'),
    cancelledRequests: failedRequests.filter(request => request.error === 'net::ERR_ABORTED'), failure }, null, 2));
  await browser.close();
}
