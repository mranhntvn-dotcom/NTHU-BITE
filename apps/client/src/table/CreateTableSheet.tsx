import { useCallback, useEffect, useRef, useState } from 'react';
import { Pressable, ScrollView, Text, View } from 'react-native';
import type { MealParty, TimeOptions } from '../api/parties';
import { requestKey } from '../api/together';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { parseTaipeiMealTime } from '../mealTime';
import { toast } from '../components/Toast';
import { brutal, colors, palette, typography } from '../components/tokens';
import { BiteChip, BiteError, BiteInput, BiteLoadingState, BiteSheet, IconButton, layout } from '../components/ui';
import { dateLabel, localDay } from './format';

const FALLBACK: TimeOptions = {
  days: Array.from({ length: 7 }, (_, d) => ({ date: localDay(d), label: d === 0 ? 'Today' : d === 1 ? 'Tomorrow' : dateLabel(localDay(d)) })),
  slots: ['11:30', '12:00', '12:30', '17:30', '18:00', '18:30', '19:00'].map(time => ({ time, meal: time < '16:00' ? 'lunch' as const : 'dinner' as const })),
};

// The last canteen used for a table, remembered on this device only (a convenience, never synced).
let lastVenue: number | undefined;
function rememberVenue(id: number) {
  lastVenue = id;
  try { globalThis.localStorage?.setItem('bite.table.lastVenue', String(id)); } catch { /* private mode */ }
}
function recallVenue() {
  if (lastVenue !== undefined) return lastVenue;
  try { const v = Number(globalThis.localStorage?.getItem('bite.table.lastVenue')); return Number.isInteger(v) && v > 0 ? v : undefined; } catch { return undefined; }
}

/** The next future lunch (12:00) and dinner (18:00) in Taiwan time, as one-tap starts. */
function presets(now = Date.now()) {
  return (['12:00', '18:00'] as const).map(time => {
    const today = parseTaipeiMealTime(localDay(0, now) + ' ' + time);
    const day = today !== null && today > now + 10 * 60000 ? localDay(0, now) : localDay(1, now);
    return { day, time, at: parseTaipeiMealTime(day + ' ' + time) ?? 0,
      label: (day === localDay(0, now) ? 'Today' : 'Tomorrow') + ' · ' + time, meal: time === '12:00' ? 'Lunch' : 'Dinner' };
  }).sort((a, b) => a.at - b.at);
}

/** One screen: a quick start, or where / when / people / who can find it. The summary and Open table stay pinned. */
export function CreateTableSheet({ visible, onClose, onCreated }: { visible: boolean; onClose: () => void; onCreated: (party: MealParty) => void }) {
  const { api } = useAuth();
  const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  const [venueId, setVenueId] = useState<number | undefined>(() => recallVenue());
  const [day, setDay] = useState<string>(); const [time, setTime] = useState<string>();
  const [capacity, setCapacity] = useState(4); const [visibility, setVisibility] = useState<'public' | 'private'>('public');
  const [title, setTitle] = useState(''); const [note, setNote] = useState('');
  const [currentTime, setCurrentTime] = useState(() => Date.now());
  useEffect(() => {
    if (!visible) return;
    const interval = setInterval(() => setCurrentTime(Date.now()), 15000);
    return () => clearInterval(interval);
  }, [visible]);
  const pending = useRef(false); const retry = useRef<{ signature: string; key: string } | null>(null);
  const options = useResource(useCallback((signal: AbortSignal) => visible ? api.partyTimeOptions(day, signal).catch(() => FALLBACK) : Promise.resolve(null), [api, visible, day]), { retainData: true });
  const venues = useResource(useCallback((signal: AbortSignal) => api.canteens(signal), [api]));
  const choices = options.data ?? FALLBACK;
  const selectedDay = day ?? choices.days[0]?.date;
  const venue = venues.data?.find(v => v.id === venueId) ?? (venueId === undefined ? venues.data?.[0] : undefined);
  const venueName = venue?.name.replace(/^\[DEMO\]\s*/, '') ?? 'campus';
  const timestamp = selectedDay && time ? parseTaipeiMealTime(selectedDay + ' ' + time) : null;
  const ready = venue !== undefined && timestamp !== null && timestamp > currentTime;

  async function create(at = timestamp, slot = time) {
    if (pending.current || venue === undefined || at === null || !slot) return;
    const fields = { title: (title.trim() || `${slot < '16:00' ? 'Lunch' : 'Dinner'} at ${venueName}`).slice(0, 60), note: note.trim(),
      canteen_id: venue.id, scheduled_at: Math.floor(at / 1000), capacity, visibility };
    const signature = JSON.stringify(fields);
    if (retry.current?.signature !== signature) retry.current = { signature, key: requestKey() };
    pending.current = true; setBusy(true); setError('');
    try {
      const party = await api.createParty({ ...fields, client_key: retry.current.key });
      rememberVenue(venue.id);
      retry.current = null; setTitle(''); setNote(''); setTime(undefined); setDay(undefined); setVisibility('public');
      toast('Your table is open.'); onCreated(party);
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not open your table. Your choices are kept for retry.'); }
    finally { pending.current = false; setBusy(false); }
  }

  const label = (text: string) => <Text style={{ fontFamily: typography.bodyBold, fontSize: 14, color: colors.text }}>{text}</Text>;
  const segment = (value: 'public' | 'private', text: string) => <Pressable key={value} accessibilityRole="button" accessibilityState={{ selected: visibility === value }}
    disabled={busy} onPress={() => setVisibility(value)}
    style={{ minHeight: 44, paddingHorizontal: 14, justifyContent: 'center', backgroundColor: visibility === value ? colors.ink : colors.surface }}>
    <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: visibility === value ? colors.paper : colors.text }}>{text}</Text>
  </Pressable>;

  return <BiteSheet title="Open a table" visible={visible} onClose={() => { if (!busy) onClose(); }}
    footer={<>
      {!!error && <BiteError message={error} />}
      <Text style={{ fontFamily: typography.mono, fontSize: 12, color: colors.text }}>
        {(venueName + ' · ' + (selectedDay ? dateLabel(selectedDay) : '') + ' · ' + (time ?? '--:--') + ' · ' + capacity + ' · ' + visibility).toUpperCase()}</Text>
      <Pressable accessibilityRole="button" disabled={busy || !ready} onPress={() => { void create(); }}
        style={({ pressed }) => ({ minHeight: 52, borderRadius: 12, alignItems: 'center', justifyContent: 'center', opacity: busy || !ready ? 0.5 : 1,
          ...brutal.slab(3, pressed ? '#145C40' : palette.forest) })}>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 16, color: '#FFFFFF' }}>{busy ? 'Opening table…' : ready ? 'Open table' : 'Pick a time'}</Text>
      </Pressable>
    </>}>
    {venue && <View style={{ gap: 8 }}>
      <Text style={{ fontFamily: typography.monoBold, fontSize: 11, letterSpacing: 1.5, color: colors.text }}>QUICK START</Text>
      {presets().map((preset, i) => {
        const at = preset.at;
        return <Pressable key={preset.time} accessibilityRole="button" disabled={busy || !at}
          accessibilityLabel={`Open a ${preset.meal.toLowerCase()} table, ${preset.label}, at ${venueName}, ${capacity} people, ${visibility}`}
          onPress={() => { setDay(preset.day); setTime(preset.time); void create(at, preset.time); }}
          style={({ pressed }) => ({ padding: 12, borderRadius: 14, gap: 2, ...brutal.slab(i === 0 ? 3 : 2, pressed ? palette.cream : i === 0 ? palette.amber : colors.surface) })}>
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 16, color: i === 0 ? palette.onAccent : colors.text }}>{preset.meal} {preset.label.toLowerCase()} · {venueName}</Text>
          <Text style={{ fontFamily: typography.body, fontSize: 12, color: i === 0 ? palette.onAccent : colors.secondary }}>
            {recallVenue() === venue.id ? 'Your last canteen' : 'Change the canteen below'} · {capacity} people · {visibility}</Text>
        </Pressable>;
      })}
    </View>}
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
      <View style={{ flex: 1, borderTopWidth: 2, borderStyle: 'dashed', borderColor: colors.ink }} />
      <Text style={{ fontFamily: typography.mono, fontSize: 11, letterSpacing: 1.5, color: colors.text }}>OR SET IT UP</Text>
      <View style={{ flex: 1, borderTopWidth: 2, borderStyle: 'dashed', borderColor: colors.ink }} />
    </View>
    <View style={{ gap: 8 }}>
      {label('Where')}
      {venues.loading && <BiteLoadingState />}
      {venues.error && <BiteError message={venues.error} retry={venues.reload} />}
      <View style={layout.row}>{venues.data?.map(v => <BiteChip key={v.id} label={v.name.replace(/^\[DEMO\]\s*/, '')}
        selected={venue?.id === v.id} onPress={() => { if (!busy) setVenueId(v.id); }} />)}</View>
    </View>
    <View style={{ gap: 8 }}>
      {label('When · Taiwan time')}
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8, paddingVertical: 2 }}>
        {choices.days.map(d => <BiteChip key={d.date} label={d.label} selected={selectedDay === d.date}
          onPress={() => { if (!busy) { setDay(d.date); setTime(undefined); } }} />)}
      </ScrollView>
      {options.loading && !options.data && <BiteLoadingState />}
      {!options.loading && choices.slots.length === 0 && <Text style={layout.small}>No meal times left on this day. Pick another day.</Text>}
      <View style={layout.row}>{choices.slots.map(s => {
        const at = selectedDay ? parseTaipeiMealTime(selectedDay + ' ' + s.time) : null;
        const on = time === s.time; const off = at === null || at <= currentTime || busy;
        return <Pressable key={s.time} accessibilityRole="button" accessibilityLabel={`${s.meal} ${s.time}`} accessibilityState={{ selected: on, disabled: off }}
          disabled={off} onPress={() => setTime(s.time)}
          style={{ minHeight: 44, minWidth: 64, paddingHorizontal: 10, borderRadius: 8, alignItems: 'center', justifyContent: 'center', opacity: off ? 0.4 : 1,
            borderWidth: on ? 2 : 1.5, borderColor: colors.ink, backgroundColor: on ? palette.mint : colors.surface }}>
          <Text style={{ fontFamily: typography.monoBold, fontSize: 14, color: on ? palette.onAccent : colors.text }}>{s.time}</Text>
        </Pressable>;
      })}</View>
    </View>
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', gap: 14 }}>
      <View style={{ gap: 8 }}>
        {label('People, including you')}
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
          <IconButton title="Fewer people" name="remove-outline" disabled={busy || capacity <= 2} onPress={() => setCapacity(v => Math.max(2, v - 1))} />
          <Text accessibilityLiveRegion="polite" style={{ width: 34, textAlign: 'center', fontFamily: typography.monoBold, fontSize: 20, color: colors.text }}>{capacity}</Text>
          <IconButton title="More people" name="add-outline" disabled={busy || capacity >= 5} onPress={() => setCapacity(v => Math.min(5, v + 1))} />
        </View>
      </View>
      <View style={{ gap: 8 }}>
        {label('Who can find it')}
        <View style={{ flexDirection: 'row', borderWidth: 2, borderColor: colors.ink, borderRadius: 10, overflow: 'hidden', alignSelf: 'flex-start' }}>
          {segment('public', 'Public')}{segment('private', 'Private')}
        </View>
      </View>
    </View>
    <Text style={layout.small}>{visibility === 'private' ? 'Hidden from Explore. Invite friends from the lobby or share the room code.' : 'Anyone on campus can see and join it. You can still invite friends.'}</Text>
    <BiteInput label="Table name (optional)" value={title} onChangeText={setTitle} maxLength={60} editable={!busy}
      placeholder={`${time && time < '16:00' ? 'Lunch' : 'Dinner'} at ${venueName}`} />
    <BiteInput label="Note (optional)" value={note} onChangeText={setNote} maxLength={240} editable={!busy} multiline placeholder="Meeting spot or topic" />
  </BiteSheet>;
}
