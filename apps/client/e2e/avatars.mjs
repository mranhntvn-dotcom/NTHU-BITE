// Read-only browser verification against the explicitly seeded local demo.
// Creates/revokes only this check's login session; does not change relationships.
import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { chromium, expect } from '@playwright/test';

const origin = process.env.BITE_AVATAR_ORIGIN ?? 'http://localhost:8081';
assert.ok(['localhost', '127.0.0.1'].includes(new URL(origin).hostname));
const output = '../../.cache/avatar-readers-web';
await mkdir(output, { recursive: true });
const state = JSON.parse(await readFile('../../.local/matching-demo.json', 'utf8'));
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await context.newPage();
page.setDefaultTimeout(20000);
const errors = [], checks = [], imageRequests = [];
const button = name => page.getByRole('button', { name, exact: true });
page.on('pageerror', error => errors.push(error.message));
page.on('request', request => {
  if (/\/auth\/avatars\/[^/]+\/image$/.test(request.url())) imageRequests.push(request);
});
try {
  await page.goto(origin);
  await page.getByRole('textbox', { name: 'Username', exact: true }).fill('demo_taster');
  await page.getByLabel(/^Password/).fill(state.accounts.demo_taster.password);
  await button('Sign in').click();
  await page.getByRole('tab', { name: /^Social(,|$)/ }).click();
  const feedResponse = page.waitForResponse(response => {
    const url = new URL(response.url());
    return url.pathname.endsWith('/social/posts') && url.searchParams.get('scope') === 'community';
  });
  await button('Community').click();
  const response = await feedResponse;
  assert.equal(response.status(), 200);
  const posts = await response.json();
  const own = state.accounts.demo_taster.id;
  const post = posts.find(p => p.owner_id !== own && p.author_avatar_path);
  assert.ok(post, 'Another readable demo author has an avatar path');
  await expect(page.getByRole('img', { name: post.author_name + ' photo', exact: true }).first())
    .toBeVisible({ timeout: 20000 });
  await page.screenshot({ path: output + '/community.png' });
  checks.push('Another author avatar displays in the real public feed');

  const username = Object.entries(state.accounts).find(([, info]) => info.id === post.owner_id)?.[0];
  assert.ok(username, 'Use only an existing demo account for the search check');
  await button('Connections').click();
  await page.getByRole('textbox', { name: 'Find a username', exact: true }).fill(username);
  const searchResponse = page.waitForResponse(response => new URL(response.url()).pathname.endsWith('/social/search'));
  await button('Search people').click();
  const person = (await (await searchResponse).json()).find(p => p.user_id === post.owner_id);
  assert.equal(person.avatar_path, post.author_avatar_path);
  await expect(page.getByRole('dialog').getByRole('img', { name: post.author_name + ' photo', exact: true }))
    .toBeVisible({ timeout: 20000 });
  await page.screenshot({ path: output + '/connections.png' });
  checks.push('Search/Add your friend displays the same permitted avatar');
  await button('Close').click();

  assert.ok(imageRequests.length > 0);
  for (const request of imageRequests) {
    assert.ok(request.headers().authorization?.startsWith('Bearer '));
    assert.equal(new URL(request.url()).search, '');
  }
  checks.push('Avatar requests use authenticated headers without token URLs');
  await page.getByRole('tab', { name: /^Profile(,|$)/ }).click();
  await button('Settings').click();
  await button('Sign out').click();
  await button('Sign out of this account').click();
  await expect(button('Sign in')).toBeVisible();
  assert.deepEqual(errors, []);
  await writeFile(output + '/report.json', JSON.stringify({ status: 'passed', checks, errors }, null, 2));
  console.log(JSON.stringify({ status: 'passed', checks }));
} catch (error) {
  await page.screenshot({ path: output + '/failure.png', fullPage: false }).catch(() => {});
  await writeFile(output + '/report.json', JSON.stringify({ status: 'failed', checks, errors, failure: error.message }, null, 2));
  throw error;
} finally {
  await browser.close();
}
