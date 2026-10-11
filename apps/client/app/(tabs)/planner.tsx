import { useCallback, useEffect, useRef, useState } from 'react';
import { Text, View } from 'react-native';
import { ApiError } from '../../src/api/client.ts';
import type { Diet, Plan, PlannerResponse, PreferenceTag } from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { DishCard } from '../../src/components/DishCard';
import { NutritionSummary } from '../../src/components/NutritionSummary';
import {
  BiteButton, BiteCard, BiteEmptyState, BiteError, BiteInput, BiteLoadingState,
  BiteSheet, PageHeader, Screen, layout,
} from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { wholeTwd } from '../../src/validation.ts';

const tags: PreferenceTag[] = ['rice', 'noodles', 'soup', 'light', 'comfort'];

export default function PlannerScreen() {
  const { api } = useAuth();
  const [budget, setBudget] = useState('200');
  const [meals, setMeals] = useState(2);
  const [diet, setDiet] = useState<Diet>('any');
  const [preferences, setPreferences] = useState<PreferenceTag[]>([]);
  const [canteenId, setCanteenId] = useState<number | undefined>();
  const [result, setResult] = useState<PlannerResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [preview, setPreview] = useState<Plan | null>(null);
  const request = useRef<AbortController | null>(null);
  const loadCanteens = useCallback((signal: AbortSignal) => api.canteens(signal), [api]);
  const canteens = useResource(loadCanteens);
  useEffect(() => () => { request.current?.abort(); }, []);

  async function generate() {
    let amount: number;
    try { amount = wholeTwd(budget)!; } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Invalid budget.');
      return;
    }
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    setBusy(true);
    setResult(null);
    setError(null);
    try {
      const response = await api.plan({ budget_twd: amount, meals, diet,
        preferred_tags: preferences, canteen_id: canteenId }, controller.signal);
      if (!controller.signal.aborted) setResult(response);
    } catch (reason) {
      if (!controller.signal.aborted) setError(reason instanceof ApiError ? reason.message : 'Could not plan meals.');
    } finally { if (!controller.signal.aborted) setBusy(false); }
  }

  return <Screen>
    <PageHeader title="Planner" subtitle={new Date().toLocaleDateString(undefined,
      { timeZone: 'Asia/Taipei', weekday: 'long', month: 'long', day: 'numeric' })}
      action={<BiteButton title="Build a plan" onPress={() => setGenerating(true)} />} />
    {preview ? <View style={layout.section}>
      <View style={layout.between}><Text style={layout.heading}>Plan preview</Text>
        <Text style={layout.heading}>NT$ {preview.total_twd}</Text></View>
      <NutritionSummary meals={preview.dishes.length} />
      <Text style={layout.small}>Nutrition needs source-backed serving data. This preview is not a saved daily plan.</Text>
      {preview.dishes.map((dish, index) => <View key={dish.id} style={layout.section}>
        <Text style={layout.heading}>Meal {index + 1}</Text><DishCard dish={dish} compact />
        <View style={layout.divider} />
      </View>)}
    </View> : <View style={layout.section}>
      <Text style={layout.heading}>Your day, one meal at a time.</Text>
      <NutritionSummary meals={0} />
      <BiteEmptyState title="No plan selected" message="Find a few meals within your budget, then preview your favorite option." />
    </View>}
    <BiteSheet title="Plan your meals" visible={generating} onClose={() => setGenerating(false)}>
    <BiteInput label="Total budget (TWD, 1–3000)" value={budget} editable={!busy}
      onChangeText={value => { setBudget(value); setResult(null); }} keyboardType="number-pad" maxLength={4} />
    <Text style={layout.heading}>Number of meals</Text>
    <View style={layout.row}>{[1, 2, 3].map(value => <BiteButton key={value} title={value + ' meal' + (value > 1 ? 's' : '')}
      selected={meals === value} disabled={busy} onPress={() => { setMeals(value); setResult(null); }} />)}</View>
    <Text style={layout.heading}>Diet</Text>
    <View style={layout.row}>{(['any', 'vegetarian', 'vegan'] as const).map(value =>
      <BiteButton key={value} title={value === 'any' ? 'Any diet' : value} selected={diet === value}
        disabled={busy} onPress={() => { setDiet(value); setResult(null); }} />)}</View>
    <Text style={layout.heading}>Preferences (optional)</Text>
    <View style={layout.row}>{tags.map(tag => <BiteButton key={tag} title={tag}
      selected={preferences.includes(tag)} disabled={busy} onPress={() => {
        setPreferences(values => values.includes(tag) ? values.filter(value => value !== tag) : [...values, tag]);
        setResult(null);
      }} />)}</View>
    <Text style={layout.heading}>Canteen</Text>
    {canteens.loading && <BiteLoadingState />}
    {canteens.error && <BiteError message={canteens.error} retry={canteens.reload} />}
    <View style={layout.row}>
      <BiteButton title="All canteens" selected={canteenId === undefined} disabled={busy}
        onPress={() => { setCanteenId(undefined); setResult(null); }} />
      {canteens.data?.map(canteen => <BiteButton key={canteen.id} title={canteen.name}
        selected={canteenId === canteen.id} disabled={busy}
        onPress={() => { setCanteenId(canteen.id); setResult(null); }} />)}
    </View>
    <BiteButton variant="primary" title={busy ? 'Planning…' : 'Find my meals'} disabled={busy} onPress={() => { void generate(); }} />
    {error && <BiteError message={error} retry={() => { void generate(); }} />}
    {busy && <BiteLoadingState />}
    {result && <>
      <Text style={layout.heading}>Plans for NT$ {result.budget_twd} · {result.meals} meals</Text>
      {result.options.length === 0 && <BiteEmptyState title="No matching plan"
        message={result.no_match_reason ?? 'Try a different budget or preferences.'} />}
      {result.options.map((option, index) => <BiteCard key={index}>
        <Text style={layout.heading}>Option {index + 1} · NT$ {option.total_twd}</Text>
        <Text>NT$ {option.remaining_twd} left in your budget</Text>
        {option.dishes.map(dish => <DishCard key={dish.id} dish={dish} compact />)}
        <Text style={layout.small}>{option.explanation}</Text>
        <BiteButton title={'Preview option ' + (index + 1)} variant="primary"
          onPress={() => { setPreview(option); setGenerating(false); }} />
      </BiteCard>)}
    </>}
    </BiteSheet>
  </Screen>;
}
