import { Children, useState } from 'react';
import type { ReactNode } from 'react';
import { Image, Pressable, Text, View } from 'react-native';
import type { Swatch } from '../../api/character';
import { colors, typography } from '../../components/tokens';
import { isFocusVisible, layout } from '../../components/ui';
import { ITEM_ICONS } from '../icons.generated';

export function OptionGrid({ children }: { children: ReactNode }) {
  const [width, setWidth] = useState(0);
  const columns = width < 600 ? Math.min(4, Math.max(3, Math.floor(width / 94))) : Math.floor(width / 104);
  return <View onLayout={event => setWidth(event.nativeEvent.layout.width)} style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
    {Children.toArray(children).map((child, i) => <View key={i} style={{ width: width ? (width - (columns - 1) * 8) / columns : '30%' }}>{child}</View>)}
  </View>;
}

/** Equal-height cards keep selection visible without relying on color alone. */
export function OptionCard({ label, icon, selected, disabled = false, onPress }: {
  label: string; icon?: string; selected: boolean; disabled?: boolean; onPress: () => void;
}) {
  const [focused, setFocused] = useState(false);
  const source = icon ? ITEM_ICONS[icon] : undefined;
  return <Pressable accessibilityRole="button" accessibilityLabel={label} accessibilityState={{ selected, disabled }}
    disabled={disabled} onPress={onPress} onFocus={() => setFocused(isFocusVisible())} onBlur={() => setFocused(false)}
    style={({ pressed }) => ({ width: '100%', minHeight: 124, padding: 6, gap: 4, alignItems: 'center',
      borderRadius: 14, borderWidth: 2, borderColor: focused ? colors.link : selected ? colors.primary : colors.border,
      backgroundColor: pressed || selected ? colors.neutral : colors.surface, opacity: disabled ? 0.5 : 1 })}>
    <View style={{ width: '100%', height: 56, borderRadius: 8, backgroundColor: colors.primary, alignItems: 'center', justifyContent: 'center' }}>
      {source !== undefined ? <Image accessible={false} source={source} style={{ width: '100%', height: 56 }} resizeMode="contain" />
        : <Text style={{ color: colors.surface, fontFamily: typography.bodyBold, fontSize: 22 }}>{label === 'None' ? '—' : label.slice(0, 1)}</Text>}
    </View>
    <Text numberOfLines={2} style={{ minHeight: 32, fontFamily: typography.bodyMedium, fontSize: 12, lineHeight: 16, color: colors.text, textAlign: 'center' }}>{label}</Text>
    <Text style={{ minHeight: 16, fontFamily: typography.bodyBold, fontSize: 11, color: colors.primary }}>{selected ? '✓ Selected' : ''}</Text>
  </Pressable>;
}

export function Swatches({ items, value, onChange, label, disabled = false }: { items: Swatch[]; value: string; onChange: (id: string) => void; label: string; disabled?: boolean }) {
  const [focused, setFocused] = useState<string | null>(null);
  return <View accessibilityLabel={label} style={[layout.row, { gap: 8 }]}>
    {items.map(s => <Pressable key={s.id} accessibilityRole="button" accessibilityLabel={label + ': ' + s.label}
      accessibilityState={{ selected: s.id === value, disabled }} disabled={disabled} onPress={() => onChange(s.id)}
      onFocus={() => setFocused(isFocusVisible() ? s.id : null)} onBlur={() => setFocused(null)}
      style={{ width: 48, height: 48, borderRadius: 24, padding: 4, borderWidth: 2,
        borderColor: focused === s.id ? colors.link : s.id === value ? colors.primary : 'transparent' }}>
      <View style={{ flex: 1, borderRadius: 20, backgroundColor: s.color, borderWidth: 1, borderColor: colors.border, overflow: 'hidden' }}>
        {s.accent && <View style={{ position: 'absolute', right: 0, bottom: 0, width: 14, height: 14, backgroundColor: s.accent }} />}
      </View>
    </Pressable>)}
  </View>;
}
