import { useEffect, useRef, useState } from 'react';
import { Text, View, type TextInputInstance } from 'react-native';
import { useLocalSearchParams } from 'expo-router';
import type { BibiSearchResult } from '../api/bibi';
import { useAuth } from '../auth/AuthProvider';
import { Bibi } from './Bibi';
import { DishCard } from './DishCard';
import { colors } from './tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteInput, BiteLoadingState, Reveal, layout } from './ui';

export function BibiSearch() {
  const { api } = useAuth();
  const params = useLocalSearchParams<{ focusSearch?: string }>();
  const field = useRef<TextInputInstance>(null);
  useEffect(() => { if (params.focusSearch) field.current?.focus(); }, [params.focusSearch]);
  const [prompt, setPrompt] = useState('');
  const [result, setResult] = useState<BibiSearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const current = useRef<AbortController | null>(null);
  const requestPrompt = useRef('');
  useEffect(() => () => current.current?.abort(), []);

  async function search(value = prompt) {
    const text = value.trim();
    if (!text || busy) return;
    const controller = new AbortController();
    current.current = controller;
    requestPrompt.current = text;
    setPrompt(text); setBusy(true); setError(null); setResult(null);
    try {
      const response = await api.bibiSearch(text, controller.signal);
      if (!controller.signal.aborted) setResult(response);
    } catch (reason) {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason.message : 'Could not search the menu.');
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  return <View style={{ borderWidth: 1, borderColor: colors.border, backgroundColor: colors.surface, borderRadius: 24, padding: 18, gap: 12 }}>
    <View style={layout.between}>
      <View style={{ flex: 1, gap: 4 }}>
        <Text accessibilityRole="header" style={layout.heading}>A little help from Bibi</Text>
        <Text style={layout.subtitle}>Tell me your budget and what you feel like eating.</Text>
      </View>
      <Bibi small mood="wave" />
    </View>
    <BiteInput inputRef={field} label="Ask Bibi for a meal" value={prompt} onChangeText={setPrompt}
      placeholder="Vegetarian noodles under 100 TWD" maxLength={500}
      editable={!busy} returnKeyType="search" onSubmitEditing={() => { void search(); }} />
    <View style={layout.row}>
      <BiteButton title={busy ? 'Searching the menu…' : 'Ask Bibi'} variant="primary"
        disabled={busy || !prompt.trim()} onPress={() => { void search(); }} />
      <BiteButton title="Surprise me under 100 TWD" disabled={busy}
        onPress={() => { void search('Surprise me under 100 TWD'); }} />
    </View>
    {busy && <BiteLoadingState />}
    {error && <Reveal><BiteError message={error} retry={() => { void search(requestPrompt.current); }} /></Reveal>}
    {result && <Reveal trigger={result} style={{ gap: 12 }}><View style={{ gap: 12 }} accessibilityLiveRegion="polite">
      <View style={layout.between}>
        <Text style={layout.heading}>{result.total} matching {result.total === 1 ? 'dish' : 'dishes'}</Text>
        <Text style={layout.small}>{result.provider === 'gemini' ? 'Gemini-assisted · catalog results' : 'Local catalog search'}</Text>
      </View>
      {result.warnings.map((warning, index) => <Text key={index} style={layout.small}>{warning}</Text>)}
      {result.dishes.length === 0 && <>
        <BiteEmptyState title={result.intent.query ? `Nothing called “${result.intent.query}” on the menu` : 'Let’s try another request'}
          message="Try a dish name, a diet, rice/noodles/soup or a TWD budget. Bibi only suggests dishes that are really in the catalog." />
        <View style={{ alignSelf: 'flex-start' }}><BiteButton title="Show me what’s on the menu" onPress={() => { void search('Surprise me'); }} /></View>
      </>}
      {result.dishes.map(dish => <DishCard key={dish.id} dish={dish} compact />)}
    </View></Reveal>}
  </View>;
}
