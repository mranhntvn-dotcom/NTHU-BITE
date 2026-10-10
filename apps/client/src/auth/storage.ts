import { Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import type { TokenStore } from './session.ts';

const key = 'nthu-bite.session.v1';

export function createTokenStore(): TokenStore {
  if (Platform.OS === 'web') {
    // Deliberately memory-only: refreshing the browser requires signing in again.
    let value: string | null = null;
    return { get: async () => value, set: async next => { value = next; },
      remove: async () => { value = null; } };
  }
  return {
    get: () => SecureStore.getItemAsync(key),
    set: value => SecureStore.setItemAsync(key, value, {
      keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY,
    }),
    remove: () => SecureStore.deleteItemAsync(key),
  };
}
