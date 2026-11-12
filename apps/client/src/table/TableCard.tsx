import { Pressable, Text, View } from 'react-native';
import type { MealParty } from '../api/parties';
import { BiteAvatar } from '../components/BiteAvatar';
import { BiteIcon } from '../components/BiteIcon';
import { MotionView } from '../motion/MotionView';
import { colors, typography } from '../components/tokens';
import { layout } from '../components/ui';
import { dayAndTime, relativeTime } from './format';

export function statusLabel(p: MealParty) {
  if (p.status === 'cancelled') return 'Cancelled';
  if (p.own) return 'Hosting';
  if (p.joined) return 'Joined';
  if (p.invited) return 'Invited';
  const open = Math.max(0, p.capacity - p.member_count);
  return open === 0 ? 'Full' : open === 1 ? '1 seat left' : `${open} seats open`;
}

/** Filled dots for taken seats, rings for open ones. Members' faces only for joined viewers. */
export function SeatRow({ party, size = 28 }: { party: MealParty; size?: number }) {
  const faces = party.members_preview?.length ? party.members_preview : [{ display_name: party.host_name ?? 'Host', avatar_path: party.host_avatar_path ?? null }];
  const hidden = Math.max(0, party.member_count - faces.length);
  const open = Math.max(0, party.capacity - party.member_count);
  return <View accessibilityLabel={`${party.member_count} of ${party.capacity} seats taken`} style={{ flexDirection: 'row', alignItems: 'center' }}>
    {faces.map((m, i) => <View key={i} style={{ marginLeft: i ? -8 : 0, borderRadius: size, borderWidth: 2, borderColor: colors.surface }}>
      <BiteAvatar name={m.display_name} path={m.avatar_path} size={size} />
    </View>)}
    {Array.from({ length: hidden }, (_, i) => <View key={'h' + i} style={{ marginLeft: -8, width: size + 4, height: size + 4, borderRadius: size, backgroundColor: colors.primary, borderWidth: 2, borderColor: colors.surface }} />)}
    {Array.from({ length: open }, (_, i) => <View key={'o' + i} style={{ marginLeft: 6, width: size - 6, height: size - 6, borderRadius: size, borderWidth: 1.5, borderStyle: 'dashed', borderColor: colors.secondary }} />)}
  </View>;
}

export function TableCard({ party, onPress }: { party: MealParty; onPress: () => void }) {
  const live = party.status === 'open';
  return <MotionView variant="reveal" style={{ borderTopWidth: 1, borderColor: colors.border }}>
    <Pressable accessibilityRole="button" accessibilityLabel={'View table: ' + party.title} onPress={onPress}
      style={({ pressed }) => ({ padding: 20, gap: 10, backgroundColor: pressed ? colors.neutral : colors.surface, opacity: live ? 1 : 0.6 })}>
      <View style={layout.between}>
        <Text style={[layout.small, { flex: 1 }]}>{party.visibility === 'private' ? 'Private · ' : ''}{party.canteen_name}</Text>
        <Text style={{ color: party.joined || party.own ? colors.terracotta : colors.primary, fontFamily: typography.bodyBold, fontSize: 13 }}>{statusLabel(party)}</Text>
      </View>
      <View style={[layout.row, { flexWrap: 'nowrap' }]}>
        <Text numberOfLines={2} style={[layout.heading, { fontSize: 24, flex: 1 }]}>{party.title}</Text>
        <BiteIcon name="arrow-forward-outline" size={22} color={colors.primary} />
      </View>
      <Text style={layout.subtitle}>{dayAndTime(party.scheduled_at)}{live ? ' · ' + relativeTime(party.scheduled_at) : ''}</Text>
      <View style={layout.between}>
        <SeatRow party={party} />
        <Text style={layout.small}>{party.own ? 'Hosted by you' : 'Host · ' + party.host_name}</Text>
      </View>
      {!!party.note && <Text numberOfLines={2} style={layout.small}>{party.note}</Text>}
    </Pressable>
  </MotionView>;
}
