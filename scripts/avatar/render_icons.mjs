/** Render v3 catalog icons using the real GLBs. Keep existing face and hair PNGs.
 * Run from any directory: node scripts/avatar/render_icons.mjs
 * Inspect icon ids and camera framing without a browser: append --plan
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

const ICON_COLOR = {
  tee: 'terracotta',
  shirt: 'sky',
  hoodie: 'purple',
  stripe_knit: 'tomato',
  cardigan: 'lilac',
  tie: 'golden',
  blazer: 'golden',
  varsity: 'tomato',
  pleated_skirt: 'pink',
  ruffle_skirt: 'lilac',
  wide_pants: 'denim',
  straight_pants: 'sand',
  cargo_pants: 'sand',
  shorts: 'denim',
  starry_dress: 'purple',
  tights: 'black',
  leg_warmers: 'pink',
  tights_warmers: 'black',
  sneakers: 'purple',
  high_tops: 'purple',
  boots: 'brown',
  loafers: 'brown',
  sorcerer_coat: 'navy',
  curse_robe: 'white',
  vessel_jacket: 'navy',
  black_coat: 'black',
  white_knight_dress: 'white',
  knight_socks: 'white',
  knight_boots: 'white',
  swordsman_boots: 'black',
  blindfold: 'black',
  black_sword: 'black',
  rapier: 'silver',
  nthu_puffer: 'purple',
  chef_apron: 'paprika',
  bubble_tea_beanie: 'milk_tea',
};
const ITEM_FRAME = { yaw: 0.65, padding: 0.10 };
const SIZE = 256;
const root = fileURLToPath(new URL('../../', import.meta.url));
const require = createRequire(new URL('../../apps/client/package.json', import.meta.url));
const three = path.join(root, 'apps/client/node_modules/three');
const assets = path.join(root, 'apps/client/assets/avatar');
const output = path.join(assets, 'icons');
const contactSheet = path.join(root, '.cache/avatar-icons-item-only/contact-sheet.png');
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
  const makeHead = (icon, body, appearance, meshes) => {
    return { icon, body, look: resolveLook(appearance, c), ...frame(meshes.flatMap(m => {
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
    all.push(makeHead(face.icon, body, { ...a, face: face.id }, [face.mesh, c.hair.styles.find(h => h.id === a.hair.style).mesh]));
  }
  for (const hair of c.hair.styles) {
    const body = hair.set === 'girl' ? 'girl' : 'boy', a = base(body);
    all.push(makeHead(hair.icon, body, { ...a, hair: { ...a.hair, style: hair.id } }, [hair.mesh, c.faces.find(f => f.id === a.face).mesh]));
  }
  for (const item of [...c.items, ...c.accessories.items]) {
    const body = item.set === 'girl' || item.id === 'rapier' ? 'girl' : 'boy';
    const meshes = item.meshes ?? [item.mesh];
    if (!meshes.length || meshes.some(mesh => !bodyBounds[body].has(mesh))) {
      throw new Error(`Cannot find all meshes for ${item.icon} in the ${body} GLB: ${meshes.join(', ')}`);
    }
    const swatch = item.colors.find(color => color.id === ICON_COLOR[item.id]);
    if (!swatch) throw new Error(`Choose a catalog swatch in ICON_COLOR for ${item.id}`);
    const colors = Object.fromEntries(Object.entries(item.tint).map(([material, rule]) => [material, tintColor(rule, swatch)]));
    all.push({ icon: item.icon, body, meshes, swatch: swatch.id, colors, ...ITEM_FRAME });
  }
  for (const { icon } of all) if (!/^(face|hair|item)_[a-z0-9_]+$/.test(icon)) throw new Error(`Invalid icon id: ${icon}`);
  if (new Set(all.map(j => j.icon)).size !== all.length) throw new Error('Duplicate catalog icon ids');
  return all;
}

// The outfit preview always shows Body. Use a separate scene for isolated items.
const itemPage = `<!doctype html><meta charset="utf-8">
<style>body { margin: 0; } canvas { display: block; }</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.187.0/build/three.module.js"}}</script>
<body>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/loaders/GLTFLoader.js';

const { body, meshes, colors, yaw, padding } = JSON.parse(new URLSearchParams(location.search).get('job'));
const gltf = await new GLTFLoader().loadAsync('/apps/client/assets/avatar/bite-avatar-' + body + '.glb');
const model = gltf.scene;
const shown = new Set();
for (const name of meshes) {
  const part = model.getObjectByName(name);
  if (!part) throw new Error('Missing item mesh: ' + name);
  part.traverse(node => { if (node.isMesh) shown.add(node); });
}
const ramp = new THREE.DataTexture(new Uint8Array([105, 165, 218, 255]), 4, 1, THREE.RedFormat);
ramp.minFilter = ramp.magFilter = THREE.LinearFilter;
ramp.needsUpdate = true;
model.traverse(node => {
  if (!node.isMesh) return;
  node.visible = shown.has(node);
  if (!node.visible) return;
  const { name, color, map, transparent, alphaTest, side } = node.material;
  node.material = new THREE.MeshToonMaterial({ color: colors[name] ?? color, map, transparent, alphaTest, side, gradientMap: ramp });
  node.frustumCulled = false;
});
const idle = gltf.animations.find(clip => clip.name === 'Idle');
if (idle) {
  const mixer = new THREE.AnimationMixer(model);
  mixer.clipAction(idle).play();
  mixer.setTime(0);
}
model.rotation.y = yaw;
const scene = new THREE.Scene();
const key = new THREE.DirectionalLight(0xffffff, 1.6);
key.position.set(1.2, 2.5, 3);
scene.add(model, new THREE.AmbientLight(0xffffff, 1.1), key);
scene.updateMatrixWorld(true);

// Fit the posed vertices in the view plane with equal margins on the longest side.
// https://threejs.org/docs/pages/Box3.html#expandByObject
const box = new THREE.Box3();
for (const mesh of shown) box.expandByObject(mesh, true);
const { x, y } = box.getCenter(new THREE.Vector3());
const size = box.getSize(new THREE.Vector3());
const half = Math.max(size.x, size.y) / (2 * (1 - 2 * padding));
if (!Number.isFinite(half) || half <= 0) throw new Error('Empty item bounds: ' + meshes.join(', '));
const camera = new THREE.OrthographicCamera(-half, half, half, -half, 0.1, size.z + 2);
camera.position.set(x, y, box.max.z + 1);
const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true });
renderer.setClearColor(0x000000, 0);
renderer.setSize(${SIZE}, ${SIZE});
document.body.append(renderer.domElement);
renderer.render(scene, camera);
window.__ready = true;
</script>`;

function optimizeIcons() {
  execFileSync(path.join(root, '.venv/bin/python'), ['-c', `
from PIL import Image, ImageDraw
import pathlib, sys

directory, sheet_path = map(pathlib.Path, sys.argv[1:])
files = sorted(directory.glob('*.png'))
items = [file for file in files if file.name.startswith('item_')]
limit = 40 * 1024
for file in files:
    with Image.open(file) as source:
        icon = source.copy()
    if icon.size != (${SIZE}, ${SIZE}):
        raise SystemExit(f'{file.name} must be ${SIZE} × ${SIZE} pixels')
    icon.save(file, optimize=True)
    if file.stat().st_size > limit and file in items:
        icon = icon.convert('RGBA').quantize(colors=256)
        icon.save(file, optimize=True)
    if file.stat().st_size > limit:
        raise SystemExit(f'{file.name} exceeds 40 KB')
    if file in items:
        bounds = icon.convert('RGBA').getchannel('A').getbbox()
        if not bounds or min(bounds[0], bounds[1], icon.width - bounds[2], icon.height - bounds[3]) <= 0:
            raise SystemExit(f'{file.name} is empty, cropped or opaque')

sheet = Image.new('RGB', (4 * 144, ((len(items) + 3) // 4) * 88), '#F5F2F7')
draw = ImageDraw.Draw(sheet)
for i, file in enumerate(items):
    x, y = (i % 4) * 144 + 8, (i // 4) * 88 + 4
    with Image.open(file) as source:
        icon = source.convert('RGBA').resize((64, 64), Image.Resampling.LANCZOS)
    for dx, background in ((0, '#FFFFFF'), (64, '#231B3D')):
        tile = Image.new('RGBA', icon.size, background)
        tile.alpha_composite(icon)
        sheet.paste(tile, (x + dx, y))
    draw.text((x, y + 67), file.stem.removeprefix('item_').replace('_', ' '), fill='#241D2D')
sheet_path.parent.mkdir(parents=True, exist_ok=True)
sheet.save(sheet_path)
`, temp, contactSheet], { stdio: 'inherit' });
}

let browser;
try {
  const icons = jobs(catalog());
  if (process.argv.includes('--plan')) {
    console.log(JSON.stringify(icons.map(({ look, ...job }) => job), null, 2));
  } else {
    const { chromium } = require('playwright');
    const origin = 'http://avatar-icons.local';
    browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
    const page = await browser.newPage({ viewport: { width: SIZE, height: SIZE }, deviceScaleFactor: 1, colorScheme: 'light' });
    await page.route('**/*', async route => {
      const url = route.request().url();
      if (url.startsWith(origin + '/')) {
        const pathname = new URL(url).pathname;
        if (pathname === '/item.html') return route.fulfill({ body: itemPage, contentType: 'text/html' });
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
    const render = icons.filter(job => job.meshes || !fs.existsSync(path.join(output, `${job.icon}.png`)));
    for (const job of render) {
      pageError = null;
      const isItem = Boolean(job.meshes);
      const qs = new URLSearchParams(isItem ? { job: JSON.stringify(job) } : {
        ramp: 'soft', src: `/apps/client/assets/avatar/bite-avatar-${job.body}.glb`,
        look: JSON.stringify(job.look), views: 'front', zoom: String(job.zoom), cy: String(job.cy),
      });
      const preview = isItem ? 'item.html' : 'design/avatar-v3/preview.html';
      await page.goto(`${origin}/${preview}?${qs}`);
      await page.waitForFunction(() => window.__ready, null, { timeout: 60000 });
      if (pageError) throw pageError;
      if (!isItem) await page.addStyleTag({ content: '#labels { display: none; }' });
      await page.screenshot({ path: path.join(temp, `${job.icon}.png`), omitBackground: isItem });
      console.log(`Rendered ${job.icon}`);
    }
    optimizeIcons();
    fs.mkdirSync(output, { recursive: true });
    for (const { icon } of render) {
      fs.copyFileSync(path.join(temp, `${icon}.png`), path.join(output, `${icon}.png`));
    }
    fs.writeFileSync(path.join(root, 'apps/client/src/avatar/icons.generated.ts'),
      '// Generated by scripts/avatar/render_icons.mjs. Do not edit.\n/* eslint-disable @typescript-eslint/no-require-imports */\nexport const ITEM_ICONS: Record<string, number> = {\n'
        + icons.map(j => `  '${j.icon}': require('../../assets/avatar/icons/${j.icon}.png'),`).join('\n') + '\n};\n');
    console.log(`Wrote ${render.length} PNGs, icons.generated.ts and ${contactSheet}`);
  }
} finally {
  await browser?.close();
  fs.rmSync(temp, { recursive: true, force: true });
}
