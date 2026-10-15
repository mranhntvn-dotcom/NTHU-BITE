import { useCallback, useState } from 'react';
import { useFocusEffect, useRouter } from 'expo-router';
import { Text, View } from 'react-native';
import { ApiError } from '../../src/api/client.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { BiteAvatar } from '../../src/components/BiteAvatar';
import { AvatarEditor } from '../../src/components/AvatarEditor';
import { BitePhoto } from '../../src/components/BitePhoto';
import { BiteIcon } from '../../src/components/BiteIcon';
import { ConnectionsPanel } from '../../src/components/ConnectionsPanel';
import { useResource } from '../../src/hooks/useResource';
import { colors } from '../../src/components/tokens';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, BiteSheet, PageHeader, Screen, layout } from '../../src/components/ui';

export default function ProfileScreen() {
  const { manager, state, api } = useAuth();
  const router = useRouter();
  const [name, setName] = useState(state.user?.display_name ?? '');
  const [bio, setBio] = useState(state.user?.bio ?? '');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [editing, setEditing] = useState(false);
  const [avatarEditing, setAvatarEditing] = useState(false);
  const [connections, setConnections] = useState(false);
  const [revision, setRevision] = useState(0);
  const loadPosts = useCallback((signal: AbortSignal) => api.posts(0, signal, 'own'), [api]);
  const posts = useResource(loadPosts, { revision, retainData: true });
  useFocusEffect(useCallback(() => { setRevision(value => value + 1); }, []));
  async function perform(action: 'save' | 'logout') {
    setBusy(true);
    setError(null);
    setSaved(false);
    try {
      if (action === 'logout') await manager.logout();
      else { await manager.updateProfile({ display_name: name.trim(), bio }); setSaved(true); setEditing(false); }
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : 'Could not update your account.');
    } finally { setBusy(false); }
  }
  return <Screen maxWidth={640}>
    <PageHeader title="Profile" />
    <View style={{ gap: 16 }}>
      <View style={[layout.row, { flexWrap: 'nowrap', gap: 20 }]}>
        <BiteAvatar name={state.user?.display_name ?? 'You'} size={88} path={state.user?.avatar_path} ring />
        <View style={{ flex: 1, gap: 4 }}>
          <Text style={layout.heading}>{state.user?.display_name}</Text>
          <Text style={layout.small}>{state.user?.username}</Text>
        </View>
      </View>
      {!!state.user?.bio && <Text style={{ fontSize: 14, lineHeight: 22, color: colors.text }}>{state.user.bio}</Text>}
      <View style={[layout.row, { alignItems: 'stretch' }]}>
        <View style={{ flex: 1 }}><BiteButton title="Edit profile" onPress={() => {
          setName(state.user?.display_name ?? ''); setBio(state.user?.bio ?? ''); setEditing(true);
        }} /></View>
        <View style={{ flex: 1 }}><BiteButton title="Change avatar" onPress={() => setAvatarEditing(true)} /></View>
      </View>
    </View>
    <BiteButton title="Friends and follows" onPress={() => setConnections(true)} />
    <BiteSheet title="Connections" visible={connections} onClose={() => setConnections(false)}>
      {connections && <ConnectionsPanel />}
    </BiteSheet>
    <BiteSheet title="Your avatar" visible={avatarEditing} onClose={() => setAvatarEditing(false)}>
      <AvatarEditor onSaved={() => setAvatarEditing(false)} />
    </BiteSheet>
    <BiteSheet title="Edit profile" visible={editing} onClose={() => setEditing(false)}>
    <BiteInput label="Display name" value={name} maxLength={60} editable={!busy}
      onChangeText={value => { setName(value); setSaved(false); }} />
    <BiteInput label="Bio (optional, up to 240 characters)" value={bio} maxLength={240}
      multiline editable={!busy} onChangeText={value => { setBio(value); setSaved(false); }} />
    <BiteButton variant="primary" title={busy ? 'Please wait…' : 'Save profile'} disabled={busy || !name.trim()}
      onPress={() => { void perform('save'); }} />
      {error && <BiteError message={error} />}
    </BiteSheet>
    {saved && <Text accessibilityLiveRegion="polite">Profile saved.</Text>}
    {error && <BiteError message={error} />}
    {state.message && <Text accessibilityRole="alert">{state.message}</Text>}
    <View style={{ borderTopWidth: 1, borderTopColor: colors.border, paddingTop: 12, gap: 12 }}>
      <View style={[layout.row, { alignItems: 'stretch' }]}>
        <View style={{ flex: 1, alignItems: 'center', gap: 4 }}>
          <BiteIcon name="grid-outline" size={22} color={colors.text} />
          <BiteButton title="View my posts" onPress={() => router.push('/social')} />
        </View>
        <View style={{ flex: 1, alignItems: 'center', gap: 4 }}>
          <BiteIcon name="time-outline" size={22} color={colors.text} />
          <BiteButton title="View my meal history" onPress={() => router.push('/together')} />
        </View>
      </View>
      {posts.loading && <BiteLoadingState />}
      {posts.error && <BiteError message={posts.error} retry={posts.reload} />}
      {posts.data?.length === 0 && <Text style={layout.small}>Your food photos will appear here.</Text>}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 3 }}>
        {posts.data?.map(post => <View key={post.id} style={{ width: '32.5%' }}>
          {post.image_path ? <BitePhoto path={post.image_path} label={post.caption || 'Your food photo'} square /> :
            <View style={{ aspectRatio: 1, padding: 10, backgroundColor: colors.neutral }}>
              <Text numberOfLines={5} style={layout.small}>{post.purpose === 'poll' ? 'Poll · ' : 'Question · '}{post.caption}</Text>
            </View>}
        </View>)}
      </View>
      {(posts.data?.length ?? 0) >= 20 && <Text style={layout.small}>Showing your latest 20 posts. Open your posts to browse more.</Text>}
    </View>
    <BiteButton title="Sign out" disabled={busy} onPress={() => { void perform('logout'); }} />
    <Text style={layout.small}>Sign out revokes this server session. If the server is unreachable, reconnect and retry.</Text>
  </Screen>;
}
