import { Text } from 'react-native';
import type { Dish } from '../api/types.ts';
import { BiteCard, layout } from './ui';

export function DishCard({ dish }: { dish: Dish }) {
  return <BiteCard>
    <Text style={layout.heading}>{dish.name}</Text>
    <Text>{dish.canteen.name} · {dish.canteen.area}</Text>
    <Text style={layout.heading} accessibilityLabel={'Price ' + dish.price_twd + ' Taiwan dollars'}>
      NT$ {dish.price_twd}
    </Text>
    <Text>{dish.diet} {dish.tags.length > 0 ? '· ' + dish.tags.join(' · ') : ''}</Text>
    {!!dish.description && <Text>{dish.description}</Text>}
    {(dish.is_demo || dish.canteen.is_demo) && <Text style={layout.small}>Demo record · synthetic food and price</Text>}
    <Text style={layout.small}>Source: {dish.source}</Text>
  </BiteCard>;
}
