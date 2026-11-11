import { useCallback, useEffect, useRef, useState } from 'react';
import { useFocusEffect, useLocalSearchParams, useRouter } from 'expo-router';
import { AppState, KeyboardAvoidingView, Platform, ScrollView, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import type { BibiActivity, Conversation, MealEvent, MessageInput, MessagePage } from '../src/api/together';
import { requestKey } from '../src/api/together';
import type { Person } from '../src/api/types';
import { ApiError } from '../src/api/client';
import { useAuth } from '../src/auth/AuthProvider';
import { Bibi } from '../src/components/Bibi';
import { BiteAvatar } from '../src/components/BiteAvatar';
import { ProfileLink } from '../src/components/ProfileLink';
import { BitePhoto } from '../src/components/BitePhoto';
import { ConnectionsPanel } from '../src/components/ConnectionsPanel';
import { MatchMoment } from '../src/components/MatchMoment';
import { OurTable } from '../src/components/OurTable';
import type { MealStartingPoint } from '../src/components/OurTable';
import { MealPlanner } from '../src/components/MealPlanner';
import { colors } from '../src/components/tokens';
import { attendanceWindow } from '../src/mealTime';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, BiteSheet, PageHeader, layout } from '../src/components/ui';

export default function ChatScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { api, state } = useAuth();
  const router = useRouter();
  const [conversation, setConversation] = useState<Conversation | null>(null);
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
  const suggestions = !dating && (state.user?.preferences?.bibi_suggestions ?? true);
  const [moment, setMoment] = useState(false);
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
  const pending = useRef<MessageInput | null>(null);
  const generation = useRef(0);
  const clearConversation = useCallback(() => {
    setConversation(null); setPerson(null); setPage(null); setMeals([]); setActivities([]);
    setMoment(false); setBibiOpen(false); setTableOpen(false); setPlanning(false);
    setMembersOpen(false); setInviteOpen(false); setShareOpen(false); setConfirm(null);
    setText(''); setAnswer(''); pending.current = null;
  }, []);
  useEffect(() => {
    clearConversation(); setBefore(undefined); setLoading(true); setError(''); setLoadError('');
  }, [id, clearConversation]);
  const refresh = useCallback(async () => {
    const current = ++generation.current;
    try {
      const chat = await api.conversation(id);
      const [messages, plans, prompts, introduction] = await Promise.all([
        api.messages(id, before), api.mealEvents(id),
        chat.swipe_match_id ? Promise.resolve([]) : api.bibiActivities(id), api.matchMoment(id),
      ]);
      if (current !== generation.current) return;
      setConversation(chat); setPage(messages); setMeals(plans); setActivities(prompts); setMoment(introduction.show); setLoadError('');
      const other = chat.kind === 'direct' ? chat.members.find(m => m.user_id !== state.user?.id) : null;
      if (other) {
        const nextPerson = await api.connectionPerson(other.user_id);
        if (current !== generation.current) return;
        setPerson(nextPerson);
      }
      if (messages.items.length > 0 && !before) {
        // A failed read receipt must not discard a successfully loaded conversation.
        await api.readMessages(id, messages.items[messages.items.length - 1].id).catch(() => {});
      }
    } catch (e) {
      if (current !== generation.current) return;
      if (e instanceof ApiError && [401, 403, 404, 422].includes(e.status)) clearConversation();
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
  return <SafeAreaView style={layout.screen} edges={['top', 'left', 'right', 'bottom']}>
    <KeyboardAvoidingView style={{ flex: 1 }} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <View style={{ flex: 1, width: '100%', maxWidth: 760, alignSelf: 'center', padding: 16, gap: 12 }}>
        <View style={[layout.row, { flexWrap: 'nowrap' }]}>
          {conversation?.kind === 'direct' && conversation.members.some(m => m.user_id !== state.user?.id) &&
            <ProfileLink userId={conversation.members.find(m => m.user_id !== state.user?.id)!.user_id} name={conversation.name}>
              <BiteAvatar name={conversation.name} path={conversation.members.find(m => m.user_id !== state.user?.id)?.avatar_path} />
            </ProfileLink>}
          <View style={{ flex: 1 }}><PageHeader title={conversation?.name ?? 'Chat'} subtitle={conversation?.kind === 'group' ? 'Your shared table' : 'A little conversation, a good meal'}
            action={<BiteButton title="Back" onPress={() => { if (router.canGoBack()) router.back(); else router.replace('/together'); }} />} /></View>
        </View>
        {loading && <BiteLoadingState />}
        {loadError !== '' && <BiteError message={loadError} retry={() => { void refresh(); }} />}
        {conversation && <>
          <View style={layout.row}>
            {conversation.kind === 'group' && <BiteButton title="Our table" onPress={() => setTableOpen(true)} />}
            <BiteButton title={dating ? "Plan a meal date" : "Invite to a meal"} variant="primary" disabled={busy} onPress={() => { setPrevious(undefined); setInitialMeal(undefined); setPlanning(true); }} />
            <BiteButton title="Members" onPress={() => { setMembersOpen(true); if (conversation.kind === 'group' && (ownRole === 'owner' || ownRole === 'admin')) { void perform(async () => setGroupRequests(await api.managedGroupInvitations(id))); } }} />
            {person && <BiteButton title={person.requested ? 'Cancel follow request' : person.follow_state} disabled={busy || person.follow_state === 'Friends' || person.following}
              onPress={() => { void perform(() => person.requested ? api.unfollow(person.user_id) : api.follow(person.user_id)); }} />}
            {person?.friend_status === 'incoming' && <BiteButton title="Accept follow request" disabled={busy} onPress={() => { void perform(() => api.acceptFriend(person.user_id)); }} />}
          </View>
          <ScrollView style={{ flex: 1 }} contentContainerStyle={{ gap: 14, paddingBottom: 16 }} keyboardShouldPersistTaps="handled">
            {conversation.matching_card && <View style={[layout.card, { backgroundColor: '#F2F8F1' }]}>
              <Text style={layout.heading}>{conversation.matching_card.display_name}, {conversation.matching_card.age}</Text>
              {conversation.matching_card.photo_path && <View style={{ width: 120 }}><BitePhoto path={conversation.matching_card.photo_path} label="Their chosen matching photo" square /></View>}
              <Text style={layout.subtitle}>{conversation.matching_card.bio}</Text>
              {!dating && <Text style={layout.small}>Bibi: {conversation.common[0] ?? "A new table and a new food story. Say hello whenever you feel ready."}</Text>}
              {conversation.common.map(c => <Text key={c} style={layout.small}>{c}</Text>)}
              <Text style={layout.small}>A match opens this chat. Social privacy stays separate. Two approved follows make you friends.</Text>
            </View>}
            {page?.next_cursor && <BiteButton title="Earlier messages" onPress={() => setBefore(page.next_cursor ?? undefined)} />}
            {before && <BiteButton title="Latest messages" onPress={() => setBefore(undefined)} />}
            {page?.items.length === 0 && <Text style={layout.small}>{suggestions ? 'Say hello, or let Bibi offer a gentle first question.' : 'Your conversation starts here.'}</Text>}
            {page?.items.map(m => <View key={m.id} style={[layout.card, { alignSelf: m.sender_id === state.user?.id ? 'flex-end' : 'flex-start', maxWidth: '94%', backgroundColor: m.sender_id === state.user?.id ? '#F3EEFA' : colors.surface }]}>
              <Text style={layout.small}>{m.sender_name} · {new Date(m.created_at * 1000).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</Text>
              <Text selectable style={{ fontSize: 16, lineHeight: 23, color: colors.text }}>{m.text}</Text>
              {(m.kind === 'dish' || m.kind === 'shop') && <Text style={layout.small}>Shared from Discover · {m.kind === 'dish' ? 'Dish' : 'Shop'}</Text>}
            </View>)}
            {meals.map(meal => <View key={meal.id} style={layout.card}>
              <Text style={layout.heading}>{meal.status === 'unavailable' ? 'Meal unavailable' : (meal.shop_name ?? meal.canteen_name) + ' · ' + meal.status}</Text>
              {meal.scheduled_at && <Text style={layout.small}>{new Date(meal.scheduled_at * 1000).toLocaleString('en-GB', { timeZone: meal.timezone ?? 'Asia/Taipei' })} · {meal.timezone}</Text>}
              <Text style={layout.subtitle}>{meal.note}</Text>
              {meal.attendees.map(a => <Text key={a.user_id} style={layout.small}>{a.display_name}: {a.rsvp}{a.confirmed_at ? ' · attended' : ''}</Text>)}
              {['pending', 'confirmed', 'declined'].includes(meal.status) && attendanceWindow(meal.scheduled_at) === 'upcoming' && meal.attendees.some(a => a.user_id === state.user?.id) && <View style={layout.row}>
                <BiteButton title="Accept meal" disabled={busy || meal.attendees.some(a => a.user_id === state.user?.id && a.rsvp === 'accepted')} onPress={() => { void perform(() => api.mealRsvp(id, meal.id, 'accept')); }} />
                <BiteButton title="Decline meal" disabled={busy || meal.attendees.some(a => a.user_id === state.user?.id && a.rsvp === 'declined')} onPress={() => { void perform(() => api.mealRsvp(id, meal.id, 'decline')); }} />
                <BiteButton title="Suggest another time or place" disabled={busy || meals.some(m => m.previous_id === meal.id)} onPress={() => { setPrevious(meal); setInitialMeal(undefined); setPlanning(true); }} />
              </View>}
              {['pending', 'confirmed'].includes(meal.status) && !meal.attendees.some(a => a.confirmed_at !== null) && (meal.creator_id === state.user?.id || conversation.owner_id === state.user?.id) && <BiteButton title="Cancel meal" disabled={busy} onPress={() => { void perform(() => api.mealRsvp(id, meal.id, 'cancel')); }} />}
              {['confirmed', 'completed'].includes(meal.status) && meal.attendees.some(a => a.user_id === state.user?.id && a.rsvp === 'accepted' && !a.confirmed_at) && <>
                <Text style={layout.small}>{attendanceWindow(meal.scheduled_at) === 'closed'
                  ? 'The 24-hour attendance confirmation window has closed.'
                  : 'Confirm within 24 hours after the scheduled time, only if you actually ate together. This is self-confirmed attendance, not GPS verification. RSVP alone earns no streak credit.'}</Text>
                {attendanceWindow(meal.scheduled_at) !== 'closed' && <>
                  <BiteButton title="I attended this meal" disabled={busy || attendanceWindow(meal.scheduled_at) !== 'open'} onPress={() => { void perform(() => api.mealAttendance(id, meal.id)); }} />
                  {!dating && <BiteButton title="I attended · request recovery if eligible" disabled={busy || attendanceWindow(meal.scheduled_at) !== 'open'} onPress={() => { void perform(() => api.mealAttendance(id, meal.id, true)); }} />}
                </>}
              </>}
              {meal.attendees.some(a => a.user_id === state.user?.id && a.confirmed_at !== null) && <Text accessibilityLiveRegion="polite" style={layout.small}>Your attendance is confirmed.</Text>}
              {!!meal.credited?.length && <Text style={layout.small}>Meal credit recorded for confirmed attendees only.</Text>}
            </View>)}
          </ScrollView>
          {!dating && <>
          <View style={layout.row}><Bibi small mood={busy ? 'thinking' : active?.status === 'revealed' ? 'happy' : meals.some(m => m.status === 'completed') ? 'eating' : 'curious'} />
            <BiteButton title={bibiOpen ? 'Close Bibi' : 'Call Bibi'} onPress={() => { setBibiOpen(v => !v); if (!catalog) { void perform(async () => setCatalog(await api.matchingCatalog())); } }} />
            <BiteButton title="Bibi preferences" onPress={() => router.push('/settings')} />
          </View>
          <BiteSheet title="Bibi - Bite Buddy" visible={bibiOpen} onClose={() => setBibiOpen(false)}>
            <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ gap: 10 }}>
              {error !== '' && <BiteError message={error} />}
              <Text style={layout.heading}>Bibi · Bite Buddy</Text>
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
                  <BiteButton title="Submit private answer" disabled={busy || !answer.trim() || (active.template.id === 'secret_menu' && !secretDish) || (conversation.kind === 'group' && active.turn_user_id !== state.user?.id)} onPress={() => { void perform(async () => { await api.answerBibi(id, active.id, answer, active.template.id === 'secret_menu' ? secretDish : undefined); setAnswer(''); }); }} /></>}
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
                <BiteButton title="Close" onPress={() => setBibiOpen(false)} />
              </View>
            </ScrollView>
          </BiteSheet>
          </>}
          {error !== '' && <BiteError message={error} />}
          <BiteInput label="Message" style={{ maxHeight: 128 }} onFocus={() => setBibiOpen(false)} value={text} onChangeText={value => { setText(value); setBibiOpen(false); }} multiline maxLength={2000} editable={!busy} />
          <View style={layout.row}><BiteButton title={busy ? 'Sending...' : error && pending.current ? 'Retry send' : 'Send'} variant="primary" disabled={busy || !text.trim()} onPress={() => { void sendMessage(); }} />
            <BiteButton title="Share dish or shop" disabled={busy} onPress={() => { setShareOpen(true); void perform(async () => setCatalog(await api.matchingCatalog())); }} /></View>
        </>}
      </View>
    </KeyboardAvoidingView>
    {conversation && <MatchMoment conversation={conversation} visible={moment} busy={busy} error={error} onClose={() => { if (!busy) { void perform(async () => { await api.seenMatchMoment(id); setMoment(false); }); } }} />}
    <BiteSheet title="Our table" visible={tableOpen && conversation?.kind === 'group'} onClose={() => setTableOpen(false)}>
      {tableOpen && conversation?.kind === 'group' && <OurTable id={id} canEdit={ownRole === 'owner' || ownRole === 'admin'} onPlan={start => { setInitialMeal(start); setPrevious(undefined); setTableOpen(false); setPlanning(true); }} />}
    </BiteSheet>
    <BiteSheet title={previous ? 'Suggest a changed plan' : dating ? 'Plan a meal date' : 'Invite to a meal'} visible={planning} onClose={() => setPlanning(false)}>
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
          {dating && <>
            <BiteButton title="Unmatch" disabled={busy} variant="destructive" onPress={() => setConfirm({ text: 'Unmatch? This closes your dating chat and cancels upcoming meal dates. You will no longer appear in each other’s dating discovery. Your Social follows stay as they are.', action: async () => { await api.unmatch(conversation.swipe_match_id!); clearConversation(); router.replace('/together'); } })} />
            <BiteButton title="Block this person" disabled={busy} onPress={() => setConfirm({ text: 'Block this person across matching and Social? Existing block rules will close connections and shared access.', action: async () => { await api.block(m.user_id); clearConversation(); router.replace('/together'); } })} />
          </>}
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
  </SafeAreaView>;
}
