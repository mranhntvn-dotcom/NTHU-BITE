import { useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useEffect, useState } from 'react';
import { Text, View } from 'react-native';
import { useAuth } from '../src/auth/AuthProvider';
import { PostCard } from '../src/components/PostCard';
import { BiteAvatar } from '../src/components/BiteAvatar';
import { ProfileLink } from '../src/components/ProfileLink';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, PageHeader, Screen, layout } from '../src/components/ui';
import { useResource } from '../src/hooks/useResource';
import { useNotifications } from '../src/notifications/NotificationProvider';
import type { Post } from '../src/api/types';

export default function PostScreen() {
  const { id, commentId, notificationId } = useLocalSearchParams<{ id: string; commentId?: string; notificationId?: string }>();
  const { api, state } = useAuth();
  const notifications = useNotifications();
  const markNotification = notifications.mark;
  const acknowledge = notifications.acknowledge;
  const router = useRouter();
  const [offset, setOffset] = useState(0);
  const [text, setText] = useState('');
  const [override, setOverride] = useState<Post | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const load = useCallback((signal: AbortSignal) => api.post(id, signal), [api, id]);
  const resource = useResource(load);
  const loadComments = useCallback((signal: AbortSignal) => api.comments(id, offset, signal), [api, id, offset]);
  const comments = useResource(loadComments);
  const loadTarget = useCallback(async (signal: AbortSignal) => {
    if (!commentId) return null;
    return api.getComment(id, commentId, signal);
  }, [api, id, commentId]);
  const target = useResource(loadTarget);
  useEffect(() => {
    if (!resource.data || !comments.data) return;
    const displayed = comments.data.map(comment => comment.id);
    if (target.data) displayed.push(target.data.id);
    void acknowledge('post', id, ['like', 'comment'], displayed)
      .catch(() => setError('Could not save your read status.'));
  }, [resource.data, comments.data, target.data, acknowledge, id]);
  useEffect(() => {
    if (resource.data && !target.loading && !target.error && notificationId && /^\d+$/.test(notificationId)) {
      void markNotification([Number(notificationId)]).catch(() => setError('Could not save your read status.'));
    }
  }, [resource.data, target.loading, target.error, notificationId, markNotification]);
  async function act(action: () => Promise<unknown>) {
    setBusy(true); setError(null);
    try { await action(); setOverride(null); setText(''); comments.reload(); target.reload(); resource.reload(); await notifications.refresh(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not update comments.'); }
    finally { setBusy(false); }
  }
  const item = override ?? resource.data;
  return <Screen maxWidth={500} edgeToEdge>
    <View style={{ paddingHorizontal: 16 }}><PageHeader title="Post" action={<BiteButton title="Back" onPress={() => router.back()} />} /></View>
    {resource.loading && <BiteLoadingState />}
    {resource.error && <BiteError message={resource.error} retry={resource.reload} />}
    {item && <PostCard post={item} onChanged={setOverride} onComments={() => undefined} />}
    <View style={{ paddingHorizontal: 16, gap: 14 }}>
      <Text style={layout.heading}>Comments</Text>
      {target.error && <BiteError message="The referenced comment is no longer available." />}
      {target.data && <View style={layout.card}><ProfileLink userId={target.data.owner_id} name={target.data.author_name} style={layout.row}>
        <BiteAvatar name={target.data.author_name} path={target.data.author_avatar_path} size={32} />
        <Text style={[layout.small, { flex: 1 }]}>Referenced comment · {target.data.author_name}</Text></ProfileLink>
        <Text style={layout.subtitle}>{target.data.text}</Text></View>}
      {comments.loading && <BiteLoadingState />}
      {comments.error && <BiteError message={comments.error} retry={comments.reload} />}
      {comments.data?.filter(c => c.id !== target.data?.id).map(comment => <View key={comment.id} style={layout.section}>
        <ProfileLink userId={comment.owner_id} name={comment.author_name} style={layout.row}><BiteAvatar name={comment.author_name} path={comment.author_avatar_path} size={32} />
          <Text style={[layout.heading, { flex: 1 }]}>{comment.author_name}</Text></ProfileLink><Text style={layout.subtitle}>{comment.text}</Text>
        {comment.owner_id === state.user?.id && <BiteButton title="Delete my comment" disabled={busy}
          onPress={() => { void act(() => api.removeComment(id, comment.id)); }} />}
      </View>)}
      {comments.data?.length === 0 && !target.data && <Text style={layout.small}>Start the conversation.</Text>}
      <View style={layout.row}>
        {offset > 0 && <BiteButton title="Previous comments" onPress={() => setOffset(v => Math.max(0, v - 20))} />}
        {comments.data?.length === 20 && <BiteButton title="More comments" onPress={() => setOffset(v => v + 20)} />}
      </View>
      <BiteInput label="Your comment" value={text} onChangeText={setText} maxLength={1000} multiline editable={!busy} />
      <BiteButton title="Send comment" variant="primary" disabled={busy || !text.trim() || !item}
        onPress={() => { setOverride(null); void act(() => api.comment(id, text.trim())); }} />
      {error && <BiteError message={error} />}
    </View>
  </Screen>;
}
