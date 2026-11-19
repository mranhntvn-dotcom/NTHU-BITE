import { Pressable, Text, View } from 'react-native';
import type { Post } from '../api/types';
import { BiteIcon } from '../components/BiteIcon';
import { BitePhoto } from '../components/BitePhoto';
import { brutal, colors, palette, typography } from '../components/tokens';

const KIND = { question: 'QUESTION', poll: 'POLL', blog: 'MEAL BLOG', legacy: 'MEAL BLOG' } as const;
const SUFFIX = { question: ', question', poll: ', poll', blog: ', meal blog', legacy: ', meal blog' } as const;

export function ProfilePostTile({ post, columns, isOwner, onOpen }: { post: Post; columns: 2 | 3; isOwner: boolean; onOpen: () => void }) {
  const label = 'Open your post: ' + post.caption + SUFFIX[post.purpose];
  const date = new Date(post.created_at * 1000).toLocaleDateString('en-US', { timeZone: 'Asia/Taipei', month: 'short', day: 'numeric' });
  const lock = isOwner && post.visibility === 'private';
  const footer = (ink: string) => <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
    <Text style={{ fontFamily: typography.mono, fontSize: 11, color: ink }}>{date}</Text>
    <View style={{ flex: 1 }} />
    {lock && <BiteIcon name="lock-closed" size={12} color={ink} />}
    <BiteIcon name="heart-outline" size={13} color={ink} /><Text style={{ fontFamily: typography.mono, fontSize: 11, color: ink }}>{post.likes_count}</Text>
    <BiteIcon name="chatbubble-outline" size={13} color={ink} /><Text style={{ fontFamily: typography.mono, fontSize: 11, color: ink }}>{post.comments_count}</Text>
  </View>;
  if (post.image_path) return <View style={{ aspectRatio: 1, overflow: 'hidden', borderRadius: 14 }}>
    <BitePhoto path={post.image_path} label={post.caption} square actionLabel={label} onPress={onOpen} />
    <View pointerEvents="none" style={{ position: 'absolute', left: 0, right: 0, bottom: 0, padding: 8, backgroundColor: 'rgba(0,0,0,0.55)' }}>{footer('#FFFFFF')}</View>
  </View>;
  const tint = post.purpose === 'question' ? palette.amber : post.purpose === 'poll' ? palette.mint : colors.surface;
  const ink = post.purpose === 'question' || post.purpose === 'poll' ? palette.onAccent : colors.text;
  return <Pressable accessibilityRole="button" accessibilityLabel={label} onPress={onOpen}
    style={[brutal.slab(3, tint), { aspectRatio: 1, borderRadius: 14, padding: 12, gap: 6, overflow: 'hidden' }]}>
    <Text style={{ fontFamily: typography.monoBold, fontSize: 11, letterSpacing: 0.8, color: ink }}>{KIND[post.purpose]}</Text>
    <Text numberOfLines={columns === 2 ? 5 : 4} style={{ flex: 1, fontFamily: typography.bodyBold, fontSize: 15, lineHeight: 20, color: ink }}>{post.caption}</Text>
    {footer(ink)}
  </Pressable>;
}
