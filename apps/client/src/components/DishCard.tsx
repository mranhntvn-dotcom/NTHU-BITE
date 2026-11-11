import { useState } from 'react';
import { useRouter } from 'expo-router';
import { Pressable, Text, View } from 'react-native';
import type { Dish } from '../api/types.ts';
import { MotionView } from '../motion/MotionView';
import { BiteIcon } from './BiteIcon';
import { colors, typography } from './tokens';
import { BiteButton, BiteSheet, IconButton, layout } from './ui';

export function DishCard({ dish, compact = false }: { dish: Dish; compact?: boolean }) {
  const router = useRouter();
  const [detail, setDetail] = useState(false);
  const name = dish.name.replace(/^\[DEMO\]\s*/, '');
  const post = () => { setDetail(false); router.push({ pathname: '/social', params: {
    dishId: String(dish.id), canteenId: String(dish.canteen_id), dishName: dish.name,
  } }); };
  function planner(action: 'plan' | 'log') {
    setDetail(false);
    router.push({ pathname: '/planner', params: { selectedDishId: String(dish.id),
      dishName: dish.name, canteenId: String(dish.canteen_id), action } });
  }
  const nutrients = [
    { label: 'Energy', value: dish.kcal, unit: 'kcal' },
    { label: 'Protein', value: dish.protein_g, unit: 'g' },
    { label: 'Carbs', value: dish.carb_g, unit: 'g' },
    { label: 'Fat', value: dish.fat_g, unit: 'g' },
  ];
  return <MotionView variant="card" style={{ gap: compact ? 10 : 14, borderRadius: 22,
    borderWidth: 1, borderColor: colors.border, backgroundColor: colors.surface,
    padding: compact ? 14 : 18, height: '100%' }}>
    <Pressable accessibilityRole="button" accessibilityLabel={'View ' + name} onPress={() => setDetail(true)}
      style={({ pressed }) => ({ gap: 14, opacity: pressed ? 0.7 : 1,
        flexDirection: compact ? 'row' : 'column', alignItems: compact ? 'center' : undefined })}>
      <View style={{ backgroundColor: colors.neutral, borderRadius: 15,
        width: compact ? 56 : '100%', height: compact ? 56 : 120,
        justifyContent: 'center', alignItems: 'center', gap: 8 }}>
        <BiteIcon name="restaurant-outline" size={compact ? 24 : 36} color={colors.primary} />
        {!compact && <Text style={layout.small}>Catalog dish · photo unavailable</Text>}
      </View>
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
    <BiteSheet title={name} visible={detail} onClose={() => setDetail(false)}>
      <Text style={{ fontFamily: typography.displayBold, color: colors.primary, fontSize: 30 }}>NT$ {dish.price_twd}</Text>
      <Text style={layout.subtitle}>{dish.canteen.name} · {dish.canteen.area}</Text>
      {!!dish.description && <Text style={layout.subtitle}>{dish.description}</Text>}
      <Text style={layout.small}>{dish.diet} · {dish.tags.join(' · ')}</Text>
      <View style={{ backgroundColor: colors.neutral, borderRadius: 18, padding: 16, gap: 12 }}>
        <Text style={layout.heading}>Catalog nutrition</Text>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 14 }}>
          {nutrients.map(item => <View key={item.label} style={{ width: '43%', gap: 4 }}>
            <Text style={layout.small}>{item.label}</Text>
            <Text style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: 18 }}>
              {item.value == null ? 'Unavailable' : `${item.value} ${item.unit}`}
            </Text>
          </View>)}
        </View>
        <Text style={layout.small}>Known values are catalog estimates. Missing values stay unknown.</Text>
      </View>
      <Text selectable style={layout.small}>Catalog source: {dish.source || 'Not provided'}</Text>
      {dish.is_demo && <Text style={layout.small}>Invented demo dish and price; not a verified campus menu.</Text>}
      <BiteButton title="Plan this dish" variant="primary" disabled={!dish.available} onPress={() => planner('plan')} />
      <BiteButton title="I ate this · log a meal" disabled={!dish.available} onPress={() => planner('log')} />
      <BiteButton title="Post about this dish" onPress={post} />
    </BiteSheet>
  </MotionView>;
}
