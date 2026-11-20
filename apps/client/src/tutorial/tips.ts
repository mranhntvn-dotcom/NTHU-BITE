// Pure first-visit tip rules: no React Native import, so node --test can load this file.
import type { Progress } from './steps.ts';

export const TIPS = {
  'tip-chat': 'Message anyone on campus. They accept your first message before you can keep chatting.',
  'tip-table-chat': 'Every table has its own chat. It disappears a few hours after the meal.',
  'tip-log-meal': 'Ate something? Log it here to keep your streak and earn XP.',
  'tip-snap': 'Snap your tray right after you eat: photo posts earn more XP.',
  'tip-join-code': 'Got a room code from a friend? Join their table here.',
  'tip-studio': 'Pick clothes per slot. Locked items open with quests, levels or the shop.',
  'tip-quests': 'Finish daily quests for coins. Spend them in the shop (cart icon on your profile).',
  'tip-connections': 'Follow people to see their posts. Friends follow each other.',
} as const;
export type TipId = keyof typeof TIPS;
/** A mounted, focused place that wants to show a tip. `inSheet` tips live inside a sheet and may show over it. */
export type TipRequest = { id: TipId; inSheet?: boolean };

export function tipsKey(userId: string): string {
  return 'nthu-bite.tips.v1.' + userId.replace(/[^A-Za-z0-9._-]/g, '_'); // same character rule as the tour key (SecureStore)
}

export function parseSeen(value: string | null | undefined): TipId[] {
  try {
    const list: unknown = JSON.parse(value ?? '[]');
    return Array.isArray(list) ? list.filter((id): id is TipId => typeof id === 'string' && id in TIPS) : [];
  } catch { return []; }
}

export const serializeSeen = (seen: readonly TipId[]): string => JSON.stringify(seen);
export const markSeen = (seen: readonly TipId[], id: TipId): TipId[] => seen.includes(id) ? [...seen] : [...seen, id];
export const resetSeen = (): TipId[] => [];

/** The one tip to show now: none during the tour, none already seen, none under a sheet that is not its own. */
export function nextTip(progress: Progress, seen: readonly TipId[], requested: readonly TipRequest[], sheetOpen: boolean): TipId | null {
  if (typeof progress === 'number') return null;
  return requested.find(r => !seen.includes(r.id) && (r.inSheet || !sheetOpen))?.id ?? null;
}
