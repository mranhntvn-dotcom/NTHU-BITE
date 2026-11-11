import assert from 'node:assert/strict';
import { test } from 'node:test';

/**
 * Standard WCAG 2.1 relative luminance calculation for sRGB.
 * Specification: docs/features/SHARED-PROGRESSION.md (Section 7).
 * https://www.w3.org/WAI/GL/wiki/Relative_luminance
 */
function hexToRgb(hex) {
  const clean = hex.replace('#', '');
  return {
    r: parseInt(clean.slice(0, 2), 16) / 255,
    g: parseInt(clean.slice(2, 4), 16) / 255,
    b: parseInt(clean.slice(4, 6), 16) / 255,
  };
}

function relativeLuminance({ r, g, b }) {
  const toLinear = (c) => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
  return 0.2126 * toLinear(r) + 0.7152 * toLinear(g) + 0.0722 * toLinear(b);
}

function contrastRatio(foregroundHex, backgroundHex) {
  const l1 = relativeLuminance(hexToRgb(foregroundHex));
  const l2 = relativeLuminance(hexToRgb(backgroundHex));
  const lighter = Math.max(l1, l2);
  const darker = Math.min(l1, l2);
  return (lighter + 0.05) / (darker + 0.05);
}

// Palettes defined in SHARED-PROGRESSION.md Section 7:
// Day: "Receipt" - cream paper #FFF4E0, white surface #FFFFFF, ink #1B1B1B, inkSoft #4A4A4A
const dayPalette = {
  paper: '#FFF4E0',
  surface: '#FFFFFF',
  text: '#1B1B1B',
  secondaryText: '#4A4A4A',
  outline: '#1B1B1B',
};

// Night: "Night Market" - deep indigo paper #17122B, surface #231B3D,
// light outlines/text #F5EBDD, lantern colors: neon amber #FFC531, neon pink #FF5FA2, cyan #3BE8D0
const nightMarketPalette = {
  paper: '#17122B',
  surface: '#231B3D',
  text: '#F5EBDD',
  outline: '#F5EBDD',
  lanternAmber: '#FFC531',
  lanternPink: '#FF5FA2',
  lanternCyan: '#3BE8D0',
};

test('Day "Receipt" palette text colors satisfy WCAG AA contrast (>= 4.5:1) on paper and surface', () => {
  const pairs = [
    { name: 'Day text on paper', fg: dayPalette.text, bg: dayPalette.paper },
    { name: 'Day secondaryText on paper', fg: dayPalette.secondaryText, bg: dayPalette.paper },
    { name: 'Day text on surface', fg: dayPalette.text, bg: dayPalette.surface },
    { name: 'Day secondaryText on surface', fg: dayPalette.secondaryText, bg: dayPalette.surface },
    { name: 'Day outline on paper', fg: dayPalette.outline, bg: dayPalette.paper },
  ];

  for (const { name, fg, bg } of pairs) {
    const ratio = contrastRatio(fg, bg);
    assert.ok(
      ratio >= 4.5,
      `Expected ${name} contrast ratio >= 4.5:1, got ${ratio.toFixed(2)}:1 (${fg} on ${bg})`
    );
  }
});

test('Night Market palette text colors satisfy WCAG AA contrast (>= 4.5:1) on deep indigo paper and surface', () => {
  const pairs = [
    { name: 'Night Market light text on paper (#17122B)', fg: nightMarketPalette.text, bg: nightMarketPalette.paper },
    { name: 'Night Market light text on surface (#231B3D)', fg: nightMarketPalette.text, bg: nightMarketPalette.surface },
    { name: 'Night Market outline on paper (#17122B)', fg: nightMarketPalette.outline, bg: nightMarketPalette.paper },
    { name: 'Night Market outline on surface (#231B3D)', fg: nightMarketPalette.outline, bg: nightMarketPalette.surface },
  ];

  for (const { name, fg, bg } of pairs) {
    const ratio = contrastRatio(fg, bg);
    assert.ok(
      ratio >= 4.5,
      `Expected ${name} contrast ratio >= 4.5:1, got ${ratio.toFixed(2)}:1 (${fg} on ${bg})`
    );
  }
});

test('Night Market lantern accent colors satisfy WCAG AA contrast (>= 4.5:1) on dark backgrounds', () => {
  const pairs = [
    { name: 'Night Market neon amber on paper', fg: nightMarketPalette.lanternAmber, bg: nightMarketPalette.paper },
    { name: 'Night Market neon amber on surface', fg: nightMarketPalette.lanternAmber, bg: nightMarketPalette.surface },
    { name: 'Night Market neon pink on paper', fg: nightMarketPalette.lanternPink, bg: nightMarketPalette.paper },
    { name: 'Night Market neon pink on surface', fg: nightMarketPalette.lanternPink, bg: nightMarketPalette.surface },
    { name: 'Night Market cyan on paper', fg: nightMarketPalette.lanternCyan, bg: nightMarketPalette.paper },
    { name: 'Night Market cyan on surface', fg: nightMarketPalette.lanternCyan, bg: nightMarketPalette.surface },
  ];

  for (const { name, fg, bg } of pairs) {
    const ratio = contrastRatio(fg, bg);
    assert.ok(
      ratio >= 4.5,
      `Expected ${name} contrast ratio >= 4.5:1, got ${ratio.toFixed(2)}:1 (${fg} on ${bg})`
    );
  }
});
