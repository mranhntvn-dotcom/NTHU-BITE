import { Text, View } from 'react-native';
import { colors } from './tokens';
import { layout } from './ui';

export type NutrientMetric = { total: number | null; known_meals: number; total_meals: number };
export type NutritionTotals = {
  energy_kcal: NutrientMetric; protein_g: NutrientMetric;
  carbohydrate_g: NutrientMetric; fat_g: NutrientMetric;
};

export function NutritionSummary({ nutrition, meals }: { nutrition?: NutritionTotals; meals: number }) {
  const empty: NutrientMetric = { total: null, known_meals: 0, total_meals: meals };
  const energy = nutrition?.energy_kcal ?? empty;
  const macros = [
    { label: 'Protein', metric: nutrition?.protein_g ?? empty },
    { label: 'Carbs', metric: nutrition?.carbohydrate_g ?? empty },
    { label: 'Fat', metric: nutrition?.fat_g ?? empty },
  ];
  const value = (metric: NutrientMetric) => metric.total === null ? '—' : String(metric.total);
  const partial = (metric: NutrientMetric) => metric.total !== null && metric.known_meals < metric.total_meals;
  return <View style={{ gap: 16 }}>
    <View style={{ gap: 4 }}>
      <Text style={layout.small}>Planned energy</Text>
      <Text style={{ fontSize: 38, lineHeight: 46, fontWeight: '700', letterSpacing: -1,
        fontVariant: ['tabular-nums'], color: colors.text }}>{value(energy)}<Text style={{ fontSize: 16 }}> kcal</Text></Text>
      <Text style={layout.small}>{energy.total === null ? 'Nutrition not available' :
        partial(energy) ? `Partial · ${energy.known_meals} of ${energy.total_meals} meals` : 'Selected plan · not logged intake'}</Text>
    </View>
    <View>
      {macros.map(({ label, metric }) => <View key={label}
        style={{ borderTopWidth: 1, borderTopColor: colors.border, paddingVertical: 12, gap: 4 }}>
        <View style={layout.between}>
          <Text style={{ fontSize: 14, fontWeight: '600', color: colors.text }}>{label}</Text>
          <Text style={{ fontSize: 16, fontWeight: '600', color: colors.text, fontVariant: ['tabular-nums'] }}>{value(metric)} g</Text>
        </View>
        {(metric.total === null || partial(metric)) && <Text style={layout.small}>
          {metric.total === null ? 'Not available' : `Partial · ${metric.known_meals} of ${metric.total_meals} meals`}</Text>}
      </View>)}
    </View>
  </View>;
}
