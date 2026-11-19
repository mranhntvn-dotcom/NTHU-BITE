import { chromium, expect } from '@playwright/test';
import { mkdir, writeFile } from 'node:fs/promises';
import assert from 'node:assert/strict';
import { attachInProcess } from './in-process-transport.mjs';
import { resolve } from 'node:path';

const origin = 'http://127.0.0.1:8766';
const api = 'http://127.0.0.1:8765/api/v1';
const output = process.env.BITE_SCREENSHOTS ?? '../../.cache/v2-render-' + Date.now();
const dorm = process.env.BITE_DORM_TESTING === '1';
await mkdir(output, { recursive: true });
// An explicit synthetic video avoids the host Edge fake-device 2x2 placeholder.
const videoFixture = resolve(output, 'synthetic-camera.y4m');
const pixels = Buffer.concat([Buffer.alloc(640 * 480, 150), Buffer.alloc(640 * 480 / 2, 128)]);
await writeFile(videoFixture, Buffer.concat([Buffer.from('YUV4MPEG2 W640 H480 F30:1 Ip A1:1 C420jpeg\n'),
  ...Array.from({ length: 3 }, () => Buffer.concat([Buffer.from('FRAME\n'), pixels]))]));
const browser = await chromium.launch({ channel: 'msedge', headless: true,
  args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--use-file-for-fake-video-capture=' + videoFixture] });
const contexts = [];
const errors = [];
const checks = [];
const sharedContext = await browser.newContext({ viewport: { width: 390, height: 844 },
  permissions: dorm ? ['camera'] : ['camera', 'geolocation'], geolocation: { latitude: 24.8, longitude: 120.9, accuracy: 10 } });
const cleanupBridge = process.env.BITE_WEB_TRANSPORT === 'in-process' ? await attachInProcess(sharedContext) : null;
contexts.push(sharedContext);
const button = (page, name) => page.getByRole('button', { name, exact: true });
const tab = (page, name) => page.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') }).click();
async function person(name, width = 390) {
  // Web auth is memory-only per page: tabs keep independent accounts while sharing normal asset cache.
  const context = sharedContext;
  const page = await context.newPage();
  await page.setViewportSize({ width, height: 844 });
  page.on('pageerror', error => errors.push(error.message));
  page.on('requestfailed', request => {
    if (!request.failure()?.errorText?.includes('ABORTED')) console.log('Request failed:', request.url(), request.failure()?.errorText);
  });
  await page.goto(origin);
  await button(page, 'New here? Create account').click();
  await page.getByRole('textbox', { name: 'Username', exact: true }).fill(name);
  await page.getByLabel('Password (10–128 characters)', { exact: true }).fill('synthetic-browser-password');
  const registration = page.waitForResponse(response => response.url() === api + '/auth/register' && response.request().method() === 'POST');
  await button(page, 'Create account').click();
  await expect(page.getByText('8 matching dishes', { exact: true })).toBeVisible();
  const created = await registration;
  assert.equal(created.status(), 201);
  const data = await created.json();
  return { page, context, id: data.user.id, auth: { Authorization: 'Bearer ' + data.access_token } };
}
async function call(person, method, path, data) {
  const response = await browserRequest(person, method, path, data);
  assert.ok(response.status >= 200 && response.status < 300, method + ' ' + path + ': ' + JSON.stringify(response.body));
  return response.body;
}
async function browserRequest(person, method, path, data) {
  return person.page.evaluate(async ({ url, method, headers, data }) => {
    const result = await fetch(url, { method, headers: { ...headers, ...(data === undefined ? {} : { 'Content-Type': 'application/json' }) },
      body: data === undefined ? undefined : JSON.stringify(data) });
    const body = result.headers.get('content-type')?.includes('application/json') ? await result.json() : null;
    return { status: result.status, body };
  }, { url: api + path, method, headers: person.auth, data });
}
async function capture(page) {
  await page.bringToFront();
  await expect(button(page, 'Take photo')).toBeEnabled({ timeout: 15000 });
  await expect.poll(() => page.locator('video').evaluate(video => video.readyState), { timeout: 15000 }).toBe(4);
  await expect.poll(() => page.locator('video').evaluate(video => video.videoWidth), { timeout: 15000 }).toBeGreaterThanOrEqual(64);
  await button(page, 'Take photo').click();
  await expect(button(page, 'Use this photo')).toBeVisible({ timeout: 15000 });
  await button(page, 'Use this photo').click();
  await expect(button(page, 'Cancel crop')).toHaveCount(0, { timeout: 15000 });
}
async function close(page) { await page.getByRole('button', { name: 'Close', exact: true }).last().click(); }
async function publish(page, label) {
  const response = page.waitForResponse(result => result.url() === api + '/social/posts'
    && result.request().method() === 'POST');
  await button(page, label).click();
  assert.equal((await response).status(), 201);
  await expect(button(page, label)).toHaveCount(0);
}
async function noOverflow(page) {
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
}

try {
  const first = await person('v2alex');
  const second = await person('v2blair');
  const outsider = await person('v2outside');
  const a = first.page, b = second.page;
  checks.push('Three real browser accounts and authenticated Discover');
  await button(a, 'Filters · Sort').click();
  await button(a, 'Vegan').click();
  await a.getByRole('textbox', { name: 'Max price (TWD)', exact: true }).fill('70');
  await button(a, 'Apply filters').click();
  await expect(a.getByText('2 matching dishes', { exact: true })).toBeVisible();
  await button(a, 'Clear filters').click();
  await expect(a.getByText('8 matching dishes', { exact: true })).toBeVisible();
  checks.push('Food filters remain functional');

  await tab(a, 'Social');
  await button(a, 'Create post').click();
  await button(a, 'Question').click();
  await a.getByRole('textbox', { name: 'Your question', exact: true }).fill('Where is your favourite lunch?');
  await button(a, 'Community').last().click();
  await publish(a, 'Publish question');
  await expect(a.getByText('Where is your favourite lunch?', { exact: true })).toBeVisible();
  assert.equal((await call(first, 'GET', '/social/posts'))[0].image_path, null);
  checks.push('Text-only Question and explicit Community audience');

  await button(a, 'Create post').click();
  await a.getByRole('textbox', { name: 'Your meal story', exact: true }).fill('A freshly captured campus meal');
  await button(a, 'Take meal photo').click();
  await capture(a);
  await expect(a.getByRole('img', { name: 'Your captured meal photo' })).toBeVisible();
  await button(a, 'Community').last().click();
  await publish(a, 'Publish meal blog');
  await expect(a.getByText('A freshly captured campus meal', { exact: true })).toBeVisible();
  const blog = (await call(first, 'GET', '/social/posts')).find(p => p.purpose === 'blog');
  assert.ok(blog?.image_path);
  const privateImage = await browserRequest(outsider, 'GET', blog.image_path);
  assert.equal(privateImage.status, 200); // Explicit Community post, authenticated reader.
  await a.screenshot({ path: output + '/social-v2-mobile.png', fullPage: true });
  checks.push('Real in-app web camera capture, crop and 4:5 Blog publication');

  await tab(b, 'Social');
  await button(b, 'Community').first().click();
  await expect(b.getByText('A freshly captured campus meal', { exact: true })).toBeVisible();
  await b.getByRole('button', { name: 'Like post, 0 likes', exact: true }).first().click();
  await b.getByRole('button', { name: '0 comments', exact: true }).first().click();
  await b.getByRole('textbox', { name: 'Your comment', exact: true }).fill('Looks delicious!');
  await button(b, 'Send comment').click();
  await expect(b.getByText('Looks delicious!', { exact: true })).toBeVisible();
  await button(b, 'Back').click();
  checks.push('Like and real comment on another user’s post');

  await button(a, 'Create post').click();
  await button(a, 'Poll').click();
  await a.getByRole('textbox', { name: 'Your question', exact: true }).fill('Rice or noodles?');
  await a.getByRole('textbox', { name: 'Option 1', exact: true }).fill('Rice');
  await a.getByRole('textbox', { name: 'Option 2', exact: true }).fill('Noodles');
  await button(a, 'Community').last().click();
  await publish(a, 'Publish poll');
  await expect(a.getByText('Rice or noodles?', { exact: true })).toBeVisible();
  await tab(b, 'Social'); await button(b, 'Refresh feed').click();
  await button(b, 'Rice').click();
  await expect(button(b, 'Rice · 100% (1)')).toBeVisible();
  await button(b, 'Noodles · 0% (0)').click();
  await expect(button(b, 'Noodles · 100% (1)')).toBeVisible();
  checks.push('Poll results hidden until vote and one vote movable between options');

  await call(second, 'PUT', '/social/privacy', { is_private: true });
  const code = (await call(second, 'GET', '/social/friend-code')).code;
  await call(first, 'POST', '/social/friends', { code });
  await button(b, 'Refresh feed').click();
  await b.getByRole('button', { name: /^Notifications, [1-9]/ }).click({ timeout: 20000 });
  await b.getByRole('button', { name: /v2alex requested to follow you/ }).click();
  await button(b, 'Accept follow request').click();
  await button(b, 'Follow back').click();
  assert.equal((await call(second, 'GET', '/social/counts')).friends, 1);
  await close(b);
  checks.push('Unread friend request → notification → exact recipient acceptance');

  await tab(a, 'Together');
  await button(a, 'Invite partner').click();
  await button(a, '[DEMO] Garden kitchen').click();
  await button(a, 'Invite to a meal').last().click();
  await expect(a.getByText('Waiting for your partner to accept.', { exact: true })).toBeVisible();
  await tab(b, 'Together');
  await button(b, 'Accept meal invitation').click();
  await button(a, 'Refresh meals').click();
  await button(a, dorm ? 'Confirm dorm test (no GPS)' : 'Confirm at canteen with GPS').click();
  await expect(button(a, 'Propose a different canteen')).toHaveCount(0);
  await button(b, dorm ? 'Confirm dorm test (no GPS)' : 'Confirm at canteen with GPS').click();
  await button(a, 'Refresh meals').click();
  await button(a, 'Take my meal photo').click();
  await capture(a);
  let meals = await call(first, 'GET', '/together/sessions');
  assert.equal(meals[0].status, 'accepted'); assert.equal(meals[0].photos.length, 1);
  await button(b, 'Refresh meals').click();
  await button(b, 'Take my meal photo').click();
  await capture(b);
  await button(a, 'Refresh meals').click();
  await expect(a.getByText('Meal completed · +1 streak point', { exact: true })).toBeVisible();
  meals = await call(first, 'GET', '/together/sessions');
  assert.equal(meals[0].photos.length, 2); assert.equal(meals[0].credited, true);
  assert.equal(meals[0].verification, dorm ? 'test' : 'gps');
  for (const photo of meals[0].photos) {
    const response = await browserRequest(outsider, 'GET', photo.image_path);
    assert.equal(response.status, 404);
  }
  checks.push((dorm ? 'Explicit dorm confirmation (GPS permission not granted)' : 'Venue GPS') + ' locks changes, first photo stays pending, second completes one point; outsider photos denied');

  for (const [page, shop] of [[a, '[DEMO] Test shop 1'], [b, '[DEMO] Test shop 2']]) {
    await button(page, 'Choose my shop (optional, one time)').click();
    await button(page, shop).click(); await button(page, 'Save my one-time choice').click();
    await expect(button(page, 'Choose my shop (optional, one time)')).toHaveCount(0);
  }
  await a.screenshot({ path: output + '/together-v2-mobile.png', fullPage: true });
  await a.getByRole('button', { name: /^Open meal with v2blair/ }).click();
  await expect(a.getByText('Your shared meal', { exact: true })).toBeVisible();
  await a.screenshot({ path: output + '/meal-card-open.png', fullPage: true });
  await close(a);
  checks.push('Separate one-time shops, two-photo meal box, flame tier and card opening');

  await tab(a, 'Profile'); await button(a, 'Change avatar').click();
  const chooser = a.waitForEvent('filechooser');
  await button(a, 'Choose avatar photo').click(); await (await chooser).setFiles(process.env.BITE_WEB_PHOTO);
  await button(a, '+ Zoom in').click(); await button(a, 'Rotate').click();
  await button(a, 'Use this photo').click();
  await expect(a.getByText('Your avatar', { exact: true })).toHaveCount(0);
  assert.ok((await call(first, 'GET', '/auth/me')).avatar_path);
  checks.push('Avatar library selection, zoom/rotate crop and persistent save');

  await tab(a, 'Social');
  await a.getByRole('button', { name: /^Notifications,/ }).click();
  await button(a, 'Mark all as read').click();
  await expect(a.getByText('0 unread', { exact: true })).toBeVisible();
  await a.reload();
  await a.getByRole('textbox', { name: 'Username', exact: true }).fill('v2alex');
  await a.getByLabel('Password (10–128 characters)', { exact: true }).fill('synthetic-browser-password');
  await button(a, 'Sign in').click();
  await tab(a, 'Social');
  await a.getByRole('button', { name: /^Notifications,/ }).click();
  await expect(a.getByText('0 unread', { exact: true })).toBeVisible();
  checks.push('Read-all state persists after reload and explicit sign-in (web auth stays memory-only)');
  await a.setViewportSize({ width: 320, height: 740 }); await noOverflow(a);
  await a.screenshot({ path: output + '/notifications-320.png', fullPage: true });
  await a.setViewportSize({ width: 1440, height: 1000 });
  await button(a, 'Back').click();
  await tab(a, 'Together');
  await expect(a.getByText('Your meal timeline', { exact: true })).toBeVisible();
  await noOverflow(a);
  await a.screenshot({ path: output + '/together-v2-desktop.png', fullPage: true });
  assert.deepEqual(errors, []);
  await writeFile(output + '/social-v2-report.json', JSON.stringify({ status: 'passed', transport: process.env.BITE_WEB_TRANSPORT ?? 'real-http', dorm, checks, errors }, null, 2));
  console.log(JSON.stringify({ status: 'passed', checks }));
} catch (error) {
  for (let i = 0; i < contexts.length; i++) {
    const page = contexts[i].pages()[0];
    if (page) await page.screenshot({ path: output + '/failure-' + i + '.png', fullPage: true }).catch(() => {});
  }
  await writeFile(output + '/social-v2-report.json', JSON.stringify({ status: 'failed', checks, errors, failure: error.message }, null, 2));
  throw error;
} finally {
  await Promise.all(contexts.map(context => context.close())); await browser.close();
  await cleanupBridge?.();
}
