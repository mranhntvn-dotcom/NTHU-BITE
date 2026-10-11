import { useFocusEffect, useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Text, View } from 'react-native';
import { ApiError } from '../../src/api/client.ts';
import type { Audience, FeedScope, Post } from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { BiteAvatar } from '../../src/components/BiteAvatar';
import { BitePhoto } from '../../src/components/BitePhoto';
import { PhotoComposer } from '../../src/components/PhotoComposer';
import { ConnectionsPanel } from '../../src/components/ConnectionsPanel';
import { colors } from '../../src/components/tokens';
import {
  BiteButton, BiteEmptyState, BiteError, BiteSheet, FeedSkeleton, IconButton, PageHeader, Screen, layout,
} from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';

export default function SocialScreen() {
  const { api, state } = useAuth();
  const router = useRouter();
  const { dishId, canteenId, dishName } = useLocalSearchParams<{
    dishId?: string; canteenId?: string; dishName?: string;
  }>();
  const [composer, setComposer] = useState(false);
  const [connections, setConnections] = useState(false);
  const [scope, setScope] = useState<FeedScope>('own');
  const [audience, setAudience] = useState<Audience>('private');
  const [managing, setManaging] = useState<Post | null>(null);
  const [revision, setRevision] = useState(0);
  useFocusEffect(useCallback(() => { setRevision(value => value + 1); }, []));
  const [expanded, setExpanded] = useState<string | null>(null);
  const [reference, setReference] = useState<{ dish_id: number; canteen_id: number; name: string } | null>(null);
  useEffect(() => {
    if (typeof dishId === 'string' && typeof canteenId === 'string' &&
      /^[1-9][0-9]*$/.test(dishId) && /^[1-9][0-9]*$/.test(canteenId)) {
      setReference({ dish_id: Number(dishId), canteen_id: Number(canteenId),
        name: typeof dishName === 'string' ? dishName : 'Selected dish' });
      setComposer(true);
    }
  }, [dishId, canteenId, dishName]);
  const [offset, setOffset] = useState(0);
  const [deleting, setDeleting] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const load = useCallback((signal: AbortSignal) => api.posts(offset, signal, scope), [api, offset, scope]);
  const posts = useResource(load, { revision });

  async function update(action: () => Promise<unknown>) {
    if (busy) return;
    setBusy(true); setError(null);
    try { await action(); setManaging(null); posts.reload(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not update this post.'); }
    finally { setBusy(false); }
  }

  async function remove(id: string) {
    setBusy(true); setError(null);
    try {
      await api.deletePost(id); setDeleting(null); setOffset(0); posts.reload();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : 'Could not delete your post.');
    } finally { setBusy(false); }
  }

  return <Screen maxWidth={470} edgeToEdge>
    <View style={{ paddingHorizontal: 16 }}>
      <PageHeader title="NTHU BITE" brand
        action={<View style={layout.row}>
          <IconButton title="Connections" name="people-outline" onPress={() => setConnections(true)} />
          <IconButton title="Create post" name="add-circle-outline" onPress={() => { setAudience('private'); setComposer(true); }} />
        </View>} />
    </View>
    <View style={[layout.row, { paddingHorizontal: 16 }]}>
      {([['own', 'My posts'], ['following', 'Following'], ['friends', 'Friends'], ['community', 'Community']] as const)
        .map(([value, label]) => <BiteButton key={value} title={label} selected={scope === value}
          onPress={() => { setScope(value); setOffset(0); }} />)}
    </View>
    <View style={[layout.between, { paddingHorizontal: 16 }]}>
      <Text style={[layout.small, { flex: 1 }]}>{scope === 'own' ? 'Your posts · check each audience' :
        scope === 'following' ? 'Community posts from people you follow' :
          scope === 'friends' ? 'Posts shared by your accepted friends' : 'All signed-in BITE accounts · NTHU membership not verified'}</Text>
      <IconButton title="Refresh posts" name="refresh-outline" onPress={posts.reload} disabled={posts.loading} />
    </View>
    {error && <BiteError message={error} />}
    {posts.loading && <FeedSkeleton />}
    {posts.error && <BiteError message={posts.error} retry={posts.reload} />}
    {posts.data?.length === 0 && <View style={{ paddingHorizontal: 16 }}>
      <BiteEmptyState title="Start with your next meal" message="A photo, a few words, a moment worth keeping." />
      <BiteButton title="Create your first post" variant="primary" onPress={() => setComposer(true)} />
    </View>}
    {posts.data?.map(post => <View key={post.id} style={{ gap: 12, paddingBottom: 12 }}>
      <View style={[layout.between, { paddingHorizontal: 16 }]}>
        <View style={[layout.row, { flex: 1, flexWrap: 'nowrap' }]}>
          <BiteAvatar name={post.author_name} size={36} path={post.owner_id === state.user?.id ? state.user.avatar_path : undefined} />
          <View style={{ flex: 1 }}><Text style={{ fontSize: 14, fontWeight: '600', color: colors.text }}>
            {post.author_name}</Text>
            <Text style={layout.small}>{new Date(post.created_at * 1000).toLocaleDateString()} · {post.visibility === 'public' ? 'Community' : post.visibility}</Text></View>
        </View>
        <IconButton title="Post options" name="ellipsis-horizontal" disabled={busy} onPress={() => setManaging(post)} />
      </View>
      <BitePhoto path={post.image_path} label={post.caption || 'Your food photo'} />
      <View style={{ paddingHorizontal: 16, gap: 8 }}>
        {!!post.caption && <Text style={{ fontSize: 14, lineHeight: 22, color: colors.text }}>
          <Text style={{ fontWeight: '600' }}>{post.author_name} </Text>
          {post.caption.length > 180 && expanded !== post.id ? post.caption.slice(0, 180) + '…' : post.caption}</Text>}
        {post.caption.length > 180 && <BiteButton title={expanded === post.id ? 'Less caption' : 'More caption'}
          onPress={() => setExpanded(value => value === post.id ? null : post.id)} />}
        {(post.dish_id || post.canteen_id) && <BiteButton title="Browse linked canteen"
          onPress={() => router.push({ pathname: '/', params: {
            canteenId: post.canteen_id ? String(post.canteen_id) : '',
          } })} />}
      </View>
      <View style={layout.divider} />
    </View>)}
    {((posts.data?.length ?? 0) >= 20 || offset > 0) && <View style={layout.row}>
      <BiteButton title="Previous posts" disabled={offset === 0 || posts.loading}
        onPress={() => setOffset(value => Math.max(0, value - 20))} />
      <BiteButton title="More posts" disabled={posts.data?.length !== 20 || posts.loading}
        onPress={() => setOffset(value => value + 20)} />
    </View>}
    <BiteSheet title="Connections" visible={connections} onClose={() => { setConnections(false); posts.reload(); }}>
      {connections && <ConnectionsPanel />}
    </BiteSheet>
    <BiteSheet title="Post options" visible={managing !== null} onClose={() => setManaging(null)}>
      {managing && (managing.owner_id === state.user?.id ? <>
        <Text style={layout.subtitle}>Choose who can see this post and its photo.</Text>
        <Text style={layout.small}>Community includes every signed-in BITE account. They are not verified NTHU students.</Text>
        {(['private', 'friends', 'public'] as const).map(value => <BiteButton key={value}
          title={'Share with ' + (value === 'public' ? 'Community' : value === 'private' ? 'only me' : 'Friends')}
          selected={managing.visibility === value} disabled={busy}
          onPress={() => { void update(() => api.setAudience(managing.id, value)); }} />)}
        <BiteButton title="Delete post" variant="destructive" disabled={busy}
          onPress={() => { setDeleting(managing.id); setManaging(null); }} />
      </> : <>
        <BiteButton title={managing.following_author ? 'Unfollow author' : 'Follow author'} disabled={busy}
          onPress={() => { void update(() => managing.following_author ? api.unfollow(managing.owner_id) : api.follow(managing.owner_id)); }} />
        <Text style={layout.small}>Blocking removes friendship and both follows, and hides shared albums until you reconnect.</Text>
        <BiteButton title="Block author" variant="destructive" disabled={busy}
          onPress={() => { void update(() => api.block(managing.owner_id)); }} />
      </>)}
      {error && <BiteError message={error} />}
    </BiteSheet>
    <BiteSheet title="New food moment" visible={composer} onClose={() => setComposer(false)}>
      {reference && <View style={layout.section}>
        <Text style={layout.subtitle}>Posting about {reference.name}</Text>
        <BiteButton title="Remove dish reference" onPress={() => setReference(null)} />
      </View>}
      <Text style={layout.heading}>Audience</Text>
      <View style={layout.row}>{(['private', 'friends', 'public'] as const).map(value => <BiteButton key={value}
        title={value === 'public' ? 'Community' : value === 'private' ? 'Private' : 'Friends'} selected={audience === value}
        onPress={() => setAudience(value)} />)}</View>
      <Text style={layout.small}>{audience === 'private' ? 'Only you can view this post.' :
        audience === 'friends' ? 'Only your accepted friends can view this post. Following does not grant access.' :
          'Every signed-in BITE account can view this post. Accounts are not verified NTHU students.'}</Text>
      <PhotoComposer title="Save post" submit={data => api.createPost({ ...data,
        visibility: audience,
        dish_id: reference?.dish_id, canteen_id: reference?.canteen_id })}
        onCreated={() => { setOffset(0); setScope('own'); setReference(null); setComposer(false); posts.reload(); }} />
    </BiteSheet>
    <BiteSheet title="Delete this moment?" visible={deleting !== null} onClose={() => setDeleting(null)}>
      <Text style={layout.subtitle}>This permanently deletes the post and its photo.</Text>
      <BiteButton title="Delete permanently" variant="destructive" disabled={busy}
        onPress={() => { if (deleting) void remove(deleting); }} />
      <BiteButton title="Keep post" disabled={busy} onPress={() => setDeleting(null)} />
    </BiteSheet>
  </Screen>;
}
