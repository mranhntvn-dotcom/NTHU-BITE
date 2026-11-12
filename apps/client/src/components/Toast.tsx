import { useEffect, useState } from 'react';
import { Text, View } from 'react-native';
import { BiteIcon } from './BiteIcon';
import { brutal, colors, typography } from './tokens';
import { MotionView } from '../motion/MotionView';

type Toast = { id: number; message: string; tone: 'success' | 'error' };
let current: Toast | null = null;
const listeners = new Set<(toast: Toast | null) => void>();
let timer: ReturnType<typeof setTimeout> | undefined;

/** Confirms an action wherever the user is looking: hosts sit on the screen and inside every sheet. */
export function toast(message: string, tone: Toast['tone'] = 'success') {
  current = { id: (current?.id ?? 0) + 1, message, tone };
  listeners.forEach(listener => listener(current));
  clearTimeout(timer);
  timer = setTimeout(() => { current = null; listeners.forEach(listener => listener(null)); }, 3600);
}

export function ToastHost({ inset = 12 }: { inset?: number }) {
  const [shown, setShown] = useState(current);
  useEffect(() => { listeners.add(setShown); return () => { listeners.delete(setShown); }; }, []);
  if (!shown) return null;
  const error = shown.tone === 'error';
  return <View pointerEvents="none" style={{ position: 'absolute', top: inset, left: 12, right: 12, alignItems: 'center', zIndex: 50 }}>
    <MotionView key={shown.id} variant="dialog" style={{ flexDirection: 'row', alignItems: 'center', gap: 10, maxWidth: 520,
      paddingHorizontal: 16, paddingVertical: 12, borderRadius: 14, ...brutal.slab(3, error ? colors.errorSurface : colors.ink) }}>
      <BiteIcon name={error ? 'alert-circle' : 'checkmark-circle'} size={20} color={error ? colors.error : colors.mint} />
      <Text accessibilityRole="alert" accessibilityLiveRegion="polite" style={{ flexShrink: 1, fontFamily: typography.bodyBold, fontSize: 14,
        lineHeight: 20, color: error ? colors.error : colors.paper }}>{shown.message}</Text>
    </MotionView>
  </View>;
}
