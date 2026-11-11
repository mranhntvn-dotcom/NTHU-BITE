import { useCallback, useState } from 'react';
import { Text, View } from 'react-native';
import type { MealEvent } from '../api/together';
import { requestKey } from '../api/together';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { parseTaipeiMealTime } from '../mealTime';
import { VenuePicker } from './VenuePicker';
import type { MealStartingPoint } from './OurTable';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, layout } from './ui';

export function MealPlanner({ conversationId, previous, initial, onSaved }: {
  conversationId: string; previous?: MealEvent; initial?: MealStartingPoint; onSaved: () => void;
}) {
  const { api } = useAuth();
  const [canteen, setCanteen] = useState<number | undefined>(previous?.canteen_id ?? initial?.canteen_id);
  const [shop, setShop] = useState<number | undefined>(previous?.shop_id ?? initial?.shop_id);
  const [dish, setDish] = useState<number | undefined>(previous?.dish_id ?? initial?.dish_id);
  const [query, setQuery] = useState('');
  const [date, setDate] = useState(previous?.scheduled_at ? new Date(previous.scheduled_at * 1000 + 8 * 3600000).toISOString().slice(0, 16).replace('T', ' ') : '');
  const [note, setNote] = useState(previous?.note ?? '');
  const [key] = useState(requestKey);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const catalog = useResource(useCallback(() => api.matchingCatalog(), [api]));
  async function save() {
    setError('');
    const when = parseTaipeiMealTime(date);
    if (when === null || !canteen) { setError('Choose a canteen and a valid date and time: YYYY-MM-DD HH:mm, in Taiwan time.'); return; }
    if (when <= Date.now()) { setError('Choose a future meal time.'); return; }
    setBusy(true);
    try {
      await api.proposeMeal(conversationId, { client_key: key, canteen_id: canteen, shop_id: shop,
        dish_id: dish, scheduled_at: Math.floor(when / 1000), timezone: 'Asia/Taipei', note, previous_id: previous?.id });
      onSaved();
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not send your invitation.'); }
    finally { setBusy(false); }
  }
  return <View style={layout.section}>
    <Text style={layout.small}>{previous ? 'This creates a new proposal. Everyone must confirm the changed plan again.' : 'Invite directly, with or without an icebreaker. Each person chooses their own RSVP.'}</Text>
    <VenuePicker selected={canteen} disabled={busy} onSelect={id => { setCanteen(id); setShop(undefined); setDish(undefined); }} />
    <View style={layout.row}>{[0, 1].map(days => <BiteButton key={days} title={days ? 'Tomorrow at noon' : 'Today at noon'} disabled={busy} onPress={() => setDate(new Date(Date.now() + (8 + days * 24) * 3600000).toISOString().slice(0, 10) + ' 12:00')} />)}</View>
    <BiteInput label="Date and time · Asia/Taipei (YYYY-MM-DD HH:mm)" value={date} onChangeText={setDate} placeholder="2026-10-20 12:00" autoCapitalize="none" maxLength={16} editable={!busy} />
    {catalog.loading && <BiteLoadingState />}
    {catalog.error && <BiteError message={catalog.error} retry={catalog.reload} />}
    <BiteInput label="Search optional shop or dish" value={query} onChangeText={setQuery} editable={!busy} />
    {canteen && catalog.data && <>
      <Text style={layout.heading}>Shop (optional)</Text>
      <View style={layout.row}><BiteButton title="Any shop" selected={!shop} disabled={busy} onPress={() => setShop(undefined)} />
        {catalog.data.shops.filter(s => s.canteen_id === canteen && s.name.toLowerCase().includes(query.toLowerCase())).slice(0, 20).map(s => <BiteButton key={s.id} title={s.name} selected={shop === s.id} disabled={busy} onPress={() => setShop(s.id)} />)}</View>
      <Text style={layout.heading}>Dish to try (optional)</Text>
      <View style={layout.row}><BiteButton title="Decide there" selected={!dish} disabled={busy} onPress={() => setDish(undefined)} />
        {catalog.data.dishes.filter(d => d.canteen_id === canteen && d.name.toLowerCase().includes(query.toLowerCase())).slice(0, 20).map(d => <BiteButton key={d.id} title={d.name} selected={dish === d.id} disabled={busy} onPress={() => setDish(d.id)} />)}</View>
    </>}
    <BiteInput label="A short note (optional)" value={note} onChangeText={setNote} multiline maxLength={300} editable={!busy} />
    {error !== '' && <BiteError message={error} />}
    <BiteButton title={busy ? 'Sending...' : previous ? 'Suggest this new plan' : 'Send meal invitation'} variant="primary" disabled={busy || !canteen || !date} onPress={() => { void save(); }} />
  </View>;
}
