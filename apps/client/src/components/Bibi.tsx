import { View } from 'react-native';
import { DAY } from './tokens';

/** Bibi keeps its day colors in both themes: a white bun with ink lines and an amber leaf. */
const colors = { text: DAY.ink, surface: DAY.surface, accent: DAY.amber };

export type BibiMood = 'wave' | 'curious' | 'thinking' | 'happy' | 'eating';
/** Code-native Bite Buddy artwork. Static poses also respect reduced motion. */
export function Bibi({ mood = 'wave', small = false }: { mood?: BibiMood; small?: boolean }) {
  const size = small ? 52 : 88;
  return <View accessible accessibilityLabel={'Bibi, your white bun food buddy with a yellow leaf, ' + mood}
    style={{ width: size + 16, height: size + 16, alignItems: 'center', justifyContent: 'flex-end' }}>
    <View style={{ position: 'absolute', top: 3, left: size / 2, width: size * 0.24, height: size * 0.18,
      backgroundColor: colors.accent, borderWidth: 2, borderColor: colors.text,
      borderTopLeftRadius: 18, borderBottomRightRadius: 18, transform: [{ rotate: '-24deg' }] }} />
    <View style={{ width: size, height: size * 0.82, backgroundColor: colors.surface, borderWidth: 2.5,
      borderColor: colors.text, borderTopLeftRadius: size * 0.55, borderTopRightRadius: size * 0.55,
      borderBottomLeftRadius: size * 0.4, borderBottomRightRadius: size * 0.4, alignItems: 'center', justifyContent: 'center' }}>
      <View style={{ flexDirection: 'row', gap: size * 0.2, marginTop: 8 }}>
        {[0, 1].map(i => <View key={i} style={{ width: 4, height: mood === 'happy' ? 3 : mood === 'curious' ? 8 : 6,
          borderRadius: 4, backgroundColor: colors.text }} />)}
      </View>
      <View style={{ flexDirection: 'row', gap: size * 0.37, marginTop: 2 }}>
        {[0, 1].map(i => <View key={i} style={{ width: size * 0.12, height: 5, borderRadius: 8, backgroundColor: colors.accent }} />)}
      </View>
      <View style={{ width: mood === 'thinking' ? 3 : 12, height: mood === 'eating' ? 9 : 5,
        borderBottomWidth: 2, borderColor: colors.text, borderRadius: 8,
        backgroundColor: mood === 'eating' ? colors.accent : 'transparent' }} />
    </View>
    {mood === 'wave' && <View style={{ position: 'absolute', right: 0, bottom: size * 0.35,
      width: 14, height: 22, borderWidth: 2, borderColor: colors.text, borderRadius: 12,
      backgroundColor: colors.surface, transform: [{ rotate: '25deg' }] }} />}
  </View>;
}
