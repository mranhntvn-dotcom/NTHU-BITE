import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useFocusEffect, useRouter } from 'expo-router';
import { AppState, ScrollView, StyleSheet, Text, View, useWindowDimensions } from 'react-native';
import { Gesture, GestureDetector } from 'react-native-gesture-handler';
import Animated, { useAnimatedStyle, useReducedMotion, useSharedValue, withSpring } from 'react-native-reanimated';
import { scheduleOnRN } from 'react-native-worklets';
import type { Candidate, CandidatePage, Conversation, DiscoverySettings } from '../api/together';
import { ApiError } from '../api/client';
import { requestKey } from '../api/together';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BiteAvatar } from './BiteAvatar';
import { BitePhoto } from './BitePhoto';
import { MatchingSetup } from './MatchingSetup';
import { NotificationBell } from './NotificationBell';
import { colors } from './tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteInput, BiteLoadingState, BiteSheet, PageHeader, layout } from './ui';

function SwipeCard({ person, busy, onDecision }: {
  person: Candidate; busy: boolean; onDecision: (decision: 'like' | 'pass') => void;
}) {
  const { state } = useAuth();
  const { width } = useWindowDimensions();
  const reduced = useReducedMotion() || state.user?.preferences?.reduced_motion;
  const x = useSharedValue(0);
  const locked = useSharedValue(false);
  const threshold = Math.min(width - 32, 480) * 0.25;
  useEffect(() => { locked.set(busy); if (!busy) x.set(0); }, [busy, locked, x]);
  // Feedback and spatial consistency: track the finger on the UI runtime;
  // hand only a committed decision to React, then wait for the server.
  const pan = useMemo(() => Gesture.Pan().enabled(!busy)
    .activeOffsetX([-12, 12]).failOffsetY([-24, 24])
    .onUpdate(event => { if (!locked.get()) x.set(event.translationX); })
    .onEnd(event => {
      if (locked.get()) return;
      const projected = event.translationX + event.velocityX * 0.15;
      if (Math.abs(projected) > threshold) {
        locked.set(true);
        scheduleOnRN(onDecision, projected > 0 ? 'like' : 'pass');
      }
      x.set(reduced ? 0 : withSpring(0, { duration: 400, dampingRatio: 0.8, velocity: event.velocityX }));
    }).onFinalize(() => {
      if (!locked.get()) x.set(reduced ? 0 : withSpring(0, { duration: 400, dampingRatio: 0.8 }));
    }), [busy, locked, onDecision, reduced, threshold, x]);
  const cardStyle = useAnimatedStyle(() => ({ transform: reduced ? [] : [
    { translateX: x.get() }, { rotateZ: `${x.get() / 24}deg` },
  ] }));
  const likeStyle = useAnimatedStyle(() => ({ opacity: Math.min(1, Math.max(0, x.get() / threshold)) }));
  const passStyle = useAnimatedStyle(() => ({ opacity: Math.min(1, Math.max(0, -x.get() / threshold)) }));
  return <View style={{ gap: 16 }}>
    <GestureDetector gesture={pan}><Animated.View style={[styles.person, cardStyle]}>
      {person.photo_path ? <BitePhoto path={person.photo_path} label={`${person.display_name}'s matching photo`} square />
        : <View style={styles.noPhoto}><BiteAvatar name={person.display_name} size={100} /><Text style={layout.small}>No matching photo yet</Text></View>}
      <Animated.Text pointerEvents="none" style={[styles.stamp, { left: 20 }, likeStyle]}>Like</Animated.Text>
      <Animated.Text pointerEvents="none" style={[styles.stamp, { right: 20 }, passStyle]}>Pass</Animated.Text>
      <View style={{ padding: 20, gap: 10 }}>
        <Text accessibilityRole="header" style={styles.name}>{person.display_name}, {person.age}</Text>
        {!!person.bio && <Text style={layout.subtitle}>{person.bio}</Text>}
        {person.common.length > 0 ? person.common.slice(0, 3).map(reason => <Text key={reason} style={styles.reason}>{reason}</Text>)
          : <Text style={layout.small}>A new taste, a new conversation.</Text>}
      </View>
    </Animated.View></GestureDetector>
    <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 24 }}>
      <BiteButton title="Pass" disabled={busy} onPress={() => onDecision('pass')} />
      <BiteButton title={busy ? 'Saving decision…' : 'Like'} variant="primary" disabled={busy} onPress={() => onDecision('like')} />
    </View>
    <Text style={[layout.small, { textAlign: 'center' }]}>Swipe or use the buttons. A chat opens only when you both Like.</Text>
  </View>;
}

function DiscoveryPreferences({ value, onSaved }: { value: DiscoverySettings; onSaved: () => void }) {
  const { api } = useAuth();
  const [slots, setSlots] = useState(value.meal_slots);
  const [intent, setIntent] = useState(value.intent);
  const [minimum, setMinimum] = useState(value.budget ? String(value.budget[0]) : '');
  const [maximum, setMaximum] = useState(value.budget ? String(value.budget[1]) : '');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function save(enabled: boolean) {
    if ((minimum || maximum) && (!/^\d+$/.test(minimum) || !/^\d+$/.test(maximum) || Number(minimum) > Number(maximum))) {
      setError('Enter both budget limits in TWD, with the minimum no greater than the maximum.'); return;
    }
    setBusy(true); setError('');
    try {
      await api.saveDiscovery({ enabled, meal_slots: slots, intent,
        budget: minimum && maximum ? [Number(minimum), Number(maximum)] : null });
      onSaved();
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not update discovery.'); }
    finally { setBusy(false); }
  }
  return <View style={layout.section}>
    <Text style={layout.heading}>Dating, with a meal to look forward to.</Text>
    <Text style={layout.subtitle}>Enabling discovery shares your matching photo, name, age, bio and food favorites with eligible signed-in people, including before you match. Your Social privacy stays separate.</Text>
    <Text style={layout.heading}>What are you looking for?</Text>
    <View style={layout.row}>{(['open', 'long_term', 'casual'] as const).map(option => <BiteButton key={option}
      title={option === 'open' ? 'Open to possibilities' : option === 'long_term' ? 'A relationship' : 'Casual dating'}
      selected={intent === option} disabled={busy} onPress={() => setIntent(option)} />)}</View>
    <Text style={layout.heading}>Usual meal budget (TWD, optional)</Text>
    <BiteInput label="Minimum per meal" keyboardType="number-pad" value={minimum} onChangeText={setMinimum} maxLength={5} editable={!busy} />
    <BiteInput label="Maximum per meal" keyboardType="number-pad" value={maximum} onChangeText={setMaximum} maxLength={5} editable={!busy} />
    <Text style={layout.heading}>When could you share a meal?</Text>
    <Text style={layout.small}>Optional weekly availability in Taiwan time. These preferences stay private and help order your suggestions.</Text>
    {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((day, index) => <View key={day} style={layout.row}>
      <Text style={[layout.small, { width: 34 }]}>{day}</Text>
      {['Breakfast', 'Lunch', 'Dinner'].map((meal, shift) => {
        const slot = index * 3 + shift;
        return <BiteButton key={meal} title={`${day} ${meal}`} selected={slots.includes(slot)} disabled={busy}
          onPress={() => setSlots(previous => previous.includes(slot) ? previous.filter(v => v !== slot) : [...previous, slot])} />;
      })}
    </View>)}
    {error !== '' && <BiteError message={error} />}
    <BiteButton title={busy ? 'Saving…' : value.enabled ? 'Save discovery preferences' : 'Agree and enable dating discovery'}
      variant="primary" disabled={busy} onPress={() => { void save(true); }} />
    {value.enabled && <BiteButton title="Pause discovery" disabled={busy} onPress={() => { void save(false); }} />}
    <Text style={layout.small}>Pause hides your card from new people. Your current matches and chats remain available. Budget and intent are preferences, not promises.</Text>
  </View>;
}

export function SwipeTogether() {
  const { api, state } = useAuth();
  const router = useRouter();
  const [tab, setTab] = useState<'browse' | 'matches' | 'messages'>('browse');
  const [setup, setSetup] = useState(false);
  const [settings, setSettings] = useState(false);
  const [deck, setDeck] = useState<CandidatePage | null>(null);
  const [chats, setChats] = useState<Conversation[]>([]);
  const [matchCursor, setMatchCursor] = useState<string | null>(null);
  const [matched, setMatched] = useState<Conversation | null>(null);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [matchError, setMatchError] = useState('');
  const [momentError, setMomentError] = useState('');
  const pending = useRef<{ target: string; decision: 'like' | 'pass'; key: string } | null>(null);
  const working = useRef(false);
  const generation = useRef(0);
  const matchPages = useRef(1);
  const matchGeneration = useRef(0);
  const discovery = useResource(useCallback(() => api.discovery(), [api]));
  const refreshMatches = useCallback(async () => {
    const current = ++matchGeneration.current;
    try {
      const all: Conversation[] = [];
      let cursor: string | undefined;
      for (let index = 0; index < matchPages.current; index += 1) {
        const page = await api.matches(cursor);
        all.push(...page.items);
        cursor = page.next_cursor ?? undefined;
        if (!cursor) break;
      }
      if (current === matchGeneration.current) {
        setChats(all); setMatchCursor(cursor ?? null); setMatchError('');
      }
    }
    catch (e) { setMatchError(e instanceof Error ? e.message : 'Could not load matches.'); }
  }, [api]);
  useFocusEffect(useCallback(() => {
    void refreshMatches();
    const timer = setInterval(() => { if (AppState.currentState === 'active') void refreshMatches(); }, 5000);
    return () => clearInterval(timer);
  }, [refreshMatches]));
  const loadDeck = useCallback(async (cursor?: string) => {
    const current = ++generation.current;
    setLoading(true); setError('');
    try { const page = await api.candidates(cursor); if (current === generation.current) setDeck(page); }
    catch (e) { if (current === generation.current) setError(e instanceof Error ? e.message : 'Could not load profiles.'); }
    finally { if (current === generation.current) setLoading(false); }
  }, [api]);
  useEffect(() => {
    if (discovery.data?.enabled) void loadDeck();
    else { generation.current += 1; setDeck(null); setLoading(false); }
  }, [discovery.data, loadDeck]);
  const person = deck?.items[0];
  const decide = useCallback(async (decision: 'like' | 'pass') => {
    if (!person || working.current) return;
    const prior = pending.current;
    if (prior && prior.target === person.user_id && prior.decision !== decision) {
      setError('Retry your previous decision before choosing a different action.'); return;
    }
    const request = prior?.target === person.user_id ? prior : { target: person.user_id, decision, key: requestKey() };
    pending.current = request; working.current = true; setBusy(true); setError('');
    try {
      const result = await api.swipe(request.target, request.decision, request.key);
      pending.current = null;
      setDeck(previous => previous ? { ...previous, items: previous.items.filter(item => item.user_id !== request.target) } : null);
      if (result.conversation_id) {
        // Remove the successful card before secondary loads, so a transient
        // conversation fetch failure cannot turn a committed Like into a Pass.
        await refreshMatches();
        try {
          if (state.user?.preferences?.celebrate_matches === false) setTab('matches');
          else { setMomentError(''); setMatched(await api.conversation(result.conversation_id)); }
        }
        catch { setTab('matches'); }
      }
    } catch (e) {
      if (e instanceof ApiError && e.status === 404) {
        pending.current = null;
        setDeck(previous => previous ? { ...previous, items: previous.items.filter(item => item.user_id !== request.target) } : null);
      }
      setError(e instanceof Error ? e.message : 'Could not save your decision. Retry the same button.');
    }
    finally { working.current = false; setBusy(false); }
  }, [api, person, refreshMatches, state.user?.preferences?.celebrate_matches]);
  useEffect(() => {
    if (deck && deck.items.length === 0 && deck.next_cursor && !loading && !busy && !error) void loadDeck(deck.next_cursor);
  }, [busy, deck, error, loadDeck, loading]);
  function open(chat: Conversation) { router.push({ pathname: '/chat', params: { id: chat.id } }); }
  async function finishIntroduction(openChat: boolean) {
    if (!matched || busy) return;
    const chat = matched;
    setBusy(true); setMomentError('');
    try { await api.seenMatchMoment(chat.id); setMatched(null); if (openChat) open(chat); }
    catch (e) { setMomentError(e instanceof Error ? e.message : 'Could not open the conversation. Try again.'); }
    finally { setBusy(false); }
  }
  return <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={styles.content}>
    <PageHeader title="Together" subtitle="Someone worth sharing your table with." action={<NotificationBell />} />
    <View style={layout.row}>{(['browse', 'matches', 'messages'] as const).map(view => <BiteButton key={view}
      title={view === 'browse' ? 'Browse' : view === 'matches' ? 'Matches' : 'Messages'} selected={view === tab} onPress={() => setTab(view)} />)}</View>
    {tab === 'browse' && <>
      <View style={layout.row}><BiteButton title="Edit dating profile" disabled={busy} onPress={() => setSetup(true)} />
        <BiteButton title="Discovery settings" disabled={busy || !discovery.data} onPress={() => setSettings(true)} /></View>
      {discovery.loading && <BiteLoadingState />}
      {discovery.error && <BiteError message={discovery.error} retry={discovery.reload} />}
      {discovery.data && !discovery.data.enabled && <BiteEmptyState title="Your next dinner starts here"
        message="Create your dating profile, then choose to appear in discovery. Like each other, say hello and plan a meal." />}
      {loading && !person && <BiteLoadingState />}
      {error !== '' && <BiteError message={error} retry={() => { if (pending.current) void decide(pending.current.decision); else void loadDeck(); }} />}
      {error !== '' && <BiteButton title="Refresh profiles" disabled={busy || loading} onPress={() => { pending.current = null; void loadDeck(); }} />}
      {discovery.data?.enabled && person && <SwipeCard key={person.user_id} person={person} busy={busy || loading} onDecision={decision => { void decide(decision); }} />}
      {discovery.data?.enabled && !loading && deck && !person && !deck.next_cursor && <>
        <BiteEmptyState title="You've seen everyone for now" message="Check back for new people, or update your age range and food preferences." />
        <BiteButton title="Refresh profiles" onPress={() => { void loadDeck(); }} />
      </>}
    </>}
    {tab !== 'browse' && <View style={layout.section}>
      <Text style={styles.name}>{tab === 'matches' ? 'A mutual hello.' : 'Good conversations, good company.'}</Text>
      {matchError !== '' && <BiteError message={matchError} retry={() => { void refreshMatches(); }} />}
      {chats.length === 0 && <BiteEmptyState title="A little room for someone new" message="When you both Like, your match and conversation appear here." />}
      {chats.map(chat => <View key={chat.id} style={layout.card}>
        <View style={layout.row}><BiteAvatar name={chat.name} path={chat.members.find(m => m.user_id !== state.user?.id)?.avatar_path} />
          <Text style={[layout.heading, { flex: 1 }]}>{chat.name}</Text>
          {chat.unread > 0 && <Text accessibilityLabel={`${chat.unread} unread messages`} style={styles.reason}>{chat.unread} new</Text>}</View>
        <Text style={layout.small}>{chat.common[0] ?? 'You both chose to meet.'}</Text>
        <BiteButton title={tab === 'matches' ? `Say hello to ${chat.name}` : `Open chat with ${chat.name}`} onPress={() => open(chat)} />
      </View>)}
      {matchCursor && <BiteButton title="More matches" onPress={() => { matchPages.current += 1; void refreshMatches(); }} />}
    </View>}
    <BiteSheet title="Your dating profile" visible={setup} onClose={() => setSetup(false)}>
      {setup && <MatchingSetup onSaved={() => { setSetup(false); discovery.reload(); setSettings(true); }} />}
    </BiteSheet>
    <BiteSheet title="Dating discovery" visible={settings} onClose={() => setSettings(false)}>
      {settings && discovery.data && <DiscoveryPreferences value={discovery.data} onSaved={() => { setSettings(false); discovery.reload(); }} />}
    </BiteSheet>
    <BiteSheet title="It's a match" visible={matched !== null} onClose={() => { void finishIntroduction(false); }}>
      {matched && <View style={layout.section}>
        <Text style={styles.name}>A table for two?</Text><Text style={layout.subtitle}>You and {matched.name} both liked each other. Say hello, then pick a place and a time to eat together.</Text>
        {momentError !== '' && <BiteError message={momentError} />}
        <BiteButton title="Say hello and plan a meal" disabled={busy} variant="primary" onPress={() => { void finishIntroduction(true); }} />
        <BiteButton title="Keep browsing" disabled={busy} onPress={() => { void finishIntroduction(false); }} />
      </View>}
    </BiteSheet>
  </ScrollView>;
}

const styles = StyleSheet.create({
  content: { width: '100%', maxWidth: 560, alignSelf: 'center', padding: 16, paddingBottom: 36, gap: 20 },
  person: { borderWidth: 1, borderColor: colors.border, borderRadius: 20, overflow: 'hidden', backgroundColor: colors.surface },
  noPhoto: { aspectRatio: 1, backgroundColor: colors.neutral, alignItems: 'center', justifyContent: 'center', gap: 20 },
  name: { fontSize: 28, lineHeight: 34, fontWeight: '700', letterSpacing: -0.8, color: colors.text },
  reason: { fontSize: 13, lineHeight: 20, color: colors.brandPurple, fontWeight: '600' },
  stamp: { position: 'absolute', top: 24, color: colors.surface, backgroundColor: colors.primary,
    borderRadius: 8, padding: 12, fontWeight: '700', fontSize: 28 },
});
