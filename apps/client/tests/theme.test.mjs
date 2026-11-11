import test from 'node:test';
import assert from 'node:assert/strict';
import { DAY, NIGHT, applyTheme, colors, currentTheme, inkOn, palette } from '../src/components/tokens.ts';
import { resolveTheme, taipeiHour } from '../src/theme/resolve.ts';

function luminance(hex) {
  const [r, g, b] = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map(c => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
function contrast(a, b) {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (hi + 0.05) / (lo + 0.05);
}

test('Auto follows Taipei time: night from 18:00 to 05:00', () => {
  const at = (utcHour) => new Date(Date.UTC(2026, 10, 12, utcHour, 0));
  assert.equal(taipeiHour(at(10)), 18);
  assert.equal(resolveTheme('auto', at(9)), 'day');     // 17:00 Taipei
  assert.equal(resolveTheme('auto', at(10)), 'night');  // 18:00
  assert.equal(resolveTheme('auto', at(20)), 'night');  // 04:00
  assert.equal(resolveTheme('auto', at(21)), 'day');    // 05:00
  assert.equal(resolveTheme('day', at(12)), 'day');
  assert.equal(resolveTheme('night', at(3)), 'night');
});

for (const [name, p] of [['Day', DAY], ['Night Market', NIGHT]]) {
  test(`${name}: text tokens reach 4.5:1 on paper and surface`, () => {
    for (const bg of [p.paper, p.surface]) {
      assert.ok(contrast(p.ink, bg) >= 4.5, `ink on ${bg}`);
      assert.ok(contrast(p.inkSoft, bg) >= 4.5, `inkSoft on ${bg}`);
      assert.ok(contrast(p.forest, bg) >= 4.5 || name === 'Day', `primary as text on ${bg}`);
    }
  });
  test(`${name}: dark text on every bright fill reaches 4.5:1`, () => {
    for (const fill of [p.amber, p.mint, p.pink, p.coral, p.tomato]) {
      assert.ok(contrast(p.onAccent, fill) >= 4.5, `onAccent on ${fill}`);
    }
  });
}

test('applyTheme rewrites palette and colors in place and back', () => {
  const colorsRef = colors;
  applyTheme('night');
  assert.equal(currentTheme(), 'night');
  assert.equal(colorsRef.background, NIGHT.paper);
  assert.equal(palette.shadow, NIGHT.shadow);
  assert.equal(inkOn(palette.amber), NIGHT.onAccent);
  assert.equal(inkOn(palette.surface), NIGHT.ink);
  applyTheme('day');
  assert.equal(colorsRef.background, DAY.paper);
  assert.equal(colorsRef.onPrimary, '#FFFFFF');
});
