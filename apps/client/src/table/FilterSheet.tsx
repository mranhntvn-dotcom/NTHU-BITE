import { Text, View } from 'react-native';
import { ClubAction, ClubTabs } from '../components/ClubControls';
import { VenuePicker } from '../components/VenuePicker';
import { BiteButton, BiteSheet, layout } from '../components/ui';
import { dateLabel, localDay } from './format';

export type Meal = 'any' | 'lunch' | 'dinner';
export type Filters = { date?: string; meal: Meal; canteen?: number };
export const noFilters: Filters = { meal: 'any' };
export const activeFilterCount = (f: Filters) => Number(!!f.date) + Number(f.meal !== 'any') + Number(!!f.canteen);

export function FilterSheet({ visible, value, onChange, onClose, history }: {
  visible: boolean; value: Filters; onChange: (f: Filters) => void; onClose: () => void; history: boolean;
}) {
  return <BiteSheet title="Table filters" visible={visible} onClose={onClose}>
    {!history && <><Text style={layout.heading}>Day</Text>
      <View style={layout.row}>
        <BiteButton title="Any day" selected={!value.date} onPress={() => onChange({ ...value, date: undefined })} />
        {[0, 1, 2].map(d => <BiteButton key={d} title={d === 0 ? 'Today' : d === 1 ? 'Tomorrow' : dateLabel(localDay(d))} selected={value.date === localDay(d)} onPress={() => onChange({ ...value, date: localDay(d) })} />)}
      </View></>}
    <Text style={layout.heading}>Meal</Text>
    <ClubTabs items={(['any', 'lunch', 'dinner'] as const).map(v => ({ id: v, label: v === 'any' ? 'Any meal' : v === 'lunch' ? 'Lunch' : 'Dinner' }))} value={value.meal} onChange={meal => onChange({ ...value, meal })} />
    <Text style={layout.small}>Lunch 10 AM–4 PM · Dinner 4–11 PM, Taiwan time</Text>
    <Text style={layout.heading}>Canteen</Text>
    <BiteButton title="All canteens" selected={!value.canteen} onPress={() => onChange({ ...value, canteen: undefined })} />
    <VenuePicker selected={value.canteen} onSelect={canteen => onChange({ ...value, canteen })} />
    <BiteButton title="Show tables" variant="primary" onPress={onClose} />
    <ClubAction title="Clear filters" onPress={() => onChange(noFilters)} />
  </BiteSheet>;
}
