import { CameraView, useCameraPermissions } from 'expo-camera';
import * as ImagePicker from 'expo-image-picker';
import { useRef, useState } from 'react';
import { Image, Pressable, Text, View, useWindowDimensions } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import type { PostPurpose } from '../api/types';
import { imageFitsUpload, MAX_IMAGE_BYTES } from '../imagePolicy';
import { PhotoCropEditor } from './PhotoCropEditor';
import type { CropSource, CroppedPhoto } from './PhotoCropEditor';
import { brutal, colors, typography } from './tokens';
import { BiteButton, BiteError, IconButton, Reveal, layout } from './ui';

/** `ticket` is empty for a library upload: uploads may be posted but never count as fresh meal proof. */
export type CameraPhoto = CroppedPhoto & { ticket: string; source: 'camera' | 'upload' };

export function CameraCapture({ purpose, sessionId, onCaptured, onCancel }: {
  purpose: PostPurpose | 'together'; sessionId?: string;
  onCaptured: (photo: CameraPhoto) => Promise<void>; onCancel: () => void;
}) {
  const { api } = useAuth();
  const { width, height } = useWindowDimensions();
  const camera = useRef<CameraView>(null);
  const [permission, requestPermission] = useCameraPermissions();
  const [facing, setFacing] = useState<'front' | 'back'>('back');
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [source, setSource] = useState<CropSource | null>(null);
  const [ticket, setTicket] = useState('');
  const [origin, setOrigin] = useState<'camera' | 'upload'>('camera');
  const [error, setError] = useState<string | null>(null);
  // Together photos prove a shared meal, so they stay camera-only.
  const uploads = purpose !== 'together';
  const aspect = purpose === 'together' ? 1 : 4 / 5;
  // The viewfinder fits the window so the shutter is always on screen.
  const viewWidth = Math.min(width - 72, 420, height * 0.5 * aspect);

  async function shoot() {
    if (!camera.current || busy || !ready) return;
    setBusy(true); setError(null);
    try {
      const token = await api.captureTicket(purpose, sessionId);
      const result = await camera.current.takePictureAsync({ quality: 1, exif: false });
      if (!result) throw new Error('The camera did not return a photo. Try again.');
      // Web track settings can disagree with the first captured frame. Crop the
      // actual decoded image dimensions, and let a camera still warming up retry.
      const size = await new Promise<{ width: number; height: number }>((resolve, reject) => {
        Image.getSize(result.uri, (w, h) => resolve({ width: w, height: h }), reject);
      });
      if (size.width < 16 || size.height < 16) throw new Error('The camera is still warming up. Take the photo again.');
      setTicket(token.id); setOrigin('camera');
      setSource({ uri: result.uri, width: size.width, height: size.height });
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not take a photo.'); }
    finally { setBusy(false); }
  }

  async function choose() {
    setError(null);
    try {
      const result = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], base64: true, quality: 1, exif: false });
      if (result.canceled) return;
      const asset = result.assets[0];
      if (!imageFitsUpload(asset.base64) || (asset.fileSize !== undefined && asset.fileSize > MAX_IMAGE_BYTES)) {
        throw new Error('Choose a JPEG or PNG photo up to 5 MB.');
      }
      setTicket(''); setOrigin('upload');
      setSource({ uri: asset.uri, width: asset.width, height: asset.height });
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not open your photos.'); }
  }

  if (source) return <PhotoCropEditor source={source} aspect={aspect}
    onSave={photo => onCaptured({ ...photo, ticket, source: origin })} onCancel={() => { setSource(null); setReady(false); }} />;

  const library = uploads && <BiteButton title="Choose from library" disabled={busy} onPress={() => { void choose(); }} />;
  return <View style={{ gap: 12 }}>
    <Text style={layout.heading}>{purpose === 'together' ? 'Your meal, right here' : 'Capture your meal'}</Text>
    {!permission?.granted ? <>
      <Text style={layout.subtitle}>{uploads ? 'Take a fresh photo, or pick one you already have.' : 'Allow the camera to take a fresh photo for this moment.'}</Text>
      <View style={layout.row}>
        <BiteButton title="Allow camera" variant="primary" onPress={() => {
          void requestPermission().catch(() => setError('Camera access is unavailable. Check your device settings.'));
        }} />
        {library}
      </View>
    </> : <>
      <View style={{ alignSelf: 'center', width: viewWidth, aspectRatio: aspect, borderRadius: 16, overflow: 'hidden', ...brutal.slab(3, colors.ink) }}>
        <CameraView ref={camera} facing={facing} mode="picture" mirror={false}
          onCameraReady={() => setReady(true)} onMountError={event => setError(event.message)}
          style={{ width: '100%', height: '100%' }} />
        <Pressable accessibilityRole="button" accessibilityLabel={busy ? 'Taking photo' : 'Take photo'}
          accessibilityState={{ disabled: !ready || busy }} disabled={!ready || busy} onPress={() => { void shoot(); }}
          style={({ pressed }) => ({ position: 'absolute', bottom: 14, alignSelf: 'center', width: 68, height: 68, borderRadius: 34,
            borderWidth: 5, borderColor: '#FFFFFF', backgroundColor: pressed || busy ? colors.primary : 'rgba(255,255,255,0.35)',
            opacity: ready ? 1 : 0.5 })} />
        <View style={{ position: 'absolute', top: 10, right: 10 }}>
          <IconButton title="Switch camera" name="camera-reverse-outline" disabled={busy}
            onPress={() => { setReady(false); setFacing(value => value === 'back' ? 'front' : 'back'); }} />
        </View>
        {!ready && <Text style={{ position: 'absolute', top: 18, left: 14, fontFamily: typography.monoBold, fontSize: 11, color: '#FFFFFF' }}>STARTING CAMERA…</Text>}
      </View>
      <View style={[layout.row, { justifyContent: 'center' }]}>
        {library}
        <BiteButton title="Cancel" disabled={busy} onPress={onCancel} />
      </View>
      {uploads && <Text style={[layout.small, { textAlign: 'center' }]}>Library photos can be posted, but only fresh camera photos count as meal proof.</Text>}
    </>}
    {error && <Reveal><BiteError message={error} /></Reveal>}
    {!permission?.granted && <BiteButton title="Cancel" disabled={busy} onPress={onCancel} />}
  </View>;
}
