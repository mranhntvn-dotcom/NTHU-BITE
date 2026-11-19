import { normalizeAppearance } from './character.ts';
import type { PublicAppearance } from './character.ts';
export type MealParty = {
  id: string; title: string; note: string; canteen_id: number; canteen_name: string;
  scheduled_at: number; capacity: number; member_count: number; joined: boolean;
  host_name?: string; host_avatar_path?: string | null; attendance_state?: string; joinable?: boolean;
  own: boolean; checked_in: boolean; status: 'open' | 'cancelled'; conversation_id: string | null;
  /** Filled only for tables the viewer has joined; outsiders see counts only. */
  members_preview?: { display_name: string; avatar_path: string | null }[];
  /** Private tables stay out of Explore; members see the room code to share. */
  visibility?: 'public' | 'private'; invited?: boolean; room_code?: string | null;
};
export type TimeOptions = { days: { date: string; label: string }[]; slots: { time: string; meal: 'lunch' | 'dinner' }[] };
export type LobbyMember = {
  user_id: string; display_name: string; avatar_path: string | null;
  host: boolean; me: boolean; checked_in: boolean; appearance: PublicAppearance;
};
export type TableLobbyState = {
  party_id: string; title: string; canteen_name: string; scheduled_at: number; capacity: number;
  status: 'open' | 'cancelled'; attendance_state: string;
  seats: { index: number; member: LobbyMember | null }[];
};
export type PartyPage = { items: MealParty[]; next_offset: number | null };
export type PartyInput = {
  title: string; note: string; canteen_id: number; scheduled_at: number;
  capacity: number; client_key: string; visibility: 'public' | 'private';
};
export type PartyAction = 'join' | 'leave' | 'cancel' | 'check-in';
type Request = <T>(path: string, init?: RequestInit) => Promise<T>;

/** Reuse the app's authenticated transport and cancellation policy. */
export function createPartiesApi(request: Request) {
  return {
    parties: (canteenId?: number, offset = 0, signal?: AbortSignal, filters?: { scope?: 'explore' | 'mine'; state?: 'upcoming' | 'history'; date?: string; meal?: 'any' | 'lunch' | 'dinner' }) =>
      request<PartyPage>('/together/parties?offset=' + offset +
        (canteenId === undefined ? '' : '&canteen_id=' + canteenId) +
        (filters ? '&' + new URLSearchParams(Object.entries(filters).filter(([, value]) => value !== undefined)).toString() : ''), { signal }),
    partyOverview: (signal?: AbortSignal) => request<{ next_meal: MealParty | null; upcoming_count: number; server_time: number }>('/together/parties/overview', { signal }),
    partyTimeOptions: (date?: string, signal?: AbortSignal) => request<TimeOptions>('/together/parties/time-options' + (date ? '?date=' + date : ''), { signal }),
    partyLobby: (id: string, signal?: AbortSignal) => request<TableLobbyState>('/together/parties/' + encodeURIComponent(id) + '/lobby', { signal })
      .then(lobby => ({ ...lobby, seats: lobby.seats.map(s => s.member ? { ...s, member: { ...s.member, appearance: normalizeAppearance(s.member.appearance) } } : s) })),
    partyDetails: (id: string, signal?: AbortSignal) => request<MealParty>('/together/parties/' + encodeURIComponent(id), { signal }),
    createParty: (input: PartyInput) => request<MealParty>('/together/parties', {
      method: 'POST', body: JSON.stringify(input),
    }),
    joinPartyByCode: (code: string) => request<MealParty>('/together/parties/join-by-code', {
      method: 'POST', body: JSON.stringify({ code }),
    }),
    inviteToParty: (id: string, userIds: string[]) => request<MealParty>(
      '/together/parties/' + encodeURIComponent(id) + '/invites', { method: 'POST', body: JSON.stringify({ user_ids: userIds }) }),
    partyAction: (id: string, action: PartyAction) => request<MealParty>(
      '/together/parties/' + encodeURIComponent(id) + '/' + action, { method: 'POST' }),
  };
}
