// Exercise the running app and API without creating accounts or changing local data.
import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { chromium, expect } from '@playwright/test';

const origin = process.env.BITE_HEALTH_ORIGIN ?? 'http://localhost:8081';
assert.ok(['localhost', '127.0.0.1'].includes(new URL(origin).hostname));
const output = '../../.cache/service-health-web';
await mkdir(output, { recursive: true });
const serverSource = await readFile('../../backend/app/main.py', 'utf8');
const revision = serverSource.match(/SCHEMA_VERSION = "([^"]+)"/)[1];
const warning = 'The local service is unavailable. Start the local server, then try again.';
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await context.newPage();
page.setDefaultTimeout(15000);
const errors = [], checks = [], failures = [];
page.on('pageerror', error => errors.push(error.message));
page.on('requestfailed', request => failures.push({ url: request.url(), error: request.failure()?.errorText }));
async function ready() {
  await expect(page.getByRole('button', { name: 'Sign in', exact: true })).toBeVisible();
  await expect(page.getByText('Connecting to NTHU BITE\u2026', { exact: true })).toHaveCount(0);
  await expect(page.getByText(warning, { exact: true })).toHaveCount(0);
}
try {
  const healthResponse = page.waitForResponse(response => response.url().endsWith('/api/v1/health'));
  await page.goto(origin);
  const response = await healthResponse;
  assert.equal(response.status(), 200);
  const health = await response.json();
  assert.equal(health.status, 'ok');
  assert.equal(health.schema_version, revision);
  await ready();
  checks.push('Live API revision accepted by the login screen');
  await page.screenshot({ path: output + '/login-ready.png', fullPage: true });

  await page.route('**/api/v1/health', route => route.fulfill({ json: { ...health, schema_version: 'unsupported' } }));
  await page.reload();
  await expect(page.getByText(warning, { exact: true })).toBeVisible();
  checks.push('Incompatible API revision still rejected');
  await page.unroute('**/api/v1/health');
  await page.getByRole('button', { name: 'Try again', exact: true }).click();
  await ready();
  checks.push('Retry recovers after the API revision becomes compatible');

  await page.route('**/api/v1/health', route => route.abort('connectionrefused'));
  await page.reload();
  await expect(page.getByText(warning, { exact: true })).toBeVisible();
  await page.unroute('**/api/v1/health');
  await page.getByRole('button', { name: 'Try again', exact: true }).click();
  await ready();
  checks.push('Unavailable API shows a warning and Retry recovers');

  if (process.argv.includes('--verify-login')) {
    const credentials = JSON.parse(await readFile('../../.local/test-account-username.json', 'utf8'));
    await page.getByRole('textbox', { name: 'Username', exact: true }).fill(credentials.username);
    await page.getByLabel(/^Password/).fill(credentials.password);
    const loginResponse = page.waitForResponse(response => response.url().endsWith('/api/v1/auth/login'));
    await page.getByRole('button', { name: 'Sign in', exact: true }).click();
    assert.equal((await loginResponse).status(), 200, 'Saved local test account can sign in');
    await page.getByRole('tab', { name: /^Profile(,|$)/ }).click();
    await page.getByRole('button', { name: 'Settings', exact: true }).click();
    await page.getByRole('button', { name: 'Sign out', exact: true }).click();
    await page.getByRole('button', { name: 'Sign out of this account', exact: true }).click();
    await ready();
    checks.push('Existing local test account signs in, opens Profile and signs out');
  }
  assert.deepEqual(errors, []);
  await writeFile(output + '/report.json', JSON.stringify({ status: 'passed', revision, checks, errors }, null, 2));
  console.log(JSON.stringify({ status: 'passed', revision, checks }));
} catch (error) {
  await page.screenshot({ path: output + '/failure.png', fullPage: true }).catch(() => {});
  await writeFile(output + '/report.json', JSON.stringify({ status: 'failed', checks, errors, failures, failure: error.message }, null, 2));
  throw error;
} finally {
  await browser.close();
}
