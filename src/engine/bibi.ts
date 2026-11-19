import { DISHES } from '../data/catalog';
import type { Diet, Dish, PreferenceTag } from '../types';

export type UnsupportedConstraint = 'allergens' | 'spice' | 'texture' | 'nutrition' | 'location' | 'unrecognized';

export type BibiIntent = {
  diet: Diet;
  min_price_twd: number | null;
  max_price_twd: number | null;
  min_protein_g: number | null;
  tag: PreferenceTag | null;
  query: string;
  prefer: string[];
  avoid: string[];
  order: 'best_match' | 'price_asc' | 'random';
  unsupported_constraints: UnsupportedConstraint[];
};

export type BibiSearchResult = {
  intent: BibiIntent;
  dishes: Dish[];
  reasons: string[][];
  total: number;
};

const UNSUPPORTED_PATTERNS: [Exclude<UnsupportedConstraint, 'unrecognized'>, RegExp][] = [
  ['allergens', /\b(allerg\w*|peanuts?|nuts?|gluten|lactose|dairy|shellfish|sesame)\b/i],
  ['spice', /\b(spic\w*|chill?i|heat)\b/i],
  ['texture', /\b(soft|crunchy|crispy|chewy|texture)\b/i],
  ['nutrition', /\b(calories?|kcal|low[- ]carb|low[- ]fat|healthy|high[- ]protein)\b/i],
  ['location', /\b(near|nearby|closest|open now|walking|delivery)\b/i],
];

const BUDGET_RE = /\b(under|less than|below|up to|at most|max(?:imum)?|budget(?:\s+(?:of|is))?(?:\s+(?:around|about))?)\s*(?:nt\$\s*|twd\s*|\$\s*)?(\d+)(?![\d.])(?:\s*(?:twd|dollars?))?/gi;
const RANGE_RE = /\b(between\s+)?(?:nt\$|\$)?\s*(\d+)\s*(?:twd|dollars?|nt\b)?\s*(?:-|\u2013|\u2014|to|and)\s*(?:nt\$|\$)?\s*(\d+)(?:\s*(?:twd|dollars?|nt\b))?/gi;
const PROTEIN_RE = /\bat least\s+(\d+)(?![\d.])\s*g(?:rams?)?\s+(?:of\s+)?protein\b/gi;
const MEAT_WORDS = ['chicken', 'beef', 'pork', 'duck', 'lamb'];
const LITERAL_WORDS = [...MEAT_WORDS, 'fish', 'salmon', 'shrimp', 'braised', 'grilled'];
const FILLER = new Set([
  'random', 'anything', 'something', 'food', 'foods', 'meal', 'meals', 'dish', 'dishes',
  'a', 'an', 'the', 'please', 'for', 'with', 'and', 'to', 'eat', 'some', 'like', 'want',
  'today', 'tonight', 'lunch', 'dinner', 'breakfast', 'really', 'good', 'nice', 'tasty',
  'delicious', 'hungry', 'craving', 'crave', 'feel', 'feeling', 'i', 'me', 'my', 'in', 'of',
  'on', 'at', 'is', 'it', 'have', 'get', 'find', 'what', 'can', 'could', 'would', 'should',
  'recommend', 'suggest', 'cheap', 'cheapest', 'affordable', 'bowl', 'plate', 'any', 'or', 'but',
]);

export function parseBibiIntent(prompt: string): BibiIntent {
  let remaining = prompt.toLowerCase().replace(/\u2019/g, "'");
  const unsupported: UnsupportedConstraint[] = [];
  for (const [key, pattern] of UNSUPPORTED_PATTERNS) {
    if (pattern.test(remaining)) {
      unsupported.push(key);
      remaining = remaining.replace(new RegExp(pattern.source, 'gi'), ' ');
    }
  }

  const avoid: string[] = [];
  const negMatch = /\b(?:not|no|don't|dont|do not|without|avoid|too)\b([^.;!?]{0,40})/gi;
  let m: RegExpExecArray | null;
  while ((m = negMatch.exec(prompt.toLowerCase())) !== null) {
    const words = m[1].match(/\b(spicy|chill?i|oily|greasy|fried)\b/g) ?? [];
    for (const w of words) {
      const norm = w === 'oily' || w === 'greasy' ? 'fried' : w;
      if (!avoid.includes(norm)) avoid.push(norm);
    }
  }
  if (avoid.length) {
    remaining = remaining.replace(/\b(not|no|don't|dont|do not|without|avoid|too|fried|oily|greasy)\b/g, ' ');
  } else if (/\b(no|not|without|except|avoid|free)\b/.test(remaining)) {
    unsupported.push('unrecognized');
  }

  const prefer: string[] = [];
  if (/\b(meat|meaty)\b/.test(remaining)) {
    prefer.push(...MEAT_WORDS);
    remaining = remaining.replace(/\b(meat|meaty)\b/g, ' ');
  }
  const litRe = new RegExp(`\\b(${LITERAL_WORDS.join('|')})\\b`, 'g');
  while ((m = litRe.exec(remaining)) !== null) {
    if (!prefer.includes(m[1]) && prefer.length < 5) prefer.push(m[1]);
  }

  const lows: number[] = [];
  const highs: number[] = [];
  remaining = remaining.replace(RANGE_RE, (full, _b, loStr, hiStr) => {
    const lo = Number(loStr);
    const hi = Number(hiStr);
    if (/\$|\btwd\b|\bdollars?\b|\bnt\b|\bbetween\b|\bbudget\b|\bprice\b/i.test(full)) {
      if (lo >= 1 && lo <= hi && hi <= 3000) {
        lows.push(lo);
        highs.push(hi);
      }
      return ' ';
    }
    return full;
  });

  remaining = remaining.replace(BUDGET_RE, (_full, head, numStr) => {
    const raw = Number(numStr);
    const amount = raw - (['under', 'less than', 'below'].includes(head.toLowerCase()) ? 1 : 0);
    if (amount >= 1 && amount <= 3000) highs.push(amount);
    else unsupported.push('unrecognized');
    return ' ';
  });

  const proteins: number[] = [];
  remaining = remaining.replace(PROTEIN_RE, (_full, numStr) => {
    const p = Number(numStr);
    if (p >= 1 && p <= 300) proteins.push(p);
    else unsupported.push('nutrition');
    return ' ';
  });

  let diet: Diet = 'any';
  if (/\bvegan\b/.test(remaining)) diet = 'vegan';
  else if (/\bvegetarian\b/.test(remaining)) diet = 'vegetarian';
  remaining = remaining.replace(/\b(vegan|vegetarian)\b/g, ' ');

  const tagMatches = remaining.match(/\b(rice|noodles|soup|light|comfort)\b/g) ?? [];
  const uniqueTags = [...new Set(tagMatches)] as PreferenceTag[];
  remaining = remaining.replace(/\b(rice|noodles|soup|light|comfort)\b/g, ' ');
  if (uniqueTags.length > 1) unsupported.push('unrecognized');

  let order: BibiIntent['order'] = 'best_match';
  if (/\b(random|surprise me)\b/.test(remaining)) order = 'random';
  else if (/\bcheapest\b/.test(remaining)) order = 'price_asc';

  remaining = remaining
    .replace(/\b(surprise me|i want|i would like|show me|find me|new|different)\b/g, ' ')
    .replace(/\b(taiwan|taiwanese|traditional)\b/g, ' ');

  const rawWords = remaining.match(/[a-z][a-z'-]*/g) ?? [];
  const leftover = rawWords.filter((w) => !FILLER.has(w));
  const query = leftover.slice(0, 4).join(' ').slice(0, 100);

  return {
    diet,
    min_price_twd: lows.length ? Math.max(...lows) : null,
    max_price_twd: highs.length ? Math.min(...highs) : null,
    min_protein_g: proteins.length ? Math.max(...proteins) : null,
    tag: uniqueTags.length === 1 ? uniqueTags[0] : null,
    query,
    prefer: prefer.slice(0, 5),
    avoid: avoid.slice(0, 5),
    order,
    unsupported_constraints: [...new Set(unsupported)],
  };
}

const NON_MEAL_CATEGORY = /Category:\s*(drinks?|snack|dessert)\b/i;

export function searchBibi(prompt: string, limit = 6): BibiSearchResult {
  const intent = parseBibiIntent(prompt);
  if (intent.unsupported_constraints.includes('allergens')) {
    return { intent, dishes: [], reasons: [], total: 0 };
  }

  let candidates = DISHES.filter((d) => {
    if (!d.available) return false;
    if (intent.diet === 'vegan' && d.diet !== 'vegan') return false;
    if (intent.diet === 'vegetarian' && d.diet === 'omnivore') return false;
    if (intent.min_price_twd != null && d.price_twd < intent.min_price_twd) return false;
    if (intent.max_price_twd != null && d.price_twd > intent.max_price_twd) return false;
    if (intent.min_protein_g != null && (d.protein_g == null || d.protein_g < intent.min_protein_g)) return false;
    if (intent.tag && !d.tags.includes(intent.tag)) {
      const text = `${d.name} ${d.description}`.toLowerCase();
      if (!text.includes(intent.tag === 'noodles' ? 'noodle' : intent.tag)) return false;
    }
    if (intent.query) {
      const hay = `${d.name} ${d.description} ${d.canteen.name}`.toLowerCase();
      const terms = intent.query.split(/\s+/).filter(Boolean);
      if (!terms.every((t) => hay.includes(t))) return false;
    }
    return true;
  });

  if (intent.tag !== 'light') {
    const meals = candidates.filter((d) => !NON_MEAL_CATEGORY.test(d.description));
    if (meals.length > 0) candidates = meals;
  }

  const total = candidates.length;
  let picked: Dish[] = [];

  if (intent.order === 'random') {
    const shuffled = [...candidates];
    for (let i = shuffled.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
    }
    picked = shuffled.slice(0, limit);
  } else if (intent.order === 'price_asc') {
    picked = [...candidates].sort((a, b) => a.price_twd - b.price_twd || a.id - b.id).slice(0, limit);
  } else {
    const scored = candidates.map((d) => {
      const hay = `${d.name} ${d.description}`.toLowerCase();
      let score = d.has_photo ? 1.5 : 0;
      if (d.kcal != null) score += 0.5;
      for (const p of intent.prefer) if (hay.includes(p)) score += 2;
      for (const a of intent.avoid) if (hay.includes(a)) score -= 2.5;
      if (intent.max_price_twd != null) {
        score += Math.max(0, 1 - d.price_twd / Math.max(intent.max_price_twd, 1));
      } else {
        score += Math.max(0, (160 - d.price_twd) / 160);
      }
      return { dish: d, score };
    });
    scored.sort((a, b) => b.score - a.score || a.dish.price_twd - b.dish.price_twd);
    picked = scored.slice(0, limit).map((s) => s.dish);
  }

  const reasons = picked.map((d) => {
    const list: string[] = [];
    if (intent.max_price_twd != null) list.push(`NT$ ${d.price_twd} <= ${intent.max_price_twd}`);
    if (d.diet !== 'omnivore') list.push(d.diet);
    if (d.protein_g != null && d.protein_g >= 25) list.push(`${d.protein_g}g protein`);
    if (d.kcal != null) list.push(`${d.kcal} kcal`);
    if (list.length === 0 && d.tags.length > 0) list.push(d.tags[0]);
    return list.slice(0, 2);
  });

  return { intent, dishes: picked, reasons, total };
}
