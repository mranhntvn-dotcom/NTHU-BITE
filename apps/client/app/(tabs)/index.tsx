import { useCallback, useState } from 'react';
import { Text, View } from 'react-native';
import type { Diet, DishFilters } from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { DishCard } from '../../src/components/DishCard';
import {
  BiteButton, BiteEmptyState, BiteError, BiteInput, BiteLoadingState, Screen, layout,
} from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { wholeTwd } from '../../src/validation.ts';

export default function DiscoverScreen() {
  const { api, state } = useAuth();
  const [search, setSearch] = useState('');
  const [maxPrice, setMaxPrice] = useState('');
  const [diet, setDiet] = useState<Diet>('any');
  const [canteenId, setCanteenId] = useState<number | undefined>();
  const [filters, setFilters] = useState<DishFilters>({});
  const [offset, setOffset] = useState(0);
  const [filterError, setFilterError] = useState<string | null>(null);
  const loadCanteens = useCallback((signal: AbortSignal) => api.canteens(signal), [api]);
  const loadDishes = useCallback((signal: AbortSignal) =>
    api.dishes({ ...filters, offset, limit: 20 }, signal), [api, filters, offset]);
  const canteens = useResource(loadCanteens);
  const dishes = useResource(loadDishes);

  function applyFilters() {
    try {
      const price = wholeTwd(maxPrice, true);
      setFilterError(null);
      setOffset(0);
      setFilters({ q: search.trim(), diet, canteen_id: canteenId, max_price_twd: price });
    } catch (reason) { setFilterError(reason instanceof Error ? reason.message : 'Invalid filter.'); }
  }

  return <Screen>
    <Text style={layout.small}>NTHU BITE · DISCOVER</Text>
    <Text style={layout.title}>What sounds good,{ '\n' }{state.user?.display_name}?</Text>
    <Text style={layout.subtitle}>Explore meals and prices from your local catalog.</Text>
    <BiteInput label="Search dishes or canteens" value={search} onChangeText={setSearch}
      maxLength={100} onSubmitEditing={applyFilters} returnKeyType="search" />
    <BiteInput label="Maximum price per dish (TWD, optional)" value={maxPrice}
      onChangeText={setMaxPrice} keyboardType="number-pad" maxLength={4} />
    <Text style={layout.heading}>Diet</Text>
    <View style={layout.row}>{(['any', 'vegetarian', 'vegan'] as const).map(value =>
      <BiteButton key={value} title={value === 'any' ? 'Any diet' : value}
        selected={diet === value} onPress={() => setDiet(value)} />)}</View>
    <Text style={layout.heading}>Canteen</Text>
    {canteens.loading && <BiteLoadingState />}
    {canteens.error && <BiteError message={canteens.error} retry={canteens.reload} />}
    <View style={layout.row}>
      <BiteButton title="All canteens" selected={canteenId === undefined} onPress={() => setCanteenId(undefined)} />
      {canteens.data?.map(canteen => <BiteButton key={canteen.id} title={canteen.name}
        selected={canteenId === canteen.id} onPress={() => setCanteenId(canteen.id)} />)}
    </View>
    {filterError && <BiteError message={filterError} />}
    <BiteButton title="Apply filters" onPress={applyFilters} disabled={dishes.loading} />
    {dishes.loading && <BiteLoadingState />}
    {dishes.error && <BiteError message={dishes.error} retry={dishes.reload} />}
    {dishes.data && <>
      <Text style={layout.heading}>{dishes.data.total} matching dishes</Text>
      {dishes.data.items.map(dish => <DishCard key={dish.id} dish={dish} />)}
      {dishes.data.items.length === 0 && <BiteEmptyState title="No dishes to show"
        message={canteens.data?.length === 0
          ? 'No food dataset has been supplied yet. Your local catalog is empty.'
          : 'Try a different search, canteen, diet or price limit.'} />}
      <View style={layout.row}>
        <BiteButton title="Previous page" disabled={offset === 0 || dishes.loading}
          onPress={() => setOffset(value => Math.max(0, value - 20))} />
        <BiteButton title="Next page" disabled={offset + 20 >= dishes.data.total || dishes.loading}
          onPress={() => setOffset(value => value + 20)} />
      </View>
    </>}
  </Screen>;
}
