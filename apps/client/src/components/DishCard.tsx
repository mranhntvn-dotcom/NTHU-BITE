import { useState } from 'react';
import { useRouter } from 'expo-router';
import { Pressable, Text, View } from 'react-native';
import type { Dish } from '../api/types.ts';
import { BiteIcon } from './BiteIcon';
import { colors } from './tokens';
import { BiteButton, BiteSheet, IconButton, layout } from './ui';

export function DishCard({ dish, compact = false }: { dish: Dish; compact?: boolean }) {
  const router = useRouter();
  const [detail, setDetail] = useState(false);
  const name = dish.name.replace(/^\[DEMO\]\s*/, '');
  const post = () => { setDetail(false); router.push({ pathname: '/social', params: {
    dishId: String(dish.id), canteenId: String(dish.canteen_id), dishName: dish.name,
  } }); };
  return <View style={{ gap: 12 }}>
    <Pressable accessibilityRole="button" accessibilityLabel={'View ' + name} onPress={() => setDetail(true)}
      style={({ pressed }) => ({ gap: 12, opacity: pressed ? 0.7 : 1,
        flexDirection: compact ? 'row' : 'column', alignItems: compact ? 'center' : undefined })}>
      <View style={{ backgroundColor: colors.neutral,
        borderRadius: compact ? 4 : 0, width: compact ? 76 : '100%', aspectRatio: 1,
        justifyContent: 'center', alignItems: 'center', gap: 8 }}>
        <BiteIcon name="restaurant-outline" size={compact ? 26 : 40} color={colors.primary} />
        {!compact && <Text style={layout.small}>Photo unavailable</Text>}
      </View>
      <View style={{ flex: 1, gap: 4 }}>
        <Text style={[layout.heading, { fontSize: 14, lineHeight: 20 }]}>{name}</Text>
        <Text style={layout.small}>{dish.canteen.name.replace(/^\[DEMO\]\s*/, '')}</Text>
        <View style={layout.row}>
          <Text style={{ fontSize: 16, lineHeight: 24, fontWeight: '700', color: colors.text,
            fontVariant: ['tabular-nums'] }}>NT$ {dish.price_twd}</Text>
          {compact && <Text style={layout.small}>{dish.diet}</Text>}
        </View>
        {dish.is_demo && <Text style={layout.small}>DEMO</Text>}
      </View>
    </Pressable>
    {!compact && <View style={layout.between}>
      <Text style={layout.small}>{dish.diet}</Text>
      <IconButton title="Post about this dish" name="add-circle-outline" onPress={post} />
    </View>}
    <BiteSheet title={name} visible={detail} onClose={() => setDetail(false)}>
      <Text style={layout.heading}>NT$ {dish.price_twd}</Text>
      <Text style={layout.subtitle}>{dish.canteen.name} · {dish.canteen.area}</Text>
      <Text style={layout.subtitle}>{dish.description}</Text>
      <Text style={layout.small}>{dish.diet} · {dish.tags.join(' · ')}</Text>
      <Text style={layout.small}>Source: {dish.source}</Text>
      {dish.is_demo && <Text style={layout.small}>Invented demo dish and price; not a verified campus menu.</Text>}
      <BiteButton title="Plan my meals" onPress={() => { setDetail(false); router.push('/planner'); }} />
      <BiteButton title="Post about this dish" variant="primary" onPress={post} />
    </BiteSheet>
  </View>;
}
