import { useEffect, useRef, useState } from 'react';
import { Image, Pressable, Text, View, useWindowDimensions } from 'react-native';
import Animated, {
  Easing, useAnimatedStyle, useReducedMotion, useSharedValue, withDelay, withSpring, withTiming,
} from 'react-native-reanimated';
import type { SharedValue } from 'react-native-reanimated';
import { brutal, colors, typography } from '../components/tokens';

/** Plays once per app start (docs/features/SHARED-BRUTAL-UI.md section 4). */
let playedThisLaunch = false;

const LETTERS = ['B', 'I', 'T', 'E', '.'];
const T = { bowl: 0, letters: 380, letterGap: 70, stamp: 820, tagline: 980, exit: 1450, exitLength: 380 };

function Letter({ char, index, progress }: { char: string; index: number; progress: SharedValue<number> }) {
  const style = useAnimatedStyle(() => {
    const local = Math.min(Math.max(progress.value - index, 0), 1);
    return { opacity: local, transform: [{ translateY: (1 - local) * 18 }, { scale: 0.6 + local * 0.4 }] };
  });
  return <Animated.Text style={[{ fontFamily: typography.displayBold, fontSize: 56, lineHeight: 64,
    color: char === '.' ? colors.tomato : colors.ink }, style]}>{char}</Animated.Text>;
}

export function LaunchIntro({ onDone }: { onDone?: () => void }) {
  const [visible, setVisible] = useState(!playedThisLaunch);
  const reduced = useReducedMotion();
  const { height } = useWindowDimensions();
  const bowlY = useSharedValue(reduced ? 0 : -height * 0.45);
  const bowlTilt = useSharedValue(reduced ? -6 : 14);
  const letters = useSharedValue(reduced ? LETTERS.length : 0);
  const stamp = useSharedValue(reduced ? 1 : 0);
  const tagline = useSharedValue(reduced ? 1 : 0);
  const exit = useSharedValue(0);
  const fade = useSharedValue(1);
  const timers = useRef<ReturnType<typeof setTimeout>[]>([]);

  useEffect(() => {
    if (!visible) return;
    playedThisLaunch = true;
    const finish = () => { setVisible(false); onDone?.(); };
    if (reduced) {
      fade.value = withDelay(300, withTiming(0, { duration: 200 }));
      timers.current.push(setTimeout(finish, 520));
    } else {
      bowlY.value = withSpring(0, { damping: 9, stiffness: 140, mass: 0.8 });
      bowlTilt.value = withSpring(-6, { damping: 7, stiffness: 120 });
      letters.value = withDelay(T.letters, withTiming(LETTERS.length,
        { duration: T.letterGap * LETTERS.length + 160, easing: Easing.out(Easing.cubic) }));
      stamp.value = withDelay(T.stamp, withSpring(1, { damping: 16, stiffness: 300 }));
      tagline.value = withDelay(T.tagline, withTiming(1, { duration: 260 }));
      exit.value = withDelay(T.exit, withTiming(1, { duration: T.exitLength, easing: Easing.in(Easing.cubic) }));
      timers.current.push(setTimeout(finish, T.exit + T.exitLength + 20));
    }
    const pending = timers.current;
    return () => { pending.forEach(clearTimeout); };
  }, [visible, reduced, onDone, bowlY, bowlTilt, letters, stamp, tagline, exit, fade]);

  const layer = useAnimatedStyle(() => ({ opacity: fade.value,
    transform: [{ translateY: -exit.value * height }] }));
  const bowl = useAnimatedStyle(() => ({ transform: [{ translateY: bowlY.value }, { rotate: `${bowlTilt.value}deg` }] }));
  const stampStyle = useAnimatedStyle(() => ({ opacity: Math.min(stamp.value * 2, 1),
    transform: [{ scale: Math.max(2.2 - stamp.value * 1.2, 0.9) }, { rotate: '-12deg' }] }));
  const taglineStyle = useAnimatedStyle(() => ({ opacity: tagline.value,
    transform: [{ translateY: (1 - tagline.value) * 8 }] }));

  if (!visible) return null;
  const skip = () => { timers.current.forEach(clearTimeout); setVisible(false); onDone?.(); };
  return <Animated.View pointerEvents="box-none" style={[{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0,
    zIndex: 1000, backgroundColor: colors.background }, layer]}>
    <Pressable accessibilityRole="button" accessibilityLabel="Skip intro" onPress={skip}
      style={{ flex: 1, alignItems: 'center', justifyContent: 'center', gap: 22 }}>
      <Animated.View style={bowl}>
        <View style={{ width: 148, height: 148, ...brutal.slab(6, colors.amber), borderRadius: 34,
          alignItems: 'center', justifyContent: 'center' }}>
          <Image source={require('../../assets/dishes/noodle.png')} style={{ width: 124, height: 124 }} />
        </View>
      </Animated.View>
      <View style={{ alignItems: 'center' }}>
        <View style={{ flexDirection: 'row' }} accessible accessibilityRole="header" accessibilityLabel="NTHU BITE">
          {LETTERS.map((char, index) => <Letter key={index} char={char} index={index} progress={letters} />)}
        </View>
        <Animated.View style={[{ position: 'absolute', right: -58, top: -40, paddingHorizontal: 10, paddingVertical: 4,
          ...brutal.slab(3, colors.tomato), borderRadius: 10 }, stampStyle]}>
          <Text style={{ fontFamily: typography.displayBold, fontSize: 14, letterSpacing: 1, color: colors.onAccent }}>NTHU</Text>
        </Animated.View>
      </View>
      <Animated.Text style={[{ fontFamily: typography.bodyBold, fontSize: 15, color: colors.secondary }, taglineStyle]}>
        Discover. Eat. Connect. Remember.
      </Animated.Text>
    </Pressable>
  </Animated.View>;
}
