import assert from 'node:assert/strict';
import test from 'node:test';
import { newMemberIds } from '../src/table/joinDiff.ts';

test('first load never reports joiners', () => assert.deepEqual(newMemberIds(null, ['a', 'b']), []));
test('reports only ids that were not seated before', () => assert.deepEqual(newMemberIds(['a'], ['a', 'b', 'c']), ['b', 'c']));
test('leaving or no change reports nothing', () => {
  assert.deepEqual(newMemberIds(['a', 'b'], ['a']), []);
  assert.deepEqual(newMemberIds(['a'], ['a']), []);
});
