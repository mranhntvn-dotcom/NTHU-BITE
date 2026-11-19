import { Pressable, StyleSheet, Text, View } from 'react-native';
import type { MealParty } from '../api/parties';
import { brutal, colors, palette, typography } from '../components/tokens';
import { layout } from '../components/ui';
import { dateLabel, localDay, relativeTime } from './format';

const TAIPEI = 8 * 3600000;
const local = (seconds: number) => new Date(seconds * 1000 + TAIPEI).toISOString();
export const clock = (seconds: number) => local(seconds).slice(11, 16);

/** "LUNCH TODAY", "DINNER TODAY", "TOMORROW", "FRI, NOV 14": the list reads like a departures board. */
export function mealGroup(seconds: number, now = Date.now()) {
  const day = local(seconds).slice(0, 10);
  const hour = Number(local(seconds).slice(11, 13));
  const meal = hour < 16 ? 'LUNCH' : 'DINNER';
  if (day === localDay(0, now)) return `${meal} TODAY`;
  if (day === localDay(1, now)) return `${meal} TOMORROW`;
  return `${meal} · ${dateLabel(day).toUpperCase()}`;
}

export function groupTables(items: MealParty[], history: boolean) {
  const groups: { label: string; items: MealParty[] }[] = [];
  for (const party of items) {
    const label = history ? (party.status === 'cancelled' ? 'CANCELLED' : 'PAST') : mealGroup(party.scheduled_at);
    const last = groups[groups.length - 1];
    if (last?.label === label) last.items.push(party); else groups.push({ label, items: [party] });
  }
  return groups;
}

function stubLabel(p: MealParty) {
  const day = local(p.scheduled_at).slice(0, 10);
  if (p.status !== 'open') return dateLabel(day).toUpperCase();
  const hint = relativeTime(p.scheduled_at);
  return hint.startsWith('in ') && !hint.includes('days') ? hint.toUpperCase() : dateLabel(day).toUpperCase();
}

function tag(p: MealParty) {
  if (p.status === 'cancelled') return 'CANCELLED';
  if (p.invited && !p.joined) return 'YOU ARE INVITED';
  if (p.own) return 'HOSTING';
  if (p.joined) return 'YOUR TABLE';
  const open = Math.max(0, p.capacity - p.member_count);
  return open === 0 ? 'FULL' : open === 1 ? '1 SEAT LEFT' : `${open} SEATS LEFT`;
}

/** Seats as circles: filled for taken (initials only for members), dashed for open. */
function Seats({ party }: { party: MealParty }) {
  const names = party.members_preview?.map(m => m.display_name) ?? [];
  return <View accessibilityLabel={`${party.member_count} of ${party.capacity} seats taken`} style={{ flexDirection: 'row', gap: 5 }}>
    {Array.from({ length: party.capacity }, (_, i) => {
      const taken = i < party.member_count;
      return <View key={i} style={{ width: 26, height: 26, borderRadius: 13, borderWidth: 2, borderStyle: taken ? 'solid' : 'dashed',
        borderColor: colors.ink, backgroundColor: taken ? palette.cream : colors.surface, alignItems: 'center', justifyContent: 'center' }}>
        {taken && !!names[i] && <Text style={{ fontFamily: typography.monoBold, fontSize: 10, color: palette.onAccent }}>{names[i].charAt(0).toUpperCase()}</Text>}
      </View>;
    })}
  </View>;
}

/** One table as a ticket: a stub with the time, then title, place, seats and the next step. */
export function Ticket({ party, selected, onOpen, onJoin }: {
  party: MealParty; selected?: boolean; onOpen: () => void; onJoin: () => void;
}) {
  const invited = !!party.invited && !party.joined;
  const live = party.status === 'open';
  const action = !live ? null : party.joined ? 'Open' : invited ? 'Accept' : party.joinable ? 'Join' : null;
  // The whole ticket opens the lobby; the action button sits beside that target, never inside it.
  return <View style={{ flexDirection: 'row', borderRadius: 14, overflow: 'hidden', opacity: live ? 1 : 0.6,
    ...brutal.slab(selected ? 5 : 3, colors.surface), ...(selected ? { boxShadow: `5px 5px 0px 0px ${palette.forest}` } : {}) }}>
    <Pressable accessibilityRole="button" onPress={onOpen} style={({ pressed }) => [StyleSheet.absoluteFill, pressed && { backgroundColor: colors.neutral }]}
      accessibilityLabel={`${tag(party)}. ${party.title}, ${party.canteen_name}, ${clock(party.scheduled_at)}, ${party.member_count} of ${party.capacity} seats. Open lobby`} />
    <View pointerEvents="none" style={{ width: 84, borderRightWidth: 2, borderStyle: 'dashed', borderColor: colors.ink, alignItems: 'center', justifyContent: 'center', gap: 2,
      paddingVertical: 12, backgroundColor: invited ? palette.amber : selected ? palette.mint : colors.background }}>
      <Text style={{ fontFamily: typography.monoBold, fontSize: 20, color: invited || selected ? palette.onAccent : colors.text }}>{clock(party.scheduled_at)}</Text>
      <Text numberOfLines={1} style={{ fontFamily: typography.mono, fontSize: 9, letterSpacing: 0.5, color: invited || selected ? palette.onAccent : colors.text }}>{stubLabel(party)}</Text>
    </View>
    <View pointerEvents="box-none" style={{ flex: 1, minWidth: 0, paddingHorizontal: 14, paddingVertical: 12, gap: 5 }}>
      <View pointerEvents="none" style={layout.between}>
        <Text style={{ fontFamily: typography.monoBold, fontSize: 11, color: invited ? colors.terracotta : party.joined ? colors.primary : colors.secondary }}>{tag(party)}</Text>
        {party.visibility === 'private' && <Text style={{ fontFamily: typography.mono, fontSize: 11, color: colors.secondary }}>PRIVATE</Text>}
      </View>
      <Text pointerEvents="none" numberOfLines={1} style={{ fontFamily: typography.displayBold, fontSize: 19, color: colors.text }}>{party.title}</Text>
      <Text pointerEvents="none" numberOfLines={1} style={{ fontFamily: typography.body, fontSize: 13, color: colors.secondary }}>
        {party.canteen_name} · {party.own ? 'hosted by you' : 'host ' + party.host_name}</Text>
      <View pointerEvents="box-none" style={[layout.between, { marginTop: 2 }]}>
        <View pointerEvents="none"><Seats party={party} /></View>
        {action && <Pressable accessibilityRole="button" accessibilityLabel={`${action} ${party.title}`} onPress={action === 'Open' ? onOpen : onJoin}
          style={({ pressed }) => ({ minHeight: 40, minWidth: 64, paddingHorizontal: 14, alignItems: 'center', justifyContent: 'center', borderRadius: 10,
            borderWidth: 2, borderColor: colors.ink, backgroundColor: pressed ? palette.amber : action === 'Open' ? colors.surface : palette.mint })}>
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: action === 'Open' ? colors.text : palette.onAccent }}>{action}</Text>
        </Pressable>}
      </View>
    </View>
  </View>;
}

/** Your next meal as a boarding pass: countdown, who is coming, check-in and the room code on the stub. */
export function NextMealPass({ party, compact, onOpen, onChat, onCheckIn }: {
  party: MealParty; compact: boolean; onOpen: () => void; onChat: () => void; onCheckIn: () => void;
}) {
  const names = party.members_preview?.map(m => m.display_name) ?? [];
  const who = `${party.member_count}/${party.capacity} seated${names.length ? ' · ' + names.slice(0, 3).join(', ') : ''}`;
  const ink = palette.onAccent;
  const button = (title: string, onPress: () => void, dark = false) => <Pressable accessibilityRole="button" onPress={onPress}
    style={({ pressed }) => ({ minHeight: 42, paddingHorizontal: 14, justifyContent: 'center', borderRadius: 10, borderWidth: 2, borderColor: palette.ink,
      backgroundColor: dark ? (pressed ? '#333333' : '#1B1B1B') : pressed ? palette.cream : '#FFFFFF' })}>
    <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: dark ? '#FFF4E0' : '#1B1B1B' }}>{title}</Text>
  </Pressable>;
  return <View style={{ flexDirection: compact ? 'column' : 'row', borderRadius: 16, overflow: 'hidden', ...brutal.slab(5, palette.amber) }}>
    <Pressable accessibilityRole="button" accessibilityLabel={`Your next meal: ${party.title}, ${clock(party.scheduled_at)}. Open lobby`} onPress={onOpen}
      style={StyleSheet.absoluteFill} />
    <View pointerEvents="box-none" style={{ flex: 1, padding: compact ? 14 : 20, gap: 5 }}>
      <Text style={{ fontFamily: typography.monoBold, fontSize: 12, letterSpacing: 1.5, color: ink }}>YOUR NEXT MEAL · {relativeTime(party.scheduled_at).toUpperCase()}</Text>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start', gap: 10 }}>
        <Text style={{ flex: 1, fontFamily: typography.displayBold, fontSize: compact ? 22 : 30, lineHeight: compact ? 27 : 35, color: ink }}>{party.title}</Text>
        {compact && <Text style={{ fontFamily: typography.monoBold, fontSize: 28, color: ink }}>{clock(party.scheduled_at)}</Text>}
      </View>
      <Text style={{ fontFamily: typography.body, fontSize: 14, color: ink }}>{party.canteen_name} · {who}</Text>
      <View pointerEvents="box-none" style={[layout.row, { marginTop: 6 }]}>
        {party.attendance_state === 'open' && button('I’m here · check in', onCheckIn, true)}
        {button('Open table chat', onChat, party.attendance_state !== 'open')}
      </View>
    </View>
    <View pointerEvents="box-none" style={{ width: compact ? undefined : 210, borderLeftWidth: compact ? 0 : 2, borderTopWidth: compact ? 2 : 0, borderStyle: 'dashed',
      borderColor: palette.ink, backgroundColor: '#FFF4E0', padding: compact ? 12 : 18, alignItems: compact ? 'stretch' : 'center', justifyContent: 'center',
      flexDirection: compact ? 'row' : 'column', gap: compact ? 0 : 4 }}>
      {!compact && <Text style={{ fontFamily: typography.mono, fontSize: 11, letterSpacing: 2, color: '#1B1B1B' }}>{local(party.scheduled_at).slice(0, 10) === localDay(0) ? 'TODAY' : 'UPCOMING'}</Text>}
      {!compact && <Text style={{ fontFamily: typography.monoBold, fontSize: 46, lineHeight: 50, color: '#1B1B1B' }}>{clock(party.scheduled_at)}</Text>}
      {!!party.room_code && <View style={{ alignItems: compact ? 'flex-start' : 'center', flex: compact ? 1 : undefined }}>
        <Text style={{ fontFamily: typography.mono, fontSize: 10, letterSpacing: 2, color: '#1B1B1B' }}>ROOM CODE</Text>
        <Text selectable style={{ fontFamily: typography.monoBold, fontSize: 18, letterSpacing: 4, color: '#1B1B1B' }}>{party.room_code}</Text>
      </View>}
    </View>
  </View>;
}
