import { useCallback, useState } from 'react';
import { useFocusEffect, useRouter } from 'expo-router';
import { Text, View } from 'react-native';
import type { ClaimResult, LeaderScope, Quest } from '../src/api/progress';
import { useAuth } from '../src/auth/AuthProvider';
import { BiteButton, BiteChip, BiteError, BiteLoadingState, PageHeader, Screen, layout } from '../src/components/ui';
import { useResource } from '../src/hooks/useResource';
import {
  AchievementShelf, LeaderboardList, LevelCard, QuestTicket, RewardReceipt, StampPage,
} from '../src/progress/ProgressParts';
import { Tip } from '../src/tutorial/TipBubble';

/**
 * Club Pass: the progression hub (docs/features/SHARED-PROGRESSION.md sections 1–4).
 * Level, quests, Food Passport stamps, achievements and leaderboards in one place.
 */
export default function ProgressScreen() {
  const { api } = useAuth();
  const router = useRouter();
  const [revision, setRevision] = useState(0);
  const [period, setPeriod] = useState<'daily' | 'weekly'>('daily');
  const [scope, setScope] = useState<LeaderScope>('friends');
  const [season, setSeason] = useState<'season' | 'all'>('season');
  const [claiming, setClaiming] = useState<string | null>(null);
  const [claimError, setClaimError] = useState<string | null>(null);
  const [reward, setReward] = useState<ClaimResult | null>(null);
  useFocusEffect(useCallback(() => { setRevision(v => v + 1); }, []));

  const me = useResource(useCallback((s: AbortSignal) => api.progressMe(s), [api]), { revision });
  const quests = useResource(useCallback((s: AbortSignal) => api.quests(s), [api]), { revision });
  const stamps = useResource(useCallback((s: AbortSignal) => api.stamps(s), [api]), { revision });
  const achievements = useResource(useCallback((s: AbortSignal) => api.achievements(s), [api]), { revision });
  const board = useResource(useCallback((s: AbortSignal) => api.leaderboard(scope, season, s), [api, scope, season]), { revision });

  async function claim(quest: Quest) {
    if (claiming) return;
    setClaiming(quest.id); setClaimError(null);
    try { setReward(await api.claimQuest(quest.id)); setRevision(v => v + 1); }
    catch (e) { setClaimError(e instanceof Error ? e.message : 'Could not claim this reward.'); }
    finally { setClaiming(null); }
  }

  const list = quests.data ? (period === 'daily' ? quests.data.daily : quests.data.weekly) : [];
  const resetAt = quests.data ? new Date((period === 'daily' ? quests.data.resets.daily : quests.data.resets.weekly) * 1000) : null;

  return <Screen maxWidth={760}>
    <PageHeader title="Club Pass" subtitle="Eat, collect stamps, finish quests, unlock rare looks."
      action={<BiteButton title="Back" onPress={() => router.back()} />} />
    {me.loading && !me.data && <BiteLoadingState />}
    {me.error && <BiteError message={me.error} retry={me.reload} />}
    {me.data && <LevelCard me={me.data} />}

    <View style={layout.section}>
      <View style={layout.between}>
        <Text style={layout.heading}>Quests</Text>
        <View style={layout.row}>
          <BiteChip label="Today" selected={period === 'daily'} onPress={() => setPeriod('daily')} />
          <BiteChip label="This week" selected={period === 'weekly'} onPress={() => setPeriod('weekly')} />
        </View>
      </View>
      {resetAt && <Text style={layout.small}>Resets {resetAt.toLocaleString('en-US', { timeZone: 'Asia/Taipei', weekday: 'short', hour: '2-digit', minute: '2-digit' })} (Taipei)</Text>}
      {quests.loading && !quests.data && <BiteLoadingState />}
      {quests.error && <BiteError message={quests.error} retry={quests.reload} />}
      {claimError && <BiteError message={claimError} />}
      <Tip id="tip-quests"><View style={{ gap: 12 }}>
        {list.map(q => <QuestTicket key={q.id} quest={q} busy={claiming === q.id} onClaim={quest => { void claim(quest); }} />)}
      </View></Tip>
    </View>

    <View style={layout.section}>
      <View style={layout.between}>
        <Text style={layout.heading}>Food Passport</Text>
        {me.data && <Text style={layout.small}>{me.data.stamps.dishes} dishes · {me.data.stamps.venues} venues · {me.data.stamps.gold} gold</Text>}
      </View>
      <Text style={layout.small}>Paper stamps come from your meal log. Gold stamps need a confirmed table meal or a same-day meal photo.</Text>
      {stamps.loading && !stamps.data && <BiteLoadingState />}
      {stamps.error && <BiteError message={stamps.error} retry={stamps.reload} />}
      {stamps.data && <StampPage book={stamps.data} />}
    </View>

    <View style={layout.section}>
      <Text style={layout.heading}>Badges</Text>
      {achievements.error && <BiteError message={achievements.error} retry={achievements.reload} />}
      {achievements.data && <AchievementShelf items={achievements.data} />}
    </View>

    <View style={layout.section}>
      <View style={layout.between}>
        <Text style={layout.heading}>Leaderboard</Text>
        <View style={layout.row}>
          <BiteChip label="Season" selected={season === 'season'} onPress={() => setSeason('season')} />
          <BiteChip label="All time" selected={season === 'all'} onPress={() => setSeason('all')} />
        </View>
      </View>
      <View style={layout.row}>{(['friends', 'faculty', 'campus'] as const).map(value =>
        <BiteChip key={value} label={value.charAt(0).toUpperCase() + value.slice(1)} selected={scope === value} onPress={() => setScope(value)} />)}</View>
      {board.loading && !board.data && <BiteLoadingState />}
      {board.error && <BiteError message={board.error} retry={board.reload} />}
      {board.data && <LeaderboardList board={board.data} />}
      <BiteButton title="Privacy and leaderboard settings" onPress={() => router.push('/settings')} />
    </View>

    <RewardReceipt visible={reward !== null} result={reward} onClose={() => setReward(null)}
      onEquip={() => { setReward(null); router.push({ pathname: '/profile', params: { studio: '1' } }); }} />
  </Screen>;
}
