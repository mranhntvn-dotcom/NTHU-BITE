import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useAuth } from '../src/auth/AuthProvider';
import { BiteAvatar } from '../src/components/BiteAvatar';
import { colors } from '../src/components/tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteLoadingState, PageHeader, Screen, layout } from '../src/components/ui';
import { useResource } from '../src/hooks/useResource';
import { activityDestination, activityText } from '../src/notifications/activity';
import { useNotifications } from '../src/notifications/NotificationProvider';

export default function NotificationsScreen() {
  const { api } = useAuth();
  const notices = useNotifications();
  const refreshNotifications = notices.refresh;
  const router = useRouter();
  const [unread, setUnread] = useState(false);
  const [cursor, setCursor] = useState<number | undefined>();
  const [history, setHistory] = useState<(number | undefined)[]>([]);
  const [revision, setRevision] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const load = useCallback((signal: AbortSignal) => api.notifications({ cursor, unread_only: unread }, signal), [api, cursor, unread]);
  const page = useResource(load, { revision });
  useFocusEffect(useCallback(() => { void refreshNotifications(); setRevision(v => v + 1); }, [refreshNotifications]));
  async function perform(action: () => Promise<void>) {
    setBusy(true); setError(null);
    try { await action(); page.reload(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not save your read status.'); }
    finally { setBusy(false); }
  }
  let previousGroup = '';
  return <Screen maxWidth={600}>
    <PageHeader title="Notifications" subtitle={notices.summary.total + ' unread'}
      action={<BiteButton title="Back" onPress={() => router.back()} />} />
    <View style={layout.row}>
      {['All', 'Unread'].map((label, index) => <BiteButton key={label} title={label} selected={unread === !!index}
        onPress={() => { setUnread(!!index); setCursor(undefined); setHistory([]); }} />)}
      <BiteButton title="Mark all as read" disabled={busy || !page.data || !notices.summary.total}
        onPress={() => { if (page.data) void perform(() => notices.markAll(page.data!.watermark)); }} />
    </View>
    {(error || page.error || notices.error) && <BiteError message={error ?? page.error ?? notices.error ?? ''} retry={page.reload} />}
    {page.loading && <BiteLoadingState />}
    {page.data?.items.length === 0 && <BiteEmptyState title="You’re all caught up" message="Your meal invitations and social activity will appear here." />}
    {page.data?.items.map(item => {
      const today = new Date().toDateString() === new Date(item.created_at * 1000).toDateString();
      const group = today ? 'Today' : 'Earlier';
      const heading = group !== previousGroup; previousGroup = group;
      return <View key={item.id} style={{ gap: 8 }}>
        {heading && <Text style={layout.heading}>{group}</Text>}
        <Pressable accessibilityRole="button" accessibilityLabel={activityText(item) + (item.read_at === null ? ', unread' : ', read')}
          onPress={() => router.push(activityDestination(item))}
          style={({ pressed }) => ({ flexDirection: 'row', gap: 12, alignItems: 'center', padding: 14, borderRadius: 12,
            backgroundColor: pressed || item.read_at === null ? colors.neutral : colors.surface })}>
          <BiteAvatar name={item.actor_name} size={40} />
          <View style={{ flex: 1, gap: 4 }}><Text style={{ color: colors.text, fontWeight: item.read_at === null ? '600' : '400' }}>
            {activityText(item)}</Text><Text style={layout.small}>{new Date(item.created_at * 1000).toLocaleString()}</Text></View>
          {item.read_at === null && <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: colors.notification }} />}
        </Pressable>
        {item.read_at === null && <BiteButton title="Mark as read" disabled={busy}
          onPress={() => { void perform(() => notices.mark([item.id])); }} />}
      </View>;
    })}
    <View style={layout.row}>
      {!!history.length && <BiteButton title="Previous notifications" onPress={() => {
        setCursor(history[history.length - 1]); setHistory(v => v.slice(0, -1));
      }} />}
      {!!page.data?.next_cursor && <BiteButton title="More notifications" onPress={() => {
        setHistory(v => [...v, cursor]); setCursor(page.data!.next_cursor!);
      }} />}
    </View>
  </Screen>;
}
