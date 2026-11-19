import { Children, useState } from 'react';
import type { ReactNode } from 'react';
import { Image, Pressable, Text, View } from 'react-native';
import type { Swatch } from '../../api/character';
import { colors, typography } from '../../components/tokens';
import { BiteIcon } from '../../components/BiteIcon';
import { frameColor } from '../../progress/ProgressParts';
import type { LockInfo } from '../../progress/locks';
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
export function OptionCard({ label, icon, fallbackIcon, selected, disabled = false, onPress }: {
  label: string; icon?: string; fallbackIcon?: string; selected: boolean; disabled?: boolean; onPress: () => void;
}) {
  const [focused, setFocused] = useState(false);
  const source = ITEM_ICONS[icon ?? ''] ?? ITEM_ICONS[fallbackIcon ?? ''];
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

/** `locks` (color id -> lock) adds rarity rings and a lock badge; locked colors can still be tried on. */
export function Swatches({ items, value, onChange, label, disabled = false, locks, compact = false, children }: {
  items: Swatch[]; value: string; onChange: (id: string) => void; label: string; disabled?: boolean;
  locks?: Record<string, LockInfo>; compact?: boolean; children?: ReactNode;
}) {
  const [focused, setFocused] = useState<string | null>(null);
  const size = compact ? 44 : 48;
  return <View accessibilityLabel={label} style={[layout.row, { gap: 8 }]}>
    {items.map(s => { const lock = locks?.[s.id]; const ring = lock && lock.rarity !== 'common' ? frameColor(lock.rarity) : null;
      return <Pressable key={s.id} accessibilityRole="button" accessibilityLabel={label + ': ' + s.label + (lock && lock.rarity !== 'common' ? `, ${lock.rarity}` : '') + (lock && !lock.unlocked ? ', locked, try on only' : '')}
      accessibilityState={{ selected: s.id === value, disabled }} disabled={disabled} onPress={() => onChange(s.id)}
      onFocus={() => setFocused(isFocusVisible() ? s.id : null)} onBlur={() => setFocused(null)}
      style={{ width: size, height: size, borderRadius: size / 2, padding: 4, borderWidth: 2,
        borderColor: focused === s.id ? colors.link : s.id === value ? colors.primary : ring ?? 'transparent' }}>
      <View style={{ flex: 1, borderRadius: 20, backgroundColor: s.color, borderWidth: 1, borderColor: colors.border, overflow: 'hidden' }}>
        {s.accent && <View style={{ position: 'absolute', right: 0, bottom: 0, width: 14, height: 14, backgroundColor: s.accent }} />}
      </View>
      {lock && !lock.unlocked && <View style={{ position: 'absolute', right: -2, top: -2, width: 20, height: 20, borderRadius: 10,
        backgroundColor: colors.ink, alignItems: 'center', justifyContent: 'center' }}>
        <BiteIcon name="lock-closed" size={11} color={colors.background} /></View>}
    </Pressable>; })}
    {children}
  </View>;
}
