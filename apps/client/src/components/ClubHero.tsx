import { useRouter } from 'expo-router';
import { Image, Text, View, useWindowDimensions } from 'react-native';
import type { ImageSourcePropType } from 'react-native';
import { MotionView } from '../motion/MotionView';
import { Bibi } from './Bibi';
import { BiteButton } from './ui';
import { brutal, colors, inkOn, palette, typography } from './tokens';

/** Decorative stickers: category illustrations only, never menu evidence. */
const STICKERS: { art: ImageSourcePropType; tile: string; tilt: string; label: string }[] = [
  { art: require('../../assets/dishes/noodle.png'), tile: palette.mint, tilt: '-7deg', label: 'NOODLES' },
  { art: require('../../assets/dishes/rice.png'), tile: palette.surface, tilt: '4deg', label: 'RICE' },
  { art: require('../../assets/dishes/bao.png'), tile: palette.pink, tilt: '-3deg', label: 'BAO' },
];

function Bubble({ text, tail }: { text: string; tail: 'left' | 'right' }) {
  return <View style={{ ...brutal.slab(3), paddingVertical: 8, paddingHorizontal: 11, borderRadius: 12,
    ...(tail === 'left' ? { borderBottomLeftRadius: 2 } : { borderBottomRightRadius: 2 }) }}>
    <Text style={{ fontFamily: typography.bodyBold, color: colors.ink, fontSize: 12 }}>{text}</Text>
  </View>;
}

/** Discover hero, Brutal UI phase 3: amber slab, sticker tag, dish stickers and an NTHU stamp. */
export function ClubHero() {
  const { width } = useWindowDimensions();
  const router = useRouter();
  const desktop = width >= 1000;
  const small = width < 370;
  return <MotionView variant="hero" style={{ ...brutal.slab(6, colors.amber), borderRadius: brutal.radius.card + 4,
    overflow: 'visible', flexDirection: desktop ? 'row' : 'column', minHeight: desktop ? 340 : 430 }}>
    <View testID="club-hero-copy" style={{ padding: desktop ? 36 : 22, flex: desktop ? 1.25 : undefined, gap: 16 }}>
      <View style={{ alignSelf: 'flex-start', backgroundColor: colors.ink, paddingVertical: 6,
        paddingHorizontal: 12, borderRadius: brutal.radius.chip, transform: [{ rotate: '-2deg' }] }}>
        <Text style={{ fontFamily: typography.bodyBold, color: colors.paper, fontSize: 12,
          letterSpacing: 1.5 }}>YOUR CAMPUS FOOD CLUB</Text>
      </View>
      <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, color: colors.onAccent,
        fontSize: desktop ? 56 : small ? 36 : 44, lineHeight: desktop ? 58 : small ? 40 : 48,
        letterSpacing: -1.6 }}>Good food.{'\n'}Better together<Text style={{ color: colors.tomato }}>!</Text></Text>
      <Text style={{ fontFamily: typography.bodyMedium, color: colors.onAccent, fontSize: 15, lineHeight: 23,
        maxWidth: desktop ? 420 : small ? 190 : 220 }}>
        A small budget. A big appetite. Let’s find your next favorite.
      </Text>
      <View style={{ alignSelf: 'flex-start' }}><BiteButton title="Find a meal" variant="primary"
        onPress={() => router.setParams({ focusSearch: String(Date.now()) })} /></View>
    </View>
    <View testID="club-hero-buddy" style={{ width: desktop ? 220 : 150, minHeight: desktop ? 185 : 150,
      position: desktop ? 'relative' : 'absolute', right: desktop ? undefined : 6, bottom: desktop ? undefined : 6,
      alignItems: 'center', justifyContent: 'center' }}>
      <View style={{ transform: [{ scale: desktop ? 1.65 : 1.1 }], marginTop: 24 }}><Bibi mood="wave" /></View>
      <View style={{ position: 'absolute', top: 14, left: desktop ? -4 : -12 }}>
        <Bubble text="Lunch buddy?" tail="left" />
      </View>
      {desktop && <View style={{ position: 'absolute', bottom: 22, right: -12 }}>
        <Bubble text="Save you a seat." tail="right" />
      </View>}
    </View>
    {desktop && <View testID="club-hero-photo" accessible={false} importantForAccessibility="no-hide-descendants"
      style={{ width: 250, margin: 24, marginLeft: 8, justifyContent: 'center', gap: 14 }}>
      {STICKERS.map((s, i) => <View key={s.label} style={{ ...brutal.slab(4, s.tile), borderRadius: brutal.radius.tile,
        flexDirection: 'row', alignItems: 'center', gap: 10, padding: 8, paddingRight: 14,
        alignSelf: i % 2 ? 'flex-end' : 'flex-start', transform: [{ rotate: s.tilt }] }}>
        <Image source={s.art} resizeMode="contain" style={{ width: 62, height: 62 }} />
        <Text style={{ fontFamily: typography.displayBold, color: inkOn(s.tile), fontSize: 14 }}>{s.label}</Text>
      </View>)}
      <View style={{ position: 'absolute', top: -18, right: -14, width: 74, height: 74, borderRadius: 37,
        borderWidth: brutal.outline, borderColor: colors.error, backgroundColor: colors.paper,
        alignItems: 'center', justifyContent: 'center', transform: [{ rotate: '12deg' }] }}>
        <Text style={{ fontFamily: typography.displayBold, color: colors.error, fontSize: 15 }}>NTHU</Text>
        <Text style={{ fontFamily: typography.bodyBold, color: colors.error, fontSize: 9, letterSpacing: 1 }}>CAMPUS EATS</Text>
      </View>
    </View>}
  </MotionView>;
}
