import * as ImagePicker from 'expo-image-picker';
import { useState } from 'react';
import { Image, Text } from 'react-native';
import { ApiError } from '../api/client.ts';
import type { PhotoInput } from '../api/types.ts';
import { BiteButton, BiteCard, BiteError, BiteInput, layout } from './ui';

export function PhotoComposer({ title, submit, onCreated }: {
  title: string; submit: (data: PhotoInput) => Promise<unknown>; onCreated: () => void;
}) {
  const [photo, setPhoto] = useState<{ base64: string; uri: string } | null>(null);
  const [caption, setCaption] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  async function pick() {
    setError(null);
    setSaved(false);
    try {
      // Called directly from a user gesture so the web file chooser is allowed.
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ['images'], base64: true, quality: 0.7, exif: false,
      });
      if (result.canceled) return;
      const asset = result.assets[0];
      if (!asset.base64 || asset.base64.length > 2_666_668 ||
        asset.width * asset.height > 16_000_000 ||
        (asset.fileSize !== undefined && asset.fileSize > 2_000_000)) {
        throw new Error('Choose a JPEG or PNG photo up to 2 MB and 16 megapixels.');
      }
      setPhoto({ base64: asset.base64, uri: asset.uri });
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not choose a photo.');
    }
  }

  async function save() {
    if (!photo || busy) return;
    setBusy(true);
    setError(null);
    setSaved(false);
    try {
      await submit({ image_base64: photo.base64, caption: caption.trim() });
      setPhoto(null);
      setCaption('');
      setSaved(true);
      onCreated();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : 'Could not save this photo.');
    } finally { setBusy(false); }
  }

  return <BiteCard>
    <Text style={layout.heading}>{title}</Text>
    <BiteButton title={photo ? 'Choose another photo' : 'Choose photo'} disabled={busy}
      onPress={() => { void pick(); }} />
    {photo && <Image source={{ uri: photo.uri }} accessibilityLabel="Selected photo preview"
      style={{ width: '100%', aspectRatio: 4 / 3, borderRadius: 12 }} resizeMode="contain" />}
    <BiteInput label="Caption (optional)" multiline value={caption} maxLength={1000}
      editable={!busy} onChangeText={setCaption} />
    <Text style={layout.small}>JPEG or PNG, up to 2 MB. Location metadata is removed when saved.</Text>
    <BiteButton title={busy ? 'Saving photo…' : title} variant="primary" disabled={busy || !photo}
      onPress={() => { void save(); }} />
    {saved && <Text style={layout.subtitle} accessibilityLiveRegion="polite">Photo saved.</Text>}
    {error && <BiteError message={error} />}
  </BiteCard>;
}
