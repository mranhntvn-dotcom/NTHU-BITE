import { useCallback, useEffect, useState } from 'react';
import { Image, Text, View } from 'react-native';
import { ITEM_ICONS } from '../avatar/icons.generated';
import { useAuth } from '../auth/AuthProvider';
import { colors, typography } from '../components/tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteLoadingState, BiteSheet } from '../components/ui';
import { useResource } from '../hooks/useResource';
import { RarityTag } from './ProgressParts';

function countdown(seconds: number) {
  const m = Math.max(0, Math.ceil(seconds / 60));
  return `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;
}

/** Today's 4 shop items (mount it only while open so data is fresh each time); the server decides stock, price and balance. */
export function ShopSheet({ visible, onClose, onWear }: { visible: boolean; onClose: () => void; onWear: () => void }) {
  const { api } = useAuth();
  const [revision, setRevision] = useState(0);
  const [now, setNow] = useState(() => Math.floor(Date.now() / 1000));
  const [buying, setBuying] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [bought, setBought] = useState(false);
  const shop = useResource(useCallback((s: AbortSignal) => api.shop(s), [api]), { revision, retainData: true });
  const me = useResource(useCallback((s: AbortSignal) => api.progressMe(s), [api]), { revision, retainData: true });
  useEffect(() => {
    const id = setInterval(() => setNow(Math.floor(Date.now() / 1000)), 30000);
    return () => clearInterval(id);
  }, []);
  async function buy(key: string) {
    if (buying) return;
    setBuying(key); setError(null);
    try { await api.buyItem(key); setBought(true); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not buy this item.'); }
    finally { setBuying(null); setRevision(v => v + 1); }
  }
  const coins = me.data?.coins ?? 0;
  return <BiteSheet title="Shop · today" visible={visible} onClose={onClose}>
    <View style={{ gap: 12 }}>
      {shop.data && <Text style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: 14 }}>
        {coins} coins · New items in {countdown(shop.data.refreshes_at - now)}</Text>}
      {(shop.error || me.error) && <BiteError message={shop.error ?? me.error ?? ''} retry={() => setRevision(v => v + 1)} />}
      {shop.loading && !shop.data && <BiteLoadingState />}
      {shop.data && !shop.data.items.length && <BiteEmptyState title="Shop is empty" message="Check back later." />}
      {error && <BiteError message={error} />}
      {bought && <BiteButton title="Wear it" variant="primary" onPress={() => { onClose(); onWear(); }} />}
      {shop.data?.items.map(i => <View key={i.key} style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
        <Image source={ITEM_ICONS[i.icon]} style={{ width: 56, height: 56 }} accessibilityIgnoresInvertColors />
        <View style={{ flex: 1, gap: 4 }}>
          <Text style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: 14 }}>{i.label}</Text>
          <RarityTag rarity={i.rarity} />
        </View>
        <BiteButton disabled={i.owned || !!buying || coins < i.price_coins}
          title={i.owned ? 'Owned' : coins < i.price_coins ? `Need ${i.price_coins - coins} more`
            : buying === i.key ? 'Buying…' : `Buy · ${i.price_coins} coins`}
          onPress={() => { void buy(i.key); }} />
      </View>)}
    </View>
  </BiteSheet>;
}
