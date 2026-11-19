import * as ImagePicker from 'expo-image-picker';
import { useState } from 'react';
import { Text } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { imageFitsUpload, MAX_IMAGE_BYTES } from '../imagePolicy';
import { BiteButton, BiteError, layout } from './ui';
import { PhotoCropEditor } from './PhotoCropEditor';
import type { CropSource } from './PhotoCropEditor';

export function AvatarEditor({ onSaved }: { onSaved: () => void }) {
  const { manager, state } = useAuth();
  const [photo, setPhoto] = useState<CropSource | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [removing, setRemoving] = useState(false);
  async function choose() {
    setError(null);
    try {
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ['images'], base64: true, quality: 1, exif: false,
      });
      if (result.canceled) return;
      const asset = result.assets[0];
      if (!imageFitsUpload(asset.base64) ||
        (asset.fileSize !== undefined && asset.fileSize > MAX_IMAGE_BYTES)) {
        throw new Error('Choose a JPEG or PNG photo up to 5 MB.');
      }
      setRemoving(false); setPhoto({ uri: asset.uri, width: asset.width, height: asset.height });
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
    {photo && <PhotoCropEditor source={photo} aspect={1} circular
      onSave={async value => {
        setBusy(true);
        try { await manager.updateAvatar(value.base64); setPhoto(null); onSaved(); }
        finally { setBusy(false); }
      }}
      onCancel={() => setPhoto(null)} />}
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
