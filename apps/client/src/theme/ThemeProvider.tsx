import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import type { PropsWithChildren } from 'react';
import { AppState, Platform } from 'react-native';
import Animated, { FadeIn, useReducedMotion } from 'react-native-reanimated';
import * as SecureStore from 'expo-secure-store';
import { applyTheme, motion } from '../components/tokens';
import type { ThemeName } from '../components/tokens';
import { resolveTheme } from './resolve.ts';
import type { ThemePreference } from './resolve.ts';

/**
 * Day "Receipt" / Night "Night Market" (docs/features/SHARED-PROGRESSION.md section 7).
 * The preference is device-local. Auto follows Taipei time (night 18:00–05:00) and is re-checked
 * when the app returns to the foreground, never mid-task, so open forms are not remounted.
 */
const KEY = 'nthu-bite.theme.v1';

async function readPreference(): Promise<ThemePreference | null> {
  try {
    const value = Platform.OS === 'web' ? globalThis.localStorage?.getItem(KEY) : await SecureStore.getItemAsync(KEY);
    return value === 'auto' || value === 'day' || value === 'night' ? value : null;
  } catch { return null; }
}

async function writePreference(value: ThemePreference) {
  try {
    if (Platform.OS === 'web') globalThis.localStorage?.setItem(KEY, value);
    else await SecureStore.setItemAsync(KEY, value);
  } catch { /* the choice still applies for this session */ }
}

type ThemeContextValue = {
  preference: ThemePreference; theme: ThemeName; setPreference: (value: ThemePreference) => void;
};
const ThemeContext = createContext<ThemeContextValue>({ preference: 'auto', theme: 'day', setPreference: () => {} });
export const useTheme = () => useContext(ThemeContext);

// Apply before the first render so the first frame already has the right colors.
applyTheme(resolveTheme('auto', new Date()));

export function ThemeProvider({ children }: PropsWithChildren) {
  const reduced = useReducedMotion();
  const [preference, setPref] = useState<ThemePreference>('auto');
  const [theme, setTheme] = useState<ThemeName>(() => resolveTheme('auto', new Date()));

  const sync = useCallback((pref: ThemePreference) => {
    const next = resolveTheme(pref, new Date());
    applyTheme(next);
    setTheme(next);
  }, []);

  useEffect(() => {
    let alive = true;
    void readPreference().then(stored => { if (alive && stored) { setPref(stored); sync(stored); } });
    return () => { alive = false; };
  }, [sync]);

  useEffect(() => {
    const subscription = AppState.addEventListener('change', state => { if (state === 'active') sync(preference); });
    return () => subscription.remove();
  }, [preference, sync]);

  const setPreference = useCallback((value: ThemePreference) => {
    setPref(value); sync(value); void writePreference(value);
  }, [sync]);

  const value = useMemo(() => ({ preference, theme, setPreference }), [preference, theme, setPreference]);
  // Remounting on a theme change makes every `colors.x` read at render time pick up the new theme.
  return <ThemeContext.Provider value={value}>
    <Animated.View key={theme} style={{ flex: 1 }}
      entering={reduced ? undefined : FadeIn.duration(motion.theme)}>{children}</Animated.View>
  </ThemeContext.Provider>;
}
