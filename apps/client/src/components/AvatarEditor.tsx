import * as ImagePicker from 'expo-image-picker';
import { useState } from 'react';
import { Image, Text } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { BiteButton, BiteError, layout } from './ui';

export function AvatarEditor({ onSaved }: { onSaved: () => void }) {
  const { manager, state } = useAuth();
  const [photo, setPhoto] = useState<{ base64: string; uri: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [removing, setRemoving] = useState(false);
  async function choose() {
    setError(null);
    try {
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ['images'], base64: true, quality: 0.7, exif: false,
      });
      if (result.canceled) return;
      const asset = result.assets[0];
      if (!asset.base64 || asset.base64.length > 2_666_668 || asset.width * asset.height > 16_000_000 ||
        (asset.fileSize !== undefined && asset.fileSize > 2_000_000)) {
        throw new Error('Choose a JPEG or PNG photo up to 2 MB and 16 megapixels.');
      }
      setRemoving(false); setPhoto({ uri: asset.uri, base64: asset.base64 });
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not choose your avatar.'); }
  }
  async function save(image: string | null) {
    setBusy(true); setError(null);
    try { await manager.updateAvatar(image); setPhoto(null); onSaved(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not save your avatar.'); }
    finally { setBusy(false); }
  }
  return <>
    <Text style={layout.subtitle}>Choose the face of your food diary.</Text>
    <BiteButton title={photo ? 'Choose another avatar' : 'Choose avatar photo'} disabled={busy}
      onPress={() => { void choose(); }} />
    {photo && <>
      <Image source={{ uri: photo.uri }} accessibilityLabel="Avatar preview"
        style={{ width: 160, height: 160, borderRadius: 80, alignSelf: 'center' }} resizeMode="cover" />
      <Text style={layout.small}>Your avatar uses this circular crop. JPEG/PNG, up to 2 MB; location metadata is removed.</Text>
      <BiteButton title={busy ? 'Saving avatar…' : 'Save avatar'} variant="primary" disabled={busy}
        onPress={() => { void save(photo.base64); }} />
      <BiteButton title="Cancel selection" disabled={busy} onPress={() => setPhoto(null)} />
    </>}
    {!!state.user?.avatar_path && !photo && <>
      {removing ? <>
        <Text style={layout.subtitle}>Remove this avatar and use your initials?</Text>
        <BiteButton title="Confirm remove avatar" variant="destructive" disabled={busy}
          onPress={() => { void save(null); }} />
        <BiteButton title="Keep avatar" disabled={busy} onPress={() => setRemoving(false)} />
      </> : <BiteButton title="Remove avatar" disabled={busy} onPress={() => setRemoving(true)} />}
    </>}
    {error && <BiteError message={error} />}
  </>;
}
