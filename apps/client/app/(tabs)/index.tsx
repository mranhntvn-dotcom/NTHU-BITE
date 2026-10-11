import { useLocalSearchParams } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Text, View, useWindowDimensions } from 'react-native';
import type { Diet, DishFilters } from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { DishCard } from '../../src/components/DishCard';
import {
  BiteButton, BiteEmptyState, BiteError, BiteInput, BiteLoadingState, IconButton, PageHeader, Screen, layout,
} from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { wholeTwd } from '../../src/validation.ts';

export default function DiscoverScreen() {
  const { api } = useAuth();
  const { width } = useWindowDimensions();
  const params = useLocalSearchParams<{ canteenId?: string }>();
  const [search, setSearch] = useState('');
  const [maxPrice, setMaxPrice] = useState('');
  const [diet, setDiet] = useState<Diet>('any');
  const [canteenId, setCanteenId] = useState<number | undefined>();
  const [filters, setFilters] = useState<DishFilters>({});
  const [showFilters, setShowFilters] = useState(false);
  const [offset, setOffset] = useState(0);
  const [filterError, setFilterError] = useState<string | null>(null);
  const loadCanteens = useCallback((signal: AbortSignal) => api.canteens(signal), [api]);
  const loadDishes = useCallback((signal: AbortSignal) =>
    api.dishes({ ...filters, offset, limit: 20 }, signal), [api, filters, offset]);
  const canteens = useResource(loadCanteens);
  const dishes = useResource(loadDishes);
  useEffect(() => {
    if (typeof params.canteenId === 'string' && /^[1-9][0-9]*$/.test(params.canteenId)) {
      const id = Number(params.canteenId);
      setCanteenId(id); setSearch(''); setDiet('any'); setMaxPrice(''); setOffset(0);
      setFilters({ canteen_id: id });
    }
  }, [params.canteenId]);
  const pending = search.trim() !== (filters.q ?? '') || diet !== (filters.diet ?? 'any') ||
    canteenId !== filters.canteen_id || maxPrice !== String(filters.max_price_twd ?? '');

  function applyFilters() {
    try {
      const price = wholeTwd(maxPrice, true);
      setFilterError(null);
      setOffset(0);
      setFilters({ q: search.trim(), diet, canteen_id: canteenId, max_price_twd: price });
    } catch (reason) { setFilterError(reason instanceof Error ? reason.message : 'Invalid filter.'); }
  }
  function reset() {
    setSearch(''); setMaxPrice(''); setDiet('any'); setCanteenId(undefined);
    setFilters({}); setOffset(0); setFilterError(null);
  }

  return <Screen wide>
    <PageHeader title="Discover" />
    <View style={layout.section}>
      <BiteInput label="Search dishes or canteens" value={search} onChangeText={setSearch}
        placeholder="Rice, noodles, something comforting…" maxLength={100}
        onSubmitEditing={applyFilters} returnKeyType="search" />
      <View style={layout.row}>
        <BiteButton title="Search meals" variant="primary" onPress={applyFilters} disabled={dishes.loading} />
        <BiteButton title={showFilters ? 'Hide filters' : 'Show filters'}
          onPress={() => setShowFilters(value => !value)} />
        <IconButton title="Clear filters" name="close-outline" onPress={reset} disabled={dishes.loading} />
      </View>
      {showFilters && <View style={layout.section}>
        <BiteInput label="Maximum price per dish (TWD, optional)" value={maxPrice}
          onChangeText={setMaxPrice} keyboardType="number-pad" maxLength={4} />
        <Text style={layout.heading}>Diet</Text>
        <View style={layout.row}>{(['any', 'vegetarian', 'vegan'] as const).map(value =>
          <BiteButton key={value} title={value === 'any' ? 'Any diet' :
            value.charAt(0).toUpperCase() + value.slice(1)}
            selected={diet === value} onPress={() => setDiet(value)} />)}</View>
        <Text style={layout.heading}>Canteen</Text>
        {canteens.loading && <BiteLoadingState />}
        {canteens.error && <BiteError message={canteens.error} retry={canteens.reload} />}
        <View style={layout.row}>
          <BiteButton title="All canteens" selected={canteenId === undefined}
            onPress={() => setCanteenId(undefined)} />
          {canteens.data?.map(canteen => <BiteButton key={canteen.id} title={canteen.name}
            selected={canteenId === canteen.id} onPress={() => setCanteenId(canteen.id)} />)}
        </View>
        <BiteButton title="Apply filters" variant="primary" onPress={applyFilters} disabled={dishes.loading} />
      </View>}
      {pending && <Text style={layout.small} accessibilityLiveRegion="polite">
        Filter changes are ready. Search meals or apply filters to update results.
      </Text>}
      {filterError && <BiteError message={filterError} />}
    </View>
    {dishes.loading && <BiteLoadingState />}
    {dishes.error && <BiteError message={dishes.error} retry={dishes.reload} />}
    {dishes.data && <>
      <Text style={layout.heading}>{dishes.data.total} matching dishes</Text>
      {dishes.data.items.some(dish => dish.is_demo) && <Text style={layout.small}>
        DEMO menu · invented dishes and prices.
      </Text>}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4 }}>
        {dishes.data.items.map(dish => <View key={dish.id} style={{
          width: width >= 700 ? '32.5%' : '49%',
          paddingBottom: 16,
        }}><DishCard dish={dish} /></View>)}
      </View>
      {dishes.data.items.length === 0 && <BiteEmptyState title="No dishes to show"
        message={canteens.data?.length === 0 ? 'Your local catalog is empty. Import a supplied or labeled demo catalog to get started.' :
          'Try a different search, canteen, diet or price limit.'} />}
      {dishes.data.total > 20 && <View style={layout.row}>
        <BiteButton title="Previous page" disabled={offset === 0 || dishes.loading}
          onPress={() => setOffset(value => Math.max(0, value - 20))} />
        <BiteButton title="Next page" disabled={offset + 20 >= dishes.data.total || dishes.loading}
          onPress={() => setOffset(value => value + 20)} />
      </View>}
    </>}
  </Screen>;
}
