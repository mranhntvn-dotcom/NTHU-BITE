import { useEffect } from 'react';
import type { PropsWithChildren } from 'react';
import type { StyleProp, ViewStyle } from 'react-native';
import Animated, { useAnimatedStyle, useReducedMotion, useSharedValue, withDelay, withTiming } from 'react-native-reanimated';

export type MotionViewProps = PropsWithChildren<{
  variant?: 'reveal' | 'hero' | 'card' | 'dialog' | 'celebrate';
  triggerKey?: string | number; style?: StyleProp<ViewStyle>; active?: boolean;
  /** Seconds to wait before entering, for staggered lists. */
  delay?: number;
}>;

/** Native fallback intentionally imports no browser or GSAP code. */
export function MotionView({ children, style, triggerKey, active = true, delay = 0 }: MotionViewProps) {
  const reduced = useReducedMotion();
  const progress = useSharedValue(1);
  useEffect(() => {
    if (!active || reduced) { progress.value = 1; return; }
    progress.value = 0;
    progress.value = withDelay(delay * 1000, withTiming(1, { duration: 240 }));
  }, [active, triggerKey, reduced, progress, delay]);
  const animated = useAnimatedStyle(() => ({ opacity: progress.value,
    transform: [{ translateY: (1 - progress.value) * 8 }] }));
  return <Animated.View style={[style, animated]}>{children}</Animated.View>;
}
