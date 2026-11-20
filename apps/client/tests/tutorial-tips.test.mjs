import assert from 'node:assert/strict';
import test from 'node:test';
import { TIPS, markSeen, nextTip, parseSeen, resetSeen, serializeSeen } from '../src/tutorial/tips.ts';

const ask = [{ id: 'tip-chat' }, { id: 'tip-snap' }];

test('nothing shows while the tour is running', () => {
  assert.equal(nextTip(0, [], ask, false), null);
  assert.equal(nextTip(7, [], ask, false), null);
  assert.equal(nextTip('done', [], ask, false), 'tip-chat');
  assert.equal(nextTip(null, [], ask, false), 'tip-chat');
});

test('seen tips never return and only one shows at a time', () => {
  assert.equal(nextTip('done', ['tip-chat'], ask, false), 'tip-snap');
  assert.equal(nextTip('done', ['tip-chat', 'tip-snap'], ask, false), null);
  assert.equal(nextTip('done', [], [], false), null);
});

test('a sheet that is not the tip\'s own blocks it', () => {
  assert.equal(nextTip('done', [], ask, true), null);
  assert.equal(nextTip('done', [], [...ask, { id: 'tip-studio', inSheet: true }], true), 'tip-studio');
});

test('seen list round-trips, ignores junk, and reset clears it', () => {
  const seen = markSeen(markSeen([], 'tip-chat'), 'tip-chat');
  assert.deepEqual(parseSeen(serializeSeen(seen)), ['tip-chat']);
  assert.deepEqual(parseSeen('not json'), []);
  assert.deepEqual(parseSeen('["tip-chat","bogus"]'), ['tip-chat']);
  assert.deepEqual(resetSeen(), []);
  assert.equal(Object.keys(TIPS).length, 8);
});
