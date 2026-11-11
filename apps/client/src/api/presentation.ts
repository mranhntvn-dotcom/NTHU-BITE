export type ProfileTotals = { followers: number; following: number; likes: number };
export type ProfileBanner = { kind: 'none' | 'image' | 'video'; media_path: string | null; poster_path: string | null; duration_ms: number | null; revision: number; focus_y: number };
type Request = <T>(path: string, init?: RequestInit) => Promise<T>;
export const emptyBanner: ProfileBanner = { kind: 'none', media_path: null, poster_path: null, duration_ms: null, revision: 0, focus_y: 50 };
export function createPresentationApi(request: Request, upload: Request, media: (path: string, signal?: AbortSignal) => Promise<Blob>) {
  return {
    profileTotals: (signal?: AbortSignal) => request<ProfileTotals>('/club/profile-summary', { signal }),
    profileBanner: (signal?: AbortSignal) => request<ProfileBanner>('/club/banner', { signal }),
    personBanner: (id: string, signal?: AbortSignal) => request<ProfileBanner>('/club/profiles/' + encodeURIComponent(id) + '/banner', { signal }),
    saveBanner: (data_base64: string, revision: number, focus_y: number) => upload<ProfileBanner>('/club/banner', { method: 'PUT', body: JSON.stringify({ data_base64, revision, focus_y }) }),
    setBannerFocus: (focus_y: number, revision: number) => request<ProfileBanner>('/club/banner/focus', { method: 'PATCH', body: JSON.stringify({ focus_y, revision }) }),
    removeBanner: (revision: number) => request<ProfileBanner>('/club/banner?revision=' + revision, { method: 'DELETE' }),
    bannerFile: (path: string, signal?: AbortSignal) => {
      if (!/^\/club\/banners\/[a-f0-9-]{36}\/(media|poster)$/.test(path)) throw new Error('Banner unavailable');
      return media(path, signal);
    },
  };
}
