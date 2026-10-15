import { useFocusEffect, useLocalSearchParams } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { AppState, Platform, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import Animated, { useAnimatedRef, useAnimatedScrollHandler, useSharedValue } from 'react-native-reanimated';
import type { TogetherSession } from '../../src/api/types';
import { useAuth } from '../../src/auth/AuthProvider';
import { ConnectionsPanel } from '../../src/components/ConnectionsPanel';
import { FlameStreak } from '../../src/components/FlameStreak';
import { MealCard } from '../../src/components/MealCard';
import { NotificationBell } from '../../src/components/NotificationBell';
import { VenuePicker } from '../../src/components/VenuePicker';
import { colors } from '../../src/components/tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteLoadingState, BiteSheet, PageHeader, layout } from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { useNotifications } from '../../src/notifications/NotificationProvider';

export default function TogetherScreen() {
  const { api, state } = useAuth();
  const notifications = useNotifications();
  const refreshNotifications = notifications.refresh;
  const markNotification = notifications.mark;
  const { sessionId, notificationId } = useLocalSearchParams<{ sessionId?: string; notificationId?: string }>();
  const [inviting, setInviting] = useState(false);
  const [canteen, setCanteen] = useState<number | undefined>();
  const [offset, setOffset] = useState(0);
  const [revision, setRevision] = useState(0);
  const [overrides, setOverrides] = useState<Record<string, TogetherSession>>({});
  const scrollY = useSharedValue(0);
  const viewport = useAnimatedRef<View>();
  const scroll = useAnimatedScrollHandler(event => { scrollY.set(event.contentOffset.y); });
  const load = useCallback((signal: AbortSignal) => api.sessions(offset, signal), [api, offset]);
  const loadStreaks = useCallback((signal: AbortSignal) => api.streaks(signal), [api]);
  const loadMode = useCallback(() => api.health(), [api]);
  const mode = useResource(loadMode, { revision });
  const loadTarget = useCallback((signal: AbortSignal) => sessionId ? api.session(sessionId, signal) : Promise.resolve(null), [api, sessionId]);
  const sessions = useResource(load, { revision, retainData: true });
  const streaks = useResource(loadStreaks, { revision, retainData: true });
  const target = useResource(loadTarget, { revision, retainData: true });
  useFocusEffect(useCallback(() => {
    setRevision(value => value + 1);
    void refreshNotifications();
    const timer = setInterval(() => {
      if (AppState.currentState === 'active' &&
          (Platform.OS !== 'web' || typeof document === 'undefined' || !document.hidden)) setRevision(value => value + 1);
    }, 15000);
    return () => clearInterval(timer);
  }, [refreshNotifications]));
  useEffect(() => {
    if (target.data && notificationId && /^\d+$/.test(notificationId)) {
      void markNotification([Number(notificationId)]).catch(() => undefined);
    }
  }, [target.data, notificationId, markNotification]);
  useEffect(() => { if (sessions.data || target.data) setOverrides({}); }, [sessions.data, target.data]);
  const rows = target.data ? [target.data, ...(sessions.data ?? []).filter(s => s.id !== target.data?.id)] : sessions.data ?? [];
  function changed(value: TogetherSession) {
    setOverrides(previous => ({ ...previous, [value.id]: value }));
    streaks.reload();
    void notifications.refresh();
  }
  return <SafeAreaView style={{ flex: 1, backgroundColor: colors.background }} edges={['top', 'left', 'right']}>
    <Animated.View ref={viewport} style={{ flex: 1 }}>
      <Animated.FlatList data={rows} keyExtractor={item => item.id} onScroll={scroll} scrollEventThrottle={16}
        contentContainerStyle={{ padding: 16, paddingBottom: 32, width: '100%', maxWidth: 720, alignSelf: 'center' }}
        ListHeaderComponent={<View style={{ gap: 16, marginBottom: 16 }}>
          <PageHeader title="Together" subtitle="One canteen. Two photos. A meal worth keeping."
            action={<View style={layout.row}><NotificationBell /><BiteButton title="Invite partner" onPress={() => setInviting(true)} /></View>} />
          <Text style={layout.heading}>Your shared flames</Text>
          {mode.data?.together_confirmation_mode === 'test' && <Text style={{ color: colors.brandPurple, fontWeight: '600' }}>Dorm test · GPS is off. Confirm here and take one photo each.</Text>}
          {streaks.loading && !streaks.data && <BiteLoadingState />}
          {streaks.error && <BiteError message={streaks.error} retry={streaks.reload} />}
          {streaks.data?.map(streak => <FlameStreak key={streak.partner_id} streak={streak} />)}
          {streaks.data?.length === 0 && <BiteEmptyState title="Start a shared flame" message="Invite a friend, meet at a canteen, confirm GPS and capture a meal together." />}
          <Text style={layout.small}>Up to 3 points per pair each Taiwan day, at least 3 hours apart. Keep your next credited meal within 72 hours.</Text>
          <View style={layout.between}><Text style={layout.heading}>Your meal timeline</Text>
            <BiteButton title="Refresh meals" onPress={() => { setOverrides({}); setRevision(v => v + 1); }} /></View>
          {sessions.loading && !sessions.data && <BiteLoadingState />}
          {sessions.error && <BiteError message={sessions.error} retry={sessions.reload} />}
          {target.error && <BiteError message={target.error} retry={target.reload} />}
        </View>}
        ListEmptyComponent={!sessions.loading ? <BiteEmptyState title="Make your first meal together"
          message="Choose a canteen and invite a friend. Both people confirm on arrival and take their own photo." /> : null}
        renderItem={({ item }) => {
          const value = overrides[item.id] ?? item;
          return <MealCard key={item.id} session={value} scrollY={scrollY} viewportRef={viewport} onChanged={changed}
            initialOpen={sessionId === item.id}
            recoverable={streaks.data?.some(s => s.partner_id === (value.inviter_id === state.user?.id ? value.invitee_id : value.inviter_id) && s.state === 'recoverable' && s.recovery_uses_remaining > 0)} />;
        }}
        ListFooterComponent={<View style={layout.row}>
          {offset > 0 && <BiteButton title="Previous meals" onPress={() => setOffset(v => Math.max(0, v - 20))} />}
          {sessions.data?.length === 20 && <BiteButton title="More meals" onPress={() => setOffset(v => v + 20)} />}
        </View>}
      />
    </Animated.View>
    <BiteSheet title="Invite a meal partner" visible={inviting} onClose={() => setInviting(false)}>
      {inviting && <View style={{ gap: 16 }}>
        <VenuePicker gpsOnly selected={canteen} onSelect={setCanteen} />
        {canteen && <ConnectionsPanel onInvite={async person => {
          const result = await api.inviteFriend(person.user_id, canteen);
          setOffset(0); setInviting(false); changed(result); setRevision(value => value + 1);
        }} />}
      </View>}
    </BiteSheet>
  </SafeAreaView>;
}
