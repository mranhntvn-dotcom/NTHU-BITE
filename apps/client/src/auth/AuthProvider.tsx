import { createContext, useContext, useEffect, useState, useSyncExternalStore } from 'react';
import type { PropsWithChildren } from 'react';
import type { ApiClient } from '../api/client.ts';
import { SessionManager } from './session.ts';
import type { AuthState } from './session.ts';
import { createTokenStore } from './storage';

const AuthContext = createContext<{
  manager: SessionManager; api: ApiClient; state: AuthState;
} | null>(null);

export function AuthProvider({ children }: PropsWithChildren) {
  const [manager] = useState(() => new SessionManager(createTokenStore(), {
    baseUrl: process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000/api/v1',
  }));
  const state = useSyncExternalStore(manager.subscribe, manager.getState, manager.getState);
  useEffect(() => { void manager.restore(); }, [manager]);
  useEffect(() => {
    if (state.expiresAt === null) return;
    const timer = setTimeout(() => { void manager.expireIfNeeded(); },
      Math.max(0, state.expiresAt * 1000 - Date.now()));
    return () => clearTimeout(timer);
  }, [manager, state.expiresAt]);
  return <AuthContext.Provider value={{ manager, api: manager.api, state }}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('AuthProvider is required');
  return context;
}
