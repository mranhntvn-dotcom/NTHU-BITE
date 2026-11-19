import { manipulateAsync, SaveFormat } from 'expo-image-manipulator';
import { useMemo, useState } from 'react';
import { Image, Text, View, useWindowDimensions } from 'react-native';
import { Gesture, GestureDetector } from 'react-native-gesture-handler';
import Animated, { useAnimatedStyle, useSharedValue } from 'react-native-reanimated';
import { BiteButton, BiteError, layout } from './ui';
import { colors } from './tokens';
import { imageFitsUpload } from '../imagePolicy';

export type CropSource = { uri: string; width: number; height: number };
export type CroppedPhoto = { uri: string; base64: string };

function bound(value: number, maximum: number) {
  'worklet';
  return Math.max(-maximum, Math.min(maximum, value));
}

export function PhotoCropEditor({ source, aspect, circular = false, onSave, onCancel }: {
  source: CropSource; aspect: number; circular?: boolean;
  onSave: (photo: CroppedPhoto) => Promise<void>; onCancel: () => void;
}) {
  const { width, height } = useWindowDimensions();
  // Keep the frame and its Use this photo button on one screen, even on short windows.
  const frameWidth = Math.min(340, width - 64, height * 0.42 * aspect);
  const frameHeight = frameWidth / aspect;
  const [rotation, setRotation] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const rotated = rotation % 180 !== 0;
  const sourceWidth = rotated ? source.height : source.width;
  const sourceHeight = rotated ? source.width : source.height;
  const baseScale = Math.max(frameWidth / sourceWidth, frameHeight / sourceHeight);
  const zoom = useSharedValue(1);
  const x = useSharedValue(0);
  const y = useSharedValue(0);
  const startX = useSharedValue(0);
  const startY = useSharedValue(0);
  const startZoom = useSharedValue(1);
  const gesture = useMemo(() => Gesture.Simultaneous(
    Gesture.Pan().enabled(!busy).onStart(() => { startX.set(x.get()); startY.set(y.get()); })
      .onUpdate(event => {
        x.set(bound(startX.get() + event.translationX, (sourceWidth * baseScale * zoom.get() - frameWidth) / 2));
        y.set(bound(startY.get() + event.translationY, (sourceHeight * baseScale * zoom.get() - frameHeight) / 2));
      }),
    Gesture.Pinch().enabled(!busy).onStart(() => startZoom.set(zoom.get())).onUpdate(event => {
      zoom.set(Math.max(1, Math.min(4, startZoom.get() * event.scale)));
      x.set(bound(x.get(), (sourceWidth * baseScale * zoom.get() - frameWidth) / 2));
      y.set(bound(y.get(), (sourceHeight * baseScale * zoom.get() - frameHeight) / 2));
    }),
  ), [busy, x, y, startX, startY, zoom, startZoom, sourceWidth, sourceHeight, baseScale, frameWidth, frameHeight]);
  const imageStyle = useAnimatedStyle(() => ({ transform: [
    { translateX: x.get() }, { translateY: y.get() }, { scale: zoom.get() }, { rotate: rotation + 'deg' },
  ] }));
  function reset() { zoom.set(1); x.set(0); y.set(0); }
  function adjustZoom(delta: number) {
    const next = Math.max(1, Math.min(4, zoom.get() + delta));
    zoom.set(next);
    x.set(bound(x.get(), (sourceWidth * baseScale * next - frameWidth) / 2));
    y.set(bound(y.get(), (sourceHeight * baseScale * next - frameHeight) / 2));
  }
  async function save() {
    if (busy) return;
    setBusy(true); setError(null);
    try {
      const scale = baseScale * zoom.get();
      const cropWidth = Math.min(sourceWidth, Math.round(frameWidth / scale));
      const cropHeight = Math.min(sourceHeight, Math.round(frameHeight / scale));
      const originX = Math.max(0, Math.min(sourceWidth - cropWidth,
        Math.round((sourceWidth - cropWidth) / 2 - x.get() / scale)));
      const originY = Math.max(0, Math.min(sourceHeight - cropHeight,
        Math.round((sourceHeight - cropHeight) / 2 - y.get() / scale)));
      for (const compress of [0.95, 0.92, 0.88, 0.84]) {
        const result = await manipulateAsync(source.uri, [
          { rotate: rotation }, { crop: { originX, originY, width: cropWidth, height: cropHeight } },
        ], { compress, format: SaveFormat.JPEG, base64: true });
        if (imageFitsUpload(result.base64)) {
          await onSave({ uri: result.uri, base64: result.base64 });
          return;
        }
      }
      throw new Error('Photo exceeds 5 MB. Try a smaller crop.');
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not save this crop.'); }
    finally { setBusy(false); }
  }
  return <View style={{ gap: 12 }}>
    <Text style={layout.subtitle}>Drag to position. Pinch or use + / − to zoom.</Text>
    <GestureDetector gesture={gesture}>
      <View accessible accessibilityLabel={circular ? 'Circular avatar crop preview' : 'Photo crop preview'}
        style={{ alignSelf: 'center', width: frameWidth, height: frameHeight, overflow: 'hidden',
          borderRadius: circular ? frameWidth / 2 : 12, backgroundColor: colors.neutral }}>
        <Animated.View style={[{ position: 'absolute',
          left: (frameWidth - source.width * baseScale) / 2,
          top: (frameHeight - source.height * baseScale) / 2 }, imageStyle]}>
          <Image source={{ uri: source.uri }} style={{ width: source.width * baseScale, height: source.height * baseScale }} />
        </Animated.View>
      </View>
    </GestureDetector>
    <View style={layout.row}>
      <BiteButton title="− Zoom out" disabled={busy} onPress={() => adjustZoom(-0.25)} />
      <BiteButton title="+ Zoom in" disabled={busy} onPress={() => adjustZoom(0.25)} />
      <BiteButton title="Rotate" disabled={busy} onPress={() => { setRotation(v => (v + 90) % 360); reset(); }} />
      <BiteButton title="Reset crop" disabled={busy} onPress={() => { setRotation(0); reset(); }} />
    </View>
    {error && <BiteError message={error} />}
    <BiteButton title={busy ? 'Saving…' : 'Use this photo'} variant="primary" disabled={busy} onPress={() => { void save(); }} />
    <BiteButton title="Cancel crop" disabled={busy} onPress={onCancel} />
  </View>;
}
