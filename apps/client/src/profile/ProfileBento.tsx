import { createContext, useContext } from 'react';
import type { PropsWithChildren, ReactNode } from 'react';
import { Pressable, Text, View } from 'react-native';
import type { ClubStats, MealLog } from '../api/club';
import type { PairStreak } from '../api/types';
import { BiteIcon } from '../components/BiteIcon';
import { DishArt } from '../components/DishArt';
import { brutal, colors, inkOn, palette, typography } from '../components/tokens';

/** Text color for the tile the text sits on (dark on bright fills in both themes). */
const TileInk = createContext<string | undefined>(undefined);
const useInk = () => useContext(TileInk) ?? colors.text;

/**
 * Profile bento grid (Brutal UI phase 3, "4 · Profile (bento grid)" board in the BITE Style Lab).
 * Every number comes from the API; a tile with no data says so instead of showing a guess.
 */

type TileProps = PropsWithChildren<{ tone?: string; flex?: number; testID?: string; minHeight?: number }>;

export function BentoTile({ tone = palette.surface, flex = 1, testID, minHeight, children }: TileProps) {
  return <View testID={testID} style={{ ...brutal.slab(4, tone), borderRadius: brutal.radius.card + 4,
    paddingVertical: 12, paddingHorizontal: 12, flex, minWidth: 0,
    minHeight: minHeight ?? brutal.touchTarget, gap: 3 }}><TileInk.Provider value={inkOn(tone)}>{children}</TileInk.Provider></View>;
}

export function BentoRow({ children, gap = 12 }: PropsWithChildren<{ gap?: number }>) {
  return <View style={{ flexDirection: 'row', gap, alignItems: 'stretch' }}>{children}</View>;
}

function Value({ value, size = 22 }: { value: string; size?: number }) {
  return <Text numberOfLines={1} style={{ fontFamily: typography.displayBold, color: useInk(),
    fontSize: size, lineHeight: Math.round(size * 1.15), fontVariant: ['tabular-nums'] }}>{value}</Text>;
}

function Label({ text }: { text: string }) {
  return <Text numberOfLines={1} style={{ fontFamily: typography.bodyBold, color: useInk(), fontSize: 12,
    letterSpacing: 0.2 }}>{text}</Text>;
}

function Caption({ text }: { text: string }) {
  return <Text numberOfLines={2} style={{ fontFamily: typography.bodyMedium, color: useInk(), fontSize: 12,
    lineHeight: 16 }}>{text}</Text>;
}

const n = (value: number) => value.toLocaleString('en-US');

/* ---------- Social totals ---------- */

export type SocialKey = 'following' | 'followers' | 'likes';
// Colors are read at render time: `palette` is rewritten in place when the theme changes.
const SOCIAL: { key: SocialKey; title: string }[] = [
  { key: 'following', title: 'Following' },
  { key: 'followers', title: 'Followers' },
  { key: 'likes', title: 'Likes' },
];

/** Following / Followers open the connections sheet; Likes is a read-only count. */
export function SocialTotalsBento({ totals, onOpen }: {
  totals?: Partial<Record<SocialKey, number>> | null; onOpen: (key: 'following' | 'followers') => void;
}) {
  return <View testID="profile-social-totals"><BentoRow gap={10}>
    {SOCIAL.map(({ key, title }) => {
      const tone = palette.surface;
      const count = totals?.[key];
      const body = <><Value value={count === undefined ? '—' : n(count)} /><Label text={title} /></>;
      if (key === 'likes') {
        return <View key={key} style={{ flex: 1 }} accessible accessibilityLabel={(count ?? 'Unavailable') + ' likes received'}>
          <BentoTile tone={tone}>{body}</BentoTile>
        </View>;
      }
      return <Pressable key={key} accessibilityRole="button" accessibilityLabel={title + ', ' + (count ?? 'unavailable')}
        onPress={() => onOpen(key)} style={({ pressed }) => ({ flex: 1,
          transform: [{ translateX: pressed ? 2 : 0 }, { translateY: pressed ? 2 : 0 }] })}>
        <BentoTile tone={tone}>{body}</BentoTile>
      </Pressable>;
    })}
  </BentoRow></View>;
}

/* ---------- Avatar tile ---------- */

function RoundButton({ label, icon, onPress }: { label: string; icon: 'shirt-outline' | 'cart-outline'; onPress: () => void }) {
  return <Pressable accessibilityRole="button" accessibilityLabel={label} onPress={onPress}
    style={({ pressed }) => ({ width: 44, height: 44, borderRadius: 22, alignItems: 'center', justifyContent: 'center',
      borderWidth: brutal.thinOutline, borderColor: colors.ink, backgroundColor: palette.surface, ...brutal.shadow(2),
      transform: [{ translateX: pressed ? 1 : 0 }, { translateY: pressed ? 1 : 0 }] })}>
    <BiteIcon name={icon} size={22} color={colors.ink} />
  </Pressable>;
}

/** Mint tile that holds the 3D character; `onCustomize` adds the owner's shortcut to the Studio. */
export function AvatarTile({ stage, onCustomize, onShop, flex = 1 }: {
  stage: ReactNode; onCustomize?: () => void; onShop?: () => void; flex?: number;
}) {
  return <View testID="profile-character-panel" style={{ ...brutal.slab(4, palette.mint),
    borderRadius: brutal.radius.card + 4, padding: 8, flex, minWidth: 0, gap: 6 }}>
    <View style={{ flex: 1, borderRadius: brutal.radius.card, overflow: 'hidden', justifyContent: 'center' }}>{stage}</View>
    {onCustomize && <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 10 }}>
      <RoundButton label="Customize avatar" icon="shirt-outline" onPress={onCustomize} />
      {onShop && <RoundButton label="Open shop" icon="cart-outline" onPress={onShop} />}
    </View>}
  </View>;
}

/* ---------- Owner-only stat tiles ---------- */

function bestStreak(streaks?: PairStreak[] | null) {
  return (streaks ?? []).filter(s => s.state !== 'expired').sort((a, b) => b.count - a.count)[0];
}

export function StreakTile({ streaks }: { streaks?: PairStreak[] | null }) {
  const best = bestStreak(streaks);
  return <View style={{ flex: 1 }} accessible accessibilityLabel={best
    ? `Streak ${best.count} with ${best.partner_name}` : 'No meal streak yet'}>
    <BentoTile tone={palette.amber} testID="profile-streak">
      <Label text="Streak" />
      <Value value={best ? String(best.count) : '0'} size={32} />
      <Caption text={best ? `with ${best.partner_name}${best.state === 'recoverable' ? ' · recover it' : ''}` : 'Share a meal to start'} />
    </BentoTile>
  </View>;
}

export function MealsTile({ month }: { month?: ClubStats | null }) {
  return <View style={{ flex: 1 }} accessible accessibilityLabel={month ? `${month.meal_count} meals logged this month` : 'Meals logged unavailable'}>
    <BentoTile testID="profile-meals">
      <Label text="Meals logged" />
      <Value value={month ? n(month.meal_count) : '—'} size={32} />
      <Caption text="this month" />
    </BentoTile>
  </View>;
}

const WEEKDAY = ['S', 'M', 'T', 'W', 'T', 'F', 'S'];

/** Bars of known calories per day this week, with a dashed line at the daily average. */
export function WeekCaloriesTile({ week }: { week?: ClubStats | null }) {
  const days = (week?.trend ?? []).map(day => ({
    date: day.date, letter: WEEKDAY[new Date(day.date + 'T00:00:00Z').getUTCDay()],
    kcal: day.meal_count > 0 ? day.known_kcal ?? 0 : 0, meals: day.meal_count,
  }));
  const unknownOnly = days.some(d => d.meals > 0) && !days.some(d => d.kcal > 0);
  const logged = days.filter(d => d.kcal > 0);
  const average = logged.length ? Math.round(logged.reduce((sum, d) => sum + d.kcal, 0) / logged.length) : 0;
  const max = Math.max(1, ...days.map(d => d.kcal), average);
  const CHART = 78;
  const summary = logged.length
    ? `Known calories this week: ${days.map(d => `${d.date} ${d.kcal ? n(d.kcal) + ' kcal' : 'none'}`).join(', ')}. Average ${n(average)} kcal per logged day.`
    : 'No calories logged this week.';
  return <View accessible accessibilityLabel={summary} testID="profile-week-calories">
    <BentoTile minHeight={140}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline', gap: 8 }}>
        <Text style={{ fontFamily: typography.bodyBold, color: colors.ink, fontSize: 13 }}>Calories this week</Text>
        <Text style={{ fontFamily: typography.bodyMedium, color: colors.inkSoft, fontSize: 12 }}>
          {logged.length ? `avg ${n(average)} kcal / day` : unknownOnly ? 'no calorie data yet' : 'nothing logged yet'}</Text>
      </View>
      <View style={{ height: CHART + 18, marginTop: 6 }}>
        <View style={{ height: CHART, flexDirection: 'row', alignItems: 'flex-end', justifyContent: 'space-between', gap: 6 }}>
          {days.map(d => <View key={d.date} style={{ flex: 1, alignItems: 'center' }}>
            {d.kcal > 0 ? <View style={{ width: '78%', height: Math.max(8, Math.round(d.kcal / max * CHART)),
              borderRadius: 6, borderWidth: brutal.thinOutline, borderColor: colors.ink,
              backgroundColor: d.kcal > average ? palette.tomato : palette.mint }} />
              : d.meals > 0 ? <View style={{ width: '78%', height: 22, borderRadius: 6, borderWidth: brutal.thinOutline,
                borderColor: colors.ink, backgroundColor: palette.cream, alignItems: 'center', justifyContent: 'center' }}>
                <Text style={{ fontFamily: typography.bodyBold, color: colors.ink, fontSize: 11 }}>?</Text></View>
              : <View style={{ width: '40%', height: 3, borderRadius: 2, backgroundColor: colors.inkSoft, opacity: 0.4 }} />}
          </View>)}
        </View>
        {logged.length > 0 && <View pointerEvents="none" style={{ position: 'absolute', left: 0, right: 0,
          top: CHART - Math.round(average / max * CHART), borderTopWidth: 2, borderColor: colors.ink, borderStyle: 'dashed' }} />}
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', gap: 6, marginTop: 4 }}>
          {days.map(d => <Text key={d.date} style={{ flex: 1, textAlign: 'center', fontFamily: typography.bodyBold,
            color: colors.ink, fontSize: 11 }}>{d.letter}</Text>)}
        </View>
      </View>
      {!!week && week.nutrition_coverage < week.meal_count && days.some(d => d.meals > 0) &&
        <Text style={{ fontFamily: typography.body, color: colors.inkSoft, fontSize: 11 }}>
          {unknownOnly ? '? = meals logged, but the menu has no calorie data for them.' : 'Known catalog values only; ? = no calorie data.'}</Text>}
    </BentoTile>
  </View>;
}

export function SpendTile({ week }: { week?: ClubStats | null }) {
  const actual = week?.actual_spend_twd;
  const value = !week ? '—' : actual != null ? `NT$ ${n(actual)}` : `NT$ ${n(week.catalog_estimate_twd)}`;
  const caption = !week ? 'unavailable' : actual != null
    ? (week.spend_coverage < week.meal_count ? `logged for ${week.spend_coverage} of ${week.meal_count} meals` : 'from your meal log') : 'est. from menu prices';
  return <View style={{ flex: 1 }} accessible accessibilityLabel={`${value} ${caption}`}>
    <BentoTile tone={palette.pink} testID="profile-spend">
      <Label text="Spent this week" /><Value value={value} size={22} /><Caption text={caption} />
    </BentoTile>
  </View>;
}

export function BuddyTile({ streaks }: { streaks?: PairStreak[] | null }) {
  const top = [...(streaks ?? [])].sort((a, b) => b.count - a.count)[0];
  return <View style={{ flex: 1 }} accessible accessibilityLabel={top
    ? `Top table buddy ${top.partner_name}, ${top.count} shared meals in the streak` : 'No table buddy yet'}>
    <BentoTile tone={palette.coral} testID="profile-buddy">
      <Label text="Top table buddy" />
      <Value value={top ? top.partner_name : '—'} size={20} />
      <Caption text={top ? `${top.count} meal${top.count === 1 ? '' : 's'} in a row` : 'Join a table to meet one'} />
    </BentoTile>
  </View>;
}

/** The dish logged most often in the recent meal log. */
export function MostEatenTile({ logs }: { logs?: MealLog[] | null }) {
  const counts = new Map<number, { log: MealLog; count: number }>();
  for (const log of logs ?? []) {
    const entry = counts.get(log.dish_id);
    counts.set(log.dish_id, { log: entry?.log ?? log, count: (entry?.count ?? 0) + 1 });
  }
  const top = [...counts.values()].sort((a, b) => b.count - a.count)[0];
  const name = top?.log.snapshot.dish_name.replace(/^\[DEMO\]\s*/, '');
  const venue = top?.log.snapshot.canteen_name.replace(/^\[DEMO\]\s*/, '');
  return <View accessible accessibilityLabel={top ? `Most eaten: ${name} at ${venue}, ${top.count} times` : 'No meals logged yet'}
    testID="profile-most-eaten" style={{ ...brutal.slab(4), borderRadius: brutal.radius.card + 4,
      flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 10, paddingHorizontal: 12 }}>
    {top ? <DishArt dish={{ id: top.log.dish_id, name: top.log.snapshot.dish_name }} size={48} />
      : <View style={{ width: 48, height: 48, borderRadius: brutal.radius.tile, borderWidth: brutal.thinOutline,
        borderColor: colors.ink, backgroundColor: palette.amber, alignItems: 'center', justifyContent: 'center' }}>
        <BiteIcon name="restaurant-outline" size={22} color={colors.onAccent} /></View>}
    <View style={{ flex: 1, minWidth: 0 }}>
      <Text style={{ fontFamily: typography.bodyBold, color: colors.inkSoft, fontSize: 12 }}>Most eaten</Text>
      <Text numberOfLines={1} style={{ fontFamily: typography.bodyBold, color: colors.ink, fontSize: 15 }}>
        {top ? `${name} · ${venue}` : 'Log a meal to see your favorite'}</Text>
    </View>
    {top && <View style={{ paddingVertical: 4, paddingHorizontal: 8, borderRadius: 10, borderWidth: brutal.thinOutline,
      borderColor: colors.ink, backgroundColor: palette.paper }}>
      <Text style={{ fontFamily: typography.bodyBold, color: colors.ink, fontSize: 14 }}>×{top.count}</Text>
    </View>}
  </View>;
}

/* ---------- Achievements ("Only you" section) ---------- */

export function AchievementsBento({ level, cp, badges }: {
  level: number; cp: number; badges: { id: string; name: string; description: string }[];
}) {
  return <View testID="profile-achievements" style={{ gap: 12 }}>
    <BentoRow>
      <BentoTile tone={palette.amber} flex={1.2}><Label text="Level" /><Value value={String(level)} size={30} /></BentoTile>
      <BentoTile tone={palette.mint}><Label text="Club points" /><Value value={n(cp)} size={30} /></BentoTile>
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
