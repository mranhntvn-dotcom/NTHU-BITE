import { DISHES } from '../data/catalog';
import type { DaySlot, Diet, Dish, Plan, PlannerMode, PreferenceTag } from '../types';

const NON_MEAL = /\b(drinks?|addon|dessert|snack)\b/i;
const BREAKFAST_FOOD = /\b(toast|sandwich|submarine|burger|omelet|pancake|bao|mantou|congee|bread|wrap)\b/i;
const MAIN_FOOD = /\b(rice|noodles?|pasta|curry|soup|dumplings?|combo|salad)\b/i;

const SLOT_KCAL_SHARE: Record<DaySlot, number> = { breakfast: 0.25, lunch: 0.4, dinner: 0.35 };
const WEIGHTS: Record<PlannerMode, [number, number, number]> = {
  balanced: [0.45, 0.35, 0.2],
  budget: [0.25, 0.15, 0.6],
  nutrition: [0.25, 0.65, 0.1],
  calories: [0.7, 0.2, 0.1],
  survival: [0.15, 0.15, 0.7],
};

function vendorOf(dish: Dish): string {
  const m = /^\[([^\]]+)\]/.exec(dish.name);
  return m ? m[1] : String(dish.canteen_id);
}

function categoryText(dish: Dish): string {
  const m = /Category:\s*([A-Za-z ]+)/.exec(dish.description);
  return (m ? m[1] : dish.name).toLowerCase();
}

function slotFit(dish: Dish, slot: DaySlot): number {
  const cat = categoryText(dish);
  if (slot === 'breakfast') {
    if (BREAKFAST_FOOD.test(cat) || BREAKFAST_FOOD.test(dish.name)) return 0.65;
    if (MAIN_FOOD.test(cat)) return -0.3;
    return 0;
  }
  if (MAIN_FOOD.test(cat) || dish.tags.some((t) => t === 'rice' || t === 'noodles' || t === 'soup')) return 0.25;
  if (BREAKFAST_FOOD.test(cat)) return -0.35;
  return 0;
}

function relevance(dish: Dish, mode: PlannerMode, mealKcal: number): number {
  const [fitW, proteinW, valueW] = WEIGHTS[mode];
  const fit = dish.kcal == null ? 0.5 : Math.exp(-(((dish.kcal - mealKcal) / (0.35 * mealKcal)) ** 2));
  const protein = dish.protein_g == null ? 0.5 : Math.min(dish.protein_g / 35, 1);
  const value = dish.kcal == null ? 0.5 : Math.min(dish.kcal / Math.max(dish.price_twd, 1) / 10, 1);
  return fitW * fit + proteinW * protein + valueW * value;
}

export type PlannerInput = {
  budget_twd: number;
  slots: DaySlot[];
  diet: Diet;
  preferred_tags: PreferenceTag[];
  canteen_id?: number;
  mode: PlannerMode;
  target_kcal?: number;
};

export type PlannerOutput = {
  options: Plan[];
  no_match_reason: string | null;
};

export function generatePlans(input: PlannerInput): PlannerOutput {
  const { budget_twd, slots, diet, preferred_tags, canteen_id, mode, target_kcal } = input;
  const meals = slots.length;
  if (meals < 1 || meals > 3) {
    return { options: [], no_match_reason: 'Choose 1 to 3 meal slots.' };
  }

  const eligible = DISHES.filter((d) => {
    if (!d.available || d.price_twd > budget_twd) return false;
    if (canteen_id && d.canteen_id !== canteen_id) return false;
    if (diet === 'vegan' && d.diet !== 'vegan') return false;
    if (diet === 'vegetarian' && d.diet === 'omnivore') return false;
    const cat = categoryText(d);
    if (NON_MEAL.test(cat)) return false;
    return true;
  });

  if (eligible.length < meals) {
    return {
      options: [],
      no_match_reason: 'Not enough matching dishes fit this canteen, diet, and budget.',
    };
  }

  const defaultTargetKcal = target_kcal ?? 650 * meals;
  const totalShare = slots.reduce((s, slot) => s + SLOT_KCAL_SHARE[slot], 0);
  const prefs = new Set<string>(preferred_tags);

  type State = { score: number; matches: number; ids: number[]; dishes: Dish[] };
  let states = new Map<number, State>();
  states.set(0, { score: 0, matches: 0, ids: [], dishes: [] });

  for (const slot of slots) {
    const slotKcal = (defaultTargetKcal * SLOT_KCAL_SHARE[slot]) / totalShare;
    const scored = eligible.map((d) => {
      const tagMatches = d.tags.filter((t) => prefs.has(t)).length;
      const s = tagMatches + relevance(d, mode, slotKcal) + slotFit(d, slot);
      return { dish: d, score: s, tagMatches };
    });
    scored.sort((a, b) => b.score - a.score || a.dish.price_twd - b.dish.price_twd);
    const topPool = scored.slice(0, 75);
    const cheapPool = [...scored].sort((a, b) => a.dish.price_twd - b.dish.price_twd).slice(0, 35);
    const poolMap = new Map<number, (typeof scored)[number]>();
    for (const item of [...topPool, ...cheapPool]) poolMap.set(item.dish.id, item);
    const pool = [...poolMap.values()];

    const nextStates = new Map<number, State>();
    for (const [cost, prev] of states.entries()) {
      for (const cand of pool) {
        const newCost = cost + cand.dish.price_twd;
        if (newCost > budget_twd || prev.ids.includes(cand.dish.id)) continue;
        const repeatPenalty = prev.dishes.some((pd) => vendorOf(pd) === vendorOf(cand.dish)) ? 0.3 : 0;
        const nextScore = prev.score + cand.score - repeatPenalty;
        const nextMatches = prev.matches + cand.tagMatches;
        const nextIds = [...prev.ids, cand.dish.id];
        const nextDishes = [...prev.dishes, cand.dish];

        const existing = nextStates.get(newCost);
        if (!existing || isBetter(nextScore, nextDishes, existing.score, existing.dishes, mode, defaultTargetKcal)) {
          nextStates.set(newCost, { score: nextScore, matches: nextMatches, ids: nextIds, dishes: nextDishes });
        }
      }
    }
    states = nextStates;
    if (states.size === 0) break;
  }

  if (states.size === 0) {
    return {
      options: [],
      no_match_reason: `No ${meals}-meal combo fits inside NT$ ${budget_twd}. Try raising the budget or selecting fewer meals.`,
    };
  }

  const plans: { plan: Plan; smart: number }[] = [];
  for (const [total_twd, st] of states.entries()) {
    const sumNum = (fn: (d: Dish) => number | null) => {
      const vals = st.dishes.map(fn).filter((v): v is number => v != null);
      return vals.length ? Math.round(vals.reduce((a, b) => a + b, 0) * 10) / 10 : null;
    };
    const total_kcal = sumNum((d) => d.kcal);
    const total_protein_g = sumNum((d) => d.protein_g);
    const total_carb_g = sumNum((d) => d.carb_g);
    const total_fat_g = sumNum((d) => d.fat_g);
    const remaining_twd = budget_twd - total_twd;
    const modeDesc: Record<PlannerMode, string> = {
      balanced: `Balanced variety across ${slots.length} meal${slots.length > 1 ? 's' : ''}, leaving NT$ ${remaining_twd} under budget.`,
      budget: `Cost-first selection keeping NT$ ${remaining_twd} unspent from your NT$ ${budget_twd} budget.`,
      nutrition: `Protein-focused lineup${total_protein_g != null ? ` (~${total_protein_g}g protein)` : ''} within NT$ ${budget_twd}.`,
      calories: `Targeted near ${defaultTargetKcal} kcal${total_kcal != null ? ` (${total_kcal} kcal catalog sum)` : ''}.`,
      survival: `High energy-per-dollar value within NT$ ${budget_twd}.`,
    };
    plans.push({
      smart: st.score,
      plan: {
        dishes: st.dishes,
        total_twd,
        remaining_twd,
        preference_matches: st.matches,
        explanation: modeDesc[mode],
        total_kcal: total_kcal != null ? Math.round(total_kcal) : null,
        total_protein_g,
        total_carb_g,
        total_fat_g,
        mode,
        meal_slots: [...slots],
      },
    });
  }

  plans.sort((a, b) => {
    if (mode === 'budget') return a.plan.total_twd - b.plan.total_twd || b.smart - a.smart;
    if (mode === 'nutrition') return (b.plan.total_protein_g ?? 0) - (a.plan.total_protein_g ?? 0) || b.smart - a.smart;
    if (mode === 'calories') {
      const da = Math.abs((a.plan.total_kcal ?? defaultTargetKcal) - defaultTargetKcal);
      const db = Math.abs((b.plan.total_kcal ?? defaultTargetKcal) - defaultTargetKcal);
      return da - db || b.smart - a.smart;
    }
    if (mode === 'survival') {
      const ra = (a.plan.total_kcal ?? 1) / Math.max(a.plan.total_twd, 1);
      const rb = (b.plan.total_kcal ?? 1) / Math.max(b.plan.total_twd, 1);
      return rb - ra || b.smart - a.smart;
    }
    return b.smart - a.smart || a.plan.total_twd - b.plan.total_twd;
  });

  // Pick up to 3 distinct dish sets so options feel meaningfully different
  const picked: Plan[] = [];
  const seenSets = new Set<string>();
  for (const item of plans) {
    const key = [...item.plan.dishes.map((d) => d.id)].sort((x, y) => x - y).join(',');
    if (seenSets.has(key)) continue;
    // Avoid returning near-identical options that share all dishes except 1 when we have plenty
    if (picked.length > 0 && picked.some((p) => p.dishes.every((pd, idx) => pd.id === item.plan.dishes[idx]?.id))) {
      continue;
    }
    seenSets.add(key);
    picked.push(item.plan);
    if (picked.length >= 3) break;
  }

  return { options: picked, no_match_reason: null };
}

function isBetter(
  newScore: number,
  newDishes: Dish[],
  oldScore: number,
  oldDishes: Dish[],
  mode: PlannerMode,
  targetKcal: number
): boolean {
  if (mode === 'nutrition') {
    const np = newDishes.reduce((s, d) => s + (d.protein_g ?? 0), 0);
    const op = oldDishes.reduce((s, d) => s + (d.protein_g ?? 0), 0);
    if (Math.abs(np - op) > 0.1) return np > op;
  } else if (mode === 'calories') {
    const nk = newDishes.reduce((s, d) => s + (d.kcal ?? 0), 0);
    const ok = oldDishes.reduce((s, d) => s + (d.kcal ?? 0), 0);
    const nd = Math.abs(nk - targetKcal);
    const od = Math.abs(ok - targetKcal);
    if (nd !== od) return nd < od;
  } else if (mode === 'survival') {
    const nk = newDishes.reduce((s, d) => s + (d.kcal ?? 0), 0);
    const ok = oldDishes.reduce((s, d) => s + (d.kcal ?? 0), 0);
    const nc = newDishes.reduce((s, d) => s + d.price_twd, 0);
    const oc = oldDishes.reduce((s, d) => s + d.price_twd, 0);
    if (nk / Math.max(nc, 1) !== ok / Math.max(oc, 1)) {
      return nk / Math.max(nc, 1) > ok / Math.max(oc, 1);
    }
  }
  return newScore > oldScore;
}
