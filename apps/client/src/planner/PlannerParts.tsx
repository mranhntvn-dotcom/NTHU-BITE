import { Pressable, ScrollView, Text, View } from 'react-native';
import type { DayScheduleSummary, Dish, PlannerMode } from '../api/types.ts';
import { BiteIcon } from '../components/BiteIcon';
import { DishArt } from '../components/DishArt';
import { Receipt, ReceiptLine, ReceiptRule, ReceiptTotal } from '../components/Receipt';
import { brutal, colors, palette, typography } from '../components/tokens';

/** Planner redesign (docs/features/SHARED-PROGRESSION.md section 8): week strip, day receipt, meters. */

export const MODES: { id: PlannerMode; label: string; icon: React.ComponentProps<typeof BiteIcon>['name']; desc: string }[] = [
  { id: 'balanced', label: 'Balanced', icon: 'options-outline', desc: 'Preferences and budget' },
  { id: 'budget', label: 'Cost saver', icon: 'wallet-outline', desc: 'Lowest total cost' },
  { id: 'nutrition', label: 'High protein', icon: 'nutrition-outline', desc: 'Most protein' },
  { id: 'calories', label: 'Calorie target', icon: 'flame-outline', desc: 'Close to your kcal target' },
  { id: 'survival', label: 'Month-end saver', icon: 'receipt-outline', desc: 'Most kcal per NT$' },
];

export const SLOT_LABEL: Record<string, string> = { breakfast: 'Breakfast', lunch: 'Lunch', dinner: 'Dinner', snack: 'Snack' };

const clean = (text: string) => text.replace(/^\[DEMO\]\s*/, '');
const WEEKDAY = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const MONTH = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

/** "THU 12 NOV 2026" from an ISO date. */
export function receiptDate(iso: string) {
  const d = new Date(iso + 'T00:00:00Z');
  return `${WEEKDAY[d.getUTCDay()].toUpperCase()} ${d.getUTCDate()} ${MONTH[d.getUTCMonth()].toUpperCase()} ${d.getUTCFullYear()}`;
}

export type WeekDay = { dateStr: string; dayName: string; dayNum: string; isToday: boolean; isSelected: boolean };

/** Seven day chips; each shows that day's planned total as a tiny receipt line. */
export function WeekStrip({ days, summaries, disabled, onSelect, onPrev, onNext, onToday, monthLabel }: {
  days: WeekDay[]; summaries: Map<string, DayScheduleSummary>; disabled: boolean;
  onSelect: (date: string) => void; onPrev: () => void; onNext: () => void; onToday: () => void; monthLabel: string;
}) {
  const nav = (title: string, icon: 'chevron-back-outline' | 'chevron-forward-outline', onPress: () => void) =>
    <Pressable accessibilityRole="button" accessibilityLabel={title} disabled={disabled} onPress={onPress}
      style={({ pressed }) => ({ width: brutal.touchTarget, height: brutal.touchTarget, alignItems: 'center', justifyContent: 'center',
        ...brutal.slab(pressed ? 1 : 3), borderRadius: brutal.radius.button,
        transform: [{ translateX: pressed ? 2 : 0 }, { translateY: pressed ? 2 : 0 }] })}>
      <BiteIcon name={icon} size={20} color={colors.text} />
    </Pressable>;
  return <View testID="planner-week" style={{ gap: 12 }}>
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
      <Text style={{ flex: 1, fontFamily: typography.displayBold, color: colors.text, fontSize: 18 }}>{monthLabel}</Text>
      {nav('Previous week', 'chevron-back-outline', onPrev)}
      <Pressable accessibilityRole="button" accessibilityLabel="Today" disabled={disabled} onPress={onToday}
        style={({ pressed }) => ({ height: brutal.touchTarget, paddingHorizontal: 14, justifyContent: 'center',
          ...brutal.slab(pressed ? 1 : 3, colors.amber), borderRadius: brutal.radius.button })}>
        <Text style={{ fontFamily: typography.bodyBold, color: colors.onAccent, fontSize: 14 }}>Today</Text>
      </Pressable>
      {nav('Next week', 'chevron-forward-outline', onNext)}
    </View>
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6, paddingRight: 6, paddingBottom: 6, flexGrow: 1 }}>
      {days.map(day => {
        const plan = summaries.get(day.dateStr);
        const fill = day.isSelected ? palette.mint : colors.surface;
        const ink = day.isSelected ? colors.onAccent : colors.text;
        return <Pressable key={day.dateStr} accessibilityRole="button" disabled={disabled}
          accessibilityLabel={`${day.dayName} ${day.dayNum}${day.isToday ? ', today' : ''}${plan ? `, planned NT$ ${plan.total_twd}` : ', no plan'}`}
          accessibilityState={{ selected: day.isSelected, disabled }} onPress={() => onSelect(day.dateStr)}
          style={{ flexGrow: 1, flexBasis: 0, minWidth: 44, paddingVertical: 8, paddingHorizontal: 2, alignItems: 'center', gap: 2,
            ...brutal.slab(day.isSelected ? 4 : 2, fill), borderRadius: 12,
            borderStyle: day.isToday && !day.isSelected ? 'dashed' : 'solid' }}>
          <Text style={{ fontFamily: typography.bodyBold, color: ink, fontSize: 10, letterSpacing: 0.3 }}>{day.dayName.toUpperCase()}</Text>
          <Text style={{ fontFamily: typography.displayBold, color: ink, fontSize: 20, lineHeight: 24 }}>{Number(day.dayNum)}</Text>
          <Text numberOfLines={1} style={{ fontFamily: typography.mono, color: ink, fontSize: 10, opacity: plan ? 1 : 0.6 }}>
            {plan ? `$${plan.total_twd}` : '—'}</Text>
        </Pressable>;
      })}
    </ScrollView>
  </View>;
}

type Totals = { kcal: number | null; protein: number | null; carbs: number | null; fat: number | null };

export function totalsFor(dishes: Dish[]): Totals & { known: number; count: number } {
  const sum = (key: 'kcal' | 'protein_g' | 'carb_g' | 'fat_g') => {
    const values = dishes.map(d => d[key]).filter((v): v is number => v != null);
    return values.length ? Math.round(values.reduce((a, b) => a + b, 0)) : null;
  };
  return { kcal: sum('kcal'), protein: sum('protein_g'), carbs: sum('carb_g'), fat: sum('fat_g'),
    known: dishes.filter(d => d.kcal != null).length, count: dishes.length };
}

/** Four compact nutrition tiles; unknown values show "?" and never 0. */
export function NutritionMeters({ dishes }: { dishes: Dish[] }) {
  const t = totalsFor(dishes);
  const items: [string, number | null, string, string][] = [
    ['Energy', t.kcal, 'kcal', palette.amber], ['Protein', t.protein, 'g', palette.mint],
    ['Carbs', t.carbs, 'g', palette.pink], ['Fat', t.fat, 'g', palette.coral],
  ];
  return <View testID="planner-nutrition" style={{ gap: 6 }}>
    <View style={{ flexDirection: 'row', gap: 8 }}>
      {items.map(([label, value, unit, tone]) => <View key={label} accessible accessibilityLabel={`${label} ${value == null ? 'unknown' : `${value} ${unit}`}`}
        style={{ flex: 1, minWidth: 0, ...brutal.slab(2, tone), borderRadius: 12, paddingVertical: 8, paddingHorizontal: 8, gap: 2 }}>
        <Text numberOfLines={1} style={{ fontFamily: typography.bodyBold, color: colors.onAccent, fontSize: 11 }}>{label}</Text>
        <Text numberOfLines={1} style={{ fontFamily: typography.monoBold, color: colors.onAccent, fontSize: 16 }}>{value == null ? '?' : value}</Text>
        <Text style={{ fontFamily: typography.mono, color: colors.onAccent, fontSize: 10 }}>{unit}</Text>
      </View>)}
    </View>
    {t.count > 0 && t.known < t.count && <Text style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 11 }}>
      Catalog estimates for {t.known} of {t.count} dishes; ? = no data.</Text>}
  </View>;
}

/** The day's plan as a receipt: one line per meal, TOTAL with the budget bar, a stamp. */
export function PlanReceipt({ date, mode, slots, budget, total, stamp, children, testID }: {
  date: string; mode?: string; slots: { slot: string; dish: Dish }[]; budget?: number; total: number;
  stamp?: { label: string; tone?: string } | null; children?: React.ReactNode; testID?: string;
}) {
  const modeLabel = MODES.find(m => m.id === mode)?.label;
  return <Receipt testID={testID} title="BITE · DAY PLAN" meta={receiptDate(date) + (modeLabel ? ` · ${modeLabel.toUpperCase()}` : '')} stamp={stamp}
    footer={children}>
    {slots.map((item, index) => <ReceiptLine key={`${item.dish.id}-${index}`}
      leading={<DishArt dish={item.dish} size={44} />} name={clean(item.dish.name)}
      sub={`${(SLOT_LABEL[item.slot] ?? item.slot).toUpperCase()} · ${clean(item.dish.canteen.name)}${item.dish.kcal != null ? ` · ${item.dish.kcal} kcal` : ''}`}
      amount={`$${item.dish.price_twd}`} />)}
    <ReceiptRule />
    <ReceiptTotal total={total} budget={budget} />
  </Receipt>;
}
