import { useFocusEffect, useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useEffect, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { AppState, Pressable, Text, View, useWindowDimensions } from 'react-native';
import type { Audience, BoardTab, ConnectionGroup, Post, PostPurpose } from '../../src/api/types';
import { useAuth } from '../../src/auth/AuthProvider';
import { ConnectionsPanel } from '../../src/components/ConnectionsPanel';
import { NotificationBell } from '../../src/components/NotificationBell';
import { ChatButton } from '../../src/chat/ChatButton';
import { PostCard } from '../../src/components/PostCard';
import { PostComposer } from '../../src/components/PostComposer';
import { PhotoBooth } from '../../src/components/PhotoBooth';
import { RightNow } from '../../src/components/RightNow';
import { toast } from '../../src/components/Toast';
import { MotionView } from '../../src/motion/MotionView';
import { brutal, colors, typography } from '../../src/components/tokens';
import { UnreadBadge } from '../../src/components/UnreadBadge';
import { BiteButton, BiteChip, BiteEmptyState, BiteError, BiteSheet, FeedSkeleton, FlatIconButtonContext, IconButton, PageHeader, Reveal, Screen, layout } from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { assignFeedColumns, FEED_GAP } from '../../src/feed/masonry';
import type { FeedPlacement } from '../../src/feed/masonry';
import { TutorialTarget, useTutorial } from '../../src/tutorial/TutorialProvider';
import { useNotifications } from '../../src/notifications/NotificationProvider';
import { Tip } from '../../src/tutorial/TipBubble';

function FeedPosts({ posts, wide, renderPost }: {
  posts?: Post[]; wide: boolean; renderPost: (post: Post) => ReactNode;
}) {
  const [placement, setPlacement] = useState<FeedPlacement & { heights: ReadonlyMap<string, number> }>();
  if (wide && posts && placement?.posts !== posts) {
    const heights = new Map<string, number>();
    for (const { id } of posts) {
      const height = placement?.heights.get(id);
      if (height !== undefined) heights.set(id, height);
    }
    setPlacement({ ...assignFeedColumns(posts, heights, placement), heights });
    return null;
  }

  if (!wide || !posts || !placement) return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: FEED_GAP, alignItems: 'flex-start' }}>
      {posts?.map(renderPost)}
    </View>
  );

  return <View style={{ flexDirection: 'row', gap: FEED_GAP, alignItems: 'flex-start' }}>
    {([0, 1] as const).map(column => <View key={column} style={{ flex: 1, minWidth: 0, gap: FEED_GAP }}>
      {posts.map((post, index) => placement.assignment[index] === column && (
        <View key={post.id} onLayout={({ nativeEvent: { layout: { height } } }) => {
          if (height <= 0) return;
          // Record height changes for future posts without repacking the current columns.
          setPlacement(current => {
            if (!current || current.heights.get(post.id) === height || !current.posts.some(item => item.id === post.id)) return current;
            return { ...current, heights: new Map(current.heights).set(post.id, height) };
          });
        }}>
          {renderPost(post)}
        </View>
      ))}
    </View>)}
  </View>;
}

export default function SocialScreen() {
  const { api, state } = useAuth(); const router = useRouter();
  const { width } = useWindowDimensions();
  const isMobile = width < 768;
  const wideFeed = width >= 700;
  const notifications = useNotifications();
  const refreshNotifications = notifications.refresh;
  const params = useLocalSearchParams<{ dishId?: string; canteenId?: string; dishName?: string;
    connections?: ConnectionGroup; personId?: string; notificationId?: string }>();
  const [composer, setComposer] = useState(false);
  const [composerPurpose, setComposerPurpose] = useState<PostPurpose>('blog');
  const { complete } = useTutorial();
  useEffect(() => { if (composer) complete('feed-open'); }, [composer, complete]);
  const [photobooth, setPhotobooth] = useState(false);
  const [connections, setConnections] = useState(false);
  const [tab, setTab] = useState<BoardTab>('for_you');
  const [pages, setPages] = useState<string[]>([]);
  const [revision, setRevision] = useState(0);
  const [fresh, setFresh] = useState(0); const [top, setTop] = useState(0);
  const newest = useRef(0);
  const [overrides, setOverrides] = useState<Record<string, Post>>({});
  const [reference, setReference] = useState<{ dish_id: number; canteen_id: number; name: string } | null>(null);
  const [managing, setManaging] = useState<Post | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const [error, setError] = useState<string | null>(null);
  // Cursor pages are fetched together so "Load more" keeps earlier posts and a reload keeps the same span.
  const load = useCallback(async (signal: AbortSignal) => {
    let cursor: string | undefined; const items: Post[] = []; let next: string | null = null;
    for (let i = 0; i <= pages.length; i++) {
      const page = await api.feed(tab, i === 0 ? undefined : cursor, signal);
      items.push(...page.items); next = page.next_cursor;
      if (!next) break; cursor = next;
    }
    return { items, next };
  }, [api, tab, pages]);
  const feed = useResource(load, { revision, retainData: true });
  // Live counts: refetch the same pages every 10 s without touching the shown list. Shown cards only
  // take fresher counts; posts that arrived since go behind the "New posts" pill.
  const [live, setLive] = useState<Post[] | null>(null);
  useEffect(() => setLive(null), [feed.version]);
  useFocusEffect(useCallback(() => {
    let controller: AbortController | null = null;
    const timer = setInterval(() => {
      if (AppState.currentState !== 'active') return;
      controller?.abort(); controller = new AbortController();
      const mine = controller; load(mine.signal).then(r => { if (!mine.signal.aborted) setLive(r.items); }, () => {});
    }, 10000);
    return () => { clearInterval(timer); controller?.abort(); };
  }, [load]));
  const liveById = new Map((live ?? []).map(p => [p.id, p]));
  const shown = feed.data?.items.map(p => liveById.get(p.id) ?? p);
  const shownIds = new Set(shown?.map(p => p.id)); const shownNewest = Math.max(0, ...(shown ?? []).map(p => p.created_at));
  const arrived = (live ?? []).filter(p => !shownIds.has(p.id) && p.created_at > shownNewest).length;
  const newCount = Math.max(fresh, arrived);
  const posts = { ...feed, data: shown };
  useEffect(() => { if (feed.data?.items[0]) newest.current = Math.max(newest.current, feed.data.items[0].created_at); }, [feed.data]);
  const showFresh = () => { setFresh(0); setPages([]); setOverrides({}); setRevision(v => v + 1); setTop(v => v + 1); };
  useFocusEffect(useCallback(() => {
    setRevision(v => v + 1); setOverrides({}); void refreshNotifications();
    // The new-posts pill: ask the server every 45 s while the board is on screen.
    const timer = setInterval(() => {
      if (!newest.current) return;
      api.feedPulse(tab, newest.current).then(r => setFresh(previous => {
        if (r.count > previous) toast(r.count === 1 ? '1 new post on the board.' : `${r.count} new posts on the board.`);
        return r.count;
      }), () => {});
    }, 45000);
    return () => clearInterval(timer);
  }, [refreshNotifications, api, tab]));
  useEffect(() => {
    if (params.dishId && params.canteenId && /^\d+$/.test(params.dishId) && /^\d+$/.test(params.canteenId)) {
      setReference({ dish_id: Number(params.dishId), canteen_id: Number(params.canteenId), name: params.dishName ?? 'Selected dish' });
      setComposerPurpose('blog'); setComposer(true);
    }
  }, [params.dishId, params.canteenId, params.dishName]);
  useEffect(() => { if (params.connections) setConnections(true); }, [params.connections, params.notificationId]);
  async function perform(action: () => Promise<unknown>) {
    if (pending.current) return;
    pending.current = true;
    setBusy(true); setError(null);
    try {
      await action(); setManaging(null); setDeleting(false); setOverrides({});
      toast('Post updated.'); feed.reload(); await notifications.refresh();
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not update this post.'); }
    finally { pending.current = false; setBusy(false); }
  }
  return <FlatIconButtonContext.Provider value={isMobile}><Screen maxWidth={1120}>
    <View style={{ gap: isMobile ? 10 : 16 }}>
      <PageHeader title="Feed" subtitle="What campus is eating today."
        action={<View style={layout.row}>
        <NotificationBell />
        <ChatButton />
        <View><IconButton title="Connections" name="people-outline" onPress={() => setConnections(true)} />
          <UnreadBadge count={notifications.summary.incoming} /></View>
      </View>} />
      <Tip id="tip-snap"><MotionView variant="hero" style={{ flexDirection: 'row', flexWrap: 'wrap', gap: isMobile ? 8 : 10, padding: isMobile ? 12 : 16, borderRadius: 16, ...brutal.slab(4, colors.surface) }}>
        <Text style={{ flexBasis: '100%', fontFamily: typography.monoBold, fontSize: isMobile ? 11 : 12, letterSpacing: 2, color: colors.secondary }}>PRINT A RECEIPT</Text>
        <BiteButton title="Snap your tray" variant="primary" onPress={() => setPhotobooth(true)} />
        <TutorialTarget id="feed-ask"><BiteButton title="Ask the campus" onPress={() => { setComposerPurpose('question'); setComposer(true); }} /></TutorialTarget>
      </MotionView></Tip>
      <RightNow />
      <View style={layout.between}>
        <View style={layout.row}>{([['for_you', 'For you'], ['friends', 'Friends']] as const).map(([value, label]) =>
          <BiteChip key={value} label={label} selected={tab === value} onPress={() => { setTab(value); setPages([]); setOverrides({}); setFresh(0); newest.current = 0; }} />)}</View>
        <IconButton title="Refresh feed" name="refresh-outline" disabled={feed.loading} onPress={showFresh} />
      </View>
      {!isMobile && <Text style={layout.small}>{tab === 'friends' ? 'Friends are people who follow each other. Their Friends and Community posts, newest first.' : 'Your friends, the people you follow and the campus community, newest first. Your own posts live on your Profile too.'}</Text>}
      <Reveal trigger={top} />
      {newCount > 0 && <Pressable accessibilityRole="button" onPress={showFresh}
        style={{ alignSelf: 'center', paddingHorizontal: 18, paddingVertical: 10, borderRadius: 999, ...brutal.slab(3, colors.ink) }}>
        <Text style={{ fontFamily: typography.bodyBold, color: colors.paper }}>{newCount === 1 ? '1 new post · tap to show' : `${newCount} new posts · tap to show`}</Text>
      </Pressable>}
      {posts.error && <BiteError message={posts.error} retry={posts.reload} />}
    </View>
    {posts.loading && !posts.data && <FeedSkeleton />}
    {posts.data?.length === 0 && <View style={{ padding: 16, gap: 12 }}>
      <BiteEmptyState title="Nothing on the board yet"
        message={tab === 'friends' ? 'Add friends at a table, or follow back the people who follow you.' : 'Be the first to print a receipt for the campus.'} />
      <BiteButton title="Create a post" variant="primary" onPress={() => { setComposerPurpose('blog'); setComposer(true); }} />
    </View>}
    <FeedPosts posts={posts.data} wide={wideFeed} renderPost={post => (
      <MotionView key={post.id} variant="card" style={{
        width: '100%', ...brutal.slab(4, colors.surface), borderRadius: 8,
        overflow: 'hidden', paddingTop: isMobile ? 12 : 16 }}>
        <PostCard post={overrides[post.id] ?? post}
          photoAspect={wideFeed ? 4 / 3 : undefined}
          photoCover={wideFeed}
          onChanged={value => setOverrides(v => ({ ...v, [value.id]: value }))}
          onOptions={() => { setManaging(overrides[post.id] ?? post); setDeleting(false); setError(null); }} />
      </MotionView>
    )} />
    {feed.data?.next && <View style={{ alignItems: 'center' }}>
      <BiteButton title={feed.loading ? 'Loading…' : 'Load more posts'} disabled={feed.loading}
        onPress={() => { if (feed.data?.next) setPages(v => [...v, feed.data!.next!]); }} />
    </View>}
    <BiteSheet title="Connections" visible={connections} onClose={() => setConnections(false)}>
      {connections && <ConnectionsPanel initialGroup={params.connections} focusUserId={params.personId} notificationId={params.notificationId} onOpenProfile={() => setConnections(false)} />}
    </BiteSheet>
    <BiteSheet title="Create a post" visible={composer} onClose={() => { setComposer(false); setComposerPurpose('blog'); complete('feed-close'); }}>
      {composer && <PostComposer reference={reference} initialPurpose={composerPurpose} onCreated={() => {
        setComposer(false); setComposerPurpose('blog'); setReference(null); toast('Posted to the board.'); showFresh();
      }} />}
    </BiteSheet>
    <BiteSheet title="The BITE photobooth" visible={photobooth} onClose={() => setPhotobooth(false)}>
      {photobooth && <PhotoBooth onPublished={() => {
        setPhotobooth(false); toast('Your receipt is on the board.'); showFresh();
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
  </Screen></FlatIconButtonContext.Provider>;
}
