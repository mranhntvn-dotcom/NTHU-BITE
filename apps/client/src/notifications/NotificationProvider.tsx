import { useRouter } from 'expo-router';
import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import type { PropsWithChildren } from 'react';
import { AppState, Platform, Pressable, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import type { Activity, ActivitySummary } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { colors } from '../components/tokens';
import { activityDestination, activityText } from './activity';

const empty: ActivitySummary = { total: 0, social: 0, together: 0, incoming: 0, watermark: 0, targets: [] };
const Context = createContext<{
  summary: ActivitySummary; error: string | null; refresh: () => Promise<void>;
  mark: (ids: number[]) => Promise<void>; markAll: (watermark: number) => Promise<void>;
  acknowledge: (targetType: string, targetId: string, kinds?: string[], seenDetails?: string[]) => Promise<void>;
} | null>(null);

export function NotificationProvider({ children }: PropsWithChildren) {
  const { state } = useAuth();
  return <NotificationSession key={state.phase === 'authenticated' ? state.user?.id + ':' + state.expiresAt : 'anonymous'}>
    {children}
  </NotificationSession>;
}

function NotificationSession({ children }: PropsWithChildren) {
  const { api, state } = useAuth();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const [summary, setSummary] = useState(empty);
  const [error, setError] = useState<string | null>(null);
  const [banner, setBanner] = useState<Activity | null>(null);
  const alive = useRef(true);
  const controller = useRef<AbortController | null>(null);
  const version = useRef(0);
  const delivering = useRef<number | null>(null);
  const refreshing = useRef<Promise<void> | null>(null);
  const failures = useRef(0);
  const mutations = useRef<Promise<void>>(Promise.resolve());
  const active = state.phase === 'authenticated';
  const refresh = useCallback(async () => {
    if (!active || !alive.current) return;
    if (refreshing.current) return refreshing.current;
    const epoch = version.current;
    const request = new AbortController(); controller.current = request;
    const task = (async () => {
    try {
      const next = await api.notificationSummary(request.signal);
      if (!alive.current || request.signal.aborted || epoch !== version.current) return;
      setSummary(next); setError(null); failures.current = 0;
      if (delivering.current === null) { delivering.current = next.watermark; return; }
      if (next.watermark > delivering.current) {
        let count = 0;
        do {
          const page = await api.notifications({ after: delivering.current }, request.signal);
          if (!alive.current || request.signal.aborted || epoch !== version.current) return;
          for (const item of page.items) {
            delivering.current = Math.max(delivering.current ?? 0, item.id);
            if (item.read_at === null) setBanner(item);
          }
          if (!page.next_cursor || !page.items.length) break;
        } while (++count < 10);
      }
    } catch (reason) {
      if (alive.current && !request.signal.aborted) {
        failures.current += 1;
        setError(reason instanceof Error ? reason.message : 'Could not refresh notifications.');
      }
    } finally { refreshing.current = null; }
    })();
    refreshing.current = task;
    return task;
  }, [api, active]);
  useEffect(() => {
    alive.current = true;
    if (!active) return () => { alive.current = false; };
    let timer: ReturnType<typeof setTimeout> | undefined;
    let generation = 0;
    const visible = () => AppState.currentState === 'active' &&
      (Platform.OS !== 'web' || typeof document === 'undefined' || !document.hidden);
    async function tick(epoch: number) {
      if (!alive.current || !visible() || epoch !== generation) return;
      await refresh();
      if (alive.current && visible() && epoch === generation) {
        timer = setTimeout(() => { void tick(epoch); }, Math.min(60000, 15000 * 2 ** Math.min(2, failures.current)));
      }
    }
    const wake = () => {
      generation += 1;
      if (timer) clearTimeout(timer);
      if (!visible()) controller.current?.abort();
      else void tick(generation);
    };
    void tick(generation);
    const subscription = AppState.addEventListener('change', wake);
    if (Platform.OS === 'web' && typeof document !== 'undefined') document.addEventListener('visibilitychange', wake);
    return () => {
      alive.current = false; controller.current?.abort(); if (timer) clearTimeout(timer);
      subscription.remove();
      if (Platform.OS === 'web' && typeof document !== 'undefined') document.removeEventListener('visibilitychange', wake);
    };
  }, [active, refresh]);
  useEffect(() => {
    if (!banner) return;
    const timer = setTimeout(() => setBanner(null), 4000);
    return () => clearTimeout(timer);
  }, [banner]);
  const mutate = useCallback((action: () => Promise<ActivitySummary>) => {
    const next = mutations.current.catch(() => undefined).then(async () => {
      if (!alive.current) return;
      version.current += 1;
      const value = await action();
      version.current += 1;
      if (alive.current) { setSummary(value); setError(null); }
    });
    mutations.current = next;
    return next;
  }, []);
  const mark = useCallback((ids: number[]) => ids.length ? mutate(() => api.readNotifications(ids)) : Promise.resolve(), [api, mutate]);
  const markAll = useCallback((watermark: number) => mutate(() => api.readAllNotifications(watermark)), [api, mutate]);
  const acknowledge = useCallback(async (targetType: string, targetId: string, kinds?: string[], seenDetails?: string[]) => {
    // Only exact displayed targets, never an entire tab or unloaded pages.
    let cursor: number | undefined;
    let watermark: number | undefined;
    do {
      const page = await api.notifications({ unread_only: true, cursor });
      watermark ??= page.watermark;
      if (!alive.current) return;
      const ids = page.items.filter(item => item.id <= watermark! && item.target_type === targetType && item.target_id === targetId &&
        (!kinds || kinds.includes(item.kind)) && (!seenDetails || item.detail_id === null || seenDetails.includes(item.detail_id))).map(item => item.id);
      if (ids.length) await mark(ids);
      cursor = page.next_cursor ?? undefined;
    } while (cursor !== undefined);
  }, [api, mark]);
  return <Context.Provider value={{ summary, error, refresh, mark, markAll, acknowledge }}>
    {children}
    {banner && <View style={{ position: 'absolute', top: insets.top + 12, left: 16, right: 16,
      maxWidth: 500, alignSelf: 'center', backgroundColor: colors.text, borderRadius: 16, flexDirection: 'row',
      padding: 14, zIndex: 1000 }}>
      <Pressable accessibilityRole="button" style={{ flex: 1, minHeight: 44, justifyContent: 'center' }}
        onPress={() => { const item = banner; setBanner(null); router.push(activityDestination(item)); }}>
        <Text accessibilityLiveRegion="polite" style={{ color: colors.surface, fontWeight: '600' }}>{activityText(banner)}</Text>
      </Pressable>
      <Pressable accessibilityRole="button" accessibilityLabel="Dismiss notification" onPress={() => setBanner(null)}
        style={{ minWidth: 44, minHeight: 44, alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ color: colors.surface, fontSize: 24 }}>×</Text>
      </Pressable>
    </View>}
  </Context.Provider>;
}

export function useNotifications() {
  const value = useContext(Context);
  if (!value) throw new Error('NotificationProvider is required');
  return value;
}
