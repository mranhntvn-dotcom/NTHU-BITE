/** Progression contract v1 (docs/features/SHARED-PROGRESSION.md section 6). All rewards are server-side. */
export type Rarity = 'common' | 'rare' | 'epic' | 'legendary' | 'seasonal';
export type Unlock = { key: string; label: string; rarity: Rarity; source_text: string };
export type ProgressMe = {
  level: number; xp: number; xp_into_level: number; xp_for_next_level: number; coins: number;
  season: { id: string; xp: number; tier: number };
  stamps: { dishes: number; venues: number; gold: number };
  collection: { unlocked: number; total: number };
  unseen_unlocks: Unlock[];
  daily: { claimed_today: boolean; day: number; coins_today: number };
};
export type ShopItem = {
  key: string; item: string; color: string; label: string; rarity: Rarity; price_coins: number; owned: boolean; icon: string;
};
export type Shop = { date: string; refreshes_at: number; items: ShopItem[] };
export type DailyClaim = { day: number; coins: number; streak: number; next_claim_date: string };
export type QuestStatus = 'active' | 'completed' | 'claimed';
export type Quest = {
  id: string; period: 'daily' | 'weekly'; title: string; description: string;
  progress: number; target: number; status: QuestStatus; reward: { xp: number; coins: number };
};
export type QuestBoard = { daily: Quest[]; weekly: Quest[]; resets: { daily: number; weekly: number } };
export type ClaimResult = {
  quest: Quest; granted: { xp: number; coins: number }; level_before: number; level_after: number; unlocks: Unlock[];
};
export type StampTier = 'none' | 'paper' | 'gold';
export type Milestone = {
  id: string; label: string; progress: number; target: number; reached: boolean;
  reward: { xp: number; unlock_key: string | null };
};
export type StampBook = {
  venues: { canteen_id: number; name: string; tier: StampTier; first_at: number | null }[];
  dishes: { dish_id: number; name: string; canteen_name: string; tier: StampTier; first_at: number | null }[];
  milestones: Milestone[];
};
export type RuleKind = 'default' | 'shop' | 'level' | 'milestone' | 'achievement' | 'streak' | 'season';
export type CollectionItem = {
  key: string; item: string; color: string | null; slot: string; label: string; rarity: Rarity;
  unlocked: boolean; equipped: boolean;
  rule: { kind: RuleKind; text: string; progress: number | null; target: number | null };
  price_coins: number | null;
};
export type Achievement = { id: string; label: string; tier: null | 'bronze' | 'silver' | 'gold'; progress: number; next_target: number | null };
export type LeaderScope = 'friends' | 'faculty' | 'campus';
export type Leaderboard = {
  items: { rank: number; user_id: string; display_name: string; level: number; frame: Rarity | null; xp: number; is_self: boolean }[];
  self_rank: number | null;
};
export type Visibility = {
  show_level: boolean; show_collection: boolean; show_stamps: boolean; show_badges: boolean;
  show_streaks: boolean; leaderboard_opt_in: boolean;
};
export type PublicProgress = {
  level?: number; frame?: Rarity | null; collection?: { unlocked: number; total: number };
  stamps?: { dishes: number; venues: { canteen_id: string; name: string; tier: string }[]; gold: number }; badges?: Achievement[];
  streaks?: { partner_name: string | null; count: number }[];
};

type Request = <T>(path: string, init?: RequestInit) => Promise<T>;
export function createProgressApi(request: Request) {
  const base = '/progress';
  return {
    progressMe: (signal?: AbortSignal) => request<ProgressMe>(base + '/me', { signal }),
    markUnlocksSeen: (keys: string[]) => request<void>(base + '/me/seen', { method: 'POST', body: JSON.stringify({ keys }) }),
    quests: (signal?: AbortSignal) => request<QuestBoard>(base + '/quests', { signal }),
    claimQuest: (id: string) => request<ClaimResult>(base + '/quests/' + encodeURIComponent(id) + '/claim', { method: 'POST' }),
    stamps: (signal?: AbortSignal) => request<StampBook>(base + '/stamps', { signal }),
    collection: (signal?: AbortSignal) => request<{ items: CollectionItem[] }>(base + '/collection', { signal }),
    buyItem: (key: string) => request<{ key: string; coins_left: number }>(base + '/shop/' + encodeURIComponent(key) + '/buy', { method: 'POST' }),
    shop: (signal?: AbortSignal) => request<Shop>(base + '/shop', { signal }),
    claimDaily: () => request<DailyClaim>(base + '/daily/claim', { method: 'POST' }),
    achievements: (signal?: AbortSignal) => request<Achievement[]>(base + '/achievements', { signal }),
    leaderboard: (scope: LeaderScope, period: 'season' | 'all', signal?: AbortSignal) => request<Leaderboard>(
      `${base}/leaderboard?scope=${scope}&period=${period}`, { signal }),
    visibility: (signal?: AbortSignal) => request<Visibility>(base + '/visibility', { signal }),
    saveVisibility: (data: Visibility) => request<Visibility>(base + '/visibility', { method: 'PUT', body: JSON.stringify(data) }),
    publicProgress: (userId: string, signal?: AbortSignal) => request<PublicProgress>(
      base + '/users/' + encodeURIComponent(userId) + '/public', { signal }),
  };
}

/** Rarity order (higher = rarer) and the day/night frame colors from spec section 3. */
export const RARITY_RANK: Record<Rarity, number> = { common: 0, rare: 1, seasonal: 2, epic: 3, legendary: 4 };
export const RARITY_LABEL: Record<Rarity, string> = {
  common: 'Common', rare: 'Rare', epic: 'Epic', legendary: 'Legendary', seasonal: 'Seasonal',
};
