import { useCallback, useRef, useState } from 'react';
import { Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import type { MealTicket } from '../api/experiences';
import { useResource } from '../hooks/useResource';
import { colors, typography } from './tokens';
import { BiteButton, BiteError, BiteLoadingState, BiteSheet, layout } from './ui';

export function MealTickets({ userId, revision = 0 }: { userId?: string; revision?: number }) {
  const { api } = useAuth();
  const [offset, setOffset] = useState(0);
  const [version, setVersion] = useState(0);
  const data = useResource(useCallback(() => api.mealTickets(userId, offset), [api, userId, offset]), { revision: revision + version });
  const [consent, setConsent] = useState<MealTicket | null>(null);
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const [error, setError] = useState('');
  if (userId && offset === 0 && data.data?.items.length === 0) return null;
  return <View style={layout.section}>
    <Text style={layout.heading}>Meal tickets</Text>
    {!userId && <Text style={layout.small}>Small keepsakes from meals you confirmed together. Private until everyone agrees to share.</Text>}
    {data.loading && <BiteLoadingState />}
    {data.error && <BiteError message={data.error} retry={data.reload} />}
    {offset > 0 && data.data?.items.length === 0 && <Text style={layout.small}>No more visible tickets on this page. Return to your newer tickets.</Text>}
    {data.data?.items.length === 0 && !userId && <View style={layout.card}><Text style={layout.subtitle}>Your next shared meal can become your first ticket.</Text><Text style={layout.small}>Make a plan in chat, then each confirm that you attended.</Text></View>}
    {data.data?.items.map(t => <View key={t.id} style={[layout.card, { backgroundColor: colors.surface,
      borderColor: colors.border, borderTopWidth: 6, borderTopColor: colors.terracotta, borderRadius: 24, padding: 24, gap: 16 }]}>
      <View style={[layout.row, { justifyContent: 'space-between' }]}><Text style={[layout.small, { letterSpacing: 2 }]}>A TABLE SHARED</Text><Text style={layout.small}>{new Date(t.scheduled_at * 1000).toLocaleDateString('en-GB', { timeZone: t.timezone, day: 'numeric', month: 'short', year: 'numeric' })}</Text></View>
      <Text style={[layout.heading, { fontFamily: typography.displayBold, fontSize: 28, lineHeight: 34 }]}>{t.place}</Text>
      {t.dish && <Text style={layout.subtitle}>{t.dish}</Text>}
      <View style={{ borderTopWidth: 1, borderStyle: 'dashed', borderColor: colors.border, paddingTop: 12, gap: 8 }}>
        <Text style={{ color: colors.text, fontSize: 15, lineHeight: 24 }}>{t.attendees.map(a => a.display_name).join(' · ')}</Text>
        <Text style={layout.small}>Each attendee confirmed · {t.timezone}</Text>
        {t.can_manage && <><Text style={[layout.small, { color: colors.primary, fontFamily: typography.bodyBold }]}>{t.own_consent ? `${t.consent_count}/${t.attendees.length} sharing consents${t.consent_count === t.attendees.length ? ' · All attendees agreed' : ' · Waiting for others'}` : 'Private · Your sharing permission is off'}</Text>
          <Text style={layout.small}>Current account privacy still applies.</Text>
          <BiteButton title={t.own_consent ? 'Stop sharing this ticket' : 'Share ticket on profiles'} onPress={() => { setConsent(t); setError(''); }} /></>}
      </View>
    </View>)}
    <View style={layout.row}>{offset > 0 && <BiteButton title="Newer tickets" onPress={() => setOffset(o => Math.max(0, o - 20))} />}{data.data?.next_offset !== null && data.data?.next_offset !== undefined && <BiteButton title="Older tickets" onPress={() => setOffset(data.data!.next_offset!)} />}</View>
    <BiteButton title="Refresh meal tickets" disabled={busy || data.loading} onPress={() => setVersion(v => v + 1)} />
    <BiteSheet title={consent?.own_consent ? 'Stop sharing this ticket?' : 'Share this meal memory?'} visible={!!consent} onClose={() => { if (!busy) setConsent(null); }}>
      <Text style={layout.subtitle}>{consent?.own_consent ? 'This ticket will no longer be published on anyone’s profile. Each attendee keeps their private copy.' : 'This shares the place, date, dish and confirmed attendees on profiles. It appears only after every attendee agrees, and each person’s current account privacy still applies. You can withdraw permission anytime.'}</Text>
      {error !== '' && <BiteError message={error} />}
      <BiteButton title={busy ? 'Saving…' : consent?.own_consent ? 'Stop sharing' : 'Allow profile sharing'} variant="primary" disabled={busy} onPress={() => { void (async () => {
        if (pending.current) return;
        pending.current = true; setBusy(true); setError('');
        try { await api.ticketConsent(consent!.id, !consent!.own_consent); setConsent(null); setVersion(v => v + 1); }
        catch (e) { setError(e instanceof Error ? e.message : 'Could not change ticket sharing.'); }
        finally { pending.current = false; setBusy(false); }
      })(); }} />
      <BiteButton title="Keep current choice" disabled={busy} onPress={() => setConsent(null)} />
    </BiteSheet>
  </View>;
}
