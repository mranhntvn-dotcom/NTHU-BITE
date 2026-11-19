import { useCallback, useState } from 'react';
import { Platform, Share, Text, View } from 'react-native';
import type { LobbyMember, MealParty } from '../api/parties';
import type { Person } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BiteAvatar } from '../components/BiteAvatar';
import { toast } from '../components/Toast';
import { brutal, colors, typography } from '../components/tokens';
import { BiteButton, BiteEmptyState, BiteLoadingState, IconButton, Reveal, layout } from '../components/ui';
import { useRouter } from 'expo-router';

/** Room code for members to share; on the web it copies, on phones it opens the share sheet. */
export function RoomCode({ party }: { party: MealParty }) {
  if (!party.room_code) return null;
  const code = party.room_code;
  async function share() {
    const message = `Join my BITE table "${party.title}" with room code ${code}`;
    try {
      if (Platform.OS === 'web' && typeof navigator !== 'undefined' && navigator.clipboard) {
        await navigator.clipboard.writeText(code); toast('Room code copied.');
      } else await Share.share({ message });
    } catch { toast('Could not share the code. Read it out instead.', 'error'); }
  }
  return <View style={[layout.between, { padding: 14, borderRadius: 12, ...brutal.slab(3, colors.surface) }]}>
    <View style={{ gap: 2 }}>
      <Text style={{ fontFamily: typography.monoBold, fontSize: 11, letterSpacing: 1.5, color: colors.secondary }}>
        {party.visibility === 'private' ? 'PRIVATE TABLE · ROOM CODE' : 'ROOM CODE'}</Text>
      <Text accessibilityLabel={'Room code ' + code.split('').join(' ')} selectable
        style={{ fontFamily: typography.monoBold, fontSize: 26, letterSpacing: 6, color: colors.text }}>{code}</Text>
    </View>
    <BiteButton title={Platform.OS === 'web' ? 'Copy code' : 'Share code'} onPress={() => { void share(); }} />
  </View>;
}

/** Members invite friends; an invitation also makes a private table visible to them. */
export function InviteFriends({ party, seated, onInvited }: { party: MealParty; seated: string[]; onInvited: () => void }) {
  const { api } = useAuth();
  const [open, setOpen] = useState(false); const [busy, setBusy] = useState<string | null>(null);
  const [sent, setSent] = useState<string[]>([]);
  const friends = useResource(useCallback((signal: AbortSignal) => open ? api.connections('friends', 0, signal) : Promise.resolve(null), [api, open]));
  const candidates = (friends.data ?? []).filter(f => !seated.includes(f.user_id));
  async function invite(friend: Person) {
    setBusy(friend.user_id);
    try { await api.inviteToParty(party.id, [friend.user_id]); setSent(v => [...v, friend.user_id]); toast(`Invited ${friend.display_name}.`); onInvited(); }
    catch (e) { toast(e instanceof Error ? e.message : 'Could not send the invitation.', 'error'); }
    finally { setBusy(null); }
  }
  if (!open) return <BiteButton title="Invite friends" onPress={() => setOpen(true)} />;
  return <Reveal trigger={friends.data ? candidates.length : undefined} style={{ gap: 8 }}>
    <Text style={layout.heading}>Invite friends</Text>
    {friends.loading && <BiteLoadingState />}
    {friends.data && candidates.length === 0 && <BiteEmptyState title="No friends to invite"
      message="Friends are people who follow each other. Share the room code with anyone else." />}
    {candidates.map(f => <View key={f.user_id} style={[layout.row, { flexWrap: 'nowrap', minHeight: 48 }]}>
      <BiteAvatar name={f.display_name} path={f.avatar_path ?? null} size={34} />
      <Text numberOfLines={1} style={[layout.subtitle, { flex: 1, color: colors.text }]}>{f.display_name}</Text>
      <BiteButton title={sent.includes(f.user_id) ? 'Invited' : 'Invite'} disabled={busy !== null || sent.includes(f.user_id)}
        onPress={() => { void invite(f); }} />
    </View>)}
  </Reveal>;
}

/** Follow or add a tablemate as a friend; friends are people who follow each other. */
export function MemberActions({ member }: { member: LobbyMember }) {
  const { api } = useAuth(); const router = useRouter();
  const [revision, setRevision] = useState(0); const [busy, setBusy] = useState(false);
  const person = useResource(useCallback((signal: AbortSignal) => api.connectionPerson(member.user_id, signal), [api, member.user_id]), { revision, retainData: true });
  async function run(action: () => Promise<unknown>, message: string) {
    setBusy(true);
    try { await action(); toast(message); setRevision(v => v + 1); }
    catch (e) { toast(e instanceof Error ? e.message : 'Could not update this connection.', 'error'); }
    finally { setBusy(false); }
  }
  const p = person.data;
  if (!p || p.blocked) return null;
  const name = member.display_name;
  const message = <IconButton title={'Message ' + name} name="chatbubble-outline" disabled={busy} onPress={() => {
    void run(async () => { const chat = await api.directConversation(member.user_id); router.push({ pathname: '/chat', params: { id: chat.id } }); }, 'Chat opened.');
  }} />;
  if (p.friend_status === 'friends') return <View style={layout.row}>
    <Text style={[layout.small, { color: colors.primary, fontFamily: typography.bodyBold }]}>Friends</Text>{message}</View>;
  if (p.friend_status === 'incoming') return <BiteButton title="Accept friend" variant="primary" disabled={busy}
    onPress={() => { void run(() => api.acceptFriend(member.user_id), `You and ${name} are friends now.`); }} />;
  if (p.friend_status === 'outgoing') return <Text style={layout.small}>Friend request sent</Text>;
  return <View style={layout.row}>
    {message}
    {!p.following && !p.requested && <BiteButton title={p.followed_by ? 'Follow back' : 'Follow'} disabled={busy}
      onPress={() => { void run(() => api.follow(member.user_id), p.followed_by ? `You and ${name} are friends now.` : `Following ${name}.`); }} />}
    <BiteButton title="Add friend" variant="primary" disabled={busy}
      onPress={() => { void run(() => api.addFriend(member.user_id), `Friend request sent to ${name}.`); }} />
  </View>;
}
