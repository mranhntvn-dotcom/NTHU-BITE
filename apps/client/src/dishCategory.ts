/**
 * Pick the illustration category for a catalog dish without a schema change.
 * Order: the catalog's "Category: x" description field, then name keywords, then tags,
 * then the plate fallback. See docs/features/SHARED-BRUTAL-UI.md section 3.
 */
export const DISH_CATEGORIES = [
  'rice', 'noodle', 'soup', 'dumpling', 'bao', 'toast', 'sandwich', 'burger', 'wrap',
  'omelet', 'pancake', 'snack', 'drinks', 'combo', 'dessert', 'plate',
] as const;
export type DishCategory = typeof DISH_CATEGORIES[number];

type DishLike = { name: string; description?: string | null; tags?: readonly string[] };

/** Catalog category names (Food owner's campus import) mapped to illustrations. */
const CATALOG: Record<string, DishCategory> = {
  rice: 'rice', combo: 'combo', toast: 'toast', noodle: 'noodle', noodles: 'noodle', bao: 'bao',
  mantou: 'bao', drinks: 'drinks', drink: 'drinks', burger: 'burger', snack: 'snack',
  omelet: 'omelet', submarine: 'sandwich', sandwich: 'sandwich', dumpling: 'dumpling',
  wrap: 'wrap', soup: 'soup', pancake: 'pancake', dessert: 'dessert',
};

/** Checked in order; the first matching keyword wins. */
const KEYWORDS: [RegExp, DishCategory][] = [
  [/\+|\bcombo\b|\bset meal\b/i, 'combo'],
  [/\b(noodles?|ramen|udon|pho|vermicelli|spaghetti|pasta)\b/i, 'noodle'],
  [/\b(dumplings?|wontons?|potstickers?|gyoza|xiaolongbao)\b/i, 'dumpling'],
  [/\b(bao|buns?|mantou)\b/i, 'bao'],
  [/\b(sandwich|sub|submarine|panini)\b/i, 'sandwich'],
  [/\bburgers?\b/i, 'burger'],
  [/\b(wraps?|burrito|spring rolls?|tortilla)\b/i, 'wrap'],
  [/\b(omelet(te)?|egg pancake)\b/i, 'omelet'],
  [/\b(pancakes?|waffles?|crepes?)\b/i, 'pancake'],
  [/\btoast\b/i, 'toast'],
  [/\b(soup|stew|hot ?pot|broth)\b/i, 'soup'],
  [/\b(tea|coffee|latte|juice|milk|smoothie|soda|drink|lemonade|boba)\b/i, 'drinks'],
  [/\b(pudding|cake|dessert|ice cream|shaved ice|tofu pudding|mochi)\b/i, 'dessert'],
  [/\b(nuggets?|fries|fried chicken|popcorn chicken|snacks?|chips|tempura)\b/i, 'snack'],
  [/\b(rice|curry|bento|bowl|donburi|risotto)\b/i, 'rice'],
];

const TAGS: Record<string, DishCategory> = { rice: 'rice', noodles: 'noodle', soup: 'soup' };

export function dishCategory(dish: DishLike): DishCategory {
  const field = /Category:\s*([A-Za-z ]+?)\s*(\||$)/.exec(dish.description ?? '');
  const fromCatalog = field && CATALOG[field[1].trim().toLowerCase()];
  if (fromCatalog) return fromCatalog;
  const name = dish.name.replace(/^\[[^\]]*\]\s*/, '');
  for (const [pattern, category] of KEYWORDS) if (pattern.test(name)) return category;
  for (const tag of dish.tags ?? []) if (TAGS[tag]) return TAGS[tag];
  return 'plate';
}
