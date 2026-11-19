export type AccountPreferences = {
  bibi_suggestions: boolean; celebrate_matches: boolean; reduced_motion: boolean;
  default_post_visibility: 'private' | 'friends' | 'public';
  social_notifications: boolean; together_notifications: boolean;
};
export const defaultPreferences: AccountPreferences = {
  bibi_suggestions: true, celebrate_matches: true, reduced_motion: false,
  default_post_visibility: 'private', social_notifications: true, together_notifications: true,
};
export type FoodStory = { prompt_id: string; answer: string };
export const foodStoryPrompts: Record<string, string> = {
  comfort: 'My comfort meal', ritual: 'A little food ritual of mine',
  adventure: 'The dish I would love to try', table: 'A good meal always includes',
  recommendation: 'Ask me about', debate: 'My most harmless food opinion',
};
export type FoodProfile = {
  visibility: 'private' | 'followers' | 'public'; favorite_dish_ids: number[];
  want_to_try_shop_ids: number[]; invite_line: string; stories: FoodStory[];
};
export type MealTicket = {
  id: string; place: string; dish: string | null; scheduled_at: number; timezone: string;
  attendees: { user_id: string; display_name: string }[];
  public: boolean; own_consent: boolean; can_manage: boolean; consent_count: number;
};
export type TableSuggestion = {
  id: string; kind: 'dish' | 'shop'; item: { id: number; name: string; canteen_id: number } | null;
  note: string; proposer: string; votes: number; voted: boolean; can_remove: boolean;
};
export type GroupTable = { description: string; signature_dish_id: number | null;
  suggestions: TableSuggestion[] };
