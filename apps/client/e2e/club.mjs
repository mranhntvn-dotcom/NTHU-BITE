// Exported Expo + real disposable FastAPI/SQLite over stdio; not a TCP/CORS test.
import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { mkdir, writeFile } from 'node:fs/promises';
import { attachInProcess } from './in-process-transport.mjs';

const output = process.env.BITE_BROWSER_OUTPUT ?? '../../.cache/club-implementation/browser';
await mkdir(output, { recursive: true });
process.env.BIBI_ENABLED = 'false';
const browser = await chromium.launch({ headless: true, args: [
  '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
] });
const context = await browser.newContext({ viewport: { width: 390, height: 844 },
  permissions: ['camera'], reducedMotion: process.env.BITE_BROWSER_MOTION === 'full' ? 'no-preference' : 'reduce' });
const cleanup = await attachInProcess(context);
const origin = 'http://127.0.0.1:8766', base = 'http://127.0.0.1:8765/api/v1';
const checks = [], errors = [], failedRequests = [];
let currentPage, failure = null;
const button = (scope, name) => scope.getByRole('button', { name, exact: true });
const input = (scope, name) => scope.getByRole('textbox', { name, exact: true });
const sheet = page => page.getByRole('dialog').last();
const record = value => { checks.push(value); console.log('PASS: ' + value); };
async function tab(page, name) {
  currentPage = page;
  await page.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') }).click();
}
async function register(username) {
  const page = await context.newPage(); currentPage = page;
  page.on('pageerror', error => errors.push(error.message));
  page.on('requestfailed', request => failedRequests.push({ url: request.url(), error: request.failure()?.errorText }));
  await page.goto(origin);
  await button(page, 'New here? Create account').click();
  await input(page, 'Username').fill(username);
  await page.getByLabel(/^Password/).fill('synthetic-club-browser-password');
  const pending = page.waitForResponse(r => r.url() === base + '/auth/register' && r.request().method() === 'POST');
  await button(page, 'Create account').click();
  const response = await pending;
  assert.equal(response.status(), 201);
  const account = await response.json();
  await expect(page.getByRole('tab', { name: /^Table(,|$)/ })).toBeVisible();
  return { page, token: account.access_token, id: account.user.id };
}
async function call(person, method, path, data, expected = 200) {
  const result = await person.page.evaluate(async ({ base, token, method, path, data }) => {
    const response = await fetch(base + path, { method, headers: {
      Authorization: 'Bearer ' + token, 'Content-Type': 'application/json',
    }, body: data === undefined ? undefined : JSON.stringify(data) });
    return { status: response.status, body: response.status === 204 ? null : await response.json() };
  }, { base, token: person.token, method, path, data });
  assert.equal(result.status, expected, `${method} ${path}: ${JSON.stringify(result.body)}`);
  return result.body;
}
function taipeiInput(ms) { return new Date(ms + 8 * 3600000).toISOString().slice(0, 16).replace('T', ' '); }
async function screenshot(page, name) {
  const dismiss = button(page, 'Dismiss notification');
  if (await page.getByRole('dialog').count() === 0 && await dismiss.isVisible()) {
    try { await dismiss.click({ timeout: 1000 }); }
    catch { await expect(dismiss).toBeHidden({ timeout: 5000 }); }
  }
  await page.screenshot({ path: `${output}/${name}.png`, fullPage: true });
}
try {
  const host = await register('clubhost'), guest = await register('clubguest');
  record('Two accounts register through the rendered UI');
  const dish = (await call(host, 'GET', '/food/dishes?limit=20')).items[0];
  assert.ok(dish);
  await tab(host.page, 'Discover');
  await input(host.page, 'Ask Bibi for a meal').fill('rice under 100');
  const searchResponse = host.page.waitForResponse(r => r.url() === base + '/food/bibi' && r.request().method() === 'POST');
  await button(host.page, 'Ask Bibi').click();
  const bibi = await (await searchResponse).json();
  assert.equal(bibi.provider, 'local'); assert.ok(bibi.dishes.length > 0);
  await expect(host.page.getByText('Local catalog search', { exact: true })).toBeVisible();
  await screenshot(host.page, 'bibi-results');
  record('Bibi returns real local catalog results with attribution');

  await tab(host.page, 'Planner');
  await expect(host.page.getByText('Calories Dashboard (MyFitnessPal)', { exact: true })).toHaveCount(0);
  await expect(host.page.getByText('Catalog estimates; planned meals, not recorded intake.', { exact: true })).toBeVisible();
  await expect(host.page.getByText('Unavailable', { exact: true }).first()).toBeVisible();
  await expect(host.page.getByText(/Goal\s*2000/)).toHaveCount(0);
  await button(host.page, 'Log a meal').click();
  // Log a meal: canteen -> (all dishes) -> dish. Stalls are optional in this synthetic catalog.
  const plainName = dish.name.replace(/^\[[^\]]+\]\s*/, '');
  await sheet(host.page).getByRole('button', { name: new RegExp('^' + dish.canteen.name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')) }).click();
  await button(sheet(host.page), 'All dishes at this canteen, Browse or filter the full menu').click();
  await input(sheet(host.page), 'Filter the menu').fill(plainName);
  await sheet(host.page).getByRole('button', { name: new RegExp('^' + plainName.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ', NT\\$') }).first().click();
  await input(sheet(host.page), 'Actual amount paid (TWD, optional)').fill('87');
  await button(sheet(host.page), 'I ate this · record meal').click();
  await expect(host.page.getByText('Meal recorded in your private journal.', { exact: true })).toBeVisible();
  await expect(host.page.getByText('NT$ 87 recorded spending', { exact: false }).first()).toBeVisible();
  const logs = await call(host, 'GET', '/club/meals');
  assert.equal(logs.items.length, 1); assert.equal(logs.items[0].actual_spend_twd, 87);
  assert.equal((await call(guest, 'GET', '/club/meals')).items.length, 0);
  await screenshot(host.page, 'meal-journal');
  record('Planner logs an actual meal and NT$87 privately without a saved plan');

  // Explicit cross-feature context must never log intake or save a plan by navigation alone.
  await tab(host.page, 'Discover');
  await button(host.page, 'Find a meal').click();
  await expect(input(host.page, 'Ask Bibi for a meal')).toBeFocused();
  await button(host.page, 'View ' + dish.name.replace(/^\[DEMO\]\s*/, '')).last().click();
  await button(sheet(host.page), 'Plan this dish').click();
  await expect(button(sheet(host.page), 'Add dish to ' + logs.items[0].meal_date)).toBeVisible();
  const dayPath = '/food/plans/daily?date=' + logs.items[0].meal_date;
  assert.equal(await call(host, 'GET', dayPath), null);
  await button(sheet(host.page), 'Add dish to ' + logs.items[0].meal_date).click();
  await expect(button(host.page, 'Repeat tomorrow')).toBeVisible();
  assert.equal((await call(host, 'GET', dayPath)).dishes[0].id, dish.id);
  assert.equal((await call(host, 'GET', '/club/meals')).items.length, 1);
  await tab(host.page, 'Discover');
  await button(host.page, 'View ' + dish.name.replace(/^\[DEMO\]\s*/, '')).last().click();
  await button(sheet(host.page), 'I ate this · log a meal').click();
  await expect(input(sheet(host.page), 'Actual amount paid (TWD, optional)')).toBeVisible();
  assert.equal((await call(host, 'GET', '/club/meals')).items.length, 1);
  await button(sheet(host.page), 'Close').click();
  record('Dish context reaches explicit planning/logging; navigation never mutates intake');


  await tab(host.page, 'Profile');
  await button(host.page, 'Only you').click(); await button(host.page, 'Activity').click();
  await expect(host.page.getByText('10,000 CP', { exact: true }).first()).toBeVisible();
  await expect(host.page.getByText('Your campus heatmap', { exact: true })).toBeVisible();
  assert.equal((await call(host, 'GET', '/club/stats')).heatmap[0].meal_count, 1);
  assert.equal((await call(guest, 'GET', '/club/stats')).heatmap.length, 0);
  assert.equal((await call(guest, 'GET', '/club/leaderboard')).items.length, 0);
  await button(host.page, 'Club privacy and faculty').click();
  await input(sheet(host.page), 'Faculty (optional, self-declared)').fill('Engineering');
  await sheet(host.page).getByRole('switch', { name: 'Include me in Club leaderboards', exact: true }).click();
  await button(sheet(host.page), 'Save Club preferences').click();
  await expect(host.page.getByText(/You have opted into the leaderboard/)).toBeVisible();
  assert.equal((await call(guest, 'GET', '/club/leaderboard')).items[0].user_id, host.id);
  await screenshot(host.page, 'profile-heatmap');
  record('Profile shows CP, private heatmap and explicit leaderboard opt-in');

  await tab(host.page, 'Table');
  // The picker offers meal slots only; a table 10 minutes away (attendance open) is created through the real API.
  await call(host, 'POST', '/together/parties', { title: 'Browser lunch table', note: 'Synthetic browser rehearsal', canteen_id: dish.canteen.id, scheduled_at: Math.floor(Date.now() / 1000) + 600, capacity: 2, client_key: 'club-browser-table' }, 201);
  await button(host.page, 'Refresh tables').click();
  const party = (await call(host, 'GET', '/together/parties')).items[0];
  assert.equal(party.capacity, 2); assert.equal(party.member_count, 1);
  await tab(guest.page, 'Table'); await button(guest.page, 'View table: Browser lunch table').click();
  await button(sheet(guest.page), 'Join this table').click();
  await button(sheet(guest.page), 'Confirm join').click();
  await expect(sheet(guest.page).getByTestId('table-lobby-stage')).toBeVisible();
  await button(sheet(guest.page), "I'm here — confirm attendance").click();
  await button(sheet(guest.page), 'Confirm attendance').click();
  await expect(sheet(guest.page).getByText('You confirmed you were there.', { exact: true })).toBeVisible();
  assert.equal((await call(guest, 'GET', '/together/parties')).items[0].checked_in, true);
  await button(sheet(guest.page), 'Open table chat').click();
  await input(guest.page, 'Message').fill('See you at the lunch table.'); await button(guest.page, 'Send').click();
  await expect(guest.page.getByText('See you at the lunch table.', { exact: true })).toBeVisible();
  const messages = await call(host, 'GET', `/together/conversations/${party.conversation_id}/messages`);
  assert.ok(messages.items.some(message => message.text === 'See you at the lunch table.'));
  await screenshot(guest.page, 'table-chat'); await button(guest.page, 'Back').click();
  await button(host.page, 'Refresh tables').click();
  await expect(host.page.getByLabel('2 of 2 seats taken', { exact: true }).first()).toBeVisible();
  await screenshot(host.page, 'table-full');
  await button(host.page, 'View table: Browser lunch table').click();
  await button(sheet(host.page), 'Cancel table').click(); await button(sheet(host.page), 'Confirm cancellation').click();
  await expect(host.page.getByText('Table cancelled.', { exact: true })).toBeVisible();
  assert.equal((await call(host, 'GET', '/together/parties')).items.length, 0);
  await button(host.page, 'Find a meal buddy').click();
  await expect(button(host.page, 'Back to Table')).toBeVisible(); await button(host.page, 'Back to Table').click();
  record('Table create/join/self-attendance/chat/cancel and legacy dating work');

  await tab(host.page, 'Feed');
  assert.equal((await call(host, 'GET', '/social/posts?scope=own')).length, 0);
  await button(host.page, 'Open photobooth').click(); await button(sheet(host.page), 'Open the camera').click();
  // The browser fixture grants camera permission before mount. Wait for the
  // async permission result instead of clicking a transient permission button.
  await expect(button(sheet(host.page), 'Take photo')).toBeEnabled({ timeout: 20000 });
  await host.page.waitForFunction(() => [...document.querySelectorAll('video')].some(video => video.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA && video.videoWidth > 0 && video.videoHeight > 0));
  await button(sheet(host.page), 'Take photo').click();
  await expect(button(sheet(host.page), 'Use this photo')).toBeVisible(); await button(sheet(host.page), 'Use this photo').click();
  await expect(sheet(host.page).getByText('Selected · Frame 1', { exact: true })).toBeVisible();
  assert.equal((await call(host, 'GET', '/social/posts?scope=own')).length, 0);
  await input(sheet(host.page), 'Your meal story').fill('A fresh frame from our browser rehearsal.');
  await button(sheet(host.page), 'Only me').click(); await screenshot(host.page, 'photobooth-preview');
  await button(sheet(host.page), 'Publish selected frame').click();
  await expect(host.page.getByText('A fresh frame from our browser rehearsal.', { exact: true })).toBeVisible();
  const posts = await call(host, 'GET', '/social/posts?scope=own');
  assert.equal(posts.length, 1); assert.equal(posts[0].visibility, 'private');
  assert.equal((await call(guest, 'GET', '/social/posts?scope=community')).length, 0);
  assert.equal((await call(host, 'GET', '/club/stats')).cp, 60000);
  record('Camera photobooth stays private until explicit publishing and awards photo CP');

  for (const width of [320, 390, 768, 1280, 1440]) {
    await host.page.setViewportSize({ width, height: 900 });
    for (const name of ['Discover', 'Planner', 'Feed', 'Table', 'Profile']) {
      await tab(host.page, name);
      await expect(host.page.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') })).toHaveAttribute('aria-selected', 'true');
      const heading = { Discover: 'BITE.', Planner: 'Make room for lunch.', Feed: 'The club feed',
        Table: 'Table', Profile: 'Profile' }[name];
      if (name === 'Discover' && width >= 1000) await host.page.getByTestId('club-hero-copy').scrollIntoViewIfNeeded();
      else if (name === 'Profile') await host.page.getByTestId('profile-hero').scrollIntoViewIfNeeded();
      else await host.page.getByRole('heading', { name: heading, exact: true }).last().scrollIntoViewIfNeeded();
      const overflow = await host.page.evaluate(() => ({ viewport: innerWidth,
        root: document.documentElement.scrollWidth, body: document.body.scrollWidth }));
      assert.ok(Math.max(overflow.root, overflow.body) <= overflow.viewport + 1, `${name} ${width}: ${JSON.stringify(overflow)}`);
      if (name === 'Discover') {
        await expect(host.page.getByTestId('club-hero-copy')).toHaveCSS('opacity', '1');
        if (width >= 1000) {
          const first = await host.page.getByRole('tab', { name: /^Discover(,|$)/ }).boundingBox();
          const last = await host.page.getByRole('tab', { name: /^Profile(,|$)/ }).boundingBox();
          assert.ok(Math.abs(first.x - last.x) < 2 && last.y > first.y, 'Desktop Club navigation is on the left');
          await expect(host.page.getByTestId('club-hero-photo')).toBeVisible();
        }
      }
      await screenshot(host.page, `${name.toLowerCase()}-${width}`);
    }
  }
  await button(host.page, 'Only you').click(); await button(host.page, 'Activity').click();
  await expect(host.page.getByText('60,000 CP', { exact: true }).first()).toBeVisible();
  assert.deepEqual(errors, []);
  // useResource cancels superseded/unmounted reads when tabs lose focus.
  assert.deepEqual(failedRequests.filter(request => request.error !== 'net::ERR_ABORTED'), []);
  record('All five tabs render at 320/390/768/1280/1440 without document overflow or page errors');
} catch (error) {
  failure = String(error.stack);
  console.error(error.stack);
  await currentPage?.screenshot({ path: output + '/failure.png', fullPage: true }).catch(() => {});
  await writeFile(output + '/failure.txt', String(error.stack)); process.exitCode = 1;
} finally {
  await writeFile(output + '/results.json', JSON.stringify({ passed: failure === null, checks, errors,
    failedRequests: failedRequests.filter(request => request.error !== 'net::ERR_ABORTED'),
    cancelledRequests: failedRequests.filter(request => request.error === 'net::ERR_ABORTED'), failure }, null, 2));
  await writeFile(output + '/browser.log', checks.map(check => 'PASS: ' + check).join('\n') +
    '\n' + JSON.stringify({ errors, failedRequests, failure }, null, 2) + '\n');
  await context.close(); await cleanup(); await browser.close();
}
