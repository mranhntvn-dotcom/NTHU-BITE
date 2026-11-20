import { useFocusEffect, useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Pressable, ScrollView, Text, View, useWindowDimensions } from 'react-native';
import type { MealParty, PartyAction } from '../api/parties';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { TutorialTarget, useTutorial } from '../tutorial/TutorialProvider';
import { Bibi } from './Bibi';
import { BiteIcon } from './BiteIcon';
import { NotificationBell } from './NotificationBell';
import { ChatButton } from '../chat/ChatButton';
import { brutal, colors, palette, typography } from './tokens';
import { BiteButton, BiteChip, BiteError, BiteInput, BiteLoadingState, BiteSheet, IconButton, Screen, layout } from './ui';
import { toast } from './Toast';
import { CreateTableSheet } from '../table/CreateTableSheet';
import { FilterSheet, noFilters } from '../table/FilterSheet';
import type { Filters } from '../table/FilterSheet';
import { NextMealPass, Ticket, groupTables } from '../table/Tickets';
import { TableDetails } from '../table/TableDetails';
import { localDay } from '../table/format';
import { Tip } from '../tutorial/TipBubble';

type Scope = 'explore' | 'mine';

/** Table: Explore open tables, My plans (upcoming/history), one lobby per joined table. */
export function TableLobby() {
  const { api } = useAuth();
  const [scope, setScope] = useState<Scope>('explore'); const [history, setHistory] = useState(false);
  const [filters, setFilters] = useState<Filters>(noFilters); const [filterOpen, setFilterOpen] = useState(false);
  const [offset, setOffset] = useState(0); const [items, setItems] = useState<MealParty[]>([]);
  const [revision, setRevision] = useState(0);
  const [detailId, setDetailId] = useState<string | null>(null);
  const [startWith, setStartWith] = useState<{ action: PartyAction; key: number } | null>(null);
  const { width } = useWindowDimensions(); const router = useRouter();
  // The Feed's "Right now" strip links straight into a table's details.
  const params = useLocalSearchParams<{ tableId?: string }>();
  useEffect(() => { if (typeof params.tableId === 'string' && params.tableId) setDetailId(params.tableId); }, [params.tableId]);
  const [createOpen, setCreateOpen] = useState(false);
  const { complete } = useTutorial();
  useEffect(() => { if (createOpen) complete('table-open'); }, [createOpen, complete]);
  const [codeOpen, setCodeOpen] = useState(false); const [code, setCode] = useState(''); const [codeBusy, setCodeBusy] = useState(false); const [codeError, setCodeError] = useState('');

  const page = useResource(useCallback((signal: AbortSignal) => api.parties(filters.canteen, offset, signal,
    { scope, state: history ? 'history' : 'upcoming', date: filters.date, meal: filters.meal }), [api, filters, offset, scope, history]), { revision, retainData: true });
  const overview = useResource(useCallback((signal: AbortSignal) => api.partyOverview(signal), [api]), { revision, retainData: true });
  useEffect(() => { if (page.data) setItems(previous => offset === 0 ? page.data!.items : [...previous.filter(p => !page.data!.items.some(n => n.id === p.id)), ...page.data!.items]); }, [page.data, offset]);
  useFocusEffect(useCallback(() => { setOffset(0); setRevision(v => v + 1); }, []));
  const bump = useCallback(() => setRevision(v => v + 1), []);
  const refresh = () => { setOffset(0); setRevision(v => v + 1); };
  async function joinByCode() {
    if (codeBusy) return; setCodeBusy(true); setCodeError('');
    try {
      const party = await api.joinPartyByCode(code.trim());
      setCodeOpen(false); setCode(''); toast('Seat reserved. Welcome to the lobby.');
      reset(() => { setScope('mine'); setHistory(false); setFilters(noFilters); }); setRevision(v => v + 1); setDetailId(party.id);
    } catch (e) { setCodeError(e instanceof Error ? e.message : 'Could not join with this code.'); }
    finally { setCodeBusy(false); }
  }
  const reset = (next: () => void) => { next(); setOffset(0); setItems([]); };
  const pinned = overview.data?.next_meal;
  const empty = !page.loading && !page.error && page.data && items.length === 0;
  const desktop = width >= 1000;
  const groups = groupTables(items, history);
  const open = (id: string, action?: PartyAction) => { setDetailId(id); setStartWith(action ? { action, key: Date.now() } : null); };
  const chatFor = (p: MealParty) => { if (p.conversation_id) router.push({ pathname: '/chat', params: { id: p.conversation_id } }); };
  const today = localDay(0); const tomorrow = localDay(1);
  const chip = (label: string, selected: boolean, onPress: () => void, tone?: string) =>
    <BiteChip key={label} label={label} selected={selected} onPress={onPress} tone={tone} />;
  const chips = [
    chip('Explore', scope === 'explore', () => reset(() => { setScope('explore'); setHistory(false); setFilters(noFilters); })),
    chip('My plans', scope === 'mine' && !history, () => reset(() => { setScope('mine'); setHistory(false); setFilters(noFilters); })),
    ...(scope === 'mine' ? [chip('Past', history, () => reset(() => { setScope('mine'); setHistory(true); setFilters(f => ({ ...f, date: undefined })); }))] : []),
    ...(!history ? [
      chip('Today', filters.date === today, () => reset(() => setFilters(f => ({ ...f, date: f.date === today ? undefined : today })))),
      chip('Tomorrow', filters.date === tomorrow, () => reset(() => setFilters(f => ({ ...f, date: f.date === tomorrow ? undefined : tomorrow })))),
    ] : []),
    chip('Lunch', filters.meal === 'lunch', () => reset(() => setFilters(f => ({ ...f, meal: f.meal === 'lunch' ? 'any' : 'lunch' })))),
    chip('Dinner', filters.meal === 'dinner', () => reset(() => setFilters(f => ({ ...f, meal: f.meal === 'dinner' ? 'any' : 'dinner' })))),
    chip(filters.canteen ? 'One canteen ▾' : 'Any canteen ▾', !!filters.canteen, () => setFilterOpen(true), colors.background),
  ];

  const list = <View style={{ gap: 12 }}>
    {page.loading && items.length === 0 && <BiteLoadingState />}
    {page.error && <BiteError message={page.error} retry={page.reload} />}
    {empty && <View style={{ ...brutal.slab(3, colors.surface), borderRadius: 16, padding: 18, flexDirection: 'row', alignItems: 'center', gap: 14 }}>
      <Bibi small mood="curious" />
      <View style={{ flex: 1, gap: 8 }}>
        <Text style={layout.heading}>{scope === 'mine' ? history ? 'No past tables yet' : 'Your next meal starts here' : 'No open tables here yet'}</Text>
        <Text style={layout.small}>{desktop ? 'Open one above' : 'Tap + to open one'} and classmates can take a seat.</Text>
      </View>
    </View>}
    {groups.map(group => <View key={group.label} style={{ gap: 10 }}>
      <Text accessibilityRole="header" style={{ fontFamily: typography.monoBold, fontSize: 13, letterSpacing: 2, color: colors.text, marginTop: 6 }}>{group.label}</Text>
      {group.items.map(p => <Ticket key={p.id} party={p} selected={desktop && p.id === detailId}
        onOpen={() => open(p.id)} onJoin={() => open(p.id, 'join')} />)}
    </View>)}
    {page.data?.next_offset != null && <View style={{ alignItems: 'center' }}>
      <BiteButton title={page.loading ? 'Loading…' : 'Load more tables'} disabled={page.loading} onPress={() => setOffset(page.data!.next_offset!)} />
    </View>}
  </View>;

  const details = <TableDetails partyId={detailId} inline={desktop} startWith={startWith} onCountChange={bump} onClose={() => setDetailId(null)} onChanged={(_message, action) => {
    refresh();
    if (action === 'join' && scope !== 'mine') reset(() => { setScope('mine'); setHistory(false); setFilters(noFilters); });
    if (action === 'leave' || action === 'cancel') setDetailId(null);
  }} />;

  return <Screen maxWidth={1180}>
    <Tip id="tip-join-code"><View style={[layout.between, { gap: 12 }]}>
      <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, fontSize: desktop ? 44 : 32, color: colors.text }}>Table</Text>
      <View style={layout.row}>
        <IconButton title="Refresh tables" name="refresh-outline" disabled={page.loading} onPress={refresh} />
        <ChatButton />
        <NotificationBell />
        <BiteButton title={desktop ? 'Join with code' : 'Code'} onPress={() => { setCodeError(''); setCodeOpen(true); }} />
        <TutorialTarget id="table-create">{desktop ? <BiteButton title="Open a table" variant="primary" onPress={() => setCreateOpen(true)} />
          : <Pressable accessibilityRole="button" accessibilityLabel="Open a table" onPress={() => setCreateOpen(true)}
            style={({ pressed }) => ({ width: 48, height: 48, borderRadius: 24, alignItems: 'center', justifyContent: 'center',
              ...brutal.slab(3, pressed ? '#145C40' : palette.forest) })}>
            <BiteIcon name="add" size={28} color="#FFFFFF" />
          </Pressable>}</TutorialTarget>
      </View>
    </View></Tip>
    {pinned && <NextMealPass party={pinned} compact={!desktop} onOpen={() => open(pinned.id)} onChat={() => chatFor(pinned)}
      onCheckIn={() => open(pinned.id, 'check-in')} />}
    {overview.error && <BiteError message={overview.error} retry={overview.reload} />}
    {desktop ? <View style={layout.row}>{chips}</View>
      : <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -20 }}
        contentContainerStyle={{ gap: 8, paddingHorizontal: 20, paddingVertical: 4 }}>{chips}</ScrollView>}
    {desktop ? <View style={{ flexDirection: 'row', gap: 24, alignItems: 'flex-start' }}>
      <View style={{ flex: 1.35, minWidth: 0 }}>{list}</View>
      <View style={{ flex: 1, minWidth: 0 }}>{details}</View>
    </View> : <>{list}{details}</>}
    <FilterSheet visible={filterOpen} history={history} value={filters} onClose={() => setFilterOpen(false)} onChange={f => reset(() => setFilters(f))} />
    <CreateTableSheet visible={createOpen} onClose={() => { setCreateOpen(false); complete('table-close'); }} onCreated={party => {
      setCreateOpen(false); complete('table-close'); reset(() => { setScope('mine'); setHistory(false); setFilters(noFilters); });
      setRevision(v => v + 1); open(party.id);
    }} />
    <BiteSheet title="Join with a room code" visible={codeOpen} onClose={() => { if (!codeBusy) setCodeOpen(false); }}
      footer={<>
        {!!codeError && <BiteError message={codeError} />}
        <BiteButton title={codeBusy ? 'Joining…' : 'Join table'} variant="primary" disabled={codeBusy || code.trim().length !== 6} onPress={() => { void joinByCode(); }} />
      </>}>
      <Text style={layout.subtitle}>Private tables are joined with the 6-character code a member shared with you.</Text>
      <BiteInput label="Room code" value={code} onChangeText={value => setCode(value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6))}
        autoCapitalize="characters" autoCorrect={false} maxLength={6} placeholder="ABC123" returnKeyType="go"
        onSubmitEditing={() => { if (code.length === 6) void joinByCode(); }} />
    </BiteSheet>
  </Screen>;
}
