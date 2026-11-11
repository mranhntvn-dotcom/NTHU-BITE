import { Text, View } from 'react-native';
import { colors } from './tokens';
import { layout } from './ui';

export type NutrientMetric = { total: number | null; known_meals: number; total_meals: number };
export type NutritionTotals = {
  energy_kcal: NutrientMetric; protein_g: NutrientMetric;
  carbohydrate_g: NutrientMetric; fat_g: NutrientMetric;
};

export type NutritionSummaryProps = {
  nutrition?: NutritionTotals;
  meals?: number;
  kcal?: number | null;
  protein?: number | null;
  carb?: number | null;
  fat?: number | null;
  goalKcal?: number;
  totalTwd?: number;
  budgetTwd?: number;
};

/** Describes the chosen plan; a saved plan is never treated as recorded intake. */
export function NutritionSummary(props: NutritionSummaryProps) {
  const nutrients = [
    { label: 'Energy', unit: 'kcal', value: props.kcal, metric: props.nutrition?.energy_kcal },
    { label: 'Protein', unit: 'g', value: props.protein, metric: props.nutrition?.protein_g },
    { label: 'Carbohydrate', unit: 'g', value: props.carb, metric: props.nutrition?.carbohydrate_g },
    { label: 'Fat', unit: 'g', value: props.fat, metric: props.nutrition?.fat_g },
  ];

  return <View style={{ gap: 16, borderTopWidth: 1, borderBottomWidth: 1,
    borderColor: colors.border, paddingVertical: 20 }}>
    <View style={layout.between}>
      <Text accessibilityRole="header" style={layout.heading}>Planned nutrition</Text>
      {props.meals !== undefined && <Text style={layout.small}>
        {props.meals} planned {props.meals === 1 ? 'meal' : 'meals'}
      </Text>}
    </View>
    <Text style={layout.small}>Catalog estimates; planned meals, not recorded intake.</Text>
    {nutrients.map(({ label, unit, value, metric }) => {
      const amount = value !== undefined ? value : metric?.total;
      const partial = metric !== undefined && metric.known_meals < metric.total_meals;
      return <View key={label} style={{ gap: 4 }}>
        <View style={layout.between}>
          <Text style={{ color: colors.text, fontSize: 16, lineHeight: 24 }}>{partial ? `Known ${label.toLowerCase()}` : label}</Text>
          <Text style={{ color: colors.text, fontSize: 18, fontWeight: '700', lineHeight: 26,
            fontVariant: ['tabular-nums'], flexShrink: 1 }}>
            {amount === null || amount === undefined ? 'Unavailable' : `${amount} ${unit}`}
          </Text>
        </View>
        {metric !== undefined && <Text style={layout.small}>
          {metric.known_meals}/{metric.total_meals} meals with data{partial ? ' · complete total unavailable' : ''}
        </Text>}
      </View>;
    })}
    {props.goalKcal !== undefined && <Text style={layout.small}>
      Requested plan target: {props.goalKcal} kcal. This is a planning input, not a recommended daily intake.
    </Text>}
    {(props.totalTwd !== undefined || props.budgetTwd !== undefined) && <View style={{
      gap: 8, borderTopWidth: 1, borderTopColor: colors.border, paddingTop: 16,
    }}>
      {props.totalTwd !== undefined && <View style={layout.between}>
        <Text style={layout.subtitle}>Planned catalog cost</Text>
        <Text style={{ color: colors.text, fontSize: 18, lineHeight: 26, fontWeight: '700',
          fontVariant: ['tabular-nums'] }}>NT$ {props.totalTwd}</Text>
      </View>}
      {props.budgetTwd !== undefined && <Text style={layout.small}>Chosen budget: NT$ {props.budgetTwd}</Text>}
    </View>}
  </View>;
}
