import { useRouter } from 'expo-router';
import { useRef, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import type { Post } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { useNotifications } from '../notifications/NotificationProvider';
import { BiteAvatar } from './BiteAvatar';
import { ProfileLink } from './ProfileLink';
import { BiteIcon } from './BiteIcon';
import { BitePhoto } from './BitePhoto';
import { UnreadBadge } from './UnreadBadge';
import { ReceiptLine, ReceiptRule } from './Receipt';
import { colors, typography } from './tokens';
import { BiteButton, BiteError, IconButton, layout } from './ui';

const VERDICT = { worth_it: { label: 'WORTH IT', tone: () => colors.primary }, okay: { label: 'OKAY', tone: () => colors.amber },
  skip: { label: 'SKIP IT', tone: () => colors.tomato } } as const;
const KIND = { legacy: 'MEMORY', blog: 'RECEIPT', question: 'QUESTION', poll: 'POLL' } as const;

const clock = (at: number) => new Date(at * 1000).toLocaleTimeString('en-US', { timeZone: 'Asia/Taipei', hour: '2-digit', minute: '2-digit', hour12: false });
const day = (at: number) => new Date(at * 1000).toLocaleDateString('en-US', { timeZone: 'Asia/Taipei', month: 'short', day: 'numeric' });

/** Lunch Board post: a receipt slip whose actions lead to the next step (plan the dish, visit the canteen). */
export function PostCard({ post, onChanged, onOptions, onComments, photoAspect, photoCover = false }: {
  post: Post; onChanged: (value: Post) => void; onOptions?: () => void; onComments?: () => void;
  photoAspect?: number; photoCover?: boolean;
}) {
  const { api, state } = useAuth();
  const notifications = useNotifications();
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const [error, setError] = useState<string | null>(null);
  const unread = notifications.summary.targets.filter(t => t.target_type === 'post' && t.target_id === post.id)
    .reduce((count, target) => count + target.count, 0);
  async function update(action: () => Promise<Post>) {
    if (pending.current) return;
    pending.current = true;
    setBusy(true); setError(null);
    try { onChanged(await action()); await notifications.refresh(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not update this post.'); }
    finally { pending.current = false; setBusy(false); }
  }
  const verdict = post.verdict ? VERDICT[post.verdict] : null;
  const audience = post.visibility === 'public' ? 'COMMUNITY' : post.visibility === 'private' ? 'ONLY ME' : 'FRIENDS';
  return <View style={{ gap: 12, paddingBottom: 16 }}>
    <View style={[layout.between, { paddingHorizontal: 16 }]}>
      <ProfileLink userId={post.owner_id} name={post.author_name}
        style={[layout.row, { flex: 1, flexWrap: 'nowrap' }]}>
        <BiteAvatar name={post.author_name} size={36} path={post.owner_id === state.user?.id ? state.user.avatar_path : post.author_avatar_path} />
        <View style={{ flex: 1 }}><Text style={{ color: colors.text, fontFamily: typography.bodyBold, fontSize: 15 }}>{post.author_name}</Text>
          <Text style={{ fontFamily: typography.mono, fontSize: 11, letterSpacing: 1, color: colors.secondary }}>
            {KIND[post.purpose]} · {day(post.created_at)} {clock(post.created_at)} · {audience}{post.photo_source === 'upload' ? ' · FROM LIBRARY' : ''}</Text>
        </View>
      </ProfileLink>
      {unread > 0 && <Pressable accessibilityRole="button" accessibilityLabel="View unread post activity"
        style={{ minWidth: 48, minHeight: 48, alignItems: 'center', justifyContent: 'center' }}
        onPress={() => router.push({ pathname: '/post', params: { id: post.id } })}><UnreadBadge count={unread} /></Pressable>}
      {onOptions && <IconButton title="Post options" name="ellipsis-horizontal" onPress={onOptions} />}
    </View>
    {(post.dish_name || post.canteen_name) && <View style={{ paddingHorizontal: 16, gap: 6 }}>
      <ReceiptRule />
      <View style={{ paddingRight: verdict ? 124 : 0 }}>
        {post.dish_name ? <ReceiptLine name={post.dish_name.replace(/^\[DEMO\]\s*/, '')}
          sub={[post.canteen_name, post.shop_name].filter(Boolean).join(' · ') || undefined}
          amount={post.dish_price_twd != null ? 'NT$ ' + post.dish_price_twd : undefined} />
          : <Text style={{ fontFamily: typography.mono, color: colors.text, fontSize: 13 }}>{post.canteen_name}{post.shop_name ? ' · ' + post.shop_name : ''}</Text>}
      </View>
      {verdict && <View accessible accessibilityLabel={'Verdict: ' + verdict.label.toLowerCase()} style={{ position: 'absolute', right: 16, top: 12,
        borderWidth: 2.5, borderColor: verdict.tone(), borderRadius: 8, paddingHorizontal: 8, paddingVertical: 3, transform: [{ rotate: '-8deg' }] }}>
        <Text style={{ fontFamily: typography.monoBold, color: verdict.tone(), fontSize: 13, letterSpacing: 2 }}>{verdict.label}</Text>
      </View>}
      <ReceiptRule />
    </View>}
    {post.image_path && <BitePhoto path={post.image_path} label={post.caption}
      aspect={photoAspect ?? (post.purpose === 'legacy' ? undefined : 4 / 5)} cover={photoCover} />}
    <View style={{ paddingHorizontal: 16, gap: 12 }}>
      <Text style={{ color: colors.text, fontFamily: post.purpose === 'question' || post.purpose === 'poll' ? typography.displayBold : typography.body,
        fontSize: post.purpose === 'question' || post.purpose === 'poll' ? 25 : 16,
        lineHeight: post.purpose === 'question' || post.purpose === 'poll' ? 31 : 25 }}>{post.caption}</Text>
      {post.poll && <View style={{ gap: 8 }}>
        {post.poll.options.map(option => {
          const percent = post.poll?.total_votes && option.votes !== null ? Math.round(100 * option.votes / post.poll.total_votes) : 0;
          return <BiteButton key={option.id} title={option.label + (option.votes !== null ? ' · ' + percent + '% (' + option.votes + ')' : '')}
            selected={post.poll?.selected_id === option.id} disabled={busy}
            onPress={() => { void update(() => api.vote(post.id, option.id)); }} />;
        })}
        <Text style={layout.small}>{post.poll.total_votes === null ? 'Vote to see results. You can change your choice.' : post.poll.total_votes + ' votes · Change your choice anytime'}</Text>
      </View>}
      <View style={layout.row}>
        <Pressable accessibilityRole="button" accessibilityLabel={(post.liked ? 'Unlike' : 'Like') + ' post, ' + post.likes_count + ' likes'}
          accessibilityState={{ selected: post.liked, disabled: busy }} disabled={busy}
          onPress={() => { void update(() => api.like(post.id, !post.liked)); }}
          style={({ pressed }) => ({ minHeight: 48, minWidth: 48, paddingRight: 16, gap: 6, alignItems: 'center', flexDirection: 'row', opacity: pressed ? 0.6 : 1 })}>
          <BiteIcon name={post.liked ? 'heart' : 'heart-outline'} size={25} color={post.liked ? colors.notification : colors.text} />
          <Text style={layout.small}>{post.likes_count}</Text>
        </Pressable>
        <BiteButton title={post.comments_count + (post.comments_count === 1 ? ' comment' : ' comments')} onPress={onComments ?? (() => router.push({ pathname: '/post', params: { id: post.id } }))} />
        {post.dish_id != null && post.canteen_id != null ? <BiteButton title="Plan this dish" variant="primary"
          onPress={() => router.push({ pathname: '/planner', params: { selectedDishId: String(post.dish_id), dishName: post.dish_name ?? '',
            canteenId: String(post.canteen_id), action: 'plan' } })} />
          : post.canteen_id != null && <BiteButton title="See this canteen" onPress={() => router.push({ pathname: '/', params: { canteenId: String(post.canteen_id) } })} />}
      </View>
      {error && <BiteError message={error} />}
    </View>
  </View>;
}
