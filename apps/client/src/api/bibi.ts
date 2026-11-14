import type { Diet, Dish, PreferenceTag } from './types.ts';

export type BibiSearchResult = {
  provider: 'local' | 'gemini' | 'agy';
  intent: {
    diet: Diet; min_price_twd: number | null; max_price_twd: number | null; min_protein_g: number | null;
    tag: PreferenceTag | null; query: string; order: 'best_match' | 'price_asc' | 'random';
    cuisine: 'taiwanese' | 'japanese' | 'korean' | 'western' | 'chinese' | 'thai' | null;
    prefer: string[]; avoid: string[]; novelty: boolean;
    unsupported_constraints: string[];
  };
  dishes: Dish[]; reasons: string[][]; total: number; warnings: string[];
};

type Request = <T>(path: string, init?: RequestInit, protectedRequest?: boolean, format?: 'json', timeoutMs?: number) => Promise<T>;

export function createBibiApi(request: Request) {
  return {
    bibiSearch: (prompt: string, signal?: AbortSignal) => request<BibiSearchResult>('/food/bibi', {
      method: 'POST', body: JSON.stringify({ prompt, limit: 5 }), signal,
    }, true, 'json', 75000),
  };
}
