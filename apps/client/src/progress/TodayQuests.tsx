import { useCallback, useState } from 'react';
import { useRouter } from 'expo-router';
import { Pressable, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { brutal, colors, palette, typography } from '../components/tokens';
import { useResource } from '../hooks/useResource';
import { LevelChip, Meter, RewardReceipt } from './ProgressParts';

/**
 * Discover strip: level, today's three quests and a link to the Club Pass. It also prints a
 * reward receipt for unlocks the user has not seen yet. Hidden when progression is unavailable.
 */
export function TodayQuests() {
  const { api } = useAuth();
  const router = useRouter();
  const [dismissed, setDismissed] = useState(false);
  const me = useResource(useCallback((s: AbortSignal) => api.progressMe(s), [api]));
  const quests = useResource(useCallback((s: AbortSignal) => api.quests(s), [api]));
  if (!me.data || !quests.data) return null;
  const unseen = me.data.unseen_unlocks;
  const closeUnlocks = () => {
    setDismissed(true);
    void api.markUnlocksSeen(unseen.map(u => u.key)).catch(() => undefined);
  };
  const ready = quests.data.daily.filter(q => q.status === 'completed').length;
  return <View testID="today-quests" style={{ ...brutal.slab(4), borderRadius: brutal.radius.card + 4, padding: 14, gap: 10 }}>
    <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <Text style={{ fontFamily: typography.displayBold, color: colors.text, fontSize: 17 }}>Today’s quests</Text>
        {ready > 0 && <View style={{ ...brutal.slab(2, palette.mint), borderRadius: brutal.radius.chip, paddingHorizontal: 8, paddingVertical: 2 }}>
          <Text style={{ fontFamily: typography.monoBold, color: colors.onAccent, fontSize: 11 }}>{ready} READY</Text></View>}
      </View>
      <LevelChip level={me.data.level} onPress={() => router.push('/progress')} />
    </View>
    {quests.data.daily.map(q => <View key={q.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
      <Text numberOfLines={1} style={{ flex: 1.4, fontFamily: typography.bodyMedium, color: colors.text, fontSize: 13,
        textDecorationLine: q.status === 'claimed' ? 'line-through' : 'none' }}>{q.title}</Text>
      <View style={{ flex: 1 }}><Meter value={q.progress} max={q.target} tone={q.status === 'active' ? palette.amber : palette.mint}
        label={`${q.title}: ${q.progress} of ${q.target}`} /></View>
      <Text style={{ width: 52, textAlign: 'right', fontFamily: typography.mono, color: colors.secondary, fontSize: 11 }}>+{q.reward.xp} XP</Text>
    </View>)}
    <Pressable accessibilityRole="button" accessibilityLabel="Open Club Pass" onPress={() => router.push('/progress')}
      style={{ minHeight: brutal.touchTarget, justifyContent: 'center' }}>
      <Text style={{ fontFamily: typography.bodyBold, color: colors.link, fontSize: 14 }}>Open Club Pass · stamps, badges, leaderboard →</Text>
    </Pressable>
    <RewardReceipt visible={!dismissed && unseen.length > 0} unlocks={unseen} onClose={closeUnlocks}
      onEquip={() => { closeUnlocks(); router.push({ pathname: '/profile', params: { studio: '1' } }); }} />
  </View>;
}
