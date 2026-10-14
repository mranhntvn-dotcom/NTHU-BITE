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

export function NutritionSummary(props: NutritionSummaryProps) {
  const goal = props.goalKcal ?? 2000;


  const energyTotal = props.kcal !== undefined ? props.kcal : (props.nutrition?.energy_kcal.total ?? null);
  const proteinTotal = props.protein !== undefined ? props.protein : (props.nutrition?.protein_g.total ?? null);
  const carbTotal = props.carb !== undefined ? props.carb : (props.nutrition?.carbohydrate_g.total ?? null);
  const fatTotal = props.fat !== undefined ? props.fat : (props.nutrition?.fat_g.total ?? null);

  const remaining = energyTotal !== null ? goal - energyTotal : null;

  // Calculate macro calorie percentages
  const carbKcal = (carbTotal ?? 0) * 4;
  const protKcal = (proteinTotal ?? 0) * 4;
  const fatKcal = (fatTotal ?? 0) * 9;
  const totalMacroKcal = carbKcal + protKcal + fatKcal;

  const carbPct = totalMacroKcal > 0 ? Math.round((carbKcal / totalMacroKcal) * 100) : 0;
  const protPct = totalMacroKcal > 0 ? Math.round((protKcal / totalMacroKcal) * 100) : 0;
  const fatPct = totalMacroKcal > 0 ? Math.round((fatKcal / totalMacroKcal) * 100) : 0;

  const valueStr = (val: number | null | undefined, unit: string) =>
    val === null || val === undefined ? '—' : `${val} ${unit}`;

  return (
    <View style={{ gap: 16 }}>
      {/* MyFitnessPal Calories Dashboard: Goal - Food = Remaining */}
      <View style={{
        backgroundColor: colors.neutral, borderRadius: 14, padding: 16, gap: 14,
        borderWidth: 1, borderColor: colors.border,
      }}>
        <View style={layout.between}>
          <Text style={{ fontSize: 13, fontWeight: '700', letterSpacing: 0.5, textTransform: 'uppercase', color: colors.muted }}>
            Calories Dashboard (MyFitnessPal)
          </Text>
          {props.totalTwd !== undefined && (
            <Text style={{ fontSize: 13, fontWeight: '600', color: colors.text }}>
              NT$ {props.totalTwd}{props.budgetTwd ? ` / ${props.budgetTwd}` : ''}
            </Text>
          )}
        </View>

        <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-around' }}>
          <View style={{ alignItems: 'center', flex: 1 }}>
            <Text style={layout.small}>Goal</Text>
            <Text style={{ fontSize: 18, fontWeight: '700', color: colors.muted }}>{goal}</Text>
          </View>
          <Text style={{ fontSize: 18, fontWeight: '300', color: colors.muted }}>−</Text>
          <View style={{ alignItems: 'center', flex: 1 }}>
            <Text style={layout.small}>Planned Food</Text>
            <Text style={{ fontSize: 24, fontWeight: '800', color: colors.text, fontVariant: ['tabular-nums'] }}>
              {energyTotal !== null ? energyTotal : '—'}
            </Text>
          </View>
          <Text style={{ fontSize: 18, fontWeight: '300', color: colors.muted }}>=</Text>
          <View style={{ alignItems: 'center', flex: 1 }}>
            <Text style={layout.small}>Remaining</Text>
            <Text style={{
              fontSize: 24, fontWeight: '800', fontVariant: ['tabular-nums'],
              color: remaining !== null && remaining < 0 ? colors.error : colors.text,
            }}>
              {remaining !== null ? remaining : '—'}
            </Text>
          </View>
        </View>

        {/* Macro Horizontal Bar Breakdown */}
        {totalMacroKcal > 0 && (
          <View style={{ gap: 6 }}>
            <View style={{ height: 8, borderRadius: 4, flexDirection: 'row', overflow: 'hidden', backgroundColor: colors.border }}>
              {carbPct > 0 && <View style={{ flex: carbPct, backgroundColor: '#3897F0' }} />}
              {protPct > 0 && <View style={{ flex: protPct, backgroundColor: '#ED4956' }} />}
              {fatPct > 0 && <View style={{ flex: fatPct, backgroundColor: '#FCAF45' }} />}
            </View>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
                <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: '#3897F0' }} />
                <Text style={{ fontSize: 12, color: colors.muted }}>Carbs: {valueStr(carbTotal, 'g')} ({carbPct}%)</Text>
              </View>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
                <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: '#ED4956' }} />
                <Text style={{ fontSize: 12, color: colors.muted }}>Protein: {valueStr(proteinTotal, 'g')} ({protPct}%)</Text>
              </View>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
                <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: '#FCAF45' }} />
                <Text style={{ fontSize: 12, color: colors.muted }}>Fat: {valueStr(fatTotal, 'g')} ({fatPct}%)</Text>
              </View>
            </View>
          </View>
        )}

        {totalMacroKcal === 0 && energyTotal !== null && (
          <Text style={layout.small}>[DEMO] Nutritional values are synthetic estimates for campus meal preview.</Text>
        )}
      </View>
    </View>
  );
}
