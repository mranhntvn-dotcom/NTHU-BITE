import { useEffect, useState } from 'react';
import { Text } from 'react-native';
import { useAuth } from '../src/auth/AuthProvider';
import { accountErrorMessage, normalizedAccount, validateAccountForm } from '../src/auth/form.ts';
import { useTutorial } from '../src/tutorial/TutorialProvider';
import { BiteButton, BiteCard, BiteError, BiteInput, BiteWordmark, Screen, layout } from '../src/components/ui';

export default function LoginScreen() {
  const { manager, api, state } = useAuth();
  const tutorial = useTutorial();
  const [register, setRegister] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [connection, setConnection] = useState<'checking' | 'ready' | 'unavailable'>('checking');
  const [connectionAttempt, setConnectionAttempt] = useState(0);
  useEffect(() => {
    let active = true;
    void api.health().then(result => {
      if (active) setConnection(result.status === 'ok' && result.schema_version === '0019'
        ? 'ready' : 'unavailable');
    }, () => { if (active) setConnection('unavailable'); });
    return () => { active = false; };
  }, [api, connectionAttempt]);

  async function submit() {
    const data = normalizedAccount({ username, password });
    const validation = validateAccountForm(data, register);
    if (validation) { setError(validation); return; }
    setBusy(true);
    setError(null);
    try {
      if (register) {
        await manager.register(data);
        const created = manager.getState().user;
        if (created) tutorial.begin(created.id);
      }
      else await manager.login(data);
      setPassword('');
    } catch (reason) {
      setError(accountErrorMessage(reason));
    } finally { setBusy(false); }
  }

  return <Screen maxWidth={420}>
    <BiteWordmark />
    <Text style={layout.subtitle}>Find your next meal. Plan within your budget.</Text>
    {connection === 'checking' && <Text accessibilityLiveRegion="polite">Connecting to NTHU BITE…</Text>}
    {connection === 'unavailable' && <BiteError
      message="The local service is unavailable. Start the local server, then try again."
      retry={() => { setConnection('checking'); setConnectionAttempt(value => value + 1); }} />}
    <BiteCard>
      <Text style={layout.heading}>{register ? 'Create your local account' : 'Welcome back'}</Text>
      <BiteInput label="Username" value={username} onChangeText={setUsername}
        maxLength={register ? 30 : 254} autoCapitalize="none" autoCorrect={false}
        autoComplete="username" editable={!busy} />
      <Text style={layout.small}>{register
        ? '3–30 letters, numbers, dots or underscores. Start with a letter or number.'
        : 'Existing account? Use your previous email as your username.'}</Text>
      <BiteInput label="Password (10–128 characters)" value={password} onChangeText={setPassword}
        maxLength={128} secureTextEntry autoCapitalize="none" autoCorrect={false}
        autoComplete={register ? 'new-password' : 'current-password'} editable={!busy} />
      {error && <BiteError message={error} />}
      {state.message && <Text accessibilityRole="alert">{state.message}</Text>}
      <BiteButton variant="primary" title={busy ? 'Please wait…' : register ? 'Create account' : 'Sign in'}
        disabled={busy} onPress={() => { void submit(); }} />
      <BiteButton title={register ? 'Already have an account? Sign in' : 'New here? Create account'}
        disabled={busy} onPress={() => { setRegister(!register); setError(null); setPassword(''); }} />
    </BiteCard>
    <Text style={layout.small}>Local demo: use a synthetic account and a password you do not use elsewhere.</Text>
  </Screen>;
}
