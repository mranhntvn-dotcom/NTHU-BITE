// Live local-demo navigation; simulated private/unavailable responses affect only this browser.
import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { chromium, expect } from '@playwright/test';

const origin = process.env.BITE_PROFILE_ORIGIN ?? 'http://localhost:8081';
assert.ok(['localhost', '127.0.0.1'].includes(new URL(origin).hostname));
const output = '../../.cache/person-profile-web';
await mkdir(output, { recursive: true });
const state = JSON.parse(await readFile('../../.local/matching-demo.json', 'utf8'));
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await context.newPage();
page.setDefaultTimeout(20000);
const errors = [], checks = [];
const button = name => page.getByRole('button', { name, exact: true });
const tab = name => page.getByRole('tab', { name: new RegExp('^' + name + '(,|$)') });
page.on('pageerror', error => errors.push(error.message));
try {
  await page.goto(origin);
  await page.getByRole('textbox', { name: 'Username', exact: true }).fill('demo_taster');
  await page.getByLabel(/^Password/).fill(state.accounts.demo_taster.password);
  await button('Sign in').click();
  await tab('Social').click();
  const feedResponse = page.waitForResponse(response => {
    const url = new URL(response.url());
    return url.pathname.endsWith('/social/posts') && url.searchParams.get('scope') === 'community';
  });
  await button('Community').click();
  const posts = await (await feedResponse).json();
  const post = posts.find(p => p.owner_id !== state.accounts.demo_taster.id && p.author_avatar_path);
  assert.ok(post);
  const profileResponse = page.waitForResponse(response => response.url().endsWith('/social/people/' + post.owner_id));
  await button('View ' + post.author_name + "'s profile").first().click();
  const profile = await (await profileResponse).json();
  assert.ok(profile.bio);
  await expect(page).toHaveURL(new RegExp('/person\\?id=' + post.owner_id));
  await expect(page.getByText(profile.bio, { exact: true })).toBeVisible();
  await expect(button('Manage connection')).toBeVisible();
  await page.screenshot({ path: output + '/public-bio.png' });
  checks.push('Tapping a Social author opens the real permitted bio and avatar');
  await button('Back').click();
  await expect(button('Connections')).toBeVisible();
  await button('Connections').click();
  await page.getByRole('textbox', { name: 'Find a username', exact: true }).fill(profile.username);
  await button('Search people').click();
  await page.getByRole('dialog').getByRole('button', {
    name: 'View ' + profile.display_name + "'s profile", exact: true,
  }).click();
  await expect(button('Manage connection')).toBeVisible();
  await expect(page.getByText(profile.bio, { exact: true })).toBeVisible();
  await expect(button('Close')).toHaveCount(0);
  checks.push('Search result opens the profile and closes its parent modal');

  const target = '**/social/people/' + post.owner_id;
  await page.route(target, route => route.fulfill({ json: {
    ...profile, is_private: true, can_view_content: false, bio: null, avatar_path: null,
  } }));
  await button('Refresh profile').click();
  await expect(page.getByText('This account is private. An approved follow is needed to view their bio.', { exact: true })).toBeVisible();
  await expect(page.getByText(profile.bio, { exact: true })).toHaveCount(0);
  await page.screenshot({ path: output + '/private-shell.png' });
  checks.push('Private shell never displays a hidden bio');
  await page.unroute(target);
  await page.route(target, route => route.fulfill({ status: 404, json: { error: { code: '404', message: 'Person unavailable' } } }));
  await button('Refresh profile').click();
  await expect(page.getByText('Profile unavailable', { exact: true })).toBeVisible();
  await expect(page.getByText(profile.bio, { exact: true })).toHaveCount(0);
  await page.unroute(target);
  await button('Try again').click();
  await expect(page.getByText(profile.bio, { exact: true })).toBeVisible();
  checks.push('Unavailable profile is neutral and Retry recovers');
  await button('Back').click();
  await button('My posts').click();
  await button("View Demo Taster's profile").first().click();
  await expect(button('Edit profile')).toBeVisible();
  checks.push('Own identity opens the existing editable Profile');
  await button('Settings').click();
  await button('Sign out').click();
  await button('Sign out of this account').click();
  await expect(button('Sign in')).toBeVisible();
  assert.deepEqual(errors, []);
  await writeFile(output + '/report.json', JSON.stringify({ status: 'passed', checks, errors }, null, 2));
  console.log(JSON.stringify({ status: 'passed', checks }));
} catch (error) {
  await page.screenshot({ path: output + '/failure.png' }).catch(() => {});
  await writeFile(output + '/report.json', JSON.stringify({ status: 'failed', checks, errors, failure: error.message }, null, 2));
  throw error;
} finally {
  await browser.close();
}
