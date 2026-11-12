import { useCallback, useRef, useState } from 'react';
import { Text, View } from 'react-native';
import type { MealParty, TimeOptions } from '../api/parties';
import { requestKey } from '../api/together';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { parseTaipeiMealTime } from '../mealTime';
import { VenuePicker } from '../components/VenuePicker';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, BiteSheet, layout } from '../components/ui';
import { toast } from '../components/Toast';
import { dateLabel, localDay } from './format';

const FALLBACK: TimeOptions = {
  days: Array.from({ length: 7 }, (_, d) => ({ date: localDay(d), label: d === 0 ? 'Today' : d === 1 ? 'Tomorrow' : dateLabel(localDay(d)) })),
  slots: ['11:30', '12:00', '12:30', '17:30', '18:00', '18:30', '19:00'].map(time => ({ time, meal: time < '16:00' ? 'lunch' as const : 'dinner' as const })),
};

/** Three short steps: place, time (server-provided slots), company. Draft survives retry. */
export function CreateTableSheet({ visible, onClose, onCreated }: { visible: boolean; onClose: () => void; onCreated: (party: MealParty) => void }) {
  const { api } = useAuth();
  const [step, setStep] = useState(1); const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  const [venueId, setVenueId] = useState<number>(); const [day, setDay] = useState<string>(); const [time, setTime] = useState<string>();
  const [capacity, setCapacity] = useState(4); const [visibility, setVisibility] = useState<'public' | 'private'>('public'); const [title, setTitle] = useState(''); const [note, setNote] = useState('');
  const pending = useRef(false); const retry = useRef<{ signature: string; key: string } | null>(null);
  const options = useResource(useCallback((signal: AbortSignal) => visible ? api.partyTimeOptions(day, signal).catch(() => FALLBACK) : Promise.resolve(null), [api, visible, day]), { retainData: true });
  const venues = useResource(useCallback((signal: AbortSignal) => api.canteens(signal), [api]));
  const choices = options.data ?? FALLBACK;
  const selectedDay = day ?? choices.days[0]?.date;
  const timestamp = selectedDay && time ? parseTaipeiMealTime(selectedDay + ' ' + time) : null;
  const future = timestamp !== null && timestamp > Date.now();
  const venueName = venues.data?.find(v => v.id === venueId)?.name ?? 'campus';

  async function create() {
    if (pending.current || venueId === undefined || timestamp === null) return;
    const fields = { title: (title.trim() || `${time! < '16:00' ? 'Lunch' : 'Dinner'} at ${venueName}`).slice(0, 60), note: note.trim(), canteen_id: venueId, scheduled_at: Math.floor(timestamp / 1000), capacity, visibility };
    const signature = JSON.stringify(fields);
    if (retry.current?.signature !== signature) retry.current = { signature, key: requestKey() };
    pending.current = true; setBusy(true); setError('');
    try {
      const party = await api.createParty({ ...fields, client_key: retry.current.key });
      retry.current = null; setStep(1); setTitle(''); setNote(''); setVenueId(undefined); setTime(undefined); setDay(undefined); setVisibility('public');
      toast('Your table is open.'); onCreated(party);
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not open your table. Your draft is kept for retry.'); }
    finally { pending.current = false; setBusy(false); }
  }

  return <BiteSheet title={`Open a table · ${step}/3`} visible={visible} onClose={() => { if (!busy) onClose(); }}
    scrollKey={step} footer={<>
      {!!error && <BiteError message={error} />}
      <View style={layout.row}>
        {step > 1 && <BiteButton title="Back" disabled={busy} onPress={() => { setStep(v => v - 1); setError(''); }} />}
        {step < 3
          ? <BiteButton title="Continue" variant="primary" disabled={step === 1 ? venueId === undefined : !future} onPress={() => { setStep(v => v + 1); setError(''); }} />
          : <BiteButton title={busy ? 'Opening table…' : 'Open table'} variant="primary" disabled={busy || !future} onPress={() => { void create(); }} />}
      </View>
    </>}>
    <Text style={layout.small}>{step === 1 ? 'Where should everyone meet?' : step === 2 ? 'When? All times are Taiwan time.' : 'Who is it for?'}</Text>
    {step === 1 && <VenuePicker selected={venueId} onSelect={setVenueId} disabled={busy} />}
    {step === 2 && <>
      {options.loading && <BiteLoadingState />}
      <Text style={layout.heading}>Day</Text>
      <View style={layout.row}>{choices.days.map(d => <BiteButton key={d.date} title={d.label} selected={selectedDay === d.date} onPress={() => { setDay(d.date); setTime(undefined); }} />)}</View>
      {!options.loading && choices.slots.length === 0 && <Text style={layout.small}>No meal times left today. Pick another day.</Text>}
      {(['lunch', 'dinner'] as const).filter(meal => choices.slots.some(s => s.meal === meal)).map(meal => <View key={meal} style={layout.section}>
        <Text style={layout.heading}>{meal === 'lunch' ? 'Lunch' : 'Dinner'}</Text>
        <View style={layout.row}>{choices.slots.filter(s => s.meal === meal).map(s => {
          const at = selectedDay ? parseTaipeiMealTime(selectedDay + ' ' + s.time) : null;
          return <BiteButton key={s.time} title={s.time} selected={time === s.time} disabled={at === null || at <= Date.now()} onPress={() => setTime(s.time)} />;
        })}</View>
      </View>)}
    </>}
    {step === 3 && <>
      <Text style={layout.heading}>Who can find it</Text>
      <View style={layout.row}>
        <BiteButton title="Public · listed in Explore" selected={visibility === 'public'} disabled={busy} onPress={() => setVisibility('public')} />
        <BiteButton title="Private · invite or code" selected={visibility === 'private'} disabled={busy} onPress={() => setVisibility('private')} />
      </View>
      <Text style={layout.small}>{visibility === 'private' ? 'Hidden from Explore. Invite friends from the lobby or share the room code.' : 'Anyone on campus can see and join it. You can still invite friends.'}</Text>
      <Text style={layout.heading}>People, including you</Text>
      <View style={layout.row}>{[2, 3, 4, 5].map(n => <BiteButton key={n} title={String(n)} selected={capacity === n} disabled={busy} onPress={() => setCapacity(n)} />)}</View>
      <BiteInput label="Table name (optional)" value={title} onChangeText={setTitle} maxLength={60} editable={!busy} placeholder={`${time && time < '16:00' ? 'Lunch' : 'Dinner'} at ${venueName}`} />
      <BiteInput label="Note (optional)" value={note} onChangeText={setNote} maxLength={240} editable={!busy} multiline placeholder="Meeting spot or topic" />
      <Text style={layout.subtitle}>{venueName} · {selectedDay ? dateLabel(selectedDay) : ''} · {time} · {capacity} people · {visibility}</Text>
    </>}
  </BiteSheet>;
}
