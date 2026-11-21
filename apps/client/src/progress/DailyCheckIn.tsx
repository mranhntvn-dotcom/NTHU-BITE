import { useState } from 'react';
import { Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import type { ProgressMe } from '../api/progress';
import { BiteButton } from '../components/ui';
import { inkOn, palette, typography } from '../components/tokens';

// shortcut: mirrors backend rules.DAILY_REWARDS for the "come back" hint, replace if the API ever returns it.
const REWARDS = [10, 15, 20, 25, 30, 40, 60];

/** Daily check-in; the server owns the streak and reward, this only shows and claims. */
export function DailyCheckIn({ daily, onChanged }: { daily: ProgressMe['daily']; onChanged: () => void }) {
  const { api } = useAuth();
  const [busy, setBusy] = useState(false);
  async function claim() {
    if (busy) return;
    setBusy(true);
    try { await api.claimDaily(); } catch { /* 409 = already claimed; refresh shows the truth */ }
    finally { setBusy(false); onChanged(); }
  }
  const ink = inkOn(palette.amber); // dark on amber in both themes
  const text = { fontFamily: typography.bodyBold, color: ink, fontSize: 14 };
  return <View testID="daily-checkin" style={{ gap: 8, padding: 12, borderRadius: 16, borderWidth: 2, borderColor: ink,
    backgroundColor: palette.amber }}>
    {daily.claimed_today
      ? <Text style={text}>Claimed · come back tomorrow for +{REWARDS[daily.day % 7]}</Text>
      : <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, justifyContent: 'space-between' }}>
        <Text style={[text, { flex: 1 }]}>Day {daily.day} check-in · +{daily.coins_today} coins</Text>
        <BiteButton title={busy ? 'Claiming…' : 'Claim'} variant="primary" disabled={busy} onPress={() => { void claim(); }} />
      </View>}
    <View accessible accessibilityLabel={`Day ${daily.day} of 7`} style={{ flexDirection: 'row', gap: 6 }}>
      {REWARDS.map((_, i) => <View key={i} style={{ width: 14, height: 14, borderRadius: 7, borderWidth: 2, borderColor: ink,
        backgroundColor: i + 1 < daily.day || (i + 1 === daily.day && daily.claimed_today) ? ink : 'transparent' }} />)}
    </View>
  </View>;
}
