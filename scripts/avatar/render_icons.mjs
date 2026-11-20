/** Render every published v3 catalog icon using the real GLBs and preview page.
 * Run from any directory: node scripts/avatar/render_icons.mjs
 * Inspect icon ids and camera framing without a browser: append --plan
 * Register existing PNGs without re-rendering: append --registry-only
 * Requires the existing .venv and apps/client Playwright/Three.js dependencies.
 * No network, API server or private user data is used. Output: 256px PNGs + Metro imports.
 */
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { normalizeAppearance } from '../../apps/client/src/api/character.ts';
import { resolveLook, tintColor } from '../../apps/client/src/avatar/resolveLook.ts';

const root = fileURLToPath(new URL('../../', import.meta.url));
const require = createRequire(new URL('../../apps/client/package.json', import.meta.url));
const { chromium } = require('playwright');
const three = path.join(root, 'apps/client/node_modules/three');
const assets = path.join(root, 'apps/client/assets/avatar');
const output = path.join(assets, 'icons');
const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'avatar-icons-'));

function catalog() {
  const file = path.join(temp, 'catalog.json');
  execFileSync(path.join(root, '.venv/bin/python'), ['-c',
    'import sys,json; sys.path.insert(0,sys.argv[1]); from app.modules.club.avatar_catalog import CATALOG; open(sys.argv[2],"w").write(json.dumps(CATALOG))',
    path.join(root, 'backend'), file], { stdio: 'inherit' });
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}
function bounds(body) {
  const raw = fs.readFileSync(path.join(assets, `bite-avatar-${body}.glb`));
  const doc = JSON.parse(raw.subarray(20, 20 + raw.readUInt32LE(12)).toString());
  return new Map(doc.meshes.map(m => [m.name, m.primitives.map(p => doc.accessors[p.attributes.POSITION])]));
}
function frame(boxes) {
  const minX = Math.min(...boxes.map(b => b.min[0])), maxX = Math.max(...boxes.map(b => b.max[0]));
  const minY = Math.min(...boxes.map(b => b.min[1])), maxY = Math.max(...boxes.map(b => b.max[1]));
  // Preview camera FOV 22°, distance 3.6 / zoom. Leave room for the outline and depth.
  const span = Math.max(maxX - minX, maxY - minY, 0.30) * 1.30;
  return { zoom: Math.min(4, 1.25 / span), cy: (minY + maxY) / 2 + 0.035 };
}
function jobs(c) {
  const bodyBounds = { boy: bounds('boy'), girl: bounds('girl') };
  const make = (icon, body, appearance, meshes, neutral = null) => {
    if (!/^(face|hair|item)_[a-z0-9_]+$/.test(icon)) throw new Error(`Invalid icon id: ${icon}`);
    const look = resolveLook(appearance, c);
    if (neutral) for (const [material, rule] of Object.entries(neutral.tint)) {
      look.colors[material] = tintColor(rule, { color: '#87909C', accent: '#4D5666' });
    }
    return { icon, body, look, ...frame(meshes.flatMap(m => {
      const box = bodyBounds[body].get(m); if (!box) throw new Error(`Missing mesh: ${m}`); return box;
    })) };
  };
  const base = body => {
    const type = c.body_types.find(t => t.asset === body);
    return { ...normalizeAppearance(null), ...type.default, body: { ...normalizeAppearance(null).body, ...type.default.body } };
  };
  const all = [];
  for (const face of c.faces) {
    const body = face.set === 'girl' ? 'girl' : 'boy', a = base(body);
    all.push(make(face.icon, body, { ...a, face: face.id }, [face.mesh, c.hair.styles.find(h => h.id === a.hair.style).mesh]));
  }
  for (const hair of c.hair.styles) {
    const body = hair.set === 'girl' ? 'girl' : 'boy', a = base(body);
    all.push(make(hair.icon, body, { ...a, hair: { ...a.hair, style: hair.id } }, [hair.mesh, c.faces.find(f => f.id === a.face).mesh]));
  }
  for (const item of c.items) {
    const body = item.set === 'girl' ? 'girl' : 'boy', a = base(body);
    // Keep the body and neutral underlayers visible around the isolated garment.
    const look = resolveLook(a, c);
    look.meshes = ['Body', 'Under_top', 'Under_shorts', ...item.meshes];
    look.colors = { ...look.colors, Underwear: '#E5E7EB' };
    // A tie needs its catalog-declared shirt as context.
    if (item.requires) {
      const required = c.items.find(i => i.slot === item.requires.slot && i.id === item.requires.items[0]);
      if (!required) throw new Error(`Missing prerequisite: ${item.id}`);
      look.meshes.push(...required.meshes);
      look.meshes = look.meshes.filter(m => m !== 'Under_top');
      for (const [material, rule] of Object.entries(required.tint)) look.colors[material] = tintColor(rule, { color: '#ECEEF1', accent: '#D0D4DB' });
    }
    if (item.slot === 'top' || item.slot === 'dress') look.meshes = look.meshes.filter(m => m !== 'Under_top');
    if (item.slot === 'bottom' || item.slot === 'dress') look.meshes = look.meshes.filter(m => m !== 'Under_shorts');
    const job = make(item.icon, body, a, item.meshes, item);
    for (const material of Object.keys(item.tint)) look.colors[material] = job.look.colors[material];
    all.push({ ...job, look });
  }
  for (const item of c.accessories.items.filter(item => item.point === 'head' && !item.retired)) {
    const swatch = item.colors[0];
    const job = make(item.icon, 'boy', base('boy'), [item.mesh]);
    job.look.meshes = ['Body', 'Under_top', 'Under_shorts', item.mesh];
    for (const [material, rule] of Object.entries(item.tint)) {
      job.look.colors[material] = tintColor(rule, swatch);
    }
    all.push(job);
  }
  if (new Set(all.map(j => j.icon)).size !== all.length) throw new Error('Duplicate catalog icon ids');
  return all;
}

let browser;
try {
  const icons = jobs(catalog());
  if (process.argv.includes('--plan')) {
    console.log(JSON.stringify(icons.map(({ icon, body, zoom, cy }) => ({ icon, body, zoom, cy })), null, 2));
  } else if (!process.argv.includes('--registry-only')) {
    const origin = 'http://avatar-icons.local';
    browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
    const page = await browser.newPage({ viewport: { width: 256, height: 256 }, deviceScaleFactor: 1, colorScheme: 'light' });
    await page.route('**/*', async route => {
      const url = route.request().url();
      if (url.startsWith(origin + '/')) {
        const pathname = new URL(url).pathname;
        const file = path.resolve(root, pathname.replace(/^\//, ''));
        const allowed = file === path.join(root, 'design/avatar-v3/preview.html')
          || file === path.join(assets, 'bite-avatar-boy.glb') || file === path.join(assets, 'bite-avatar-girl.glb');
        if (allowed) return route.fulfill({ path: file, contentType: file.endsWith('.html') ? 'text/html' : 'application/octet-stream' });
        return route.abort();
      }
      const match = url.match(/^https:\/\/cdn\.jsdelivr\.net\/npm\/three@[^/]+\/(.*)$/);
      const file = match && path.resolve(three, match[1]);
      if (file && file.startsWith(three + path.sep) && fs.existsSync(file)) return route.fulfill({ path: file, contentType: 'text/javascript' });
      return route.abort();
    });
    let pageError;
    page.on('pageerror', error => { pageError = error; });
    fs.mkdirSync(output, { recursive: true });
    for (const job of icons) {
      pageError = null;
      const qs = new URLSearchParams({ ramp: 'soft', src: `/apps/client/assets/avatar/bite-avatar-${job.body}.glb`,
        look: JSON.stringify(job.look), views: 'front', zoom: String(job.zoom), cy: String(job.cy) });
      await page.goto(`${origin}/design/avatar-v3/preview.html?${qs}`);
      await page.waitForFunction(() => window.__ready, null, { timeout: 60000 });
      if (pageError) throw pageError;
      await page.addStyleTag({ content: '#labels { display: none; }' });
      const file = path.join(temp, `${job.icon}.png`);
      await page.screenshot({ path: file });
      console.log(`Rendered ${job.icon}`);
    }
    // Lossless Pillow optimization keeps normal icons below the 40 KB target.
    execFileSync(path.join(root, '.venv/bin/python'), ['-c',
      'from PIL import Image; import pathlib,sys; [Image.open(p).save(p,optimize=True) for p in pathlib.Path(sys.argv[1]).glob("*.png")]', temp], { stdio: 'inherit' });
    for (const { icon } of icons) {
      const file = path.join(temp, `${icon}.png`);
      if (fs.statSync(file).size > 40 * 1024) throw new Error(`${icon} exceeds 40 KB`);
      fs.copyFileSync(file, path.join(output, `${icon}.png`));
    }
    const names = new Set(icons.map(j => `${j.icon}.png`));
    for (const name of fs.readdirSync(output)) if (name.endsWith('.png') && !names.has(name)) fs.unlinkSync(path.join(output, name));
  }
  if (!process.argv.includes('--plan')) {
    for (const { icon } of icons) {
      if (!fs.statSync(path.join(output, `${icon}.png`)).isFile()) {
        throw new Error(`Expected PNG for ${icon}`);
      }
    }
    fs.writeFileSync(path.join(root, 'apps/client/src/avatar/icons.generated.ts'),
      '// Generated by scripts/avatar/render_icons.mjs. Do not edit.\n/* eslint-disable @typescript-eslint/no-require-imports */\nexport const ITEM_ICONS: Record<string, number> = {\n'
        + icons.map(j => `  '${j.icon}': require('../../assets/avatar/icons/${j.icon}.png'),`).join('\n') + '\n};\n');
    console.log(`Registered ${icons.length} icons in icons.generated.ts`);
  }
} finally {
  await browser?.close();
  fs.rmSync(temp, { recursive: true, force: true });
}
