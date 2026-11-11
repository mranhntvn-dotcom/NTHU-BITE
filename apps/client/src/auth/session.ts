import { ApiError, createApiClient } from '../api/client.ts';
import type { ApiClient, ApiOptions } from '../api/client.ts';
import type { AccountPreferences } from '../api/experiences.ts';
import type { Credentials, Profile, ProfileUpdate, Registration, SessionResponse } from '../api/types.ts';

export type TokenStore = {
  get: () => Promise<string | null>;
  set: (value: string) => Promise<void>;
  remove: () => Promise<void>;
};
export type SavedSession = { access_token: string; expires_at: number };
export type AuthState = {
  phase: 'restoring' | 'anonymous' | 'authenticated' | 'connection-error';
  user: Profile | null;
  expiresAt: number | null;
  message: string | null;
};

export function parseSavedSession(value: string | null, nowSeconds: number): SavedSession | null {
  if (!value) return null;
  try {
    const parsed: unknown = JSON.parse(value);
    if (typeof parsed !== 'object' || parsed === null) return null;
    const session = parsed as SavedSession;
    if (Object.keys(session).some(key => key !== 'access_token' && key !== 'expires_at')) return null;
    if (typeof session.access_token !== 'string' || session.access_token.length < 32 ||
        session.access_token.length > 512 || !Number.isInteger(session.expires_at) ||
        session.expires_at <= nowSeconds) return null;
    return session;
  } catch { return null; }
}

/** Independent of React/Expo: expiry and stale-request handling have Node tests. */
export class SessionManager {
  api: ApiClient;
  private store: TokenStore;
  private now: () => number;
  private saved: SavedSession | null = null;
  private generation = 0;
  private storageQueue: Promise<void> = Promise.resolve();
  private listeners = new Set<() => void>();
  private state: AuthState = { phase: 'restoring', user: null, expiresAt: null, message: null };

  constructor(store: TokenStore, options: Omit<ApiOptions, 'getToken' | 'onUnauthorized'>,
    now = () => Math.floor(Date.now() / 1000)) {
    this.store = store;
    this.now = now;
    this.api = createApiClient({
      ...options,
      getToken: async () => {
        await this.expireIfNeeded();
        return this.saved?.access_token ?? null;
      },
      onUnauthorized: tokenUsed => this.clear(tokenUsed),
    });
  }

  getState = () => this.state;
  subscribe = (listener: () => void) => {
    this.listeners.add(listener);
    return () => { this.listeners.delete(listener); };
  };

  private emit(state: AuthState) {
    this.state = state;
    this.listeners.forEach(listener => listener());
  }

  private queued<T>(operation: () => Promise<T>): Promise<T> {
    const next = this.storageQueue.then(operation);
    this.storageQueue = next.then(() => undefined, () => undefined);
    return next;
  }

  async clear(tokenUsed?: string) {
    if (tokenUsed && this.saved?.access_token !== tokenUsed) return;
    this.generation += 1;
    this.saved = null;
    this.emit({ phase: 'anonymous', user: null, expiresAt: null, message: null });
    try { await this.queued(() => this.store.remove()); } catch {
      this.emit({ ...this.state, message: 'Secure storage could not be cleared. Try again.' });
    }
  }

  async expireIfNeeded() {
    if (this.saved && this.saved.expires_at <= this.now()) await this.clear(this.saved.access_token);
  }

  async restore() {
    const generation = ++this.generation;
    this.emit({ phase: 'restoring', user: null, expiresAt: null, message: null });
    let encoded: string | null;
    try { encoded = await this.queued(() => this.store.get()); } catch {
      if (generation === this.generation) {
        this.emit({ phase: 'anonymous', user: null, expiresAt: null,
          message: 'Secure storage is unavailable. Please sign in.' });
      }
      return;
    }
    if (generation !== this.generation) return;
    const saved = parseSavedSession(encoded, this.now());
    if (!saved) { await this.clear(); return; }
    this.saved = saved;
    try {
      const user = await this.api.me();
      if (generation !== this.generation) return;
      this.emit({ phase: 'authenticated', user, expiresAt: saved.expires_at, message: null });
    } catch (error) {
      if (generation !== this.generation) return;
      this.emit({ phase: 'connection-error', user: null, expiresAt: saved.expires_at,
        message: error instanceof ApiError ? error.message : 'Could not restore your session.' });
    }
  }

  private async accept(response: SessionResponse, generation: number) {
    if (generation !== this.generation) return;
    const saved = parseSavedSession(JSON.stringify({
      access_token: response.access_token, expires_at: response.expires_at,
    }), this.now());
    if (!saved) throw new ApiError('Invalid session response', 0, 'response');
    this.saved = saved;
    let message: string | null = null;
    try { await this.queued(() => this.store.set(JSON.stringify(saved))); } catch {
      message = 'Signed in for this session. Secure storage is unavailable.';
    }
    if (generation !== this.generation) return;
    this.emit({ phase: 'authenticated', user: response.user, expiresAt: saved.expires_at, message });
  }

  async login(data: Credentials) {
    const generation = ++this.generation;
    const response = await this.api.login(data);
    await this.accept(response, generation);
  }

  async register(data: Registration) {
    const generation = ++this.generation;
    const response = await this.api.register(data);
    await this.accept(response, generation);
  }

  async logout() {
    const tokenUsed = this.saved?.access_token;
    try { await this.api.logout(); } catch (error) {
      if (!(error instanceof ApiError && error.status === 401)) throw error;
    }
    await this.clear(tokenUsed);
  }

  async updateProfile(data: ProfileUpdate) {
    const generation = this.generation;
    const user = await this.api.updateProfile(data);
    if (generation === this.generation) this.emit({ ...this.state, user });
    return user;
  }

  async updatePreferences(data: AccountPreferences) {
    const generation = this.generation;
    await this.api.savePreferences(data);
    const user = await this.api.me();
    if (generation === this.generation) this.emit({ ...this.state, user });
    return user;
  }

  async updatePrivacy(isPrivate: boolean, approvePending: boolean) {
    const generation = this.generation;
    await this.api.setPrivacy(isPrivate, approvePending);
    const user = await this.api.me();
    if (generation === this.generation) this.emit({ ...this.state, user });
    return user;
  }

  async updateAvatar(image: string | null) {
    const generation = this.generation;
    const user = image === null ? await this.api.removeAvatar() : await this.api.setAvatar(image);
    if (generation === this.generation) this.emit({ ...this.state, user });
    return user;
  }
}
