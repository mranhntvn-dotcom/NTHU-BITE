import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { pythonBin } from './python-bin.mjs';
import { normalizeAppearance } from '../src/api/character.ts';
import { resolveLook } from '../src/avatar/resolveLook.ts';
import { randomLook, wear, wearAccessory, studioCategories, forBody, applyPreset } from '../src/avatar/studio/catalog.ts';

const swatch = { id: 'future-color', label: 'Future color', color: '#123456' };
const item = (id, slot) => ({ id, slot, label: id, collection: 'basic', set: 'both', meshes: [id], tint: {}, requires: null, icon: id, colors: [swatch], description: '' });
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

test('clothing edits retain a custom accent until a different color is chosen', () => {
  const c = catalog();
  const shirt = { ...item('future-shirt', 'top'), tint: { Top: 'color', TopAccent: 'accent' } };
  c.items = [shirt];
  const clothing = wear(c, normalizeAppearance(null).clothing, shirt, '#123abc', 'male', '#def123');
  assert.deepEqual(clothing.top, { item: shirt.id, color: '#123ABC', accent: '#DEF123' });
  assert.deepEqual(wear(c, clothing, shirt), clothing);
  assert.deepEqual(wear(c, clothing, shirt, '#123ABC').top, { item: shirt.id, color: '#123ABC' });
  assert.deepEqual(wear(c, clothing, shirt, swatch.id).top, { item: shirt.id, color: swatch.id });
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
      assert.ok(c.eyes.colors.some(s => s.id === next.eyes.color));
      assert.ok(c.hair.colors.some(s => s.id === next.hair.color));
      assert.equal(c.faces.find(f => f.id === next.face).set, bodyType.asset);
      assert.ok([bodyType.asset, 'both'].includes(c.hair.styles.find(h => h.id === next.hair.style).set));
      if (next.clothing.dress) for (const slot of ['top', 'bottom', 'neck']) assert.equal(next.clothing[slot], null);
      else assert.ok(next.clothing.top && next.clothing.bottom);
      assert.ok(next.clothing.shoes);
      for (const slot of c.slots) {
        const worn = next.clothing[slot.id]; if (!worn) continue;
        const item = c.items.find(i => i.id === worn.item && i.slot === slot.id);
        assert.ok(item); assert.ok(item.colors.some(s => s.id === worn.color));
        assert.ok([bodyType.asset, 'both'].includes(item.set), worn.item);
        if (item.requires) assert.ok(item.requires.items.includes(next.clothing[item.requires.slot]?.item));
      }
    }
  }
});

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
  const custom = { ...girl, skin: 'tone_6', body: { ...girl.body, width: 80 },
    hair: { style: 'long', color: 'white' },
    clothing: { ...girl.clothing, bottom: { item: 'ruffle_skirt', color: 'black' },
      shoes: { item: 'boots', color: 'black' } } };
  const boy = selectBodyType(c, custom, 'male');
  assert.equal(boy.skin, 'tone_6');
  assert.equal(boy.body.width, 80);
  assert.equal(boy.face, 'bright');
  assert.deepEqual(boy.hair, { style: 'long', color: 'white' });
  assert.equal(boy.clothing.bottom.item, 'wide_pants');
  assert.deepEqual(boy.clothing.shoes, custom.clothing.shoes);
  assert.deepEqual(selectBodyType(c, a, 'missing'), a);
});

test('the current body lists matching and shared styles only', () => {
  const c = realCatalog();
  assert.deepEqual(forBody(c.hair.styles, 'female').map(h => h.id),
    ['bob', 'long', 'twintails', 'bun', 'flash_knight']);
  const boyBottoms = forBody(c.items, 'male').filter(i => i.slot === 'bottom').map(i => i.id);
  assert.deepEqual(boyBottoms, ['wide_pants', 'straight_pants', 'cargo_pants', 'shorts']);
});

test('special presets apply their full look and preserve draft metadata', () => {
  const c = realCatalog();
  const draft = { ...normalizeAppearance(null), pose: 'Wave', revision: 9 };
  assert.equal(forBody(c.presets, 'male').length, 4);
  assert.equal(forBody(c.presets, 'female').length, 1);
  const blindfold = c.presets.find(p => p.id === 'blindfold_sorcerer');
  const next = applyPreset(draft, blindfold);
  assert.deepEqual(next.hair, { style: 'sorcerer', color: 'white' });
  assert.deepEqual(next.clothing.bottom, { item: 'straight_pants', color: 'black' });
  assert.deepEqual(next.accessories, [{ item: 'blindfold', point: 'face', color: 'black' }]);
  assert.equal(next.body, draft.body);
  assert.equal(next.face, 'sorcerer');
  assert.equal(next.eyes.color, '#4FB3F2');
  assert.equal(next.skin, 'tone_1');
  assert.equal(next.pose, draft.pose);
  assert.equal(next.revision, draft.revision);
  assert.deepEqual(applyPreset(next, c.presets.find(p => p.id === 'lightning_knight')), next);
  const blindfoldLook = resolveLook(next, c);
  assert.equal(blindfoldLook.meshColors.Acc_blindfold.DetailDark, '#1B1B22');
  assert.equal(blindfoldLook.meshColors.Outer_sorcerer.SpecialCoat, '#1E2340');
  assert.equal(blindfoldLook.colors.Bottom, '#1B1B22');
  assert.equal(blindfoldLook.colors.ShoesAccent, '#1B1B22');
  const curse = applyPreset(next, c.presets.find(p => p.id === 'curse_king'));
  const curseTints = resolveLook(curse, c).meshColors.Dress_curse_robe;
  assert.equal(curseTints.SpecialRobe, '#F2EEE6');
  assert.equal(curseTints.SpecialTrim, '#D9CFBE');
  const rookie = applyPreset(next, c.presets.find(p => p.id === 'rookie_sorcerer'));
  assert.equal(rookie.clothing.top.item, 'tee');
  assert.deepEqual(rookie.accessories, []);
  const rookieLook = resolveLook(rookie, c);
  assert.equal(rookieLook.colors.Shoes, '#A63D4D');
  assert.equal(rookieLook.colors.ShoesAccent, '#FFFFFF');
  assert.equal(rookieLook.colors.Bottom, '#1E2340');
  assert.equal(rookieLook.meshColors.Outer_vessel.SpecialCoat, '#1E2340');
  assert.equal(rookieLook.meshColors.Hair_vessel.SpecialSash, '#3D303B');
  const swordsman = applyPreset(draft, c.presets.find(p => p.id === 'black_swordsman'));
  const swordLook = resolveLook(swordsman, c);
  assert.equal(swordLook.meshColors.Outer_black_coat.SpecialCoat, '#15151A');
  assert.equal(swordLook.meshColors.Outer_black_coat.SpecialTrim, '#9EA3AD');
  assert.equal(swordLook.meshColors.Outer_black_coat.SpecialMetal, '#7C818C');
  assert.equal(swordLook.meshColors.Shoes_swordsman_boots.SpecialMetal, '#7C818C');
  assert.equal(swordLook.colors.Hair, '#1B1B22');
  assert.equal(swordLook.meshColors.Acc_black_sword.SpecialMetal, '#7C818C');
  assert.notEqual(swordLook.meshColors.Acc_black_sword.SpecialCoat,
    swordLook.meshColors.Outer_black_coat.SpecialCoat);
});

test('standard cargo swatches pair each trouser color with a darker pocket accent', () => {
  const c = realCatalog();
  const cargo = c.items.find(item => item.id === 'cargo_pants');
  const draft = normalizeAppearance(null);
  for (const { id, color, accent } of cargo.colors) {
    const clothing = { ...draft.clothing, bottom: { item: cargo.id, color: id } };
    const look = resolveLook({ ...draft, clothing }, c);
    assert.equal(look.colors.Bottom, color);
    assert.equal(look.colors.BottomAccent, accent);
    for (const i of [1, 3, 5]) {
      const base = Number.parseInt(color.slice(i, i + 2), 16);
      const pocket = Number.parseInt(accent.slice(i, i + 2), 16);
      assert.ok(pocket < base && pocket >= base * 0.8, id);
    }
  }
});

test('Lightning Knight equips the complete face, hair and outfit on the girl rig', () => {
  const c = realCatalog();
  const draft = { ...normalizeAppearance(null), body_type: 'female' };
  const knight = c.presets.find(p => p.id === 'lightning_knight');
  const appearance = applyPreset(draft, knight);
  const look = resolveLook(appearance, c);
  assert.equal(appearance.skin, 'tone_1');
  assert.equal(look.colors.Hair, '#F0A868');
  assert.equal(look.colors.Iris, '#C27A2C');
  assert.deepEqual(new Set(look.meshes), new Set([
    'Body', 'Face_flash_knight', 'Hair_flash_knight', 'Dress_white_knight',
    'Legs_knight_socks', 'Shoes_knight_boots', 'Acc_rapier',
  ]));
  assert.equal(look.meshColors.Acc_rapier.SpecialTrim, look.meshColors.Dress_white_knight.SpecialTrim);
  assert.equal(look.meshColors.Hair_flash_knight.HairTie, look.colors.Hair);
});

test('None restores separates after a dress, clears optional layers and never removes shoes', async () => {
  const { removeWear } = await import('../src/avatar/studio/catalog.ts');
  const c = realCatalog(); const a = normalizeAppearance(null);
  const dressed = wear(c, a.clothing, c.items.find(i => i.slot === 'dress'), undefined, 'female');
  const bare = removeWear(c, dressed, 'dress', 'female');
  assert.equal(bare.dress, null); assert.ok(bare.top && bare.bottom && bare.shoes);
  assert.deepEqual(removeWear(c, bare, 'shoes'), bare);
  assert.deepEqual(removeWear(c, bare, 'top'), bare);
  assert.equal(removeWear(c, { ...bare, outer: { item: 'blazer', color: 'black' } }, 'outer').outer, null);
});
