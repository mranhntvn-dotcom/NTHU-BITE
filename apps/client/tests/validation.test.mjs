import assert from 'node:assert/strict';
import { test } from 'node:test';
import { wholeTwd } from '../src/validation.ts';

test('budget entry accepts boundaries and optional blank filter', () => {
  assert.equal(wholeTwd('1'), 1);
  assert.equal(wholeTwd('3000'), 3000);
  assert.equal(wholeTwd(' 80 '), 80);
  assert.equal(wholeTwd('', true), undefined);
});

test('budget entry rejects ambiguous or invalid currency text', () => {
  for (const value of ['', '0', '-1', '3001', '80.5', '1e2', 'NT$80', 'NaN', 'Infinity', '９０', '99999999999999999']) {
    assert.throws(() => wholeTwd(value), /whole TWD/);
  }
});
