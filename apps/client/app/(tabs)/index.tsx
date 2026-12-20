import { useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Pressable, ScrollView, Text, View, useWindowDimensions } from 'react-native';
import type { Diet, DishFilters, PreferenceTag, SortOption } from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { DiscoverTables, PassportCard } from '../../src/components/DiscoverTables';
import { RightNow } from '../../src/components/RightNow';
import { brutal, colors, typography } from '../../src/components/tokens';
import { MotionView } from '../../src/motion/MotionView';
import { DishCard } from '../../src/components/DishCard';
import { BibiSearch } from '../../src/components/BibiSearch';
import { CampusMap } from '../../src/components/CampusMap';
import { TodayQuests } from '../../src/progress/TodayQuests';
import {
  BiteButton, BiteChip, BiteEmptyState, BiteError, BiteInput, BiteLoadingState, Reveal, Screen, layout,
} from '../../src/components/ui';
import { toast } from '../../src/components/Toast';
import { ChatButton } from '../../src/chat/ChatButton';
import { useResource } from '../../src/hooks/useResource';
import { TutorialTarget } from '../../src/tutorial/TutorialProvider';
import { wholeTwd } from '../../src/validation.ts';

const dishCategories: { label: string; value: PreferenceTag }[] = [
  { label: 'Rice', value: 'rice' },
  { label: 'Noodles', value: 'noodles' },
  { label: 'Soup', value: 'soup' },
];

const moodCategories: { label: string; value: PreferenceTag }[] = [
  { label: 'Light', value: 'light' },
  { label: 'Comfort', value: 'comfort' },
];

/** Greeting and meal window in Taiwan time; the windows match the Table time slots. */
function mealWindow(now = new Date()) {
  const parts = new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Taipei', weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: 'numeric', hour12: false })
    .formatToParts(now);
  const get = (type: string) => parts.find(p => p.type === type)?.value ?? '';
  const minutes = Number(get('hour')) % 24 * 60 + Number(get('minute'));
  const day = `${get('weekday')} ${get('day')} ${get('month')}`.toUpperCase();
  if (minutes >= 660 && minutes <= 810) return { greeting: 'Lunch time', label: day + ' · LUNCH WINDOW 11:00–13:30' };
  if (minutes >= 1020 && minutes <= 1200) return { greeting: 'Dinner time', label: day + ' · DINNER WINDOW 17:00–20:00' };
  if (minutes < 660) return { greeting: 'Morning', label: day + ' · LUNCH OPENS 11:00' };
  if (minutes < 1020) return { greeting: 'Snack o’clock', label: day + ' · DINNER OPENS 17:00' };
  return { greeting: 'Still hungry', label: day + ' · PLAN TOMORROW' };
}

/** Level and today's quest count; opens the Club Pass. */
function QuestChip() {
  const { api } = useAuth(); const router = useRouter();
  const { width } = useWindowDimensions();
  const desktop = width >= 1040;
  const me = useResource(useCallback((s: AbortSignal) => api.progressMe(s), [api]));
  const quests = useResource(useCallback((s: AbortSignal) => api.quests(s), [api]));
  if (!me.data || !quests.data) return null;
  const done = quests.data.daily.filter(q => q.status !== 'active').length;
  return <Pressable accessibilityRole="button" accessibilityLabel={`Level ${me.data.level}, ${done} of ${quests.data.daily.length} quests done. Open Club Pass`}
    onPress={() => router.push('/progress')}
    style={({ pressed }) => ({ paddingHorizontal: desktop ? 14 : 10, paddingVertical: desktop ? 10 : 7, borderRadius: 999, ...brutal.slab(3, pressed ? colors.neutral : colors.surface) })}>
    <Text style={{ fontFamily: typography.monoBold, fontSize: desktop ? 13 : 11, color: colors.text }}>LV {me.data.level} · {done}/{quests.data.daily.length} QUESTS</Text>
  </Pressable>;
}

const sortOptions: { label: string; value: SortOption }[] = [
  { label: 'Default', value: 'id' },
  { label: 'Price: Low–High', value: 'price_asc' },
  { label: 'Price: High–Low', value: 'price_desc' },
  { label: 'Name: A–Z', value: 'name' },
];

export default function DiscoverScreen() {
  const { api, state } = useAuth();
  const { width } = useWindowDimensions();
  const params = useLocalSearchParams<{ canteenId?: string }>();
  const [search, setSearch] = useState('');
  const [minPrice, setMinPrice] = useState('');
  const [maxPrice, setMaxPrice] = useState('');
  const [diet, setDiet] = useState<Diet>('any');
  const [tag, setTag] = useState<PreferenceTag | undefined>();
  const [sortBy, setSortBy] = useState<SortOption>('id');
  const [canteenId, setCanteenId] = useState<number | undefined>();
  const [filters, setFilters] = useState<DishFilters>({});
  const [showFilters, setShowFilters] = useState(false);
  const [showMap, setShowMap] = useState(false);
  const [offset, setOffset] = useState(0);
  const [filterError, setFilterError] = useState<string | null>(null);
  const loadCanteens = useCallback((signal: AbortSignal) => api.canteens(signal), [api]);
  const loadDishes = useCallback((signal: AbortSignal) =>
    api.dishes({ ...filters, offset, limit: 20 }, signal), [api, filters, offset]);
  const canteens = useResource(loadCanteens);
  // Keep the current grid while a new filter loads, with a short floor so the swap reads as a transition.
  const dishes = useResource(loadDishes, { retainData: true, minDelayMs: 450 });
  // After the user applies filters, confirm the new count and bring the results into view.
  const applied = useRef(false); const [shown, setShown] = useState(0);
  useEffect(() => {
    if (!applied.current || !dishes.data) return;
    applied.current = false;
    toast(dishes.data.total === 1 ? '1 dish matches.' : `${dishes.data.total} dishes match.`);
  }, [dishes.data]);

  useEffect(() => {
    if (typeof params.canteenId === 'string' && /^[1-9][0-9]*$/.test(params.canteenId)) {
      const id = Number(params.canteenId);
      setCanteenId(id); setSearch(''); setDiet('any'); setMinPrice(''); setMaxPrice('');
      setTag(undefined); setSortBy('id'); setOffset(0);
      setFilters({ canteen_id: id });
    }
  }, [params.canteenId]);

  const pending = search.trim() !== (filters.q ?? '') || diet !== (filters.diet ?? 'any') ||
    canteenId !== filters.canteen_id || minPrice !== String(filters.min_price_twd ?? '') ||
    maxPrice !== String(filters.max_price_twd ?? '') || tag !== filters.tag ||
    sortBy !== (filters.sort_by ?? 'id');

  function applyFilters(overrides?: Partial<DishFilters>) {
    try {
      const min = wholeTwd(minPrice, true);
      const max = wholeTwd(maxPrice, true);
      if (min !== undefined && max !== undefined && min > max) {
        throw new Error('Minimum price cannot exceed maximum price.');
      }
      setFilterError(null);
      setOffset(0);
      const nextFilters: DishFilters = {
        q: search.trim(),
        diet,
        canteen_id: canteenId,
        min_price_twd: min,
        max_price_twd: max,
        tag,
        sort_by: sortBy,
        ...overrides,
      };
      setTag(nextFilters.tag);
      setSortBy(nextFilters.sort_by ?? 'id');
      applied.current = true; setShown(v => v + 1);
      setFilters(nextFilters);
    } catch (reason) {
      setFilterError(reason instanceof Error ? reason.message : 'Invalid filter.');
    }
  }

  function toggleTag(category: PreferenceTag) {
    const nextTag = tag === category ? undefined : category;
    applyFilters({ tag: nextTag });
  }

  function selectSort(option: SortOption) {
    applyFilters({ sort_by: option });
  }

  function reset() {
    setSearch(''); setMinPrice(''); setMaxPrice(''); setDiet('any');
    setTag(undefined); setSortBy('id'); setCanteenId(undefined);
    applied.current = true; setShown(v => v + 1); setFilters({}); setOffset(0); setFilterError(null);
  }

  const desktop = width >= 1040;
  const upTo100 = filters.max_price_twd === 100;
  const window = mealWindow();
  const name = state.user?.display_name?.split(' ')[0];
  return <Screen wide>
    {desktop ? (
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'flex-end', gap: 12 }}>
        <View style={{ gap: 4, flexShrink: 1 }}>
          <Text style={{ fontFamily: typography.mono, fontSize: 12, letterSpacing: 2, color: colors.text }}>{window.label}</Text>
          <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, color: colors.text,
            fontSize: 44, lineHeight: 48 }}>{window.greeting}{name ? `, ${name}` : ''}?</Text>
        </View>
        <View style={layout.row}><ChatButton /><QuestChip /></View>
      </View>
    ) : (
      <View style={{ gap: 6 }}>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
          <Text style={{ fontFamily: typography.mono, fontSize: 11, letterSpacing: 1.5, color: colors.text, flexShrink: 1, minWidth: 0 }}>{window.label}</Text>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}><ChatButton /><QuestChip /></View>
        </View>
        <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, color: colors.text,
          fontSize: 26, lineHeight: 30 }}>{window.greeting}{name ? `, ${name}` : ''}?</Text>
      </View>
    )}
    <TutorialTarget id="bibi"><BibiSearch /></TutorialTarget>
    <View style={{ flexDirection: desktop ? 'row' : 'column', gap: desktop ? 28 : 12, alignItems: 'flex-start' }}>
      <View style={{ flex: desktop ? 2 : undefined, width: desktop ? undefined : '100%', minWidth: 0, gap: desktop ? 16 : 8 }}>
        {desktop ? <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', width: '100%', gap: 6 }}>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ flex: 1, minWidth: 0 }}
            contentContainerStyle={{ flexDirection: 'row', alignItems: 'center', gap: 5 }}>
            <BiteChip label="All" selected={tag === undefined} onPress={() => applyFilters({ tag: undefined })} />
            {dishCategories.map(cat => <BiteChip key={cat.value} label={cat.label} selected={tag === cat.value}
              onPress={() => toggleTag(cat.value)} />)}
            <View style={{ width: 1, height: 20, backgroundColor: colors.border, opacity: 0.25, marginHorizontal: 2 }} />
            {moodCategories.map(cat => <BiteChip key={cat.value} label={cat.label} selected={tag === cat.value}
              onPress={() => toggleTag(cat.value)} />)}
            <BiteChip label="Up to NT$ 100" selected={upTo100} tone={colors.background}
              onPress={() => { setMaxPrice(upTo100 ? '' : '100'); applyFilters({ max_price_twd: upTo100 ? undefined : 100 }); }} />
          </ScrollView>
          <BiteChip label={showFilters ? 'Hide filters' : 'Filters · Sort'} selected={showFilters} tone={colors.neutral}
            onPress={() => setShowFilters(value => !value)} />
        </View> : <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -14 }}
          contentContainerStyle={{ gap: 6, paddingHorizontal: 14, paddingVertical: 2, alignItems: 'center' }}>
            <BiteChip label="All" compact selected={tag === undefined} onPress={() => applyFilters({ tag: undefined })} />
            {dishCategories.map(cat => <BiteChip key={cat.value} compact label={cat.label} selected={tag === cat.value}
              onPress={() => toggleTag(cat.value)} />)}
            <View style={{ width: 1, height: 18, backgroundColor: colors.border, opacity: 0.25, marginHorizontal: 2 }} />
            {moodCategories.map(cat => <BiteChip key={cat.value} compact label={cat.label} selected={tag === cat.value}
              onPress={() => toggleTag(cat.value)} />)}
            <BiteChip label="Up to NT$ 100" compact selected={upTo100} tone={colors.background}
              onPress={() => { setMaxPrice(upTo100 ? '' : '100'); applyFilters({ max_price_twd: upTo100 ? undefined : 100 }); }} />
            <View style={{ width: 1, height: 18, backgroundColor: colors.border, opacity: 0.25, marginHorizontal: 2 }} />
            <BiteChip label={showFilters ? 'Hide filters' : 'Filters · Sort'} compact selected={showFilters} tone={colors.neutral}
              onPress={() => setShowFilters(value => !value)} />
        </ScrollView>}
        {showFilters && <Reveal><MotionView variant="reveal" style={{ gap: 16, padding: 18,
          ...brutal.slab(4), borderRadius: brutal.radius.card }}>
          <BiteInput label="Search dishes or canteens" value={search} onChangeText={setSearch}
            placeholder="Rice, noodles, something comforting…" maxLength={100}
            onSubmitEditing={() => applyFilters()} returnKeyType="search" />
          <View style={{ flexDirection: 'row', gap: 12 }}>
            <View style={{ flex: 1, minWidth: 0 }}><BiteInput label="Min price (TWD)" value={minPrice}
              onChangeText={setMinPrice} keyboardType="number-pad" maxLength={4} /></View>
            <View style={{ flex: 1, minWidth: 0 }}><BiteInput label="Max price (TWD)" value={maxPrice}
              onChangeText={setMaxPrice} keyboardType="number-pad" maxLength={4} /></View>
          </View>
          <Text style={layout.heading}>Diet</Text>
          <View style={layout.row}>{(['any', 'vegetarian', 'vegan'] as const).map(value =>
            <BiteButton key={value} title={value === 'any' ? 'Any diet' :
              value.charAt(0).toUpperCase() + value.slice(1)}
              selected={diet === value} onPress={() => setDiet(value)} />)}</View>
          <Text style={layout.heading}>Canteen</Text>
          {canteens.loading && <BiteLoadingState />}
          {canteens.error && <BiteError message={canteens.error} retry={canteens.reload} />}
          <View style={layout.row}>
            <BiteButton title="All canteens" selected={canteenId === undefined} onPress={() => setCanteenId(undefined)} />
            {canteens.data?.map(canteen => <BiteButton key={canteen.id} title={canteen.name}
              selected={canteenId === canteen.id} onPress={() => setCanteenId(canteen.id)} />)}
          </View>
          <Text style={layout.heading}>Sort by</Text>
          <View style={layout.row}>{sortOptions.map(option => <BiteButton key={option.value} title={option.label}
            selected={sortBy === option.value} onPress={() => selectSort(option.value)} />)}</View>
          <View style={layout.row}>
            <BiteButton title="Search meals" variant="primary" onPress={() => applyFilters()} disabled={dishes.loading} />
            <BiteButton title="Clear filters" onPress={reset} disabled={dishes.loading} />
          </View>
          {pending && <Text style={layout.small} accessibilityLiveRegion="polite">Apply your changes to update the menu.</Text>}
        </MotionView></Reveal>}
        <Reveal trigger={shown} />
        {filterError && <Reveal><BiteError message={filterError} /></Reveal>}
        {dishes.loading && !dishes.data && <MenuSkeleton columns={desktop || width >= 650 ? 3 : 2} />}
        {dishes.error && <BiteError message={dishes.error} retry={dishes.reload} />}
        {dishes.data && <>
          <View style={layout.between}>
            <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, fontSize: desktop ? 30 : 22, color: colors.text }}>Today’s menu</Text>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
              {dishes.loading ? <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }} accessibilityLiveRegion="polite">
                <ActivityIndicator size="small" color={colors.primary} />
                <Text style={{ fontFamily: typography.mono, fontSize: 12, color: colors.text }}>FINDING DISHES…</Text>
              </View> : <Text style={{ fontFamily: typography.mono, fontSize: 12, color: colors.text }}>
                {dishes.data.total} {dishes.data.total === 1 ? 'DISH' : 'DISHES'} · {(sortOptions.find(o => o.value === (filters.sort_by ?? 'id'))?.label ?? 'Default').toUpperCase()}</Text>}
              <BiteChip label={showMap ? 'Hide map' : 'Campus map'} compact={!desktop} selected={showMap} tone={colors.neutral}
                onPress={() => setShowMap(value => !value)} />
              {!!Object.values(filters).filter(value => value !== undefined && value !== '' && value !== 'any' && value !== 'id').length &&
                <BiteButton title="Reset menu" onPress={reset} />}
            </View>
          </View>
          {showMap && <Reveal><MotionView variant="reveal">
            <CampusMap
              canteens={canteens.data ?? []}
              activeCanteenId={filters.canteen_id}
              onSelectCanteen={id => { setCanteenId(id); applyFilters({ canteen_id: id }); }}
              onResetCanteen={() => { setCanteenId(undefined); applyFilters({ canteen_id: undefined }); }}
            />
          </MotionView></Reveal>}
          {dishes.data.items.some(dish => dish.is_demo) && <Text style={layout.small}>DEMO menu · invented dishes and prices.</Text>}
          <View pointerEvents={dishes.loading ? 'none' : 'auto'} accessibilityState={{ busy: dishes.loading }}
            style={{ flexDirection: 'row', flexWrap: 'wrap', gap: desktop ? 16 : 10, opacity: dishes.loading ? 0.4 : 1 }}>
            {dishes.data.items.map((dish, index) => <View key={dish.id} style={{
              width: desktop ? '31.5%' : width >= 650 ? '31%' : '48%', minWidth: 0,
            }}><DishCard dish={dish} compact={!desktop} enterKey={dishes.version} enterDelay={Math.min(index, 11) * 0.04} /></View>)}
          </View>
          {dishes.data.items.length === 0 && <BiteEmptyState title="No dishes to show"
            message={canteens.data?.length === 0 ? 'Your local catalog is empty. Import a supplied or labeled demo catalog to get started.' :
              'Try a different search, canteen, diet, category, or price range.'} />}
          {dishes.data.total > 20 && <View style={layout.row}>
            <BiteButton title="Previous page" disabled={offset === 0 || dishes.loading}
              onPress={() => setOffset(value => Math.max(0, value - 20))} />
            <Text style={layout.small}>Page {Math.floor(offset / 20) + 1} of {Math.ceil(dishes.data.total / 20)}</Text>
            <BiteButton title="Next page" disabled={offset + 20 >= dishes.data.total || dishes.loading}
              onPress={() => setOffset(value => value + 20)} />
          </View>}
        </>}
      </View>
      {desktop ? <View style={{ flex: 1, minWidth: 0, gap: 18 }}>
        <DiscoverTables />
        <TodayQuests variant="receipt" />
        <PassportCard />
      </View> : <View style={{ width: '100%', gap: 16, marginTop: 8 }}>
        <RightNow />
        <TodayQuests variant="receipt" />
        <PassportCard />
      </View>}
    </View>
  </Screen>;
}

/** Placeholder cards in the menu grid's shape, shown only before the first result arrives. */
function MenuSkeleton({ columns }: { columns: number }) {
  return <View accessibilityLabel="Loading dishes" accessibilityRole="progressbar"
    style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 16 }}>
    {Array.from({ length: columns * 2 }, (_, index) => <View key={index} style={{
      width: columns === 3 ? '31%' : '47.5%', height: 210, borderRadius: 16, borderWidth: 2,
      borderColor: colors.border, backgroundColor: colors.neutral, opacity: 0.5 + (index % 3) * 0.12 }} />)}
  </View>;
}
