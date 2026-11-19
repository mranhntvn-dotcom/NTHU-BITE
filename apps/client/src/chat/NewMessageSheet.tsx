import { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BiteAvatar } from '../components/BiteAvatar';
import { colors, typography } from '../components/tokens';
import { BiteError, BiteInput, BiteLoadingState, BiteSheet, layout } from '../components/ui';

type Pick = { user_id: string; display_name: string; avatar_path: string | null; sub: string; friend: boolean };

function Person({ person, busy, onPick }: { person: Pick; busy: boolean; onPick: (p: Pick) => void }) {
  return <Pressable accessibilityRole="button" disabled={busy} onPress={() => onPick(person)}
    accessibilityLabel={`${person.friend ? 'Message' : 'Send a message request to'} ${person.display_name}`}
    style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10, paddingHorizontal: 10, borderRadius: 10,
      backgroundColor: pressed ? colors.neutral : 'transparent' })}>
    <BiteAvatar name={person.display_name} path={person.avatar_path} size={40} />
    <View style={{ flex: 1, minWidth: 0 }}>
      <Text numberOfLines={1} style={{ fontFamily: typography.bodyBold, fontSize: 15, color: colors.text }}>{person.display_name}</Text>
      <Text numberOfLines={1} style={layout.small}>{person.sub}</Text>
    </View>
    <Text style={{ fontFamily: typography.monoBold, fontSize: 10, color: person.friend ? colors.primary : colors.terracotta }}>{person.friend ? 'FRIEND' : 'REQUEST'}</Text>
  </Pressable>;
}

function Group({ title, hint, people, busy, onPick }: { title: string; hint?: string; people: Pick[]; busy: boolean; onPick: (p: Pick) => void }) {
  if (!people.length) return null;
  return <View style={{ gap: 4 }}>
    <View style={layout.between}>
      <Text accessibilityRole="header" style={{ fontFamily: typography.monoBold, fontSize: 11, letterSpacing: 1.5, color: colors.text }}>{title}</Text>
      {!!hint && <Text style={{ fontFamily: typography.mono, fontSize: 10, color: colors.secondary }}>{hint}</Text>}
    </View>
    {people.map(p => <Person key={p.user_id} person={p} busy={busy} onPick={onPick} />)}
  </View>;
}

const day = (seconds: number) => new Date(seconds * 1000).toLocaleDateString('en-US', { timeZone: 'Asia/Taipei', weekday: 'short' });

/** Pick who to message: recent tablemates, friends, people you follow, or a username search. */
export function NewMessageSheet({ visible, onClose, onOpened }: { visible: boolean; onClose: () => void; onOpened: (conversationId: string) => void }) {
  const { api } = useAuth();
  const [query, setQuery] = useState(''); const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  const recent = useResource(useCallback((s: AbortSignal) => visible ? api.recentTablemates(s) : Promise.resolve(null), [api, visible]));
  const friends = useResource(useCallback((s: AbortSignal) => visible ? api.connections('friends', 0, s) : Promise.resolve(null), [api, visible]));
  const following = useResource(useCallback((s: AbortSignal) => visible ? api.connections('following', 0, s) : Promise.resolve(null), [api, visible]));
  const term = query.trim().replace(/^@/, '');
  const found = useResource(useCallback(() => visible && term ? api.searchPeople(term) : Promise.resolve(null), [api, visible, term]));
  const match = (name: string) => !term || name.toLowerCase().includes(term.toLowerCase());
  const seen = new Set<string>();
  const unique = (list: Pick[]) => list.filter(p => { if (seen.has(p.user_id)) return false; seen.add(p.user_id); return true; });
  const tablemates = unique((recent.data ?? []).filter(p => match(p.display_name)).map(p => ({ ...p, sub: `${p.table_title} · ${day(p.scheduled_at)}` })));
  const friendList = unique((friends.data ?? []).filter(p => match(p.display_name)).map(p => ({ user_id: p.user_id, display_name: p.display_name,
    avatar_path: p.avatar_path ?? null, sub: p.username ? '@' + p.username : 'Friend', friend: true })));
  const followList = unique((following.data ?? []).filter(p => match(p.display_name)).map(p => ({ user_id: p.user_id, display_name: p.display_name,
    avatar_path: p.avatar_path ?? null, sub: p.username ? '@' + p.username + ' · you follow them' : 'You follow them', friend: p.friend_status === 'friends' })));
  const searchList = unique((found.data ?? []).map(p => ({ user_id: p.user_id, display_name: p.display_name, avatar_path: p.avatar_path ?? null,
    sub: p.username ? '@' + p.username : '', friend: p.friend_status === 'friends' })));
  const loading = recent.loading || friends.loading || following.loading || found.loading;
  const empty = !loading && !tablemates.length && !friendList.length && !followList.length && !searchList.length;

  async function pick(person: Pick) {
    setBusy(true); setError('');
    try { const chat = await api.directConversation(person.user_id); setQuery(''); onOpened(chat.id); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not open a chat.'); }
    finally { setBusy(false); }
  }

  return <BiteSheet title="New message" visible={visible} onClose={() => { if (!busy) { setQuery(''); onClose(); } }}
    footer={<Text style={layout.small}>Friends chat right away. Anyone else gets a message request: one message until they accept.</Text>}>
    <BiteInput label="To" value={query} onChangeText={setQuery} placeholder="Name or @username" autoCapitalize="none" autoCorrect={false} />
    {!!error && <BiteError message={error} />}
    {loading && <BiteLoadingState />}
    <Group title="RECENT TABLEMATES" hint="LAST 14 DAYS" people={tablemates} busy={busy} onPick={pick} />
    <Group title="FRIENDS" hint="FOLLOW EACH OTHER" people={friendList} busy={busy} onPick={pick} />
    <Group title="PEOPLE YOU FOLLOW" people={followList} busy={busy} onPick={pick} />
    {!!term && <Group title="USERNAMES" people={searchList} busy={busy} onPick={pick} />}
    {empty && <Text style={layout.subtitle}>{term ? 'No one matches that name or username.' : 'Join a table or follow people to see them here.'}</Text>}
  </BiteSheet>;
}
