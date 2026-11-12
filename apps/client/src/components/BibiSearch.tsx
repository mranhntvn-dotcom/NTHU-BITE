import { useEffect, useRef, useState } from 'react';
import { Pressable, Text, TextInput, View, type TextInputInstance } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import type { BibiSearchResult } from '../api/bibi';
import type { Dish } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { Bibi } from './Bibi';
import { BiteIcon } from './BiteIcon';
import { DishArt } from './DishArt';
import { DishSheet } from './DishCard';
import { brutal, colors, typography } from './tokens';
import { BiteError, Reveal } from './ui';

const IDEAS = ['Noodles under 100', 'Something vegetarian', 'Comfort food', 'Surprise me'];
const plain = (name: string) => name.replace(/^\[DEMO\]\s*/, '');

/** What Bibi understood, said back in plain words so the user can trust the filter. */
function understood(result: BibiSearchResult) {
  const i = result.intent;
  return [i.diet !== 'any' && i.diet, i.tag, i.query && `“${i.query}”`,
    i.max_price_twd != null && `up to NT$ ${i.max_price_twd}`,
    i.min_protein_g != null && `${i.min_protein_g} g+ protein`,
    i.order === 'random' ? 'random pick' : 'cheapest first'].filter(Boolean) as string[];
}

function reply(result: BibiSearchResult) {
  if (result.intent.unsupported_constraints.length) return 'I can’t check that from the menu yet. Try a dish, a diet, rice/noodles/soup or a budget.';
  if (result.total === 0) return result.intent.query ? `Nothing called “${result.intent.query}” on the menu right now.` : 'No dish fits all of that. Loosen one thing and ask again?';
  return result.total === 1 ? 'Found one that fits.' : `Found ${result.total} that fit. Here are the best ${Math.min(result.total, result.dishes.length)}.`;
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
  const params = useLocalSearchParams<{ focusSearch?: string }>();
  const field = useRef<TextInputInstance>(null);
  useEffect(() => { if (params.focusSearch) field.current?.focus(); }, [params.focusSearch]);
  const [prompt, setPrompt] = useState('');
  const [asked, setAsked] = useState('');
  const [result, setResult] = useState<BibiSearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [open, setOpen] = useState<Dish | null>(null);
  const current = useRef<AbortController | null>(null);
  useEffect(() => () => current.current?.abort(), []);

  async function search(value = prompt) {
    const text = value.trim();
    if (!text || busy) return;
    const controller = new AbortController();
    current.current = controller;
    setAsked(text); setPrompt(''); setBusy(true); setError(null); setResult(null);
    try {
      const response = await api.bibiSearch(text, controller.signal);
      if (!controller.signal.aborted) setResult(response);
    } catch (reason) {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason.message : 'Could not search the menu.');
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  const bubble = (mine: boolean) => ({ alignSelf: mine ? 'flex-end' as const : 'flex-start' as const, maxWidth: '88%' as const,
    paddingHorizontal: 14, paddingVertical: 10, borderRadius: 16, borderWidth: 2, borderColor: colors.ink,
    backgroundColor: mine ? colors.ink : colors.paper, ...(mine ? { borderBottomRightRadius: 4 } : { borderBottomLeftRadius: 4 }) });

  return <View testID="bibi-search" style={{ ...brutal.slab(4, colors.surface), borderRadius: brutal.radius.card, padding: 18, gap: 14 }}>
    <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 10 }}>
      <Bibi small mood={busy ? 'thinking' : result?.total ? 'happy' : 'wave'} />
      <View style={[bubble(false), { marginBottom: 8 }]}>
        <Text style={{ fontFamily: typography.monoBold, fontSize: 11, letterSpacing: 1.5, color: colors.secondary }}>BIBI · MENU BUDDY</Text>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 16, lineHeight: 22, color: colors.text }}>What are you craving? Tell me a dish, a diet or a budget.</Text>
      </View>
    </View>

    {!!asked && <View style={bubble(true)}>
      <Text style={{ fontFamily: typography.body, fontSize: 15, color: colors.paper }}>{asked}</Text>
    </View>}
    {busy && <View style={bubble(false)}><Text style={{ fontFamily: typography.mono, color: colors.secondary }}>Checking the menu…</Text></View>}
    {error && <Reveal><BiteError message={error} retry={() => { void search(asked); }} /></Reveal>}
    {result && <Reveal style={{ gap: 10 }}>
      <View style={[bubble(false), { gap: 6 }]} accessibilityLiveRegion="polite">
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 15, lineHeight: 21, color: colors.text }}>{reply(result)}</Text>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
          {understood(result).map(item => <Text key={item} style={{ fontFamily: typography.mono, fontSize: 11, color: colors.text,
            borderWidth: 1.5, borderColor: colors.ink, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 }}>{item}</Text>)}
        </View>
      </View>
      {result.dishes.length > 0 && <View style={{ borderWidth: 2, borderColor: colors.ink, borderStyle: 'dashed', borderRadius: 12, paddingVertical: 4 }}>
        {result.dishes.map((dish, index) => <View key={dish.id}>
          {index > 0 && <View style={{ borderTopWidth: 1, borderColor: colors.border, marginHorizontal: 8 }} />}
          <DishLine dish={dish} onOpen={() => setOpen(dish)} />
        </View>)}
      </View>}
      <Text style={{ fontFamily: typography.mono, fontSize: 11, lineHeight: 16, color: colors.secondary }}>
        {result.provider === 'gemini' ? 'Understood with Gemini · ' : ''}Only real catalog dishes.{result.dishes.some(d => d.is_demo) ? ' Demo entries are illustrative.' : ''}</Text>
    </Reveal>}

    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
      {IDEAS.map(idea => <Pressable key={idea} accessibilityRole="button" disabled={busy} onPress={() => { void search(idea); }}
        style={({ pressed }) => ({ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, borderWidth: 1.5, borderColor: colors.ink,
          backgroundColor: pressed ? colors.amber : colors.surface, opacity: busy ? 0.5 : 1 })}>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: colors.text }}>{idea}</Text>
      </Pressable>)}
    </View>
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, borderWidth: 2, borderColor: colors.ink, borderRadius: 999,
      paddingLeft: 16, paddingRight: 6, minHeight: 52, backgroundColor: colors.paper }}>
      <TextInput ref={field} value={prompt} onChangeText={setPrompt} accessibilityLabel="Ask Bibi for a meal"
        placeholder="e.g. vegetarian noodles under 100" placeholderTextColor={colors.secondary} maxLength={500}
        editable={!busy} returnKeyType="send" onSubmitEditing={() => { void search(); }}
        style={{ flex: 1, minWidth: 0, fontFamily: typography.body, fontSize: 16, color: colors.text, paddingVertical: 12 }} />
      <Pressable accessibilityRole="button" accessibilityLabel="Ask Bibi" disabled={busy || !prompt.trim()} onPress={() => { void search(); }}
        style={{ width: 42, height: 42, borderRadius: 21, alignItems: 'center', justifyContent: 'center',
          backgroundColor: colors.primary, opacity: busy || !prompt.trim() ? 0.4 : 1 }}>
        <BiteIcon name="arrow-up" size={22} color={colors.onPrimary} />
      </Pressable>
    </View>
    {open && <DishSheet dish={open} visible onClose={() => setOpen(null)} />}
  </View>;
}
