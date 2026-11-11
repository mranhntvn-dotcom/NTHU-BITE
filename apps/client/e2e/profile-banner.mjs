// Real disposable API and actual file-picker UI, protected media and playback.
import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { attachInProcess } from './in-process-transport.mjs';
const output = process.env.BITE_BROWSER_OUTPUT ?? '../../.cache/profile-banner/browser';
await mkdir(output, { recursive: true });
const fixtures = await mkdtemp(resolve(output, 'fixtures-'));
const generated = spawnSync(process.env.BITE_TEST_PYTHON ?? 'python3',
  [resolve('../../scripts/generate_banner_fixtures.py'), fixtures], { encoding: 'utf8' });
if (generated.error || generated.status !== 0) {
  await rm(fixtures, { recursive: true, force: true });
  throw generated.error ?? new Error(generated.stderr || 'Could not generate banner fixtures');
}
const browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: 'no-preference' });
const cleanup = await attachInProcess(context);
const origin = 'http://127.0.0.1:8766', base = 'http://127.0.0.1:8765/api/v1';
const button = (p, name) => p.getByRole('button', { name, exact: true });
const sheet = p => p.getByRole('dialog').last();
const checks = [], errors = []; let current, failure;
const record = text => { checks.push(text); console.log('PASS: ' + text); };
async function register(username) {
  const page = await context.newPage(); current = page; page.on('pageerror', e => errors.push(e.message));
  await page.goto(origin); await button(page, 'New here? Create account').click();
  await page.getByRole('textbox', { name: 'Username', exact: true }).fill(username);
  await page.getByLabel(/^Password/).fill('synthetic-banner-browser-password');
  const response = page.waitForResponse(r => r.url() === base + '/auth/register' && r.request().method() === 'POST');
  await button(page, 'Create account').click(); const result = await (await response).json();
  await expect(page.getByRole('tab', { name: /^Profile(,|$)/ })).toBeVisible();
  return { page, token: result.access_token, id: result.user.id };
}
async function call(person, method, path, data, status = 200) {
  const result = await person.page.evaluate(async ({ base, token, method, path, data }) => {
    const r = await fetch(base + path, { method, headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' }, body: data === undefined ? undefined : JSON.stringify(data) });
    return { status: r.status, body: r.status === 204 ? null : await r.json() };
  }, { base, token: person.token, method, path, data });
  assert.equal(result.status, status, JSON.stringify(result.body)); return result.body;
}
async function options(page, action) { await button(page, 'Profile options').click(); await button(sheet(page), action).click(); }
async function choose(page, filename) {
  const chooser = page.waitForEvent('filechooser');
  await button(sheet(page), 'Choose banner file').click();
  await (await chooser).setFiles(resolve(fixtures, filename));
  await expect(button(sheet(page), 'Save banner')).toBeVisible();
}
async function capture(page, name) {
  if (await page.locator('canvas').count()) {
    await page.waitForFunction(() => { const c = document.querySelector('canvas'), s = c?.closest('[data-testid="character-stage"]'); return c && s && Math.abs(c.getBoundingClientRect().width - s.getBoundingClientRect().width) < 2 && Math.abs(c.getBoundingClientRect().height - s.getBoundingClientRect().height) < 2; });
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    await page.locator('canvas').evaluate(c => { const gl = c.getContext('webgl2') || c.getContext('webgl'); gl?.finish(); });
  }
  await page.screenshot({ path: output + '/' + name + '.png', fullPage: true });
}
try {
  const host = await register('bannerhost'), guest = await register('bannerguest'); current = host.page;
  // Establish actual likes and active follows through their canonical endpoints.
  const post = await call(host, 'POST', '/social/posts', { caption: 'Lunch near campus?', purpose: 'question', visibility: 'public' }, 201);
  await call(guest, 'POST', '/social/posts/' + post.id + '/like');
  await call(guest, 'POST', '/social/follows/' + host.id);
  await host.page.getByRole('tab', { name: /^Profile(,|$)/ }).click();
  await expect(host.page.getByTestId('club-sidebar')).toBeVisible();
  await expect(button(host.page, 'Followers, 1')).toBeVisible();
  await expect(host.page.getByLabel('1 likes received', { exact: true })).toBeVisible();
  const bannerBox = await host.page.getByTestId('profile-banner').boundingBox();
  assert.equal(bannerBox.y, 0); assert.equal(bannerBox.x, 220);
  await expect(host.page.getByTestId('profile-hero')).toHaveCSS('background-color', 'rgba(0, 0, 0, 0)');
  await expect(host.page.getByTestId('profile-member-space')).toHaveCSS('border-radius', '0px');
  await capture(host.page, 'profile-default-desktop');
  record('Full-page Profile starts at the top, real counts show and desktop has a left rail');
  await options(host.page, 'Change banner'); await choose(host.page, 'banner.png');
  assert.equal((await call(host, 'GET', '/club/banner')).kind, 'none');
  await button(sheet(host.page), 'Save banner').click();
  await expect(host.page.getByRole('dialog')).toHaveCount(0);
  await expect(host.page.getByRole('img', { name: 'Profile banner', exact: true })).toBeVisible();
  const staticBanner = await call(host, 'GET', '/club/banner'); assert.equal(staticBanner.kind, 'image');
  await capture(host.page, 'profile-static-desktop');
  await options(host.page, 'Change banner'); await choose(host.page, 'banner.gif');
  await button(sheet(host.page), 'Cancel banner changes').click();
  assert.equal((await call(host, 'GET', '/club/banner')).revision, staticBanner.revision);
  record('File selection stays local until save; image banner persists and cancelling a draft preserves it');
  await options(host.page, 'Change banner'); await choose(host.page, 'banner.gif');
  const pendingSave = host.page.waitForResponse(r => r.url() === base + '/club/banner' && r.request().method() === 'PUT', { timeout: 45000 });
  await button(sheet(host.page), 'Save banner').click(); const saveResponse = await pendingSave; assert.equal(saveResponse.status(), 200, await saveResponse.text()); await expect(host.page.getByRole('dialog')).toHaveCount(0);
  await expect(host.page.locator('video')).toBeVisible();
  await host.page.waitForFunction(() => { const v = document.querySelector('video'); return v && v.readyState >= 2 && !v.paused; });
  assert.equal((await call(host, 'GET', '/club/banner')).kind, 'video');
  await options(host.page, 'Pause live banner'); await expect.poll(() => host.page.locator('video').evaluate(v => v.paused)).toBe(true);
  await options(host.page, 'Resume live banner'); await expect.poll(() => host.page.locator('video').evaluate(v => v.paused)).toBe(false);
  await capture(host.page, 'profile-gif-live');
  record('Uploaded GIF becomes a playing muted wallpaper with pause/resume controls');
  await options(host.page, 'Change banner'); await choose(host.page, 'banner.mp4');
  await button(sheet(host.page), 'Save banner').click(); await expect(host.page.getByRole('dialog')).toHaveCount(0);
  await expect(host.page.locator('video')).toBeVisible(); assert.equal(await host.page.locator('video').evaluate(v => v.muted), true);
  await host.page.reload(); await host.page.getByRole('textbox', { name: 'Username', exact: true }).fill('bannerhost');
  await host.page.getByLabel(/^Password/).fill('synthetic-banner-browser-password'); await button(host.page, 'Sign in').click();
  await host.page.getByRole('tab', { name: /^Profile(,|$)/ }).click(); await expect(host.page.locator('video')).toBeVisible();
  record('Uploaded MP4 is muted and the banner survives re-login');
  for (const [width, height, label] of [[1024, 720, 'wide'], [853, 600, 'zoom-150'], [640, 450, 'zoom-200'], [390, 844, 'phone'], [320, 640, 'small-phone']]) {
    await host.page.setViewportSize({ width, height });
    await expect(host.page.getByTestId(width >= 1000 ? 'club-sidebar' : 'club-bottom-bar')).toBeVisible();
    const bounds = await host.page.getByTestId('profile-banner').boundingBox(); assert.equal(bounds.y, 0);
    assert.equal(bounds.x, width >= 1000 ? 220 : 0);
    assert.ok(await host.page.evaluate(() => Math.max(document.body.scrollWidth, document.documentElement.scrollWidth) - innerWidth) <= 1);
    await capture(host.page, 'profile-' + label);
  }
  record('Wide rail switches to bottom navigation at zoom/narrow widths; banner remains flush with no overflow');
  // Re-login into a fresh document under reduced motion so native/web hooks see it at mount.
  await host.page.emulateMedia({ reducedMotion: 'reduce' }); await host.page.reload();
  await host.page.getByRole('textbox', { name: 'Username', exact: true }).fill('bannerhost'); await host.page.getByLabel(/^Password/).fill('synthetic-banner-browser-password'); await button(host.page, 'Sign in').click();
  await host.page.getByRole('tab', { name: /^Profile(,|$)/ }).click();
  await expect(host.page.getByRole('img', { name: 'Profile banner', exact: true })).toBeVisible();
  await expect(host.page.locator('video')).toHaveCount(0); await capture(host.page, 'profile-reduced-motion');
  await options(host.page, 'Change banner'); await button(sheet(host.page), 'Remove banner').click();
  await button(sheet(host.page), 'Confirm remove banner').click(); await expect(host.page.getByRole('dialog')).toHaveCount(0);
  assert.equal((await call(host, 'GET', '/club/banner')).kind, 'none');
  assert.deepEqual(errors, []);
  record('Reduced motion uses the static poster; removing a banner restores the background without page errors');
} catch (e) { failure = e; console.error(e); if (current) { await capture(current, 'failure').catch(() => {}); await writeFile(output + '/failure.txt', await current.locator('body').innerText()).catch(() => {}); } }
finally { await writeFile(output + '/report.json', JSON.stringify({ checks, errors, failure: failure?.stack ?? null }, null, 2)); await cleanup(); await context.close(); await browser.close(); await rm(fixtures, { recursive: true, force: true }); }
if (failure) process.exitCode = 1;
