import { Pressable, Text, View } from 'react-native';
import type {
  Achievement, ClaimResult, Leaderboard, Milestone, ProgressMe, Quest, Rarity, StampBook, Unlock,
} from '../api/progress';
import { RARITY_LABEL } from '../api/progress';
import { normalizeRarity } from './locks';
import { BiteIcon } from '../components/BiteIcon';
import { Receipt, ReceiptLine, ReceiptRule } from '../components/Receipt';
import { brutal, colors, currentTheme, palette, typography } from '../components/tokens';
import { BiteButton, BiteSheet } from '../components/ui';

/** Progression UI pieces (docs/features/SHARED-PROGRESSION.md sections 1–4). */

const n = (v: number) => v.toLocaleString('en-US');

/** Frame color per rarity; Night Market uses lantern colors (spec section 3). */
export function frameColor(value: Rarity | string | null | undefined) {
  const night = currentTheme() === 'night';
  switch (value ? normalizeRarity(value) : null) {
    case 'rare': return night ? '#3BE8D0' : palette.forest;
    case 'epic': return palette.amber;
    case 'legendary': return night ? '#FF5FA2' : palette.tomato;
    case 'seasonal': return palette.pink;
    default: return colors.ink;
  }
}

export function RarityTag({ rarity: raw }: { rarity: Rarity | string }) {
  const rarity = normalizeRarity(raw);
  const tone = frameColor(rarity);
  return <View style={{ alignSelf: 'flex-start', paddingHorizontal: 8, paddingVertical: 2, borderRadius: brutal.radius.chip,
    borderWidth: brutal.thinOutline, borderColor: tone }}>
    <Text style={{ fontFamily: typography.monoBold, fontSize: 10, letterSpacing: 1, color: rarity === 'common' ? colors.text : tone }}>
      {RARITY_LABEL[rarity].toUpperCase()}</Text>
  </View>;
}

/** Thin bar with an ink outline. */
export function Meter({ value, max, tone = palette.mint, label }: { value: number; max: number; tone?: string; label: string }) {
  const ratio = max > 0 ? Math.max(0, Math.min(1, value / max)) : 0;
  return <View accessible accessibilityLabel={label} style={{ height: 12, borderRadius: 6, borderWidth: brutal.thinOutline,
    borderColor: colors.ink, backgroundColor: colors.neutral, overflow: 'hidden' }}>
    <View style={{ width: `${Math.round(ratio * 100)}%`, height: '100%', backgroundColor: tone }} />
  </View>;
}

/** Level card: big level number, XP bar to the next level, coins, season and stamp counters. */
export function LevelCard({ me, compact = false }: { me: ProgressMe; compact?: boolean }) {
  return <View testID="progress-level" style={{ ...brutal.slab(5, palette.amber), borderRadius: brutal.radius.card + 4, padding: compact ? 14 : 18, gap: 10 }}>
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 14 }}>
      <View style={{ width: compact ? 64 : 76, height: compact ? 64 : 76, borderRadius: 40, borderWidth: brutal.outline,
        borderColor: palette.onAccent, backgroundColor: colors.surface,
        alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: 10, color: colors.text, letterSpacing: 1 }}>LEVEL</Text>
        <Text style={{ fontFamily: typography.displayBold, fontSize: compact ? 24 : 30, lineHeight: compact ? 28 : 34, color: colors.text }}>{me.level}</Text>
      </View>
      <View style={{ flex: 1, gap: 6, minWidth: 0 }}>
        <Text style={{ fontFamily: typography.monoBold, color: palette.onAccent, fontSize: 13 }}>
          {n(me.xp_into_level)} / {n(me.xp_for_next_level)} XP</Text>
        <Meter value={me.xp_into_level} max={me.xp_for_next_level} tone={palette.mint}
          label={`${n(me.xp_into_level)} of ${n(me.xp_for_next_level)} XP to level ${me.level + 1}`} />
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
          {[['Coins', n(me.coins)], ['Stamps', n(me.stamps.dishes + me.stamps.venues)], ['Gold', n(me.stamps.gold)],
            ['Closet', `${me.collection.unlocked}/${me.collection.total}`]].map(([k, v]) =>
            <Text key={k} style={{ fontFamily: typography.mono, color: palette.onAccent, fontSize: 12 }}>
              <Text style={{ fontFamily: typography.monoBold }}>{v}</Text> {k.toLowerCase()}</Text>)}
        </View>
      </View>
    </View>
    {!compact && <Text style={{ fontFamily: typography.mono, color: palette.onAccent, fontSize: 12 }}>
      SEASON {me.season.id} · TIER {me.season.tier} · {n(me.season.xp)} XP</Text>}
  </View>;
}

/** A quest as an order ticket with a notch, progress, reward and a Claim button. */
export function QuestTicket({ quest, onClaim, busy }: { quest: Quest; onClaim: (quest: Quest) => void; busy?: boolean }) {
  const done = quest.status !== 'active';
  const claimed = quest.status === 'claimed';
  return <View testID={`quest-${quest.id}`} style={{ ...brutal.slab(3, claimed ? colors.neutral : colors.surface), borderRadius: 12,
    flexDirection: 'row', overflow: 'hidden', opacity: claimed ? 0.75 : 1 }}>
    <View style={{ width: 54, alignItems: 'center', justifyContent: 'center', backgroundColor: done ? palette.mint : palette.amber,
      borderRightWidth: 2, borderStyle: 'dashed', borderColor: colors.ink }}>
      <BiteIcon name={claimed ? 'checkmark-done-outline' : done ? 'gift-outline' : quest.period === 'daily' ? 'sunny-outline' : 'calendar-outline'}
        size={22} color={palette.onAccent} />
    </View>
    <View style={{ flex: 1, minWidth: 0, padding: 12, gap: 6 }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', gap: 8 }}>
        <Text style={{ flex: 1, fontFamily: typography.bodyBold, color: colors.text, fontSize: 15 }}>{quest.title}</Text>
        <Text style={{ fontFamily: typography.monoBold, color: colors.text, fontSize: 12 }}>+{quest.reward.xp} XP{quest.reward.coins ? ` · +${quest.reward.coins}¢` : ''}</Text>
      </View>
      <Text style={{ fontFamily: typography.body, color: colors.secondary, fontSize: 13 }}>{quest.description}</Text>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <View style={{ flex: 1 }}><Meter value={quest.progress} max={quest.target}
          label={`${quest.title}: ${quest.progress} of ${quest.target}`} tone={done ? palette.mint : palette.amber} /></View>
        <Text style={{ fontFamily: typography.mono, color: colors.text, fontSize: 12 }}>{Math.min(quest.progress, quest.target)}/{quest.target}</Text>
      </View>
      {quest.status === 'completed' && <View style={{ alignSelf: 'flex-start' }}>
        <BiteButton variant="primary" title={busy ? 'Claiming…' : 'Claim reward'} disabled={busy} onPress={() => onClaim(quest)} /></View>}
      {claimed && <Text style={{ fontFamily: typography.monoBold, color: colors.primary, fontSize: 12, letterSpacing: 1 }}>CLAIMED</Text>}
    </View>
  </View>;
}

/** The "reward receipt" printed after a claim or for unseen unlocks. */
export function RewardReceipt({ visible, onClose, result, unlocks, onEquip }: {
  visible: boolean; onClose: () => void; result?: ClaimResult | null; unlocks?: Unlock[]; onEquip?: () => void;
}) {
  const items = unlocks ?? result?.unlocks ?? [];
  const leveled = result && result.level_after > result.level_before;
  return <BiteSheet title="Reward" visible={visible} onClose={onClose}>
    <Receipt testID="reward-receipt" title="BITE · REWARD" meta={result ? result.quest.title.toUpperCase() : 'NEW IN YOUR CLOSET'}
      stamp={{ label: leveled ? 'LEVEL UP' : 'EARNED', tone: leveled ? colors.error : colors.primary }}>
      {result && <>
        <ReceiptLine name="Experience" amount={`+${result.granted.xp} XP`} />
        {result.granted.coins > 0 && <ReceiptLine name="Bite Coins" amount={`+${result.granted.coins}`} />}
        {leveled && <ReceiptLine name="Level" amount={`${result.level_before} → ${result.level_after}`} />}
      </>}
      {items.length > 0 && <>
        {result && <ReceiptRule />}
        {items.map(item => <View key={item.key} style={{ gap: 4, paddingVertical: 4 }}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
            <Text style={{ flex: 1, fontFamily: typography.bodyBold, color: colors.text, fontSize: 16 }}>{item.label}</Text>
            <RarityTag rarity={item.rarity} />
          </View>
          <Text style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 12 }}>{item.source_text}</Text>
        </View>)}
      </>}
    </Receipt>
    {items.length > 0 && onEquip && <BiteButton variant="primary" title="Equip now" onPress={onEquip} />}
    <BiteButton title="Nice!" onPress={onClose} />
  </BiteSheet>;
}

const STAMP_TONES = ['amber', 'coral', 'pink', 'mint', 'tomato'] as const;  // looked up per render: themes rewrite `palette`

/** Food Passport page: one round stamp per venue (paper, gold or empty) and milestone rows. */
export function StampPage({ book }: { book: StampBook }) {
  return <View testID="passport-stamps" style={{ gap: 14 }}>
    <View style={{ ...brutal.slab(5), borderRadius: brutal.radius.card + 4, padding: 14, flexDirection: 'row', flexWrap: 'wrap', gap: 12,
      justifyContent: 'flex-start' }}>
      {book.venues.map((venue, i) => {
        const got = venue.tier !== 'none';
        const gold = venue.tier === 'gold';
        const date = venue.first_at ? new Date(venue.first_at * 1000) : null;
        return <View key={venue.canteen_id} accessible style={{ width: 72, alignItems: 'center', gap: 4 }}
          accessibilityLabel={`${venue.name}: ${got ? (gold ? 'gold stamp' : 'paper stamp') : 'not stamped yet'}`}>
          <View style={{ width: 64, height: 64, borderRadius: 32, alignItems: 'center', justifyContent: 'center', padding: 4,
            borderWidth: brutal.outline, borderStyle: got ? 'solid' : 'dashed', borderColor: got ? colors.ink : colors.secondary,
            backgroundColor: gold ? palette.amber : got ? palette[STAMP_TONES[i % STAMP_TONES.length]] : 'transparent',
            transform: [{ rotate: `${((i * 37) % 20) - 10}deg` }] }}>
            {got ? <>
              {gold && <BiteIcon name="star" size={14} color={palette.onAccent} />}
              <Text style={{ fontFamily: typography.displayBold, fontSize: 10, color: palette.onAccent, textAlign: 'center' }}>
                {date ? `${['JAN','FEB','MAR','APR','MAY','JUN','JUL','AUG','SEP','OCT','NOV','DEC'][date.getUTCMonth()]} ${date.getUTCDate()}` : 'STAMP'}</Text>
            </> : <Text style={{ fontFamily: typography.displayBold, fontSize: 18, color: colors.secondary }}>?</Text>}
          </View>
          <Text numberOfLines={2} style={{ fontFamily: typography.bodyBold, fontSize: 11, textAlign: 'center',
            color: got ? colors.text : colors.secondary }}>{venue.name.replace(/^\[DEMO\]\s*/, '')}</Text>
        </View>;
      })}
    </View>
    <View style={{ gap: 10 }}>{book.milestones.map(m => <MilestoneRow key={m.id} milestone={m} />)}</View>
  </View>;
}

function MilestoneRow({ milestone: m }: { milestone: Milestone }) {
  return <View style={{ gap: 6 }}>
    <View style={{ flexDirection: 'row', justifyContent: 'space-between', gap: 8 }}>
      <Text style={{ flex: 1, fontFamily: typography.bodyBold, color: colors.text, fontSize: 14 }}>{m.reached ? '✓ ' : ''}{m.label}</Text>
      <Text style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 12 }}>
        {Math.min(m.progress, m.target)}/{m.target}{m.reward.unlock_key ? ' · item' : ''} · +{m.reward.xp} XP</Text>
    </View>
    <Meter value={m.progress} max={m.target} tone={m.reached ? palette.mint : palette.amber} label={`${m.label}: ${m.progress} of ${m.target}`} />
  </View>;
}

const MEDAL: Record<string, string> = { bronze: '#C07A3A', silver: '#9AA3AE', gold: palette.amber };

export function AchievementShelf({ items }: { items: Achievement[] }) {
  return <View testID="achievement-shelf" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
    {items.map(a => <View key={a.id} accessible accessibilityLabel={`${a.label}: ${a.tier ?? 'not earned yet'}`}
      style={{ ...brutal.slab(2, a.tier ? MEDAL[a.tier] : colors.surface), borderRadius: brutal.radius.chip, paddingVertical: 6,
        paddingHorizontal: 12, flexDirection: 'row', alignItems: 'center', gap: 6, opacity: a.tier ? 1 : 0.7 }}>
      <BiteIcon name="ribbon-outline" size={15} color={a.tier ? palette.onAccent : colors.text} />
      <Text style={{ fontFamily: typography.bodyBold, color: a.tier ? palette.onAccent : colors.text, fontSize: 12 }}>
        {a.label}{a.next_target ? ` · ${a.progress}/${a.next_target}` : ''}</Text>
    </View>)}
  </View>;
}

export function LeaderboardList({ board }: { board: Leaderboard }) {
  if (board.items.length === 0) return <Text style={{ fontFamily: typography.body, color: colors.secondary, fontSize: 13 }}>
    Nobody here yet. Friends appear when they show their level; campus and faculty boards list people who opted in.</Text>;
  return <View testID="leaderboard" style={{ gap: 8 }}>
    {board.items.map(row => <View key={row.user_id} style={{ ...brutal.slab(row.is_self ? 4 : 2, row.is_self ? palette.mint : colors.surface),
      borderRadius: 12, padding: 10, flexDirection: 'row', alignItems: 'center', gap: 10 }}>
      <Text style={{ width: 34, fontFamily: typography.monoBold, fontSize: 16, color: row.is_self ? palette.onAccent : colors.text }}>#{row.rank}</Text>
      <View style={{ width: 12, height: 12, borderRadius: 6, backgroundColor: frameColor(row.frame), borderWidth: 1.5, borderColor: colors.ink }} />
      <Text numberOfLines={1} style={{ flex: 1, fontFamily: typography.bodyBold, fontSize: 15, color: row.is_self ? palette.onAccent : colors.text }}>
        {row.display_name}{row.is_self ? ' (you)' : ''}</Text>
      <Text style={{ fontFamily: typography.mono, fontSize: 12, color: row.is_self ? palette.onAccent : colors.secondary }}>LV {row.level} · {n(row.xp)} XP</Text>
    </View>)}
  </View>;
}

/** Small chip: level plus a rarity dot, for Profile, lobby and feed author rows. */
export function LevelChip({ level, frame, onPress }: { level: number; frame?: Rarity | null; onPress?: () => void }) {
  const body = <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6, paddingVertical: 4, paddingHorizontal: 10,
    borderRadius: brutal.radius.chip, borderWidth: brutal.thinOutline, borderColor: frameColor(frame), backgroundColor: colors.surface }}>
    <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: frameColor(frame) }} />
    <Text style={{ fontFamily: typography.monoBold, fontSize: 12, color: colors.text }}>LV {level}</Text>
  </View>;
  return onPress ? <Pressable accessibilityRole="button" accessibilityLabel={`Level ${level}. Open your club pass`} onPress={onPress}
    style={{ minHeight: brutal.touchTarget, justifyContent: 'center', alignSelf: 'flex-start' }}>{body}</Pressable> : body;
}

/** Visitor view of someone's progress; each block appears only if that person allows it. */
export function PublicProgressCard({ data }: { data: import('../api/progress').PublicProgress }) {
  const blocks = [data.level !== undefined, !!data.collection, !!data.stamps, !!data.badges?.length, !!data.streaks?.length];
  if (!blocks.some(Boolean)) return null;
  return <View testID="public-progress" style={{ ...brutal.slab(4), borderRadius: brutal.radius.card + 4, padding: 14, gap: 10,
    borderColor: data.frame ? frameColor(data.frame) : colors.ink }}>
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
      {data.level !== undefined && <LevelChip level={data.level} frame={data.frame} />}
      {data.frame && normalizeRarity(data.frame) !== 'common' && <RarityTag rarity={data.frame} />}
      {data.collection && <Text style={{ fontFamily: typography.mono, color: colors.text, fontSize: 12 }}>
        CLOSET {data.collection.unlocked}/{data.collection.total}</Text>}
    </View>
    {data.stamps && <Text style={{ fontFamily: typography.mono, color: colors.text, fontSize: 12 }}>
      {data.stamps.dishes} DISH · {data.stamps.venues.length} VENUE · {data.stamps.gold} GOLD STAMPS</Text>}
    {data.streaks?.map((s, i) => <Text key={i} style={{ fontFamily: typography.mono, color: colors.text, fontSize: 12 }}>
      STREAK {s.count}{s.partner_name ? ` WITH ${s.partner_name.toUpperCase()}` : ''}</Text>)}
    {!!data.badges?.length && <AchievementShelf items={data.badges.filter(b => b.tier)} />}
  </View>;
}
