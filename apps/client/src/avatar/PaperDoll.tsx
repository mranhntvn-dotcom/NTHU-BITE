import { View } from 'react-native';
import type { Look } from './look';

/** Flat chibi stand-in drawn from the same look: no GPU, no network. Used when 3D fails. */
export function PaperDoll({ look, height = 200 }: { look: Look; height?: number }) {
  const h = height * Math.min(1.12, Math.max(0.85, look.scale)); const u = h / 8;
  const wide = 1 + (look.morphs.width - 50) / 200; const head = 1 + (look.morphs.head - 50) / 250;
  const has = (m: string) => look.meshes.includes(m);
  const dress = look.meshes.some(m => m.startsWith('Dress_')), outer = look.meshes.some(m => m.startsWith('Outer_'));
  const skirt = has('Bottom_pleated') || has('Bottom_ruffle'), shorts = has('Bottom_shorts');
  const torso = outer ? look.colors.Outer : dress ? look.colors.Dress : (look.colors.TopStripe ?? look.colors.TopKnit ?? look.colors.Top ?? look.colors.Underwear);
  const long = dress || skirt;
  return <View accessible accessibilityLabel="Avatar preview" style={{ height, alignItems: 'center', justifyContent: 'flex-end' }}>
    <View style={{ width: u * 2.6 * head, height: u * 2.4 * head, borderRadius: u * 1.3, backgroundColor: look.colors.Skin, borderTopWidth: u * 0.7, borderColor: look.colors.Hair }} />
    <View style={{ width: u * 2.1 * wide, height: u * (long ? 2.6 : 1.8), marginTop: u * 0.05, borderTopLeftRadius: u * 0.6, borderTopRightRadius: u * 0.6, borderBottomLeftRadius: long ? u * 0.3 : 4, borderBottomRightRadius: long ? u * 0.3 : 4, backgroundColor: long && !outer ? (dress ? look.colors.Dress : look.colors.Bottom) : torso }} />
    {!long && <View style={{ flexDirection: 'row', gap: u * 0.12 }}>
      {[0, 1].map(i => <View key={i} style={{ width: u * 0.85 * wide, height: u * (shorts ? 0.7 : 1.4), backgroundColor: look.colors.Bottom }} />)}
    </View>}
    <View style={{ flexDirection: 'row', gap: u * 0.4 }}>{[0, 1].map(i => <View key={i} style={{ width: u * 0.55, height: u * (shorts || long ? 0.7 : 0.15), backgroundColor: look.colors.Skin }} />)}</View>
    <View style={{ flexDirection: 'row', gap: u * 0.2 }}>{[0, 1].map(i => <View key={i} style={{ width: u * 0.9, height: u * 0.4, borderRadius: u * 0.2, backgroundColor: look.colors.Shoes }} />)}</View>
  </View>;
}
