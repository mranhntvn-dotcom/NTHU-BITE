import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { normalizeAppearance } from '../src/api/character.ts';
import { resolveLook, tintColor, visibleMeshes, DEFAULT_LOOK } from '../src/avatar/resolveLook.ts';

const manifest = JSON.parse(readFileSync(new URL('../assets/avatar/bite-avatar-v3.json', import.meta.url), 'utf8'));
const W = { id: 'white', label: 'White', color: '#FFFFFF' };
const B = { id: 'black', label: 'Black', color: '#25242A' };
const item = (id, slot, meshes, tint, extra = {}) => ({ id, slot, label: id, collection: 'basic', meshes, tint, colors: [W, B], icon: id, description: id, requires: null, ...extra });
/** A small v3 catalog in the contract shape (docs/features/SHARED-AVATAR-V3.md). */
const catalog = {
  model_id: 'bite_avatar_v3', version: 3,
  body_types: [], body: { height_cm: { min: 145, max: 200, default: 170 }, sliders: [] },
  skins: [{ id: 'tone_3', label: 'Tone', color: '#CA946E' }],
  faces: [{ id: 'bright', label: 'Bright', icon: 'face_bright', mesh: 'Face_bright', set: 'boy' }],
  eyes: { colors: [{ id: 'violet', label: 'Violet', color: '#7D63B8' }] },
  hair: { styles: [{ id: 'short', label: 'Short', mesh: 'Hair_short', icon: 'hair_short', set: 'boy' }], colors: [{ id: 'black', label: 'Black', color: '#242126' }] },
  slots: [], accessories: { points: [], items: [] }, poses: ['Idle'],
  items: [
    item('shirt', 'top', ['Top_shirt'], { Top: 'color', TopAccent: 'accent', Button: '#F2EFE8' }),
    item('tie', 'neck', ['Neck_tie'], { Tie: 'color' }, { requires: { slot: 'top', items: ['shirt'] } }),
    item('tee', 'top', ['Top_tee'], { Top: 'color', TopAccent: 'accent' }),
    item('wide_pants', 'bottom', ['Bottom_wide'], { Bottom: 'color' }),
    item('starry_dress', 'dress', ['Dress_starry'], { Dress: 'color', DressBow: 'accent' }),
    item('tights_warmers', 'legwear', ['Legs_tights', 'Legs_warmers'], { Legwear: 'color', Legwear2: 'accent' }),
    item('hoodie', 'top', ['Top_hoodie'], { Top: 'color', Print: 'print' }),
    item('sneakers', 'shoes', ['Shoes_sneakers'], { Shoes: 'color' }),
  ],
};
const look = clothing => normalizeAppearance({ model_id: 'bite_avatar_v3', body_type: 'male', body: { height_cm: null, height: 45, width: 50, head: 50, proportions: 50 },
  skin: 'tone_3', face: 'bright', hair: { style: 'short', color: 'black' }, eyes: { color: 'violet' },
  clothing: { top: null, neck: null, outer: null, bottom: null, dress: null, legwear: null, shoes: { item: 'sneakers', color: 'white' }, ...clothing },
  accessories: [], pose: 'Idle', revision: 1 });

test('worn items show their meshes and tint their materials', () => {
  const l = resolveLook(look({ top: { item: 'shirt', color: 'black' }, neck: { item: 'tie', color: 'white' }, bottom: { item: 'wide_pants', color: 'black' },
    legwear: { item: 'tights_warmers', color: 'black' } }), catalog);
  for (const mesh of ['Body', 'Face_bright', 'Hair_short', 'Top_shirt', 'Neck_tie', 'Bottom_wide', 'Legs_tights', 'Legs_warmers', 'Shoes_sneakers']) assert.ok(l.meshes.includes(mesh), mesh);
  assert.ok(!l.meshes.includes('Under_top') && !l.meshes.includes('Under_shorts'));
  assert.equal(l.colors.Top, '#25242A');
  assert.equal(l.colors.Button, '#F2EFE8');
  assert.equal(l.colors.Iris, '#7D63B8');
  assert.equal(l.colors.Skin, '#CA946E');
  assert.equal(l.colors.Legwear2, tintColor('accent', B));
});

test('a dress hides top, bottom and tie and the underwear rules follow the slots', () => {
  const l = resolveLook(look({ top: { item: 'shirt', color: 'white' }, neck: { item: 'tie', color: 'white' }, dress: { item: 'starry_dress', color: 'black' } }), catalog);
  assert.ok(l.meshes.includes('Dress_starry'));
  for (const hidden of ['Top_shirt', 'Neck_tie', 'Under_top', 'Under_shorts']) assert.ok(!l.meshes.includes(hidden), hidden);
  const bare = resolveLook(look({}), catalog);
  assert.ok(bare.meshes.includes('Under_top') && bare.meshes.includes('Under_shorts'));
});

test('a tie needs the shirt it requires', () => {
  const l = resolveLook(look({ top: { item: 'tee', color: 'white' }, neck: { item: 'tie', color: 'white' }, bottom: { item: 'wide_pants', color: 'black' } }), catalog);
  assert.ok(!l.meshes.includes('Neck_tie'));
});

test('tint rules: accent fallback shade, contrast print, fixed hex', () => {
  assert.equal(tintColor('accent', { ...W, accent: '#123456' }), '#123456');
  assert.equal(tintColor('accent', W), '#dbdbdb');
  assert.equal(tintColor('print', W), '#6B2C91');
  assert.equal(tintColor('print', B), '#FFFFFF');
  assert.equal(tintColor('#ABCDEF', B), '#ABCDEF');
});

test('every mesh the renderer can request exists in the exported GLBs', () => {
  const names = new Set(manifest.mesh_names);
  for (const mesh of DEFAULT_LOOK.meshes) assert.ok(names.has(mesh), mesh);
  for (const i of catalog.items) for (const mesh of i.meshes) assert.ok(names.has(mesh), mesh);
  for (const mesh of ['Under_top', 'Under_shorts', 'Face_bright', 'Hair_short']) assert.ok(names.has(mesh), mesh);
  for (const material of ['Iris', 'FaceInk', 'Hair', 'HairTie', 'Underwear', 'Skin']) assert.ok(manifest.material_names.includes(material), material);
});


test('accessories resolve only at their declared points and tint their own mesh', () => {
  const a = look({});
  a.accessories = [{ item: 'blindfold', color: 'black', point: 'face' },
    { item: 'rapier', color: 'white', point: 'back' }];
  const c = { ...catalog, accessories: { points: ['face', 'waist'], items: [
    { id: 'blindfold', point: 'face', mesh: 'Acc_blindfold', tint: { SpecialCloth: 'color' }, colors: [B] },
    { id: 'rapier', point: 'waist', mesh: 'Acc_rapier', tint: { SpecialCloth: 'color' }, colors: [W] },
  ] } };
  const resolved = resolveLook(a, c);
  assert.ok(resolved.meshes.includes('Acc_blindfold'));
  assert.ok(!resolved.meshes.includes('Acc_rapier'));
  assert.equal(resolved.meshColors.Acc_blindfold.SpecialCloth, '#25242A');
});


test('an older GLB skips missing meshes and keeps underlayers for a missing dress', () => {
  const look = { ...DEFAULT_LOOK, meshes: ['Body', 'Dress_white_knight', 'Acc_rapier'],
    dressMeshes: ['Dress_white_knight'] };
  const missing = [];
  const shown = visibleMeshes(look, new Set(['Body', 'Under_top', 'Under_shorts']), mesh => missing.push(mesh));
  assert.deepEqual([...shown], ['Body', 'Under_top', 'Under_shorts']);
  assert.deepEqual(missing, ['Dress_white_knight', 'Acc_rapier']);
});

test('custom hex resolves on hair, eyes, clothing and accessories', () => {
  const draft = look({ top: { item: 'shirt', color: '#ffffff' }, shoes: { item: 'sneakers', color: '#000000' } });
  draft.hair.color = '#000000';
  draft.eyes.color = '#12abef';
  draft.accessories = [{ item: 'rapier', point: 'waist', color: '#010203' }];
  const c = { ...catalog, accessories: { points: ['waist'], items: [
    { id: 'rapier', point: 'waist', mesh: 'Acc_rapier', tint: { SpecialMetal: 'color' }, colors: [W] },
  ] } };
  const resolved = resolveLook(draft, c);
  assert.equal(resolved.colors.Hair, '#000000');
  assert.equal(resolved.colors.Iris, '#12ABEF');
  assert.equal(resolved.colors.Skin, '#CA946E');
  assert.equal(resolved.colors.Top, '#FFFFFF');
  assert.equal(resolved.colors.TopAccent, '#BFBFBF');
  assert.equal(resolved.meshColors.Acc_rapier.SpecialMetal, '#010203');
  draft.clothing.top.color = '#000000';
  assert.equal(resolveLook(draft, c).colors.TopAccent, '#404040');
  draft.clothing.top.accent = '#a1b2c3';
  assert.equal(resolveLook(draft, c).colors.TopAccent, '#A1B2C3');
});
