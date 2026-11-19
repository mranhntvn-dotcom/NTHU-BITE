import { useCallback, useRef, useState } from 'react';
import { ScrollView, Switch, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { MotionView } from '../motion/MotionView';
import { colors, typography } from './tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteInput, BiteLoadingState, BiteSheet, layout } from './ui';

export function ClubProfile({ revision = 0 }: { revision?: number }) {
  const { api } = useAuth();
  const [period, setPeriod] = useState<'week' | 'month'>('week');
  const [scope, setScope] = useState<'campus' | 'faculty'>('campus');
  const [preferenceRevision, setPreferenceRevision] = useState(0);
  const [editing, setEditing] = useState(false);
  const [faculty, setFaculty] = useState('');
  const [optIn, setOptIn] = useState(false);
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const [error, setError] = useState<string | null>(null);
  const loadStats = useCallback((signal: AbortSignal) => api.clubStats(period, signal), [api, period]);
  const loadPreferences = useCallback((signal: AbortSignal) => api.clubPreferences(signal), [api]);
  const loadRanks = useCallback((signal: AbortSignal) => api.clubLeaderboard(scope, signal), [api, scope]);
  const stats = useResource(loadStats, { revision });
  const preferences = useResource(loadPreferences, { revision: preferenceRevision });
  const ranks = useResource(loadRanks, { revision: revision + preferenceRevision });
  const summary = stats.data;
  async function save() {
    if (pending.current) return;
    pending.current = true;
    setBusy(true); setError(null);
    try {
      await api.saveClubPreferences({ faculty: faculty.trim() || null, leaderboard_opt_in: optIn });
      setEditing(false); setPreferenceRevision(value => value + 1);
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not save Club preferences.'); }
    finally { pending.current = false; setBusy(false); }
  }
  return <View style={layout.section}>
    <View style={layout.between}>
      <Text accessibilityRole="header" style={layout.heading}>Your food chapters</Text>
      <View style={layout.row}>
        <BiteButton title="7 days" selected={period === 'week'} onPress={() => setPeriod('week')} />
        <BiteButton title="30 days" selected={period === 'month'} onPress={() => setPeriod('month')} />
      </View>
    </View>
    {stats.loading && <BiteLoadingState />}
    {stats.error && <BiteError message={stats.error} retry={stats.reload} />}
    {summary && <>
      <MotionView variant="card" triggerKey={period} style={{ backgroundColor: colors.primary, padding: 26,
        gap: 18, borderRadius: 24 }}>
        <View style={layout.between}>
          <View style={{ gap: 6 }}><Text style={{ color: colors.accent, fontFamily: typography.bodyBold, fontSize: 14 }}>Your Club progress · Level {summary.level}</Text>
            <Text style={{ fontSize: 40, lineHeight: 46, fontFamily: typography.displayBold,
              color: colors.surface, fontVariant: ['tabular-nums'] }}>{summary.cp.toLocaleString('en-US')} CP</Text></View>
          <View style={{ gap: 4 }}><Text style={{ color: colors.surface, fontFamily: typography.bodyBold, fontSize: 17 }}>Next chapter: Level {summary.level + 1}</Text>
            <Text style={{ color: colors.surface, fontFamily: typography.body, fontSize: 14 }}>{Math.max(0, summary.next_level_cp - summary.cp).toLocaleString('en-US')} CP to go</Text></View>
        </View>
        <Text style={{ fontSize: 12, color: colors.surface, fontFamily: typography.body, lineHeight: 19 }}>CP reflects recorded Club activity across your account. It is not a health score or proof of attendance.</Text>
      </MotionView>
      <Text style={layout.small}>{summary.start_date} — {summary.end_date} · Journal totals for your selected period</Text>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 12 }}>
        <View style={{ flex: 1, minWidth: 170, backgroundColor: colors.accent, padding: 20, gap: 8, borderRadius: 20 }}>
          <Text style={[layout.small, { color: colors.onAccent }]}>Meals you logged</Text>
          <Text style={{ fontFamily: typography.displayBold, fontSize: 36, lineHeight: 42, color: colors.onAccent }}>{summary.meal_count}</Text>
          <Text style={[layout.small, { color: colors.onAccent }]}>Planned meals count after you log them.</Text>
        </View>
        <View style={{ flex: 1, minWidth: 170, backgroundColor: colors.neutral, padding: 20, gap: 8, borderRadius: 20 }}>
          <Text style={layout.small}>Recorded spending</Text>
          <Text style={[layout.heading, { fontSize: 26, lineHeight: 34 }]}>{summary.actual_spend_twd === null ? 'Not recorded' : `NT$ ${summary.actual_spend_twd.toLocaleString('en-US')}`}</Text>
          <Text style={layout.small}>{summary.spend_coverage}/{summary.meal_count} meals with actual spending</Text>
          <Text style={layout.small}>Catalog estimate: NT$ {summary.catalog_estimate_twd.toLocaleString('en-US')}</Text>
        </View>
        <View style={{ flex: 1, minWidth: 170, backgroundColor: colors.neutral, padding: 20, gap: 8, borderRadius: 20 }}>
          <Text style={layout.small}>{summary.total_kcal !== null ? 'Catalog energy estimate' : 'Known catalog energy'}</Text>
          <Text style={[layout.heading, { fontSize: 26, lineHeight: 34 }]}>{(summary.total_kcal ?? summary.known_kcal)?.toLocaleString('en-US') ?? 'Unknown'}{(summary.total_kcal ?? summary.known_kcal) !== null ? ' kcal' : ''}</Text>
          <Text style={layout.small}>{summary.nutrition_coverage}/{summary.meal_count} meals with nutrition</Text>
          <Text style={layout.small}>{summary.total_kcal === null ? 'Incomplete total. Missing values are unknown.' : 'Estimated from catalog data.'}</Text>
        </View>
      </View>
      {summary.badges.length > 0 && <View style={layout.section}>
        <Text style={layout.heading}>Collected along the way</Text>
        {summary.badges.map(badge => <View key={badge.id} style={{ gap: 4, padding: 16, backgroundColor: colors.neutral, borderRadius: 16, borderLeftWidth: 4, borderLeftColor: colors.terracotta }}>
          <Text style={{ color: colors.primary, fontWeight: '700', fontSize: 16 }}>{badge.name}</Text>
          <Text style={layout.small}>{badge.description}</Text>
        </View>)}
      </View>}
      <View style={[layout.card, { padding: 22, gap: 14 }]}><Text accessibilityRole="header" style={layout.heading}>Your campus heatmap</Text>
      <Text style={layout.small}>Only you can see this journal view. Cells count logged meals, with no location tracking.</Text>
      {summary.heatmap.length === 0 ? <BiteEmptyState title="Your map starts with a meal"
        message="Record a meal in Planner to see the canteens you return to." /> : <ScrollView horizontal
          accessibilityLabel="Canteen meal history, scroll horizontally for all dates"
          contentContainerStyle={{ gap: 12, paddingBottom: 8 }}>
        <View style={{ gap: 12 }}>
          <View style={{ flexDirection: 'row', gap: 4, alignItems: 'center' }}>
            <Text style={[layout.small, { width: 128 }]}>Canteen / day</Text>
            {summary.trend.map(day => <Text key={day.date} style={{ width: 30, textAlign: 'center', color: colors.secondary, fontSize: 9 }}>{day.date.slice(5).replace('-', '/')}</Text>)}
          </View>
          {summary.heatmap.map(canteen => <View key={canteen.canteen_id} style={{ flexDirection: 'row', gap: 4, alignItems: 'center' }}>
            <Text style={[layout.small, { width: 128 }]}>{canteen.canteen_name} · {canteen.meal_count}</Text>
            {summary.trend.map(day => {
              const count = canteen.days.find(cell => cell.date === day.date)?.count ?? 0;
              return <View key={day.date} accessible accessibilityLabel={`${canteen.canteen_name}, ${day.date}: ${count} logged meals`}
                style={{ width: 30, height: 30, borderRadius: 4, backgroundColor: count > 1 ? colors.primary : count === 1 ? colors.accent : colors.neutral,
                  alignItems: 'center', justifyContent: 'center' }}>
                <Text style={{ color: count > 1 ? colors.surface : colors.text, fontSize: 12, fontWeight: '700' }}>{count || '·'}</Text>
              </View>;
            })}
          </View>)}
        </View>
      </ScrollView>}
      <Text style={layout.small}>Each cell is a date: pale = no meals · amber = one · forest = two or more.</Text>
      </View>
    </>}
    <View style={[layout.section, { backgroundColor: colors.surface, borderRadius: 24, borderWidth: 1, borderColor: colors.border, padding: 24, gap: 16 }]}>
      <Text accessibilityRole="header" style={layout.heading}>Around the club</Text>
      {preferences.error && <BiteError message={preferences.error} retry={preferences.reload} />}
      {preferences.loading && <BiteLoadingState />}
      {preferences.data && <>
        <Text style={layout.small}>{preferences.data.leaderboard_opt_in ? 'You have opted into the leaderboard.' : 'Your activity is excluded from leaderboards.'} {preferences.data.faculty ? `Faculty: ${preferences.data.faculty} (self-declared).` : 'No faculty selected.'}</Text>
        <BiteButton title="Club privacy and faculty" onPress={() => {
          setFaculty(preferences.data!.faculty ?? ''); setOptIn(preferences.data!.leaderboard_opt_in);
          setError(null); setEditing(true);
        }} />
      </>}
      <View style={layout.row}>
        <BiteButton title="Campus" selected={scope === 'campus'} onPress={() => setScope('campus')} />
        <BiteButton title="My faculty" selected={scope === 'faculty'} onPress={() => setScope('faculty')} />
      </View>
      <Text style={layout.small}>Rankings use total account CP and include eligible people who opted in. Visibility and connection restrictions still apply.</Text>
      {ranks.loading && <BiteLoadingState />}
      {ranks.error && <BiteError message={ranks.error} retry={ranks.reload} />}
      {ranks.data?.items.map(person => <View key={person.user_id} style={{ flexDirection: 'row', gap: 12,
        padding: 14, borderRadius: 16, backgroundColor: person.is_self ? colors.accent : colors.neutral, alignItems: 'center' }}>
        <Text style={{ color: colors.primary, width: 32, fontSize: 24, fontFamily: typography.displayBold }}>{person.rank}</Text>
        <View style={{ flex: 1, gap: 4 }}>
          <Text style={{ fontSize: 16, color: colors.text, fontWeight: '700' }}>{person.display_name}{person.is_self ? ' · you' : ''}</Text>
          <Text style={layout.small}>Level {person.level}{person.faculty ? ` · ${person.faculty}` : ''}</Text>
        </View>
        <Text style={{ color: colors.text, fontSize: 15, fontFamily: typography.bodyBold, maxWidth: '35%' }}>{person.cp.toLocaleString('en-US')} CP</Text>
      </View>)}
      {ranks.data?.items.length === 0 && <Text style={layout.small}>{scope === 'faculty' && !ranks.data.faculty
        ? 'Add your self-declared faculty in Club privacy to view this ranking.' : 'No eligible Club members to show yet.'}</Text>}
    </View>
    <BiteSheet title="Club privacy and faculty" visible={editing} onClose={() => { if (!busy) setEditing(false); }}>
      <BiteInput label="Faculty (optional, self-declared)" value={faculty} onChangeText={setFaculty}
        maxLength={80} editable={!busy} placeholder="Your faculty or college" />
      <View style={layout.between}>
        <Text style={[layout.subtitle, { flex: 1 }]}>Include me in Club leaderboards</Text>
        <Switch accessibilityLabel="Include me in Club leaderboards" value={optIn} disabled={busy}
          onValueChange={setOptIn} trackColor={{ false: colors.border, true: colors.primary }} />
      </View>
      <Text style={layout.small}>Opting in shows your name, self-declared faculty, level and CP to eligible signed-in users. Your journal and heatmap remain private.</Text>
      <BiteButton title={busy ? 'Saving…' : 'Save Club preferences'} variant="primary" disabled={busy} onPress={() => { void save(); }} />
      {error && <BiteError message={error} />}
    </BiteSheet>
  </View>;
}
