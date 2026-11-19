export type ProfileTotals = { followers: number; following: number; likes: number };
type Request = <T>(path: string, init?: RequestInit) => Promise<T>;
export function createPresentationApi(request: Request) {
  return {
    profileTotals: (signal?: AbortSignal) => request<ProfileTotals>('/club/profile-summary', { signal }),
  };
}
