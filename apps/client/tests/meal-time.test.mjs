import test from 'node:test';
import assert from 'node:assert/strict';
import { attendanceWindow, parseTaipeiMealTime } from '../src/mealTime.ts';

test('meal dates reject normalized impossible days and ambiguous local formats', () => {
  for (const value of ['2026-02-31 12:00', '2026-02-29 12:00', '2026-04-31 12:00',
    '2026-10-18 24:00', '2026-10-18 12:60', '18/10/2026 12:00', '2026-1-18 12:00', '']) {
    assert.equal(parseTaipeiMealTime(value), null, value);
  }
});

test('meal dates preserve Taiwan midnight and leap days independently of the host timezone', () => {
  assert.equal(parseTaipeiMealTime('2026-10-18 00:00'), Date.parse('2026-10-17T16:00:00Z'));
  assert.equal(parseTaipeiMealTime('2028-02-29 12:30'), Date.parse('2028-02-29T04:30:00Z'));
});

test('attendance guidance includes exactly 24 hours and closes immediately afterward', () => {
  const start = 1_800_000_000;
  assert.equal(attendanceWindow(start, start * 1000 - 1), 'upcoming');
  assert.equal(attendanceWindow(start, start * 1000), 'open');
  assert.equal(attendanceWindow(start, (start + 86400) * 1000), 'open');
  assert.equal(attendanceWindow(start, (start + 86400) * 1000 + 1), 'closed');
  assert.equal(attendanceWindow(null), 'upcoming');
});
