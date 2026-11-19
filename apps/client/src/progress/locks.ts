/** Wardrobe locks from GET /progress/collection (keys are `item:color`). Pure, so node:test covers it. */
import type { CollectionItem, Rarity } from '../api/progress';

export type LockInfo = { key: string; rarity: Rarity; unlocked: boolean; text: string; price: number | null;
  progress: number | null; target: number | null; label: string };

/** Backend rarity strings may be capitalized ("Epic"); the client uses lower case. */
export function normalizeRarity(value: string | null | undefined): Rarity {
  const v = (value ?? 'common').toLowerCase();
  return v === 'rare' || v === 'epic' || v === 'legendary' || v === 'seasonal' ? v : 'common';
}

export function lockMap(items: CollectionItem[] | undefined | null): Map<string, LockInfo> {
  const map = new Map<string, LockInfo>();
  for (const item of items ?? []) {
    const key = item.key || `${item.item}:${item.color ?? ''}`;
    map.set(key, { key, rarity: normalizeRarity(item.rarity), unlocked: item.unlocked, text: item.rule.text,
      price: item.price_coins, progress: item.rule.progress, target: item.rule.target, label: item.label });
  }
  return map;
}

/** Locks for one item's colorways, keyed by color id (for the Studio swatch row). */
export function colorLocks(map: Map<string, LockInfo>, itemId: string) {
  const out: Record<string, LockInfo> = {};
  for (const [key, info] of map) {
    const [item, color] = key.split(':');
    if (item === itemId && color) out[color] = info;
  }
  return out;
}

/** Locked keys the draft is wearing; saving is blocked while any remain. */
export function wornLocked(map: Map<string, LockInfo>, worn: { item: string; color: string }[]) {
  return worn.map(w => map.get(`${w.item}:${w.color}`)).filter((info): info is LockInfo => !!info && !info.unlocked);
}
