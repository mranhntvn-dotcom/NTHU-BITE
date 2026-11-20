import { Image, Text, View } from 'react-native';
import { useReducedMotion } from 'react-native-reanimated';
import { colors, palette, typography } from './tokens';
import { BiteButton, layout } from './ui';

// The team's rickroll GIF; reduced motion gets a still frame of our own sprite instead.
const GIF = require('../../assets/vision/rickroll.gif') as number;
const STILL = require('../../assets/vision/dance-01.png') as number;
const LABEL = 'Animated dancer: this feature is still under construction';

function Dancer() {
  const reduced = useReducedMotion();
  return <Image source={reduced ? STILL : GIF} accessibilityLabel={LABEL}
    style={{ width: 160, height: 160, borderRadius: 12 }} resizeMode="contain" />;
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
