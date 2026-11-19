import { useCallback, useState } from 'react';
import { Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { requestKey } from '../api/together';
import type { TableSuggestion } from '../api/experiences';
import { useResource } from '../hooks/useResource';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, layout } from './ui';

export type MealStartingPoint = { canteen_id: number; dish_id?: number; shop_id?: number };

export function OurTable({ id, canEdit, onPlan }: { id: string; canEdit: boolean; onPlan: (start: MealStartingPoint) => void }) {
  const { api } = useAuth();
  const [revision, setRevision] = useState(0);
  const data = useResource(useCallback(async () => {
    const [board, catalog] = await Promise.all([api.groupTable(id), api.matchingCatalog()]);
    return { board, catalog };
  }, [api, id]), { revision });
  const [editing, setEditing] = useState(false);
  const [description, setDescription] = useState('');
  const [signature, setSignature] = useState<number | null>(null);
  const [query, setQuery] = useState('');
  const [note, setNote] = useState('');
  const [choice, setChoice] = useState<{ kind: 'dish' | 'shop'; id: number } | null>(null);
  const [key, setKey] = useState(requestKey);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function perform(action: () => Promise<unknown>) {
    setBusy(true); setError('');
    try { await action(); setRevision(r => r + 1); }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not update your table.'); }
    finally { setBusy(false); }
  }
  function plan(s: TableSuggestion) {
    if (s.item) onPlan({ canteen_id: s.item.canteen_id, ...(s.kind === 'dish' ? { dish_id: s.item.id } : { shop_id: s.item.id }) });
  }
  const board = data.data?.board;
  const catalog = data.data?.catalog;
  return <View style={layout.section}>
    <Text style={layout.subtitle}>A shared shortlist for your next meal. A vote is an idea, not an RSVP.</Text>
    {data.loading && <BiteLoadingState />}
    {data.error && <BiteError message={data.error} retry={data.reload} />}
    {board && <>
      {board.description !== '' && <Text style={layout.heading}>{board.description}</Text>}
      {board.signature_dish_id && <Text style={layout.subtitle}>Our signature dish: {catalog?.dishes.find(d => d.id === board.signature_dish_id)?.name ?? 'No longer on the menu'}</Text>}
      {canEdit && <BiteButton title={editing ? 'Close table details' : 'Edit table details'} onPress={() => { setDescription(board.description); setSignature(board.signature_dish_id); setEditing(v => !v); }} />}
      {editing && canEdit && <View style={layout.card}>
        <BiteInput label="What brings this table together?" value={description} onChangeText={setDescription} maxLength={240} multiline />
        <Text style={layout.heading}>Signature dish</Text><BiteInput label="Find a signature dish" value={query} onChangeText={setQuery} />
        <View style={layout.row}><BiteButton title="No signature dish" selected={signature === null} onPress={() => setSignature(null)} />{catalog?.dishes.filter(d => d.id === signature || d.name.toLowerCase().includes(query.toLowerCase())).slice(0, 20).map(d => <BiteButton key={d.id} title={d.name} selected={signature === d.id} disabled={busy} onPress={() => setSignature(d.id)} />)}</View>
        <BiteButton title="Save table details" disabled={busy} variant="primary" onPress={() => { void perform(async () => { await api.saveGroupTable(id, description, signature); setEditing(false); }); }} />
      </View>}
      {board.suggestions.length === 0 && <View style={layout.card}><Text style={layout.heading}>What should we try next?</Text><Text style={layout.small}>Nominate a dish or a place below. Everyone at this table can vote.</Text></View>}
      {board.suggestions.map(s => <View key={s.id} style={layout.card}>
        <Text style={layout.heading}>{s.item?.name ?? 'No longer on the menu'}</Text>
        <Text style={layout.small}>Suggested by {s.proposer}</Text>
        {s.note !== '' && <Text style={layout.subtitle}>{s.note}</Text>}
        <View style={layout.row}><BiteButton title={(s.voted ? 'Voted' : 'Vote') + ' · ' + s.votes} selected={s.voted} disabled={busy} onPress={() => { void perform(() => api.voteTable(id, s.id, !s.voted)); }} />
          <BiteButton title="Plan a meal here" disabled={busy || !s.item} onPress={() => plan(s)} />
          {s.can_remove && <BiteButton title="Remove suggestion" disabled={busy} onPress={() => { void perform(() => api.removeTableSuggestion(id, s.id)); }} />}
        </View>
      </View>)}
      <View style={layout.card}>
        <Text style={layout.heading}>Add to our shortlist</Text>
        <BiteInput label="Search the menu" value={query} onChangeText={setQuery} />
        <View style={layout.row}>{catalog?.dishes.filter(d => d.name.toLowerCase().includes(query.toLowerCase())).slice(0, 15).map(d => <BiteButton key={'d' + d.id} title={d.name} selected={choice?.kind === 'dish' && choice.id === d.id} disabled={busy} onPress={() => { setChoice({ kind: 'dish', id: d.id }); setKey(requestKey()); }} />)}</View>
        <View style={layout.row}>{catalog?.shops.filter(s => s.name.toLowerCase().includes(query.toLowerCase())).slice(0, 15).map(s => <BiteButton key={'s' + s.id} title={s.name} selected={choice?.kind === 'shop' && choice.id === s.id} disabled={busy} onPress={() => { setChoice({ kind: 'shop', id: s.id }); setKey(requestKey()); }} />)}</View>
        <BiteInput label="Why this one? (optional)" value={note} onChangeText={v => { setNote(v); setKey(requestKey()); }} multiline maxLength={240} editable={!busy} />
        <BiteButton title={busy ? 'Adding…' : 'Suggest to the table'} variant="primary" disabled={busy || !choice} onPress={() => { void perform(async () => { await api.suggestTable(id, { kind: choice!.kind, reference_id: choice!.id, note, client_key: key }); setNote(''); setChoice(null); setKey(requestKey()); }); }} />
      </View>
    </>}
    {error !== '' && <BiteError message={error} />}
    <BiteButton title="Refresh table" disabled={busy} onPress={() => setRevision(r => r + 1)} />
  </View>;
}
