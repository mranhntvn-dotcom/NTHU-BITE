import { useCallback, useState } from 'react';
import { Switch, Text, View } from 'react-native';
import type { Visibility } from '../api/progress';
import { useAuth } from '../auth/AuthProvider';
import { colors, palette } from '../components/tokens';
import { BiteError, BiteLoadingState, layout } from '../components/ui';
import { useResource } from '../hooks/useResource';

const ROWS: { key: keyof Visibility; title: string; detail: string }[] = [
  { key: 'show_level', title: 'Level', detail: 'Your level and level ring. Needed for the friends leaderboard.' },
  { key: 'show_collection', title: 'Rare items', detail: 'Your rarity frame and how many items you have unlocked.' },
  { key: 'show_stamps', title: 'Food stamps', detail: 'How many stamps you have and which canteens. Never dates or meals.' },
  { key: 'show_badges', title: 'Badges', detail: 'Your badge shelf.' },
  { key: 'show_streaks', title: 'Streaks', detail: 'Pair streak counts. A partner’s name shows only if they also allow it.' },
  { key: 'leaderboard_opt_in', title: 'Campus and faculty leaderboards', detail: 'List you on the public boards.' },
];

/** Settings › Club Pass privacy (spec section 5). Each switch saves at once. */
export function VisibilitySettings() {
  const { api } = useAuth();
  const remote = useResource(useCallback((s: AbortSignal) => api.visibility(s), [api]));
  const [local, setLocal] = useState<Visibility | null>(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const value = local ?? remote.data;
  if (remote.loading && !value) return <BiteLoadingState />;
  if (remote.error && !value) return <Text style={layout.small}>Club Pass privacy is not available yet.</Text>;
  if (!value) return null;
  async function toggle(key: keyof Visibility, next: boolean) {
    if (!value || saving) return;
    const draft = { ...value, [key]: next };
    setLocal(draft); setSaving(true); setError(null);
    try { setLocal(await api.saveVisibility(draft)); }
    catch (e) { setLocal(value); setError(e instanceof Error ? e.message : 'Could not save.'); }
    finally { setSaving(false); }
  }
  return <View testID="settings-visibility">
    <Text style={layout.small}>Choose what other people can see. Calories, spending and your meal history are never shown to anyone.</Text>
    {ROWS.map(row => <View key={row.key} style={{ flexDirection: 'row', alignItems: 'center', gap: 20, paddingVertical: 12 }}>
      <View style={{ flex: 1, gap: 5 }}>
        <Text style={{ fontSize: 16, fontWeight: '600', color: colors.text }}>{row.title}</Text>
        <Text style={layout.small}>{row.detail}</Text>
      </View>
      <Switch accessibilityLabel={`Show ${row.title.toLowerCase()} to others`} value={value[row.key]} disabled={saving}
        onValueChange={v => { void toggle(row.key, v); }} trackColor={{ false: colors.neutral, true: palette.forest }} />
    </View>)}
    {error && <BiteError message={error} />}
  </View>;
}
