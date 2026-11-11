import type { PropsWithChildren } from 'react';
import { Pressable, Text, View } from 'react-native';
import { BiteIcon } from '../components/BiteIcon';
import { brutal, colors, palette, typography } from '../components/tokens';

/** Bento grid pieces for Profile (Brutal UI phase 3). Tiles are outlined slabs with hard shadows. */

type TileProps = PropsWithChildren<{ tone?: string; flex?: number; testID?: string }>;

export function BentoTile({ tone = palette.surface, flex = 1, testID, children }: TileProps) {
  return <View testID={testID} style={{ ...brutal.slab(4, tone), borderRadius: brutal.radius.card,
    paddingVertical: 14, paddingHorizontal: 12, flex, minWidth: 0, minHeight: brutal.touchTarget, gap: 4 }}>{children}</View>;
}

export function BentoRow({ children, gap = 12 }: PropsWithChildren<{ gap?: number }>) {
  return <View style={{ flexDirection: 'row', gap, alignItems: 'stretch' }}>{children}</View>;
}

function Value({ value, big }: { value: string; big?: boolean }) {
  return <Text numberOfLines={1} style={{ fontFamily: typography.displayBold, color: colors.ink,
    fontSize: big ? 30 : 22, lineHeight: big ? 34 : 27, fontVariant: ['tabular-nums'] }}>{value}</Text>;
}

function Label({ text }: { text: string }) {
  return <Text numberOfLines={1} style={{ fontFamily: typography.bodyBold, color: colors.ink, fontSize: 12,
    letterSpacing: 0.2 }}>{text}</Text>;
}

export type SocialKey = 'following' | 'followers' | 'likes';
const SOCIAL: { key: SocialKey; title: string; tone: string }[] = [
  { key: 'following', title: 'Following', tone: palette.mint },
  { key: 'followers', title: 'Followers', tone: palette.pink },
  { key: 'likes', title: 'Likes', tone: palette.amber },
];

/** Following / Followers open the connections sheet; Likes is a read-only count. */
export function SocialTotalsBento({ totals, onOpen }: {
  totals?: Partial<Record<SocialKey, number>> | null; onOpen: (key: 'following' | 'followers') => void;
}) {
  return <View testID="profile-social-totals"><BentoRow gap={10}>
    {SOCIAL.map(({ key, title, tone }) => {
      const count = totals?.[key];
      const text = count === undefined ? '—' : count.toLocaleString('en-US');
      const body = <><Value value={text} /><Label text={title} /></>;
      if (key === 'likes') {
        return <View key={key} style={{ flex: 1 }} accessible accessibilityLabel={(count ?? 'Unavailable') + ' likes received'}>
          <BentoTile tone={tone}>{body}</BentoTile>
        </View>;
      }
      return <Pressable key={key} accessibilityRole="button" accessibilityLabel={title + ', ' + (count ?? 'unavailable')}
        onPress={() => onOpen(key)} style={({ pressed }) => ({ flex: 1,
          transform: pressed ? [{ translateX: 2 }, { translateY: 2 }] : undefined })}>
        <BentoTile tone={tone}>{body}</BentoTile>
      </Pressable>;
    })}
  </BentoRow></View>;
}

/** Level, CP and badges as a bento block (Profile "Only you" section). */
export function AchievementsBento({ level, cp, badges }: {
  level: number; cp: number; badges: { id: string; name: string; description: string }[];
}) {
  return <View testID="profile-achievements" style={{ gap: 12 }}>
    <BentoRow>
      <BentoTile tone={palette.amber} flex={1.2}>
        <Label text="Level" /><Value value={String(level)} big />
      </BentoTile>
      <BentoTile tone={palette.mint}>
        <Label text="Club points" /><Value value={cp.toLocaleString('en-US')} big />
      </BentoTile>
    </BentoRow>
    {badges.length > 0 && <BentoTile>
      <Label text="Badges" />
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, paddingTop: 6 }}>
        {badges.slice(0, 6).map(badge => <View key={badge.id} accessible accessibilityLabel={badge.name + ': ' + badge.description}
          style={{ flexDirection: 'row', alignItems: 'center', gap: 5, paddingVertical: 6, paddingHorizontal: 10,
            borderRadius: brutal.radius.chip, borderWidth: brutal.thinOutline, borderColor: colors.ink,
            backgroundColor: palette.cream }}>
          <BiteIcon name="ribbon-outline" size={15} color={colors.ink} />
          <Text style={{ fontFamily: typography.bodyBold, color: colors.ink, fontSize: 12 }}>{badge.name}</Text>
        </View>)}
      </View>
    </BentoTile>}
  </View>;
}
