import { useRouter } from 'expo-router';
import { Image, Text, View, useWindowDimensions } from 'react-native';
import { MotionView } from '../motion/MotionView';
import { Bibi } from './Bibi';
import { BiteButton, layout } from './ui';
import { colors, typography } from './tokens';

/** Match the chosen Club composition; the photo is brand illustration, never menu evidence. */
export function ClubHero() {
  const { width } = useWindowDimensions();
  const router = useRouter();
  const desktop = width >= 1000;
  return <MotionView variant="hero" style={{ backgroundColor: colors.accent, borderRadius: 30,
    overflow: 'hidden', flexDirection: desktop ? 'row' : 'column', minHeight: desktop ? 340 : 440 }}>
    <View testID="club-hero-copy" style={{ padding: desktop ? 36 : 24, flex: desktop ? 1.25 : undefined, gap: 17 }}>
      <Text style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: 12,
        letterSpacing: 1.5 }}>YOUR CAMPUS FOOD CLUB</Text>
      <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, color: colors.text,
        fontSize: desktop ? 56 : width < 370 ? 38 : 46, lineHeight: desktop ? 57 : width < 370 ? 40 : 48,
        letterSpacing: -1.8 }}>Good food.{ '\n' }Better together<Text style={{ color: colors.terracotta }}>!</Text></Text>
      <Text style={{ fontFamily: typography.body, color: colors.text, fontSize: 15, lineHeight: 23 }}>
        A small budget. A big appetite.{ '\n' }Let’s find your next favorite.
      </Text>
      <View style={{ alignSelf: 'flex-start' }}><BiteButton title="Find a meal" variant="primary"
        onPress={() => router.setParams({ focusSearch: String(Date.now()) })} /></View>
    </View>
    <View testID="club-hero-buddy" style={{ width: desktop ? 220 : 150, minHeight: desktop ? 185 : 150,
      position: desktop ? 'relative' : 'absolute', right: desktop ? undefined : 6, bottom: desktop ? undefined : 4,
      alignItems: 'center', justifyContent: 'center' }}>
      <View style={{ transform: [{ scale: desktop ? 1.65 : 1.1 }], marginTop: 24 }}><Bibi mood="wave" /></View>
      <View style={{ position: 'absolute', top: 18, left: desktop ? -4 : -8, padding: 9,
        borderRadius: 12, borderBottomLeftRadius: 2, backgroundColor: colors.surface }}>
        <Text style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: 12 }}>Lunch buddy?</Text>
      </View>
      {desktop && <View style={{ position: 'absolute', bottom: 24, right: -10, padding: 10,
        borderRadius: 12, borderBottomRightRadius: 2, backgroundColor: colors.surface }}>
        <Text style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: 12 }}>Save you a seat.</Text>
      </View>}
    </View>
    {desktop && <View testID="club-hero-photo" style={{ width: 240, margin: 24, marginLeft: 8,
      borderTopLeftRadius: 140, borderTopRightRadius: 140, borderBottomLeftRadius: 22,
      borderBottomRightRadius: 22, overflow: 'hidden', backgroundColor: colors.surface }}>
      <Image source={require('../../assets/club/dumplings.webp')} accessibilityLabel="Illustrative plate of dumplings"
        style={{ width: '100%', height: '100%', position: 'absolute' }} resizeMode="cover" />
      <View style={{ position: 'absolute', bottom: 12, left: 12, right: 12, padding: 12, borderRadius: 14, backgroundColor: colors.surface }}>
        <Text style={[layout.small, { color: colors.text, textAlign: 'center' }]}>A little bite of happiness.</Text>
        <Text style={{ fontFamily: typography.body, fontSize: 10, color: colors.secondary, textAlign: 'center' }}>Club illustration</Text>
      </View>
    </View>}
  </MotionView>;
}
