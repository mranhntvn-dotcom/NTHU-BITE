/** LOCAL-MVP contract. Compare with FastAPI OpenAPI once dependencies are installed. */
export type Diet = 'any' | 'vegetarian' | 'vegan';
export type PreferenceTag = 'rice' | 'noodles' | 'soup' | 'light' | 'comfort';
export type Profile = {
  id: string; email: string; display_name: string; bio: string; created_at: number;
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
