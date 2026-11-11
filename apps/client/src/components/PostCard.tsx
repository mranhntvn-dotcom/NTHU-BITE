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
import { colors, typography } from './tokens';
import { BiteButton, BiteError, IconButton, layout } from './ui';

export function PostCard({ post, onChanged, onOptions, onComments }: {
  post: Post; onChanged: (value: Post) => void; onOptions?: () => void; onComments?: () => void;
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
  return <View style={{ gap: 12, paddingBottom: 16 }}>
    <View style={[layout.between, { paddingHorizontal: 16 }]}>
      <ProfileLink userId={post.owner_id} name={post.author_name}
        style={[layout.row, { flex: 1, flexWrap: 'nowrap' }]}>
        <BiteAvatar name={post.author_name} size={36} path={post.owner_id === state.user?.id ? state.user.avatar_path : post.author_avatar_path} />
        <View style={{ flex: 1 }}><Text style={{ color: colors.text, fontFamily: typography.bodyBold, fontSize: 15 }}>{post.author_name}</Text>
          <Text style={layout.small}>{post.purpose === 'legacy' ? 'Meal memory' : post.purpose === 'blog' ? 'Meal blog' : post.purpose === 'poll' ? 'Poll' : 'Question'} · {post.visibility === 'public' ? 'Community' : post.visibility === 'private' ? 'Only me' : 'Friends'}</Text>
          {!!post.canteen_name && <Text style={layout.small}>{post.canteen_name}{post.shop_name ? ' · ' + post.shop_name : ''}</Text>}
        </View>
      </ProfileLink>
      {unread > 0 && <Pressable accessibilityRole="button" accessibilityLabel="View unread post activity"
        style={{ minWidth: 48, minHeight: 48, alignItems: 'center', justifyContent: 'center' }}
        onPress={() => router.push({ pathname: '/post', params: { id: post.id } })}><UnreadBadge count={unread} /></Pressable>}
      {onOptions && <IconButton title="Post options" name="ellipsis-horizontal" onPress={onOptions} />}
    </View>
    {post.image_path && <BitePhoto path={post.image_path} label={post.caption}
      aspect={post.purpose === 'legacy' ? undefined : 4 / 3} />}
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
        <BiteButton title={post.comments_count + ' comments'} onPress={onComments ?? (() => router.push({ pathname: '/post', params: { id: post.id } }))} />
        {post.canteen_id && <BiteButton title="Browse canteen" onPress={() => router.push({ pathname: '/', params: { canteenId: String(post.canteen_id) } })} />}
      </View>
      <Text style={layout.small}>{new Date(post.created_at * 1000).toLocaleString('en-US', { timeZone: 'Asia/Taipei', month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: '2-digit' })} · Taiwan time</Text>
      {error && <BiteError message={error} />}
    </View>
  </View>;
}
