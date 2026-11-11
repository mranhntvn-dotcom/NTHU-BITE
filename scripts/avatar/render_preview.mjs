// Headless turnaround render of the exported GLBs through design/avatar-v3/preview.html (Playwright from apps/client).
// usage: node scripts/avatar/render_preview.mjs out.png boy|girl LOOK_JSON [views=front,34,side,back] [zoom=1] [cy=0.97] [width=1600] [height=900]
// LOOK_JSON: {"meshes":["Hair_short","Face_bright",...],"colors":{"Material":"#hex"},"pose":"Idle"}
// usage: node render.mjs out.png body look-json [views] [zoom] [cy]
import { createRequire } from 'module';
const require = createRequire(new URL('../../apps/client/package.json', import.meta.url));
const { chromium } = require('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const THREE = ROOT + '/apps/client/node_modules/three';
const srv = http.createServer((q, r) => {
  const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!fs.existsSync(p)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' });
  fs.createReadStream(p).pipe(r);
}).listen(0);
const port = srv.address().port;
const [out, body, look, views = 'front,34,side,back', zoom = '1', cy = '0.97', w = '1600', h = '900'] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const pg = await b.newPage({ viewport: { width: +w, height: +h } });
await pg.route(/cdn\.jsdelivr\.net\/npm\/three@[^/]+\/(.*)/, async (route) => {
  const m = route.request().url().match(/three@[^/]+\/(.*)/)[1];
  route.fulfill({ path: path.join(THREE, m), contentType: 'text/javascript' });
});
pg.on('console', m => { if (m.type() === 'error') console.error('page:', m.text()); });
pg.on('pageerror', e => console.error('pageerror', e.message));
const url = `http://localhost:${port}/design/avatar-v3/preview.html?ramp=soft&src=${encodeURIComponent('/apps/client/assets/avatar/bite-avatar-' + body + '.glb')}&look=${encodeURIComponent(look)}&views=${views}&zoom=${zoom}&cy=${cy}`;
await pg.goto(url);
await pg.waitForFunction(() => window.__ready, null, { timeout: 60000 });
await pg.screenshot({ path: out });
await b.close(); srv.close();
