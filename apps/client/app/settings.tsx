import { useState } from 'react';
import { useRouter } from 'expo-router';
import { Switch, Text, View } from 'react-native';
import { defaultPreferences } from '../src/api/experiences';
import type { AccountPreferences } from '../src/api/experiences';
import { useAuth } from '../src/auth/AuthProvider';
import { colors } from '../src/components/tokens';
import { BiteButton, BiteChip, BiteError, BiteSheet, PageHeader, Screen, layout } from '../src/components/ui';
import { useTheme } from '../src/theme/ThemeProvider';
import { VisibilitySettings } from '../src/progress/VisibilitySettings';
import { useTutorial } from '../src/tutorial/TutorialProvider';

export default function SettingsScreen() {
  const { state, manager } = useAuth();
  const router = useRouter();
  const theme = useTheme();
  const tutorial = useTutorial();
  const current = state.user?.preferences ?? defaultPreferences;
  const [draft, setDraft] = useState<AccountPreferences>(current);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [saved, setSaved] = useState(false);
  const [confirm, setConfirm] = useState<'privacy' | 'logout' | 'leave' | null>(null);
  const dirty = JSON.stringify(draft) !== JSON.stringify(current);
  function toggle(key: keyof AccountPreferences, value: boolean) {
    setDraft(d => ({ ...d, [key]: value })); setSaved(false);
  }
  async function perform(action: () => Promise<unknown>) {
    setBusy(true); setError('');
    try { await action(); setConfirm(null); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not save your changes.'); }
    finally { setBusy(false); }
  }
  function row(key: 'bibi_suggestions' | 'celebrate_matches' | 'reduced_motion' | 'social_notifications' | 'together_notifications', title: string, detail: string) {
    return <View style={{ flexDirection: 'row', alignItems: 'center', gap: 20, paddingVertical: 12 }}>
      <View style={{ flex: 1, gap: 5 }}><Text style={{ fontSize: 16, fontWeight: '600', color: colors.text }}>{title}</Text><Text style={layout.small}>{detail}</Text></View>
      <Switch accessibilityLabel={title} value={draft[key]} disabled={busy} onValueChange={v => toggle(key, v)} trackColor={{ false: '#DADADA', true: '#67946C' }} />
    </View>;
  }
  return <Screen maxWidth={640}>
    <PageHeader title="Settings" action={<BiteButton title="Back" disabled={busy} onPress={() => { if (dirty) setConfirm('leave'); else router.back(); }} />} />
    <View style={layout.card}>
      <Text style={layout.heading}>Privacy</Text>
      <Text style={layout.subtitle}>{state.user?.is_private ? 'Private account' : 'Public account'}</Text>
      <Text style={layout.small}>{state.user?.is_private ? 'You approve new followers. Matching stays a separate choice.' : 'People can follow you immediately. Posts marked Only me stay private.'}</Text>
      <BiteButton title={state.user?.is_private ? 'Switch to public' : 'Switch to private'} disabled={busy} onPress={() => setConfirm('privacy')} />
      <Text style={layout.heading}>Default post audience</Text>
      <Text style={layout.small}>Start each new post with this audience. You can change it before publishing.</Text>
      <View style={layout.row}>{(['private', 'friends', 'public'] as const).map(value => <BiteButton key={value} title={value === 'private' ? 'Only me' : value === 'friends' ? 'Friends' : 'Community'} selected={draft.default_post_visibility === value} disabled={busy} onPress={() => { setDraft(d => ({ ...d, default_post_visibility: value })); setSaved(false); }} />)}</View>
    </View>
    <View style={layout.card}><Text style={layout.heading}>Club Pass privacy</Text><VisibilitySettings /></View>
    <View style={layout.card} testID="settings-appearance"><Text style={layout.heading}>Appearance</Text>
      <Text style={layout.small}>Day is the receipt look. Night Market is the evening look. Auto switches at 18:00 and back at 05:00 (Taipei time). Saved on this device.</Text>
      <View style={layout.row}>{([['auto', 'Auto'], ['day', 'Day'], ['night', 'Night Market']] as const).map(([value, label]) =>
        <BiteChip key={value} label={label} selected={theme.preference === value} onPress={() => theme.setPreference(value)} />)}</View>
    </View>
    <View style={layout.card}><Text style={layout.heading}>Your experience</Text>
      {row('bibi_suggestions', 'Bibi suggestions', 'Offer a gentle starting point in an empty chat. You can always call Bibi yourself.')}
      {row('celebrate_matches', 'Match introductions', 'Show a short introduction when you meet a new match.')}
      {row('reduced_motion', 'Reduce motion', 'Keep match introductions still. Your device’s reduced-motion setting is always respected.')}
    </View>
    <View style={layout.card}><Text style={layout.heading}>Activity notifications</Text>
      <Text style={layout.small}>These controls apply to new in-app activity. Existing messages and invitations remain available in their tabs.</Text>
      {row('social_notifications', 'Social updates', 'Follows, likes, comments and other Social activity.')}
      {row('together_notifications', 'Together updates', 'Matches, group invitations and meal plans. Reconnection consent requests remain available.')}
    </View>
    {error !== '' && <BiteError message={error} />}
    {saved && <Text accessibilityLiveRegion="polite" style={layout.subtitle}>Your preferences are saved.</Text>}
    <BiteButton title={busy ? 'Saving…' : 'Save preferences'} variant="primary" disabled={busy || !dirty} onPress={() => { void perform(async () => { await manager.updatePreferences(draft); setSaved(true); }); }} />
    <View style={layout.card}><Text style={layout.heading}>Account</Text><Text style={layout.small}>Signed in as @{state.user?.username}</Text>
      <BiteButton title="Replay tutorial" disabled={busy} onPress={() => { tutorial.replay(); if (dirty) setConfirm('leave'); else router.back(); }} />
      <BiteButton title="Sign out" disabled={busy} onPress={() => setConfirm('logout')} />
    </View>
    <BiteSheet title={confirm === 'privacy' ? 'Change account privacy?' : confirm === 'leave' ? 'Leave without saving?' : 'Sign out?'} visible={!!confirm} onClose={() => { if (!busy) setConfirm(null); }}>
      <Text style={layout.subtitle}>{confirm === 'privacy' ? state.user?.is_private ? 'Valid pending follow requests will be accepted when you switch to public. People can then follow without approval. Your Only me posts stay private.' : 'Current approved followers keep their access. New followers will need your approval.' : confirm === 'leave' ? 'Your preference changes have not been saved.' : 'You’ll need your username and password to sign in again.'}</Text>
      {error !== '' && <BiteError message={error} />}
      <BiteButton title={busy ? 'Please wait…' : confirm === 'privacy' ? 'Confirm privacy change' : confirm === 'leave' ? 'Discard preference changes' : 'Sign out of this account'} variant="primary" disabled={busy} onPress={() => {
        if (confirm === 'leave') { setConfirm(null); router.back(); }
        else { void perform(() => confirm === 'privacy' ? manager.updatePrivacy(!state.user?.is_private, true) : manager.logout()); }
      }} />
      <BiteButton title={confirm === 'leave' ? 'Keep editing' : 'Cancel'} disabled={busy} onPress={() => setConfirm(null)} />
    </BiteSheet>
  </Screen>;
}
