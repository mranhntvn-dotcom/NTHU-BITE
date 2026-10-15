import type {
  ConfirmationInput, Memory, PairStreak, PhotoInput, Post, PostInput, TogetherSession,
  Canteen, Credentials, DishFilters, DishPage, ErrorEnvelope, ErrorField,
  PlannerRequest, PlannerResponse, Profile, ProfileUpdate, Registration, SessionResponse,
  Audience, ConnectionGroup, FeedScope, FriendCode, Person,
  DailyPlanResponse, DailyPlanSaveRequest, DayScheduleSummary,
  ActivitySummary, ActivityPage, Comment, Shop, PostPurpose,
} from './types.ts';

export class ApiError extends Error {
  status: number;
  code: string;
  fields: ErrorField[];

  constructor(message: string, status = 0, code = 'network', fields: ErrorField[] = []) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.fields = fields;
  }
}

export type ApiOptions = {
  baseUrl: string;
  getToken?: () => Promise<string | null>;
  onUnauthorized?: (tokenUsed: string) => Promise<void> | void;
  transport?: typeof fetch;
  timeoutMs?: number;
};

function errorEnvelope(value: unknown): value is ErrorEnvelope {
  if (typeof value !== 'object' || value === null || !('error' in value)) return false;
  const error = (value as ErrorEnvelope).error;
  return typeof error === 'object' && error !== null &&
    typeof error.message === 'string' && typeof error.code === 'string';
}

export function createApiClient(options: ApiOptions) {
  const baseUrl = options.baseUrl.replace(/\/+$/, '');
  if (!/^https?:\/\//.test(baseUrl)) throw new Error('API URL must start with http:// or https://');
  const transport = options.transport ?? fetch;

  async function request<T>(
    path: string, init: RequestInit = {}, protectedRequest = true, format: 'json' | 'blob' = 'json',
  ): Promise<T> {
    const token = protectedRequest ? await options.getToken?.() : null;
    if (protectedRequest && !token) throw new ApiError('Please sign in again', 401, '401');
    const controller = new AbortController();
    let timedOut = false;
    const timer = setTimeout(() => {
      timedOut = true;
      controller.abort();
    }, options.timeoutMs ?? 10000);
    const cancel = () => controller.abort();
    if (init.signal?.aborted) controller.abort();
    else init.signal?.addEventListener('abort', cancel, { once: true });
    try {
      if (controller.signal.aborted) throw new ApiError('Request cancelled', 0, 'cancelled');
      const headers = new Headers(init.headers);
      headers.set('Accept', format === 'blob' ? 'image/jpeg' : 'application/json');
      if (init.body !== undefined) headers.set('Content-Type', 'application/json');
      if (token) headers.set('Authorization', 'Bearer ' + token);
      const response = await transport(baseUrl + path, {
        ...init, headers, signal: controller.signal,
      });
      if (response.ok && format === 'blob') return await response.blob() as T;
      const text = response.status === 204 ? '' : await response.text();
      let payload: unknown = null;
      try { payload = text ? JSON.parse(text) : null; } catch {
        if (response.ok) throw new ApiError('Unexpected response from the API', response.status, 'response');
      }
      if (!response.ok) {
        if (response.status === 401 && token) await options.onUnauthorized?.(token);
        if (errorEnvelope(payload)) {
          throw new ApiError(payload.error.message, response.status, payload.error.code, payload.error.fields);
        }
        throw new ApiError('Request failed (' + response.status + ')', response.status, 'http');
      }
      return payload as T;
    } catch (error) {
      if (error instanceof ApiError) throw error;
      if (timedOut) throw new ApiError('The API took too long to respond. Try again.', 0, 'timeout');
      if (controller.signal.aborted) throw new ApiError('Request cancelled', 0, 'cancelled');
      throw new ApiError('Cannot reach the local API. Check your connection and server.', 0, 'network');
    } finally {
      clearTimeout(timer);
      init.signal?.removeEventListener('abort', cancel);
    }
  }

  return {
    posts: (offset = 0, signal?: AbortSignal, scope: FeedScope = 'own') =>
      request<Post[]>('/social/posts?limit=20&offset=' + offset + '&scope=' + scope, { signal }),
    createPost: (data: PostInput) => request<Post>('/social/posts',
      { method: 'POST', body: JSON.stringify(data) }),
    post: (id: string, signal?: AbortSignal) => request<Post>('/social/posts/' + encodeURIComponent(id), { signal }),
    like: (id: string, liked: boolean) => request<Post>('/social/posts/' + encodeURIComponent(id) + '/like',
      { method: liked ? 'POST' : 'DELETE' }),
    vote: (id: string, option_id: string) => request<Post>('/social/posts/' + encodeURIComponent(id) + '/vote',
      { method: 'POST', body: JSON.stringify({ option_id }) }),
    comments: (id: string, offset = 0, signal?: AbortSignal) => request<Comment[]>(
      '/social/posts/' + encodeURIComponent(id) + '/comments?limit=20&offset=' + offset, { signal }),
    comment: (id: string, text: string) => request<Comment>('/social/posts/' + encodeURIComponent(id) + '/comments',
      { method: 'POST', body: JSON.stringify({ text }) }),
    getComment: (id: string, commentId: string, signal?: AbortSignal) => request<Comment>(
      '/social/posts/' + encodeURIComponent(id) + '/comments/' + encodeURIComponent(commentId), { signal }),
    removeComment: (id: string, commentId: string) => request<void>('/social/posts/' + encodeURIComponent(id) +
      '/comments/' + encodeURIComponent(commentId), { method: 'DELETE' }),
    captureTicket: (purpose: PostPurpose | 'together', session_id?: string) => request<{ id: string; expires_at: number }>(
      '/capture/tickets', { method: 'POST', body: JSON.stringify({ purpose, session_id }) }),
    notifications: (options: { cursor?: number; after?: number; unread_only?: boolean } = {}, signal?: AbortSignal) => {
      const query = new URLSearchParams();
      for (const [key, value] of Object.entries(options)) if (value !== undefined) query.set(key, String(value));
      return request<ActivityPage>('/notifications?' + query.toString(), { signal });
    },
    notificationSummary: (signal?: AbortSignal) => request<ActivitySummary>('/notifications/summary', { signal }),
    readNotifications: (ids: number[]) => request<ActivitySummary>('/notifications/read',
      { method: 'POST', body: JSON.stringify({ ids }) }),
    readAllNotifications: (watermark: number) => request<ActivitySummary>('/notifications/read-all',
      { method: 'POST', body: JSON.stringify({ watermark }) }),
    deletePost: (id: string) => request<void>('/social/posts/' + encodeURIComponent(id),
      { method: 'DELETE' }),
    setAudience: (id: string, visibility: Audience) => request<Post>(
      '/social/posts/' + encodeURIComponent(id) + '/audience',
      { method: 'PATCH', body: JSON.stringify({ visibility }) }),
    friendCode: (signal?: AbortSignal) => request<FriendCode>('/social/friend-code', { signal }),
    rotateFriendCode: () => request<FriendCode>('/social/friend-code/rotate', { method: 'POST' }),
    connections: (group: ConnectionGroup, offset = 0, signal?: AbortSignal) => request<Person[]>(
      '/social/connections?group=' + group + '&limit=20&offset=' + offset, { signal }),
    connectionPerson: (id: string, signal?: AbortSignal) => request<Person>('/social/people/' + encodeURIComponent(id), { signal }),
    requestFriend: (code: string) => request<Person>('/social/friends',
      { method: 'POST', body: JSON.stringify({ code }) }),
    acceptFriend: (id: string) => request<Person>('/social/friends/' + encodeURIComponent(id) + '/accept',
      { method: 'POST' }),
    removeFriend: (id: string) => request<void>('/social/friends/' + encodeURIComponent(id), { method: 'DELETE' }),
    follow: (id: string) => request<Person>('/social/follows/' + encodeURIComponent(id), { method: 'POST' }),
    unfollow: (id: string) => request<void>('/social/follows/' + encodeURIComponent(id), { method: 'DELETE' }),
    block: (id: string) => request<void>('/social/blocks/' + encodeURIComponent(id), { method: 'POST' }),
    unblock: (id: string) => request<void>('/social/blocks/' + encodeURIComponent(id), { method: 'DELETE' }),
    sessions: (offset = 0, signal?: AbortSignal) =>
      request<TogetherSession[]>('/together/sessions?limit=20&offset=' + offset, { signal }),
    inviteSession: (email: string, canteen_id: number) => request<TogetherSession>('/together/sessions',
      { method: 'POST', body: JSON.stringify({ email, canteen_id }) }),
    inviteFriend: (friend_id: string, canteen_id: number) => request<TogetherSession>('/together/sessions',
      { method: 'POST', body: JSON.stringify({ friend_id, canteen_id }) }),
    session: (id: string, signal?: AbortSignal) => request<TogetherSession>('/together/sessions/' + encodeURIComponent(id), { signal }),
    proposeVenue: (id: string, canteen_id: number, venue_version: number) => request<TogetherSession>(
      '/together/sessions/' + encodeURIComponent(id) + '/venue-change',
      { method: 'POST', body: JSON.stringify({ canteen_id, venue_version }) }),
    acceptVenue: (id: string, changeId: string) => request<TogetherSession>(
      '/together/sessions/' + encodeURIComponent(id) + '/venue-change/' + encodeURIComponent(changeId) + '/accept', { method: 'POST' }),
    rejectVenue: (id: string, changeId: string) => request<TogetherSession>(
      '/together/sessions/' + encodeURIComponent(id) + '/venue-change/' + encodeURIComponent(changeId), { method: 'DELETE' }),
    chooseMealShop: (id: string, shop_id: number) => request<TogetherSession>(
      '/together/sessions/' + encodeURIComponent(id) + '/shop', { method: 'POST', body: JSON.stringify({ shop_id }) }),
    mealPhoto: (id: string, image_base64: string, capture_ticket: string) => request<TogetherSession>(
      '/together/sessions/' + encodeURIComponent(id) + '/photos',
      { method: 'POST', body: JSON.stringify({ image_base64, capture_ticket }) }),
    acceptSession: (id: string) => request<TogetherSession>(
      '/together/sessions/' + encodeURIComponent(id) + '/accept', { method: 'POST' }),
    cancelSession: (id: string) => request<TogetherSession>(
      '/together/sessions/' + encodeURIComponent(id) + '/cancel', { method: 'POST' }),
    confirmSession: (id: string, data: ConfirmationInput) => request<TogetherSession>(
      '/together/sessions/' + encodeURIComponent(id) + '/confirm',
      { method: 'POST', body: JSON.stringify(data) }),
    streaks: (signal?: AbortSignal) => request<PairStreak[]>('/together/streaks', { signal }),
    memories: (id: string, offset = 0, signal?: AbortSignal) =>
      request<Memory[]>('/together/sessions/' + encodeURIComponent(id) +
        '/memories?limit=20&offset=' + offset, { signal }),
    addMemory: (id: string, data: PhotoInput) => request<Memory>(
      '/together/sessions/' + encodeURIComponent(id) + '/memories',
      { method: 'POST', body: JSON.stringify(data) }),
    image: (path: string, signal?: AbortSignal) => {
      if (path !== '/social/friend-code/image' &&
        !/^\/(social\/posts|together\/memories|together\/photos|auth\/avatars)\/[a-f0-9-]{36}\/image$/.test(path)) {
        throw new ApiError('Photo unavailable', 404, '404');
      }
      return request<Blob>(path, { signal }, true, 'blob');
    },
    health: () => request<{ status: string; schema_version: string; together_confirmation_mode: 'gps' | 'test' }>('/health', {}, false),
    register: (data: Registration) => request<SessionResponse>(
      '/auth/register', { method: 'POST', body: JSON.stringify(data) }, false,
    ),
    login: (data: Credentials) => request<SessionResponse>(
      '/auth/login', { method: 'POST', body: JSON.stringify(data) }, false,
    ),
    logout: () => request<void>('/auth/logout', { method: 'POST' }),
    me: () => request<Profile>('/auth/me'),
    updateProfile: (data: ProfileUpdate) => request<Profile>(
      '/auth/me', { method: 'PATCH', body: JSON.stringify(data) },
    ),
    setAvatar: (image_base64: string) => request<Profile>('/auth/me/avatar',
      { method: 'POST', body: JSON.stringify({ image_base64 }) }),
    removeAvatar: () => request<Profile>('/auth/me/avatar', { method: 'DELETE' }),
    canteens: (signal?: AbortSignal) => request<Canteen[]>('/food/canteens', { signal }),
    shops: (canteenId: number, signal?: AbortSignal) => request<Shop[]>('/food/shops?canteen_id=' + canteenId, { signal }),
    dishes: (filters: DishFilters = {}, signal?: AbortSignal) => {
      const query = new URLSearchParams();
      for (const [key, value] of Object.entries(filters)) {
        if (value !== undefined && value !== '') query.set(key, String(value));
      }
      const encoded = query.toString();
      return request<DishPage>('/food/dishes' + (encoded ? '?' + encoded : ''), { signal });
    },
    plan: (data: PlannerRequest, signal?: AbortSignal) => request<PlannerResponse>(
      '/food/planner', { method: 'POST', body: JSON.stringify(data), signal },
    ),
    dailyPlan: (date: string, signal?: AbortSignal) => request<DailyPlanResponse | null>(
      '/food/plans/daily?date=' + encodeURIComponent(date), { signal },
    ),
    saveDailyPlan: (data: DailyPlanSaveRequest) => request<DailyPlanResponse>(
      '/food/plans/daily', { method: 'PUT', body: JSON.stringify(data) },
    ),
    deleteDailyPlan: (date: string) => request<void>(
      '/food/plans/daily?date=' + encodeURIComponent(date), { method: 'DELETE' },
    ),
    planSchedule: (startDate: string, endDate: string, signal?: AbortSignal) =>
      request<DayScheduleSummary[]>(
        '/food/plans/schedule?start_date=' + encodeURIComponent(startDate) +
        '&end_date=' + encodeURIComponent(endDate), { signal },
      ),
  };
}

export type ApiClient = ReturnType<typeof createApiClient>;
