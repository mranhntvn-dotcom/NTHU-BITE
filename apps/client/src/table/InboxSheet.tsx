import { useCallback, useState } from 'react';
import { useRouter } from 'expo-router';
import { Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { ClubMenuRow } from '../components/ClubControls';
import { BiteButton, BiteEmptyState, BiteError, BiteLoadingState, BiteSheet, layout } from '../components/ui';

export function InboxSheet({ visible, onClose }: { visible: boolean; onClose: () => void }) {
  const { api, state } = useAuth(); const router = useRouter();
  const [offset, setOffset] = useState(0);
  const chats = useResource(useCallback(() => visible ? api.conversations(offset) : Promise.resolve(null), [api, visible, offset]));
  return <BiteSheet title="Inbox" visible={visible} onClose={() => { setOffset(0); onClose(); }}>
    <Text style={layout.small}>Table groups, friends and matches in one place.</Text>
    {chats.loading && <BiteLoadingState />}{chats.error && <BiteError message={chats.error} retry={chats.reload} />}
    {chats.data?.length === 0 && <BiteEmptyState title="No conversations yet" message="Join a table or message a friend to start one." />}
    {chats.data?.map(c => <ClubMenuRow key={c.id} label="Open conversation"
      title={c.name || c.members.filter(m => m.user_id !== state.user?.id).map(m => m.display_name).join(', ') || 'Conversation'}
      description={(c.unread ? `${c.unread} unread` : 'Up to date') + (c.connection_status === 'ended' ? ' · Ended' : '')}
      icon={c.kind === 'group' ? 'people-outline' : 'chatbubble-outline'}
      onPress={() => { onClose(); router.push({ pathname: '/chat', params: { id: c.id } }); }} />)}
    {(offset > 0 || (chats.data?.length ?? 0) >= 20) && <View style={layout.row}>
      <BiteButton title="Newer" disabled={!offset || chats.loading} onPress={() => setOffset(v => Math.max(0, v - 20))} />
      <BiteButton title="Older" disabled={!chats.data || chats.data.length < 20 || chats.loading} onPress={() => setOffset(v => v + 20)} />
    </View>}
  </BiteSheet>;
}
