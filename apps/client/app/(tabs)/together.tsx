import { useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';
import { Text, View } from 'react-native';
import type { TogetherSession } from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { BiteAvatar } from '../../src/components/BiteAvatar';
import { colors } from '../../src/components/tokens';
import { MemoryAlbum } from '../../src/components/MemoryAlbum';
import { ConnectionsPanel } from '../../src/components/ConnectionsPanel';
import {
  BiteButton, BiteCard, BiteEmptyState, BiteError, BiteLoadingState,
  BiteSheet, PageHeader, Screen, layout,
} from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { requestLocation } from '../../src/location';

export default function TogetherScreen() {
  const { api, state } = useAuth();
  const [inviting, setInviting] = useState(false);
  const [offset, setOffset] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [album, setAlbum] = useState<string | null>(null);
  const [recoverSession, setRecoverSession] = useState<string | null>(null);
  const [cancelId, setCancelId] = useState<string | null>(null);
  const [revision, setRevision] = useState(0);
  const load = useCallback((signal: AbortSignal) => api.sessions(offset, signal), [api, offset]);
  const loadStreaks = useCallback((signal: AbortSignal) => api.streaks(signal), [api]);
  const sessions = useResource(load, { revision, retainData: true });
  const streaks = useResource(loadStreaks, { revision, retainData: true });
  useFocusEffect(useCallback(() => {
    setRevision(value => value + 1);
    const timer = setInterval(() => setRevision(value => value + 1), 15000);
    return () => clearInterval(timer);
  }, []));

  async function perform(action: () => Promise<unknown>, success: string | null) {
    if (busy) return;
    setBusy(true);
    setError(null);
    setMessage(null);
    try {
      await action();
      if (success) setMessage(success);
      setRevision(value => value + 1);
      setCancelId(null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update this session.');
    } finally { setBusy(false); }
  }

  async function confirm(session: TogetherSession, method: 'manual' | 'gps') {
    await perform(async () => {
      const location = method === 'gps' ? await requestLocation() : undefined;
      const result = await api.confirmSession(session.id, { method, location, recover: recoverSession === session.id });
      setRecoverSession(null);
      if (result.status === 'completed') {
        setMessage(result.credited ? 'Meal completed. Your pair earned a streak point.' :
          'Meal completed. This check-in does not add a streak point yet.');
      } else {
        setMessage('Confirmation saved. Both people must confirm to complete this meal.');
      }
    }, null);
  }

  return <Screen>
    <PageHeader title="Together"
      action={<BiteButton title="Invite partner" onPress={() => setInviting(true)} />} />
    <BiteSheet title="Invite a meal partner" visible={inviting} onClose={() => setInviting(false)}>
      {inviting && <ConnectionsPanel onInvite={async person => {
        await api.inviteFriend(person.user_id); setOffset(0); setInviting(false);
        setRevision(value => value + 1); setMessage('Invitation sent. Your friend can accept from Together.');
      }} />}
      {error && <BiteError message={error} />}
    </BiteSheet>
    {message && <Text style={layout.subtitle} accessibilityLiveRegion="polite">{message}</Text>}
    {error && <BiteError message={error} />}
    <Text style={layout.heading}>Pair streaks</Text>
    {streaks.loading && <BiteLoadingState />}
    {streaks.error && <BiteError message={streaks.error} retry={streaks.reload} />}
    {streaks.data?.map(streak => <BiteCard key={streak.partner_id}>
      <View style={[layout.row, { flexWrap: 'nowrap' }]}>
        <BiteAvatar name={state.user?.display_name ?? 'You'} size={52} path={state.user?.avatar_path} />
        <BiteAvatar name={streak.partner_name} size={52} />
        <View style={{ flex: 1 }}>
          <Text style={layout.small}>Your shared streak</Text>
          <Text style={layout.heading}>{streak.partner_name} · {streak.count} {streak.count === 1 ? 'meal' : 'meals'}</Text>
        </View>
      </View>
      <Text style={{ fontSize: 44, lineHeight: 52, letterSpacing: -1.5, color: colors.text,
        fontWeight: '700', fontVariant: ['tabular-nums'] }}>{streak.count}<Text style={{ fontSize: 16 }}> meals together</Text></Text>
      <Text style={layout.subtitle}>{streak.state === 'active' ? 'Keep your next credited meal within 72 hours.' :
        streak.state === 'recoverable' ? 'Your streak can be recovered with a completed check-in.' :
          'Your next credited meal starts a new streak.'}</Text>
      <Text style={layout.small}>{streak.recovery_uses_remaining} recoveries left this month.</Text>
    </BiteCard>)}
    <Text style={layout.small}>Up to 3 points per pair per Taiwan day, at least 3 hours apart.
      Recovery is available for 48 hours after a 72-hour lapse, twice per month.</Text>
    {streaks.data?.length === 0 && <BiteCard>
      <View style={layout.row}><BiteAvatar name={state.user?.display_name ?? 'You'} size={56} path={state.user?.avatar_path} />
        <Text style={layout.heading}>Make room for good company.</Text></View>
      <Text style={layout.subtitle}>A shared meal is where your story starts. Invite someone and meet for your next bite.</Text>
    </BiteCard>}
    <View style={layout.row}><Text style={layout.heading}>Meal sessions</Text>
      <BiteButton title="Refresh sessions" disabled={busy} onPress={() => setRevision(value => value + 1)} />
    </View>
    {sessions.loading && <BiteLoadingState />}
    {sessions.error && <BiteError message={sessions.error} retry={sessions.reload} />}
    {sessions.data?.length === 0 && <BiteEmptyState title="Make a meal a shared moment"
      message="Exchange friend codes and accept a request, then invite your friend to a meal." />}
    {sessions.data?.map(session => {
      const isInviter = session.inviter_id === state.user?.id;
      const confirmed = isInviter ? session.inviter_confirmed : session.invitee_confirmed;
      const partnerConfirmed = isInviter ? session.invitee_confirmed : session.inviter_confirmed;
      return <View key={session.id} style={{ gap: 12, borderTopWidth: 1,
        borderTopColor: colors.border, paddingVertical: 16 }}>
        <View style={[layout.row, { flexWrap: 'nowrap' }]}>
          <BiteAvatar name={session.partner_name} />
          <View style={{ flex: 1 }}>
            <Text style={layout.heading}>Meal with {session.partner_name}</Text>
            <Text style={layout.small}>{new Date((session.completed_at ?? session.created_at) * 1000).toLocaleString()} · {session.status}</Text>
          </View>
        </View>
        {!session.friendship_active && <Text style={layout.subtitle}>Friendship is required to continue this meal or view its shared memories. History is kept.</Text>}
        {session.friendship_active && session.status === 'invited' && (isInviter ?
          <Text style={layout.subtitle}>Waiting for your partner to accept.</Text> :
          <BiteButton title="Accept invitation" variant="primary" disabled={busy}
            onPress={() => { void perform(() => api.acceptSession(session.id), 'Invitation accepted.'); }} />)}
        {session.friendship_active && session.status === 'accepted' && <>
          <Text style={layout.subtitle}>{confirmed ? 'You confirmed. ' : 'Your confirmation is needed. '}
            {partnerConfirmed ? 'Your partner confirmed.' : 'Waiting for your partner to confirm.'}</Text>
          <Text style={layout.small}>GPS compares recent readings. Manual check-in is your declaration of presence.</Text>
          <BiteButton title={confirmed ? 'Refresh GPS confirmation' : 'Confirm with GPS'} disabled={busy}
            onPress={() => { void confirm(session, 'gps'); }} />
          <BiteButton title="Confirm manually" variant="primary" disabled={busy}
            onPress={() => { void confirm(session, 'manual'); }} />
          {streaks.data?.some(streak => streak.state === 'recoverable' &&
            streak.recovery_uses_remaining > 0 && streak.partner_id === (isInviter ? session.invitee_id : session.inviter_id)) &&
            <BiteButton title={recoverSession === session.id ? 'Recovery selected for next confirmation' : 'Recover streak with this meal'}
              selected={recoverSession === session.id} disabled={busy}
              onPress={() => setRecoverSession(value => value === session.id ? null : session.id)} />}
        </>}
        {session.status === 'completed' && <>
          <Text style={layout.subtitle}>{session.verification === 'gps' ?
            'GPS readings matched with mutual confirmation.' : 'Manual check-in · presence declared by participants.'}</Text>
          <Text style={layout.small}>{session.recovered ? 'Streak recovered and credited.' :
            session.credited ? 'Streak point earned.' : 'Completed without a streak point: spacing or daily cap.'}</Text>
          <BiteButton title={album === session.id ? 'Close memories' : 'View memories'} disabled={!session.friendship_active}
            onPress={() => setAlbum(value => value === session.id ? null : session.id)} />
          <BiteSheet title={'With ' + session.partner_name} visible={album === session.id}
            onClose={() => setAlbum(null)}>
            {album === session.id && session.friendship_active && <MemoryAlbum sessionId={session.id} />}
          </BiteSheet>
        </>}
        {(session.status === 'invited' || session.status === 'accepted') &&
          (cancelId === session.id ? <View style={layout.section}>
            <Text style={layout.subtitle}>Cancel this meal invitation?</Text>
            <BiteButton title="Confirm cancellation" variant="destructive" disabled={busy}
              onPress={() => { void perform(() => api.cancelSession(session.id), 'Invitation cancelled.'); }} />
            <BiteButton title="Keep invitation" disabled={busy} onPress={() => setCancelId(null)} />
          </View> : <BiteButton title="Cancel invitation" disabled={busy}
            onPress={() => setCancelId(session.id)} />)}
      </View>;
    })}
    {((sessions.data?.length ?? 0) >= 20 || offset > 0) && <View style={layout.row}>
      <BiteButton title="Previous sessions" disabled={offset === 0 || sessions.loading}
        onPress={() => setOffset(value => Math.max(0, value - 20))} />
      <BiteButton title="More sessions" disabled={sessions.data?.length !== 20 || sessions.loading}
        onPress={() => setOffset(value => value + 20)} />
    </View>}
  </Screen>;
}
