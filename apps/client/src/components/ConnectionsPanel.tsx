import { useCallback, useEffect, useState } from 'react';
import { Text, View } from 'react-native';
import type { ConnectionGroup, Person } from '../api/types.ts';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BiteAvatar } from './BiteAvatar';
import { BitePhoto } from './BitePhoto';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, layout } from './ui';
import { useNotifications } from '../notifications/NotificationProvider';
import { UnreadBadge } from './UnreadBadge';

const groups: [ConnectionGroup, string][] = [
  ['friends', 'Friends'], ['incoming', 'Received'], ['outgoing', 'Sent'],
  ['following', 'Following'], ['followers', 'Followers'], ['blocked', 'Blocked'],
];

export function ConnectionsPanel({ onInvite, initialGroup, focusUserId, notificationId }: {
  onInvite?: (person: Person) => Promise<void>; initialGroup?: ConnectionGroup;
  focusUserId?: string; notificationId?: string;
}) {
  const { api } = useAuth();
  const notifications = useNotifications();
  const markNotification = notifications.mark;
  const [group, setGroup] = useState<ConnectionGroup>(groups.some(g => g[0] === initialGroup) ? initialGroup! : 'friends');
  const [offset, setOffset] = useState(0);
  const [code, setCode] = useState('');
  const [managing, setManaging] = useState(!onInvite);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [revision, setRevision] = useState(0);
  const [confirmation, setConfirmation] = useState<{ name: string; action: () => Promise<unknown> } | null>(null);
  const load = useCallback((signal: AbortSignal) => api.connections(group, offset, signal), [api, group, offset]);
  const people = useResource(load, { revision });
  const loadCode = useCallback((signal: AbortSignal) => api.friendCode(signal), [api]);
  const ownCode = useResource(loadCode);
  const loadFocus = useCallback((signal: AbortSignal) => focusUserId ? api.connectionPerson(focusUserId, signal) : Promise.resolve(null), [api, focusUserId]);
  const focus = useResource(loadFocus);
  const displayed = focus.data ? [focus.data, ...(people.data ?? []).filter(p => p.user_id !== focus.data?.user_id)] : people.data;
  useEffect(() => {
    if (focus.data && notificationId && /^\d+$/.test(notificationId)) {
      void markNotification([Number(notificationId)]).catch(() => setError('Could not save read status.'));
    }
  }, [focus.data, notificationId, markNotification]);

  async function perform(action: () => Promise<unknown>, text: string) {
    if (busy) return;
    setBusy(true); setError(null); setMessage(null);
    try {
      await action(); setConfirmation(null); setMessage(text); setRevision(value => value + 1);
      focus.reload(); await notifications.refresh();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update this connection.');
    } finally { setBusy(false); }
  }

  return <View style={layout.section}>
    <Text style={layout.subtitle}>Follow for Community posts. Friends unlock meals together and your shared albums.</Text>
    {onInvite && <BiteButton title={managing ? 'Choose a friend' : 'Manage connections'} onPress={() => {
      setManaging(value => !value); setGroup('friends'); setOffset(0);
    }} />}
    {managing && <>
      {!initialGroup && <><Text style={layout.heading}>Your friend code</Text>
      {ownCode.loading && <BiteLoadingState />}
      {ownCode.error && <BiteError message={ownCode.error} retry={ownCode.reload} />}
      {ownCode.data && <>
        <Text selectable style={{ fontSize: 20, fontWeight: '600', letterSpacing: 1 }}>
          {ownCode.data.code.match(/.{1,4}/g)?.join('-')}</Text>
        <View style={{ width: 220, maxWidth: '100%', alignSelf: 'center' }}>
          <BitePhoto key={ownCode.data.code} path={ownCode.data.qr_path} label="Your friend QR code" square />
        </View>
        <Text style={layout.small}>Scan with your phone’s QR reader, then paste the code below in BITE. Share it with people you know.</Text>
        <BiteButton title="Generate new code" disabled={busy} onPress={() => {
          setConfirmation({ name: 'Replace your code? Previously shared codes will stop working.',
            action: async () => { await api.rotateFriendCode(); ownCode.reload(); } });
        }} />
      </>}
      <BiteInput label="Friend code" value={code} onChangeText={setCode} maxLength={24}
        autoCapitalize="characters" autoCorrect={false} editable={!busy} />
      <BiteButton title="Send friend request" variant="primary" disabled={busy || code.replace(/-/g, '').trim().length !== 20}
        onPress={() => { void perform(async () => { await api.requestFriend(code.trim()); setCode(''); },
          'Request sent. Friendship requires the recipient to accept.'); }} />
      </>}
      <View style={layout.row}>{groups.map(([value, label]) => <View key={value}><BiteButton title={label}
        selected={group === value} disabled={busy} onPress={() => { setGroup(value); setOffset(0); }} />
        {value === 'incoming' && <UnreadBadge count={notifications.summary.incoming} />}</View>)}</View>
    </>}
    {message && <Text accessibilityLiveRegion="polite" style={layout.small}>{message}</Text>}
    {error && <BiteError message={error} />}
    {confirmation && <View style={layout.card}>
      <Text style={layout.subtitle}>{confirmation.name}</Text>
      <BiteButton title="Confirm change" variant="destructive" disabled={busy}
        onPress={() => { void perform(confirmation.action, 'Connection updated.'); }} />
      <BiteButton title="Keep connection" disabled={busy} onPress={() => setConfirmation(null)} />
    </View>}
    <View style={layout.between}><Text style={layout.heading}>{groups.find(([value]) => value === group)?.[1]}</Text>
      <BiteButton title="Refresh connections" disabled={busy} onPress={() => setRevision(value => value + 1)} /></View>
    {people.loading && <BiteLoadingState />}
    {people.error && <BiteError message={people.error} retry={people.reload} />}
    {people.data?.length === 0 && <Text style={layout.small}>{group === 'friends' ?
      'No friends yet. Exchange a code and accept a request to eat together.' : 'No connections in this list yet.'}</Text>}
    {focus.error && <BiteError message={focus.error} retry={focus.reload} />}
    {displayed?.map(person => <View key={person.user_id} style={layout.section}>
      <View style={[layout.row, { flexWrap: 'nowrap' }]}>
        <View><BiteAvatar name={person.display_name} /><UnreadBadge count={notifications.summary.targets
          .filter(t => t.target_type === 'connection' && t.target_id === person.user_id).reduce((n, t) => n + t.count, 0)} /></View>
        <Text style={[layout.heading, { flex: 1 }]}>{person.display_name}</Text>
      </View>
      <View style={layout.row}>
        {notifications.summary.targets.some(t => t.target_type === 'connection' && t.target_id === person.user_id) &&
          <BiteButton title="Mark as read" onPress={() => { void notifications.acknowledge('connection', person.user_id)
            .catch(() => setError('Could not save read status.')); }} />}
        {person.blocked ? <BiteButton title={'Unblock ' + person.display_name} disabled={busy}
          onPress={() => { void perform(() => api.unblock(person.user_id), 'Unblocked. Friendship and follows are not restored.'); }} /> : <>
          {person.friend_status === 'incoming' && <BiteButton title={'Accept ' + person.display_name} variant="primary" disabled={busy}
            onPress={() => { void perform(() => api.acceptFriend(person.user_id), 'You are now friends.'); }} />}
          {person.friend_status === 'friends' && onInvite && <BiteButton title={'Invite ' + person.display_name} variant="primary" disabled={busy}
            onPress={() => { void perform(() => onInvite(person), 'Meal invitation sent.'); }} />}
          <BiteButton title={(person.following ? 'Unfollow ' : 'Follow ') + person.display_name} disabled={busy}
            onPress={() => { void perform(() => person.following ? api.unfollow(person.user_id) : api.follow(person.user_id),
              person.following ? 'Unfollowed.' : 'Following Community posts.'); }} />
          {person.friend_status !== 'none' && <BiteButton title={person.friend_status === 'friends' ? 'Unfriend' :
            person.friend_status === 'incoming' ? 'Decline request' : 'Cancel request'} disabled={busy}
            onPress={() => setConfirmation({ name: person.friend_status === 'friends' ?
              'Remove friendship? Friends posts and shared albums will become unavailable until you reconnect.' : 'Remove this request?',
              action: () => api.removeFriend(person.user_id) })} />}
          <BiteButton title={'Block ' + person.display_name} disabled={busy} onPress={() => setConfirmation({
            name: 'Block this person? Friendship and both follows will be removed. Shared albums will become unavailable.',
            action: () => api.block(person.user_id) })} />
        </>}
      </View><View style={layout.divider} />
    </View>)}
    {(offset > 0 || people.data?.length === 20) && <View style={layout.row}>
      <BiteButton title="Previous connections" disabled={people.loading || offset === 0} onPress={() => setOffset(value => Math.max(0, value - 20))} />
      <BiteButton title="More connections" disabled={people.loading || people.data?.length !== 20} onPress={() => setOffset(value => value + 20)} />
    </View>}
  </View>;
}
