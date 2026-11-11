import test from 'node:test';
import assert from 'node:assert/strict';
import { colorLocks, lockMap, normalizeRarity, wornLocked } from '../src/progress/locks.ts';

const item = (key, rarity, unlocked, price = null) => {
  const [id, color] = key.split(':');
  return { key, item: id, color, slot: 'top', label: key, rarity, unlocked, equipped: false,
    rule: { kind: price ? 'shop' : 'milestone', text: 'rule', progress: 1, target: 5 }, price_coins: price };
};

test('rarity from the backend is normalized to lower case', () => {
  assert.equal(normalizeRarity('Epic'), 'epic');
  assert.equal(normalizeRarity('Legendary'), 'legendary');
  assert.equal(normalizeRarity(undefined), 'common');
  assert.equal(normalizeRarity('weird'), 'common');
});

test('colorLocks groups colorways of one item by color id', () => {
  const map = lockMap([item('hoodie:golden', 'Legendary', false), item('hoodie:purple', 'Common', true),
    item('tee:white', 'Common', true)]);
  const hoodie = colorLocks(map, 'hoodie');
  assert.deepEqual(Object.keys(hoodie).sort(), ['golden', 'purple']);
  assert.equal(hoodie.golden.rarity, 'legendary');
  assert.equal(hoodie.golden.unlocked, false);
});

test('wornLocked lists only locked keys the draft is wearing (save stays blocked)', () => {
  const map = lockMap([item('hoodie:golden', 'Legendary', false), item('stripe_knit:tomato', 'Rare', false, 100),
    item('tee:white', 'Common', true)]);
  const locked = wornLocked(map, [{ item: 'hoodie', color: 'golden' }, { item: 'tee', color: 'white' },
    { item: 'jeans', color: 'denim' }]);
  assert.deepEqual(locked.map(l => l.key), ['hoodie:golden']);
  assert.equal(wornLocked(map, [{ item: 'stripe_knit', color: 'tomato' }])[0].price, 100);
});
