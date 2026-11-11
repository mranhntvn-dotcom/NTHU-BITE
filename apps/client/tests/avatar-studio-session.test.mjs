import test from 'node:test';
import assert from 'node:assert/strict';
import { normalizeAppearance } from '../src/api/character.ts';
import { createStudioSession } from '../src/avatar/studio/session.ts';

const initial = () => normalizeAppearance(null);
const deferred = () => {
  let resolve, reject;
  const promise = new Promise((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
};
const edit = session => session.change(d => ({ ...d, body: { ...d.body, width: 70 } }));

test('clean Save does not write; edits guard dismissal and Undo returns to the saved look', async () => {
  const session = createStudioSession(initial());
  assert.equal(await session.save(() => assert.fail('Clean save must not write'), 170), null);
  edit(session);
  assert.equal(session.requestClose(), false);
  assert.equal(session.getSnapshot().confirmDiscard, true);
  session.keepEditing();
  assert.equal(session.getSnapshot().draft.body.width, 70);
  session.undo();
  assert.equal(session.getSnapshot().dirty, false);
  assert.equal(session.requestClose(), true);
});

test('double Save submits one snapshot and freezes edits/close while saving', async () => {
  const session = createStudioSession(initial());
  const response = deferred(); let writes = 0;
  edit(session);
  const first = session.save(input => {
    writes++;
    assert.equal(input.body.width, 70);
    assert.equal(input.body.height_cm, 170);
    assert.equal('height' in input.body, false);
    assert.equal('model_id' in input, false);
    return response.promise;
  }, 170);
  assert.equal(await session.save(() => assert.fail('Duplicate write'), 170), null);
  session.undo(); session.change(d => ({ ...d, face: 'other-face' }));
  assert.equal(session.requestClose(), false);
  assert.equal(session.getSnapshot().draft.body.width, 70);
  response.resolve({ ...initial(), body: { ...initial().body, width: 70 }, revision: 1 });
  await first;
  assert.equal(writes, 1);
  assert.equal(session.getSnapshot().dirty, false);
  assert.equal(session.getSnapshot().status, 'saved');
  edit(session); // same value is still clean
  session.change(d => ({ ...d, body: { ...d.body, width: 80 } }));
  session.undo();
  assert.equal(session.getSnapshot().draft.body.width, 70);
  assert.equal(session.getSnapshot().draft.revision, 1);
});

test('save failures retain the draft and allow retry', async () => {
  const session = createStudioSession(initial()); edit(session);
  await session.save(async () => { throw new Error('Revision conflict'); }, 170);
  assert.equal(session.getSnapshot().error, 'Revision conflict');
  assert.equal(session.getSnapshot().dirty, true);
  assert.equal(session.getSnapshot().busy, false);
  await session.save(async input => ({ ...initial(), ...input, body: { ...initial().body, ...input.body }, revision: 2 }), 170);
  assert.equal(session.getSnapshot().status, 'saved');
});

test('outfit writes hold the shared lock through revision refresh without clearing edits', async () => {
  const session = createStudioSession(initial()); edit(session);
  const revision = deferred(); let operations = 0;
  const pending = session.runOutfit(async () => { operations++; }, () => revision.promise);
  await Promise.resolve();
  assert.equal(await session.save(() => assert.fail('Must await revision'), 170), null);
  await session.runOutfit(() => assert.fail('Duplicate outfit mutation'), async () => initial());
  assert.equal(session.requestClose(), false);
  revision.resolve({ ...initial(), revision: 1 }); await pending;
  assert.equal(operations, 1);
  assert.equal(session.getSnapshot().draft.body.width, 70);
  assert.equal(session.getSnapshot().draft.revision, 1);
  session.undo();
  assert.equal(session.getSnapshot().draft.revision, 1);
  assert.equal(session.getSnapshot().dirty, false);
});

test('a failed revision refresh blocks avatar writes until synchronization succeeds', async () => {
  const session = createStudioSession(initial()); edit(session);
  await session.runOutfit(async () => {}, async () => { throw new Error('Offline'); });
  assert.equal(session.getSnapshot().needsRevision, true);
  await session.save(() => assert.fail('Unknown revision must not be written'), 170,
    async () => { throw new Error('Still offline'); });
  assert.equal(session.getSnapshot().dirty, true);
  let sentRevision;
  await session.save(async input => { sentRevision = input.revision; return { ...initial(), revision: 2 }; }, 170,
    async () => ({ ...initial(), revision: 1 }));
  assert.equal(sentRevision, 1);
});

test('an ambiguous outfit write failure still synchronizes its possible server-side revision', async () => {
  const session = createStudioSession(initial());
  await session.runOutfit(async () => { throw new Error('Response lost'); }, async () => ({ ...initial(), revision: 1 }));
  assert.equal(session.getSnapshot().draft.revision, 1);
  assert.equal(session.getSnapshot().dirty, false);
  assert.match(session.getSnapshot().error, /Response lost/);
});

test('revision synchronization cannot silently overwrite another saved appearance', async () => {
  const session = createStudioSession(initial()); edit(session);
  await session.runOutfit(async () => {}, async () => ({ ...initial(), skin: 'external-skin', revision: 2 }));
  assert.equal(session.getSnapshot().needsRevision, true);
  assert.equal(session.getSnapshot().draft.body.width, 70);
  assert.match(session.getSnapshot().error, /changed elsewhere/);
});

test('parent snapshot mutation does not replace an active draft', () => {
  const value = initial(); const session = createStudioSession(value);
  edit(session); value.body.width = 10;
  assert.equal(session.getSnapshot().draft.body.width, 70);
  session.undo();
  assert.equal(session.getSnapshot().draft.body.width, 50);
});

test('reopening with a pre-outfit parent revision refreshes before the next save', async () => {
  const session = createStudioSession(initial()); edit(session);
  let revision;
  await session.save(async input => { revision = input.revision; return { ...initial(), revision: 2 }; }, 170,
    async () => ({ ...initial(), revision: 1 }));
  assert.equal(revision, 1);
});

test('outfit application preserves height/pose and cannot change a saving draft', async () => {
  const value = { ...initial(), pose: 'Wave', body: { ...initial().body, height_cm: 185 } };
  const session = createStudioSession(value);
  const { model_id, revision, pose, body, ...look } = initial();
  const outfit = { ...look, body: { width: 60, head: 50, proportions: 50 } };
  session.applyOutfit(outfit);
  assert.equal(session.getSnapshot().draft.body.height_cm, 185);
  assert.equal(session.getSnapshot().draft.pose, 'Wave');
  const pending = deferred(); const saving = session.save(() => pending.promise, 185);
  session.applyOutfit({ ...outfit, skin: 'late-selection' });
  assert.notEqual(session.getSnapshot().draft.skin, 'late-selection');
  pending.resolve(value); await saving;
});

test('decoded outfits apply within their operation without a revision fetch', async () => {
  const session = createStudioSession(initial());
  const { model_id, revision, pose, body, ...look } = initial();
  await session.runOutfit(async apply => {
    apply({ ...look, skin: 'decoded-skin', body: { width: 65, head: 55, proportions: 50 } });
    assert.equal(session.getSnapshot().busy, true);
  });
  assert.equal(session.getSnapshot().draft.skin, 'decoded-skin');
  assert.equal(session.getSnapshot().draft.body.height_cm, null);
  assert.equal(session.getSnapshot().needsRevision, false);
  assert.equal(session.getSnapshot().dirty, true);
});
