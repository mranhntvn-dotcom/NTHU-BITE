import { View } from 'react-native';
import type { MealParty } from '../api/parties';
import { BiteAvatar } from '../components/BiteAvatar';
import { colors } from '../components/tokens';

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
