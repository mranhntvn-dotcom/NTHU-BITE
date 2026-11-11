import { useFocusEffect, useLocalSearchParams } from 'expo-router';
import { useCallback, useEffect, useRef, useState } from 'react';
import { Text, View, useWindowDimensions } from 'react-native';
import type { Audience, ConnectionGroup, FeedScope, Post } from '../../src/api/types';
import { useAuth } from '../../src/auth/AuthProvider';
import { ConnectionsPanel } from '../../src/components/ConnectionsPanel';
import { NotificationBell } from '../../src/components/NotificationBell';
import { PostCard } from '../../src/components/PostCard';
import { PostComposer } from '../../src/components/PostComposer';
import { PhotoBooth } from '../../src/components/PhotoBooth';
import { MotionView } from '../../src/motion/MotionView';
import { colors, typography } from '../../src/components/tokens';
import { UnreadBadge } from '../../src/components/UnreadBadge';
import { BiteButton, BiteEmptyState, BiteError, BiteSheet, FeedSkeleton, IconButton, PageHeader, Screen, layout } from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { useNotifications } from '../../src/notifications/NotificationProvider';

export default function SocialScreen() {
  const { api, state } = useAuth();
  const { width } = useWindowDimensions();
  const columns = width >= 900;
  const notifications = useNotifications();
  const refreshNotifications = notifications.refresh;
  const params = useLocalSearchParams<{ dishId?: string; canteenId?: string; dishName?: string;
    connections?: ConnectionGroup; personId?: string; notificationId?: string }>();
  const [composer, setComposer] = useState(false);
  const [photobooth, setPhotobooth] = useState(false);
  const [connections, setConnections] = useState(false);
  const [scope, setScope] = useState<FeedScope>('own');
  const [offset, setOffset] = useState(0);
  const [revision, setRevision] = useState(0);
  const [overrides, setOverrides] = useState<Record<string, Post>>({});
  const [reference, setReference] = useState<{ dish_id: number; canteen_id: number; name: string } | null>(null);
  const [managing, setManaging] = useState<Post | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback((signal: AbortSignal) => api.posts(offset, signal, scope), [api, offset, scope]);
  const posts = useResource(load, { revision });
  useFocusEffect(useCallback(() => { setRevision(v => v + 1); setOverrides({}); void refreshNotifications(); }, [refreshNotifications]));
  useEffect(() => {
    if (params.dishId && params.canteenId && /^\d+$/.test(params.dishId) && /^\d+$/.test(params.canteenId)) {
      setReference({ dish_id: Number(params.dishId), canteen_id: Number(params.canteenId), name: params.dishName ?? 'Selected dish' });
      setComposer(true);
    }
  }, [params.dishId, params.canteenId, params.dishName]);
  useEffect(() => { if (params.connections) setConnections(true); }, [params.connections, params.notificationId]);
  async function perform(action: () => Promise<unknown>) {
    if (pending.current) return;
    pending.current = true;
    setBusy(true); setError(null);
    try {
      await action(); setManaging(null); setDeleting(false); setOverrides({});
      posts.reload(); await notifications.refresh();
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not update this post.'); }
    finally { pending.current = false; setBusy(false); }
  }
  return <Screen maxWidth={1120}>
    <View style={{ gap: 16 }}>
      <PageHeader title="The club feed" subtitle="Meals, questions and conversations from your campus."
        action={<View style={layout.row}>
        <NotificationBell />
        <View><IconButton title="Connections" name="people-outline" onPress={() => setConnections(true)} />
          <UnreadBadge count={notifications.summary.incoming} /></View>
        <IconButton title="Create post" name="add-circle-outline" onPress={() => setComposer(true)} />
      </View>} />
      <MotionView variant="hero" style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center',
        gap: 24, padding: columns ? 36 : 24, backgroundColor: colors.accent, borderRadius: 28 }}>
        <View style={{ flex: 1, minWidth: 180, gap: 12 }}>
          <Text accessibilityRole="header" style={{ color: colors.onAccent, fontFamily: typography.displayBold,
            fontSize: columns ? 46 : 36, lineHeight: columns ? 49 : 40, letterSpacing: -1.3 }}>A seat on{ '\n' }the bulletin.</Text>
          <Text style={{ color: colors.onAccent, fontFamily: typography.body, fontSize: 16, lineHeight: 24,
            maxWidth: 480 }}>A good lunch deserves a story. Share a fresh frame, ask the campus or settle a food debate.</Text>
        </View>
        <View style={{ gap: 10 }}>
          <BiteButton title="Open photobooth" variant="primary" onPress={() => setPhotobooth(true)} />
          <BiteButton title="Ask a question or poll" onPress={() => setComposer(true)} />
        </View>
      </MotionView>
      <View style={layout.row}>{([['own', 'My posts'], ['following', 'Following'], ['friends', 'Friends'], ['community', 'Community']] as const).map(([value, label]) =>
        <BiteButton key={value} title={label} selected={scope === value} onPress={() => { setScope(value); setOffset(0); setOverrides({}); }} />)}</View>
      <View style={layout.between}><Text style={layout.small}>{scope === 'own' ? 'Your posts, including stories shared only with you.' : scope === 'following' ? 'Posts from the people you follow, within their chosen audience.' : scope === 'friends' ? 'Posts shared with your friends, within their chosen audience.' : 'Community posts are visible to signed-in BITE accounts.'}</Text>
        <BiteButton title="Refresh feed" onPress={() => { setOverrides({}); posts.reload(); }} /></View>
      {posts.error && <BiteError message={posts.error} retry={posts.reload} />}
    </View>
    {posts.loading && <FeedSkeleton />}
    {posts.data?.length === 0 && <View style={{ padding: 16, gap: 12 }}>
      <BiteEmptyState title={scope === 'own' ? 'Share your next bite' : 'Nothing here yet'}
        message={scope === 'own' ? 'Ask a question, capture a meal or start a poll.' : scope === 'community' ? 'Be the first to share a meal with the campus community.' : 'Follow people or connect with friends to see their meals.'} />
      <BiteButton title="Create a post" variant="primary" onPress={() => setComposer(true)} />
    </View>}
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 20, alignItems: 'flex-start' }}>
      {posts.data?.map(post => <MotionView key={post.id} variant="card" style={{
        width: columns ? '48.5%' : '100%', backgroundColor: colors.surface, borderRadius: 24,
        borderWidth: 1, borderColor: colors.border, overflow: 'hidden', paddingTop: 20 }}>
        <PostCard post={overrides[post.id] ?? post}
          onChanged={value => setOverrides(v => ({ ...v, [value.id]: value }))}
          onOptions={() => { setManaging(overrides[post.id] ?? post); setDeleting(false); setError(null); }} />
      </MotionView>)}
    </View>
    <View style={[layout.row, { paddingHorizontal: 16 }]}>
      {offset > 0 && <BiteButton title="Previous posts" onPress={() => { setOffset(v => Math.max(0, v - 20)); setOverrides({}); }} />}
      {posts.data?.length === 20 && <BiteButton title="More posts" onPress={() => { setOffset(v => v + 20); setOverrides({}); }} />}
    </View>
    <BiteSheet title="Connections" visible={connections} onClose={() => setConnections(false)}>
      {connections && <ConnectionsPanel initialGroup={params.connections} focusUserId={params.personId} notificationId={params.notificationId} onOpenProfile={() => setConnections(false)} />}
    </BiteSheet>
    <BiteSheet title="Create a post" visible={composer} onClose={() => setComposer(false)}>
      {composer && <PostComposer reference={reference} onCreated={() => {
        setComposer(false); setReference(null); setOffset(0); setScope('own'); setOverrides({}); posts.reload();
      }} />}
    </BiteSheet>
    <BiteSheet title="The BITE photobooth" visible={photobooth} onClose={() => setPhotobooth(false)}>
      {photobooth && <PhotoBooth onPublished={() => {
        setPhotobooth(false); setOffset(0); setScope('own'); setOverrides({}); posts.reload();
        void refreshNotifications();
      }} />}
    </BiteSheet>
    <BiteSheet title={deleting ? 'Delete this post?' : 'Post options'} visible={!!managing} onClose={() => { if (!busy) setManaging(null); }}>
      {managing?.owner_id === state.user?.id ? <>
        {deleting ? <>
          <Text style={layout.subtitle}>This deletes the post, photo, comments and votes.</Text>
          <BiteButton title="Delete permanently" variant="destructive" disabled={busy}
            onPress={() => { if (managing) void perform(() => api.deletePost(managing.id)); }} />
          <BiteButton title="Keep post" onPress={() => setDeleting(false)} disabled={busy} />
        </> : <>
          <Text style={layout.heading}>Audience</Text>
          {([['private', 'Only me'], ['friends', 'Friends'], ['public', 'Community']] as [Audience, string][]).map(([value, label]) =>
            <BiteButton key={value} title={label} selected={managing?.visibility === value} disabled={busy}
              onPress={() => { if (managing) void perform(() => api.setAudience(managing.id, value)); }} />)}
          <BiteButton title="Delete post" variant="destructive" onPress={() => setDeleting(true)} />
        </>}
      </> : managing && <>
        <BiteButton title={managing.following_author ? 'Unfollow author' : 'Follow author'} disabled={busy}
          onPress={() => { if (managing) void perform(() => managing.following_author ? api.unfollow(managing.owner_id) : api.follow(managing.owner_id)); }} />
        <BiteButton title="Block author" variant="destructive" disabled={busy}
          onPress={() => { if (managing) void perform(() => api.block(managing.owner_id)); }} />
      </>}
      {error && <BiteError message={error} />}
    </BiteSheet>
  </Screen>;
}
