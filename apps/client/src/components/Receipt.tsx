import type { PropsWithChildren, ReactNode } from 'react';
import { Text, View } from 'react-native';
import { brutal, colors, typography } from './tokens';

/**
 * Thermal receipt (Day "Receipt" motif, docs/features/SHARED-PROGRESSION.md section 7):
 * a slip with a scalloped tear at the top and bottom, Space Mono numbers, dashed rules and an
 * optional rubber stamp. Used by Planner, quests and reward receipts.
 */
function Tear({ edge }: { edge: 'top' | 'bottom' }) {
  return <View pointerEvents="none" style={{ position: 'absolute', left: 6, right: 6, height: 10,
    [edge]: -6, flexDirection: 'row', justifyContent: 'space-between', overflow: 'hidden' }}>
    {Array.from({ length: 24 }, (_, i) => <View key={i} style={{ width: 10, height: 10, borderRadius: 5,
      backgroundColor: colors.background, borderWidth: brutal.thinOutline, borderColor: colors.ink }} />)}
  </View>;
}

export function Receipt({ title, meta, stamp, testID, children, footer }: PropsWithChildren<{
  title: string; meta?: string; stamp?: { label: string; tone?: string } | null; testID?: string; footer?: ReactNode;
}>) {
  return <View testID={testID} style={{ ...brutal.slab(4), borderRadius: 6, paddingTop: 20, paddingBottom: 18,
    paddingHorizontal: 16, gap: 10, overflow: 'visible' }}>
    <Tear edge="top" />
    <View style={{ alignItems: 'flex-start', gap: 2, paddingRight: stamp ? 96 : 0 }}>
      <Text accessibilityRole="header" style={{ fontFamily: typography.monoBold, color: colors.text, fontSize: 15,
        letterSpacing: 2 }}>{title}</Text>
      {!!meta && <Text style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 12 }}>{meta}</Text>}
    </View>
    <ReceiptRule />
    {children}
    {footer}
    {stamp && <View pointerEvents="none" accessible accessibilityLabel={stamp.label} style={{ position: 'absolute', right: 14, top: 14,
      borderWidth: 2.5, borderColor: stamp.tone ?? colors.primary, borderRadius: 8, paddingHorizontal: 8, paddingVertical: 3,
      transform: [{ rotate: '-8deg' }], opacity: 0.9 }}>
      <Text style={{ fontFamily: typography.monoBold, color: stamp.tone ?? colors.primary, fontSize: 13, letterSpacing: 2 }}>{stamp.label}</Text>
    </View>}
    <Tear edge="bottom" />
  </View>;
}

export function ReceiptRule() {
  return <View style={{ borderTopWidth: 2, borderColor: colors.ink, borderStyle: 'dashed', opacity: 0.5 }} />;
}

/** One item line: name and a sub line on the left, a mono amount on the right. */
export function ReceiptLine({ name, sub, amount, leading }: {
  name: string; sub?: string; amount?: string; leading?: ReactNode;
}) {
  return <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, minHeight: brutal.touchTarget }}>
    {leading}
    <View style={{ flex: 1, minWidth: 0 }}>
      <Text numberOfLines={2} style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: 15, lineHeight: 20 }}>{name}</Text>
      {!!sub && <Text numberOfLines={1} style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 12 }}>{sub}</Text>}
    </View>
    {!!amount && <Text style={{ fontFamily: typography.monoBold, color: colors.text, fontSize: 15 }}>{amount}</Text>}
  </View>;
}

/** TOTAL line with a budget bar (red when over budget). */
export function ReceiptTotal({ total, budget, label = 'TOTAL' }: { total: number; budget?: number; label?: string }) {
  const over = budget !== undefined && total > budget;
  const ratio = budget ? Math.min(1, total / budget) : 0;
  return <View style={{ gap: 6 }}>
    <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline' }}>
      <Text style={{ fontFamily: typography.monoBold, color: colors.text, fontSize: 16, letterSpacing: 1 }}>{label}</Text>
      <Text style={{ fontFamily: typography.monoBold, color: over ? colors.error : colors.text, fontSize: 20 }}>NT$ {total}</Text>
    </View>
    {budget !== undefined && <>
      <View accessible accessibilityLabel={`NT$ ${total} of a NT$ ${budget} budget`} style={{ height: 10, borderRadius: 5,
        borderWidth: brutal.thinOutline, borderColor: colors.ink, overflow: 'hidden', backgroundColor: colors.neutral }}>
        <View style={{ width: `${Math.round(ratio * 100)}%`, height: '100%', backgroundColor: over ? colors.tomato : colors.mint }} />
      </View>
      <Text style={{ fontFamily: typography.mono, color: over ? colors.error : colors.secondary, fontSize: 12 }}>
        {over ? `NT$ ${total - budget} over the NT$ ${budget} budget` : `NT$ ${budget - total} left of NT$ ${budget}`}</Text>
    </>}
  </View>;
}
