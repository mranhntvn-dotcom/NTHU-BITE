import type { Diet, Dish, PreferenceTag } from './types.ts';

export type BibiSearchResult = {
  provider: 'local' | 'gemini' | 'agy';
  intent: {
    diet: Diet; max_price_twd: number | null; min_protein_g: number | null;
    tag: PreferenceTag | null; query: string; order: 'price_asc' | 'random';
    unsupported_constraints: string[];
  };
  dishes: Dish[]; total: number; warnings: string[];
};

type Request = <T>(path: string, init?: RequestInit, protectedRequest?: boolean, format?: 'json', timeoutMs?: number) => Promise<T>;

export function createBibiApi(request: Request) {
  return {
    bibiSearch: (prompt: string, signal?: AbortSignal) => request<BibiSearchResult>('/food/bibi', {
      method: 'POST', body: JSON.stringify({ prompt, limit: 5 }), signal,
    }, true, 'json', 75000),
  };
}
