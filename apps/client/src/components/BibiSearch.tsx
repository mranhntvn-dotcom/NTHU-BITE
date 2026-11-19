import { useEffect, useRef, useState } from 'react';
import { AccessibilityInfo, Pressable, ScrollView, Text, TextInput, View, useWindowDimensions, type TextInputInstance } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import type { BibiSearchResult } from '../api/bibi';
import type { Dish } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { TutorialTarget, useTutorial } from '../tutorial/TutorialProvider';
import { MotionView } from '../motion/MotionView';
import { Bibi } from './Bibi';
import { BiteIcon } from './BiteIcon';
import { DishArt } from './DishArt';
import { DishSheet } from './DishCard';
import { brutal, colors, palette, typography } from './tokens';
import { BiteError, IconButton, Reveal } from './ui';

const MAX_PROMPT = 1000;
const DESKTOP_IDEAS = ['Noodles under 100', 'Something vegetarian', 'Comfort food', 'Surprise me'];
const MOBILE_IDEAS = ['Noodles under 100', 'Something vegetarian', 'Surprise me'];
const plain = (name: string) => name.replace(/^\[DEMO\]\s*/, '');
/** Bibi "thinks" at least this long so an instant local answer still feels considered. */
const THINK_MS = 750;
const wait = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

/** Typing dots; a static ellipsis when the user prefers reduced motion. */
function Thinking() {
  const [dots, setDots] = useState(1);
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    const later = setTimeout(() => setSlow(true), 4000);
    return () => clearTimeout(later);
  }, []);
  useEffect(() => {
    let timer: ReturnType<typeof setInterval> | undefined;
    void AccessibilityInfo.isReduceMotionEnabled().then(reduced => {
      if (!reduced) timer = setInterval(() => setDots(value => value % 3 + 1), 320);
      else setDots(3);
    });
    return () => clearInterval(timer);
  }, []);
  return <View style={{ gap: 4 }}>
    <Text accessibilityLabel="Bibi is checking the menu" style={{ fontFamily: typography.mono, color: colors.secondary }}>
      Bibi is checking the menu{'.'.repeat(dots)}<Text style={{ opacity: 0 }}>{'.'.repeat(3 - dots)}</Text></Text>
    {slow && <Text accessibilityLiveRegion="polite" style={{ fontFamily: typography.mono, fontSize: 12, color: colors.secondary }}>Bibi is reading your story…</Text>}
  </View>;
}

/** What Bibi understood, said back in plain words so the user can trust the filter. */
function understood(result: BibiSearchResult) {
  const i = result.intent;
  return [i.diet !== 'any' && i.diet, i.tag, i.query && `“${i.query}”`,
    i.min_price_twd != null ? (i.max_price_twd != null ? `NT$ ${i.min_price_twd}–${i.max_price_twd}` : `from NT$ ${i.min_price_twd}`)
      : i.max_price_twd != null && `up to NT$ ${i.max_price_twd}`,
    i.min_protein_g != null && `${i.min_protein_g} g+ protein`,
    i.order === 'random' ? 'random pick' : i.order === 'best_match' ? 'best match' : 'cheapest first'].filter(Boolean) as string[];
}

const UNSUPPORTED_WORDS: Record<string, string> = { allergens: 'allergens', spice: 'spice level', texture: 'texture',
  nutrition: 'calories or nutrition', location: 'location or opening hours', unrecognized: 'some other parts' };

function reply(result: BibiSearchResult) {
  const unsupported = result.intent.unsupported_constraints;
  const found = result.total === 1 ? 'Found one that fits.' : `Found ${result.total} that fit. Here are the best ${Math.min(result.total, result.dishes.length)}.`;
  if (unsupported.length && result.total > 0) {
    const words = [...new Set(unsupported.map(item => UNSUPPORTED_WORDS[item] ?? 'some other parts'))];
    const list = words.length > 1 ? `${words.slice(0, -1).join(', ')} and ${words[words.length - 1]}` : words[0];
    return `${found} I couldn’t check ${list}, so ask the stall about that.`;
  }
  if (unsupported.includes('allergens')) return 'I can’t check allergens from the menu. Please ask the stall directly.';
  if (unsupported.length) return 'I can’t check that from the menu yet. Try a dish, a diet, rice/noodles/soup or a budget.';
  if (result.total === 0) return result.intent.query ? `Nothing called “${result.intent.query}” on the menu right now.` : 'No dish fits all of that. Loosen one thing and ask again?';
  return found;
}

/** One receipt line per dish; tapping opens the same receipt box as the menu. */
function DishLine({ dish, onOpen }: { dish: Dish; onOpen: () => void }) {
  return <Pressable accessibilityRole="button" accessibilityLabel={`${plain(dish.name)}, NT$ ${dish.price_twd}, ${plain(dish.canteen.name)}. Open details`}
    onPress={onOpen} style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10,
      paddingHorizontal: 8, borderRadius: 10, backgroundColor: pressed ? colors.neutral : 'transparent' })}>
    <DishArt dish={dish} size={48} />
    <View style={{ flex: 1, minWidth: 0 }}>
      <Text numberOfLines={1} style={{ fontFamily: typography.bodyBold, fontSize: 15, color: colors.text }}>{plain(dish.name)}</Text>
      <Text numberOfLines={1} style={{ fontFamily: typography.mono, fontSize: 12, color: colors.secondary }}>
        {plain(dish.canteen.name)}{dish.kcal != null ? ` · ${dish.kcal} kcal` : ''}</Text>
    </View>
    <Text style={{ fontFamily: typography.monoBold, fontSize: 15, color: colors.text }}>NT$ {dish.price_twd}</Text>
    <BiteIcon name="chevron-forward" size={18} color={colors.secondary} />
  </Pressable>;
}

export function BibiSearch() {
  const { api } = useAuth();
  const { complete, target } = useTutorial();
  const params = useLocalSearchParams<{ focusSearch?: string }>();
  const field = useRef<TextInputInstance>(null);
  useEffect(() => { if (params.focusSearch) field.current?.focus(); }, [params.focusSearch]);
  const [prompt, setPrompt] = useState('');
  const [asked, setAsked] = useState('');
  const [result, setResult] = useState<BibiSearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [open, setOpen] = useState<Dish | null>(null);
  const [collapsed, setCollapsed] = useState(false);
  const current = useRef<AbortController | null>(null);
  useEffect(() => () => current.current?.abort(), []);

  async function search(value = prompt) {
    const text = value.trim();
    if (!text || busy) return;
    const controller = new AbortController();
    current.current = controller;
    setCollapsed(false); setAsked(text); setPrompt(''); setBusy(true); setError(null); setResult(null);
    try {
      const [response] = await Promise.all([api.bibiSearch(text, controller.signal), wait(THINK_MS)]);
      if (!controller.signal.aborted) {
        setResult(response);
        if (response.dishes.length) complete('bibi-ask');
      }
    } catch (reason) {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason.message : 'Could not search the menu.');
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  const bubble = (mine: boolean) => ({ alignSelf: mine ? 'flex-end' as const : 'flex-start' as const, maxWidth: '88%' as const,
    paddingHorizontal: 14, paddingVertical: 10, borderRadius: 16, borderWidth: 2, borderColor: colors.ink,
    backgroundColor: mine ? colors.ink : colors.paper, ...(mine ? { borderBottomRightRadius: 4 } : { borderBottomLeftRadius: 4 }) });

  // Fixed colors: the hero stays amber in both themes, so its fields must not follow the theme.
  const HERO = { field: '#FFF4E0', fieldPressed: '#FFE7BD', ink: '#1B1B1B' };
  const { width } = useWindowDimensions();
  const wide = width >= 700;
  const chips = wide ? (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
      {DESKTOP_IDEAS.map(idea => <Pressable key={idea} accessibilityRole="button" hitSlop={{ top: 7, bottom: 7 }} disabled={busy} onPress={() => { void search(idea); }}
        style={({ pressed }) => ({ paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, borderWidth: 1.5, borderColor: HERO.ink,
          backgroundColor: pressed ? HERO.fieldPressed : HERO.field, opacity: busy ? 0.5 : 1 })}>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: HERO.ink }}>{idea}</Text>
      </Pressable>)}
    </View>
  ) : (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ flexDirection: 'row', gap: 8, paddingVertical: 2 }}>
      {MOBILE_IDEAS.map(idea => <Pressable key={idea} accessibilityRole="button" hitSlop={{ top: 7, bottom: 7 }} disabled={busy} onPress={() => { void search(idea); }}
        style={({ pressed }) => ({ paddingHorizontal: 12, paddingVertical: 6, borderRadius: 999, borderWidth: 1.5, borderColor: HERO.ink,
          backgroundColor: pressed ? HERO.fieldPressed : HERO.field, opacity: busy ? 0.5 : 1 })}>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 12, color: HERO.ink }}>{idea}</Text>
      </Pressable>)}
    </ScrollView>
  );

  // The amber hero keeps its day colors in both themes, like Bibi; the thread below follows the theme.
  return <View testID="bibi-search" style={{ ...brutal.slab(wide ? 5 : 4, palette.amber), borderRadius: wide ? 20 : 16,
    padding: wide ? 24 : 12, gap: wide ? 16 : 10 }}>
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: wide ? 22 : 10 }}>
      <Bibi small={!wide} mood={busy ? 'thinking' : result?.total ? 'happy' : 'wave'} />
      <View style={{ flex: 1, minWidth: 0, gap: wide ? 12 : 4 }}>
        <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, fontSize: wide ? 28 : 18, lineHeight: wide ? 33 : 22,
          color: palette.onAccent }}>Tell Bibi what you’re craving.</Text>
        {wide && chips}
      </View>
    </View>
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, borderWidth: 2, borderColor: palette.ink, borderRadius: 999,
      paddingLeft: wide ? 18 : 14, paddingRight: 6, minHeight: wide ? 56 : 46, backgroundColor: HERO.field }}>
      <TextInput ref={field} value={prompt} onChangeText={setPrompt} accessibilityLabel="Ask Bibi for a meal"
        placeholder="vegetarian noodles under 100" placeholderTextColor="#6A6A6A" maxLength={MAX_PROMPT}
        editable={!busy} returnKeyType="send" onSubmitEditing={() => { void search(); }}
        style={{ flex: 1, minWidth: 0, fontFamily: typography.body, fontSize: wide ? 17 : 15, color: HERO.ink, paddingVertical: wide ? 12 : 8 }} />
      <Pressable accessibilityRole="button" accessibilityLabel="Ask Bibi" hitSlop={4} disabled={busy || !prompt.trim()} onPress={() => { void search(); }}
        style={{ width: wide ? 44 : 36, height: wide ? 44 : 36, borderRadius: wide ? 22 : 18, alignItems: 'center', justifyContent: 'center',
          backgroundColor: '#1E7A55', opacity: busy || !prompt.trim() ? 0.45 : 1 }}>
        <BiteIcon name="arrow-up" size={wide ? 22 : 18} color="#FFFFFF" />
      </Pressable>
    </View>
    {prompt.length >= 800 && <Text accessibilityLabel={`${prompt.length} of ${MAX_PROMPT} characters used`} style={{ alignSelf: 'flex-end', fontFamily: typography.mono, fontSize: 11, color: palette.onAccent }}>
      {prompt.length}/{MAX_PROMPT}</Text>}
    {!wide && chips}

    {(!!asked || busy || !!error) && <View style={{ backgroundColor: colors.background, borderWidth: 2, borderColor: colors.ink, borderRadius: 14, padding: 14, gap: 12 }}>
      {collapsed && <Pressable accessibilityRole="button" accessibilityLabel="Show Bibi's answer" accessibilityState={{ expanded: false }}
        onPress={() => setCollapsed(false)} style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: 48 }}>
        <Text numberOfLines={1} style={{ flex: 1, minWidth: 0, fontFamily: typography.bodyBold, fontSize: 14, color: colors.text }}>{asked}</Text>
        {!!result && <Text style={{ fontFamily: typography.mono, fontSize: 12, color: colors.secondary }}>
          {result.dishes.length} {result.dishes.length === 1 ? 'dish' : 'dishes'}</Text>}
        <BiteIcon name="chevron-down" size={22} color={colors.text} />
      </Pressable>}
      {/* Hidden, not unmounted: the answer stays as is and Reveal does not scroll again. */}
      <View style={{ display: collapsed ? 'none' : 'flex', gap: 12 }}>
      {target !== 'bibi-dish' && <View style={{ alignSelf: 'flex-end' }}>
        <View accessibilityState={{ expanded: true }}><IconButton title="Hide Bibi's answer" name="chevron-up" onPress={() => setCollapsed(true)} /></View>
      </View>}
      {!!asked && <View style={bubble(true)}>
        <Text style={{ fontFamily: typography.body, fontSize: 15, color: colors.paper }}>{asked}</Text>
      </View>}
      {busy && <MotionView variant="dialog" style={bubble(false)}><Thinking /></MotionView>}
      {error && <Reveal><BiteError message={error} retry={() => { void search(asked); }} /></Reveal>}
      {result && <Reveal style={{ gap: 10 }}>
        <View style={[bubble(false), { gap: 6 }]} accessibilityLiveRegion="polite">
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 15, lineHeight: 21, color: colors.text }}>{reply(result)}</Text>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
            {understood(result).map(item => <Text key={item} style={{ fontFamily: typography.mono, fontSize: 11, color: colors.text,
              borderWidth: 1.5, borderColor: colors.ink, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 }}>{item}</Text>)}
          </View>
        </View>
        {result.dishes.length > 0 && <View style={{ backgroundColor: colors.surface, borderWidth: 2, borderColor: colors.ink, borderStyle: 'dashed', borderRadius: 12, paddingVertical: 4 }}>
          {result.dishes.map((dish, index) => <MotionView key={dish.id} delay={0.15 + index * 0.07}>
            {index > 0 && <View style={{ borderTopWidth: 1, borderColor: colors.border, marginHorizontal: 8 }} />}
            {index === 0 ? <TutorialTarget id="bibi-dish"><DishLine dish={dish} onOpen={() => { setOpen(dish); complete('bibi-dish'); }} /></TutorialTarget>
              : <DishLine dish={dish} onOpen={() => setOpen(dish)} />}
            {!!result.reasons?.[index]?.length && <View accessibilityLabel={`Why Bibi picked this: ${result.reasons[index].slice(0, 2).join(', ')}`}
              style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, paddingHorizontal: 8, paddingBottom: 8 }}>
              {result.reasons[index].slice(0, 2).map(reason => <Text key={reason} style={{ fontFamily: typography.mono, fontSize: 11, color: colors.text,
                borderWidth: 1.5, borderColor: colors.ink, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 }}>{reason}</Text>)}
            </View>}
          </MotionView>)}
        </View>}
        <Text style={{ fontFamily: typography.mono, fontSize: 11, lineHeight: 16, color: colors.secondary }}>
          {result.intent.order === 'best_match' ? 'Ranked by best match · ' : ''}{result.provider === 'gemini' ? 'Understood with Gemini · ' : result.provider === 'agy' ? 'Understood by AI (Gemini Flash via Antigravity) · ' : ''}Only real catalog dishes.{result.dishes.some(d => d.is_demo) ? ' Demo entries are illustrative.' : ''}</Text>
      </Reveal>}
      </View>
    </View>}
    {open && <DishSheet dish={open} visible onClose={() => { setOpen(null); complete('dish-close'); }} />}
  </View>;
}
