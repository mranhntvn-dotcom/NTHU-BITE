import { useState } from 'react';
import { Text } from 'react-native';
import { ApiError } from '../../src/api/client.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { BiteButton, BiteCard, BiteError, BiteInput, Screen, layout } from '../../src/components/ui';

export default function ProfileScreen() {
  const { manager, state } = useAuth();
  const [name, setName] = useState(state.user?.display_name ?? '');
  const [bio, setBio] = useState(state.user?.bio ?? '');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  async function perform(action: 'save' | 'logout') {
    setBusy(true);
    setError(null);
    setSaved(false);
    try {
      if (action === 'logout') await manager.logout();
      else { await manager.updateProfile({ display_name: name.trim(), bio }); setSaved(true); }
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : 'Could not update your account.');
    } finally { setBusy(false); }
  }
  return <Screen>
    <Text style={layout.small}>NTHU BITE · PROFILE</Text>
    <Text style={layout.title}>Your little corner.</Text>
    <BiteCard>
      <Text style={layout.heading}>{state.user?.display_name}</Text>
      <Text>{state.user?.email}</Text>
      <Text style={layout.small}>Local account · profile belongs to you</Text>
    </BiteCard>
    <BiteInput label="Display name" value={name} maxLength={60} editable={!busy}
      onChangeText={value => { setName(value); setSaved(false); }} />
    <BiteInput label="Bio (optional, up to 240 characters)" value={bio} maxLength={240}
      multiline editable={!busy} onChangeText={value => { setBio(value); setSaved(false); }} />
    <BiteButton title={busy ? 'Please wait…' : 'Save profile'} disabled={busy || !name.trim()}
      onPress={() => { void perform('save'); }} />
    {saved && <Text accessibilityLiveRegion="polite">Profile saved.</Text>}
    {error && <BiteError message={error} />}
    {state.message && <Text accessibilityRole="alert">{state.message}</Text>}
    <BiteButton title="Sign out" disabled={busy} onPress={() => { void perform('logout'); }} />
    <Text style={layout.small}>Sign out revokes this server session. If the server is unreachable, reconnect and retry.</Text>
  </Screen>;
}
