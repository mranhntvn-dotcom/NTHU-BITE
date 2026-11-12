import { useCallback, useState } from 'react';
import { useRouter } from 'expo-router';
import { Text, View } from 'react-native';
import type { MealParty, PartyAction, TableLobbyState } from '../api/parties';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BiteAvatar } from '../components/BiteAvatar';
import { BiteIcon } from '../components/BiteIcon';
import { colors, typography } from '../components/tokens';
import { BiteButton, BiteError, BiteLoadingState, BiteSheet, layout } from '../components/ui';
import { toast } from '../components/Toast';
import { LobbyStage } from './LobbyStage';
import { InviteFriends, MemberActions, RoomCode } from './TableSocial';
import { SeatRow } from './TableCard';
import { dayAndTime, relativeTime } from './format';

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
function SeatList({ lobby }: { lobby: TableLobbyState }) {
  return <View accessibilityLabel="Seats" style={{ gap: 6 }}>
    {lobby.seats.map(seat => <View key={seat.index} style={[layout.row, { minHeight: 44 }]}>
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

export function TableDetails({ partyId, onClose, onChanged }: {
  partyId: string | null; onClose: () => void; onChanged: (message: string, action: PartyAction) => void;
}) {
  const { api } = useAuth(); const router = useRouter();
  const [revision, setRevision] = useState(0);
  const [confirmation, setConfirmation] = useState<PartyAction | null>(null);
  const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  const details = useResource(useCallback((signal: AbortSignal) => partyId ? api.partyDetails(partyId, signal) : Promise.resolve(null), [api, partyId]), { revision, retainData: true });
  const party = details.data?.id === partyId ? details.data : null;
  const lobby = useResource(useCallback((signal: AbortSignal) => partyId && party?.joined ? api.partyLobby(partyId, signal) : Promise.resolve(null), [api, partyId, party?.joined]), { revision });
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

  return <BiteSheet title={party?.joined ? 'Table lobby' : 'Table details'} visible={partyId !== null} onClose={close}
    scrollKey={partyId ?? ''} footer={footer}>
    {details.loading && !party && <BiteLoadingState />}
    {details.error && <BiteError message={details.error} retry={details.reload} />}
    {party && <>
      <View style={{ gap: 4 }}>
        <Text style={[layout.heading, { fontSize: 28, lineHeight: 33 }]}>{party.title}</Text>
        <Text style={layout.subtitle}>{party.canteen_name} · {dayAndTime(party.scheduled_at)}{party.status === 'open' ? ' · ' + relativeTime(party.scheduled_at) : ''}</Text>
      </View>
      {party.joined ? <>
        {lobby.data && <LobbyStage lobby={lobby.data} />}
        {lobby.loading && !lobby.data && <BiteLoadingState />}
        {lobby.error && <BiteError message={lobby.error} retry={lobby.reload} />}
        {lobby.data && <SeatList lobby={lobby.data} />}
        {party.status === 'open' && <>
          <RoomCode party={party} />
          <InviteFriends party={party} seated={lobby.data?.seats.flatMap(s => s.member ? [s.member.user_id] : []) ?? []}
            onInvited={() => setRevision(v => v + 1)} />
        </>}
      </> : <View style={[layout.between, { paddingVertical: 4 }]}>
        <SeatRow party={party} size={34} />
        <Text style={layout.small}>Host · {party.own ? 'you' : party.host_name}</Text>
      </View>}
      {party.invited && !party.joined && <Text style={[layout.small, { color: colors.terracotta, fontFamily: typography.bodyBold }]}>You were invited to this {party.visibility === 'private' ? 'private ' : ''}table.</Text>}
      {!!party.note && <Text style={layout.subtitle}>{party.note}</Text>}

      {party.status === 'open' && !party.joined && <Text style={{ fontFamily: typography.body, fontSize: 12, color: colors.secondary }}>Members see each other&apos;s name and avatar in the lobby.</Text>}
    </>}
  </BiteSheet>;
}
