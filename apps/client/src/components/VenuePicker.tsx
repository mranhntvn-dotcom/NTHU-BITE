import { useCallback, useState } from 'react';
import { Image, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { SHOP_PHOTOS } from '../catalogPhotos';
import { shopHoursLine } from './MealFinder';
import { useResource } from '../hooks/useResource';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, layout } from './ui';

export function VenuePicker({ selected, onSelect, gpsOnly = false, optional = false, disabled = false }: {
  selected: number | undefined; onSelect: (id: number | undefined) => void;
  gpsOnly?: boolean; optional?: boolean; disabled?: boolean;
}) {
  const { api } = useAuth();
  const [query, setQuery] = useState('');
  const load = useCallback((signal: AbortSignal) => api.canteens(signal), [api]);
  const venues = useResource(load);
  return <View style={{ gap: 8 }}>
    <Text style={layout.heading}>{optional ? 'Canteen (optional)' : 'Choose a canteen'}</Text>
    <BiteInput label="Find canteen" value={query} onChangeText={setQuery} editable={!disabled} />
    {venues.loading && <BiteLoadingState />}
    {venues.error && <BiteError message={venues.error} retry={venues.reload} />}
    {optional && <BiteButton title="No canteen" selected={selected === undefined} disabled={disabled}
      onPress={() => onSelect(undefined)} />}
    {venues.data?.filter(v => v.name.toLowerCase().includes(query.toLowerCase())).map(v =>
      <BiteButton key={v.id} title={v.name + (gpsOnly && !v.gps_enabled ? ' · GPS area not configured' : '')}
        selected={v.id === selected} disabled={disabled || (gpsOnly && !v.gps_enabled)} onPress={() => onSelect(v.id)} />)}
    {venues.data?.length === 0 && <Text style={layout.small}>No canteens in the local catalog yet.</Text>}
    {gpsOnly && venues.data && !venues.data.some(v => v.gps_enabled) &&
      <Text style={layout.subtitle}>No canteen is ready for GPS check-in yet. A configured canteen is required to invite a meal.</Text>}
  </View>;
}

export function ShopPicker({ canteenId, selected, onSelect, disabled = false }: {
  canteenId: number; selected?: number; onSelect: (id: number) => void; disabled?: boolean;
}) {
  const { api } = useAuth();
  const load = useCallback((signal: AbortSignal) => api.shops(canteenId, signal), [api, canteenId]);
  const shops = useResource(load);
  return <View style={{ gap: 8 }}>
    {shops.loading && <BiteLoadingState />}
    {shops.error && <BiteError message={shops.error} retry={shops.reload} />}
    {shops.data?.map(shop => <View key={shop.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
      {SHOP_PHOTOS[shop.id] && <Image source={SHOP_PHOTOS[shop.id]} accessible={false} resizeMode="cover"
        style={{ width: 72, height: 48, borderRadius: 8 }} />}
      <View style={{ flex: 1, gap: 2 }}><BiteButton title={shop.name} selected={shop.id === selected}
        disabled={disabled} onPress={() => onSelect(shop.id)} />
        {shopHoursLine(shop) && <Text style={layout.small}>{shopHoursLine(shop)}</Text>}</View>
    </View>)}
    {shops.data?.length === 0 && <Text style={layout.small}>No shops listed for this canteen yet. You can leave this empty.</Text>}
  </View>;
}
