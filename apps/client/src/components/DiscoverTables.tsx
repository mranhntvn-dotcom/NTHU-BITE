import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { relativeTime } from '../table/format';
import { BiteIcon } from './BiteIcon';
import { brutal, colors, palette, typography } from './tokens';
import { layout } from './ui';

const clock = (at: number) => new Date(at * 1000).toLocaleTimeString('en-US', { timeZone: 'Asia/Taipei', hour: '2-digit', minute: '2-digit', hour12: false });

/** Discover side column: invitations first, then the next open tables. Joining happens in Table. */
export function DiscoverTables() {
  const { api } = useAuth();
  const router = useRouter();
  const [revision, setRevision] = useState(0);
  const tables = useResource(useCallback((signal: AbortSignal) => api.parties(undefined, 0, signal), [api]), { revision, retainData: true });
  useFocusEffect(useCallback(() => {
    setRevision(value => value + 1);
    const refresh = setInterval(() => setRevision(value => value + 1), 60000);
    return () => clearInterval(refresh);
  }, []));
  const open = (tables.data?.items ?? []).filter(p => p.status === 'open' && p.scheduled_at * 1000 > Date.now() &&
    (p.joined || p.invited || p.member_count < p.capacity))
    .sort((a, b) => Number(!!b.invited) - Number(!!a.invited) || a.scheduled_at - b.scheduled_at).slice(0, 3);
  const go = (tableId?: string) => router.push({ pathname: '/together', params: tableId ? { tableId } : {} });
  return <View style={{ ...brutal.slab(4, colors.surface), borderRadius: 16, padding: 18, gap: 12 }}>
    <Text style={{ fontFamily: typography.monoBold, fontSize: 12, letterSpacing: 2, color: colors.text }}>RIGHT NOW · OPEN TABLES</Text>
    {tables.data && open.length === 0 && <Text style={layout.small}>No open tables yet. Yours could be the first.</Text>}
    {open.map(p => {
      const hot = !!p.invited;
      const ink = hot ? palette.onAccent : colors.text;
      return <Pressable key={p.id} accessibilityRole="button" onPress={() => go(p.id)}
        accessibilityLabel={`${hot ? 'Invitation: ' : ''}${p.title}, ${clock(p.scheduled_at)}, ${p.member_count} of ${p.capacity} seated`}
        style={({ pressed }) => ({ borderWidth: 2, borderColor: colors.ink, borderRadius: 12, padding: 12, gap: 3,
          backgroundColor: hot ? palette.amber : pressed ? colors.neutral : colors.surface })}>
        <Text style={{ fontFamily: typography.monoBold, fontSize: 11, color: hot ? ink : colors.secondary }}>
          {(hot ? 'YOU ARE INVITED · ' : p.joined ? 'YOUR TABLE · ' : '') + relativeTime(p.scheduled_at).toUpperCase()}</Text>
        <Text numberOfLines={1} style={{ fontFamily: typography.displayBold, fontSize: 19, color: ink }}>{p.title}</Text>
        <Text style={{ fontFamily: typography.body, fontSize: 13, color: ink }}>
          {clock(p.scheduled_at)} · {p.member_count}/{p.capacity} seated{p.visibility === 'private' ? ' · private' : ''}</Text>
      </Pressable>;
    })}
    <Pressable accessibilityRole="link" onPress={() => go()} style={{ minHeight: 40, flexDirection: 'row', alignItems: 'center', gap: 6 }}>
      <Text style={{ fontFamily: typography.bodyBold, fontSize: 14, color: colors.link }}>{open.length ? 'All tables' : 'Open a table'}</Text>
      <BiteIcon name="arrow-forward-outline" size={16} color={colors.link} />
    </Pressable>
  </View>;
}

/** Food passport shortcut card. */
export function PassportCard() {
  const { api } = useAuth();
  const router = useRouter();
  const stats = useResource(useCallback((signal: AbortSignal) => api.clubStats('week', signal), [api]));
  return <Pressable accessibilityRole="button" accessibilityLabel="Open your food passport" onPress={() => router.push('/profile')}
    style={({ pressed }) => ({ ...brutal.slab(4, palette.coral), borderRadius: 16, padding: 18, gap: 4, opacity: pressed ? 0.85 : 1 })}>
    <Text style={{ fontFamily: typography.displayBold, fontSize: 20, color: palette.onAccent }}>Food passport →</Text>
    <Text style={{ fontFamily: typography.body, fontSize: 13, color: palette.onAccent }}>
      {stats.data ? `${stats.data.meal_count} recorded ${stats.data.meal_count === 1 ? 'meal' : 'meals'} this week.` : 'Your favorites and food story.'}</Text>
  </Pressable>;
}
