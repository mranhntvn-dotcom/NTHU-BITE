// Run against an explicitly chosen disposable/snapshot API; creates synthetic accounts.
import assert from 'node:assert/strict';
import { randomBytes, randomUUID } from 'node:crypto';
import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { chromium, expect } from '@playwright/test';

const origin = process.env.BITE_AUTH_ORIGIN ?? 'http://localhost:8081';
const output = process.env.BITE_AUTH_QA_DIR;
assert.ok(output, 'Set BITE_AUTH_QA_DIR to an isolated evidence directory');
assert.ok(['localhost', '127.0.0.1'].includes(new URL(origin).hostname));
await mkdir(output, { recursive: true });
const checks = [], errors = [];
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const button = (page, name) => page.getByRole('button', { name, exact: true });
const warning = 'The local service is unavailable. Start the local server, then try again.';
try {
  for (const width of [320, 390, 1024]) {
    const context = await browser.newContext({ viewport: { width, height: 900 } });
    try {
      const page = await context.newPage();
      page.setDefaultTimeout(15000);
      page.on('pageerror', error => errors.push(error.message));
      await page.goto(origin);
      await expect(page.getByText('Connecting to NTHU BITE…', { exact: true })).toHaveCount(0);
      await expect(page.getByText(warning, { exact: true })).toHaveCount(0);
      await button(page, 'New here? Create account').click();
      await expect(page.getByRole('textbox')).toHaveCount(2);
      await expect(page.getByRole('textbox', { name: 'Email', exact: true })).toHaveCount(0);
      await expect(page.getByRole('textbox', { name: 'Display name', exact: true })).toHaveCount(0);
      const username = 'qa_' + randomUUID().replaceAll('-', '').slice(0, 16);
      const password = randomBytes(24).toString('hex');
      const usernameField = page.getByRole('textbox', { name: 'Username', exact: true });
      const passwordField = page.getByLabel('Password (10–128 characters)', { exact: true });
      await usernameField.fill('bad username');
      await passwordField.fill(password);
      await button(page, 'Create account').click();
      await expect(page.getByRole('alert')).toContainText('Use 3–30');
      await usernameField.fill('  ' + username.toUpperCase() + '  ');
      await button(page, 'Create account').click();
      await expect(page.getByText('8 matching dishes', { exact: true })).toBeVisible();
      await page.getByRole('tab', { name: 'Profile', exact: true }).click();
      await expect(page.getByText(username, { exact: true }).first()).toBeVisible();
      await button(page, 'Settings').click();
      await button(page, 'Sign out').click();
      await button(page, 'Sign out of this account').click();
      await expect(button(page, 'Sign in')).toBeVisible();
      // Exercise error paths once; eight API auth calls total respect the 10/minute limit.
      if (width === 320) {
        await button(page, 'New here? Create account').click();
        await usernameField.fill(username.toUpperCase());
        await passwordField.fill(password);
        await button(page, 'Create account').click();
        await expect(page.getByText('This username is already taken', { exact: true })).toBeVisible();
        await button(page, 'Already have an account? Sign in').click();
        await usernameField.fill(username);
        await passwordField.fill('incorrect-password');
        await button(page, 'Sign in').click();
        await expect(page.getByText('Username or password is incorrect', { exact: true })).toBeVisible();
      }
      await expect(page.getByRole('textbox')).toHaveCount(2);
      await passwordField.fill(password);
      await usernameField.fill(username.toUpperCase());
      await button(page, 'Sign in').click();
      await expect(page.getByText('8 matching dishes', { exact: true })).toBeVisible();
      await page.getByRole('tab', { name: 'Profile', exact: true }).click();
      await button(page, 'Settings').click();
      await button(page, 'Sign out').click();
      await button(page, 'Sign out of this account').click();
      await expect(button(page, 'Sign in')).toBeVisible();
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
      await page.screenshot({ path: path.join(output, `login-${width}.png`), fullPage: true });
      checks.push({ width, result: 'Two-field registration/login, validation, normalized login, Profile and logout passed', errorPaths: width === 320 ? 'Duplicate username and incorrect password passed' : 'Covered at 320px' });
    } finally {
      await context.close();
    }
  }
  assert.deepEqual(errors, []);
  await writeFile(path.join(output, 'browser-report.json'), JSON.stringify({ status: 'passed', checks, errors }, null, 2));
  console.log(JSON.stringify({ status: 'passed', checks }));
} catch (error) {
  await writeFile(path.join(output, 'browser-report.json'), JSON.stringify({ status: 'failed', checks, errors, failure: error.message }, null, 2));
  throw error;
} finally {
  await browser.close();
}
