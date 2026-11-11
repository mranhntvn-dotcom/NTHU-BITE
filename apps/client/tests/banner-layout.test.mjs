import test from 'node:test';
import assert from 'node:assert/strict';
import { bannerCoverLayout, draggedBannerFocus } from '../src/profile/bannerLayout.ts';

test('portrait media fills the banner and aligns the requested vertical portion', () => {
  const box = { width: 400, height: 100 };
  const image = { width: 100, height: 200 };
  assert.deepEqual(bannerCoverLayout(box, image, 25), {
    position: 'absolute', width: 400, height: 800, left: 0, top: -175,
  });
  assert.equal(bannerCoverLayout(box, image, 0).top, 0);
  assert.equal(bannerCoverLayout(box, image, 100).top, -700);
  assert.equal(bannerCoverLayout(box, image, 50).top, -350);
});

test('wide media centers horizontally and resizing recalculates crop bounds', () => {
  assert.deepEqual(bannerCoverLayout({ width: 400, height: 100 }, { width: 1000, height: 100 }, 80), {
    position: 'absolute', width: 1000, height: 100, left: -300, top: 0,
  });
  assert.equal(bannerCoverLayout({ width: 200, height: 50 }, { width: 800, height: 400 }, 50).top, -25);
  assert.equal(bannerCoverLayout({ width: 0, height: 0 }, { width: 800, height: 400 }, 50), null);
});

test('dragging tracks media pixels and clamps at both ends without dividing by zero', () => {
  assert.equal(draggedBannerFocus(50, -70, 700), 60);
  assert.equal(draggedBannerFocus(50, 70, 700), 40);
  assert.equal(draggedBannerFocus(50, -1000, 700), 100);
  assert.equal(draggedBannerFocus(50, 1000, 700), 0);
  assert.equal(draggedBannerFocus(50, 30, 0), 50);
});
