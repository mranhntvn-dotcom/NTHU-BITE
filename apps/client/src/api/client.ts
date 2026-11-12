import { createPresentationApi } from './presentation.ts';
import { createCharacterApi } from './character.ts';
import { createBibiApi } from './bibi.ts';
import { createClubApi } from './club.ts';
import { createProgressApi } from './progress.ts';
import { createPartiesApi } from './parties.ts';
import type { AccountPreferences, FoodProfile, GroupTable, MealTicket } from './experiences.ts';
import type { BibiActivity, ConnectionCounts, Conversation, GroupInvitation, MatchingCatalog,
  CandidatePage, DiscoverySettings, MatchPage, SwipeResult,
  MatchingInput, MatchingProfile, MealEvent, MealProposal, MessageInput, MessagePage,
  QueueState, Reconnection } from './together.ts';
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
    path: string, init: RequestInit = {}, protectedRequest = true, format: 'json' | 'blob' = 'json', timeoutMs = options.timeoutMs ?? 10000,
  ): Promise<T> {
    const token = protectedRequest ? await options.getToken?.() : null;
    if (protectedRequest && !token) throw new ApiError('Please sign in again', 401, '401');
    const controller = new AbortController();
    let timedOut = false;
    const timer = setTimeout(() => {
      timedOut = true;
      controller.abort();
    }, timeoutMs);
    const cancel = () => controller.abort();
    if (init.signal?.aborted) controller.abort();
    else init.signal?.addEventListener('abort', cancel, { once: true });
    try {
      if (controller.signal.aborted) throw new ApiError('Request cancelled', 0, 'cancelled');
      const headers = new Headers(init.headers);
      headers.set('Accept', format === 'blob' ? '*/*' : 'application/json');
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
    ...createBibiApi(request),
    ...createClubApi(request),
    ...createProgressApi(request),
    ...createCharacterApi(request),
    ...createPresentationApi(request, (path, init) => request(path, init, true, 'json', 45000), (path, signal) => request<Blob>(path, { signal }, true, 'blob')),
    ...createPartiesApi(request),
    savePreferences: (data: AccountPreferences) => request<AccountPreferences>('/auth/preferences', { method: 'PUT', body: JSON.stringify(data) }),
    foodProfile: (target?: string) => request<FoodProfile | null>(target ? '/social/people/' + encodeURIComponent(target) + '/food-profile' : '/auth/food-profile'),
    saveFoodProfile: (data: FoodProfile) => request<FoodProfile>('/auth/food-profile', { method: 'PUT', body: JSON.stringify(data) }),
    shareFoodStory: (id: string, prompt_id: string, client_key: string) => request<{ id: number }>('/together/conversations/' + encodeURIComponent(id) + '/food-story', { method: 'POST', body: JSON.stringify({ prompt_id, client_key }) }),
    mealTickets: (target?: string, offset = 0) => request<{ items: MealTicket[]; next_offset: number | null }>('/together/meal-tickets?offset=' + offset + (target ? '&target=' + encodeURIComponent(target) : '')),
    ticketConsent: (id: string, isPublic: boolean) => request<MealTicket>('/together/meal-tickets/' + encodeURIComponent(id) + '/consent', { method: 'PUT', body: JSON.stringify({ public: isPublic }) }),
    matchMoment: (id: string) => request<{ show: boolean }>('/together/conversations/' + encodeURIComponent(id) + '/match-moment'),
    seenMatchMoment: (id: string) => request<{ show: boolean }>('/together/conversations/' + encodeURIComponent(id) + '/match-moment', { method: 'POST' }),
    groupTable: (id: string) => request<GroupTable>('/together/groups/' + encodeURIComponent(id) + '/table'),
    saveGroupTable: (id: string, description: string, signature_dish_id: number | null) => request<GroupTable>('/together/groups/' + encodeURIComponent(id) + '/table', { method: 'PUT', body: JSON.stringify({ description, signature_dish_id }) }),
    suggestTable: (id: string, data: { kind: 'dish' | 'shop'; reference_id: number; note: string; client_key: string }) => request<GroupTable>('/together/groups/' + encodeURIComponent(id) + '/table/suggestions', { method: 'POST', body: JSON.stringify(data) }),
    voteTable: (id: string, suggestion: string, voted: boolean) => request<GroupTable>('/together/groups/' + encodeURIComponent(id) + '/table/suggestions/' + encodeURIComponent(suggestion) + '/vote', { method: 'PUT', body: JSON.stringify({ voted }) }),
    removeTableSuggestion: (id: string, suggestion: string) => request<GroupTable>('/together/groups/' + encodeURIComponent(id) + '/table/suggestions/' + encodeURIComponent(suggestion), { method: 'DELETE' }),
    searchPeople: (q: string, offset = 0) => request<Person[]>('/social/search?q=' + encodeURIComponent(q) + '&offset=' + offset),
    connectionCounts: () => request<ConnectionCounts>('/social/counts'),
    setPrivacy: (is_private: boolean, approve_pending = false) => request<{ is_private: boolean }>('/social/privacy',
      { method: 'PUT', body: JSON.stringify({ is_private, approve_pending }) }),
    removeFollower: (id: string) => request<void>('/social/followers/' + encodeURIComponent(id), { method: 'DELETE' }),
    declineFollow: (id: string) => request<void>('/social/follow-requests/' + encodeURIComponent(id), { method: 'DELETE' }),
    endConnection: (id: string) => request<void>('/social/restrictions/' + encodeURIComponent(id), { method: 'POST' }),
    reconnections: () => request<Reconnection[]>('/social/reconnections'),
    requestReconnection: (id: string) => request<{ status: string }>('/social/reconnections/' + encodeURIComponent(id), { method: 'POST' }),
    resolveReconnection: (id: string, action: 'accept' | 'decline' | 'cancel') => request<{ status: string }>(
      '/social/reconnections/' + encodeURIComponent(id) + '/' + action, { method: 'POST' }),
    matchingCatalog: () => request<MatchingCatalog>('/together/matching/catalog'),
    discovery: () => request<DiscoverySettings>('/together/matching/discovery'),
    saveDiscovery: (data: Omit<DiscoverySettings, 'consented_at'>) => request<DiscoverySettings>('/together/matching/discovery', { method: 'PUT', body: JSON.stringify(data) }),
    candidates: (cursor?: string, signal?: AbortSignal) => request<CandidatePage>('/together/matching/candidates' + (cursor ? '?cursor=' + encodeURIComponent(cursor) : ''), { signal }),
    swipe: (target_id: string, decision: 'like' | 'pass', client_key: string) => request<SwipeResult>('/together/matching/swipes', { method: 'POST', body: JSON.stringify({ target_id, decision, client_key }) }),
    matches: (cursor?: string) => request<MatchPage>('/together/matching/matches' + (cursor ? '?cursor=' + encodeURIComponent(cursor) : '')),
    unmatch: (id: string) => request<SwipeResult>('/together/matching/matches/' + encodeURIComponent(id) + '/unmatch', { method: 'POST' }),
    matchingProfile: () => request<MatchingProfile | null>('/together/matching/profile'),
    saveMatchingProfile: (data: MatchingInput) => request<MatchingProfile>('/together/matching/profile', { method: 'PUT', body: JSON.stringify(data) }),
    queueState: () => request<QueueState>('/together/matching/queue'),
    joinQueue: () => request<QueueState>('/together/matching/queue', { method: 'POST', body: JSON.stringify({ share_matching_card: true }) }),
    cancelQueue: () => request<QueueState>('/together/matching/queue', { method: 'DELETE' }),
    conversations: (offset = 0) => request<Conversation[]>('/together/conversations?offset=' + offset),
    conversation: (id: string) => request<Conversation>('/together/conversations/' + encodeURIComponent(id)),
    directConversation: (user_id: string) => request<Conversation>('/together/conversations/direct', { method: 'POST', body: JSON.stringify({ user_id }) }),
    messages: (id: string, before?: number) => request<MessagePage>('/together/conversations/' + encodeURIComponent(id) + '/messages' + (before ? '?before=' + before : '')),
    sendMessage: (id: string, data: MessageInput) => request<import('./together.ts').ChatMessage>('/together/conversations/' + encodeURIComponent(id) + '/messages', { method: 'POST', body: JSON.stringify(data) }),
    readMessages: (id: string, message_id: number) => request<Conversation>('/together/conversations/' + encodeURIComponent(id) + '/read', { method: 'POST', body: JSON.stringify({ message_id }) }),
    createGroup: (name: string, friends: string[], client_key: string, photo_base64?: string) => request<Conversation>('/together/groups', { method: 'POST', body: JSON.stringify({ name, friends, client_key, photo_base64 }) }),
    groupInvitations: () => request<GroupInvitation[]>('/together/group-invitations'),
    inviteGroup: (id: string, user_id: string) => request<{ status: string }>('/together/groups/' + encodeURIComponent(id) + '/invitations', { method: 'POST', body: JSON.stringify({ user_id }) }),
    managedGroupInvitations: (id: string) => request<{ user_id: string; display_name: string; status: string; expires_at: number }[]>('/together/groups/' + encodeURIComponent(id) + '/invitations'),
    cancelGroupInvitation: (id: string, target: string) => request<{ status: string }>('/together/groups/' + encodeURIComponent(id) + '/invitations/cancel?target=' + encodeURIComponent(target), { method: 'POST' }),
    resolveGroup: (id: string, action: 'accept' | 'decline') => request<{ status: string }>('/together/groups/' + encodeURIComponent(id) + '/invitations/' + action, { method: 'POST' }),
    leaveGroup: (id: string) => request<{ status: string }>('/together/groups/' + encodeURIComponent(id) + '/leave', { method: 'POST' }),
    removeGroupMember: (id: string, userId: string) => request<{ status: string }>('/together/groups/' + encodeURIComponent(id) + '/members/' + encodeURIComponent(userId), { method: 'DELETE' }),
    groupRole: (id: string, user_id: string, role: 'owner' | 'admin' | 'member') => request<Conversation>('/together/groups/' + encodeURIComponent(id) + '/role', { method: 'POST', body: JSON.stringify({ user_id, role }) }),
    bibiActivities: (id: string) => request<BibiActivity[]>('/together/conversations/' + encodeURIComponent(id) + '/activities'),
    startBibi: (id: string, category: 'ice' | 'play' | 'meal', client_key: string, template_id?: 'secret_menu') => request<BibiActivity>('/together/conversations/' + encodeURIComponent(id) + '/activities', { method: 'POST', body: JSON.stringify({ category, client_key, template_id }) }),
    answerBibi: (id: string, activity: string, answer: string, dish_id?: number) => request<BibiActivity>('/together/conversations/' + encodeURIComponent(id) + '/activities/' + encodeURIComponent(activity) + '/answer', { method: 'POST', body: JSON.stringify({ answer, dish_id }) }),
    cancelBibi: (id: string, activity: string) => request<BibiActivity>('/together/conversations/' + encodeURIComponent(id) + '/activities/' + encodeURIComponent(activity) + '/cancel', { method: 'POST' }),
    mealEvents: (id: string) => request<MealEvent[]>('/together/conversations/' + encodeURIComponent(id) + '/meals'),
    proposeMeal: (id: string, data: MealProposal) => request<MealEvent>('/together/conversations/' + encodeURIComponent(id) + '/meals', { method: 'POST', body: JSON.stringify(data) }),
    mealRsvp: (id: string, meal: string, action: 'accept' | 'decline' | 'cancel') => request<MealEvent>('/together/conversations/' + encodeURIComponent(id) + '/meals/' + encodeURIComponent(meal) + '/rsvp/' + action, { method: 'POST' }),
    mealAttendance: (id: string, meal: string, recover = false) => request<MealEvent>('/together/conversations/' + encodeURIComponent(id) + '/meals/' + encodeURIComponent(meal) + '/attendance', { method: 'POST', body: JSON.stringify({ recover }) }),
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
    /** Add friend: follows them and asks them to follow back. */
    inviteFriend: (id: string) => request<Person>('/social/friends/' + encodeURIComponent(id) + '/request',
      { method: 'POST' }),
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
        !/^\/(social\/posts|together\/memories|together\/photos|together\/groups|together\/matching\/photos|auth\/avatars)\/[a-f0-9-]{36}\/image$/.test(path)) {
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
