// Render design/dish-art/*.svg to transparent PNGs in apps/client/assets/dishes/.
// Usage: node scripts/dish_art/render.mjs [--sheet path.png]
import { readFile, readdir, mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const require = createRequire(path.join(root, 'apps/client/package.json'));
const { chromium } = require('playwright');
const src = path.join(root, 'design/dish-art');
const out = path.join(root, 'apps/client/assets/dishes');
const PX = 384;

const manifest = JSON.parse(await readFile(path.join(src, 'manifest.json'), 'utf8'));
await mkdir(out, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: PX, height: PX } });
for (const name of Object.keys(manifest)) {
  const svg = await readFile(path.join(src, `${name}.svg`), 'utf8');
  await page.setContent(`<style>html,body{margin:0;background:transparent}svg{width:${PX}px;height:${PX}px;display:block}</style>${svg}`);
  await page.locator('svg').screenshot({ path: path.join(out, `${name}.png`), omitBackground: true });
}
const sheetArg = process.argv.indexOf('--sheet');
if (sheetArg > 0) {
  const tiles = await Promise.all(Object.entries(manifest).map(async ([name, m]) =>
    `<figure style="margin:0;background:${m.tile};border:3px solid #1B1B1B;border-radius:18px;box-shadow:4px 4px 0 #1B1B1B;padding:8px;text-align:center;font:700 14px sans-serif">${await readFile(path.join(src, `${name}.svg`), 'utf8')}<figcaption>${name}</figcaption></figure>`));
  await page.setViewportSize({ width: 1100, height: 600 });
  await page.setContent(`<body style="margin:0;background:#FFF4E0;padding:20px;display:grid;grid-template-columns:repeat(8,1fr);gap:14px">${tiles.join('')}</body>`);
  await page.addStyleTag({ content: 'svg{width:100%;height:auto}' });
  await page.screenshot({ path: process.argv[sheetArg + 1], fullPage: true });
}
await browser.close();
console.log(`Rendered ${Object.keys(manifest).length} PNGs to ${path.relative(root, out)}`);
