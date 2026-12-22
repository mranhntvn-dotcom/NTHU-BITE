import test from 'node:test';
import assert from 'node:assert/strict';
import { CAMPUS_LANDMARKS, CANTEEN_PINS, formatShopSummary } from '../src/components/campusMapData.ts';

test('campus map keeps Old Auditorium label and accurate canteen spatial layout', () => {
  const byId = new Map(CAMPUS_LANDMARKS.map(item => [item.id, item]));
  const lake = byId.get('cheng-kung-lake');
  const auditorium = byId.get('old-auditorium');
  const xcb = byId.get('xiao-chi-bu');
  const shuimu = byId.get('shuimu');
  const fengyun = byId.get('fengyun');

  assert.ok(lake && auditorium && xcb && shuimu && fengyun);
  assert.equal(auditorium.label, 'Old Auditorium');
  assert.equal(CANTEEN_PINS.length, 3);

  // Xiao Chi Bu sits on the westernmost side, west of Old Auditorium and Shuimu.
  assert.ok(xcb.xPct < auditorium.xPct);
  assert.ok(xcb.xPct < shuimu.xPct);
  // Old Auditorium sits west of Cheng Kung Lake.
  assert.ok(auditorium.xPct < lake.xPct);
  // Fengyun sits southeast of Shuimu along the southern side of the lake.
  assert.ok(fengyun.xPct > shuimu.xPct);
  assert.ok(fengyun.yPct > shuimu.yPct);
});

test('formatShopSummary formats empty, short, and truncated vendor lists cleanly', () => {
  assert.equal(formatShopSummary([]), 'Campus dining hall');
  assert.equal(formatShopSummary(['FamilyMart Shuimu']), 'FamilyMart Shuimu');
  assert.equal(
    formatShopSummary(["McDonald's", 'Haofu Curry', 'Ichi-Ban', 'Bistro', 'Bao So Hard']),
    "McDonald's · Haofu Curry · Ichi-Ban +2 more"
  );
});
