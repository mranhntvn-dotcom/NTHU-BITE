import { useEffect } from 'react';
import type { PropsWithChildren } from 'react';
import { Pressable, Text, View, useWindowDimensions } from 'react-native';
import { useIsFocused } from 'expo-router';
import { brutal, colors, inkOn, palette, typography } from '../components/tokens';
import { useTutorial } from './context';
import { TIPS } from './tips.ts';
import type { TipId } from './tips.ts';

/** Wraps the control a first-visit tip explains; the bubble prints right under it until "Got it". */
export function Tip({ id, inSheet, children }: PropsWithChildren<{ id: TipId; inSheet?: boolean }>) {
  const { tip, requestTip, dismissTip } = useTutorial();
  const { width } = useWindowDimensions(); const tablet = width >= 700 && width < 900; // portrait tablet: span the full column
  const focused = useIsFocused(); // tab screens stay mounted: only the visible one may ask
  useEffect(() => (focused ? requestTip(id, inSheet) : undefined), [focused, id, inSheet, requestTip]);
  return <View>
    {children}
    {tip === id && <View style={{ marginTop: 10, maxWidth: tablet ? undefined : 420, gap: 8, padding: 12, borderRadius: 14, ...brutal.slab(3, colors.background),
      borderLeftWidth: 6, borderLeftColor: palette.amber }}>
      <Text accessibilityRole="alert" style={{ fontFamily: typography.body, fontSize: 15, lineHeight: 21, color: colors.text }}>{TIPS[id]}</Text>
      <Pressable accessibilityRole="button" accessibilityLabel="Got it" onPress={() => dismissTip(id)}
        style={{ alignSelf: 'flex-end', minHeight: 44, minWidth: 44, paddingHorizontal: 16, justifyContent: 'center', borderRadius: 12,
          borderWidth: 2, borderColor: inkOn(palette.amber), backgroundColor: palette.amber }}>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 14, color: inkOn(palette.amber) }}>Got it</Text>
      </Pressable>
    </View>}
  </View>;
}
