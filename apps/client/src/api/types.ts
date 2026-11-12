import type { AccountPreferences } from './experiences.ts';
/** Contract; compare with the exported docs/openapi.json. */
export type Diet = 'any' | 'vegetarian' | 'vegan';
export type PreferenceTag = 'rice' | 'noodles' | 'soup' | 'light' | 'comfort';
export type SortOption = 'id' | 'price_asc' | 'price_desc' | 'name';
export type Profile = {
  id: string; username: string; display_name: string; bio: string; created_at: number;
  avatar_path?: string | null; is_private?: boolean;
  preferences?: AccountPreferences;
};
export type SessionResponse = {
  access_token: string; token_type: 'bearer'; expires_at: number; user: Profile;
};
export type Credentials = { username: string; password: string };
export type Registration = Credentials;
export type ProfileUpdate = { display_name: string; bio: string };
export type PlannerMode = 'balanced' | 'budget' | 'nutrition' | 'calories' | 'survival';
export type MealSlot = 'breakfast' | 'lunch' | 'dinner' | 'snack';

export type Canteen = {
  id: number; name: string; area: string; description: string; source: string; is_demo: boolean;
  gps_enabled: boolean;
};
export type Shop = {
  id: number; canteen_id: number; name: string; source: string; is_demo: boolean;
  /** e.g. "2F"; null for single-level venues. */
  floor?: string | null;
  /** Today's hours in Taiwan time ("11:00-14:00, 17:00-20:00" or "Closed today"); null when unknown. */
  today_hours?: string | null; open_now?: boolean | null; hours_note?: string | null;
};
export type Dish = {
  id: number; canteen_id: number; name: string; description: string; price_twd: number;
  diet: 'omnivore' | 'vegetarian' | 'vegan'; tags: string[]; available: boolean;
  source: string; is_demo: boolean; canteen: Canteen;
  kcal?: number | null; protein_g?: number | null; carb_g?: number | null; fat_g?: number | null;
};
export type DishPage = { items: Dish[]; total: number; offset: number; limit: number };
export type DishFilters = {
  q?: string; canteen_id?: number; diet?: Diet; min_price_twd?: number;
  max_price_twd?: number; tag?: PreferenceTag; sort_by?: SortOption;
  offset?: number; limit?: number;
};
export type PlannerRequest = {
  budget_twd: number; meals: number; diet: Diet; preferred_tags: PreferenceTag[];
  canteen_id?: number; mode?: PlannerMode; target_kcal?: number;
  /** Named meals; one dish per slot, in this order. Replaces `meals` when given. */
  slots?: DaySlot[];
};
export type DaySlot = 'breakfast' | 'lunch' | 'dinner';
export type Plan = {
  dishes: Dish[]; total_twd: number; remaining_twd: number;
  preference_matches: number; explanation: string;
  total_kcal?: number | null; total_protein_g?: number | null;
  total_carb_g?: number | null; total_fat_g?: number | null;
  mode?: PlannerMode;
  /** Slot of each dish, aligned with `dishes` (empty for older count-based plans). */
  meal_slots?: ('breakfast' | 'lunch' | 'dinner' | 'snack')[];
};
export type PlannerResponse = {
  budget_twd: number; meals: number; options: Plan[]; no_match_reason: string | null;
  mode?: PlannerMode;
};
export type MealSlotItem = { slot: MealSlot; dish_id: number };
export type DailyPlanSaveRequest = {
  plan_date: string; budget_twd: number; dish_ids: number[];
  mode?: PlannerMode; meal_slots?: MealSlotItem[];
};
export type DailyMealSlot = { slot: string; dish: Dish };
export type DailyPlanResponse = {
  id: string; plan_date: string; budget_twd: number; total_twd: number;
  remaining_twd: number; total_kcal: number | null; total_protein_g: number | null;
  total_carb_g: number | null; total_fat_g: number | null; mode: string;
  dishes: Dish[]; meal_slots: DailyMealSlot[]; created_at: number; updated_at: number;
};
export type DayScheduleSummary = {
  date: string; total_twd: number; total_kcal: number | null; meals_count: number;
};
export type ErrorField = { field: string; message: string };
export type ErrorEnvelope = {
  error: { code: string; message: string; fields?: ErrorField[] };
};


export type PhotoInput = { image_base64: string; caption: string };
export type Audience = 'private' | 'friends' | 'public';
export type FeedScope = 'own' | 'following' | 'friends' | 'community';
export type ConnectionGroup = 'friends' | 'incoming' | 'outgoing' | 'following' | 'followers' | 'blocked';
export type Person = {
  user_id: string; display_name: string; friend_status: 'none' | 'incoming' | 'outgoing' | 'friends';
  avatar_path?: string | null;
  following: boolean; followed_by: boolean; blocked: boolean;
  username: string | null; is_private: boolean; requested: boolean; follow_state: string;
  can_view_content: boolean; can_reconnect: boolean; reconnect_pending: boolean; bio: string | null;
};
export type FriendCode = { code: string; qr_path: string };
export type PostPurpose = 'blog' | 'question' | 'poll';
export type PostInput = {
  purpose: PostPurpose; caption: string; image_base64?: string; capture_ticket?: string;
  dish_id?: number; canteen_id?: number; shop_id?: number; visibility?: Audience; poll_options?: string[]; verdict?: Verdict; photo_source?: 'camera' | 'upload';
};
export type Poll = {
  options: { id: string; label: string; votes: number | null }[];
  selected_id: string | null; total_votes: number | null;
};
export type Comment = { id: string; owner_id: string; author_name: string; author_avatar_path?: string | null; text: string; created_at: number };
export type Post = {
  id: string; caption: string; created_at: number; dish_id: number | null;
  canteen_id: number | null; visibility: Audience; image_path: string | null;
  owner_id: string; author_name: string; following_author: boolean;
  author_avatar_path?: string | null;
  purpose: PostPurpose | 'legacy'; shop_id: number | null; canteen_name: string | null;
  shop_name: string | null; liked: boolean; likes_count: number; comments_count: number; poll: Poll | null;
  /** Lunch Board receipt: the referenced dish and the author's stamp. */
  verdict?: Verdict | null; dish_name?: string | null; dish_price_twd?: number | null;
  photo_source?: 'camera' | 'upload' | null;
};
export type Verdict = 'worth_it' | 'okay' | 'skip';
export type BoardTab = 'for_you' | 'friends';
export type FeedPage = { items: Post[]; next_cursor: string | null };
export type LocationInput = { latitude: number; longitude: number; accuracy: number };
export type ConfirmationInput = {
  method: 'manual' | 'gps' | 'test'; location?: LocationInput; recover?: boolean;
};
export type TogetherSession = {
  id: string; inviter_id: string; invitee_id: string; partner_name: string;
  status: 'invited' | 'accepted' | 'completed' | 'cancelled'; created_at: number;
  completed_at: number | null; inviter_confirmed: boolean; invitee_confirmed: boolean;
  verification: 'manual' | 'gps' | 'test' | null; recovery_requested: boolean;
  credited: boolean; recovered: boolean;
  friendship_active: boolean;
  policy_version: number; canteen_id: number | null; canteen_name: string | null;
  confirmation_mode: 'gps' | 'test';
  venue_version: number; venue_locked: boolean; gps_ready: boolean; gps_expires_at: number | null;
  photos: { id: string; owner_id: string; author_name: string; image_path: string; created_at: number }[];
  shops: { user_id: string; shop_id: number; shop_name: string }[];
  venue_change: { id: string; requester_id: string; canteen_id: number; canteen_name: string; venue_version: number } | null;
};
export type PairStreak = {
  partner_id: string; partner_name: string; count: number; last_credit_at: number | null;
  state: 'active' | 'recoverable' | 'expired'; recovery_uses_remaining: number;
};
export type Memory = {
  id: string; session_id: string; contributor_name: string; caption: string;
  created_at: number; image_path: string;
};

export type Activity = {
  id: number; kind: string; actor_name: string; target_type: 'post' | 'session' | 'connection' | 'conversation' | 'group' | 'reconnection' | 'party';
  target_id: string; detail_id: string | null; group_key: 'social' | 'together';
  created_at: number; read_at: number | null;
};
export type ActivityPage = { items: Activity[]; next_cursor: number | null; watermark: number };
export type ActivitySummary = {
  total: number; social: number; together: number; incoming: number; watermark: number;
  targets: { target_type: string; target_id: string; kind: string; count: number }[];
};
