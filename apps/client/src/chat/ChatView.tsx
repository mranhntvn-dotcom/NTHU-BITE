import { useCallback, useEffect, useRef, useState } from 'react';
import { useFocusEffect, useRouter } from 'expo-router';
import { AppState, Keyboard, KeyboardAvoidingView, Platform, Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import type { ScrollViewInstance } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import type { BibiActivity, Conversation, MealEvent, MessageInput, MessagePage } from '../api/together';
import { requestKey } from '../api/together';
import type { Person } from '../api/types';
import { ApiError } from '../api/client';
import { useAuth } from '../auth/AuthProvider';
import { Bibi } from '../components/Bibi';
import { BiteAvatar } from '../components/BiteAvatar';
import { ProfileLink } from '../components/ProfileLink';
import { BitePhoto } from '../components/BitePhoto';
import { ConnectionsPanel } from '../components/ConnectionsPanel';
import { OurTable } from '../components/OurTable';
import type { MealStartingPoint } from '../components/OurTable';
import { MealPlanner } from '../components/MealPlanner';
import { brutal, colors, palette, typography } from '../components/tokens';
import { BiteIcon } from '../components/BiteIcon';
import { toast } from '../components/Toast';
import { closesIn } from './time';
import { refreshChatUnread } from './unread';
import { attendanceWindow } from '../mealTime';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, BiteSheet, IconButton, layout } from '../components/ui';
import { useSeenNotifications } from '../notifications/useSeenNotifications';

const dayOf = (seconds: number) => new Date(seconds * 1000 + 8 * 3600000).toISOString().slice(0, 10);
const dayLabel = (seconds: number) => {
  const day = dayOf(seconds); const today = dayOf(Date.now() / 1000);
  if (day === today) return 'TODAY';
  if (day === dayOf(Date.now() / 1000 - 86400)) return 'YESTERDAY';
  return new Date(seconds * 1000).toLocaleDateString('en-US', { timeZone: 'Asia/Taipei', weekday: 'short', month: 'short', day: 'numeric' }).toUpperCase();
};

/**
 * One conversation. A full screen on phones; `embedded` renders it inside the desktop Chat
 * pane (no safe-area wrapper, no back button).
 */
export function ChatView({ id, embedded = false }: { id: string; embedded?: boolean }) {
  const { api, state } = useAuth();
  const router = useRouter();
  const [conversation, setConversation] = useState<Conversation | null>(null);
  useSeenNotifications('conversation', embedded && conversation?.id === id ? id : undefined);
  const [page, setPage] = useState<MessagePage | null>(null);
  const [meals, setMeals] = useState<MealEvent[]>([]);
  const [activities, setActivities] = useState<BibiActivity[]>([]);
  const [person, setPerson] = useState<Person | null>(null);
  const [text, setText] = useState('');
  const [answer, setAnswer] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [loadError, setLoadError] = useState('');
  const [loading, setLoading] = useState(true);
  const [before, setBefore] = useState<number>();
  const [bibiOpen, setBibiOpen] = useState(false);
  const dating = Boolean(conversation?.swipe_match_id);
  const [tableOpen, setTableOpen] = useState(false);
  const [initialMeal, setInitialMeal] = useState<MealStartingPoint>();
  const [secretDish, setSecretDish] = useState<number>();
  const [secretQuery, setSecretQuery] = useState('');
  const [planning, setPlanning] = useState(false);
  const [previous, setPrevious] = useState<MealEvent>();
  const [membersOpen, setMembersOpen] = useState(false);
  const [inviteOpen, setInviteOpen] = useState(false);
  const [groupRequests, setGroupRequests] = useState<{ user_id: string; display_name: string }[]>([]);
  const [shareOpen, setShareOpen] = useState(false);
  const [shareQuery, setShareQuery] = useState('');
  const [catalog, setCatalog] = useState<Awaited<ReturnType<typeof api.matchingCatalog>> | null>(null);
  const [confirm, setConfirm] = useState<{ text: string; action: () => Promise<unknown> } | null>(null);
  const [optionsOpen, setOptionsOpen] = useState(false); const [extrasOpen, setExtrasOpen] = useState(false);
  const [closed, setClosed] = useState(false);
  const [focused, setFocused] = useState(false); const [inputHeight, setInputHeight] = useState(44);
  // Where you stopped reading when the chat opened; the New messages line stays put while you read.
  const divider = useRef<number | null>(null);
  const scroller = useRef<ScrollViewInstance>(null);
  const pending = useRef<MessageInput | null>(null);
  // The list shrinks when the keyboard opens; keep the newest message in view.
  useEffect(() => { const sub = Keyboard.addListener('keyboardDidShow', () => scroller.current?.scrollToEnd({ animated: true })); return () => sub.remove(); }, []);
  const generation = useRef(0);
  const clearConversation = useCallback(() => {
    setConversation(null); setPerson(null); setPage(null); setMeals([]); setActivities([]);
    setBibiOpen(false); setTableOpen(false); setPlanning(false);
    setMembersOpen(false); setInviteOpen(false); setShareOpen(false); setConfirm(null);
    setText(''); setAnswer(''); pending.current = null;
  }, []);
  useEffect(() => {
    clearConversation(); setBefore(undefined); setLoading(true); setError(''); setLoadError(''); setClosed(false);
    divider.current = null;
  }, [id, clearConversation]);
  const refresh = useCallback(async () => {
    const current = ++generation.current;
    try {
      const chat = await api.conversation(id);
      const [messages, plans, prompts] = await Promise.all([
        api.messages(id, before), api.mealEvents(id),
        chat.swipe_match_id ? Promise.resolve([]) : api.bibiActivities(id),
      ]);
      if (current !== generation.current) return;
      if (divider.current === null) divider.current = chat.last_read_id ?? 0;
      setConversation(chat); setPage(messages); setMeals(plans); setActivities(prompts); setLoadError('');
      const other = chat.kind === 'direct' ? chat.members.find(m => m.user_id !== state.user?.id) : null;
      if (other) {
        const nextPerson = await api.connectionPerson(other.user_id);
        if (current !== generation.current) return;
        setPerson(nextPerson);
      }
      if (messages.items.length > 0 && !before) {
        // A failed read receipt must not discard a successfully loaded conversation.
        await api.readMessages(id, messages.items[messages.items.length - 1].id).then(refreshChatUnread, () => {});
      }
    } catch (e) {
      if (current !== generation.current) return;
      if (e instanceof ApiError && e.status === 410) { clearConversation(); setClosed(true); }
      else if (e instanceof ApiError && [401, 403, 404, 422].includes(e.status)) clearConversation();
      setLoadError(e instanceof Error ? e.message : 'Conversation unavailable.');
    } finally { if (current === generation.current) setLoading(false); }
  }, [api, id, before, state.user?.id, clearConversation]);
  useFocusEffect(useCallback(() => {
    void refresh();
    const timer = setInterval(() => { if (AppState.currentState === 'active') void refresh(); }, 4000);
    return () => { clearInterval(timer); generation.current++; };
  }, [refresh]));
  async function perform(action: () => Promise<unknown>) {
    setBusy(true); setError('');
    try { await action(); setConfirm(null); await refresh(); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not complete this action.'); }
    finally { setBusy(false); }
  }
  async function sendMessage(kind: 'text' | 'dish' | 'shop' = 'text', reference_id?: number, label?: string) {
    const body = label ?? text.trim();
    if (!pending.current || pending.current.text !== body || pending.current.reference_id !== reference_id) {
      pending.current = { client_key: requestKey(), kind, text: body, reference_id };
    }
    const sending = pending.current;
    await perform(async () => {
      await api.sendMessage(id, sending); pending.current = null; setText(''); setShareOpen(false); setBibiOpen(false);
    });
  }
  const active = activities.find(a => a.status === 'active') ?? activities.find(a => a.status === 'revealed');
  useEffect(() => { setAnswer(''); setSecretDish(undefined); setSecretQuery(''); }, [active?.id]);
  const ownRole = conversation?.members.find(m => m.user_id === state.user?.id)?.role;
  const me = state.user?.id;
  const other = conversation?.kind === 'direct' ? conversation.members.find(m => m.user_id !== me) : undefined;
  const incoming = conversation?.request?.status === 'pending' && !conversation.request.from_me;
  const outgoing = conversation?.request?.status === 'pending' && conversation.request.from_me;
  const sentOne = outgoing && !!page?.items.some(m => m.sender_id === me);
  const subtitle = conversation?.table_id ? `Table chat · disappears in ${closesIn(conversation.expires_at ?? 0)}`
    : conversation?.kind === 'group' ? `${conversation.members.length} people`
    : incoming ? 'Message request' : outgoing ? 'Request sent' : person?.username ? '@' + person.username : person?.follow_state ?? '';
  const back = () => { if (router.canGoBack()) router.back(); else router.replace('/inbox'); };
  const items = page?.items ?? [];
  const bubble = (mine: boolean) => ({ alignSelf: mine ? 'flex-end' as const : 'flex-start' as const, maxWidth: '82%' as const,
    paddingHorizontal: 14, paddingVertical: 9, borderRadius: 18, borderWidth: 2, borderColor: colors.ink,
    backgroundColor: mine ? colors.ink : colors.surface, ...(mine ? { borderBottomRightRadius: 6 } : { borderBottomLeftRadius: 6 }) });

  const Shell = embedded ? View : SafeAreaView;
  return <Shell style={layout.screen} {...(embedded ? {} : { edges: ['top', 'left', 'right', 'bottom'] as const })}>
    <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : 'height'}>
      <View style={{ flex: 1, width: '100%', maxWidth: 760, alignSelf: 'center' }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 12, paddingVertical: 10, borderBottomWidth: 2, borderColor: colors.ink, backgroundColor: colors.background }}>
          {!embedded && <IconButton title="Back" name="arrow-back" onPress={back} />}
          {other ? <ProfileLink userId={other.user_id} name={conversation?.name ?? ''}><BiteAvatar name={conversation?.name ?? ''} path={other.avatar_path} size={42} /></ProfileLink>
            : conversation && <View style={{ width: 42, height: 42, borderRadius: 12, alignItems: 'center', justifyContent: 'center', ...brutal.slab(2, conversation.table_id ? palette.amber : palette.mint) }}>
              <BiteIcon name={conversation.table_id ? 'restaurant-outline' : 'people-outline'} size={20} color={palette.onAccent} /></View>}
          <View style={{ flex: 1, minWidth: 0 }}>
            <Text numberOfLines={1} accessibilityRole="header" style={{ fontFamily: typography.displayBold, fontSize: 19, color: colors.text }}>{conversation?.name ?? (closed ? 'Table chat' : 'Chat')}</Text>
            {!!subtitle && <Text numberOfLines={1} style={{ fontFamily: typography.mono, fontSize: 11, color: conversation?.table_id ? colors.terracotta : colors.secondary }}>{subtitle.toUpperCase()}</Text>}
          </View>
          {conversation && <IconButton title="Chat options" name="ellipsis-horizontal" onPress={() => setOptionsOpen(true)} />}
        </View>

        {loading && !conversation && <View style={{ padding: 16 }}><BiteLoadingState /></View>}
        {closed && <View style={{ padding: 24, gap: 12, alignItems: 'center' }}>
          <Bibi mood="eating" />
          <Text style={{ fontFamily: typography.displayBold, fontSize: 22, color: colors.text, textAlign: 'center' }}>This table chat has closed</Text>
          <Text style={[layout.subtitle, { textAlign: 'center' }]}>Table chats and their messages are deleted two hours after the meal, or when the table is cancelled.</Text>
          <BiteButton title="Back to inbox" variant="primary" onPress={() => router.replace('/inbox')} />
        </View>}
        {!closed && loadError !== '' && <View style={{ padding: 16 }}><BiteError message={loadError} retry={() => { void refresh(); }} /></View>}

        {conversation && <>
          {incoming && <View style={{ margin: 12, padding: 14, gap: 10, borderRadius: 14, ...brutal.slab(3, palette.amber) }}>
            <Text style={{ fontFamily: typography.bodyBold, fontSize: 15, color: palette.onAccent }}>{conversation.name} wants to chat with you.</Text>
            <Text style={{ fontFamily: typography.body, fontSize: 13, color: palette.onAccent }}>They are not your friend yet. Reply or accept to chat; decline deletes the request.</Text>
            <View style={layout.row}>
              <BiteButton title="Accept" variant="primary" disabled={busy} onPress={() => { void perform(() => api.answerMessageRequest(id, 'accept')); }} />
              <BiteButton title="Decline" variant="destructive" disabled={busy} onPress={() => { void perform(async () => { await api.answerMessageRequest(id, 'decline'); toast('Request declined.'); router.replace('/inbox'); }); }} />
            </View>
          </View>}
          {conversation.table_id && !!conversation.expires_at && conversation.expires_at * 1000 - Date.now() < 30 * 60000 &&
            <View style={{ marginHorizontal: 12, marginTop: 10, padding: 10, borderRadius: 10, borderWidth: 2, borderStyle: 'dashed', borderColor: colors.ink }}>
              <Text style={{ fontFamily: typography.monoBold, fontSize: 12, color: colors.terracotta }}>THIS CHAT DISAPPEARS IN {closesIn(conversation.expires_at).toUpperCase()}. SWAP CONTACTS NOW IF YOU WANT TO KEEP TALKING.</Text>
            </View>}
          <ScrollView ref={scroller} style={{ flex: 1 }} contentContainerStyle={{ gap: 6, padding: 14, paddingBottom: 20 }} keyboardShouldPersistTaps="handled"
            onContentSizeChange={() => { if (!before) scroller.current?.scrollToEnd({ animated: false }); }}>
            {page?.next_cursor && <View style={{ alignSelf: 'center' }}><BiteButton title="Earlier messages" onPress={() => setBefore(page.next_cursor ?? undefined)} /></View>}
            {before && <View style={{ alignSelf: 'center' }}><BiteButton title="Latest messages" onPress={() => setBefore(undefined)} /></View>}
            {items.length === 0 && <View style={{ alignItems: 'center', gap: 8, paddingVertical: 24 }}>
              <Bibi small mood="wave" />
              <Text style={[layout.small, { textAlign: 'center' }]}>{outgoing ? 'Say hello. You can send one message until they accept.' : conversation.table_id ? 'Say hi to your table. This chat disappears two hours after the meal.' : 'Your conversation starts here.'}</Text>
            </View>}
            {items.map((m, index) => {
              const mine = m.sender_id === me;
              const prev = items[index - 1];
              const newDay = !prev || dayOf(prev.created_at) !== dayOf(m.created_at);
              const showName = !mine && conversation.kind === 'group' && (newDay || prev?.sender_id !== m.sender_id);
              const firstNew = !mine && divider.current !== null && m.id > divider.current && (!prev || prev.id <= divider.current);
              return <View key={m.id} style={{ gap: 4 }}>
                {firstNew && <View accessibilityRole="text" accessibilityLabel="New messages" style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginVertical: 8 }}>
                  <View style={{ flex: 1, borderTopWidth: 2, borderColor: colors.notification }} />
                  <Text style={{ fontFamily: typography.monoBold, fontSize: 11, color: colors.notification }}>NEW MESSAGES</Text>
                  <View style={{ flex: 1, borderTopWidth: 2, borderColor: colors.notification }} />
                </View>}
                {newDay && <Text style={{ alignSelf: 'center', fontFamily: typography.mono, fontSize: 11, color: colors.secondary, marginVertical: 8 }}>{dayLabel(m.created_at)}</Text>}
                {showName && <Text style={{ fontFamily: typography.bodyBold, fontSize: 12, color: colors.secondary, marginLeft: 6 }}>{m.sender_name}</Text>}
                <View style={bubble(mine)}>
                  {(m.kind === 'dish' || m.kind === 'shop') && <Text style={{ fontFamily: typography.monoBold, fontSize: 10, letterSpacing: 1, color: mine ? colors.paper : colors.secondary }}>SHARED {m.kind === 'dish' ? 'DISH' : 'SHOP'}</Text>}
                  <Text selectable style={{ fontFamily: typography.body, fontSize: 16, lineHeight: 22, color: mine ? colors.paper : colors.text }}>{m.text}</Text>
                  <Text style={{ alignSelf: 'flex-end', fontFamily: typography.mono, fontSize: 10, color: mine ? colors.paper : colors.secondary, opacity: 0.8 }}>
                    {new Date(m.created_at * 1000).toLocaleTimeString('en-GB', { timeZone: 'Asia/Taipei', hour: '2-digit', minute: '2-digit' })}</Text>
                </View>
              </View>;
            })}
            {!dating && meals.map(meal => <View key={meal.id} style={[layout.card, { borderRadius: 8, marginTop: 8 }]}>
              <Text style={{ fontFamily: typography.monoBold, fontSize: 12, letterSpacing: 1.5, color: colors.text }}>MEAL PLAN · {meal.status.toUpperCase()}</Text>
              <Text style={layout.heading}>{meal.status === 'unavailable' ? 'Meal unavailable' : meal.shop_name ?? meal.canteen_name}</Text>
              {meal.scheduled_at && <Text style={layout.small}>{new Date(meal.scheduled_at * 1000).toLocaleString('en-GB', { timeZone: meal.timezone ?? 'Asia/Taipei' })} · {meal.timezone}</Text>}
              {!!meal.note && <Text style={layout.subtitle}>{meal.note}</Text>}
              {meal.attendees.map(a => <Text key={a.user_id} style={layout.small}>{a.display_name}: {a.rsvp}{a.confirmed_at ? ' · attended' : ''}</Text>)}
              {['pending', 'confirmed', 'declined'].includes(meal.status) && attendanceWindow(meal.scheduled_at) === 'upcoming' && meal.attendees.some(a => a.user_id === me) && <View style={layout.row}>
                <BiteButton title="Accept meal" disabled={busy || meal.attendees.some(a => a.user_id === me && a.rsvp === 'accepted')} onPress={() => { void perform(() => api.mealRsvp(id, meal.id, 'accept')); }} />
                <BiteButton title="Decline meal" disabled={busy || meal.attendees.some(a => a.user_id === me && a.rsvp === 'declined')} onPress={() => { void perform(() => api.mealRsvp(id, meal.id, 'decline')); }} />
                <BiteButton title="Suggest another time or place" disabled={busy || meals.some(m => m.previous_id === meal.id)} onPress={() => { setPrevious(meal); setInitialMeal(undefined); setPlanning(true); }} />
              </View>}
              {['pending', 'confirmed'].includes(meal.status) && !meal.attendees.some(a => a.confirmed_at !== null) && (meal.creator_id === me || conversation.owner_id === me) && <BiteButton title="Cancel meal" disabled={busy} onPress={() => { void perform(() => api.mealRsvp(id, meal.id, 'cancel')); }} />}
              {['confirmed', 'completed'].includes(meal.status) && meal.attendees.some(a => a.user_id === me && a.rsvp === 'accepted' && !a.confirmed_at) && <>
                <Text style={layout.small}>{attendanceWindow(meal.scheduled_at) === 'closed'
                  ? 'The 24-hour attendance confirmation window has closed.'
                  : 'Confirm within 24 hours after the scheduled time, only if you actually ate together. This is self-confirmed attendance, not GPS verification. RSVP alone earns no streak credit.'}</Text>
                {attendanceWindow(meal.scheduled_at) !== 'closed' && <>
                  <BiteButton title="I attended this meal" disabled={busy || attendanceWindow(meal.scheduled_at) !== 'open'} onPress={() => { void perform(() => api.mealAttendance(id, meal.id)); }} />
                  <BiteButton title="I attended · request recovery if eligible" disabled={busy || attendanceWindow(meal.scheduled_at) !== 'open'} onPress={() => { void perform(() => api.mealAttendance(id, meal.id, true)); }} />
                </>}
              </>}
              {meal.attendees.some(a => a.user_id === me && a.confirmed_at !== null) && <Text accessibilityLiveRegion="polite" style={layout.small}>Your attendance is confirmed.</Text>}
              {!!meal.credited?.length && <Text style={layout.small}>Meal credit recorded for confirmed attendees only.</Text>}
            </View>)}
          </ScrollView>
          {!dating && <BiteSheet title="Bibi - Bite Buddy" visible={bibiOpen} onClose={() => setBibiOpen(false)}>
            <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ gap: 10 }}>
              {error !== '' && <BiteError message={error} />}
              <Text style={layout.small}>{active ? active.template.text : (conversation.common[0] ? conversation.common[0] + '! ' : '') + 'A little food question to start? Skip whenever you like.'}</Text>
              <View style={layout.row}>{(['ice', 'play', 'meal'] as const).map(category => <BiteButton key={category} title={category === 'ice' ? 'Break the ice' : category === 'play' ? 'Play together' : 'Make a meal happen'} disabled={busy} onPress={() => { void perform(() => api.startBibi(id, category, requestKey())); }} />)}</View>
              <BiteButton title="Secret Menu" disabled={busy} onPress={() => { setSecretDish(undefined); setAnswer(''); void perform(async () => { setCatalog(await api.matchingCatalog()); await api.startBibi(id, 'play', requestKey(), 'secret_menu'); }); }} />
              {active?.status === 'active' && <>
                <Text style={layout.small}>{active.answered_count}/{active.participant_count} answered. Answers stay private until everyone completes. {conversation.kind === 'group' ? 'Take turns picking a place or dish.' : ''}</Text>
                {conversation.kind === 'group' && <Text style={layout.small}>Current turn: {conversation.members.find(m => m.user_id === active.turn_user_id)?.display_name ?? 'Waiting'}</Text>}
                {!active.answered && <>
                  {active.template.id === 'secret_menu' && <>
                    <BiteInput label="Find a dish for your secret pick" value={secretQuery} onChangeText={setSecretQuery} />
                    <View style={layout.row}>{catalog?.dishes.filter(d => d.name.toLowerCase().includes(secretQuery.toLowerCase())).slice(0, 20).map(d => <BiteButton key={d.id} title={d.name} selected={secretDish === d.id} disabled={busy} onPress={() => setSecretDish(d.id)} />)}</View>
                    {catalog?.dishes.length === 0 && <Text style={layout.small}>No dishes are listed yet. Try another Bibi question instead.</Text>}
                  </>}
                  <BiteInput label="Your private answer" value={answer} onChangeText={setAnswer} maxLength={active.template.id === 'secret_menu' ? 240 : 500} />
                  <BiteButton title="Submit private answer" disabled={busy || !answer.trim() || (active.template.id === 'secret_menu' && !secretDish) || (conversation.kind === 'group' && active.turn_user_id !== me)} onPress={() => { void perform(async () => { await api.answerBibi(id, active.id, answer, active.template.id === 'secret_menu' ? secretDish : undefined); setAnswer(''); }); }} /></>}
              </>}
              {active?.answers.map(a => <View key={a.user_id} style={layout.card}>
                <Text style={layout.heading}>{a.display_name}{a.dish_name ? ' picked ' + a.dish_name : ''}</Text>
                <Text style={layout.subtitle}>{a.answer}</Text>
                {a.dish_id && <BiteButton title="Try this together" disabled={busy} onPress={() => {
                  const dish = catalog?.dishes.find(d => d.id === a.dish_id);
                  if (dish) { setInitialMeal({ canteen_id: dish.canteen_id, dish_id: dish.id }); setPrevious(undefined); setBibiOpen(false); setPlanning(true); }
                }} />}
              </View>)}
              <View style={layout.row}>
                <BiteButton title="Skip" disabled={busy} onPress={() => { if (active) { void perform(() => api.cancelBibi(id, active.id)); } setBibiOpen(false); }} />
                <BiteButton title="Another prompt" disabled={busy} onPress={() => { void perform(() => api.startBibi(id, active?.template.category ?? 'ice', requestKey())); }} />
                <BiteButton title="Bibi preferences" onPress={() => { setBibiOpen(false); router.push('/settings'); }} />
              </View>
            </ScrollView>
          </BiteSheet>}

          {error !== '' && <View style={{ paddingHorizontal: 12 }}><BiteError message={error} /></View>}
          {extrasOpen && <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, paddingHorizontal: 12, paddingTop: 10, borderTopWidth: 1, borderColor: colors.border }}>
            <BiteButton title="Share a dish or shop" disabled={busy || incoming || sentOne} onPress={() => { setExtrasOpen(false); setShareOpen(true); void perform(async () => setCatalog(await api.matchingCatalog())); }} />
            {!dating && !conversation.request && <BiteButton title="Invite to a meal" disabled={busy} onPress={() => { setExtrasOpen(false); setPrevious(undefined); setInitialMeal(undefined); setPlanning(true); }} />}
            {!dating && !conversation.request && <BiteButton title="Ask Bibi" onPress={() => { setExtrasOpen(false); setBibiOpen(true); if (!catalog) { void perform(async () => setCatalog(await api.matchingCatalog())); } }} />}
          </View>}
          <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 8, padding: 12, borderTopWidth: 2, borderColor: colors.ink, backgroundColor: colors.background }}>
            <IconButton title={extrasOpen ? 'Hide extras' : 'More: share, meal, Bibi'} name={extrasOpen ? 'close' : 'add'} onPress={() => setExtrasOpen(v => !v)} />
            <View style={{ flex: 1, minHeight: 48, borderRadius: 24, borderWidth: focused ? 3 : 2, borderColor: focused ? colors.primary : colors.ink, backgroundColor: colors.surface, paddingHorizontal: focused ? 15 : 16, justifyContent: 'center' }}>
              <TextInput accessibilityLabel="Message" value={text} onChangeText={setText} multiline maxLength={2000}
                onContentSizeChange={e => setInputHeight(e.nativeEvent.contentSize.height)} editable={!busy && !sentOne} placeholder={sentOne ? 'Waiting for them to accept…' : incoming ? 'Reply to accept…' : 'Message'}
                placeholderTextColor={colors.secondary} onFocus={() => { setExtrasOpen(false); setFocused(true); }} onBlur={() => setFocused(false)}
                onKeyPress={(e) => { const k = e.nativeEvent as unknown as KeyboardEvent; if (Platform.OS !== 'web' || k.key !== 'Enter' || k.shiftKey || k.isComposing) { return; } k.preventDefault(); if (!busy && text.trim() && !sentOne) { void sendMessage(); } }}
                style={[{ height: text ? Math.min(120, Math.max(44, inputHeight)) : 44, paddingVertical: 10, fontFamily: typography.body, fontSize: 16, color: colors.text }, Platform.OS === 'web' ? { outlineStyle: 'none' } as object : null]} />
            </View>
            <Pressable accessibilityRole="button" accessibilityLabel={error ? 'Retry send' : 'Send'} disabled={busy || !text.trim() || sentOne}
              onPress={() => { void sendMessage(); }}
              style={{ width: 48, height: 48, borderRadius: 24, alignItems: 'center', justifyContent: 'center', backgroundColor: colors.primary, opacity: busy || !text.trim() || sentOne ? 0.4 : 1 }}>
              <BiteIcon name="arrow-up" size={22} color={colors.onPrimary} />
            </Pressable>
          </View>
        </>}
      </View>
    </KeyboardAvoidingView>
    <BiteSheet title="Chat options" visible={optionsOpen} onClose={() => setOptionsOpen(false)}>
      {conversation?.kind === 'group' && <BiteButton title="Our table" onPress={() => { setOptionsOpen(false); setTableOpen(true); }} />}
      <BiteButton title={conversation?.kind === 'group' ? 'Members' : 'About this person'} onPress={() => {
        setOptionsOpen(false);
        if (other) { router.push({ pathname: '/person', params: { id: other.user_id } }); return; }
        setMembersOpen(true); if (conversation?.kind === 'group' && (ownRole === 'owner' || ownRole === 'admin')) { void perform(async () => setGroupRequests(await api.managedGroupInvitations(id))); }
      }} />
      {person && <BiteButton title={person.requested ? 'Cancel follow request' : person.follow_state} disabled={busy || person.follow_state === 'Friends' || person.following}
        onPress={() => { void perform(() => person.requested ? api.unfollow(person.user_id) : api.follow(person.user_id)); }} />}
      {person?.friend_status === 'incoming' && <BiteButton title="Accept friend request" disabled={busy} onPress={() => { void perform(() => api.acceptFriend(person.user_id)); }} />}
      <BiteButton title="Bibi preferences" onPress={() => { setOptionsOpen(false); router.push('/settings'); }} />
      {error !== '' && <BiteError message={error} />}
    </BiteSheet>
    <BiteSheet title="Our table" visible={tableOpen && conversation?.kind === 'group'} onClose={() => setTableOpen(false)}>
      {tableOpen && conversation?.kind === 'group' && <OurTable id={id} canEdit={ownRole === 'owner' || ownRole === 'admin'} onPlan={start => { setInitialMeal(start); setPrevious(undefined); setTableOpen(false); setPlanning(true); }} />}
    </BiteSheet>
    <BiteSheet title={previous ? 'Suggest a changed plan' : 'Invite to a meal'} visible={planning} onClose={() => setPlanning(false)}>
      {planning && <MealPlanner conversationId={id} previous={previous} initial={initialMeal} onSaved={() => { setPlanning(false); void refresh(); }} />}
    </BiteSheet>
    <BiteSheet title="Share from Discover" visible={shareOpen} onClose={() => setShareOpen(false)}>
      <BiteInput label="Search dishes or shops" value={shareQuery} onChangeText={setShareQuery} />
      {catalog?.dishes.filter(d => d.name.toLowerCase().includes(shareQuery.toLowerCase())).slice(0, 20).map(d => <BiteButton key={'dish' + d.id} title={'Share dish: ' + d.name} disabled={busy} onPress={() => { void sendMessage('dish', d.id, d.name); }} />)}
      {catalog?.shops.filter(d => d.name.toLowerCase().includes(shareQuery.toLowerCase())).slice(0, 20).map(d => <BiteButton key={'shop' + d.id} title={'Share shop: ' + d.name} disabled={busy} onPress={() => { void sendMessage('shop', d.id, d.name); }} />)}
      {error !== '' && <BiteError message={error} />}
    </BiteSheet>
    <BiteSheet title="People at this table" visible={membersOpen} onClose={() => setMembersOpen(false)}>
      {conversation?.photo_path && <View style={{ width: 120 }}><BitePhoto path={conversation.photo_path} label="Group photo" square /></View>}
      {conversation?.members.map(m => <View key={m.user_id} style={layout.card}>
        <ProfileLink userId={m.user_id} name={m.display_name} onNavigate={() => setMembersOpen(false)} style={layout.row}>
          <BiteAvatar name={m.display_name} path={m.avatar_path} />
          <Text style={[layout.heading, { flex: 1 }]}>{m.display_name} · {m.role}</Text></ProfileLink>
        {m.user_id !== state.user?.id && <>
          {!dating && <BiteButton title="End connection & hide" disabled={busy} onPress={() => setConfirm({ text: 'Both follows, direct chat and future shared meals will close. Your pair streak ends. You will leave all shared groups, transferring ownership when possible. You can later search to request reconnection. Information already read or saved cannot be recalled.', action: async () => { await api.endConnection(m.user_id); setMembersOpen(false); router.replace('/together'); } })} />}
          {conversation.kind === 'group' && (ownRole === 'owner' || ownRole === 'admin') && m.role !== 'owner' && <BiteButton title="Remove from group" disabled={busy} onPress={() => setConfirm({ text: 'Remove this member from the group?', action: () => api.removeGroupMember(id, m.user_id) })} />}
          {conversation.kind === 'group' && ownRole === 'owner' && <>
            <BiteButton title="Transfer ownership" disabled={busy} onPress={() => setConfirm({ text: 'Make this member the group owner?', action: () => api.groupRole(id, m.user_id, 'owner') })} />
            <BiteButton title={m.role === 'admin' ? 'Remove admin role' : 'Make admin'} disabled={busy} onPress={() => { void perform(() => api.groupRole(id, m.user_id, m.role === 'admin' ? 'member' : 'admin')); }} />
          </>}
        </>}
      </View>)}
      {conversation?.kind === 'group' && <>
        {groupRequests.map(r => <View key={r.user_id} style={layout.card}><Text style={layout.small}>{r.display_name} · invitation pending</Text>
          <BiteButton title="Cancel group invitation" disabled={busy} onPress={() => { void perform(async () => { await api.cancelGroupInvitation(id, r.user_id); setGroupRequests(await api.managedGroupInvitations(id)); }); }} /></View>)}
        <BiteButton title="Invite friends to this group" onPress={() => setInviteOpen(true)} />
        <BiteButton title="Leave group" onPress={() => setConfirm({ text: 'Leave this group? If you own it, ownership passes to an admin or the earliest remaining member. Leaving does not hide anyone.', action: async () => { await api.leaveGroup(id); setMembersOpen(false); router.replace('/together'); } })} />
      </>}
      {confirm && <View style={layout.card}><Text style={layout.subtitle}>{confirm.text}</Text>
        <BiteButton title="Confirm" disabled={busy} variant="destructive" onPress={() => { void perform(confirm.action); }} />
        <BiteButton title="Keep things as they are" onPress={() => setConfirm(null)} /></View>}
      {error !== '' && <BiteError message={error} />}
    </BiteSheet>
    <BiteSheet title="Invite a friend" visible={inviteOpen} onClose={() => setInviteOpen(false)}>
      {inviteOpen && <ConnectionsPanel onOpenProfile={() => setInviteOpen(false)} inviteLabel="Invite to group" onInvite={async p => { await api.inviteGroup(id, p.user_id); setInviteOpen(false); }} />}
    </BiteSheet>
  </Shell>;
}
