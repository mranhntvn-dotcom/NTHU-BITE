import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useIsFocused, useRouter } from 'expo-router';
import { AppState, Pressable, Text, View } from 'react-native';
import type { MealParty, PartyAction, TableLobbyState } from '../api/parties';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BiteAvatar } from '../components/BiteAvatar';
import { BiteIcon } from '../components/BiteIcon';
import { brutal, colors, typography } from '../components/tokens';
import { BiteButton, BiteError, BiteLoadingState, BiteSheet, layout } from '../components/ui';
import { toast } from '../components/Toast';
import { useSeenNotifications } from '../notifications/useSeenNotifications';
import { LobbyStage } from './LobbyStage';
import { InviteFriends, MemberActions, RoomCode } from './TableSocial';
import { SeatRow } from './TableCard';
import { dayAndTime, relativeTime } from './format';
import { newMemberIds } from './joinDiff.ts';

const CONFIRM: Record<PartyAction, { title: string; body: string; button: string }> = {
  join: { title: 'Reserve this seat?', body: 'You join the table lobby and member chat. Members see your name and avatar. You can leave later.', button: 'Confirm join' },
  leave: { title: 'Release your seat?', body: 'You lose access to the lobby and table chat until you join again.', button: 'Confirm leave' },
  cancel: { title: 'Cancel for everyone?', body: 'This stops new joins and attendance. Chat history is kept.', button: 'Confirm cancellation' },
  'check-in': { title: 'Were you at this meal?', body: 'This records your own confirmation, without location proof.', button: 'Confirm attendance' },
};
const ATTENDANCE: Record<string, string> = {
  recorded: 'You confirmed you were there.',
  not_open: 'Check-in opens 30 minutes before the meal.',
  open: 'Check-in is open until two hours after the meal.',
  closed: 'The check-in window is closed.',
};

/** 2D seat list: also the accessible fallback when the 3D lobby is unavailable. */
function SeatList({ lobby, arrived }: { lobby: TableLobbyState; arrived: string[] }) {
  return <View accessibilityLabel="Seats" style={{ gap: 6 }}>
    {lobby.seats.map(seat => <View key={seat.index} style={[layout.row, { minHeight: 44, borderRadius: 10 }, seat.member && arrived.includes(seat.member.user_id) && { backgroundColor: '#FFF0B8' }]}>
      {seat.member ? <>
        <BiteAvatar name={seat.member.display_name} path={seat.member.avatar_path} size={34} />
        <Text style={[layout.subtitle, { flex: 1, color: colors.text }]}>{seat.member.me ? 'You' : seat.member.display_name}{seat.member.host ? ' · Host' : ''}</Text>
        {seat.member.checked_in && <BiteIcon name="checkmark-circle" size={20} color={colors.primary} />}
        {!seat.member.me && <MemberActions member={seat.member} />}
      </> : <>
        <View style={{ width: 34, height: 34, borderRadius: 17, borderWidth: 1.5, borderStyle: 'dashed', borderColor: colors.secondary }} />
        <Text style={layout.small}>Open seat</Text>
      </>}
    </View>)}
  </View>;
}

/**
 * A table's lobby. As a sheet on phones; `inline` renders the same content as the desktop side
 * panel. `startWith` opens straight on a confirmation (Join from a ticket).
 */
export function TableDetails({ partyId, onClose, onChanged, onCountChange, inline = false, startWith }: {
  partyId: string | null; onClose: () => void; onChanged: (message: string, action: PartyAction) => void;
  onCountChange?: () => void; inline?: boolean; startWith?: { action: PartyAction; key: number } | null;
}) {
  const { api } = useAuth(); const router = useRouter();
  const [revision, setRevision] = useState(0); const [poll, setPoll] = useState(0);
  const focused = useIsFocused();
  // Live lobby: bots and friends join while this is open, so refetch every 3 s (same pattern as ChatView).
  useEffect(() => {
    if (!partyId || !focused) return;
    const timer = setInterval(() => { if (AppState.currentState === 'active') setPoll(v => v + 1); }, 3000);
    return () => clearInterval(timer);
  }, [partyId, focused]);
  const [confirmation, setConfirmation] = useState<PartyAction | null>(null);
  const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  const [tab, setTab] = useState<'seats' | 'invite'>('seats'); const [show3d, setShow3d] = useState(false);
  useEffect(() => { setTab('seats'); setShow3d(false); setError(''); setConfirmation(startWith?.action ?? null); }, [partyId, startWith]);
  const details = useResource(useCallback((signal: AbortSignal) => partyId ? api.partyDetails(partyId, signal) : Promise.resolve(null), [api, partyId]), { revision: revision + poll, retainData: true });
  const party = details.data?.id === partyId ? details.data : null;
  useSeenNotifications('party', details.error ? undefined : party?.id);
  const lobby = useResource(useCallback((signal: AbortSignal) => partyId && party?.joined ? api.partyLobby(partyId, signal) : Promise.resolve(null), [api, partyId, party?.joined]), { revision: revision + poll, retainData: true });
  // Keep the same object while nothing changed so the 3D scene is not rebuilt every poll.
  const lobbyKey = JSON.stringify(lobby.data);
  // eslint-disable-next-line react-hooks/exhaustive-deps -- keyed on content: identical polls keep the same object
  const lobbyData = useMemo(() => lobby.data && lobby.data.party_id === partyId ? lobby.data : null, [lobbyKey, partyId]);
  // Tell the list/hero when the poll sees a different head count, so they refresh without a second timer.
  const seenCount = useRef<{ id: string; n: number } | null>(null);
  const memberCount = party?.member_count;
  useEffect(() => {
    if (!partyId || memberCount === undefined) return;
    if (seenCount.current?.id === partyId && seenCount.current.n !== memberCount) onCountChange?.();
    seenCount.current = { id: partyId, n: memberCount };
  }, [partyId, memberCount, onCountChange]);
  const previousIds = useRef<{ party: string | null; ids: string[] | null }>({ party: null, ids: null });
  const [arrived, setArrived] = useState<string[]>([]);
  useEffect(() => {
    if (!lobbyData) return;
    const members = lobbyData.seats.flatMap(seat => seat.member ? [seat.member] : []);
    const before = previousIds.current.party === partyId ? previousIds.current.ids : null;
    const joined = newMemberIds(before, members.map(m => m.user_id));
    previousIds.current = { party: partyId, ids: members.map(m => m.user_id) };
    const others = members.filter(m => joined.includes(m.user_id) && !m.me);
    if (!others.length) return;
    setArrived(others.map(m => m.user_id));
    toast(others.length === 1 ? `${others[0].display_name} joined the table` : `${others.length} people joined the table`);
    const timer = setTimeout(() => setArrived([]), 2000);
    return () => clearTimeout(timer);
  }, [lobbyData, partyId]);
  const close = () => { if (!busy) { setConfirmation(null); setError(''); onClose(); } };
  const chat = (p: MealParty) => { if (p.conversation_id) { onClose(); router.push({ pathname: '/chat', params: { id: p.conversation_id } }); } };

  async function act(p: MealParty, action: PartyAction) {
    if (busy) return; setBusy(true); setError('');
    try {
      await api.partyAction(p.id, action); setConfirmation(null); setRevision(v => v + 1);
      const message = action === 'join' ? 'Seat reserved. Welcome to the lobby.' : action === 'check-in' ? 'Attendance confirmed.' : action === 'leave' ? 'You left this table.' : 'Table cancelled.';
      toast(message); onChanged(message, action);
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not update this table.'); setRevision(v => v + 1); }
    finally { setBusy(false); }
  }

  // While confirming, the footer shows only the question so the answer is right under the thumb.
  const footer = party && (confirmation ? <>
    <Text style={layout.heading}>{CONFIRM[confirmation].title}</Text>
    <Text style={layout.small}>{CONFIRM[confirmation].body}</Text>
    {!!error && <BiteError message={error} />}
    <View style={layout.row}>
      <BiteButton title={busy ? 'Updating…' : CONFIRM[confirmation].button} variant={confirmation === 'cancel' || confirmation === 'leave' ? 'destructive' : 'primary'}
        disabled={busy} onPress={() => { void act(party, confirmation); }} />
      <BiteButton title="Keep current state" disabled={busy} onPress={() => { setConfirmation(null); setError(''); }} />
    </View>
  </> : party.status === 'cancelled' ? <Text style={layout.subtitle}>This table was cancelled.</Text>
    : !party.joined ? <>
      {!!error && <BiteError message={error} />}
      <BiteButton title={party.joinable ? 'Join this table' : party.member_count >= party.capacity ? 'Table is full' : 'Joining unavailable'}
        variant="primary" disabled={busy || !party.joinable} onPress={() => setConfirmation('join')} />
    </> : <>
      {!!error && <BiteError message={error} />}
      {!!ATTENDANCE[party.attendance_state ?? ''] && <Text style={layout.small}>{ATTENDANCE[party.attendance_state ?? '']}</Text>}
      <View style={layout.row}>
        {party.attendance_state === 'open' && <BiteButton title="I'm here — confirm attendance" variant="primary" disabled={busy} onPress={() => setConfirmation('check-in')} />}
        <BiteButton title="Open table chat" variant={party.attendance_state === 'open' ? 'secondary' : 'primary'} onPress={() => chat(party)} />
        <BiteButton title={party.own ? 'Cancel table' : 'Leave table'} variant="destructive" disabled={busy} onPress={() => setConfirmation(party.own ? 'cancel' : 'leave')} />
      </View>
    </>);

  const seated = lobbyData?.seats.flatMap(seat => seat.member ? [seat.member.user_id] : []) ?? [];
  const body = <>
    {details.loading && !party && <BiteLoadingState />}
    {details.error && <BiteError message={details.error} retry={details.reload} />}
    {party && <>
      <View style={{ gap: 4 }}>
        <Text style={{ fontFamily: typography.displayBold, fontSize: 24, lineHeight: 29, color: colors.text }}>{party.title}</Text>
        <Text style={layout.subtitle}>{party.canteen_name} · {dayAndTime(party.scheduled_at)}{party.status === 'open' ? ' · ' + relativeTime(party.scheduled_at) : ''}{party.visibility === 'private' ? ' · private' : ''}</Text>
      </View>
      {party.invited && !party.joined && <Text style={[layout.small, { color: colors.terracotta, fontFamily: typography.bodyBold }]}>You were invited to this {party.visibility === 'private' ? 'private ' : ''}table.</Text>}
      {!!party.note && <Text style={layout.subtitle}>{party.note}</Text>}
      {party.joined ? <>
        {show3d && lobbyData ? <LobbyStage lobby={lobbyData} /> : <Pressable accessibilityRole="button" accessibilityLabel="Show the 3D lobby"
          onPress={() => setShow3d(true)} disabled={!lobbyData}
          style={({ pressed }) => ({ height: 64, borderRadius: 12, borderWidth: 2, borderColor: colors.ink, backgroundColor: pressed ? '#EADBC4' : '#F3EBDD',
            flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', paddingHorizontal: 14 })}>
          <Text style={{ fontFamily: typography.monoBold, fontSize: 12, color: '#1E7A55' }}>LOBBY · {seated.length}/{party.capacity}</Text>
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: '#1B1B1B' }}>View 3D table →</Text>
        </Pressable>}
        <View accessibilityRole="tablist" style={{ flexDirection: 'row', gap: 4, borderBottomWidth: 2, borderColor: colors.ink }}>
          {([['seats', 'Seats'], ['invite', 'Invite']] as const).map(([id, label]) => <Pressable key={id} accessibilityRole="tab"
            accessibilityState={{ selected: tab === id }} onPress={() => setTab(id)}
            style={{ minHeight: 44, paddingHorizontal: 12, justifyContent: 'center', borderBottomWidth: 3, borderColor: tab === id ? colors.primary : 'transparent' }}>
            <Text style={{ fontFamily: tab === id ? typography.bodyBold : typography.body, fontSize: 14, color: colors.text }}>{label}</Text>
          </Pressable>)}
          <Pressable accessibilityRole="button" onPress={() => chat(party)} style={{ minHeight: 44, paddingHorizontal: 12, justifyContent: 'center' }}>
            <Text style={{ fontFamily: typography.body, fontSize: 14, color: colors.link }}>Chat →</Text>
          </Pressable>
        </View>
        {lobby.loading && !lobbyData && <BiteLoadingState />}
        {lobby.error && <BiteError message={lobby.error} retry={lobby.reload} />}
        {tab === 'seats' ? lobbyData && <SeatList lobby={lobbyData} arrived={arrived} /> : party.status === 'open' ? <>
          <RoomCode party={party} />
          <InviteFriends party={party} seated={seated} onInvited={() => setRevision(v => v + 1)} />
        </> : <Text style={layout.small}>Invitations are closed for this table.</Text>}
      </> : <View style={[layout.between, { paddingVertical: 4 }]}>
        <SeatRow party={party} size={34} />
        <Text style={layout.small}>Host · {party.own ? 'you' : party.host_name}</Text>
      </View>}
      {party.status === 'open' && !party.joined && <Text style={{ fontFamily: typography.body, fontSize: 12, color: colors.secondary }}>Members see each other&apos;s name and avatar in the lobby.</Text>}
    </>}
  </>;

  if (inline) return <View testID="table-panel" style={{ ...brutal.slab(5, colors.surface), borderRadius: 16, overflow: 'hidden' }}>
    {partyId === null ? <View style={{ padding: 22, gap: 8 }}>
      <Text style={{ fontFamily: typography.monoBold, fontSize: 12, letterSpacing: 2, color: colors.text }}>TABLE LOBBY</Text>
      <Text style={layout.subtitle}>Pick a ticket to see who is sitting there, the room code and invitations.</Text>
    </View> : <>
      <View style={{ padding: 18, gap: 14 }}>{body}</View>
      {footer && <View style={{ borderTopWidth: 2, borderColor: colors.ink, padding: 16, gap: 10, backgroundColor: colors.background }}>{footer}</View>}
    </>}
  </View>;

  return <BiteSheet title={party?.joined ? 'Table lobby' : 'Table details'} visible={partyId !== null} onClose={close}
    scrollKey={partyId ?? ''} footer={footer}>
    {body}
  </BiteSheet>;
}
