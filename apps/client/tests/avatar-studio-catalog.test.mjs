import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { normalizeAppearance } from '../src/api/character.ts';
import { randomLook, wear, wearAccessory, studioCategories } from '../src/avatar/studio/catalog.ts';

const swatch = { id: 'future-color', label: 'Future color', color: '#123456' };
const item = (id, slot) => ({ id, slot, label: id, collection: 'basic', meshes: [id], tint: {}, requires: null, icon: id, colors: [swatch], description: '' });
const catalog = () => ({
  slots: [{ id: 'top', label: 'Catalog tops' }, { id: 'shoes', label: 'Catalog footwear' }],
  body_types: [], body: { height_cm: { min: 145, max: 200, default: 170 }, sliders: [] },
  skins: [], faces: [], hair: { styles: [], colors: [] }, eyes: { colors: [] },
  items: [], accessories: { points: [], items: [] }, poses: [],
});

test('tabs use catalog slot order and labels, without inventing unavailable slots', () => {
  const tabs = studioCategories(catalog());
  assert.deepEqual(tabs.filter(t => !['body', 'face', 'accessories', 'outfits'].includes(t.id)), [
    { id: 'top', label: 'Catalog tops' }, { id: 'shoes', label: 'Catalog footwear' },
  ]);
});

test('random look tolerates empty categories and missing optional outerwear', () => {
  const appearance = normalizeAppearance(null); const c = catalog();
  assert.deepEqual(randomLook(c, appearance), appearance);
  c.items = [item('future-shirt', 'top'), item('future-bottom', 'bottom'), item('future-shoe', 'shoes')];
  const next = randomLook(c, appearance);
  assert.equal(next.clothing.top.item, 'future-shirt');
  assert.equal(next.clothing.shoes.item, 'future-shoe');
  assert.equal(next.clothing.outer, null);
  assert.equal(next.hair.style, appearance.hair.style);
});

test('random look never combines a dress with top/bottom in a partial catalog', () => {
  const appearance = normalizeAppearance(null); const c = catalog();
  c.items = [item('future-dress', 'dress')];
  const next = randomLook(c, appearance);
  assert.deepEqual(next.clothing.top, null);
  assert.deepEqual(next.clothing.bottom, null);
  assert.equal(next.clothing.dress.item, 'future-dress');
});

test('changing from a dress needs a complete catalog-derived top/bottom pair', () => {
  const c = catalog(); const dress = { ...normalizeAppearance(null).clothing, top: null, bottom: null, dress: { item: 'future-dress', color: swatch.id } };
  const top = item('future-top', 'top');
  assert.deepEqual(wear(c, dress, top), dress);
  c.items = [top, item('future-pants', 'bottom')];
  const result = wear(c, dress, top);
  assert.equal(result.dress, null);
  assert.equal(result.top.item, 'future-top');
  assert.equal(result.bottom.item, 'future-pants');
});

test('accessories replace the same attachment at capacity and reject an extra attachment', () => {
  const worn = ['a', 'b', 'c', 'd'].map(point => ({ item: point, point, color: swatch.id }));
  const replacement = { ...item('future-accessory'), point: 'a' };
  assert.equal(wearAccessory(worn, replacement).find(w => w.point === 'a').item, 'future-accessory');
  assert.deepEqual(wearAccessory(worn, { ...replacement, point: 'e' }), worn);
});

test('dress clears the neck as well as both separates', () => {
  const c = catalog(); const dress = item('future-dress', 'dress'); c.items = [dress];
  const clothing = { ...normalizeAppearance(null).clothing, neck: { item: 'future-tie', color: swatch.id } };
  assert.equal(wear(c, clothing, dress).neck, null);
});

test('ties switch to the first required top and replacing that top clears the tie', () => {
  const c = catalog(); const shirt = item('future-shirt', 'top'); const tee = item('future-tee', 'top');
  const tie = { ...item('future-tie', 'neck'), requires: { slot: 'top', items: [shirt.id] } };
  c.items = [shirt, tee, tie];
  const tied = wear(c, normalizeAppearance(null).clothing, tie);
  assert.equal(tied.top.item, shirt.id);
  assert.equal(tied.neck.item, tie.id);
  assert.equal(wear(c, tied, tee).neck, null);
  assert.equal(wear(c, tied, shirt).neck.item, tie.id);
});

test('unavailable items, colours and tie prerequisites leave the look unchanged', () => {
  const c = catalog(); const clothing = normalizeAppearance(null).clothing;
  const tie = { ...item('future-tie', 'neck'), requires: { slot: 'top', items: ['missing-shirt'] } };
  c.items = [tie];
  assert.deepEqual(wear(c, clothing, tie), clothing);
  assert.deepEqual(wear(c, clothing, item('missing', 'top')), clothing);
  c.items = [item('future-tee', 'top')];
  assert.deepEqual(wear(c, clothing, c.items[0], 'not-a-color'), clothing);
});

test('random looks obey the real v3 catalog and keep body type, height, pose and revision', async () => {
  const c = realCatalog();
  for (const bodyType of c.body_types) {
    const draft = { ...normalizeAppearance(null), ...bodyType.default, body: { ...normalizeAppearance(null).body, ...bodyType.default.body }, pose: 'Wave', revision: 8 };
    for (let i = 0; i < 500; i++) {
      const next = randomLook(c, draft);
      assert.equal(next.body_type, draft.body_type);
      assert.deepEqual(next.body, draft.body);
      assert.equal(next.pose, draft.pose); assert.equal(next.revision, draft.revision);
      assert.deepEqual(Object.keys(next.eyes), ['color']);
      if (next.clothing.dress) for (const slot of ['top', 'bottom', 'neck']) assert.equal(next.clothing[slot], null);
      else assert.ok(next.clothing.top && next.clothing.bottom);
      assert.ok(next.clothing.shoes);
      for (const slot of c.slots) {
        const worn = next.clothing[slot.id]; if (!worn) continue;
        const item = c.items.find(i => i.id === worn.item && i.slot === slot.id);
        assert.ok(item); assert.ok(item.colors.some(s => s.id === worn.color));
        if (item.requires) assert.ok(item.requires.items.includes(next.clothing[item.requires.slot]?.item));
      }
    }
  }
});

function pythonBin(root) {
  if (process.env.BITE_TEST_PYTHON && existsSync(process.env.BITE_TEST_PYTHON)) {
    return process.env.BITE_TEST_PYTHON;
  }
  const candidates = process.platform === 'win32'
    ? [path.join(root, 'backend/.venv/Scripts/python.exe'), path.join(root, '.venv/Scripts/python.exe')]
    : [path.join(root, 'backend/.venv/bin/python'), path.join(root, '.venv/bin/python')];
  return candidates.find(c => existsSync(c)) ?? (process.platform === 'win32' ? 'python' : 'python3');
}

function realCatalog() {
  const root = fileURLToPath(new URL('../../..', import.meta.url));
  const dir = mkdtempSync(path.join(tmpdir(), 'avatar-studio-catalog-'));
  const file = path.join(dir, 'catalog.json');
  try {
    execFileSync(pythonBin(root), ['-c',
      'import sys,json; sys.path.insert(0,sys.argv[1]); from app.modules.club.avatar_catalog import CATALOG; open(sys.argv[2],"w").write(json.dumps(CATALOG))',
      path.join(root, 'backend'), file], { stdio: 'inherit' });
    return JSON.parse(readFileSync(file, 'utf8'));
  } finally { rmSync(dir, { recursive: true, force: true }); }
}

test('body switching applies only untouched defaults and preserves owner height/pose/revision', async () => {
  const { selectBodyType } = await import('../src/avatar/studio/catalog.ts');
  const c = realCatalog(); const a = { ...normalizeAppearance(null), pose: 'Wave', revision: 7 };
  const girl = selectBodyType(c, a, 'female');
  const expected = c.body_types.find(t => t.id === 'female').default;
  assert.equal(girl.face, expected.face); assert.deepEqual(girl.clothing, expected.clothing);
  assert.equal(girl.body.height_cm, a.body.height_cm); assert.equal(girl.pose, a.pose); assert.equal(girl.revision, a.revision);
  assert.deepEqual(selectBodyType(c, girl, 'male'), a);
  for (const custom of [{ ...a, skin: 'tone_6' }, { ...a, body: { ...a.body, width: 80 } },
    { ...a, hair: { ...a.hair, color: 'white' } }]) {
    assert.deepEqual(selectBodyType(c, custom, 'female'), { ...custom, body_type: 'female' });
  }
  assert.deepEqual(selectBodyType(c, a, 'missing'), a);
});

test('style sets put the current body first without restricting either body', async () => {
  const { styleGroups } = await import('../src/avatar/studio/catalog.ts');
  const c = realCatalog();
  for (const type of ['male', 'female']) for (const items of [c.faces, c.hair.styles]) {
    const groups = styleGroups(items, type);
    assert.equal(groups[0].label, type === 'male' ? 'Boy styles' : 'Girl styles');
    assert.deepEqual(groups.flatMap(g => g.items).map(i => i.id).sort(), items.map(i => i.id).sort());
  }
});

test('None restores separates after a dress, clears optional layers and never removes shoes', async () => {
  const { removeWear } = await import('../src/avatar/studio/catalog.ts');
  const c = realCatalog(); const a = normalizeAppearance(null);
  const dressed = wear(c, a.clothing, c.items.find(i => i.slot === 'dress'));
  const bare = removeWear(c, dressed, 'dress');
  assert.equal(bare.dress, null); assert.ok(bare.top && bare.bottom && bare.shoes);
  assert.deepEqual(removeWear(c, bare, 'shoes'), bare);
  assert.deepEqual(removeWear(c, bare, 'top'), bare);
  assert.equal(removeWear(c, { ...bare, outer: { item: 'blazer', color: 'black' } }, 'outer').outer, null);
});
