import { useState } from 'react';
import { useRouter } from 'expo-router';
import { Image, Pressable, Text, View, useWindowDimensions } from 'react-native';
import type { Dish } from '../api/types.ts';
import { shopPhotoForDish } from '../catalogPhotos';
import { MotionView } from '../motion/MotionView';
import { DishArt } from './DishArt';
import { brutal, colors, palette, typography } from './tokens';
import { ReceiptLine, ReceiptRule } from './Receipt';
import { BiteButton, BiteSheet, layout } from './ui';

const TONES = ['coral', 'mint', 'pink', 'amber', 'cream'] as const;

/** Menu tile: a colored band with the dish art, then name, canteen and a mono price with a quick Plan. */
export function DishCard({ dish, compact = false, enterKey, enterDelay }: {
  dish: Dish; compact?: boolean; enterKey?: number; enterDelay?: number;
}) {
  const router = useRouter();
  const [detail, setDetail] = useState(false);
  const name = dish.name.replace(/^\[DEMO\]\s*/, '');
  const canteen = dish.canteen.name.replace(/^\[DEMO\]\s*/, '');
  const plan = () => router.push({ pathname: '/planner', params: { selectedDishId: String(dish.id),
    dishName: dish.name, canteenId: String(dish.canteen_id), action: 'plan' } });
  const tone = palette[TONES[dish.id % TONES.length]];
  const narrow = useWindowDimensions().width < 650;
  return <MotionView variant="card" triggerKey={enterKey} delay={enterDelay} style={{ ...brutal.slab(compact ? 3 : 4), borderRadius: 16, overflow: 'hidden',
    height: compact ? undefined : '100%' }}>
    <Pressable accessibilityRole="button" accessibilityLabel={`View ${name}, NT$ ${dish.price_twd}, ${canteen}`} onPress={() => setDetail(true)}
      style={({ pressed }) => ({ flex: 1, opacity: pressed ? 0.88 : 1 })}>
      <View style={{ height: compact ? 92 : 124, backgroundColor: tone, borderBottomWidth: 2, borderColor: colors.ink,
        alignItems: 'center', justifyContent: 'center' }}>
        <DishArt dish={dish} size={compact ? 60 : 80} />
      </View>
      <View style={{ padding: compact ? 10 : 14, paddingBottom: 4, gap: 3 }}>
        <Text numberOfLines={2} style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: compact ? 15 : 17, lineHeight: compact ? 20 : 22 }}>{name}</Text>
        <Text numberOfLines={1} style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: compact ? 10 : 11, letterSpacing: 0.5, textTransform: 'uppercase' }}>
          {canteen}{dish.is_demo ? ' · demo' : ''}</Text>
      </View>
    </Pressable>
    <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8,
      paddingHorizontal: compact ? 10 : 14, paddingBottom: compact ? 10 : 14, paddingTop: 6 }}>
      <Text numberOfLines={1} style={{ flexShrink: 1, fontFamily: typography.monoBold, color: colors.text, fontSize: compact || narrow ? 14 : 16 }}>NT$ {dish.price_twd}</Text>
      {!compact && <Pressable accessibilityRole="button" accessibilityLabel={'Plan ' + name} disabled={!dish.available} onPress={plan}
        style={({ pressed }) => ({ minHeight: 40, minWidth: 40, paddingHorizontal: narrow ? 0 : 12, alignItems: 'center', justifyContent: 'center', borderRadius: 10, borderWidth: 2,
          borderColor: colors.ink, backgroundColor: pressed ? palette.amber : palette.mint, opacity: dish.available ? 1 : 0.5 })}>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: narrow ? 18 : 13, color: colors.onAccent }}>{narrow ? '+' : '+ Plan'}</Text>
      </Pressable>}
    </View>
    <DishSheet dish={dish} visible={detail} onClose={() => setDetail(false)} />
  </MotionView>;
}

/** The dish receipt box, shared by menu cards and Bibi's answers. */
export function DishSheet({ dish, visible, onClose }: { dish: Dish; visible: boolean; onClose: () => void }) {
  const router = useRouter();
  const name = dish.name.replace(/^\[DEMO\]\s*/, '');
  const post = () => { onClose(); router.push({ pathname: '/social', params: {
    dishId: String(dish.id), canteenId: String(dish.canteen_id), dishName: dish.name,
  } }); };
  function planner(action: 'plan' | 'log') {
    onClose();
    router.push({ pathname: '/planner', params: { selectedDishId: String(dish.id),
      dishName: dish.name, canteenId: String(dish.canteen_id), action } });
  }
  const storefront = shopPhotoForDish(dish.name);
  const nutrients = [
    { label: 'Energy', value: dish.kcal, unit: 'kcal' },
    { label: 'Protein', value: dish.protein_g, unit: 'g' },
    { label: 'Carbs', value: dish.carb_g, unit: 'g' },
    { label: 'Fat', value: dish.fat_g, unit: 'g' },
  ];
  return <>
    <BiteSheet receipt title={'BITE · ' + dish.canteen.name.replace(/^\[DEMO\]\s*/, '')} visible={visible} onClose={onClose}
      footer={<>
        <BiteButton title="Plan this dish" variant="primary" disabled={!dish.available} onPress={() => planner('plan')} />
        <View style={layout.row}>
          <BiteButton title="I ate this · log a meal" disabled={!dish.available} onPress={() => planner('log')} />
          <BiteButton title="Post about it" onPress={post} />
        </View>
      </>}>
      {storefront && <Image source={storefront} resizeMode="cover" accessibilityLabel={'Storefront of ' + (/^\[([^\]]+)\]/.exec(name)?.[1] ?? 'the shop')}
        style={{ width: '100%', height: 150, borderRadius: 10, borderWidth: 2, borderColor: colors.ink }} />}
      <Text style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 12 }}>{dish.canteen.area} · {dish.diet}{dish.tags.length ? ' · ' + dish.tags.join(' · ') : ''}</Text>
      <ReceiptRule />
      <ReceiptLine name={name} sub={dish.description || undefined} amount={'NT$ ' + dish.price_twd} />
      <ReceiptRule />
      <Text style={{ fontFamily: typography.monoBold, color: colors.text, fontSize: 13, letterSpacing: 1.5 }}>NUTRITION · CATALOG ESTIMATE</Text>
      {nutrients.map(item => <View key={item.label} style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
        <Text style={{ fontFamily: typography.mono, color: colors.text, fontSize: 14 }}>{item.label.toUpperCase()}</Text>
        <Text style={{ fontFamily: typography.monoBold, color: item.value == null ? colors.secondary : colors.text, fontSize: 14 }}>
          {item.value == null ? '—' : `${item.value} ${item.unit}`}</Text>
      </View>)}
      <ReceiptRule />
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline' }}>
        <Text style={{ fontFamily: typography.monoBold, color: colors.text, fontSize: 16, letterSpacing: 1 }}>TOTAL</Text>
        <Text style={{ fontFamily: typography.monoBold, color: colors.text, fontSize: 22 }}>NT$ {dish.price_twd}</Text>
      </View>
      <Text selectable style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 11 }}>
        SOURCE: {dish.source || 'not provided'}{dish.is_demo ? ' · DEMO: invented dish and price' : ''}{'\n'}Missing values stay unknown.</Text>
      {!dish.available && <Text style={{ fontFamily: typography.monoBold, color: colors.error, fontSize: 13 }}>NOT AVAILABLE TODAY</Text>}
    </BiteSheet>
  </>;
}
