import { Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import type { TokenStore } from './session.ts';

const key = 'nthu-bite.session.v1';

export function createTokenStore(): TokenStore {
  if (Platform.OS === 'web') {
    // sessionStorage (leader decision 2026-11-19): a reload keeps the session, closing the tab ends it.
    // Falls back to memory when storage is blocked (private mode, sandboxed previews).
    let value: string | null = null;
    const store = () => { try { return globalThis.sessionStorage ?? null; } catch { return null; } };
    return {
      get: async () => { try { return store()?.getItem(key) ?? value; } catch { return value; } },
      set: async next => { value = next; try { store()?.setItem(key, next); } catch { /* memory only */ } },
      remove: async () => { value = null; try { store()?.removeItem(key); } catch { /* memory only */ } },
    };
  }
  return {
    get: () => SecureStore.getItemAsync(key),
    set: value => SecureStore.setItemAsync(key, value, {
      keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,
    }),
    remove: () => SecureStore.deleteItemAsync(key),
  };
}
