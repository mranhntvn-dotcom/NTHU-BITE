/** MVP contract; compare with the exported docs/openapi.json. */
export type Diet = 'any' | 'vegetarian' | 'vegan';
export type PreferenceTag = 'rice' | 'noodles' | 'soup' | 'light' | 'comfort';
export type Profile = {
  id: string; email: string; display_name: string; bio: string; created_at: number;
  avatar_path?: string | null;
};
export type SessionResponse = {
  access_token: string; token_type: 'bearer'; expires_at: number; user: Profile;
};
export type Credentials = { email: string; password: string };
export type Registration = Credentials & { display_name: string };
export type ProfileUpdate = { display_name: string; bio: string };
export type Canteen = {
  id: number; name: string; area: string; description: string; source: string; is_demo: boolean;
};
export type Dish = {
  id: number; canteen_id: number; name: string; description: string; price_twd: number;
  diet: 'omnivore' | 'vegetarian' | 'vegan'; tags: string[]; available: boolean;
  source: string; is_demo: boolean; canteen: Canteen;
};
export type DishPage = { items: Dish[]; total: number; offset: number; limit: number };
export type DishFilters = {
  q?: string; canteen_id?: number; diet?: Diet; max_price_twd?: number;
  offset?: number; limit?: number;
};
export type PlannerRequest = {
  budget_twd: number; meals: number; diet: Diet; preferred_tags: PreferenceTag[];
  canteen_id?: number;
};
export type Plan = {
  dishes: Dish[]; total_twd: number; remaining_twd: number;
  preference_matches: number; explanation: string;
};
export type PlannerResponse = {
  budget_twd: number; meals: number; options: Plan[]; no_match_reason: string | null;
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
  following: boolean; followed_by: boolean; blocked: boolean;
};
export type FriendCode = { code: string; qr_path: string };
export type PostInput = PhotoInput & { dish_id?: number; canteen_id?: number; visibility?: Audience };
export type Post = {
  id: string; caption: string; created_at: number; dish_id: number | null;
  canteen_id: number | null; visibility: Audience; image_path: string;
  owner_id: string; author_name: string; following_author: boolean;
};
export type LocationInput = { latitude: number; longitude: number; accuracy: number };
export type ConfirmationInput = {
  method: 'manual' | 'gps'; location?: LocationInput; recover?: boolean;
};
export type TogetherSession = {
  id: string; inviter_id: string; invitee_id: string; partner_name: string;
  status: 'invited' | 'accepted' | 'completed' | 'cancelled'; created_at: number;
  completed_at: number | null; inviter_confirmed: boolean; invitee_confirmed: boolean;
  verification: 'manual' | 'gps' | null; recovery_requested: boolean;
  credited: boolean; recovered: boolean;
  friendship_active: boolean;
};
export type PairStreak = {
  partner_id: string; partner_name: string; count: number; last_credit_at: number | null;
  state: 'active' | 'recoverable' | 'expired'; recovery_uses_remaining: number;
};
export type Memory = {
  id: string; session_id: string; contributor_name: string; caption: string;
  created_at: number; image_path: string;
};
