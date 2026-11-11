import * as ImagePicker from 'expo-image-picker';
import { useCallback, useEffect, useState } from 'react';
import { Text, View } from 'react-native';
import type { FoodPreferences, MatchingInput } from '../api/together';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BitePhoto } from './BitePhoto';
import { PhotoCropEditor } from './PhotoCropEditor';
import type { CropSource } from './PhotoCropEditor';
import { BiteButton, BiteError, BiteInput, BiteLoadingState, layout } from './ui';

function MultiSelect({ label, options, selected, onChange }: {
  label: string; options: { id: number; name: string }[]; selected: number[]; onChange: (ids: number[]) => void;
}) {
  const [query, setQuery] = useState('');
  const filtered = options.filter(r => r.name.toLowerCase().includes(query.toLowerCase()));
  return <View style={layout.card}>
    <Text style={layout.heading}>{label}</Text>
    <BiteInput label={'Search ' + label.toLowerCase()} value={query} onChangeText={setQuery} />
    <View style={layout.row}>{options.filter(o => selected.includes(o.id)).map(o => <BiteButton key={o.id} selected title={'Remove ' + o.name} onPress={() => onChange(selected.filter(id => id !== o.id))} />)}</View>
    <View style={layout.row}>{filtered.slice(0, 15).map(o => <BiteButton key={o.id} title={o.name} selected={selected.includes(o.id)}
      onPress={() => onChange(selected.includes(o.id) ? selected.filter(id => id !== o.id) : [...selected, o.id])} />)}</View>
    {filtered.length > 15 && <Text style={layout.small}>Search to narrow down {filtered.length} options.</Text>}
    {options.length === 0 && <Text style={layout.small}>No catalog entries yet. You can choose another kind of preference.</Text>}
  </View>;
}

export function MatchingSetup({ onSaved }: { onSaved: () => void }) {
  const { api } = useAuth();
  const catalog = useResource(useCallback(() => api.matchingCatalog(), [api]));
  const profile = useResource(useCallback(() => api.matchingProfile(), [api]));
  const [age, setAge] = useState('');
  const [gender, setGender] = useState('');
  const [preferred, setPreferred] = useState('any');
  const [min, setMin] = useState('18');
  const [max, setMax] = useState('100');
  const [bio, setBio] = useState('');
  const [dietary, setDietary] = useState('');
  const [preferences, setPreferences] = useState<FoodPreferences>({ canteen_ids: [], shop_ids: [], dish_ids: [], tags: [], dietary: [] });
  const [photo, setPhoto] = useState<string>();
  const [source, setSource] = useState<CropSource | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  useEffect(() => {
    const p = profile.data;
    if (p) { setAge(String(p.age)); setGender(p.gender); setPreferred(p.preferred_gender);
      setMin(String(p.min_age)); setMax(String(p.max_age)); setBio(p.bio); setPreferences(p.preferences);
      setDietary(p.preferences.dietary.join(', ')); }
  }, [profile.data]);
  async function choosePhoto() {
    try {
      const result = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 1, exif: false });
      if (!result.canceled) { const asset = result.assets[0]; setSource({ uri: asset.uri, width: asset.width, height: asset.height }); }
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not choose a photo.'); }
  }
  async function save() {
    setBusy(true); setError('');
    try {
      const input: MatchingInput = { age: Number(age), gender, preferred_gender: preferred,
        min_age: Number(min), max_age: Number(max), bio, photo_base64: photo,
        birth_date: profile.data?.birth_date,
        preferences: { ...preferences, dietary: dietary.split(',').map(s => s.trim()).filter(Boolean) } };
      await api.saveMatchingProfile(input); onSaved();
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not save matching preferences.'); }
    finally { setBusy(false); }
  }
  if (catalog.loading || profile.loading) return <BiteLoadingState />;
  return <View style={layout.section}>
    <Text style={layout.heading}>Your dating profile, your kind of company</Text>
    <Text style={layout.small}>Matching is optional, including for private accounts. When you enable dating discovery, eligible people can see your display name, age, chosen photo, bio and food preferences before a match. Saving this profile alone does not enable discovery. Your gender preferences and age range stay private. Social posts keep their own privacy.</Text>
    {catalog.error && <BiteError message={catalog.error} retry={catalog.reload} />}
    {profile.error && <BiteError message={profile.error} retry={profile.reload} />}
    <BiteInput label="Age (18-100)" keyboardType="number-pad" value={age} onChangeText={setAge} maxLength={3} />
    <Text style={layout.small}>If your account has a saved birth date, age is calculated from it. Your full birth date is never shared.</Text>
    <BiteInput label="Your gender (self-described)" value={gender} onChangeText={setGender} maxLength={32} />
    <Text style={layout.small}>Who would you like to meet?</Text>
    <View style={layout.row}>{['any', 'woman', 'man', 'nonbinary'].map(g => <BiteButton key={g} title={g === 'any' ? 'Any gender' : g} selected={preferred === g} onPress={() => setPreferred(g)} />)}</View>
    <BiteInput label="Preferred gender (Any or a self-described gender)" value={preferred} onChangeText={setPreferred} maxLength={32} />
    <View style={layout.row}><View style={{ flex: 1 }}><BiteInput label="Minimum age" value={min} onChangeText={setMin} keyboardType="number-pad" maxLength={3} /></View>
      <View style={{ flex: 1 }}><BiteInput label="Maximum age" value={max} onChangeText={setMax} keyboardType="number-pad" maxLength={3} /></View></View>
    <BiteInput label="A little about you" value={bio} onChangeText={setBio} multiline maxLength={240} />
    <BiteButton title={photo ? 'Choose another matching photo' : 'Choose matching photo (optional)'} onPress={() => { void choosePhoto(); }} disabled={busy} />
    {photo && <Text style={layout.small}>Your chosen photo is ready to save.</Text>}
    {!photo && profile.data?.photo_path && <BitePhoto path={profile.data.photo_path} label="Your matching photo" square />}
    {source && <PhotoCropEditor source={source} aspect={1} onCancel={() => setSource(null)} onSave={async result => { setPhoto(result.base64); setSource(null); }} />}
    {catalog.data && <>
      <MultiSelect label="Favorite canteens" options={catalog.data.canteens} selected={preferences.canteen_ids} onChange={ids => setPreferences(p => ({ ...p, canteen_ids: ids }))} />
      <MultiSelect label="Favorite shops" options={catalog.data.shops} selected={preferences.shop_ids} onChange={ids => setPreferences(p => ({ ...p, shop_ids: ids }))} />
      <MultiSelect label="Favorite dishes" options={catalog.data.dishes} selected={preferences.dish_ids} onChange={ids => setPreferences(p => ({ ...p, dish_ids: ids }))} />
      <Text style={layout.heading}>Food tags</Text>
      <View style={layout.row}>{catalog.data.tags.map(tag => <BiteButton key={tag} title={tag} selected={preferences.tags.includes(tag)} onPress={() => setPreferences(p => ({ ...p,
        tags: p.tags.includes(tag) ? p.tags.filter(t => t !== tag) : [...p.tags, tag] }))} />)}</View>
    </>}
    <BiteInput label="Dietary requirements (optional, separated by commas)" value={dietary} onChangeText={setDietary} maxLength={300} />
    <Text style={layout.small}>Dietary requirements are separate from favorites. They do not verify ingredients or guarantee allergy safety. Ask the venue directly.</Text>
    {error !== '' && <BiteError message={error} />}
    <BiteButton title={busy ? 'Saving...' : 'Save matching preferences'} variant="primary" disabled={busy || !catalog.data || !!profile.error || !age || !gender.trim()} onPress={() => { void save(); }} />
  </View>;
}
