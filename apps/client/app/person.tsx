import { Redirect, useFocusEffect, useLocalSearchParams, useRouter } from 'expo-router';
import { useCallback, useState } from 'react';
import { AppState, Text, View } from 'react-native';
import { CharacterStage } from '../src/avatar/CharacterStage';
import { ApiError } from '../src/api/client';
import { useAuth } from '../src/auth/AuthProvider';
import { BiteAvatar } from '../src/components/BiteAvatar';
import { ConnectionsPanel } from '../src/components/ConnectionsPanel';
import { FoodPassport } from '../src/components/FoodPassport';
import { MealTickets } from '../src/components/MealTickets';
import { colors } from '../src/components/tokens';
import { BiteButton, BiteCard, BiteError, BiteLoadingState, BiteSheet, PageHeader, Screen, layout } from '../src/components/ui';
import { useResource } from '../src/hooks/useResource';
import { PublicProgressCard } from '../src/progress/ProgressParts';

export default function PersonScreen() {
  const { id } = useLocalSearchParams<{ id?: string | string[] }>();
  const identifier = typeof id === 'string' ? id : '';
  const { api, state } = useAuth();
  const router = useRouter();
  const [revision, setRevision] = useState(0);
  const [managing, setManaging] = useState(false);
  const [messaging, setMessaging] = useState(false); const [messageError, setMessageError] = useState('');
  async function message(userId: string) {
    setMessaging(true); setMessageError('');
    try { const chat = await api.directConversation(userId); router.push({ pathname: '/chat', params: { id: chat.id } }); }
    catch (e) { setMessageError(e instanceof Error ? e.message : 'Could not open a chat.'); }
    finally { setMessaging(false); }
  }
  const ownProfile = identifier === state.user?.id;
  const person = useResource(useCallback(async (signal: AbortSignal) => {
    if (ownProfile) return null;
    if (!identifier) throw new ApiError('Profile unavailable', 404, '404');
    try { return await api.connectionPerson(identifier, signal); }
    catch (error) {
      if (error instanceof ApiError && [403, 404, 422].includes(error.status)) {
        throw new ApiError('Profile unavailable', 404, '404');
      }
      throw error;
    }
  }, [api, identifier, ownProfile]), { revision });
  const character = useResource(useCallback((signal: AbortSignal) => person.data?.can_view_content ? api.personCharacter(identifier, signal) : Promise.resolve(null), [api, identifier, person.data?.can_view_content]), { revision });
  const progress = useResource(useCallback((signal: AbortSignal) => identifier && !ownProfile ? api.publicProgress(identifier, signal).catch(() => null) : Promise.resolve(null), [api, identifier, ownProfile]), { revision });
  useFocusEffect(useCallback(() => {
    setRevision(value => value + 1);
    const subscription = AppState.addEventListener('change', next => {
      if (next === 'active') setRevision(value => value + 1);
    });
    return () => subscription.remove();
  }, []));
  function closeConnections() {
    setManaging(false);
    setRevision(value => value + 1);
  }
  if (ownProfile) return <Redirect href="/profile" />;
  const profile = person.data;
  return <Screen maxWidth={640}>
    <PageHeader title="Profile" action={<BiteButton title="Back" onPress={() => {
      if (router.canGoBack()) router.back(); else router.replace('/social');
    }} />} />
    {person.loading && <BiteLoadingState />}
    {person.error && <BiteError message={person.error} retry={person.reload} />}
    {!person.loading && profile && <>
      <View style={[layout.row, { flexWrap: 'nowrap', gap: 20 }]}>
        <BiteAvatar name={profile.display_name} path={profile.avatar_path} size={88} ring />
        <View style={{ flex: 1, gap: 6 }}>
          <Text style={[layout.heading, { flexShrink: 1 }]}>{profile.display_name}</Text>
          {profile.username && <Text style={layout.small}>@{profile.username}</Text>}
          <Text style={layout.small}>{profile.is_private ? 'Private account' : 'Public account'}</Text>
          {!profile.can_reconnect && <Text style={layout.small}>{profile.follow_state}</Text>}
        </View>
      </View>
      {progress.data && <PublicProgressCard data={progress.data} />}
      <BiteCard>
        <Text style={layout.heading}>Bio</Text>
        {profile.can_view_content ? <Text selectable style={{ color: colors.text, fontSize: 16, lineHeight: 25 }}>
          {profile.bio?.trim() ? profile.bio : 'No bio yet.'}
        </Text> : <Text style={layout.subtitle}>{profile.can_reconnect
          ? 'Bio is unavailable while this connection is closed.'
          : 'This account is private. An approved follow is needed to view their bio.'}</Text>}
      </BiteCard>
      {profile.can_view_content && <>{character.loading && <BiteLoadingState />}{character.error && <BiteError message={character.error} retry={character.reload} />}{character.data && <CharacterStage appearance={character.data} />}<FoodPassport key={'passport-' + profile.user_id} userId={profile.user_id} revision={revision} /><MealTickets key={'tickets-' + profile.user_id} userId={profile.user_id} revision={revision} /></>}
      <View style={layout.row}>
        {!ownProfile && !profile.blocked && <BiteButton title={messaging ? 'Opening chat…' : profile.friend_status === 'friends' ? 'Message' : 'Send a message request'}
          variant="primary" disabled={messaging} onPress={() => { void message(profile.user_id); }} />}
        <BiteButton title="Manage connection" onPress={() => setManaging(true)} />
        <BiteButton title="Refresh profile" onPress={() => setRevision(v => v + 1)} />
      </View>
      {!!messageError && <BiteError message={messageError} />}
    </>}
    <BiteSheet title="Connection" visible={managing && !!profile} onClose={closeConnections}>
      {managing && profile && <ConnectionsPanel focusUserId={profile.user_id}
        onOpenProfile={closeConnections} />}
    </BiteSheet>
  </Screen>;
}
