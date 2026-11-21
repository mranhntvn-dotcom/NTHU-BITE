import { useCallback, useMemo, useRef, useState } from 'react';
import { useFocusEffect, useLocalSearchParams, useRouter } from 'expo-router';
import { Platform, ScrollView, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import type { ConnectionGroup } from '../../src/api/types';
import { normalizeAppearance } from '../../src/api/character';
import type { Appearance } from '../../src/api/character';
import {
  AchievementsBento, AvatarTile, BentoRow, BuddyTile, MealsTile, MostEatenTile, SocialTotalsBento, SpendTile, StreakTile,
  WeekCaloriesTile,
} from '../../src/profile/ProfileBento';
import { CLUB_RAIL_BREAKPOINT, CLUB_RAIL_WIDTH } from '../../src/components/BiteTabBar';
import { useAuth } from '../../src/auth/AuthProvider';
import { LevelChip } from '../../src/progress/ProgressParts';
import { DailyCheckIn } from '../../src/progress/DailyCheckIn';
import { ShopSheet } from '../../src/progress/ShopSheet';
import { MotionView } from '../../src/motion/MotionView';
import { CharacterStage } from '../../src/avatar/CharacterStage';
import { AvatarStudio } from '../../src/avatar/AvatarStudio';
import { useWardrobeCatalog } from '../../src/avatar/look';
import { BiteAvatar } from '../../src/components/BiteAvatar';
import { AvatarEditor } from '../../src/components/AvatarEditor';
import { ProfilePostTile } from '../../src/profile/ProfilePostTile';
import { ClubAction, ClubMenuRow, ClubTabs } from '../../src/components/ClubControls';
import { ClubProfile } from '../../src/components/ClubProfile';
import { FoodPassport } from '../../src/components/FoodPassport';
import { MealTickets } from '../../src/components/MealTickets';
import { MealJournal } from '../../src/components/MealJournal';
import { ConnectionsPanel } from '../../src/components/ConnectionsPanel';
import { useResource } from '../../src/hooks/useResource';
import { TutorialTarget, useTutorial } from '../../src/tutorial/TutorialProvider';
import { colors, typography } from '../../src/components/tokens';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, BiteSheet, IconButton, layout } from '../../src/components/ui';

const PROFILE_WIDTH = 1200;
type Section = 'posts' | 'tables' | 'locker' | 'private';
type PrivateView = 'meals' | 'activity';
function today() { return new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 10); }
function shift(date: string, days: number) { const d = new Date(date + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + days); return d.toISOString().slice(0, 10); }

/** What the avatar is wearing, in plain words. */
function OutfitSummary({ appearance }: { appearance: Appearance }) {
  const catalog = useWardrobeCatalog();
  const label = (id?: string) => catalog.data?.items.find(i => i.id === id);
  const rows = (['dress', 'top', 'bottom', 'outer', 'shoes'] as const).flatMap(slot => {
    const eq = appearance.clothing[slot]; const item = label(eq?.item);
    return eq && item ? [{ slot, text: item.label + ' · ' + (item.colors.find(c => c.id === eq.color)?.label ?? '') }] : [];
  });
  return <View style={{ gap: 6 }}>
    <Text style={layout.heading}>Currently wearing</Text>
    {rows.map(r => <Text key={r.slot} style={layout.subtitle}>{r.text}</Text>)}
  </View>;
}

export default function ProfileScreen() {
  const { manager, state, api } = useAuth(); const router = useRouter();
  const viewport = useWindowDimensions(); const inset = useSafeAreaInsets();
  const rail = Platform.OS === 'web' && viewport.width >= CLUB_RAIL_BREAKPOINT ? CLUB_RAIL_WIDTH : 0;
  const availableWidth = Math.min(viewport.width - rail, PROFILE_WIDTH) - 48;
  const compact = availableWidth < 700;
  const characterHeight = Math.round(compact
    ? Math.min(300, Math.max(250, viewport.height * 0.32))
    : Math.min(440, Math.max(340, viewport.height * 0.48)));
  const [section, setSection] = useState<Section>('posts'); const [privateView, setPrivateView] = useState<PrivateView>('meals');
  const [preview, setPreview] = useState(false); const [revision, setRevision] = useState(0);
  const [storedAppearance, setAppearance] = useState<Appearance | null>(null);
  // Guard against stale shapes kept in state across reloads; always render a valid v2 look.
  const appearance = useMemo(() => storedAppearance && normalizeAppearance(storedAppearance), [storedAppearance]); const [studio, setStudio] = useState(false); const [shopOpen, setShop] = useState(false);
  const character = useResource(useCallback(async (signal: AbortSignal) => { const a = await api.character(signal); if (!signal.aborted) setAppearance(a); return a; }, [api]), { revision });
  const stats = useResource(useCallback((signal: AbortSignal) => api.clubStats('week', signal), [api]), { revision });
  const posts = useResource(useCallback((signal: AbortSignal) => api.posts(0, signal, 'own'), [api]), { revision });
  const monthStats = useResource(useCallback((signal: AbortSignal) => api.clubStats('month', signal), [api]), { revision });
  const streaks = useResource(useCallback((signal: AbortSignal) => api.streaks(signal), [api]), { revision });
  const mealLogs = useResource(useCallback((signal: AbortSignal) => api.mealLogs(undefined, signal), [api]), { revision });
  const progress = useResource(useCallback((signal: AbortSignal) => api.progressMe(signal), [api]), { revision });
  const params = useLocalSearchParams<{ studio?: string }>();
  const studioOpen = studio || params.studio === '1';
  const totals = useResource(useCallback((signal: AbortSignal) => api.profileTotals(signal), [api]), { revision });
  const [options, setOptions] = useState(false);
  const photoSize = compact ? 84 : 108;
  const heroTop = Math.max(inset.top, 12) + 56; // clear of the options button
  const [connectionsGroup, setConnectionsGroup] = useState<ConnectionGroup>('friends'); const [connections, setConnections] = useState(false);
  const { complete } = useTutorial();
  const [editing, setEditing] = useState(false); const [name, setName] = useState(''); const [bio, setBio] = useState('');
  const [error, setError] = useState(''); const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false); const pending = useRef(false); const [date, setDate] = useState(today);
  useFocusEffect(useCallback(() => { setRevision(v => v + 1); }, []));
  async function save() {
    if (pending.current) return; pending.current = true; setBusy(true); setError('');
    try { await manager.updateProfile({ display_name: name.trim(), bio }); setEditing(false); setNotice('Profile saved.'); complete('profile-bio'); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not save profile.'); }
    finally { pending.current = false; setBusy(false); }
  }
  const tabs: { id: Section; label: string }[] = [{ id: 'posts', label: 'Posts' }, { id: 'tables', label: 'Tables' }, { id: 'locker', label: 'Locker' }, { id: 'private', label: 'Only you' }];
  const columns = viewport.width < 600 ? 2 : 3;
  const visiblePosts = posts.data?.filter(p => !preview || p.visibility !== 'private') ?? [];
  const shown: Section = preview && section === 'private' ? 'posts' : section;
  const socialBento = <SocialTotalsBento totals={totals.data} onOpen={key => { setConnectionsGroup(key); setConnections(true); }} />;

  return <View style={layout.screen}>
    <ScrollView contentContainerStyle={{ paddingBottom: Math.max(inset.bottom, 32) }} keyboardShouldPersistTaps="handled" contentInsetAdjustmentBehavior="never">
      <View testID="profile-member-space" style={{ backgroundColor: colors.background }}>
        <View style={{ position: 'absolute', right: 20, top: Math.max(inset.top, 12), zIndex: 2 }}>
          {preview ? <ClubAction title="Exit preview" onPress={() => setPreview(false)} /> : <TutorialTarget id="profile-options"><IconButton title="Profile options" name="ellipsis-horizontal" onPress={() => { setOptions(true); complete('profile-open'); }} /></TutorialTarget>}
        </View>
        <View style={{ width: '100%', maxWidth: PROFILE_WIDTH, alignSelf: 'center', paddingHorizontal: 24 }}>
          <View testID="profile-hero" style={{ paddingTop: heroTop, gap: 14 }}>
            <View testID="profile-identity" style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 14, minWidth: 0 }}>
              <BiteAvatar name={state.user?.display_name ?? 'You'} path={state.user?.avatar_path} size={photoSize} ring />
              <View style={{ flex: 1, minWidth: 0, gap: 2, paddingBottom: 4 }}>
                <Text accessibilityRole="header" numberOfLines={2} style={{ fontFamily: typography.displayBold, color: colors.text, fontSize: compact ? 24 : 34, lineHeight: compact ? 28 : 39 }}>{state.user?.display_name}</Text>
                <Text numberOfLines={1} style={layout.small}>@{state.user?.username}</Text>
                {progress.data && <LevelChip level={progress.data.level} onPress={() => router.push('/progress')} />}
              </View>
            </View>
            {!!state.user?.bio && <Text testID="profile-bio" numberOfLines={compact ? 3 : 4} style={layout.subtitle}>{state.user.bio}</Text>}
            <View testID="profile-bento" style={{ flexDirection: compact ? 'column' : 'row', gap: 14, alignItems: 'stretch' }}>
              <View style={{ flexDirection: 'row', gap: 12, alignItems: 'stretch', flex: compact ? undefined : 1, minHeight: characterHeight }}>
                <AvatarTile flex={1} onCustomize={preview ? undefined : () => setStudio(true)} onShop={() => setShop(true)} stage={<>
                  {character.loading && !appearance && <BiteLoadingState />}
                  {character.error && <BiteError message={character.error} retry={character.reload} />}
                  {appearance && <CharacterStage appearance={appearance} height={characterHeight - (preview ? 20 : 76)} />}
                </>} />
                {!preview && compact && <View style={{ flex: 1, gap: 12 }}>
                  <StreakTile streaks={streaks.data} /><MealsTile month={monthStats.data} />
                </View>}
              </View>
              {!preview && <View style={{ flex: compact ? undefined : 1.5, gap: 12, minWidth: 0 }}>
                {!compact && <BentoRow><StreakTile streaks={streaks.data} /><MealsTile month={monthStats.data} /></BentoRow>}
                {progress.data?.daily && <DailyCheckIn daily={progress.data.daily} onChanged={() => setRevision(v => v + 1)} />}
                {socialBento}
                <WeekCaloriesTile week={stats.data} />
                <BentoRow><SpendTile week={stats.data} /><BuddyTile streaks={streaks.data} /></BentoRow>
                <MostEatenTile logs={mealLogs.data?.items} />
                <Text style={[layout.small, { color: colors.inkSoft }]}>Stats, streaks and meals are only visible to you.</Text>
              </View>}
            </View>
          </View>
          <View style={{ height: 8 }} />
          <ClubTabs<Section> items={preview ? tabs.filter(t => t.id !== 'private') : tabs} value={shown} onChange={setSection} />
          {preview && <Text style={[layout.small, { paddingBottom: 8 }]}>Profile preview · Private sections are hidden. Visitors follow your account permissions.</Text>}
          {notice !== '' && !preview && <Text accessibilityLiveRegion="polite" style={[layout.small, { paddingBottom: 8, color: colors.primary }]}>{notice}</Text>}
          {totals.error && !preview && <BiteError message={totals.error} retry={totals.reload} />}
          <MotionView triggerKey={shown} style={{ paddingVertical: 20, gap: 20 }}>
            {shown === 'posts' && <>
              {!preview && <FoodPassport revision={revision} embedded />}
              <View style={layout.section}>
                {posts.loading && <BiteLoadingState />}{posts.error && <BiteError message={posts.error} retry={posts.reload} />}
                {posts.data?.length === 0 && <Text style={layout.small}>Your food stories will appear here.</Text>}
                {!!posts.data?.length && <Text style={layout.heading}>Posts · {visiblePosts.length}</Text>}
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>{visiblePosts.map(post => <View key={post.id} style={{ width: columns === 2 ? '48%' : '31.5%', flexGrow: 0 }}>
                  <ProfilePostTile post={post} columns={columns} isOwner={!preview} onOpen={() => router.push({ pathname: '/post', params: { id: post.id } })} />
                </View>)}</View>
              </View>
            </>}
            {shown === 'tables' && <>
              <MealTickets revision={revision} />
              {!preview && <ClubMenuRow title="My table plans" description="Upcoming, past and cancelled tables" icon="restaurant-outline" onPress={() => router.push('/together')} />}
            </>}
            {shown === 'locker' && appearance && <View style={{ flexDirection: compact ? 'column' : 'row', gap: 24, alignItems: compact ? 'stretch' : 'flex-start' }}>
              <View style={{ flex: 1, borderRadius: 28, backgroundColor: colors.neutral }}><CharacterStage appearance={appearance} height={compact ? 320 : 420} /></View>
              <View style={{ flex: 1, gap: 16 }}>
                <OutfitSummary appearance={appearance} />
                {!preview && <BiteButton title="Customize avatar" variant="primary" onPress={() => setStudio(true)} />}
                <Text style={layout.small}>Drag your avatar sideways to turn it. Table members see it in the lobby.</Text>
              </View>
            </View>}
            {shown === 'private' && <>
              <Text style={layout.small}>Only you can see this section.</Text>
              {stats.data && <AchievementsBento level={stats.data.level} cp={stats.data.cp} badges={stats.data.badges} />}
              <View style={layout.row}>
                <BiteButton title="My meals" selected={privateView === 'meals'} onPress={() => setPrivateView('meals')} />
                <BiteButton title="Activity" selected={privateView === 'activity'} onPress={() => setPrivateView('activity')} />
              </View>
              {privateView === 'meals' ? <View style={layout.section}>
                <Text style={layout.heading}>My meals</Text>
                <View style={layout.row}>
                  <BiteButton title="Previous day" onPress={() => setDate(d => shift(d, -1))} />
                  <BiteButton title="Today" onPress={() => setDate(today())} />
                  <BiteButton title="Next day" disabled={date >= today()} onPress={() => setDate(d => shift(d, 1))} />
                </View>
                <MealJournal key={date} date={date} future={date > today()} />
              </View> : <ClubProfile revision={revision} />}
            </>}
          </MotionView>
        </View>
      </View>
    </ScrollView>
    {shopOpen && <ShopSheet visible onClose={() => setShop(false)} onWear={() => setStudio(true)} />}
    {appearance && <AvatarStudio value={appearance} visible={studioOpen} onClose={() => { setStudio(false); if (params.studio) router.setParams({ studio: undefined }); }} onSaved={a => { setAppearance(a); setNotice('Avatar saved.'); }} />}
    <BiteSheet title="Profile options" visible={options} onClose={() => setOptions(false)}>
      <TutorialTarget id="profile-edit"><ClubMenuRow title="Edit profile" description="Name, bio and photo" icon="create-outline" onPress={() => { setOptions(false); setName(state.user?.display_name ?? ''); setBio(state.user?.bio ?? ''); setError(''); setEditing(true); complete('profile-edit'); }} /></TutorialTarget>
      <ClubMenuRow title="Customize avatar" description="Body, hair, outfit and NTHU collection" icon="shirt-outline" onPress={() => { setOptions(false); setStudio(true); }} />
      <ClubMenuRow title="Preview my profile" description="See what visitors see" icon="eye-outline" onPress={() => { setOptions(false); setPreview(true); }} />
      <ClubMenuRow title="Friends and follows" icon="people-outline" onPress={() => { setOptions(false); setConnectionsGroup('friends'); setConnections(true); }} />
      <View style={layout.divider} />
      <ClubMenuRow title="Settings" icon="settings-outline" onPress={() => { setOptions(false); router.push('/settings'); }} />
    </BiteSheet>
    <BiteSheet title="Edit profile" visible={editing} onClose={() => { if (!busy) { setEditing(false); complete('profile-bio'); } }}>
      <BiteInput label="Display name" value={name} onChangeText={setName} maxLength={60} editable={!busy} />
      <TutorialTarget id="profile-bio" style={{ gap: 16 }}><BiteInput label="Bio (optional, up to 240 characters)" value={bio} onChangeText={setBio} maxLength={240} multiline editable={!busy} />
      {error !== '' && <BiteError message={error} />}
      <BiteButton title={busy ? 'Saving…' : 'Save profile'} variant="primary" disabled={busy || !name.trim()} onPress={() => { void save(); }} /></TutorialTarget>
      <Text style={layout.heading}>Photo</Text>
      <AvatarEditor onSaved={() => { setRevision(v => v + 1); setNotice('Photo updated.'); complete('profile-bio'); }} />
    </BiteSheet>
    <BiteSheet title="Connections" visible={connections} onClose={() => { setConnections(false); setRevision(v => v + 1); }}>
      {connections && <ConnectionsPanel key={connectionsGroup} initialGroup={connectionsGroup} onOpenProfile={() => setConnections(false)} />}
    </BiteSheet>
  </View>;
}
