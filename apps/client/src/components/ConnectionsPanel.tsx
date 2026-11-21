import { useCallback, useState } from 'react';
import { Text, View } from 'react-native';
import { useFocusEffect, useRouter } from 'expo-router';
import type { ConnectionGroup, Person } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { useNotifications } from '../notifications/NotificationProvider';
import { useSeenNotifications } from '../notifications/useSeenNotifications';
import { BitePhoto } from './BitePhoto';
import { BiteAvatar } from './BiteAvatar';
import { ProfileLink } from './ProfileLink';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, layout } from './ui';
import { Tip } from '../tutorial/TipBubble';

const groups: [ConnectionGroup, string][] = [['friends', 'Friends'], ['incoming', 'Requests'],
  ['outgoing', 'Requested'], ['following', 'Following'], ['followers', 'Followers'], ['blocked', 'Blocked']];

function SeenConnection({ targetType, userId, opened = false }: {
  targetType: 'connection' | 'reconnection'; userId: string; opened?: boolean;
}) {
  const { summary } = useNotifications();
  const unread = summary.targets.some(target => target.target_type === targetType && target.target_id === userId);
  useSeenNotifications(targetType, opened || unread ? userId : undefined);
  return null;
}

export function ConnectionsPanel({ onInvite, focusPersonId, focusUserId, initialGroup, notificationId, inviteLabel, onOpenProfile }: {
  onOpenProfile?: () => void;
  onInvite?: (person: Person) => Promise<unknown>; focusPersonId?: string; focusUserId?: string; initialGroup?: ConnectionGroup; notificationId?: string; inviteLabel?: string;
}) {
  const { api } = useAuth();
  const router = useRouter();
  const notifications = useNotifications();
  const [group, setGroup] = useState<ConnectionGroup>(initialGroup ?? 'friends');
  const [offset, setOffset] = useState(0);
  const [revision, setRevision] = useState(0);
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Person[] | null>(null);
  const [code, setCode] = useState('');
  const [showCode, setShowCode] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [confirmation, setConfirmation] = useState<{ text: string; action: () => Promise<unknown> } | null>(null);
  const load = useCallback(() => api.connections(group, offset), [api, group, offset]);
  const people = useResource(load, { revision });
  const counts = useResource(useCallback(() => api.connectionCounts(), [api]), { revision });
  const incoming = useResource(useCallback(() => api.reconnections(), [api]), { revision });
  const ownCode = useResource(useCallback(() => api.friendCode(), [api]), { revision });
  const focus = useResource(useCallback(() => (focusPersonId ?? focusUserId) ? api.connectionPerson((focusPersonId ?? focusUserId)!) : Promise.resolve(null), [api, focusPersonId, focusUserId]), { revision });
  useFocusEffect(useCallback(() => { setRevision(r => r + 1); }, []));
  async function perform(action: () => Promise<unknown>, message = 'Connection updated.') {
    setBusy(true); setError(''); setNotice('');
    try {
      await action(); setNotice(message); setConfirmation(null); setRevision(r => r + 1);
      if (results) {
        const refreshed = await Promise.all(results.map(p => api.connectionPerson(p.user_id).catch(() => null)));
        setResults(refreshed.filter((p): p is Person => p !== null));
      }
      if (notificationId && /^\d+$/.test(notificationId)) void notifications.mark([Number(notificationId)]);
      void notifications.refresh();
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not update connection.'); }
    finally { setBusy(false); }
  }
  const displayed = results ?? (focus.data ? [focus.data, ...(people.data ?? []).filter(p => p.user_id !== focus.data?.user_id)] : people.data);
  return <View style={layout.section}>
    <Text style={layout.heading}>Add your friend</Text>
    <Text style={layout.small}>Follow someone you know. Two approved follows make you friends. Private accounts approve requests first.</Text>
    {counts.data && <Text style={layout.small}>{counts.data.friends} friends · {counts.data.followers} followers · {counts.data.following} following</Text>}
    <BiteInput label="Find a username" autoCapitalize="none" autoCorrect={false} value={query} onChangeText={setQuery} maxLength={254} />
    <Tip id="tip-connections" inSheet><View style={layout.row}>
      <BiteButton title="Search people" disabled={busy || !query.trim()} onPress={() => { void perform(async () => {
        setResults(await api.searchPeople(query.trim()));
      }, 'Search updated.'); }} />
      {results && <BiteButton title="Back to connections" onPress={() => setResults(null)} />}
      <BiteButton title={showCode ? 'Hide my code' : 'My friend code / QR'} onPress={() => setShowCode(v => !v)} />
    </View></Tip>
    {showCode && ownCode.data && <View style={layout.card}>
      <Text selectable>{ownCode.data.code}</Text>
      <BitePhoto path={ownCode.data.qr_path} label="Your personal friend code QR" square />
      <Text style={layout.small}>Share this code with someone you know. Entering it sends one follow or private follow request.</Text>
      <BiteButton title="Rotate my code" disabled={busy} onPress={() => setConfirmation({ text: 'Replace your friend code? The old code and QR will stop working.', action: () => api.rotateFriendCode() })} />
    </View>}
    <BiteInput label="Enter a friend code" value={code} onChangeText={setCode} autoCapitalize="characters" autoCorrect={false} maxLength={24} />
    <BiteButton title="Find by code" disabled={busy || code.replace(/-/g, '').trim().length !== 20} onPress={() => {
      void perform(async () => { const p = await api.requestFriend(code.trim()); setResults([p]); setCode(''); }, 'Follow updated. Private accounts must accept first.');
    }} />
    {incoming.data?.map(r => <View key={r.user_id} style={layout.card}>
      <SeenConnection targetType="reconnection" userId={r.user_id} />
      <Text style={layout.heading}>{r.display_name} wants to reconnect</Text>
      <Text style={layout.small}>{r.consent}</Text>
      <Text style={layout.small}>Accepting makes you friends through two approved follows. Past hidden chats and ended streaks stay closed.</Text>
      <View style={layout.row}>
        <BiteButton title="Accept reconnection and mutual follows" disabled={busy} onPress={() => { void perform(() => api.resolveReconnection(r.user_id, 'accept')); }} />
        <BiteButton title="Decline reconnection" disabled={busy} onPress={() => { void perform(() => api.resolveReconnection(r.user_id, 'decline')); }} />
      </View>
    </View>)}
    <View style={layout.row}>{groups.map(([value, label]) => <BiteButton key={value} title={label} selected={group === value && !results} disabled={busy}
      onPress={() => { setGroup(value); setResults(null); setOffset(0); }} />)}</View>
    <BiteButton title="Refresh connections" disabled={busy} onPress={() => setRevision(r => r + 1)} />
    {notice !== '' && <Text accessibilityLiveRegion="polite" style={layout.small}>{notice}</Text>}
    {error !== '' && <BiteError message={error} />}
    {people.error && <BiteError message={people.error} retry={people.reload} />}
    {incoming.error && <BiteError message={incoming.error} retry={incoming.reload} />}
    {focus.error && <BiteError message={focus.error} retry={focus.reload} />}
    {confirmation && <View style={layout.card}>
      <Text style={layout.subtitle}>{confirmation.text}</Text>
      <BiteButton title="Confirm" variant="destructive" disabled={busy} onPress={() => { void perform(confirmation.action); }} />
      <BiteButton title="Cancel" disabled={busy} onPress={() => setConfirmation(null)} />
    </View>}
    {people.loading && <BiteLoadingState />}
    {displayed?.length === 0 && <Text style={layout.small}>No people in this list. Search a username or exchange a friend code.</Text>}
    {displayed?.map(p => <View key={p.user_id} style={layout.card}>
      <SeenConnection targetType="connection" userId={p.user_id} opened={p.user_id === focus.data?.user_id} />
      <ProfileLink userId={p.user_id} name={p.display_name} onNavigate={onOpenProfile} style={layout.row}>
        <BiteAvatar name={p.display_name} path={p.avatar_path} /><View style={{ flex: 1 }}>
        <Text style={layout.heading}>{p.display_name}</Text><Text style={layout.small}>{p.username ? '@' + p.username : 'Member'} · {p.is_private ? 'Private' : 'Public'}</Text>
        <Text style={layout.small}>{p.follow_state}</Text>
      </View></ProfileLink>
      {p.bio ? <Text style={layout.subtitle}>{p.bio}</Text> : null}
      <View style={layout.row}>
        {p.blocked ? <BiteButton title="Unblock" disabled={busy} onPress={() => { void perform(() => api.unblock(p.user_id)); }} /> : p.can_reconnect ? <>
          <BiteButton title={p.reconnect_pending ? 'Cancel reconnection request' : 'Request reconnection'} disabled={busy} onPress={() => {
            if (p.reconnect_pending) { void perform(() => api.resolveReconnection(p.user_id, 'cancel')); }
            else setConfirmation({ text: 'Request reconnection? You agree to follow each other if they accept, including private accounts. Searching alone changes no access.', action: () => api.requestReconnection(p.user_id) });
          }} />
        </> : <>
          <BiteButton title={p.requested ? 'Cancel follow request' : p.following ? 'Unfollow' : p.follow_state} disabled={busy} onPress={() => {
            void perform(() => p.following || p.requested ? api.unfollow(p.user_id) : api.follow(p.user_id));
          }} />
          {p.friend_status === 'incoming' && <>
            <BiteButton title="Accept follow request" disabled={busy} onPress={() => { void perform(() => api.acceptFriend(p.user_id)); }} />
            <BiteButton title="Decline follow request" disabled={busy} onPress={() => { void perform(() => api.declineFollow(p.user_id)); }} />
          </>}
          {p.followed_by && <BiteButton title="Remove follower" disabled={busy} onPress={() => { void perform(() => api.removeFollower(p.user_id)); }} />}
          {p.friend_status === 'friends' && <BiteButton title={onInvite ? inviteLabel ?? 'Invite to a meal' : 'Open chat'} disabled={busy} onPress={() => {
            void perform(async () => { if (onInvite) return onInvite(p); const chat = await api.directConversation(p.user_id); router.push({ pathname: '/chat', params: { id: chat.id } }); });
          }} />}
          <BiteButton title="End connection & hide" disabled={busy} onPress={() => setConfirmation({
            text: 'End this connection and hide? Both follows and pending requests will be removed. Your direct chat closes, future shared meals are cancelled and your pair streak ends. You will leave every shared group; ownership passes to another member or the group is archived. You can search for them later to request reconnection. This cannot remove information already seen or saved.',
            action: () => api.endConnection(p.user_id),
          })} />
          <BiteButton title="Block" disabled={busy} onPress={() => setConfirmation({ text: 'Block this person? Connections close and both follows are removed. Neither person can find or contact the other until all blocks are removed.', action: () => api.block(p.user_id) })} />
        </>}
      </View>
    </View>)}
    {!results && <View style={layout.row}>
      {offset > 0 && <BiteButton title="Previous connections" onPress={() => setOffset(o => Math.max(0, o - 20))} />}
      {people.data?.length === 20 && <BiteButton title="More connections" onPress={() => setOffset(o => o + 20)} />}
    </View>}
  </View>;
}
