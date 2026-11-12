import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import type { Conversation } from '../src/api/together';
import { useAuth } from '../src/auth/AuthProvider';
import { BiteAvatar } from '../src/components/BiteAvatar';
import { BiteIcon } from '../src/components/BiteIcon';
import { brutal, colors, palette, typography } from '../src/components/tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteLoadingState, IconButton, Screen, layout } from '../src/components/ui';
import { useResource } from '../src/hooks/useResource';
import { closesIn } from '../src/chat/time';

function when(seconds: number, now = Date.now()) {
  const minutes = Math.round((now - seconds * 1000) / 60000);
  if (minutes < 1) return 'now';
  if (minutes < 60) return `${minutes} min`;
  if (minutes < 24 * 60) return `${Math.round(minutes / 60)} h`;
  return new Date(seconds * 1000).toLocaleDateString('en-US', { timeZone: 'Asia/Taipei', month: 'short', day: 'numeric' });
}

function Row({ chat, me, onOpen }: { chat: Conversation; me?: string; onOpen: () => void }) {
  const other = chat.members.find(m => m.user_id !== me);
  const title = chat.name || chat.members.filter(m => m.user_id !== me).map(m => m.display_name).join(', ') || 'Conversation';
  const last = chat.last_message;
  const preview = last ? (last.mine ? 'You: ' : '') + (last.kind === 'dish' || last.kind === 'shop' ? 'Shared ' + last.text : last.text)
    : chat.request?.from_me ? 'Say hello. One message until they accept.' : chat.table_id ? 'Say hi to your table.' : 'No messages yet';
  const incoming = chat.request?.status === 'pending' && !chat.request.from_me;
  return <Pressable accessibilityRole="button" onPress={onOpen}
    accessibilityLabel={`${title}${chat.unread ? `, ${chat.unread} unread` : ''}. ${preview}`}
    style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 12, paddingHorizontal: 14,
      backgroundColor: pressed ? colors.neutral : 'transparent' })}>
    {chat.kind === 'direct' ? <BiteAvatar name={title} path={other?.avatar_path ?? null} size={46} />
      : <View style={{ width: 46, height: 46, borderRadius: 14, alignItems: 'center', justifyContent: 'center', ...brutal.slab(2, chat.table_id ? palette.amber : palette.mint) }}>
        <BiteIcon name={chat.table_id ? 'restaurant-outline' : 'people-outline'} size={22} color={palette.onAccent} />
      </View>}
    <View style={{ flex: 1, minWidth: 0, gap: 2 }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', gap: 8 }}>
        <Text numberOfLines={1} style={{ flex: 1, fontFamily: chat.unread || incoming ? typography.bodyBold : typography.bodyMedium, fontSize: 16, color: colors.text }}>{title}</Text>
        {last && <Text style={{ fontFamily: typography.mono, fontSize: 11, color: colors.secondary }}>{when(last.created_at)}</Text>}
      </View>
      <Text numberOfLines={1} style={{ fontFamily: typography.body, fontSize: 14, color: chat.unread ? colors.text : colors.secondary }}>{preview}</Text>
      {!!chat.expires_at && <Text style={{ fontFamily: typography.monoBold, fontSize: 11, color: colors.terracotta }}>DISAPPEARS IN {closesIn(chat.expires_at).toUpperCase()}</Text>}
    </View>
    {chat.unread > 0 && <View style={{ minWidth: 22, height: 22, borderRadius: 11, paddingHorizontal: 6, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.notification }}>
      <Text style={{ fontFamily: typography.bodyBold, fontSize: 12, color: '#FFFFFF' }}>{chat.unread}</Text>
    </View>}
  </Pressable>;
}

function Section({ title, chats, me, open }: { title: string; chats: Conversation[]; me?: string; open: (c: Conversation) => void }) {
  if (!chats.length) return null;
  return <View style={{ gap: 6 }}>
    <Text accessibilityRole="header" style={{ fontFamily: typography.monoBold, fontSize: 12, letterSpacing: 2, color: colors.text }}>{title}</Text>
    <View style={{ ...brutal.slab(3, colors.surface), borderRadius: 16, overflow: 'hidden' }}>
      {chats.map((chat, index) => <View key={chat.id}>
        {index > 0 && <View style={{ height: 1, backgroundColor: colors.border, marginLeft: 72 }} />}
        <Row chat={chat} me={me} onOpen={() => open(chat)} />
      </View>)}
    </View>
  </View>;
}

/** Inbox: message requests, live table chats (they disappear after the meal) and direct messages. */
export default function InboxScreen() {
  const { api, state } = useAuth(); const router = useRouter();
  const [revision, setRevision] = useState(0);
  useFocusEffect(useCallback(() => {
    setRevision(v => v + 1);
    const timer = setInterval(() => setRevision(v => v + 1), 15000);
    return () => clearInterval(timer);
  }, []));
  const chats = useResource(useCallback(() => api.conversations(0), [api]), { revision, retainData: true });
  const me = state.user?.id;
  const recent = (c: Conversation) => c.last_message?.created_at ?? 0;
  const all = [...(chats.data ?? [])].sort((a, b) => recent(b) - recent(a));
  const requests = all.filter(c => c.request?.status === 'pending' && !c.request.from_me);
  const tables = all.filter(c => c.table_id && !requests.includes(c));
  const messages = all.filter(c => !c.table_id && !requests.includes(c));
  const open = (c: Conversation) => router.push({ pathname: '/chat', params: { id: c.id } });
  return <Screen maxWidth={760}>
    <View style={layout.between}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <IconButton title="Back" name="arrow-back" onPress={() => { if (router.canGoBack()) router.back(); else router.replace('/together'); }} />
        <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, fontSize: 34, color: colors.text }}>Inbox</Text>
      </View>
    </View>
    {chats.loading && !chats.data && <BiteLoadingState />}
    {chats.error && <BiteError message={chats.error} retry={chats.reload} />}
    {chats.data?.length === 0 && <BiteEmptyState title="No conversations yet"
      message="Join a table to chat with it, or open someone's profile and send a message." />}
    <Section title={`MESSAGE REQUESTS · ${requests.length}`} chats={requests} me={me} open={open} />
    <Section title="TABLES · DISAPPEAR 2 H AFTER THE MEAL" chats={tables} me={me} open={open} />
    <Section title="MESSAGES" chats={messages} me={me} open={open} />
    {(chats.data?.length ?? 0) >= 50 && <Text style={layout.small}>Showing your 50 newest conversations.</Text>}
    <View style={{ alignSelf: 'flex-start' }}><BiteButton title="Find people" onPress={() => router.push({ pathname: '/social', params: { connections: 'friends' } })} /></View>
  </Screen>;
}
