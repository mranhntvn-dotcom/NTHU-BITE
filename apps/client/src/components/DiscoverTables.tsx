import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { MotionView } from '../motion/MotionView';
import { BiteIcon } from './BiteIcon';
import { colors, typography } from './tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteLoadingState, layout } from './ui';

/** A preview of server-visible tables; joining always happens in the Table flow. */
export function DiscoverTables() {
  const { api } = useAuth();
  const router = useRouter();
  const [revision, setRevision] = useState(0);
  const tables = useResource(useCallback((signal: AbortSignal) => api.parties(undefined, 0, signal), [api]), { revision });
  const stats = useResource(useCallback((signal: AbortSignal) => api.clubStats('week', signal), [api]), { revision });
  useFocusEffect(useCallback(() => {
    setRevision(value => value + 1);
    const refresh = setInterval(() => setRevision(value => value + 1), 60000);
    return () => clearInterval(refresh);
  }, []));
  const open = tables.data?.items.filter(party => party.status === 'open' &&
    party.scheduled_at * 1000 > Date.now() && (party.joined || party.member_count < party.capacity)).slice(0, 3) ?? [];
  return <MotionView variant="reveal" style={{ gap: 18 }}>
    <View style={{ gap: 8 }}>
      <Text style={[layout.small, { letterSpacing: 1.5, textTransform: 'uppercase' }]}>A seat with your name on it</Text>
      <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold,
        fontSize: 32, lineHeight: 37, color: colors.text }}>Find your people.</Text>
      <View style={{ alignSelf: 'flex-start' }}><BiteButton title="See open tables" onPress={() => router.push('/together')} /></View>
    </View>
    {tables.loading && <BiteLoadingState />}
    {tables.error && <BiteError message={tables.error} retry={tables.reload} />}
    {!tables.loading && !tables.error && open.length === 0 && <BiteEmptyState title="The next table could be yours."
      message="Open a table for an upcoming meal and let people find a seat." />}
    {open.map(party => <View key={party.id} style={{ padding: 20, gap: 12,
      backgroundColor: colors.surface, borderRadius: 22, borderWidth: 1,
      borderColor: colors.border, borderTopWidth: 5, borderTopColor: colors.primary }}>
      <View style={layout.between}>
        <Text style={[layout.small, { color: colors.primary, flex: 1 }]}>{party.canteen_name}</Text>
        <View style={{ backgroundColor: colors.accent, borderRadius: 20, paddingHorizontal: 10, paddingVertical: 5 }}>
          <Text style={{ color: colors.onAccent, fontFamily: typography.bodyBold, fontSize: 11 }}>
            {party.joined ? 'YOUR TABLE' : `${party.capacity - party.member_count} SEATS LEFT`}
          </Text>
        </View>
      </View>
      <Text style={{ fontFamily: typography.displayBold, color: colors.onAccent, fontSize: 23, lineHeight: 28 }}>{party.title}</Text>
      <Text style={layout.small}>{new Date(party.scheduled_at * 1000).toLocaleString('en-US', {
        timeZone: 'Asia/Taipei', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit',
      })} · Taiwan time</Text>
      {!!party.note && <Text style={layout.subtitle} numberOfLines={3}>{party.note}</Text>}
      <View style={layout.between}>
        <Text style={layout.small}>{party.member_count}/{party.capacity} at the table</Text>
        <BiteButton title={party.joined ? 'Open my table' : 'View table'} onPress={() => router.push('/together')} />
      </View>
    </View>)}
    <Pressable accessibilityRole="button" accessibilityLabel="Open your food passport" onPress={() => router.push('/profile')}
      style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 14, padding: 22,
        backgroundColor: colors.terracotta, borderRadius: 22, opacity: pressed ? 0.8 : 1 })}>
      <BiteIcon name="book-outline" size={28} color={colors.surface} />
      <View style={{ flex: 1, gap: 6 }}>
        <Text style={{ color: colors.surface, fontFamily: typography.displayBold, fontSize: 24, lineHeight: 28 }}>Your food passport</Text>
        <Text style={{ color: colors.surface, fontFamily: typography.body, fontSize: 12, lineHeight: 18 }}>
          {stats.data ? `${stats.data.meal_count} recorded ${stats.data.meal_count === 1 ? 'meal' : 'meals'} this week. Your own food story.` : 'Your favorites, your stories, your campus.'}
        </Text>
      </View>
      <BiteIcon name="arrow-forward-outline" size={21} color={colors.surface} />
    </Pressable>
  </MotionView>;
}
