import { Text, View } from 'react-native';
import type { PairStreak } from '../api/types';
import { BiteIcon } from './BiteIcon';
import { colors } from './tokens';
import { layout } from './ui';

export const flameTiers = [
  { at: 0, color: '#888888', name: 'Ready to begin' },
  { at: 1, color: '#E77824', name: 'Spark' },
  { at: 3, color: '#C65118', name: 'Warmth' },
  { at: 7, color: '#D12F43', name: 'Blaze' },
  { at: 14, color: '#833AB4', name: 'Violet flame' },
  { at: 30, color: '#2468D8', name: 'Blue flame' },
] as const;

export function FlameStreak({ streak }: { streak: PairStreak }) {
  const tier = [...flameTiers].reverse().find(t => streak.count >= t.at)!;
  const next = flameTiers.find(t => t.at > streak.count);
  return <View style={[layout.card, { gap: 12 }]}>
    <View style={[layout.row, { flexWrap: 'nowrap' }]}>
      <BiteIcon name={streak.state === 'active' ? 'flame' : 'flame-outline'} size={40}
        color={streak.state === 'active' ? tier.color : colors.secondary} />
      <View style={{ flex: 1 }}><Text style={layout.heading}>{streak.partner_name}</Text>
        <Text style={layout.small}>{tier.name} · {streak.state}</Text></View>
      <Text style={{ fontSize: 32, fontWeight: '700', color: colors.text }}>{streak.count}</Text>
    </View>
    <Text style={layout.small}>{next ? (next.at - streak.count) + ' points to ' + next.name : 'Highest flame tier'} · {streak.recovery_uses_remaining} recoveries left this month</Text>
    <View style={layout.row}>{flameTiers.filter(t => t.at > 0).map(t => <View key={t.at} style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
      <BiteIcon name={streak.count >= t.at ? 'flame' : 'flame-outline'} size={17} color={streak.count >= t.at ? t.color : colors.secondary} />
      <Text style={layout.small}>{t.at}</Text>
    </View>)}</View>
    {streak.state === 'recoverable' && <Text style={layout.subtitle}>Complete a valid meal with recovery within the 48-hour window.</Text>}
  </View>;
}
