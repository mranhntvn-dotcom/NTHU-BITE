import { manipulateAsync, SaveFormat } from 'expo-image-manipulator';
import { useEffect, useMemo, useRef, useState } from 'react';
import { Image, Platform, Text, View, useWindowDimensions } from 'react-native';
import { Gesture, GestureDetector, GestureHandlerRootView } from 'react-native-gesture-handler';
import Animated, { runOnJS, useAnimatedReaction, useAnimatedStyle, useSharedValue, withDelay, withTiming } from 'react-native-reanimated';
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
  const grid = useSharedValue(0);
  const [level, setLevel] = useState(1);
  const frameRef = useRef<unknown>(null);
  const maxX = (z: number) => { 'worklet'; return (sourceWidth * baseScale * z - frameWidth) / 2; };
  const maxY = (z: number) => { 'worklet'; return (sourceHeight * baseScale * z - frameHeight) / 2; };
  const showGrid = () => { 'worklet'; grid.set(1); };
  const fadeGrid = () => { 'worklet'; grid.set(withDelay(500, withTiming(0, { duration: 400 }))); };
  // Zoom keeping the point (fx, fy), measured from the frame centre, fixed under the finger or cursor.
  const zoomAround = (next: number, fx: number, fy: number) => {
    'worklet';
    const z = Math.max(1, Math.min(4, next));
    const ratio = z / zoom.get();
    zoom.set(z);
    x.set(bound(fx - (fx - x.get()) * ratio, maxX(z)));
    y.set(bound(fy - (fy - y.get()) * ratio, maxY(z)));
  };
  useAnimatedReaction(() => Math.round(zoom.get() * 4) / 4, v => runOnJS(setLevel)(v));
  const gesture = useMemo(() => Gesture.Simultaneous(
    Gesture.Pan().enabled(!busy).onStart(() => { startX.set(x.get()); startY.set(y.get()); showGrid(); })
      .onUpdate(event => {
        x.set(bound(startX.get() + event.translationX, maxX(zoom.get())));
        y.set(bound(startY.get() + event.translationY, maxY(zoom.get())));
      }).onFinalize(fadeGrid),
    Gesture.Pinch().enabled(!busy).onStart(() => { startZoom.set(zoom.get()); showGrid(); }).onUpdate(event => {
      zoomAround(startZoom.get() * event.scale, event.focalX - frameWidth / 2, event.focalY - frameHeight / 2);
    }).onFinalize(fadeGrid),
  // eslint-disable-next-line react-hooks/exhaustive-deps
  ), [busy, sourceWidth, sourceHeight, baseScale, frameWidth, frameHeight]);
  const sliderGesture = useMemo(() => Gesture.Pan().enabled(!busy).minDistance(0)
    .onBegin(showGrid).onFinalize(fadeGrid).onUpdate(event => {
      zoomAround(1 + 3 * Math.max(0, Math.min(1, event.x / frameWidth)), 0, 0);
    // eslint-disable-next-line react-hooks/exhaustive-deps
    }), [busy, sourceWidth, sourceHeight, baseScale, frameWidth, frameHeight]);
  const imageStyle = useAnimatedStyle(() => ({ transform: [
    { translateX: x.get() }, { translateY: y.get() }, { scale: zoom.get() }, { rotate: rotation + 'deg' },
  ] }));
  const gridStyle = useAnimatedStyle(() => ({ opacity: grid.get() }));
  const thumbStyle = useAnimatedStyle(() => ({ left: ((zoom.get() - 1) / 3) * (frameWidth - 20) }));
  function reset() { zoom.set(1); x.set(0); y.set(0); }
  function adjustZoom(delta: number) { zoomAround(zoom.get() + delta, 0, 0); }
  // Web only: wheel / trackpad pinch (ctrlKey) zooms around the cursor; grab cursor while dragging.
  useEffect(() => {
    const el = frameRef.current as unknown as HTMLElement | null;
    if (Platform.OS !== 'web' || !el) return;
    const onWheel = (event: WheelEvent) => {
      event.preventDefault();
      const box = el.getBoundingClientRect();
      zoomAround(zoom.get() * Math.exp(-event.deltaY * (event.ctrlKey ? 0.01 : 0.002)),
        event.clientX - box.left - frameWidth / 2, event.clientY - box.top - frameHeight / 2);
      showGrid(); fadeGrid();
    };
    const down = () => { el.style.cursor = 'grabbing'; };
    const up = () => { el.style.cursor = 'grab'; };
    el.style.cursor = 'grab';
    el.addEventListener('wheel', onWheel, { passive: false });
    el.addEventListener('pointerdown', down);
    window.addEventListener('pointerup', up);
    return () => {
      el.removeEventListener('wheel', onWheel); el.removeEventListener('pointerdown', down);
      window.removeEventListener('pointerup', up);
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sourceWidth, sourceHeight, baseScale, frameWidth, frameHeight]);
  function onSliderKey(event: { key: string; preventDefault: () => void }) {
    const delta = event.key === 'ArrowRight' || event.key === 'ArrowUp' ? 0.25
      : event.key === 'ArrowLeft' || event.key === 'ArrowDown' ? -0.25 : 0;
    if (delta) { event.preventDefault(); adjustZoom(delta); }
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
  const thirds = { position: 'absolute', backgroundColor: 'rgba(255,255,255,0.7)' } as const;
  return <GestureHandlerRootView style={{ gap: 12 }}>
    <Text style={layout.subtitle}>Drag to move. Pinch, scroll or use the slider to zoom.</Text>
    <GestureDetector gesture={gesture}>
      <View ref={frameRef as never} accessible accessibilityLabel={circular ? 'Circular avatar crop preview' : 'Photo crop preview'}
        style={[{ alignSelf: 'center', width: frameWidth, height: frameHeight, overflow: 'hidden',
          borderRadius: circular ? frameWidth / 2 : 12, backgroundColor: colors.neutral },
        Platform.OS === 'web' ? { touchAction: 'none', userSelect: 'none' } as object : null]}>
        <Animated.View style={[{ position: 'absolute',
          left: (frameWidth - source.width * baseScale) / 2,
          top: (frameHeight - source.height * baseScale) / 2 }, imageStyle]}>
          <Image source={{ uri: source.uri }} style={{ width: source.width * baseScale, height: source.height * baseScale }} />
        </Animated.View>
        <Animated.View pointerEvents="none" style={[{ position: 'absolute', inset: 0 }, gridStyle]}>
          {[1, 2].map(i => <View key={'v' + i} style={[thirds, { left: (frameWidth * i) / 3, top: 0, bottom: 0, width: 1 }]} />)}
          {[1, 2].map(i => <View key={'h' + i} style={[thirds, { top: (frameHeight * i) / 3, left: 0, right: 0, height: 1 }]} />)}
        </Animated.View>
      </View>
    </GestureDetector>
    <GestureDetector gesture={sliderGesture}>
      <View accessible focusable accessibilityRole="adjustable" accessibilityLabel="Zoom"
        accessibilityValue={{ text: level + ' times' }}
        accessibilityActions={[{ name: 'increment' }, { name: 'decrement' }]}
        onAccessibilityAction={event => adjustZoom(event.nativeEvent.actionName === 'increment' ? 0.25 : -0.25)}
        {...(Platform.OS === 'web' ? { onKeyDown: onSliderKey } as object : null)}
        style={[{ alignSelf: 'center', width: frameWidth, height: 32, justifyContent: 'center' },
          Platform.OS === 'web' ? { touchAction: 'none', cursor: 'pointer' } as object : null]}>
        <View style={{ height: 4, borderRadius: 2, backgroundColor: colors.neutral }} />
        <Animated.View style={[{ position: 'absolute', width: 20, height: 20, borderRadius: 10,
          backgroundColor: colors.ink, top: 6 }, thumbStyle]} />
      </View>
    </GestureDetector>
    <View style={layout.row}>
      <BiteButton title="Rotate" disabled={busy} onPress={() => { setRotation(v => (v + 90) % 360); reset(); }} />
      <BiteButton title="Reset crop" disabled={busy} onPress={() => { setRotation(0); reset(); }} />
    </View>
    {error && <BiteError message={error} />}
    <BiteButton title={busy ? 'Saving…' : 'Use this photo'} variant="primary" disabled={busy} onPress={() => { void save(); }} />
    <BiteButton title="Cancel crop" disabled={busy} onPress={onCancel} />
  </GestureHandlerRootView>;
}
