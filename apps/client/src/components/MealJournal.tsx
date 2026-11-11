import { useCallback, useEffect, useRef, useState } from 'react';
import { useFocusEffect } from 'expo-router';
import { Text, View } from 'react-native';
import type { Dish } from '../api/types.ts';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { MotionView } from '../motion/MotionView';
import { colors, typography } from './tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteInput, BiteLoadingState, BiteSheet, layout } from './ui';

/** Recording a plan is never interpreted as having eaten it. */
export function MealJournal({ date, plannedDishes = [], future = false, requestedDish, onRequestConsumed }: {
  date: string; plannedDishes?: Dish[]; future?: boolean; requestedDish?: Dish | null; onRequestConsumed?: () => void;
}) {
  const { api } = useAuth();
  const [revision, setRevision] = useState(0);
  const [open, setOpen] = useState(false);
  const [dish, setDish] = useState<Dish | null>(null);
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Dish[]>([]);
  const [searched, setSearched] = useState(false);
  const [spend, setSpend] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [removing, setRemoving] = useState<string | null>(null);
  const busyRef = useRef(false);
  const searchRequest = useRef<AbortController | null>(null);
  const [searching, setSearching] = useState(false);
  const pendingLog = useRef<{ signature: string; key: string } | null>(null);
  const load = useCallback((signal: AbortSignal) => api.mealLogs(date, signal), [api, date]);
  const logs = useResource(load, { revision });
  useFocusEffect(useCallback(() => { setRevision(value => value + 1); }, []));

  useEffect(() => () => searchRequest.current?.abort(), []);
  useEffect(() => {
    if (!requestedDish || future) return;
    setDish(requestedDish); setOpen(true); setSpend(''); setError(null);
    setResults([]); setSearched(false);
    onRequestConsumed?.();
  }, [requestedDish, future, onRequestConsumed]);

  async function search() {
    if (busyRef.current) return;
    searchRequest.current?.abort();
    const controller = new AbortController(); searchRequest.current = controller;
    setSearching(true); setError(null); setResults([]); setSearched(false);
    try {
      const page = await api.dishes({ q: query.trim(), limit: 12 }, controller.signal);
      if (!controller.signal.aborted) { setResults(page.items); setSearched(true); }
    } catch (reason) {
      if (!controller.signal.aborted) setError(reason instanceof Error ? reason.message : 'Could not search dishes.');
    } finally { if (!controller.signal.aborted) setSearching(false); }
  }
  async function log() {
    if (!dish || busyRef.current || future) return;
    const trimmed = spend.trim();
    const amount = trimmed === '' ? null : Number(trimmed);
    if (trimmed !== '' && (!/^\d+$/.test(trimmed) || !Number.isSafeInteger(amount) || amount! < 0 || amount! > 100000)) {
      setError('Enter a whole TWD amount from 0 to 100000, or leave it blank.'); return;
    }
    const signature = JSON.stringify([date, dish.id, amount]);
    if (pendingLog.current?.signature !== signature) pendingLog.current = {
      signature, key: 'meal_' + Date.now().toString(36) + '_' + Math.random().toString(36).slice(2, 12),
    };
    busyRef.current = true; setBusy(true); setError(null); setNotice(null);
    try {
      await api.logMeal({ dish_id: dish.id, meal_date: date, actual_spend_twd: amount,
        client_key: pendingLog.current.key });
      pendingLog.current = null; setOpen(false); setDish(null); setSpend('');
      setRevision(value => value + 1); setNotice('Meal recorded in your private journal.');
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not record this meal.'); }
    finally { busyRef.current = false; setBusy(false); }
  }
  async function remove() {
    if (!removing || busyRef.current) return;
    busyRef.current = true; setBusy(true); setError(null);
    try { await api.removeMealLog(removing); setRemoving(null); setRevision(value => value + 1); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not remove this meal.'); }
    finally { busyRef.current = false; setBusy(false); }
  }
  const entries = logs.data?.items ?? [];
  const knownSpend = entries.filter(item => item.actual_spend_twd !== null);
  const knownNutrition = entries.filter(item => item.snapshot.calories_kcal !== null);
  const spendTotal = knownSpend.reduce((sum, item) => sum + item.actual_spend_twd!, 0);
  const kcalTotal = knownNutrition.reduce((sum, item) => sum + item.snapshot.calories_kcal!, 0);
  return <MotionView variant="reveal" triggerKey={date} style={{ gap: 16, borderTopWidth: 2, borderTopColor: colors.primary, paddingTop: 24 }}>
    <Text style={[layout.small, { letterSpacing: 1.5, color: colors.terracotta }]}>YOUR PRIVATE JOURNAL</Text>
    <View style={layout.between}>
      <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, fontSize: 29, lineHeight: 34, color: colors.text }}>What you actually ate</Text>
      <BiteButton title="Log a meal" variant="primary" disabled={future || busy} onPress={() => {
        searchRequest.current?.abort(); setSearching(false);
        setOpen(true); setDish(null); setSpend(''); setQuery(''); setError(null); setSearched(false); setResults([]);
      }} />
    </View>
    <Text style={layout.small}>Private journal · {date}. Planned meals appear here only after you record them.</Text>
    {future && <Text style={layout.small}>You can record actual meals on this date once it arrives in Taiwan.</Text>}
    {logs.loading && <BiteLoadingState />}
    {logs.error && <BiteError message={logs.error} retry={logs.reload} />}
    {notice && <Text accessibilityLiveRegion="polite" style={layout.small}>{notice}</Text>}
    {!logs.loading && !logs.error && entries.length === 0 && <BiteEmptyState title="No meals recorded"
      message="A saved plan is a plan. Log a meal after you have eaten it." />}
    {entries.length >= 500 && <Text style={layout.small}>Showing the latest 500 logs for this date.</Text>}
    {entries.length > 0 && <View style={{ padding: 20, backgroundColor: colors.neutral, borderRadius: 20, gap: 8 }}>
      <Text style={layout.heading}>{entries.length} {entries.length === 1 ? 'meal' : 'meals'} recorded</Text>
      <Text style={layout.small}>{knownSpend.length ? `NT$ ${spendTotal} recorded spending` : 'Spending not recorded'} · {knownSpend.length}/{entries.length} meals with an actual amount</Text>
      <Text style={layout.small}>{knownNutrition.length ? `${kcalTotal} known kcal` : 'Nutrition unavailable'} · {knownNutrition.length}/{entries.length} meals with catalog nutrition</Text>
      {knownNutrition.length < entries.length && <Text style={layout.small}>Daily calorie total unavailable while nutrition is missing.</Text>}
    </View>}
    {entries.map(item => <View key={item.id} style={{ borderBottomWidth: 1, borderBottomColor: colors.border,
      paddingVertical: 12, gap: 8 }}>
      <Text style={[layout.heading, { fontSize: 17 }]}>{item.snapshot.dish_name}</Text>
      <Text style={layout.small}>{item.snapshot.canteen_name} · {item.actual_spend_twd === null ? 'Actual spend unknown' : `NT$ ${item.actual_spend_twd} spent`}</Text>
      <Text style={layout.small}>{item.snapshot.calories_kcal === null ? 'Nutrition unavailable' : `${item.snapshot.calories_kcal} kcal · catalog estimate`}</Text>
      <Text style={layout.small}>{[
        item.snapshot.protein_g == null ? null : `${item.snapshot.protein_g} g protein`,
        item.snapshot.carbs_g == null ? null : `${item.snapshot.carbs_g} g carbs`,
        item.snapshot.fat_g == null ? null : `${item.snapshot.fat_g} g fat`,
      ].filter(Boolean).join(' · ')}</Text>
      {item.snapshot.nutrition_source && <Text style={layout.small}>Nutrition source: {item.snapshot.nutrition_source}</Text>}
      <View style={{ alignSelf: 'flex-start' }}><BiteButton title="Remove meal" variant="destructive"
        disabled={busy} onPress={() => { setRemoving(item.id); setError(null); }} /></View>
    </View>)}
    <BiteSheet title="Record a meal" visible={open} onClose={() => { if (!busy) { searchRequest.current?.abort(); setSearching(false); setOpen(false); } }}>
      <Text style={layout.small}>Record a meal you ate on {date}. Catalog nutrition is an estimate; actual spending is optional.</Text>
      {!dish ? <>
        {plannedDishes.length > 0 && <>
          <Text style={layout.heading}>Choose from your plan</Text>
          {plannedDishes.map((item, index) => <BiteButton key={`${item.id}-${index}`} title={`${item.name} · NT$ ${item.price_twd} catalog price`}
            onPress={() => setDish(item)} disabled={busy} />)}
        </>}
        <BiteInput label="Find another dish" value={query} onChangeText={setQuery} maxLength={100}
          editable={!busy} returnKeyType="search" onSubmitEditing={() => { void search(); }} />
        <BiteButton title={searching ? 'Searching…' : 'Search catalog'} disabled={busy || searching} onPress={() => { void search(); }} />
        {results.map(item => <BiteButton key={item.id} title={`${item.name} · ${item.canteen.name}`}
          disabled={busy} onPress={() => setDish(item)} />)}
        {searched && results.length === 0 && <Text style={layout.small}>No matching dishes. Try another search.</Text>}
      </> : <>
        <Text style={layout.heading}>{dish.name}</Text>
        <Text style={layout.small}>{dish.canteen.name} · NT$ {dish.price_twd} catalog price</Text>
        <BiteInput label="Actual amount paid (TWD, optional)" value={spend} onChangeText={setSpend}
          keyboardType="number-pad" maxLength={6} editable={!busy} placeholder="Leave blank if unknown" />
        <BiteButton title={busy ? 'Recording…' : 'I ate this · record meal'} variant="primary" disabled={busy}
          onPress={() => { void log(); }} />
        <BiteButton title="Choose another dish" disabled={busy} onPress={() => setDish(null)} />
        {dish.is_demo && <Text style={layout.small}>DEMO dish · catalog price and nutrition are illustrative.</Text>}
      </>}
      {error && <BiteError message={error} />}
    </BiteSheet>
    <BiteSheet title="Remove this meal?" visible={removing !== null} onClose={() => { if (!busy) setRemoving(null); }}>
      <Text style={layout.subtitle}>The meal will be removed from your journal, spending totals and activity points.</Text>
      <BiteButton title={busy ? 'Removing…' : 'Confirm removal'} variant="destructive" disabled={busy} onPress={() => { void remove(); }} />
      <BiteButton title="Keep meal" disabled={busy} onPress={() => setRemoving(null)} />
      {error && <BiteError message={error} />}
    </BiteSheet>
  </MotionView>;
}
