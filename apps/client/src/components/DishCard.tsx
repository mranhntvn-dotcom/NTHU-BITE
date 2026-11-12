import { useState } from 'react';
import { useRouter } from 'expo-router';
import { Pressable, Text, View } from 'react-native';
import type { Dish } from '../api/types.ts';
import { MotionView } from '../motion/MotionView';
import { DishArt } from './DishArt';
import { brutal, colors, typography } from './tokens';
import { ReceiptLine, ReceiptRule } from './Receipt';
import { BiteButton, BiteSheet, IconButton, layout } from './ui';

export function DishCard({ dish, compact = false }: { dish: Dish; compact?: boolean }) {
  const router = useRouter();
  const [detail, setDetail] = useState(false);
  const name = dish.name.replace(/^\[DEMO\]\s*/, '');
  const post = () => router.push({ pathname: '/social', params: {
    dishId: String(dish.id), canteenId: String(dish.canteen_id), dishName: dish.name,
  } });
  return <MotionView variant="card" style={{ gap: compact ? 10 : 14, ...brutal.slab(4),
    borderRadius: brutal.radius.card, padding: compact ? 12 : 16, height: compact ? undefined : '100%' }}>
    <Pressable accessibilityRole="button" accessibilityLabel={'View ' + name} onPress={() => setDetail(true)}
      style={({ pressed }) => ({ gap: 14, opacity: pressed ? 0.85 : 1,
        flexDirection: compact ? 'row' : 'column', alignItems: compact ? 'center' : undefined })}>
      <DishArt dish={dish} size={compact ? 64 : '100%'} />
      <View style={{ flex: 1, minWidth: 0, gap: 6 }}>
        <Text style={{ fontFamily: typography.displayBold, color: colors.text,
          fontSize: compact ? 18 : 24, lineHeight: compact ? 23 : 29 }}>{name}</Text>
        <Text style={layout.small}>{dish.canteen.name.replace(/^\[DEMO\]\s*/, '')}</Text>
        <View style={layout.between}>
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 18, lineHeight: 26, color: colors.primary,
            fontVariant: ['tabular-nums'] }}>NT$ {dish.price_twd}</Text>
          <Text style={layout.small}>{dish.kcal == null ? dish.diet : `${dish.kcal} kcal`}</Text>
        </View>
        {dish.is_demo && <Text style={[layout.small, { color: colors.terracotta }]}>DEMO · invented menu</Text>}
      </View>
    </Pressable>
    {!compact && <View style={layout.between}>
      <Text style={[layout.small, { textTransform: 'capitalize' }]}>{dish.tags.slice(0, 2).join(' · ') || dish.diet}</Text>
      <IconButton title="Post about this dish" name="add-circle-outline" onPress={post} />
    </View>}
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
