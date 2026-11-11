/** Club contracts reuse the authenticated transport; no second session or fetch layer. */
export type ClubPreferences = { faculty: string | null; leaderboard_opt_in: boolean };
export type MealLogInput = {
  client_key: string; dish_id: number; meal_date: string; actual_spend_twd: number | null;
};
export type MealSnapshot = {
  dish_id: number; dish_name: string; canteen_id: number; canteen_name: string;
  price_twd: number; calories_kcal: number | null; protein_g: number | null;
  carbs_g: number | null; fat_g: number | null; nutrition_source: string | null;
};
export type MealLog = MealLogInput & { id: string; snapshot: MealSnapshot; created_at: number };
export type ClubSummary = {
  meal_count: number; actual_spend_twd: number | null; spend_coverage: number;
  catalog_estimate_twd: number; known_kcal: number | null; total_kcal: number | null;
  nutrition_coverage: number;
};
export type ClubStats = ClubSummary & {
  period: 'week' | 'month'; start_date: string; end_date: string;
  cp: number; level: number; next_level_cp: number;
  badges: { id: string; name: string; description: string }[];
  trend: (ClubSummary & { date: string })[];
  heatmap: { canteen_id: number; canteen_name: string; meal_count: number;
    days: { date: string; count: number }[] }[];
};
export type ClubLeaderboard = {
  scope: 'campus' | 'faculty'; faculty: string | null;
  items: { rank: number; user_id: string; display_name: string; faculty: string | null;
    cp: number; level: number; is_self: boolean }[];
};

type ClubRequest = <T>(path: string, init?: RequestInit) => Promise<T>;
export function createClubApi(request: ClubRequest) {
  return {
    mealLogs: (date?: string, signal?: AbortSignal) => request<{ items: MealLog[] }>(
      '/club/meals?' + (date ? 'date=' + encodeURIComponent(date) + '&' : '') + 'limit=500', { signal }),
    logMeal: (data: MealLogInput) => request<MealLog>('/club/meals', { method: 'POST', body: JSON.stringify(data) }),
    removeMealLog: (id: string) => request<void>('/club/meals/' + encodeURIComponent(id), { method: 'DELETE' }),
    clubStats: (period: 'week' | 'month' = 'week', signal?: AbortSignal) => request<ClubStats>(
      '/club/stats?period=' + period, { signal }),
    clubPreferences: (signal?: AbortSignal) => request<ClubPreferences>('/club/preferences', { signal }),
    saveClubPreferences: (data: ClubPreferences) => request<ClubPreferences>('/club/preferences', {
      method: 'PUT', body: JSON.stringify(data),
    }),
    clubLeaderboard: (scope: 'campus' | 'faculty' = 'campus', signal?: AbortSignal) => request<ClubLeaderboard>(
      '/club/leaderboard?scope=' + scope, { signal }),
  };
}
