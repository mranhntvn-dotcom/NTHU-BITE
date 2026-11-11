export type FoodPreferences = {
  canteen_ids: number[]; shop_ids: number[]; dish_ids: number[]; tags: string[]; dietary: string[];
};
export type MatchingCard = {
  user_id: string; display_name: string; age: number; bio: string;
  photo_path: string | null; preferences: FoodPreferences;
};
export type MatchingProfile = MatchingCard & {
  birth_date: string | null; gender: string; preferred_gender: string; min_age: number; max_age: number;
};
export type MatchingInput = {
  age: number; birth_date?: string | null; gender: string; preferred_gender: string;
  min_age: number; max_age: number; bio: string; photo_base64?: string; preferences: FoodPreferences;
};
export type MatchingCatalog = {
  canteens: { id: number; name: string }[];
  shops: { id: number; name: string; canteen_id: number }[];
  dishes: { id: number; name: string; canteen_id: number; tags: string[] }[]; tags: string[];
};
export type QueueState = { status: 'idle' | 'searching' | 'expired' | 'matched';
  expires_at?: number | null; conversation_id?: string | null; connection_id?: string | null; common?: string[] };
export type Conversation = {
  id: string; swipe_match_id?: string | null; photo_path?: string | null; kind: 'direct' | 'group'; name: string; owner_id: string; unread: number;
  members: { user_id: string; display_name: string; avatar_path?: string | null; role: 'owner' | 'admin' | 'member' }[];
  matching_card: MatchingCard | null; common: string[]; connection_status: 'active' | 'friends' | 'ended';
  streak: { count: number; state: string; last_credit_at: number | null } | null;
};
export type ChatMessage = {
  id: number; kind: 'text' | 'dish' | 'shop' | 'meal' | 'bibi' | 'unavailable'; text: string;
  sender_id: string | null; sender_name: string; reference_id: string | null;
  client_key: string | null; created_at: number;
};
export type MessagePage = { items: ChatMessage[]; next_cursor: number | null };
export type MessageInput = { client_key: string; kind?: 'text' | 'dish' | 'shop'; text: string; reference_id?: number };
export type BibiActivity = {
  id: string; host: string; template: { id: string; category: 'ice' | 'play' | 'meal'; text: string; level: string; tag: string | null };
  status: 'active' | 'revealed' | 'cancelled' | 'expired'; answered: boolean; answered_count: number;
  participant_count: number; expires_at: number; turn_user_id: string | null;
  answers: { user_id: string; display_name: string; answer: string; dish_id?: number | null; dish_name?: string | null }[];
};
export type MealProposal = {
  client_key: string; canteen_id: number; shop_id?: number; dish_id?: number;
  scheduled_at: number; timezone: string; note: string; previous_id?: string;
};
export type MealEvent = {
  id: string; creator_id?: string | null; status: string; revision?: number | null; previous_id?: string | null;
  canteen_id?: number | null; canteen_name?: string | null; shop_id?: number | null; shop_name?: string | null;
  dish_id?: number | null; scheduled_at?: number | null; timezone?: string | null; note: string;
  attendees: { user_id: string; display_name: string; rsvp: string; confirmed_at: number | null }[];
  credited?: { scope: string; attendees: string[] }[];
};
export type GroupInvitation = { id: string; name: string; inviter_name: string };
export type Reconnection = { user_id: string; display_name: string; consent: string };
export type ConnectionCounts = { friends: number; followers: number; following: number };

export type DiscoverySettings = {
  enabled: boolean; meal_slots: number[]; budget: [number, number] | null;
  intent: 'open' | 'long_term' | 'casual'; consented_at?: number | null;
};
export type Candidate = MatchingCard & { common: string[] };
export type CandidatePage = { items: Candidate[]; next_cursor: string | null; ranking_version: string };
export type MatchPage = { items: Conversation[]; next_cursor: string | null };
export type SwipeResult = { status: 'saved' | 'matched'; conversation_id: string | null };

// Retain this key with a failed request, then generate a new one after success.
export function requestKey(): string {
  return globalThis.crypto?.randomUUID?.() ?? Date.now().toString(36) + '-' + Math.random().toString(36).slice(2);
}
