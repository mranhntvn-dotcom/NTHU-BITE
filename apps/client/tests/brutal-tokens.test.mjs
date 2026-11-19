import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { brutal, colors, motion, palette } from '../src/components/tokens.ts';
import { DISH_CATEGORIES, dishCategory } from '../src/dishCategory.ts';

/**
 * Standard WCAG relative luminance calculation for sRGB.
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

// =============================================================================
// Token Contrast Tests (WCAG AA >= 4.5:1, and inkSoft on paper >= 7:1)
// =============================================================================

test('text tokens satisfy WCAG AA contrast ratio (>= 4.5:1) on paper background', () => {
  const pairs = [
    { name: 'palette.ink on paper', fg: palette.ink, bg: palette.paper },
    { name: 'palette.inkSoft on paper', fg: palette.inkSoft, bg: palette.paper },
    { name: 'colors.text on background', fg: colors.text, bg: colors.background },
    { name: 'colors.secondary on background', fg: colors.secondary, bg: colors.background },
    { name: 'colors.muted on background', fg: colors.muted, bg: colors.background },
  ];

  for (const { name, fg, bg } of pairs) {
    const ratio = contrastRatio(fg, bg);
    assert.ok(
      ratio >= 4.5,
      `Expected ${name} contrast ratio >= 4.5:1, got ${ratio.toFixed(2)}:1`
    );
  }
});

test('text tokens satisfy WCAG AA contrast ratio (>= 4.5:1) on white surface', () => {
  const pairs = [
    { name: 'palette.ink on surface', fg: palette.ink, bg: palette.surface },
    { name: 'palette.inkSoft on surface', fg: palette.inkSoft, bg: palette.surface },
    { name: 'colors.text on surface', fg: colors.text, bg: colors.surface },
    { name: 'colors.secondary on surface', fg: colors.secondary, bg: colors.surface },
    { name: 'colors.muted on surface', fg: colors.muted, bg: colors.surface },
    { name: 'colors.error on surface', fg: colors.error, bg: colors.surface },
  ];

  for (const { name, fg, bg } of pairs) {
    const ratio = contrastRatio(fg, bg);
    assert.ok(
      ratio >= 4.5,
      `Expected ${name} contrast ratio >= 4.5:1, got ${ratio.toFixed(2)}:1`
    );
  }
});

test('secondary text token inkSoft satisfies >= 7:1 contrast on paper as specified in spec', () => {
  // SHARED-BRUTAL-UI.md section 1: inkSoft: Secondary text (>= 7:1 on paper)
  const ratio = contrastRatio(palette.inkSoft, palette.paper);
  assert.ok(
    ratio >= 7.0,
    `Expected inkSoft on paper >= 7:1, got ${ratio.toFixed(2)}:1`
  );
});

test('semantic colors map correctly to brutal palette tokens', () => {
  assert.equal(colors.background, palette.paper);
  assert.equal(colors.surface, palette.surface);
  assert.equal(colors.text, palette.ink);
  assert.equal(colors.secondary, palette.inkSoft);
  assert.equal(colors.border, palette.ink);
  assert.equal(colors.primary, palette.forest);
  assert.equal(colors.accent, palette.amber);
  assert.equal(colors.terracotta, palette.tomato);
});

// =============================================================================
// Brutal UI Geometric and Motion Tokens
// =============================================================================

test('brutal outlines, radii, shadows and slab match design system specification', () => {
  assert.equal(brutal.outline, 2.5);
  assert.equal(brutal.thinOutline, 2);
  assert.equal(brutal.radius.card, 16);
  assert.equal(brutal.radius.button, 14);
  assert.equal(brutal.radius.chip, 999);
  assert.equal(brutal.radius.dock, 20);
  assert.equal(brutal.radius.tile, 12);

  // Hard offset shadow has 0px blur
  const shadow = brutal.shadow(4);
  assert.equal(shadow.boxShadow, `4px 4px 0px 0px ${palette.ink}`);

  const slab = brutal.slab(4, palette.surface);
  assert.equal(slab.backgroundColor, palette.surface);
  assert.equal(slab.borderWidth, 2.5);
  assert.equal(slab.borderColor, palette.ink);
  assert.equal(slab.boxShadow, `4px 4px 0px 0px ${palette.ink}`);
});

test('motion timings match SHARED-BRUTAL-UI section 4', () => {
  assert.equal(motion.press, 90);
  assert.equal(motion.enter, 240);
  assert.equal(motion.stagger, 40);
  assert.equal(motion.chip, 180);
  assert.equal(motion.tab, 220);
});

// =============================================================================
// Touch Target Policy and Primitives Verification
// =============================================================================

test('interactive layout touch targets in ui primitives are at least 48px', () => {
  const uiSource = readFileSync(new URL('../src/components/ui.tsx', import.meta.url), 'utf8');

  // Verify button minHeight >= 48px
  const buttonMatch = uiSource.match(/button:\s*\{[^}]*minHeight:\s*(\d+)/);
  assert.ok(buttonMatch, 'button minHeight should be defined in layout');
  const buttonHeight = parseInt(buttonMatch[1], 10);
  assert.ok(
    buttonHeight >= 48,
    `Button touch target height must be >= 48px, got ${buttonHeight}`
  );

  // Verify input minHeight >= 48px
  const inputMatch = uiSource.match(/input:\s*\{[^}]*minHeight:\s*(\d+)/);
  assert.ok(inputMatch, 'input minHeight should be defined in layout');
  const inputHeight = parseInt(inputMatch[1], 10);
  assert.ok(
    inputHeight >= 48,
    `Input touch target height must be >= 48px, got ${inputHeight}`
  );
});

// =============================================================================
// Dish Category Classification Completeness
// =============================================================================

test('all 16 Brutal UI dish categories are defined and distinct', () => {
  const expected = [
    'rice', 'noodle', 'soup', 'dumpling', 'bao', 'toast', 'sandwich', 'burger',
    'wrap', 'omelet', 'pancake', 'snack', 'drinks', 'combo', 'dessert', 'plate',
  ];
  assert.equal(DISH_CATEGORIES.length, 16);
  assert.deepEqual(new Set(DISH_CATEGORIES), new Set(expected));
});

test('catalog Category description aliases map correctly to dish categories', () => {
  const catalogMappings = [
    { cat: 'rice', expected: 'rice' },
    { cat: 'combo', expected: 'combo' },
    { cat: 'toast', expected: 'toast' },
    { cat: 'noodle', expected: 'noodle' },
    { cat: 'noodles', expected: 'noodle' },
    { cat: 'bao', expected: 'bao' },
    { cat: 'mantou', expected: 'bao' },
    { cat: 'drinks', expected: 'drinks' },
    { cat: 'drink', expected: 'drinks' },
    { cat: 'burger', expected: 'burger' },
    { cat: 'snack', expected: 'snack' },
    { cat: 'omelet', expected: 'omelet' },
    { cat: 'submarine', expected: 'sandwich' },
    { cat: 'sandwich', expected: 'sandwich' },
    { cat: 'dumpling', expected: 'dumpling' },
    { cat: 'wrap', expected: 'wrap' },
    { cat: 'soup', expected: 'soup' },
    { cat: 'pancake', expected: 'pancake' },
    { cat: 'dessert', expected: 'dessert' },
  ];

  for (const { cat, expected } of catalogMappings) {
    const result = dishCategory({
      name: 'Item',
      description: `Vendor: Campus | Category: ${cat} | Price: 50`,
    });
    assert.equal(result, expected, `Category alias "${cat}" should map to "${expected}"`);
  }
});

test('name keywords classify diverse campus dishes correctly', () => {
  const keywordCases = [
    { name: 'Tonkotsu Ramen', expected: 'noodle' },
    { name: 'Udon with Egg', expected: 'noodle' },
    { name: 'Spaghetti Bolognese', expected: 'noodle' },
    { name: 'Potstickers (8 pcs)', expected: 'dumpling' },
    { name: 'Pork XiaoLongBao', expected: 'dumpling' },
    { name: 'Steamed Custard Buns', expected: 'bao' },
    { name: 'Grilled Chicken Panini', expected: 'sandwich' },
    { name: 'Beef Burrito', expected: 'wrap' },
    { name: 'Corn Egg Pancake', expected: 'omelet' },
    { name: 'Belgian Waffles', expected: 'pancake' },
    { name: 'Miso Broth Stew', expected: 'soup' },
    { name: 'Iced Matcha Latte', expected: 'drinks' },
    { name: 'Brown Sugar Boba', expected: 'drinks' },
    { name: 'Japanese Curry Bowl', expected: 'rice' },
    { name: 'Chicken Tempura', expected: 'snack' },
    { name: 'Tofu Pudding with Taro', expected: 'dessert' },
  ];

  for (const { name, expected } of keywordCases) {
    assert.equal(dishCategory({ name }), expected, `Keyword in "${name}" should yield "${expected}"`);
  }
});

test('tag classification works for supported tags and falls back to plate', () => {
  assert.equal(dishCategory({ name: 'Daily Special', tags: ['rice'] }), 'rice');
  assert.equal(dishCategory({ name: 'Daily Special', tags: ['noodles'] }), 'noodle');
  assert.equal(dishCategory({ name: 'Daily Special', tags: ['soup'] }), 'soup');
  // Unknown tag falls back to plate
  assert.equal(dishCategory({ name: 'Daily Special', tags: ['spicy', 'chef-choice'] }), 'plate');
  // Completely empty input falls back to plate
  assert.equal(dishCategory({ name: '' }), 'plate');
});
