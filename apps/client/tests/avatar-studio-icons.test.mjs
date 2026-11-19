import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { pythonBin } from './python-bin.mjs';

const root = fileURLToPath(new URL('../../..', import.meta.url));
test('every published v3 icon has a registered 256px PNG within 40 KB', () => {
  const dir = mkdtempSync(path.join(os.tmpdir(), 'avatar-icon-coverage-'));
  try {
    const file = path.join(dir, 'catalog.json');
    execFileSync(pythonBin(root), ['-c',
      'import sys,json; sys.path.insert(0,sys.argv[1]); from app.modules.club.avatar_catalog import CATALOG; open(sys.argv[2],"w").write(json.dumps(CATALOG))',
      path.join(root, 'backend'), file], { stdio: 'inherit' });
    const c = JSON.parse(readFileSync(file, 'utf8'));
    const options = [...c.faces, ...c.hair.styles, ...c.items, ...c.accessories.items];
    const module = readFileSync(path.join(root, 'apps/client/src/avatar/icons.generated.ts'), 'utf8');
    const registered = new Set([...module.matchAll(/'(\w+)': require\('/g)].map(m => m[1]));
    const expected = new Set(options.map(i => registered.has(i.icon) ? i.icon : i.fallback_icon ?? i.icon));
    for (const id of expected) {
      assert.ok(registered.has(id), `Missing icon registration: ${id}`);
      const png = readFileSync(path.join(root, 'apps/client/assets/avatar/icons', id + '.png'));
      assert.equal(png.subarray(0, 8).toString('hex'), '89504e470d0a1a0a');
      assert.equal(png.readUInt32BE(16), 256); assert.equal(png.readUInt32BE(20), 256);
      assert.ok(png.length <= 40 * 1024, id + ' exceeds 40 KB');
    }
  } finally { rmSync(dir, { recursive: true, force: true }); }
});
