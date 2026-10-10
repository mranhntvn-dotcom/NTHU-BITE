import { useEffect, useState } from 'react';
import { Text } from 'react-native';
import { useAuth } from '../src/auth/AuthProvider';
import { accountErrorMessage, normalizedAccount, validateAccountForm } from '../src/auth/form.ts';
import { BiteButton, BiteCard, BiteError, BiteInput, Screen, layout } from '../src/components/ui';

export default function LoginScreen() {
  const { manager, api, state } = useAuth();
  const [register, setRegister] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [connection, setConnection] = useState<'checking' | 'ready' | 'unavailable'>('checking');
  const [connectionAttempt, setConnectionAttempt] = useState(0);
  useEffect(() => {
    let active = true;
    void api.health().then(result => {
      if (active) setConnection(result.status === 'ok' && result.schema_version === '0001'
        ? 'ready' : 'unavailable');
    }, () => { if (active) setConnection('unavailable'); });
    return () => { active = false; };
  }, [api, connectionAttempt]);

  async function submit() {
    const data = normalizedAccount({ email, password, display_name: name });
    const validation = validateAccountForm(data, register ? data.display_name : undefined);
    if (validation) { setError(validation); return; }
    setBusy(true);
    setError(null);
    try {
      if (register) await manager.register(data);
      else await manager.login({ email: data.email, password: data.password });
      setPassword('');
    } catch (reason) {
      setError(accountErrorMessage(reason));
    } finally { setBusy(false); }
  }

  return <Screen>
    <Text style={layout.small}>DISCOVER. EAT. CONNECT.</Text>
    <Text style={layout.title}>NTHU BITE</Text>
    <Text style={layout.subtitle}>Find your next meal. Plan within your budget.</Text>
    {connection === 'checking' && <Text accessibilityLiveRegion="polite">Connecting to NTHU BITE…</Text>}
    {connection === 'unavailable' && <BiteError
      message="The local service is unavailable. Start the local server, then try again."
      retry={() => { setConnection('checking'); setConnectionAttempt(value => value + 1); }} />}
    <BiteCard>
      <Text style={layout.heading}>{register ? 'Create your local account' : 'Welcome back'}</Text>
      {register && <BiteInput label="Display name" value={name} onChangeText={setName}
        maxLength={60} autoComplete="name" editable={!busy} />}
      <BiteInput label="Email" value={email} onChangeText={setEmail} maxLength={254}
        keyboardType="email-address" autoCapitalize="none" autoCorrect={false}
        autoComplete="email" editable={!busy} />
      <BiteInput label="Password (10–128 characters)" value={password} onChangeText={setPassword}
        maxLength={128} secureTextEntry autoCapitalize="none" autoCorrect={false}
        autoComplete={register ? 'new-password' : 'current-password'} editable={!busy} />
      {error && <BiteError message={error} />}
      {state.message && <Text accessibilityRole="alert">{state.message}</Text>}
      <BiteButton title={busy ? 'Please wait…' : register ? 'Create account' : 'Sign in'}
        disabled={busy} onPress={() => { void submit(); }} />
      <BiteButton title={register ? 'Already have an account? Sign in' : 'New here? Create account'}
        disabled={busy} onPress={() => { setRegister(!register); setError(null); setPassword(''); }} />
    </BiteCard>
    <Text style={layout.small}>Local demo: use a synthetic account and a password you do not use elsewhere.</Text>
  </Screen>;
}
