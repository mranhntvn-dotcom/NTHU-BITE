import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  STEPS, TAB_LABEL, activeTarget, advance, cardBody, parseProgress, placeCard, serializeProgress, stopPosition, storageKey, tabFromPath, visibleHole,
} from '../src/tutorial/steps.ts';

const at = id => STEPS.findIndex(step => step.id === id);

test('only a stored step or done counts as progress; anything else means never started', () => {
  assert.equal(parseProgress(null), null);
  assert.equal(parseProgress(undefined), null);
  assert.equal(parseProgress(''), null);
  assert.equal(parseProgress('-1'), null);
  assert.equal(parseProgress('2.5'), null);
  assert.equal(parseProgress('0'), 0);
  assert.equal(parseProgress('done'), 'done');
  assert.equal(parseProgress(String(STEPS.length)), 'done');
  assert.equal(parseProgress(serializeProgress(at('go-planner'))), at('go-planner'));
});

test('a reload resumes at the start of the stop, since sheets and Bibi results are gone', () => {
  assert.equal(parseProgress(String(at('dish-close'))), at('bibi-ask'));
  assert.equal(parseProgress(String(at('plan-save'))), at('go-planner'));
  assert.equal(parseProgress(String(at('profile-bio'))), at('go-profile'));
});

test('steps advance in order and ignore out-of-order or finished events', () => {
  assert.equal(advance(0, 'bibi-ask'), 0);
  assert.equal(advance(0, 'welcome'), 1);
  assert.equal(advance(null, 'welcome'), null);
  assert.equal(advance('done', 'welcome'), 'done');
  let progress = 0;
  for (const step of STEPS) progress = advance(progress, step.id);
  assert.equal(progress, 'done');
});

test('stops follow the tab bar order and every tab stop starts by opening that tab', () => {
  const stops = [...new Set(STEPS.map(step => step.stop))];
  assert.deepEqual(stops, ['Welcome', ...Object.values(TAB_LABEL), 'Done']);
  for (const tab of ['planner', 'social', 'together', 'profile']) {
    const first = STEPS.find(step => step.stop === TAB_LABEL[tab]);
    assert.equal(first.goTo, tab);
  }
});

test('the target follows the tab, then the sheet, and points back when a sheet closes early', () => {
  assert.equal(activeTarget(at('bibi-ask'), 'index'), 'bibi');
  assert.equal(activeTarget(at('bibi-ask'), 'planner'), 'tab:index');
  assert.equal(activeTarget(at('go-planner'), 'index'), 'tab:planner');
  assert.equal(activeTarget(at('plan-open'), 'planner'), 'planner-build');
  assert.equal(activeTarget(at('plan-budget'), 'planner', true), 'plan-budget');
  assert.equal(activeTarget(at('plan-budget'), 'planner', false), 'planner-build');
  assert.equal(activeTarget(at('plan-budget'), 'social', false), 'tab:planner');
  assert.equal(activeTarget(at('welcome'), 'index'), null);
  assert.equal(activeTarget('done', 'index'), null);
  assert.equal(activeTarget(null, 'index'), null);
  assert.match(cardBody(at('plan-budget'), 'planner', false), /Build a plan/);
  assert.match(cardBody(at('plan-open'), 'social'), /Planner tab/);
});

test('the card label counts steps inside the current stop', () => {
  assert.deepEqual(stopPosition(at('welcome')), { stop: 'Welcome', index: 1, count: 1 });
  assert.deepEqual(stopPosition(at('go-planner')), { stop: 'Planner', index: 1, count: 6 });
  assert.deepEqual(stopPosition(at('plan-done')), { stop: 'Planner', index: 6, count: 6 });
});

test('pathnames map to tab names', () => {
  assert.equal(tabFromPath('/'), 'index');
  assert.equal(tabFromPath('/planner'), 'planner');
  assert.equal(tabFromPath('/together'), 'together');
  assert.equal(tabFromPath('/settings'), null);
});

test('storage keys stay inside the characters SecureStore accepts', () => {
  assert.match(storageKey('a1/b c:d'), /^[A-Za-z0-9._-]+$/);
  assert.notEqual(storageKey('user-1'), storageKey('user-2'));
});

test('the hole is clipped to the overlay and dropped when barely visible', () => {
  const bounds = { x: 0, y: 20, width: 390, height: 800 };
  assert.deepEqual(visibleHole({ x: 10, y: 120, width: 100, height: 50 }, bounds), { x: 10, y: 100, width: 100, height: 50 });
  assert.deepEqual(visibleHole({ x: 10, y: 790, width: 100, height: 100 }, bounds), { x: 10, y: 770, width: 100, height: 30 });
  assert.equal(visibleHole({ x: 10, y: 810, width: 100, height: 100 }, bounds), null);
  assert.equal(visibleHole(null, bounds), null);
});

test('the card sits next to the control with its arrow on it, and stays on screen', () => {
  const bounds = { width: 360, height: 730 }, card = { width: 336, height: 180 };
  const below = placeCard({ x: 30, y: 220, right: 190, bottom: 280 }, bounds, card, null);
  assert.equal(below.top, 294);
  assert.equal(below.arrow, 'top');
  assert.equal(below.left, 12);
  assert.equal(below.arrowX, 98);
  const tabBar = placeCard({ x: 270, y: 650, right: 350, bottom: 720 }, bounds, card, null);
  assert.equal(tabBar.arrow, 'bottom');
  assert.equal(tabBar.top, 650 - 14 - 180);
  assert.equal(tabBar.arrowX, 298);
  const huge = placeCard({ x: 10, y: 100, right: 350, bottom: 600 }, bounds, card, null);
  assert.equal(huge.arrow, null);
  assert.equal(huge.top, 730 - 180 - 12);
  assert.equal(placeCard(null, bounds, card, null).top, (730 - 180) / 2);
  assert.equal(placeCard(null, bounds, card, 500).top, 500);
});

test('only the three close steps are compact, and each targets the sheet close button', () => {
  assert.deepEqual(STEPS.filter(step => step.compact).map(step => step.id), ['dish-close', 'feed-close', 'table-close']);
  for (const step of STEPS.filter(step => step.compact)) {
    assert.equal(step.sheet, true);
    assert.equal(step.target, 'sheet-close');
  }
});
