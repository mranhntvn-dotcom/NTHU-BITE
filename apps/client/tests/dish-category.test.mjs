import test from 'node:test';
import assert from 'node:assert/strict';
import { DISH_CATEGORIES, dishCategory } from '../src/dishCategory.ts';

test('the catalog Category field wins over name keywords', () => {
  assert.equal(dishCategory({ name: '[Bistro] Tuna and Fried Egg Sandwich + Milk Tea',
    description: 'Vendor: Bistro | Cuisine: Western | Category: combo' }), 'combo');
  assert.equal(dishCategory({ name: '[Bao So Hard] Brown Sugar',
    description: 'Vendor: Bao So Hard | Cuisine: Taiwanese | Category: mantou' }), 'bao');
  assert.equal(dishCategory({ name: '[Subway] Classic',
    description: 'Cuisine: Western | Category: submarine' }), 'sandwich');
});

test('name keywords cover dishes without a catalog category', () => {
  const cases = {
    'Braised Beef Noodle Soup': 'noodle', 'Pork Dumplings (10 pcs)': 'dumpling',
    'Ham Toast': 'toast', 'Pork Burger': 'burger', 'Chicken Nuggets (6 pcs)': 'snack',
    'Lemon Flavored Drink': 'drinks', 'Three-Cup Chicken Rice Bowl': 'rice',
    'Chinese Omelet (Ham/Pork Floss/Sweet Corn)': 'omelet', 'Tomato Egg Soup': 'soup',
    'Caramel Pudding': 'dessert', 'Chicken Wrap': 'wrap', 'Fluffy Pancake': 'pancake',
  };
  for (const [name, expected] of Object.entries(cases)) assert.equal(dishCategory({ name }), expected, name);
});

test('vendor prefixes in brackets do not leak into keyword matching', () => {
  assert.equal(dishCategory({ name: '[Su Beef Noodles] Mala Beef Flavor Soup with 10 dumplings' }), 'dumpling');
  assert.equal(dishCategory({ name: '[Toast House] Sesame Chicken Rice' }), 'rice');
});

test('tags and the plate fallback handle everything else', () => {
  assert.equal(dishCategory({ name: 'Chef special', tags: ['comfort', 'noodles'] }), 'noodle');
  assert.equal(dishCategory({ name: 'Chef special', tags: ['light'] }), 'plate');
  assert.equal(dishCategory({ name: '' }), 'plate');
  for (const category of ['rice', 'plate', 'combo']) assert.ok(DISH_CATEGORIES.includes(category));
});
