import { useCallback, useRef, useState } from 'react';
import { Text, View } from 'react-native';
import { useRouter } from 'expo-router';
import { ClubAction } from './ClubControls';
import { foodStoryPrompts } from '../api/experiences';
import type { FoodProfile } from '../api/experiences';
import { requestKey } from '../api/together';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { colors, typography } from './tokens';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, BiteSheet, layout } from './ui';

const emptyProfile: FoodProfile = { visibility: 'private', favorite_dish_ids: [],
  want_to_try_shop_ids: [], invite_line: '', stories: [] };

export function FoodPassport({ userId, revision = 0, embedded = false }: { userId?: string; revision?: number; embedded?: boolean }) {
  const { api } = useAuth();
  const PassportAction = embedded ? ClubAction : BiteButton;
  const router = useRouter();
  const [version, setVersion] = useState(0);
  const data = useResource(useCallback(async () => {
    const [profile, catalog] = await Promise.all([api.foodProfile(userId), api.matchingCatalog()]);
    return { profile, catalog };
  }, [api, userId]), { revision: version + revision });
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState<FoodProfile>(emptyProfile);
  const [query, setQuery] = useState('');
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const [error, setError] = useState('');
  const [sharing, setSharing] = useState<string | null>(null);
  const [shareKey, setShareKey] = useState(requestKey);
  const chats = useResource(useCallback(() => sharing ? api.conversations() : Promise.resolve([]), [api, sharing]));
  const profile = data.data?.profile;
  const catalog = data.data?.catalog;
  const hasContent = !!profile && (profile.favorite_dish_ids.length > 0 || profile.want_to_try_shop_ids.length > 0 || !!profile.invite_line || profile.stories.length > 0);
  async function save() {
    if (pending.current) return;
    pending.current = true;
    setBusy(true); setError('');
    try { await api.saveFoodProfile(draft); setEditing(false); setVersion(v => v + 1); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not save your food passport.'); }
    finally { pending.current = false; setBusy(false); }
  }
  function select(field: 'favorite_dish_ids' | 'want_to_try_shop_ids', id: number, max: number) {
    setDraft(d => ({ ...d, [field]: d[field].includes(id) ? d[field].filter(i => i !== id) : d[field].length < max ? [...d[field], id] : d[field] }));
  }
  if (data.loading) return <BiteLoadingState />;
  if (data.error) return <BiteError message={data.error} retry={data.reload} />;
  if (userId && !hasContent) return null;
  return <View style={layout.section}>
    <View style={[layout.card, { borderColor: colors.border, backgroundColor: embedded ? 'transparent' : colors.surface, gap: 18,
      padding: embedded ? 0 : 24, borderWidth: embedded ? 0 : 1, borderTopWidth: embedded ? 0 : 6, borderTopColor: colors.accent, borderRadius: embedded ? 0 : 24, ...(embedded ? { boxShadow: 'none' } : {}) }]}>
      <View style={[layout.row, { justifyContent: 'space-between' }]}>
        <View style={{ gap: 4 }}>{!embedded && <Text style={[layout.small, { letterSpacing: 2, color: colors.primary,
          fontWeight: '700' }]}>CLUB MEMBER</Text>}<Text style={layout.heading}>Food passport</Text></View>
        {!userId && <PassportAction title="Edit passport" onPress={() => { setDraft(profile ?? emptyProfile); setQuery(''); setError(''); setEditing(true); }} />}
      </View>
      {profile?.invite_line ? <Text style={{ color: colors.text, fontFamily: typography.display, fontSize: 25, lineHeight: 33 }}>{profile.invite_line}</Text> : !userId && <Text style={layout.subtitle}>A few favorites. A little about you. An easy way to say hello.</Text>}
      {!!profile?.favorite_dish_ids.length && <View style={{ gap: 6 }}><Text style={[layout.small, { color: colors.terracotta, fontFamily: typography.bodyBold }]}>Always a yes</Text>{profile.favorite_dish_ids.map(id => <Text key={id} style={layout.subtitle}>{catalog?.dishes.find(d => d.id === id)?.name ?? 'A dish no longer on the menu'}</Text>)}</View>}
      {!!profile?.want_to_try_shop_ids.length && <View style={{ gap: 6 }}><Text style={[layout.small, { color: colors.terracotta, fontFamily: typography.bodyBold }]}>Next on my list</Text>{profile.want_to_try_shop_ids.map(id => <Text key={id} style={layout.subtitle}>{catalog?.shops.find(s => s.id === id)?.name ?? 'A shop no longer listed'}</Text>)}</View>}
      {!userId && <Text style={layout.small}>{profile?.visibility === 'public' ? 'Visible to people who can view your profile.' : profile?.visibility === 'followers' ? 'Shared with approved followers.' : 'Only you can see this passport.'}</Text>}
    </View>
    {profile?.stories.map(story => <View key={story.prompt_id} style={[layout.card, { gap: 10, padding: 22, backgroundColor: colors.neutral, borderWidth: 0, boxShadow: 'none' }]}>
      <Text style={layout.small}>{foodStoryPrompts[story.prompt_id]}</Text>
      <Text selectable style={{ color: colors.text, fontSize: 18, lineHeight: 28 }}>{story.answer}</Text>
      {!userId && <BiteButton title="Share this story in a chat" onPress={() => { setShareKey(requestKey()); setSharing(story.prompt_id); setError(''); }} />}
    </View>)}
    <BiteSheet title="Your food passport" visible={editing} onClose={() => { if (!busy) setEditing(false); }}>
      <Text style={layout.small}>Choose what feels like you. Every field is optional.</Text>
      <BiteInput label="An invitation in your own words" value={draft.invite_line} onChangeText={v => setDraft(d => ({ ...d, invite_line: v }))} maxLength={140} placeholder="Always up for a bowl of noodles." editable={!busy} />
      <Text style={layout.heading}>Who can see your passport?</Text>
      <View style={layout.row}>{(['private', 'followers', 'public'] as const).map(v => <BiteButton key={v} title={v === 'private' ? 'Only me' : v === 'followers' ? 'Approved followers' : 'Public'} selected={draft.visibility === v} disabled={busy} onPress={() => setDraft(d => ({ ...d, visibility: v }))} />)}</View>
      <Text style={layout.small}>Your account privacy still applies. A match does not unlock this passport.</Text>
      <BiteInput label="Search dishes and shops" value={query} onChangeText={setQuery} />
      <Text style={layout.heading}>Always a yes · {draft.favorite_dish_ids.length}/3</Text>
      <View style={layout.row}>{catalog?.dishes.filter(d => draft.favorite_dish_ids.includes(d.id) || d.name.toLowerCase().includes(query.toLowerCase())).slice(0, 30).map(d => <BiteButton key={d.id} title={d.name} selected={draft.favorite_dish_ids.includes(d.id)} disabled={busy || (!draft.favorite_dish_ids.includes(d.id) && draft.favorite_dish_ids.length >= 3)} onPress={() => select('favorite_dish_ids', d.id, 3)} />)}</View>
      {draft.favorite_dish_ids.filter(id => !catalog?.dishes.some(d => d.id === id)).map(id => <BiteButton key={id} title="Remove unavailable dish" disabled={busy} onPress={() => select('favorite_dish_ids', id, 3)} />)}
      {catalog?.dishes.length === 0 && <Text style={layout.small}>The menu is still growing. Add a food story for now.</Text>}
      <Text style={layout.heading}>Next on my list · {draft.want_to_try_shop_ids.length}/5</Text>
      <View style={layout.row}>{catalog?.shops.filter(s => draft.want_to_try_shop_ids.includes(s.id) || s.name.toLowerCase().includes(query.toLowerCase())).slice(0, 30).map(s => <BiteButton key={s.id} title={s.name} selected={draft.want_to_try_shop_ids.includes(s.id)} disabled={busy || (!draft.want_to_try_shop_ids.includes(s.id) && draft.want_to_try_shop_ids.length >= 5)} onPress={() => select('want_to_try_shop_ids', s.id, 5)} />)}</View>
      {draft.want_to_try_shop_ids.filter(id => !catalog?.shops.some(s => s.id === id)).map(id => <BiteButton key={id} title="Remove unavailable shop" disabled={busy} onPress={() => select('want_to_try_shop_ids', id, 5)} />)}
      <Text style={layout.heading}>Your food stories · {draft.stories.length}/3</Text>
      {Object.entries(foodStoryPrompts).map(([key, prompt]) => {
        const story = draft.stories.find(s => s.prompt_id === key);
        return <View key={key} style={{ gap: 8 }}>
          {story ? <><BiteInput label={prompt} value={story.answer} maxLength={240} multiline editable={!busy} onChangeText={answer => setDraft(d => ({ ...d, stories: d.stories.map(s => s.prompt_id === key ? { ...s, answer } : s) }))} />
            <BiteButton title={'Remove story: ' + prompt} disabled={busy} onPress={() => setDraft(d => ({ ...d, stories: d.stories.filter(s => s.prompt_id !== key) }))} /></> :
            <BiteButton title={prompt} disabled={busy || draft.stories.length >= 3} onPress={() => setDraft(d => ({ ...d, stories: [...d.stories, { prompt_id: key, answer: '' }] }))} />}
        </View>;
      })}
      {error !== '' && <BiteError message={error} />}
      <BiteButton title={busy ? 'Saving…' : 'Save passport'} variant="primary" disabled={busy || draft.stories.some(s => !s.answer.trim())} onPress={() => { void save(); }} />
    </BiteSheet>
    <BiteSheet title="Share your food story" visible={sharing !== null} onClose={() => { if (!busy) setSharing(null); }}>
      <Text style={layout.small}>The selected story will be sent as a message. Everyone in that chat can read and keep it, even if your passport is private.</Text>
      {chats.loading && <BiteLoadingState />}
      {chats.error && <BiteError message={chats.error} retry={chats.reload} />}
      {chats.data?.length === 0 && <Text style={layout.subtitle}>Start a chat with a friend or match first.</Text>}
      {chats.data?.map(c => <BiteButton key={c.id} title={'Share with ' + c.name} disabled={busy} onPress={() => { void (async () => {
        if (pending.current) return;
        pending.current = true; setBusy(true); setError('');
        try { await api.shareFoodStory(c.id, sharing!, shareKey); setSharing(null); router.push({ pathname: '/chat', params: { id: c.id } }); }
        catch (e) { setError(e instanceof Error ? e.message : 'Could not share this story.'); }
        finally { pending.current = false; setBusy(false); }
      })(); }} />)}
      {error !== '' && <BiteError message={error} />}
    </BiteSheet>
  </View>;
}
