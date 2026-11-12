import { chromium, expect } from '@playwright/test';
import { mkdir } from 'node:fs/promises';
import assert from 'node:assert/strict';

const origin = 'http://127.0.0.1:8766';
const screenshots = process.env.BITE_SCREENSHOTS;
await mkdir(screenshots, { recursive: true });
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const failures = [];
const networkFailures = [];
const contexts = [];
let apiFailures = [];
async function context(width = 390) {
  const ctx = await browser.newContext({
    viewport: { width, height: 844 },
    permissions: ['geolocation'], geolocation: { latitude: 24.8, longitude: 120.9, accuracy: 10 },
  });
  contexts.push(ctx);
  const page = await ctx.newPage();
  page.on('pageerror', error => failures.push({ message: error.message, stack: error.stack, page: page.url() }));
  page.on('requestfailed', request => networkFailures.push({ url: request.url(), failure: request.failure() }));
  page.on('response', response => {
    if (response.url().includes('/api/v1') && response.status() >= 500)
      apiFailures.push(response.status() + ' ' + new URL(response.url()).pathname);
  });
  return { ctx, page };
}
async function register(page, email, name) {
  await page.goto(origin);
  await page.waitForFunction(() => document.querySelector('[role=button]'), undefined, { timeout: 5000 });
  console.log('Registering synthetic browser account:', name);
  await page.getByRole('button', { name: 'New here? Create account' }).click();
  await page.getByRole('textbox', { name: 'Username', exact: true }).fill(email.split('@')[0]);
  await page.getByLabel('Password (10–128 characters)', { exact: true }).fill('synthetic-browser-password');
  await page.getByRole('button', { name: 'Create account', exact: true }).click();
  await expect(page.getByText('8 matching dishes', { exact: true })).toBeVisible();
}
async function tab(page, name) {
  await page.getByRole('tab', { name, exact: true }).click();
}
async function choosePhoto(page) {
  const chooser = page.waitForEvent('filechooser');
  await page.getByRole('button', { name: 'Choose photo', exact: true }).click();
  await (await chooser).setFiles(process.env.BITE_WEB_PHOTO);
  await expect(page.getByRole('img', { name: 'Selected photo preview' })).toBeVisible();
}
async function noOverflow(page) {
  const label = await page.getByRole('tab', { name: 'Profile', exact: true }).boundingBox();
  assert.ok(label && label.y + label.height <= page.viewportSize().height, 'Clipped tab label');
  assert.equal(await page.evaluate(() =>
    document.documentElement.scrollWidth <= window.innerWidth), true, 'Horizontal overflow');
}

try {
  const first = await context();
  const second = await context();
  const outsider = await context();
  const a = first.page, b = second.page, c = outsider.page;
  await register(a, 'browser.a@example.com', 'Alex');
  await register(b, 'browser.b@example.com', 'Blair');
  await c.route('**/Ionicons*.ttf', route => route.abort('failed'));
  await register(c, 'browser.c@example.com', 'Outside');
  console.log('PASS: rendered registration and authenticated Discover on three accounts');

  await a.getByRole('button', { name: 'Filters · Sort' }).click();
  await a.getByRole('button', { name: 'Vegan', exact: true }).click();
  await a.getByRole('textbox', { name: 'Maximum price per dish (TWD, optional)' }).fill('70');
  await a.getByRole('button', { name: 'Apply filters' }).click();
  await expect(a.getByText('2 matching dishes', { exact: true })).toBeVisible();
  await a.getByRole('button', { name: 'Clear filters' }).click();
  await expect(a.getByText('8 matching dishes', { exact: true })).toBeVisible();
  await a.getByRole('textbox', { name: 'Search dishes or canteens' }).fill('no match fixture');
  await a.getByRole('button', { name: 'Search meals' }).click();
  await expect(a.getByText('No dishes to show', { exact: true })).toBeVisible();
  await a.getByRole('button', { name: 'Clear filters' }).click();
  await expect(a.getByText('8 matching dishes', { exact: true })).toBeVisible();
  await noOverflow(a);
  await a.getByRole('button', { name: 'Hide filters' }).click();
  await a.screenshot({ path: screenshots + '/discover-mobile.png' });
  await a.getByRole('button', { name: 'Post about this dish' }).first().click();
  await expect(a.getByText(/Posting about \[DEMO\]/)).toBeVisible();
  await choosePhoto(a);
  await a.getByRole('textbox', { name: 'Caption (optional)' }).fill('Browser food moment');
  await a.getByRole('button', { name: 'Save post', exact: true }).click();
  await expect(a.getByRole('img', { name: 'Browser food moment' })).toBeVisible();
  await expect(a.getByRole('img', { name: 'Browser food moment' }))
    .toHaveJSProperty('naturalWidth', 160);
  await tab(b, 'Social');
  await expect(b.getByText('Start with your next meal', { exact: true })).toBeVisible();
  await a.screenshot({ path: screenshots + '/social-mobile.png' });
  await a.getByRole('button', { name: 'Post options', exact: true }).click();
  await a.getByRole('button', { name: 'Delete post', exact: true }).click();
  await a.getByRole('button', { name: 'Delete permanently' }).click();
  await expect(a.getByText('Start with your next meal', { exact: true })).toBeVisible();
  console.log('PASS: Discover filter/reset/empty states, dish-linked private photo upload/display/delete');

  await tab(a, 'Planner');
  await a.getByRole('button', { name: 'Build a plan', exact: true }).click();
  await a.getByRole('textbox', { name: 'Total budget (TWD, 1–3000)' }).fill('140');
  await a.getByRole('button', { name: 'Find my meals' }).click();
  await expect(a.getByText('Plans for NT$ 140 · 2 meals', { exact: true })).toBeVisible();
  await a.getByRole('textbox', { name: 'Total budget (TWD, 1–3000)' }).fill('1');
  await a.getByRole('button', { name: 'Find my meals' }).click();
  await expect(a.getByText('No matching plan', { exact: true })).toBeVisible();
  console.log('PASS: rendered planner success and no-match');
  await a.getByRole('button', { name: 'Close', exact: true }).click();

  // Explicit reciprocal Friend approval precedes Together; follower status isn't enough.
  await tab(b, 'Profile');
  await b.getByRole('button', { name: 'Friends and follows', exact: true }).click();
  await expect(b.getByRole('img', { name: 'Your friend QR code', exact: true })).toBeVisible();
  const friendCode = (await b.getByText(/^[A-F0-9]{4}(?:-[A-F0-9]{4}){4}$/).innerText()).replaceAll('-', '');
  await b.getByRole('button', { name: 'Close', exact: true }).click();
  await tab(a, 'Profile');
  await a.getByRole('button', { name: 'Friends and follows', exact: true }).click();
  await a.getByRole('textbox', { name: 'Friend code', exact: true }).fill(friendCode);
  await a.getByRole('button', { name: 'Send friend request', exact: true }).click();
  await expect(a.getByText('Request sent. Friendship requires the recipient to accept.', { exact: true })).toBeVisible();
  await a.getByRole('button', { name: 'Close', exact: true }).click();
  await b.getByRole('button', { name: 'Friends and follows', exact: true }).click();
  await b.getByRole('button', { name: 'Received', exact: true }).click();
  await b.getByRole('button', { name: 'Accept Alex', exact: true }).click();
  await expect(b.getByText('You are now friends.', { exact: true })).toBeVisible();
  await b.getByRole('button', { name: 'Close', exact: true }).click();
  console.log('PASS: personal code/QR, friend request and explicit acceptance on two browsers');

  await tab(a, 'Together');
  await a.getByRole('button', { name: 'Invite partner', exact: true }).click();
  await a.getByRole('button', { name: 'Invite Blair', exact: true }).click();
  await expect(a.getByText('Meal with Blair', { exact: true })).toBeVisible();
  await tab(b, 'Together');
  await b.getByRole('button', { name: 'Accept invitation' }).click();
  await a.getByRole('button', { name: 'Refresh sessions' }).click();
  await a.getByRole('button', { name: 'Confirm with GPS', exact: true }).click();
  await expect(a.getByText(/You confirmed/)).toBeVisible();
  await b.getByRole('button', { name: 'Confirm with GPS', exact: true }).click();
  await expect(b.getByText('GPS readings matched with mutual confirmation.', { exact: true })).toBeVisible();
  await a.getByRole('button', { name: 'Refresh sessions' }).click();
  await expect(a.getByText('Blair · 1 meal', { exact: true })).toBeVisible();
  await a.getByRole('button', { name: 'View memories' }).click();
  await a.getByRole('button', { name: 'Add a memory', exact: true }).click();
  await choosePhoto(a);
  await a.getByRole('textbox', { name: 'Caption (optional)' }).fill('Browser shared memory');
  await a.getByRole('button', { name: 'Add memory', exact: true }).click();
  await expect(a.getByRole('img', { name: 'Browser shared memory' })).toBeVisible();
  await b.getByRole('button', { name: 'View memories' }).click();
  await expect(b.getByRole('img', { name: 'Browser shared memory' })).toBeVisible();
  await tab(c, 'Together');
  await expect(c.getByText('Make a meal a shared moment', { exact: true })).toBeVisible();
  await noOverflow(a);
  await a.screenshot({ path: screenshots + '/together-mobile.png' });
  await a.getByRole('button', { name: 'Close', exact: true }).click();
  console.log('PASS: two-browser invite/accept/GPS/mutual completion/streak and private shared memories');

  await tab(a, 'Profile');
  await a.getByRole('button', { name: 'Edit profile', exact: true }).click();
  await a.getByRole('textbox', { name: 'Display name', exact: true }).fill('Alex updated');
  await a.getByRole('textbox', { name: 'Bio (optional, up to 240 characters)' }).fill('Synthetic browser profile');
  await a.getByRole('button', { name: 'Save profile' }).click();
  await expect(a.getByText('Profile saved.', { exact: true })).toBeVisible();
  await a.getByRole('button', { name: 'Sign out', exact: true }).click();
  await expect(a.getByText('Welcome back', { exact: true })).toBeVisible();
  await a.getByRole('textbox', { name: 'Username', exact: true }).fill('browser.a');
  await a.getByLabel('Password (10–128 characters)', { exact: true }).fill('synthetic-browser-password');
  await a.getByRole('button', { name: 'Sign in', exact: true }).click();
  await tab(a, 'Profile');
  await expect(a.getByText('Alex updated', { exact: true })).toBeVisible();
  await tab(a, 'Discover');
  await a.setViewportSize({ width: 1280, height: 900 });
  await noOverflow(a);
  await a.screenshot({ path: screenshots + '/discover-desktop.png' });
  await a.setViewportSize({ width: 320, height: 760 });
  await noOverflow(a);
  await a.screenshot({ path: screenshots + '/discover-320.png' });
  await a.reload();
  await expect(a.getByText('Welcome back', { exact: true })).toBeVisible();
  console.log('PASS: profile save, logout/login, memory-only browser refresh, 320/390/1280 widths');

  // Browser retry UX with a real failed HTTP response, then restored API.
  await a.route('**/api/v1/food/dishes*', route => route.fulfill({
    status: 503, contentType: 'application/json',
    body: JSON.stringify({ error: { code: '503', message: 'Temporary test outage' } }),
  }));
  await a.getByRole('textbox', { name: 'Username', exact: true }).fill('browser.a');
  await a.getByLabel('Password (10–128 characters)', { exact: true }).fill('synthetic-browser-password');
  await a.getByRole('button', { name: 'Sign in', exact: true }).click();
  await expect(a.getByText('Temporary test outage', { exact: true })).toBeVisible();
  await a.unroute('**/api/v1/food/dishes*');
  apiFailures = [];
  await a.getByRole('button', { name: 'Try again', exact: true }).click();
  await expect(a.getByText('8 matching dishes', { exact: true })).toBeVisible();

  // Native-unavailable/permission-denied GPS must offer manual confirmation.
  await first.ctx.clearPermissions();
  await tab(a, 'Together');
  await a.getByRole('button', { name: 'Invite partner', exact: true }).click();
  await a.getByRole('button', { name: 'Invite Blair', exact: true }).click();
  await b.getByRole('button', { name: 'Close', exact: true }).click();
  await b.getByRole('button', { name: 'Refresh sessions' }).click();
  await b.getByRole('button', { name: 'Accept invitation' }).click();
  await a.getByRole('button', { name: 'Refresh sessions' }).click();
  await a.getByRole('button', { name: 'Confirm with GPS', exact: true }).click();
  await expect(a.getByText('Location permission or GPS is unavailable. Confirm manually.',
    { exact: true })).toBeVisible();
  await a.getByRole('button', { name: 'Confirm manually', exact: true }).click();
  await b.getByRole('button', { name: 'Confirm manually', exact: true }).click();
  await expect(b.getByText('Manual check-in · presence declared by participants.',
    { exact: true })).toBeVisible();
  console.log('PASS: browser API error/retry and GPS permission denial with manual fallback');
  assert.deepEqual(failures, [], 'Uncaught browser errors');
  assert.deepEqual(apiFailures, [], 'Server errors');
} catch (error) {
  console.error(JSON.stringify({ browserErrors: failures, networkFailures }, null, 2));
  for (const [i, ctx] of contexts.entries()) {
    const page = ctx.pages()[0];
    if (page && !page.isClosed()) {
      console.error('Visible test page', i, (await page.locator('body').innerText()).slice(0, 800));
      await page.screenshot({ path: screenshots + '/failure-' + i + '.png' });
    }
  }
  throw new Error(String(error.message).replaceAll('synthetic-browser-password', '[redacted disposable fixture]'));
} finally {
  for (const ctx of contexts) await ctx.close();
  await browser.close();
}
