import rawCatalog from './catalog.json';
import type { Canteen, Dish, Shop } from '../types';

type RawDish = Omit<Dish, 'canteen'>;

type RawCatalog = {
  canteens: Canteen[];
  shops: Shop[];
  dishes: RawDish[];
};

const catalog = rawCatalog as RawCatalog;

export const CANTEENS: Canteen[] = catalog.canteens;
export const SHOPS: Shop[] = catalog.shops;

const canteenMap = new Map<number, Canteen>(CANTEENS.map((c) => [c.id, c]));

export const DISHES: Dish[] = catalog.dishes.map((d) => ({
  ...d,
  canteen: canteenMap.get(d.canteen_id) ?? CANTEENS[0],
}));

export const DISH_MAP = new Map<number, Dish>(DISHES.map((d) => [d.id, d]));

export const DISH_CATEGORIES = [
  'rice',
  'noodle',
  'soup',
  'dumpling',
  'bao',
  'toast',
  'sandwich',
  'burger',
  'wrap',
  'omelet',
  'pancake',
  'snack',
  'drinks',
  'combo',
  'dessert',
  'plate',
] as const;

export type DishCategory = (typeof DISH_CATEGORIES)[number];

const CATALOG_CATEGORY: Record<string, DishCategory> = {
  rice: 'rice',
  combo: 'combo',
  toast: 'toast',
  noodle: 'noodle',
  noodles: 'noodle',
  bao: 'bao',
  mantou: 'bao',
  drinks: 'drinks',
  drink: 'drinks',
  burger: 'burger',
  snack: 'snack',
  omelet: 'omelet',
  submarine: 'sandwich',
  sandwich: 'sandwich',
  dumpling: 'dumpling',
  wrap: 'wrap',
  soup: 'soup',
  pancake: 'pancake',
  dessert: 'dessert',
};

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

const TAG_MAP: Record<string, DishCategory> = {
  rice: 'rice',
  noodles: 'noodle',
  soup: 'soup',
};

export function dishCategory(dish: { name: string; description?: string | null; tags?: readonly string[] }): DishCategory {
  const field = /Category:\s*([A-Za-z ]+?)\s*(\||$)/.exec(dish.description ?? '');
  const fromCatalog = field && CATALOG_CATEGORY[field[1].trim().toLowerCase()];
  if (fromCatalog) return fromCatalog;
  const cleanName = dish.name.replace(/^\[[^\]]*\]\s*/, '');
  for (const [pattern, category] of KEYWORDS) {
    if (pattern.test(cleanName)) return category;
  }
  for (const tag of dish.tags ?? []) {
    if (TAG_MAP[tag]) return TAG_MAP[tag];
  }
  return 'plate';
}

const VENDOR_SHOP: Record<string, number> = {
  'Sandwich Express': 2101,
  'Li Ze Japanese Cuisine': 2102,
  'Han Zhan Hot Pot': 2103,
  'Yi Chuan Xiang': 2104,
  'Xiang Ling': 2105,
  'Rong Cheng Wu Wontons': 2106,
  'Lian Hao': 2107,
  Ginzeng: 2108,
  'Cho Sen': 2109,
  'Fan Bing Bing Handmade Desserts': 2110,
  'A Hua Soup-Braised Food': 2111,
  'Four Seas Dragon': 2112,
};

export function shopPhotoUrlForDish(name: string): string | null {
  const vendor = /^\[([^\]]+)\]/.exec(name)?.[1];
  const id = vendor ? VENDOR_SHOP[vendor] : undefined;
  return id ? `/assets/catalog/shops/${id}.jpg` : null;
}

export function dishPhotoUrl(dish: { id: number; has_photo?: boolean }): string | null {
  return dish.has_photo ? `/assets/catalog/dishes/${dish.id}.jpg` : null;
}

export function dishArtUrl(dish: { name: string; description?: string | null; tags?: readonly string[] }): string {
  return `/assets/dishes/${dishCategory(dish)}.png`;
}

export function cleanLabel(text: string): string {
  return text.replace(/^\[DEMO\]\s*/, '');
}

const WEEKDAY_KEYS = ['sun', 'mon', 'tue', 'wed', 'thu', 'fri', 'sat'] as const;

export function getTaiwanNowParts(now = new Date()) {
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Taipei',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    weekday: 'short',
    hour: 'numeric',
    minute: 'numeric',
    hour12: false,
  }).formatToParts(now);
  const get = (t: string) => parts.find((p) => p.type === t)?.value ?? '';
  const hour = Number(get('hour')) % 24;
  const minute = Number(get('minute'));
  const dateStr = `${get('year')}-${get('month')}-${get('day')}`;
  const weekdayIndex = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(get('weekday'));
  return {
    dateStr,
    hour,
    minute,
    totalMinutes: hour * 60 + minute,
    weekdayKey: WEEKDAY_KEYS[weekdayIndex >= 0 ? weekdayIndex : 1],
    weekdayShort: get('weekday'),
  };
}

export function shopStatus(shop: Shop, now = new Date()): { hoursText: string | null; openNow: boolean | null } {
  if (!shop.hours) return { hoursText: null, openNow: null };
  const tw = getTaiwanNowParts(now);
  const spec = shop.hours[tw.weekdayKey];
  if (!spec) return { hoursText: null, openNow: null };
  if (spec.toLowerCase() === 'closed') return { hoursText: 'Closed today', openNow: false };
  const ranges = spec.split(',').map((s) => s.trim());
  let openNow = false;
  for (const r of ranges) {
    const m = /^(\d{2}):(\d{2})-(\d{2}):(\d{2})$/.exec(r);
    if (!m) continue;
    const start = Number(m[1]) * 60 + Number(m[2]);
    const end = Number(m[3]) * 60 + Number(m[4]);
    if (tw.totalMinutes >= start && tw.totalMinutes <= end) {
      openNow = true;
      break;
    }
  }
  return { hoursText: spec.replace(',', ', '), openNow };
}
