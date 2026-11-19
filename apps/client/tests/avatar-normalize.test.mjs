import test from 'node:test';
import assert from 'node:assert/strict';
import { normalizeAppearance, DEFAULT_OUTFIT } from '../src/api/character.ts';

test('v1, v2 and robot appearances become the body type default v3 look', () => {
  for (const legacy of [
    { model_id: 'example_robot', palette: 'forest', pose: 'Standing', revision: 2 },
    { model_id: 'bite_avatar_v1', body: { height_cm: 172, height: 49 }, outfit: { top: { item: 'nthu_hoodie', color: 'purple' } }, pose: 'Wave', revision: 3 },
    null, undefined, 'garbage',
  ]) {
    const a = normalizeAppearance(legacy);
    assert.equal(a.model_id, 'bite_avatar_v3');
    assert.equal(a.body_type, 'male');
    assert.deepEqual(a.clothing, DEFAULT_OUTFIT.male.clothing);
    assert.equal(a.face, 'bright');
    assert.deepEqual(a.accessories, []);
  }
  assert.equal(normalizeAppearance({ revision: 3, pose: 'Wave' }).revision, 3);
});

test('a v2 look keeps body type, sliders, height and hair colour only', () => {
  const v2 = { model_id: 'bite_avatar_v2', body_type: 'female', body: { height_cm: null, height: 36, width: 70, head: 40, proportions: 60 },
    skin: 'tone_5', face: 'wink', hair: { style: 'bobtails', color: 'auburn' }, eyes: { style: 'lash', color: 'green' },
    clothing: { top: null, bottom: null, dress: { item: 'dress', color: 'pink' }, outer: null, shoes: { item: 'loafers', color: 'black' } },
    accessories: [], pose: 'Cheer', revision: 5 };
  const a = normalizeAppearance(v2);
  assert.equal(a.model_id, 'bite_avatar_v3');
  assert.equal(a.body_type, 'female');
  assert.deepEqual(a.body, v2.body);
  assert.equal(a.skin, 'tone_5');
  assert.deepEqual(a.hair, { style: 'bob', color: 'auburn' });
  assert.equal(a.face, 'sweet');
  assert.deepEqual(a.clothing, DEFAULT_OUTFIT.female.clothing);
  assert.equal(a.pose, 'Cheer');
});

test('valid v3 appearances keep every choice', () => {
  const v3 = { model_id: 'bite_avatar_v3', body_type: 'male', body: { height_cm: null, height: 40, width: 55, head: 50, proportions: 45 },
    skin: 'tone_4', face: 'cool', hair: { style: 'messy', color: 'black' }, eyes: { color: 'violet' },
    clothing: { top: { item: 'shirt', color: 'white' }, neck: { item: 'tie', color: 'navy' }, outer: { item: 'blazer', color: 'black' },
      bottom: { item: 'straight_pants', color: 'black' }, dress: null, legwear: null, shoes: { item: 'sneakers', color: 'white' } },
    accessories: [], pose: 'Idle', revision: 2 };
  assert.deepEqual(normalizeAppearance(v3), v3);
});
