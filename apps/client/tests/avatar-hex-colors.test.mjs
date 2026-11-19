import test from 'node:test';
import assert from 'node:assert/strict';
import { createCharacterApi, normalizeAppearance } from '../src/api/character.ts';

test('hex parsing accepts exactly six ASCII digits and normalizes case', async () => {
  const { parseHex } = await import('../src/avatar/hexColor.ts');
  assert.equal(parseHex('#aBcDeF'), '#ABCDEF');
  assert.equal(parseHex('#000000'), '#000000');
  for (const bad of ['#123', '#1234567', '#12345g', '123456', ' #123456', '#123456\n', null]) {
    assert.equal(parseHex(bad), null);
  }
});

test('HSV conversion round-trips and clamps', async () => {
  const { hexToHsv, hsvToHex } = await import('../src/avatar/hexColor.ts');
  for (const hex of ['#3366CC', '#000000', '#FFFFFF', '#808080']) assert.equal(hsvToHex(hexToHsv(hex)), hex);
  assert.equal(hsvToHex({ hue: 0, saturation: 100, value: 100 }), '#FF0000');
  assert.equal(hsvToHex({ hue: 120, saturation: 100, value: 100 }), '#00FF00');
  assert.equal(hsvToHex({ hue: 200, saturation: 50, value: 0 }), '#000000');
  assert.equal(hsvToHex({ hue: 0, saturation: 140, value: 100 }), '#FF0000');
  assert.equal(hsvToHex({ hue: 360, saturation: 100, value: 100 }), '#FF0000');
});

test('avatar writes and outfit code requests keep custom RGB in their JSON encoding', async () => {
  const { model_id: _model, pose, revision, body, ...look } = normalizeAppearance(null);
  const outfit = { ...look, body: { width: body.width, head: body.head, proportions: body.proportions },
    hair: { style: 'short', color: '#123ABC' },
    clothing: { ...look.clothing, top: { item: 'tee', color: '#314159', accent: '#000000' } } };
  const code = 'BITE-0014-S69J-8012-8XBR-044R-M2PC-0000-0000-0P00-0004-R000-0000-0QJ9';
  const api = createCharacterApi(async (path, init) => {
    const json = JSON.parse(init.body);
    if (path === '/club/avatar') {
      assert.equal(init.method, 'PUT');
      assert.deepEqual(json, { ...outfit, pose, revision, body: { ...outfit.body, height_cm: 170 } });
      return { ...json, model_id: 'bite_avatar_v3', revision: 1 };
    }
    if (path === '/club/outfits/1') {
      assert.equal(init.method, 'PUT');
      assert.deepEqual(json, { name: 'Custom look', outfit });
      return { outfit, code };
    }
    assert.equal(path, '/club/outfits/decode');
    assert.equal(init.method, 'POST');
    assert.deepEqual(json, { code });
    return { outfit };
  });
  const saved = await api.equipCharacter({ ...outfit, pose, revision, body: { ...outfit.body, height_cm: 170 } });
  assert.deepEqual(saved.clothing.top, outfit.clothing.top);
  assert.equal(saved.hair.color, '#123ABC');
  assert.deepEqual(await api.saveOutfit(1, 'Custom look', outfit), { outfit, code });
  assert.deepEqual(await api.decodeOutfit(code), { outfit });
});
