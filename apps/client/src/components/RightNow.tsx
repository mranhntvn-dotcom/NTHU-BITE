import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, ScrollView, Text, View, useWindowDimensions } from 'react-native';
import type { MealParty } from '../api/parties';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { dayAndTime, relativeTime } from '../table/format';
import { brutal, colors, typography } from './tokens';
import { layout } from './ui';

/** Lunch Board "Right now": invitations first, then the next open tables, so a post can turn into a seat. */
export function RightNow() {
  const { api } = useAuth(); const router = useRouter();
  const { width } = useWindowDimensions();
  const isMobile = width < 768;
  const [revision, setRevision] = useState(0);
  useFocusEffect(useCallback(() => { setRevision(v => v + 1); }, []));
  const page = useResource(useCallback((signal: AbortSignal) => api.parties(undefined, 0, signal, { scope: 'explore' }), [api]), { revision, retainData: true });
  const tables = (page.data?.items ?? []).filter(p => p.status === 'open' && (p.invited || p.joined || p.member_count < p.capacity))
    .sort((a, b) => Number(!!b.invited) - Number(!!a.invited) || a.scheduled_at - b.scheduled_at).slice(0, 6);
  const open = (p?: MealParty) => router.push({ pathname: '/together', params: p ? { tableId: p.id } : {} });

  if (page.data && tables.length === 0 && isMobile) {
    return (
      <View
        style={{
          flexDirection: 'row',
          alignItems: 'center',
          justifyContent: 'space-between',
          paddingHorizontal: 14,
          paddingVertical: 9,
          borderRadius: 10,
          borderWidth: 1.5,
          borderColor: colors.ink,
          backgroundColor: colors.surface,
        }}
      >
        <Pressable
          accessibilityRole="button"
          accessibilityLabel="Open a table"
          onPress={() => open()}
          style={({ pressed }) => ({
            flexDirection: 'row',
            alignItems: 'center',
            opacity: pressed ? 0.75 : 1,
          })}
        >
          <Text style={{ fontFamily: typography.monoBold, fontSize: 13, color: colors.primary, letterSpacing: 0.5 }}>
            + Open a table
          </Text>
        </Pressable>
        <Pressable
          accessibilityRole="link"
          accessibilityLabel="All tables"
          onPress={() => open()}
          hitSlop={{ top: 12, bottom: 12, left: 12, right: 12 }}
          style={({ pressed }) => ({ opacity: pressed ? 0.75 : 1 })}
        >
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: colors.secondary }}>
            All tables →
          </Text>
        </Pressable>
      </View>
    );
  }

  return <View style={{ gap: isMobile ? 8 : 10 }}>
    <View style={layout.between}>
      <Text style={{ fontFamily: typography.monoBold, fontSize: 12, letterSpacing: 2, color: colors.text }}>RIGHT NOW · OPEN TABLES</Text>
      <Pressable accessibilityRole="link" onPress={() => open()} hitSlop={{ top: 14, bottom: 14, left: 8, right: 8 }}>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: colors.primary }}>All tables</Text>
      </Pressable>
    </View>
    {page.data && tables.length === 0 && <Pressable accessibilityRole="button" onPress={() => open()}
      style={{ padding: 14, borderRadius: 12, borderWidth: 2, borderStyle: 'dashed', borderColor: colors.ink }}>
      <Text style={layout.small}>No open tables yet. Open one and the board will show it here.</Text>
    </Pressable>}
    {tables.length > 0 && <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 12, paddingBottom: 6, paddingRight: 6 }}>
      {tables.map(p => <Pressable key={p.id} accessibilityRole="button" onPress={() => open(p)}
        accessibilityLabel={`${p.invited ? 'Invitation: ' : ''}${p.title} at ${p.canteen_name}, ${dayAndTime(p.scheduled_at)}, ${p.member_count} of ${p.capacity} seats`}
        style={({ pressed }) => ({ width: 260, padding: 14, gap: 6, borderRadius: 14, ...brutal.slab(3, p.invited ? colors.amber : colors.surface),
          transform: [{ translateY: pressed ? 2 : 0 }] })}>
        <Text style={{ fontFamily: typography.monoBold, fontSize: 11, letterSpacing: 1, color: p.invited ? colors.onAccent : colors.terracotta }}>
          {p.invited ? 'YOU ARE INVITED' : p.joined ? 'YOUR TABLE' : relativeTime(p.scheduled_at).toUpperCase()}</Text>
        <Text numberOfLines={2} style={{ fontFamily: typography.displayBold, fontSize: 18, color: p.invited ? colors.onAccent : colors.text }}>{p.title}</Text>
        <Text numberOfLines={1} style={[layout.small, p.invited && { color: colors.onAccent }]}>{p.canteen_name} · {dayAndTime(p.scheduled_at)}</Text>
        <Text style={{ fontFamily: typography.mono, fontSize: 12, color: p.invited ? colors.onAccent : colors.text }}>
          {p.member_count}/{p.capacity} seated{p.visibility === 'private' ? ' · private' : ''}</Text>
      </Pressable>)}
    </ScrollView>}
  </View>;
}
