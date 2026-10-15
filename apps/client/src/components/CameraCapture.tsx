import { CameraView, useCameraPermissions } from 'expo-camera';
import { useRef, useState } from 'react';
import { Image, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import type { PostPurpose } from '../api/types';
import { PhotoCropEditor } from './PhotoCropEditor';
import type { CropSource, CroppedPhoto } from './PhotoCropEditor';
import { BiteButton, BiteError, layout } from './ui';

export type CameraPhoto = CroppedPhoto & { ticket: string };

export function CameraCapture({ purpose, sessionId, onCaptured, onCancel }: {
  purpose: PostPurpose | 'together'; sessionId?: string;
  onCaptured: (photo: CameraPhoto) => Promise<void>; onCancel: () => void;
}) {
  const { api } = useAuth();
  const camera = useRef<CameraView>(null);
  const [permission, requestPermission] = useCameraPermissions();
  const [facing, setFacing] = useState<'front' | 'back'>('back');
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [source, setSource] = useState<CropSource | null>(null);
  const [ticket, setTicket] = useState('');
  const [error, setError] = useState<string | null>(null);
  async function shoot() {
    if (!camera.current || busy || !ready) return;
    setBusy(true); setError(null);
    try {
      const token = await api.captureTicket(purpose, sessionId);
      const result = await camera.current.takePictureAsync({ quality: 0.8, exif: false });
      if (!result) throw new Error('The camera did not return a photo. Try again.');
      // Web track settings can disagree with the first captured frame. Crop the
      // actual decoded image dimensions, and let a camera still warming up retry.
      const size = await new Promise<{ width: number; height: number }>((resolve, reject) => {
        Image.getSize(result.uri, (width, height) => resolve({ width, height }), reject);
      });
      if (size.width < 16 || size.height < 16) throw new Error('The camera is still warming up. Take the photo again.');
      setTicket(token.id);
      setSource({ uri: result.uri, width: size.width, height: size.height });
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not take a photo.'); }
    finally { setBusy(false); }
  }
  if (source) return <PhotoCropEditor source={source} aspect={purpose === 'together' ? 1 : 4 / 5}
    onSave={photo => onCaptured({ ...photo, ticket })} onCancel={() => { setSource(null); setReady(false); }} />;
  return <View style={{ gap: 12 }}>
    <Text style={layout.heading}>{purpose === 'together' ? 'Your meal, right here' : 'Capture your meal'}</Text>
    {!permission?.granted ? <>
      <Text style={layout.subtitle}>Allow the camera to take a fresh photo for this moment.</Text>
      <BiteButton title="Allow camera" variant="primary" onPress={() => {
        void requestPermission().catch(() => setError('Camera access is unavailable. Check your device settings.'));
      }} />
    </> : <>
      <CameraView ref={camera} facing={facing} mode="picture" mirror={false}
        onCameraReady={() => setReady(true)} onMountError={event => setError(event.message)}
        style={{ width: '100%', aspectRatio: purpose === 'together' ? 1 : 4 / 5, borderRadius: 16, overflow: 'hidden' }} />
      <BiteButton title={busy ? 'Taking photo…' : 'Take photo'} variant="primary"
        disabled={!ready || busy} onPress={() => { void shoot(); }} />
      <BiteButton title="Switch camera" disabled={busy} onPress={() => {
        setReady(false); setFacing(value => value === 'back' ? 'front' : 'back');
      }} />
    </>}
    {error && <BiteError message={error} />}
    <BiteButton title="Cancel camera" disabled={busy} onPress={onCancel} />
  </View>;
}
