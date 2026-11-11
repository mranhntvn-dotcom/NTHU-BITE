import { useCallback, useEffect, useState } from 'react';
import { Image, StyleSheet, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { useIsFocused } from 'expo-router';
import { useReducedMotion } from 'react-native-reanimated';
import type { ProfileBanner } from '../api/presentation';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { colors } from '../components/tokens';
import { BannerVideo } from './BannerVideo';
import { blobSource } from './bannerFiles';
import { bannerCoverLayout } from './bannerLayout';
import type { BannerSize } from './bannerLayout';

type Source = { uri: string; dispose: () => void };
/** Banners use a 4:1 crop (width : height) at the saved vertical focus. */
export const BANNER_RATIO = 4;
export function BannerSurface({ value, height, paused = false, local, focusY, onOverflowChange }: {
  value: ProfileBanner; height?: number; paused?: boolean; local?: { uri: string; video: boolean };
  focusY?: number; onOverflowChange?: (pixels: number) => void;
}) {
  const { api, state } = useAuth(); const focused = useIsFocused(); const reduced = useReducedMotion();
  const motion = focused && !reduced && !state.user?.preferences?.reduced_motion;
  const [poster, setPoster] = useState<Source | null>(null); const [movie, setMovie] = useState<Source | null>(null); const [failed, setFailed] = useState(false);
  const [box, setBox] = useState<BannerSize>({ width: 0, height: 0 });
  const [natural, setNatural] = useState<(BannerSize & { uri: string }) | null>(null);
  const fail = useCallback(() => setFailed(true), []);
  const data = useResource(useCallback(async (signal: AbortSignal) => {
    if (local || !focused || !value.poster_path) return null;
    const poster = await blobSource(await api.bannerFile(value.poster_path, signal), false);
    let movie: Source | null = null;
    try { if (value.kind === 'video' && motion && value.media_path) movie = await blobSource(await api.bannerFile(value.media_path, signal), true); }
    catch { /* Static poster remains usable when motion is unavailable. */ }
    if (signal.aborted) { poster.dispose(); movie?.dispose(); return null; }
    return { poster, movie };
  }, [api, value.poster_path, value.media_path, value.kind, motion, local, focused]));
  useEffect(() => {
    const loaded = data.data; setPoster(loaded?.poster ?? null); setMovie(loaded?.movie ?? null); setFailed(false);
    return () => { loaded?.movie?.dispose(); loaded?.poster.dispose(); };
  }, [data.data]);
  const imageUri = local ? (!local.video ? local.uri : undefined) : poster?.uri;
  const videoUri = local ? (local.video ? local.uri : undefined) : movie?.uri;
  useEffect(() => {
    let cancelled = false;
    setFailed(false);
    if (imageUri) Image.getSize(imageUri, (width, height) => {
      if (!cancelled) setNatural({ uri: imageUri, width, height });
    }, () => { /* onLoad can still provide dimensions if the size lookup fails. */ });
    return () => { cancelled = true; };
  }, [imageUri, videoUri]);
  const videoSize = useCallback((size: BannerSize) => {
    // Saved video uses its normalized poster; local files use video metadata.
    if (!imageUri && videoUri) setNatural({ uri: videoUri, ...size });
  }, [imageUri, videoUri]);
  const size = natural?.uri === (imageUri ?? videoUri) ? natural : null;
  const position = Math.max(0, Math.min(100, focusY ?? value.focus_y ?? 50));
  const crop = size && bannerCoverLayout(box, size, position);
  const overflow = crop ? Math.max(0, crop.height - box.height) : 0;
  useEffect(() => { onOverflowChange?.(overflow); }, [onOverflowChange, overflow]);
  return <View testID="profile-banner" pointerEvents="none" onLayout={event => setBox(event.nativeEvent.layout)} style={{ ...(height === undefined ? { aspectRatio: BANNER_RATIO } : { height }), width: '100%', backgroundColor: colors.background, overflow: 'hidden' }}>
    {imageUri && <Image source={{ uri: imageUri }} accessibilityLabel="Profile banner" style={crop ?? StyleSheet.absoluteFill}
      onLoad={event => {
        // Native reports the decoded size here; react-native-web omits `source`, and Image.getSize above covers it.
        const source = (event.nativeEvent as { source?: { width?: number; height?: number } } | undefined)?.source;
        if (source?.width && source.height) setNatural({ uri: imageUri, width: source.width, height: source.height });
      }} resizeMode="cover" />}
    {videoUri && (motion || local?.video) && !failed && <BannerVideo uri={videoUri} active={motion && !paused} onError={fail}
      focusY={position} crop={crop ?? undefined} onNaturalSize={videoSize} />}
    <LinearGradient pointerEvents="none" colors={[colors.background + '00', colors.background + '3D', colors.background + 'D9', colors.background]} locations={[0, 0.35, 0.75, 1]} style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: '75%' }} />
  </View>;
}
