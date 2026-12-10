import * as ImagePicker from 'expo-image-picker';
import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { ActivityIndicator, Image, Platform, Pressable, Text, View } from 'react-native';
import { ApiError } from '../api/client.ts';
import type { Canteen, Dish, Shop } from '../api/types.ts';
import type { ReceiptResult, VisionResult } from '../api/vision.ts';
import { useAuth } from '../auth/AuthProvider';
import { SHOP_PHOTOS } from '../catalogPhotos';
import { useResource } from '../hooks/useResource';
import { imageFitsUpload } from '../imagePolicy';
import { MotionView } from '../motion/MotionView';
import { BiteIcon } from './BiteIcon';
import { DishArt } from './DishArt';
import { brutal, colors, palette, typography } from './tokens';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, layout } from './ui';

const plain = (name: string) => name.replace(/^\[[^\]]+\]\s*/, '');
/** Catalog dish names start with "[Stall]"; a stall's dishes are found by that prefix. */
const stallKey = (shop: Shop) => '[' + shop.name.split(' · ')[0] + ']';
/** "2F · Open now · 11:00-14:00, 17:00-20:00" from the server's Taiwan-time status. */
export function shopHoursLine(shop: Shop) {
  const state = shop.open_now == null ? null : shop.open_now ? 'Open now' : 'Closed now';
  const hours = shop.today_hours === 'Closed today' ? 'Closed today' : shop.today_hours && `Today ${shop.today_hours}`;
  return [shop.floor, shop.today_hours === 'Closed today' ? null : state, hours].filter(Boolean).join(' · ') || undefined;
}
const floorRank = (shop: Shop) => shop.floor ? parseInt(shop.floor, 10) || 0 : 0;

/** Two ways to find what you ate: canteen -> stall -> dish, or a BITE Vision photo. */
export function MealFinder({ onPick, disabled = false }: { onPick: (dish: Dish) => void; disabled?: boolean }) {
  const [way, setWay] = useState<'canteen' | 'vision'>('canteen');
  const tab = (id: typeof way, title: string, icon: 'restaurant-outline' | 'camera-outline', note: string) => {
    const on = way === id;
    return <Pressable key={id} accessibilityRole="tab" accessibilityState={{ selected: on }} onPress={() => setWay(id)}
      style={{ flexGrow: 1, flexBasis: '45%', padding: 12, gap: 4, borderRadius: 14, ...brutal.slab(on ? 4 : 2, on ? palette.mint : colors.surface) }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
        <BiteIcon name={icon} size={18} color={on ? colors.onAccent : colors.text} />
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 15, color: on ? colors.onAccent : colors.text }}>{title}</Text>
      </View>
      <Text style={{ fontFamily: typography.body, fontSize: 12, color: on ? colors.onAccent : colors.secondary }}>{note}</Text>
    </Pressable>;
  };
  return <View style={{ gap: 14 }}>
    <View accessibilityRole="tablist" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
      {tab('canteen', 'Pick from a canteen', 'restaurant-outline', 'Canteen, then stall, then dish')}
      {tab('vision', 'BITE Vision', 'camera-outline', 'Snap your plate, confirm the dish')}
    </View>
    {way === 'canteen' ? <CanteenPath onPick={onPick} disabled={disabled} />
      : <VisionPath onPick={onPick} disabled={disabled} onFallback={() => setWay('canteen')} />}
  </View>;
}

function Row({ title, sub, subLines = 1, leading, onPress, disabled, delay = 0 }: {
  title: string; sub?: string; subLines?: number; leading?: ReactNode;
  onPress: () => void; disabled?: boolean; delay?: number;
}) {
  return <MotionView delay={delay}><Pressable accessibilityRole="button" accessibilityLabel={sub ? `${title}, ${sub}` : title}
    disabled={disabled} onPress={onPress}
    style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 12, padding: 10, borderRadius: 12,
      borderWidth: 2, borderColor: colors.ink, backgroundColor: pressed ? colors.neutral : colors.surface, opacity: disabled ? 0.5 : 1 })}>
    {leading}
    <View style={{ flex: 1, minWidth: 0 }}>
      <Text numberOfLines={2} style={{ fontFamily: typography.bodyBold, fontSize: 15, color: colors.text }}>{title}</Text>
      {sub && <Text numberOfLines={subLines} style={{ fontFamily: typography.mono, fontSize: 12, color: colors.secondary }}>{sub}</Text>}
    </View>
    <BiteIcon name="chevron-forward" size={18} color={colors.secondary} />
  </Pressable></MotionView>;
}

function Back({ title, onPress }: { title: string; onPress: () => void }) {
  return <View style={{ alignSelf: 'flex-start' }}><BiteButton title={'‹ ' + title} onPress={onPress} /></View>;
}

function CanteenPath({ onPick, disabled }: { onPick: (dish: Dish) => void; disabled: boolean }) {
  const { api } = useAuth();
  const [canteen, setCanteen] = useState<Canteen | null>(null);
  // 'all' lists the whole canteen: stalls are optional and older catalogs have none.
  const [shop, setShop] = useState<Shop | 'all' | null>(null);
  const [filter, setFilter] = useState('');
  const canteens = useResource(useCallback((signal: AbortSignal) => api.canteens(signal), [api]), { minDelayMs: 250 });
  const shops = useResource(useCallback((signal: AbortSignal) =>
    canteen ? api.shops(canteen.id, signal) : Promise.resolve([] as Shop[]), [api, canteen]), { minDelayMs: 250 });
  const dishes = useResource(useCallback(async (signal: AbortSignal) => {
    if (!canteen || !shop) return [] as Dish[];
    const found: Dish[] = [];
    // A stall can list more than one page of dishes (Sandwich Express has ~200).
    for (let offset = 0; offset < 400; offset += 100) {
      const page = await api.dishes({ canteen_id: canteen.id, q: shop === 'all' ? undefined : stallKey(shop), offset, limit: 100 }, signal);
      found.push(...page.items);
      if (found.length >= page.total) break;
    }
    return found;
  }, [api, canteen, shop]), { minDelayMs: 250 });

  if (!canteen) return <View style={{ gap: 8 }}>
    <Text style={layout.heading}>1 · Which canteen?</Text>
    {canteens.loading && <BiteLoadingState />}
    {canteens.error && <BiteError message={canteens.error} retry={canteens.reload} />}
    {canteens.data?.map((item, index) => <Row key={item.id} title={item.name} sub={item.area} disabled={disabled}
      delay={index * 0.05} onPress={() => { setCanteen(item); setShop(null); setFilter(''); }} />)}
  </View>;

  if (!shop) return <View style={{ gap: 8 }}>
    <Back title="Canteens" onPress={() => setCanteen(null)} />
    <Text style={layout.heading}>2 · Which stall at {canteen.name}?</Text>
    {shops.loading && <BiteLoadingState />}
    {shops.error && <BiteError message={shops.error} retry={shops.reload} />}
    {[...(shops.data ?? [])].sort((a, b) => floorRank(a) - floorRank(b) || a.id - b.id).map((item, index) => <Row key={item.id}
      title={item.name} sub={shopHoursLine(item)} disabled={disabled} delay={index * 0.04}
      leading={SHOP_PHOTOS[item.id] ? <Image source={SHOP_PHOTOS[item.id]} accessible={false} resizeMode="cover"
        style={{ width: 64, height: 44, borderRadius: 8 }} /> : <BiteIcon name="restaurant-outline" size={22} color={colors.secondary} />}
      onPress={() => { setShop(item); setFilter(''); }} />)}
    {shops.data && <Row title="All dishes at this canteen" sub="Browse or filter the full menu" disabled={disabled}
      leading={<BiteIcon name="grid-outline" size={22} color={colors.secondary} />} onPress={() => { setShop('all'); setFilter(''); }} />}
  </View>;

  const words = filter.trim().toLowerCase();
  const visible = (dishes.data ?? []).filter(item => !words || item.name.toLowerCase().includes(words));
  return <View style={{ gap: 8 }}>
    <Back title="Stalls" onPress={() => setShop(null)} />
    <Text style={layout.heading}>3 · What did you eat at {shop === 'all' ? canteen.name : shop.name}?</Text>
    {(shop === 'all' || (dishes.data?.length ?? 0) > 8) && <BiteInput label={shop === 'all' ? 'Filter the menu' : "Filter this stall's menu"} value={filter} onChangeText={setFilter} maxLength={60} />}
    {dishes.loading && <BiteLoadingState />}
    {dishes.error && <BiteError message={dishes.error} retry={dishes.reload} />}
    {visible.slice(0, 60).map((item, index) => <Row key={item.id} title={plain(item.name)} disabled={disabled}
      sub={`NT$ ${item.price_twd}${item.kcal != null ? ` · ${item.kcal} kcal` : ''}`} delay={Math.min(index, 10) * 0.03}
      leading={<DishArt dish={item} size={44} />} onPress={() => onPick(item)} />)}
    {visible.length > 60 && <Text style={layout.small}>Showing 60 of {visible.length}. Type to narrow the list.</Text>}
    {dishes.data && visible.length === 0 && <Text style={layout.small}>
      {dishes.data.length ? 'No dish matches that filter.' : 'No dishes listed for this stall yet.'}</Text>}
  </View>;
}

function VisionPath({ onPick, disabled, onFallback }: { onPick: (dish: Dish) => void; disabled: boolean; onFallback: () => void }) {
  const { api } = useAuth();
  const [photo, setPhoto] = useState<string | null>(null);
  const [mode, setMode] = useState<'dish' | 'receipt'>('dish');
  const [result, setResult] = useState<VisionResult | null>(null);
  const [receipt, setReceipt] = useState<ReceiptResult | null>(null);
  const [slow, setSlow] = useState(false);
  const [activity, setActivity] = useState<'picking' | 'scanning' | 'selecting' | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [unavailable, setUnavailable] = useState(false);
  const request = useRef<AbortController | null>(null);
  useEffect(() => () => {
    request.current?.abort();
    request.current = null;
  }, []);
  const busy = activity !== null;
  const isReceipt = mode === 'receipt';

  function begin(next: 'picking' | 'selecting') {
    if (disabled || request.current) return;
    const controller = new AbortController();
    request.current = controller;
    setActivity(next);
    setError(null);
    return controller;
  }

  function end(controller: AbortController) {
    if (request.current !== controller) return;
    request.current = null;
    setActivity(null);
  }

  async function pick(camera: boolean) {
    const controller = begin('picking');
    if (!controller) return;
    const { signal } = controller;
    let timer: ReturnType<typeof setTimeout> | undefined;
    try {
      const options: ImagePicker.ImagePickerOptions = { mediaTypes: ['images'], base64: true, quality: 0.6, exif: false };
      if (camera && Platform.OS !== 'web') {
        const permission = await ImagePicker.requestCameraPermissionsAsync();
        if (signal.aborted) return;
        if (!permission.granted) throw new Error('Allow camera access in Settings or choose a photo.');
      }
      const picked = camera ? await ImagePicker.launchCameraAsync(options) : await ImagePicker.launchImageLibraryAsync(options);
      if (picked.canceled || signal.aborted) return;
      const asset = picked.assets[0];
      setPhoto(null);
      setResult(null);
      setReceipt(null);
      setUnavailable(false);
      setSlow(false);
      if (!asset?.base64 || !imageFitsUpload(asset.base64)) throw new Error('Choose a JPEG, PNG or WebP photo up to 5 MB.');
      setPhoto(asset.uri);
      setActivity('scanning');
      if (isReceipt) {
        timer = setTimeout(() => { if (!signal.aborted) setSlow(true); }, 5000);
        const answer = await api.readReceipt(asset.base64, signal);
        if (!signal.aborted) setReceipt(answer);
      } else {
        const answer = await api.recognizeFood(asset.base64, signal);
        if (!signal.aborted) setResult(answer);
      }
    } catch (reason) {
      if (signal.aborted) return;
      if (reason instanceof ApiError && reason.status === 503) setUnavailable(true);
      else setError(reason instanceof Error ? reason.message : 'Could not read that photo.');
    } finally {
      clearTimeout(timer);
      if (!signal.aborted) setSlow(false);
      end(controller);
    }
  }

  async function choose(dishId: number) {
    const controller = begin('selecting');
    if (!controller) return;
    const { signal } = controller;
    try {
      const dish = await api.dish(dishId, signal);
      if (!signal.aborted) {
        if (dish.available) onPick(dish);
        else setError('That dish is no longer available. Choose another dish.');
      }
    } catch (reason) {
      if (!signal.aborted) {
        setError(reason instanceof Error ? reason.message : 'That dish is no longer on the menu.');
      }
    } finally {
      end(controller);
    }
  }

  const switchMode = (next: typeof mode) => {
    if (next === mode || request.current) return;
    setMode(next); setPhoto(null); setResult(null); setReceipt(null);
    setError(null); setUnavailable(false);
  };
  const canConfirm = result?.status === 'ok' && result.candidates.length > 0;
  const preview = photo && <Image source={{ uri: photo }} accessibilityLabel={isReceipt ? 'Your receipt photo' : 'Your meal photo'}
    resizeMode="contain" style={{ width: '100%', height: 180, borderRadius: 12, borderWidth: 2,
      borderColor: colors.ink, backgroundColor: colors.surface }} />;
  return <View style={{ gap: 10 }}>
    <View style={layout.row}>
      <BiteButton title="Dish" selected={!isReceipt} disabled={busy} onPress={() => switchMode('dish')} />
      <BiteButton title="Receipt" selected={isReceipt} disabled={busy} onPress={() => switchMode('receipt')} />
    </View>
    <Text style={layout.small}>{isReceipt
      ? 'Take a photo of your receipt. BITE Vision reads the items and finds them on the menu; you confirm the dish. Receipts do not earn CP.'
      : 'Use a clear photo of one dish.'}</Text>
    <View style={layout.row}>
      <BiteButton title="Take a photo" variant="primary" disabled={disabled || busy} onPress={() => { void pick(true); }} />
      <BiteButton title="Choose a photo" disabled={disabled || busy} onPress={() => { void pick(false); }} />
    </View>
    {isReceipt && preview}
    {activity === 'scanning' && <View style={layout.row} accessibilityLiveRegion="polite"><ActivityIndicator color={colors.primary} />
      <Text style={layout.subtitle}>{isReceipt ? 'Reading your receipt…' + (slow ? ' This can take up to a minute.' : '')
        : 'BITE Vision is looking at your plate…'}</Text></View>}
    {activity === 'selecting' && <Text style={layout.subtitle} accessibilityLiveRegion="polite">Opening the dish…</Text>}
    {unavailable && <Text style={layout.subtitle} accessibilityLiveRegion="polite">{isReceipt
      ? 'Receipt reading is unavailable on this server.' : 'Dish recognition is unavailable on this server.'}</Text>}
    {result && <View style={{ gap: 8 }} accessibilityLiveRegion="polite">
      <Text style={layout.heading}>{canConfirm ? 'Confirm your dish' : 'Not sure which dish this is'}</Text>
      {canConfirm ? result.candidates.map(item => {
        const shop = /^\[([^\]]+)\]/.exec(item.name)?.[1];
        const details = [shop, item.venue, `NT$ ${item.price_twd}`].filter(Boolean).join(' · ');
        return <Row key={item.dish_id} title={plain(item.name)} sub={details} subLines={2}
          leading={<DishArt dish={{ id: item.dish_id, name: item.name }} size={44} />}
          disabled={disabled || busy} onPress={() => { void choose(item.dish_id); }} />;
      }) : <Text style={layout.small}>Try a clearer photo or choose the dish from the menu.</Text>}
    </View>}
    {receipt && <View style={{ gap: 8 }} accessibilityLiveRegion="polite">
      {receipt.status === 'unreadable' ? <Text style={layout.subtitle}>{'Couldn\'t read this receipt. Try a sharper photo or pick from a canteen.'}</Text> : <>
        {(!!receipt.store || receipt.total_twd != null) && <Text style={layout.heading}>
          {[receipt.store, receipt.total_twd != null ? `NT$ ${receipt.total_twd}` : null].filter(Boolean).join(' · ')}</Text>}
        {receipt.items.map((line, at) => <View key={at} style={{ gap: 6 }}>
          <Text style={layout.small}>{`${line.qty} × ${line.name}${line.name_en ? ` (${line.name_en})` : ''} · NT$ ${line.price_twd}`}</Text>
          {line.candidates.map((item, index) => <Row key={item.dish_id} title={plain(item.name)} disabled={disabled || busy} delay={index * 0.08}
            sub={`${item.venue} · NT$ ${item.price_twd} · ${Math.round(item.confidence * 100)}% match`}
            onPress={() => { void choose(item.dish_id); }} />)}
          {line.candidates.length === 0 && <Text style={layout.small}>Not on the menu yet.</Text>}
        </View>)}
      </>}
    </View>}
    {error && <BiteError message={error} />}
    {(result || receipt || unavailable || error) && <View style={{ alignSelf: 'flex-start' }}>
      <BiteButton title="Choose from the menu" disabled={disabled || busy} onPress={onFallback} />
    </View>}
    {!isReceipt && preview}
  </View>;
}
