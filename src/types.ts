export type ThemeName = 'day' | 'night';
export type TabId = 'discover' | 'planner' | 'feed' | 'table' | 'chat' | 'profile';

export type Diet = 'any' | 'vegetarian' | 'vegan';
export type DishDiet = 'omnivore' | 'vegetarian' | 'vegan';
export type PreferenceTag = 'rice' | 'noodles' | 'soup' | 'light' | 'comfort';
export type SortOption = 'id' | 'price_asc' | 'price_desc' | 'name';
export type PlannerMode = 'balanced' | 'budget' | 'nutrition' | 'calories' | 'survival';
export type DaySlot = 'breakfast' | 'lunch' | 'dinner';
export type MealSlot = DaySlot | 'snack';

export type Canteen = {
  id: number;
  name: string;
  area: string;
  description: string;
  source: string;
  is_demo: boolean;
  gps_enabled: boolean;
};

export type Shop = {
  id: number;
  canteen_id: number;
  name: string;
  source: string;
  is_demo: boolean;
  floor?: string | null;
  hours?: Record<string, string>;
  hours_note?: string | null;
};

export type Dish = {
  id: number;
  canteen_id: number;
  name: string;
  description: string;
  price_twd: number;
  diet: DishDiet;
  tags: string[];
  available: boolean;
  source: string;
  is_demo: boolean;
  kcal: number | null;
  protein_g: number | null;
  carb_g: number | null;
  fat_g: number | null;
  nutrition_source: string | null;
  has_photo: boolean;
  canteen: Canteen;
};

export type DishFilters = {
  q?: string;
  canteen_id?: number;
  diet?: Diet;
  min_price_twd?: number;
  max_price_twd?: number;
  tag?: PreferenceTag;
  sort_by?: SortOption;
};

export type Plan = {
  dishes: Dish[];
  total_twd: number;
  remaining_twd: number;
  preference_matches: number;
  explanation: string;
  total_kcal: number | null;
  total_protein_g: number | null;
  total_carb_g: number | null;
  total_fat_g: number | null;
  mode: PlannerMode;
  meal_slots: MealSlot[];
};

export type DailyPlan = {
  plan_date: string;
  budget_twd: number;
  total_twd: number;
  mode: PlannerMode;
  meal_slots: { slot: MealSlot; dish_id: number }[];
  created_at: number;
};

export type MealLog = {
  id: string;
  dish_id: number;
  dish_name: string;
  canteen_name: string;
  meal_date: string;
  actual_spend_twd: number | null;
  calories_kcal: number | null;
  protein_g: number | null;
  carbs_g: number | null;
  fat_g: number | null;
  nutrition_source: string | null;
  logged_at: number;
};

export type PostPurpose = 'blog' | 'question' | 'poll';
export type Audience = 'private' | 'friends' | 'public';
export type Verdict = 'worth_it' | 'okay' | 'skip';

export type PollOption = {
  id: string;
  label: string;
  votes: number;
};

export type PostComment = {
  id: string;
  author_id: string;
  author_name: string;
  text: string;
  created_at: number;
};

export type Post = {
  id: string;
  owner_id: string;
  author_name: string;
  author_username: string;
  purpose: PostPurpose;
  caption: string;
  created_at: number;
  visibility: Audience;
  dish_id: number | null;
  dish_name: string | null;
  dish_price_twd: number | null;
  canteen_name: string | null;
  verdict: Verdict | null;
  image_data_url: string | null;
  liked_by_me: boolean;
  likes_count: number;
  comments: PostComment[];
  poll: {
    options: PollOption[];
    selected_id: string | null;
  } | null;
};

export type MealParty = {
  id: string;
  title: string;
  canteen_id: number;
  canteen_name: string;
  meal: 'lunch' | 'dinner';
  scheduled_at: number;
  capacity: number;
  visibility: 'public' | 'private';
  room_code: string;
  host_id: string;
  host_name: string;
  members: { user_id: string; display_name: string; checked_in: boolean }[];
  status: 'open' | 'cancelled';
  note: string;
  conversation_id: string;
};

export type ChatMessage = {
  id: string;
  sender_id: string;
  sender_name: string;
  text: string;
  kind: 'text' | 'dish';
  dish_id?: number;
  created_at: number;
};

export type Conversation = {
  id: string;
  kind: 'direct' | 'table';
  name: string;
  table_id?: string;
  members: { user_id: string; display_name: string }[];
  unread: number;
  request_pending?: boolean;
  messages: ChatMessage[];
};

export type AvatarLook = {
  skin: string;
  hairStyle: 'short' | 'bob' | 'long' | 'bun' | 'part' | 'twintails';
  hairColor: string;
  expression: 'bright' | 'grin' | 'cool' | 'shy' | 'wink';
  topStyle: 'tee' | 'hoodie' | 'shirt' | 'varsity' | 'dress';
  topColor: string;
  bottomStyle: 'pants' | 'shorts' | 'skirt';
  bottomColor: string;
  shoesColor: string;
};

export type FoodPassportData = {
  visibility: 'private' | 'followers' | 'public';
  invite_line: string;
  favorite_dish_ids: number[];
  want_to_try_shop_ids: number[];
  stories: { prompt_id: string; answer: string }[];
};

export type UserProfile = {
  id: string;
  username: string;
  display_name: string;
  bio: string;
  following_count: number;
  followers_count: number;
};

export type QuestDef = {
  id: string;
  title: string;
  description: string;
  progress: number;
  target: number;
  xp: number;
  claimed: boolean;
};
