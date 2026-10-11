// Separate visual review of the current UI, not multi-account or device acceptance.
import { chromium, expect } from '@playwright/test';
import { mkdir } from 'node:fs/promises';
import assert from 'node:assert/strict';

const screenshots = process.env.BITE_SCREENSHOTS;
const prefix = process.env.BITE_SCREENSHOT_PREFIX ?? 'apple';
await mkdir(screenshots, { recursive: true });
const browser = await chromium.launch({ channel: 'msedge', headless: true });
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await context.newPage();
const errors = [];
const networkFailures = [];
page.on('pageerror', error => errors.push(error.message));
page.on('requestfailed', request => networkFailures.push({ url: request.url(), failure: request.failure() }));
const tab = async name => page.getByRole('tab', { name, exact: true }).click();
const capture = async name => {
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth),
    true, 'Horizontal overflow: ' + name);
  if (prefix === 'instagram') {
    const greenSurfaces = await page.evaluate(() => [...document.querySelectorAll('*')].filter(element => {
      const style = getComputedStyle(element);
      return [style.color, style.backgroundColor, style.borderColor].some(color => {
        const channels = color.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)/);
        if (!channels) return false;
        const [, red, green, blue] = channels.map(Number);
        return green > red * 1.15 && green > blue * 1.15;
      });
    }).length);
    assert.equal(greenSurfaces, 0, 'Green interface surface: ' + name);
    const navigation = await page.getByRole('tab', { name: 'Profile', exact: true }).boundingBox();
    assert.ok(navigation && navigation.height >= 48, 'Small navigation target: ' + name);
    if (page.viewportSize().width >= 1000) {
      assert.ok(navigation.x < 220 && navigation.width <= 220, 'Desktop sidebar: ' + name);
    }
  }
  await page.screenshot({ path: screenshots + '/' + prefix + '-' + name + '.png' });
};
try {
  await page.goto('http://127.0.0.1:8766');
  await page.getByRole('button', { name: 'New here? Create account' }).click();
  await page.getByRole('textbox', { name: 'Display name', exact: true }).fill('Visual review');
  await page.getByRole('textbox', { name: 'Email', exact: true }).fill('visual-review@example.com');
  await page.getByLabel('Password (10–128 characters)', { exact: true }).fill('disposable-ui-fixture-password');
  await page.getByRole('button', { name: 'Create account', exact: true }).click();
  await expect(page.getByText('8 matching dishes', { exact: true })).toBeVisible();
  await capture('discover-390');
  if (prefix === 'instagram') {
    await page.getByRole('button', { name: 'Show filters' }).click();
    await page.getByRole('button', { name: 'Vegan', exact: true }).click();
    await capture('selected-filter');
    await page.getByRole('button', { name: 'Clear filters' }).click();
    await page.getByRole('button', { name: 'Hide filters' }).click();
  }
  await tab('Planner');
  await expect(page.getByText('No plan selected', { exact: true })).toBeVisible();
  await capture('planner-empty');
  await page.getByRole('button', { name: 'Build a plan' }).click();
  await page.getByRole('button', { name: 'Find my meals' }).click();
  await page.getByRole('button', { name: 'Preview option 1' }).click();
  await expect(page.getByText('Plan preview', { exact: true })).toBeVisible();
  await capture('planner-preview');
  await tab('Social');
  await page.getByRole('button', { name: 'Create post', exact: true }).click();
  const chooser = page.waitForEvent('filechooser');
  await page.getByRole('button', { name: 'Choose photo', exact: true }).click();
  await (await chooser).setFiles(process.env.BITE_WEB_PHOTO);
  await page.getByRole('textbox', { name: 'Caption (optional)' }).fill('A little food moment.');
  await page.getByRole('button', { name: 'Save post', exact: true }).click();
  await expect(page.getByRole('img', { name: 'A little food moment.', exact: true })).toBeVisible();
  await capture('social-post');
  await page.getByRole('button', { name: 'Open full photo', exact: true }).click();
  await expect(page.getByRole('img', { name: 'Full photo: A little food moment.', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Close', exact: true }).click();
  await tab('Together');
  await expect(page.getByText('Make a meal a shared moment', { exact: true })).toBeVisible();
  await capture('together-empty');
  await page.getByRole('button', { name: 'Invite partner', exact: true }).click();
  await expect(page.getByText('No friends yet. Exchange a code and accept a request to eat together.', { exact: true })).toBeVisible();
  await capture('invite-sheet');
  await page.getByRole('button', { name: 'Close', exact: true }).click();
  await tab('Profile');
  await page.getByRole('button', { name: 'Change avatar', exact: true }).click();
  const avatarChooser = page.waitForEvent('filechooser');
  await page.getByRole('button', { name: 'Choose avatar photo', exact: true }).click();
  await (await avatarChooser).setFiles(process.env.BITE_WEB_PHOTO);
  await expect(page.getByRole('img', { name: 'Avatar preview', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Save avatar', exact: true }).click();
  await expect(page.getByRole('img', { name: 'Visual review photo', exact: true }).first()).toBeVisible();
  await expect(page.getByRole('img', { name: 'A little food moment.', exact: true })).toBeVisible();
  await capture('profile');
  await page.getByRole('button', { name: 'Edit profile', exact: true }).click();
  await page.getByRole('textbox', { name: 'Bio (optional, up to 240 characters)' }).fill('A campus food diary.');
  await page.getByRole('button', { name: 'Save profile', exact: true }).click();
  await expect(page.getByText('Profile saved.', { exact: true })).toBeVisible();
  for (const width of [320, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    for (const name of ['Discover', 'Planner', 'Social', 'Together', 'Profile']) {
      await tab(name);
      if (name === 'Together') await expect(page.getByText('Make a meal a shared moment', { exact: true })).toBeVisible();
      if (name === 'Discover') await expect(page.getByText('8 matching dishes', { exact: true })).toBeVisible();
      await capture(name.toLowerCase() + '-' + width);
    }
  }
  assert.deepEqual(errors, [], 'Uncaught browser errors');
  console.log('PASS: single-account visual review, avatar upload, plan preview, private post/photo detail, edit profile; 320/390/1280 widths.');
  console.log('LIMIT: no saved daily plans/nutrition, two-account Together/Memories or device verification.');
} catch (error) {
  await page.screenshot({ path: screenshots + '/' + prefix + '-review-failure.png' });
  console.error('Browser errors:', errors);
  console.error('Network failures:', networkFailures);
  throw new Error(String(error.message).replaceAll('disposable-ui-fixture-password', '[redacted fixture]'));
} finally {
  await context.close(); await browser.close();
}
