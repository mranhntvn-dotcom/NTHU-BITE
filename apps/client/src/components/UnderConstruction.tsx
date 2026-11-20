import { useEffect, useState } from 'react';
import { AppState, Image, Text, View } from 'react-native';
import { useReducedMotion } from 'react-native-reanimated';
import { colors, palette, typography } from './tokens';
import { BiteButton, layout } from './ui';

// To switch to a team-supplied GIF, drop assets/vision/rickroll.gif in and replace <Dancer /> below with
// <Image source={require('../../assets/vision/rickroll.gif')} style={{ width: 160, height: 160 }} accessibilityLabel={LABEL} />.
const FRAMES = [
  require('../../assets/vision/dance-01.png'), require('../../assets/vision/dance-02.png'),
  require('../../assets/vision/dance-03.png'), require('../../assets/vision/dance-04.png'),
  require('../../assets/vision/dance-05.png'), require('../../assets/vision/dance-06.png'),
  require('../../assets/vision/dance-07.png'), require('../../assets/vision/dance-08.png'),
  require('../../assets/vision/dance-09.png'), require('../../assets/vision/dance-10.png'),
] as number[];
const LABEL = 'Animated dancer: this feature is still under construction';

function Dancer() {
  const reduced = useReducedMotion();
  const [frame, setFrame] = useState(0);
  const [active, setActive] = useState(AppState.currentState === 'active');
  useEffect(() => {
    const sub = AppState.addEventListener('change', state => setActive(state === 'active'));
    return () => sub.remove();
  }, []);
  useEffect(() => {
    if (reduced || !active) return;
    const timer = setInterval(() => setFrame(n => (n + 1) % FRAMES.length), 110);
    return () => clearInterval(timer);
  }, [reduced, active]);
  return <Image source={FRAMES[reduced ? 0 : frame]} accessibilityLabel={LABEL} style={{ width: 160, height: 160 }} />;
}

/** Playful stand-in for BITE Vision dish recognition, which is not finished. */
export function UnderConstruction({ onReceipt, onFallback }: { onReceipt: () => void; onFallback: () => void }) {
  return <View style={{ gap: 10, alignItems: 'center', padding: 12, borderRadius: 14, backgroundColor: palette.mint, borderWidth: 2, borderColor: colors.ink }}>
    <Dancer />
    <Text accessibilityRole="header" style={{ fontFamily: typography.bodyBold, fontSize: 17, color: colors.onAccent, textAlign: 'center' }}>
      Never gonna give you up… on this feature 🕺</Text>
    <Text style={[layout.small, { color: colors.onAccent, textAlign: 'center' }]}>
      Dish recognition is still under construction. Receipt scanning already works. Try it on the right!</Text>
    <BiteButton title="Scan a receipt instead" variant="primary" onPress={onReceipt} />
    <BiteButton title="Pick from a canteen" onPress={onFallback} />
  </View>;
}
