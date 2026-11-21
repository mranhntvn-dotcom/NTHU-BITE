import { useFocusEffect, useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Platform, Pressable, ScrollView, Text, TextInput, View, useWindowDimensions } from 'react-native';
import type { Conversation } from '../../src/api/together';
import { useAuth } from '../../src/auth/AuthProvider';
import { ChatView } from '../../src/chat/ChatView';
import { NewMessageSheet } from '../../src/chat/NewMessageSheet';
import { closesIn } from '../../src/chat/time';
import { refreshChatUnread } from '../../src/chat/unread';
import { BiteAvatar } from '../../src/components/BiteAvatar';
import { BiteIcon } from '../../src/components/BiteIcon';
import { CLUB_RAIL_BREAKPOINT } from '../../src/components/BiteTabBar';
import { brutal, colors, palette, typography } from '../../src/components/tokens';
import { BiteChip, BiteEmptyState, BiteError, BiteLoadingState, IconButton, layout } from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Tip } from '../../src/tutorial/TipBubble';

type Filter = 'all' | 'requests' | 'tables' | 'unread';

function when(seconds: number, now = Date.now()) {
  const minutes = Math.round((now - seconds * 1000) / 60000);
  if (minutes < 1) return 'now';
  if (minutes < 60) return `${minutes} min`;
  if (minutes < 24 * 60) return `${Math.round(minutes / 60)} h`;
  return new Date(seconds * 1000).toLocaleDateString('en-US', { timeZone: 'Asia/Taipei', month: 'short', day: 'numeric' });
}
const isIncoming = (c: Conversation) => c.request?.status === 'pending' && !c.request.from_me;
const titleOf = (c: Conversation, me?: string) => c.name || c.members.filter(m => m.user_id !== me).map(m => m.display_name).join(', ') || 'Conversation';

function Row({ chat, me, selected, onOpen }: { chat: Conversation; me?: string; selected: boolean; onOpen: () => void }) {
  const other = chat.members.find(m => m.user_id !== me);
  const title = titleOf(chat, me);
  const last = chat.last_message;
  const preview = last ? (last.mine ? 'You: ' : '') + (last.kind === 'dish' || last.kind === 'shop' ? 'Shared ' + last.text : last.text)
    : chat.request?.from_me ? 'Say hello. One message until they accept.' : chat.table_id ? 'Say hi to your table.' : 'No messages yet';
  const note = isIncoming(chat) ? 'MESSAGE REQUEST' : chat.expires_at ? `DISAPPEARS IN ${closesIn(chat.expires_at).toUpperCase()}` : '';
  return <Pressable accessibilityRole="button" onPress={onOpen} accessibilityState={{ selected }}
    accessibilityLabel={`${title}${chat.unread ? `, ${chat.unread} unread` : ''}. ${preview}`}
    style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 12, paddingHorizontal: 14,
      borderLeftWidth: 4, borderColor: selected ? colors.primary : 'transparent',
      backgroundColor: selected ? colors.surface : pressed ? colors.neutral : 'transparent' })}>
    {chat.kind === 'direct' ? <BiteAvatar name={title} path={other?.avatar_path ?? null} size={44} />
      : <View style={{ width: 44, height: 44, borderRadius: 12, alignItems: 'center', justifyContent: 'center', ...brutal.slab(2, chat.table_id ? palette.amber : palette.mint) }}>
        <BiteIcon name={chat.table_id ? 'restaurant-outline' : 'people-outline'} size={20} color={palette.onAccent} />
      </View>}
    <View style={{ flex: 1, minWidth: 0, gap: 2 }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', gap: 8 }}>
        <Text numberOfLines={1} style={{ flex: 1, fontFamily: chat.unread || isIncoming(chat) ? typography.bodyBold : typography.bodyMedium, fontSize: 15, color: colors.text }}>{title}</Text>
        {last && <Text style={{ fontFamily: typography.mono, fontSize: 11, color: colors.secondary }}>{when(last.created_at)}</Text>}
      </View>
      <Text numberOfLines={1} style={{ fontFamily: typography.body, fontSize: 13, color: chat.unread ? colors.text : colors.secondary }}>{preview}</Text>
      {!!note && <Text style={{ fontFamily: typography.monoBold, fontSize: 10, color: colors.terracotta }}>{note}</Text>}
    </View>
    {chat.unread > 0 && <View style={{ minWidth: 22, height: 22, borderRadius: 11, paddingHorizontal: 6, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.notification }}>
      <Text style={{ fontFamily: typography.bodyBold, fontSize: 12, color: '#FFFFFF' }}>{chat.unread}</Text>
    </View>}
  </Pressable>;
}

/** Chat: search, filters, today's tablemates, New message; on desktop the open chat sits beside the list. */
export default function InboxScreen() {
  const { api, state } = useAuth(); const router = useRouter();
  const params = useLocalSearchParams<{ id?: string }>();
  const { width } = useWindowDimensions();
  const desktop = Platform.OS === 'web' && width >= CLUB_RAIL_BREAKPOINT;
  const [revision, setRevision] = useState(0);
  const [filter, setFilter] = useState<Filter>('all'); const [query, setQuery] = useState('');
  const [selected, setSelected] = useState<string | null>(null);
  const [composing, setComposing] = useState(false); const [busy, setBusy] = useState(false);
  const [today, setToday] = useState(() => new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 10));
  useEffect(() => { if (typeof params.id === 'string' && params.id) setSelected(params.id); }, [params.id]);
  useFocusEffect(useCallback(() => {
    setRevision(v => v + 1); refreshChatUnread();
    setToday(new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 10));
    const timer = setInterval(() => {
      setRevision(v => v + 1);
      setToday(new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 10));
    }, 15000);
    return () => clearInterval(timer);
  }, []));
  const chats = useResource(useCallback(() => api.conversations(0), [api]), { revision, retainData: true });
  const recent = useResource(useCallback((s: AbortSignal) => api.recentTablemates(s), [api]), { revision, retainData: true });
  const me = state.user?.id;
  const activeNow = (recent.data ?? []).filter(p => new Date(p.scheduled_at * 1000 + 8 * 3600000).toISOString().slice(0, 10) === today).slice(0, 8);
  const recentOf = (c: Conversation) => c.last_message?.created_at ?? 0;
  const term = query.trim().toLowerCase();
  const all = [...(chats.data ?? [])].sort((a, b) => Number(isIncoming(b)) - Number(isIncoming(a)) || recentOf(b) - recentOf(a));
  const shown = all.filter(c => (filter === 'all' || (filter === 'requests' ? isIncoming(c) : filter === 'tables' ? !!c.table_id : c.unread > 0))
    && (!term || titleOf(c, me).toLowerCase().includes(term) || (c.last_message?.text ?? '').toLowerCase().includes(term)));
  const requests = all.filter(isIncoming).length;
  const firstTable = shown.find(c => c.table_id);
  const open = (id: string) => {
    if (desktop) { setSelected(id); return; }
    router.push({ pathname: '/chat', params: { id } });
  };
  const messageTablemate = async (userId: string) => {
    if (busy) return; setBusy(true);
    try { const chat = await api.directConversation(userId); setRevision(v => v + 1); open(chat.id); } finally { setBusy(false); }
  };

  const list = <View style={{ flex: desktop ? undefined : 1, width: desktop ? 380 : '100%', borderRightWidth: desktop ? 2 : 0, borderColor: colors.ink }}>
    <View style={{ padding: 18, paddingBottom: 10, gap: 12 }}>
      <Tip id="tip-chat"><View style={layout.between}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
          {!desktop && <IconButton title="Back" name="arrow-back" onPress={() => { if (router.canGoBack()) router.back(); else router.replace('/'); }} />}
          <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, fontSize: 32, color: colors.text }}>Chat</Text>
        </View>
        <Pressable accessibilityRole="button" onPress={() => setComposing(true)}
          style={({ pressed }) => ({ minHeight: 44, paddingHorizontal: 14, borderRadius: 12, justifyContent: 'center', ...brutal.slab(3, pressed ? '#145C40' : palette.forest) })}>
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 14, color: '#FFFFFF' }}>+ New message</Text>
        </Pressable>
      </View></Tip>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, borderWidth: 2, borderColor: colors.ink, borderRadius: 999, paddingHorizontal: 14, backgroundColor: colors.surface }}>
        <BiteIcon name="search" size={16} color={colors.text} />
        <TextInput value={query} onChangeText={setQuery} accessibilityLabel="Search chats" placeholder="Search chats"
          placeholderTextColor={colors.secondary} style={{ flex: 1, paddingVertical: 11, fontFamily: typography.body, fontSize: 15, color: colors.text }} />
      </View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6 }}>
        {([['all', 'All'], ['requests', requests ? `Requests · ${requests}` : 'Requests'], ['tables', 'Tables'], ['unread', 'Unread']] as const)
          .map(([id, label]) => <BiteChip key={id} label={label} selected={filter === id} onPress={() => setFilter(id)} />)}
      </ScrollView>
      {activeNow.length > 0 && <View style={{ gap: 8 }}>
        <Text style={{ fontFamily: typography.monoBold, fontSize: 11, letterSpacing: 1.5, color: colors.text }}>TODAY AT YOUR TABLES</Text>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 14 }}>
          {activeNow.map(p => <Pressable key={p.user_id} accessibilityRole="button" disabled={busy} accessibilityLabel={`Message ${p.display_name}`}
            onPress={() => { void messageTablemate(p.user_id); }} style={{ alignItems: 'center', gap: 4, width: 56 }}>
            <BiteAvatar name={p.display_name} path={p.avatar_path} size={48} />
            <Text numberOfLines={1} style={{ fontFamily: typography.body, fontSize: 12, color: colors.text }}>{p.display_name}</Text>
          </Pressable>)}
        </ScrollView>
      </View>}
    </View>
    {chats.loading && !chats.data && <View style={{ padding: 18 }}><BiteLoadingState /></View>}
    {chats.error && <View style={{ padding: 18 }}><BiteError message={chats.error} retry={chats.reload} /></View>}
    <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingBottom: 24 }}>
      {chats.data && shown.length === 0 && <View style={{ paddingHorizontal: 18 }}><BiteEmptyState
        title={term || filter !== 'all' ? 'Nothing matches' : 'No conversations yet'}
        message={term || filter !== 'all' ? 'Try another search or filter.' : 'Start one with New message, or join a table to chat with it.'} /></View>}
      {shown.map((chat, index) => <View key={chat.id}>
        {index > 0 && <View style={{ height: 1, backgroundColor: colors.border, marginLeft: 70 }} />}
        {chat.id === firstTable?.id
          ? <Tip id="tip-table-chat"><Row chat={chat} me={me} selected={desktop && chat.id === selected} onOpen={() => open(chat.id)} /></Tip>
          : <Row chat={chat} me={me} selected={desktop && chat.id === selected} onOpen={() => open(chat.id)} />}
      </View>)}
    </ScrollView>
  </View>;

  return <SafeAreaView edges={desktop ? [] : ['top', 'left', 'right']} style={{ flex: 1, backgroundColor: colors.background }}>
    <View style={{ flex: 1, flexDirection: 'row' }}>
      {list}
      {desktop && <View style={{ flex: 1, minWidth: 0 }}>
        {selected ? <ChatView key={selected} id={selected} embedded /> : <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', gap: 10, padding: 24 }}>
          <BiteIcon name="chatbubble-ellipses-outline" size={44} color={colors.secondary} />
          <Text style={[layout.subtitle, { textAlign: 'center' }]}>Pick a conversation, or start a new one.</Text>
        </View>}
      </View>}
    </View>
    <NewMessageSheet visible={composing} onClose={() => setComposing(false)}
      onOpened={id => { setComposing(false); setRevision(v => v + 1); open(id); }} />
  </SafeAreaView>;
}
