import { useCallback, useState } from 'react';
import { Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BitePhoto } from './BitePhoto';
import { PhotoComposer } from './PhotoComposer';
import { colors } from './tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteLoadingState, BiteSheet, PageHeader, layout } from './ui';

export function MemoryAlbum({ sessionId }: { sessionId: string }) {
  const { api } = useAuth();
  const [offset, setOffset] = useState(0);
  const [composer, setComposer] = useState(false);
  const load = useCallback((signal: AbortSignal) => api.memories(sessionId, offset, signal),
    [api, sessionId, offset]);
  const memories = useResource(load);
  return <View style={{ gap: 20, paddingTop: 12 }}>
    <PageHeader title="Memories" subtitle="A little album, just for you two." />
    <BiteButton title="Add a memory" onPress={() => setComposer(true)} />
    {memories.loading && <BiteLoadingState />}
    {memories.error && <BiteError message={memories.error} retry={memories.reload} />}
    {memories.data?.length === 0 && <BiteEmptyState title="Keep this meal"
      message="Add a photo and a few words about your time together." />}
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4 }}>
      {memories.data?.map(memory => <View key={memory.id} style={{ width: '32%', gap: 4, paddingBottom: 12 }}>
        <BitePhoto path={memory.image_path} label={memory.caption || 'Shared meal memory'} square />
        {!!memory.caption && <Text style={{ color: colors.text, fontSize: 15, lineHeight: 22 }}>{memory.caption}</Text>}
        <Text style={layout.small}>{memory.contributor_name}</Text>
        <Text style={layout.small}>{new Date(memory.created_at * 1000).toLocaleDateString()}</Text>
      </View>)}
    </View>
    {((memories.data?.length ?? 0) >= 20 || offset > 0) && <View style={layout.row}>
      <BiteButton title="Previous memories" disabled={offset === 0 || memories.loading}
        onPress={() => setOffset(value => Math.max(0, value - 20))} />
      <BiteButton title="More memories" disabled={memories.data?.length !== 20 || memories.loading}
        onPress={() => setOffset(value => value + 20)} />
    </View>}
    <BiteSheet title="A shared moment" visible={composer} onClose={() => setComposer(false)}>
      <PhotoComposer title="Add memory" submit={data => api.addMemory(sessionId, data)}
        onCreated={() => { setOffset(0); setComposer(false); memories.reload(); }} />
    </BiteSheet>
  </View>;
}
