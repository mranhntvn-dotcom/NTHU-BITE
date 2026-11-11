import { useState } from 'react';
import { Platform, Pressable, ScrollView, Text, View } from 'react-native';
import type { ComponentProps } from 'react';
import { BiteIcon } from './BiteIcon';
import { colors, typography } from './tokens';
import { isFocusVisible } from './ui';

/** Quiet controls for the two Club spaces; action hierarchy comes from layout. */
export function ClubAction({ title, onPress, icon, disabled = false, light = false }: {
  title: string; onPress: () => void; icon?: ComponentProps<typeof BiteIcon>['name']; disabled?: boolean; light?: boolean;
}) {
  const [focused, setFocused] = useState(false);
  const color = light ? colors.surface : colors.primary;
  return <Pressable accessibilityRole="button" accessibilityLabel={title} disabled={disabled}
    accessibilityState={{ disabled }} onPress={onPress}
    onFocus={() => setFocused(isFocusVisible())} onBlur={() => setFocused(false)}
    style={({ pressed }) => ({ minHeight: 48, paddingHorizontal: 4, paddingVertical: 10,
      borderWidth: 2, borderColor: focused ? color : 'transparent', borderRadius: 8,
      flexDirection: 'row', gap: 8, alignItems: 'center', opacity: disabled ? 0.45 : pressed ? 0.65 : 1 })}>
    {icon && <BiteIcon name={icon} color={color} size={20} />}
    <Text style={{ fontFamily: typography.bodyBold, color, fontSize: 14, lineHeight: 20, flexShrink: 1 }}>{title}</Text>
  </Pressable>;
}

export function ClubTabs<T extends string>({ items, value, onChange }: {
  items: { id: T; label: string }[]; value: T; onChange: (value: T) => void;
}) {
  const [focused, setFocused] = useState<T | null>(null);
  return <ScrollView horizontal showsHorizontalScrollIndicator={false}
    contentContainerStyle={{ gap: 24, paddingHorizontal: 20 }} style={{ flexGrow: 0, borderBottomWidth: 1, borderColor: colors.border }}>
    {items.map(item => <Pressable key={item.id} accessibilityRole="button" accessibilityLabel={item.label}
      accessibilityState={{ selected: value === item.id }}
      {...(Platform.OS === 'web' ? { 'aria-pressed': value === item.id } : {})}
      onPress={() => onChange(item.id)} onFocus={() => setFocused(isFocusVisible() ? item.id : null)} onBlur={() => setFocused(null)}
      style={({ pressed }) => ({ minHeight: 54, paddingTop: 17, paddingBottom: 14,
        borderBottomWidth: 3, borderColor: value === item.id || focused === item.id ? colors.primary : 'transparent', opacity: pressed ? 0.65 : 1 })}>
      <Text style={{ fontFamily: value === item.id ? typography.bodyBold : typography.body,
        fontSize: 15, color: value === item.id ? colors.text : colors.secondary }}>{item.label}</Text>
    </Pressable>)}
  </ScrollView>;
}

export function ClubMenuRow({ title, description, icon, onPress, label }: {
  title: string; description?: string; label?: string; icon: ComponentProps<typeof BiteIcon>['name']; onPress: () => void;
}) {
  const [focused, setFocused] = useState(false);
  return <Pressable accessibilityRole="button" accessibilityLabel={label ? label + ': ' + title : title} onPress={onPress}
    onFocus={() => setFocused(isFocusVisible())} onBlur={() => setFocused(false)}
    style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', gap: 14,
      minHeight: 64, paddingVertical: 12, paddingHorizontal: 8, borderRadius: 10,
      backgroundColor: pressed || focused ? colors.neutral : 'transparent' })}>
    <BiteIcon name={icon} size={23} color={colors.primary} />
    <View style={{ flex: 1, gap: 3 }}><Text style={{ color: colors.text, fontFamily: typography.bodyBold, fontSize: 16 }}>{title}</Text>
      {description && <Text style={{ color: colors.secondary, fontFamily: typography.body, fontSize: 13, lineHeight: 19 }}>{description}</Text>}</View>
    <BiteIcon name="chevron-forward-outline" size={18} color={colors.secondary} />
  </Pressable>;
}
