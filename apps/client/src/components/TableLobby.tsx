import { useFocusEffect, useRouter } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import type { MealParty } from '../api/parties';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { ClubAction, ClubTabs } from './ClubControls';
import { BiteIcon } from './BiteIcon';
import { NotificationBell } from './NotificationBell';
import { colors, typography } from './tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteLoadingState, IconButton, PageHeader, Screen, layout } from './ui';
import { CreateTableSheet } from '../table/CreateTableSheet';
import { FilterSheet, activeFilterCount, noFilters } from '../table/FilterSheet';
import type { Filters } from '../table/FilterSheet';
import { InboxSheet } from '../table/InboxSheet';
import { TableCard } from '../table/TableCard';
import { TableDetails } from '../table/TableDetails';
import { dayAndTime, relativeTime } from '../table/format';

type Scope = 'explore' | 'mine';

/** Table: Explore open tables, My plans (upcoming/history), one lobby per joined table. */
export function TableLobby() {
  const { api } = useAuth(); const router = useRouter();
  const [scope, setScope] = useState<Scope>('explore'); const [history, setHistory] = useState(false);
  const [filters, setFilters] = useState<Filters>(noFilters); const [filterOpen, setFilterOpen] = useState(false);
  const [offset, setOffset] = useState(0); const [items, setItems] = useState<MealParty[]>([]);
  const [revision, setRevision] = useState(0); const [notice, setNotice] = useState('');
  const [detailId, setDetailId] = useState<string | null>(null);
  const [createOpen, setCreateOpen] = useState(false); const [inbox, setInbox] = useState(false);

  const page = useResource(useCallback((signal: AbortSignal) => api.parties(filters.canteen, offset, signal,
    { scope, state: history ? 'history' : 'upcoming', date: filters.date, meal: filters.meal }), [api, filters, offset, scope, history]), { revision, retainData: true });
  const overview = useResource(useCallback((signal: AbortSignal) => api.partyOverview(signal), [api]), { revision, retainData: true });
  useEffect(() => { if (page.data) setItems(previous => offset === 0 ? page.data!.items : [...previous.filter(p => !page.data!.items.some(n => n.id === p.id)), ...page.data!.items]); }, [page.data, offset]);
  useEffect(() => { if (!notice) return; const timer = setTimeout(() => setNotice(''), 4000); return () => clearTimeout(timer); }, [notice]);
  useFocusEffect(useCallback(() => { setOffset(0); setRevision(v => v + 1); }, []));
  const refresh = () => { setOffset(0); setRevision(v => v + 1); };
  const reset = (next: () => void) => { next(); setOffset(0); setItems([]); };
  const pinned = overview.data?.next_meal;
  const filterCount = activeFilterCount(filters);
  const empty = !page.loading && !page.error && page.data && items.length === 0;

  return <Screen maxWidth={1080}>
    <PageHeader title="Table" action={<View style={layout.row}>
      <IconButton title="Find a meal buddy" name="heart-outline" onPress={() => router.push('/match')} />
      <IconButton title="Inbox" name="chatbubbles-outline" onPress={() => setInbox(true)} />
      <NotificationBell />
    </View>} />
    <View testID="table-club-board" style={{ backgroundColor: colors.surface, borderWidth: 1, borderColor: colors.border, borderRadius: 28, overflow: 'hidden' }}>
      <View style={{ padding: 20, gap: 16 }}>
        <View style={layout.between}>
          <Text style={[layout.heading, { fontSize: 27, flex: 1, minWidth: 140 }]}>{scope === 'explore' ? 'A seat for you' : 'Your tables'}</Text>
          <BiteButton title="Open a table" variant="primary" onPress={() => setCreateOpen(true)} />
        </View>
        {pinned && <Pressable accessibilityRole="button" accessibilityLabel={'Your next meal: ' + pinned.title + '. Open lobby'} onPress={() => setDetailId(pinned.id)}
          style={({ pressed }) => ({ borderRadius: 18, padding: 16, gap: 4, backgroundColor: pressed ? colors.neutral : colors.background, borderWidth: 1, borderColor: colors.border })}>
          <View style={layout.between}>
            <Text style={{ fontFamily: typography.bodyBold, color: colors.terracotta, fontSize: 12, letterSpacing: 0.6 }}>YOUR NEXT MEAL · {relativeTime(pinned.scheduled_at).toUpperCase()}</Text>
            <BiteIcon name="arrow-forward-outline" size={18} color={colors.primary} />
          </View>
          <Text style={layout.heading}>{pinned.title}</Text>
          <Text style={layout.small}>{pinned.canteen_name} · {dayAndTime(pinned.scheduled_at)} · {pinned.member_count}/{pinned.capacity} people</Text>
        </Pressable>}
        {overview.error && <BiteError message={overview.error} retry={overview.reload} />}
      </View>
      <ClubTabs items={[{ id: 'explore', label: 'Explore' }, { id: 'mine', label: 'My plans' }]} value={scope}
        onChange={value => reset(() => { setScope(value); setHistory(false); setFilters(noFilters); })} />
      <View style={{ paddingHorizontal: 20, paddingTop: 4 }}>
        <View style={layout.between}>
          <View style={layout.row}>
            <ClubAction title={filterCount ? `Filters · ${filterCount}` : 'Filters'} icon="options-outline" onPress={() => setFilterOpen(true)} />
            {scope === 'mine' && <ClubAction title={history ? 'Upcoming' : 'Past and cancelled'} icon="time-outline" onPress={() => reset(() => { setHistory(v => !v); setFilters(f => ({ ...f, date: undefined })); })} />}
          </View>
          <IconButton title="Refresh tables" name="refresh-outline" disabled={page.loading} onPress={refresh} />
        </View>
        {!!notice && <Text accessibilityLiveRegion="polite" style={[layout.subtitle, { paddingVertical: 8, color: colors.primary }]}>{notice}</Text>}
        {page.loading && items.length === 0 && <BiteLoadingState />}
        {page.error && <BiteError message={page.error} retry={page.reload} />}
        {empty && <BiteEmptyState
          title={scope === 'mine' ? history ? 'No past tables yet' : 'Your next meal starts here' : filterCount ? 'No tables with these filters' : 'No open tables right now'}
          message={scope === 'mine' ? 'Browse Explore or open a table to make a plan.' : 'Open your own table — classmates can join you.'} />}
      </View>
      {items.map(p => <TableCard key={p.id} party={p} onPress={() => setDetailId(p.id)} />)}
      {page.data?.next_offset != null && <View style={{ padding: 16, alignItems: 'center', borderTopWidth: 1, borderColor: colors.border }}>
        <BiteButton title={page.loading ? 'Loading…' : 'Load more tables'} disabled={page.loading} onPress={() => setOffset(page.data!.next_offset!)} />
      </View>}
    </View>
    <TableDetails partyId={detailId} onClose={() => setDetailId(null)} onChanged={(message, action) => {
      setNotice(message); refresh();
      if (action === 'join' && scope !== 'mine') reset(() => { setScope('mine'); setHistory(false); setFilters(noFilters); });
      if (action === 'leave' || action === 'cancel') setDetailId(null);
    }} />
    <FilterSheet visible={filterOpen} history={history} value={filters} onClose={() => setFilterOpen(false)} onChange={f => reset(() => setFilters(f))} />
    <CreateTableSheet visible={createOpen} onClose={() => setCreateOpen(false)} onCreated={party => {
      setCreateOpen(false); reset(() => { setScope('mine'); setHistory(false); setFilters(noFilters); });
      setRevision(v => v + 1); setDetailId(party.id); setNotice('Your table is open. Classmates can join from Explore.');
    }} />
    <InboxSheet visible={inbox} onClose={() => setInbox(false)} />
  </Screen>;
}
