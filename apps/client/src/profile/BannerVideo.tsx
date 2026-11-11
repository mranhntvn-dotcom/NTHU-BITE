import { useEffect } from 'react';
import { AppState, StyleSheet } from 'react-native';
import { VideoView, useVideoPlayer } from 'expo-video';
import type { BannerSize } from './bannerLayout';
import type { ViewStyle } from 'react-native';
export function BannerVideo({ uri, active, onError, crop, onNaturalSize }: {
  uri: string; active: boolean; onError: () => void; focusY: number;
  crop?: ViewStyle; onNaturalSize: (size: BannerSize) => void;
}) {
  const player = useVideoPlayer(uri, p => { p.loop = true; p.muted = true; });
  useEffect(() => {
    const update = () => { if (active && AppState.currentState === 'active') player.play(); else player.pause(); };
    update(); const sub = AppState.addEventListener('change', update);
    const status = player.addListener('statusChange', e => { if (e.status === 'error') onError(); });
    return () => { sub.remove(); status.remove(); };
  }, [active, player, onError]);
  useEffect(() => {
    const size = player.videoTrack?.size ?? player.availableVideoTracks[0]?.size;
    if (size) onNaturalSize(size);
    const source = player.addListener('sourceLoad', event => {
      const size = event.availableVideoTracks[0]?.size;
      if (size) onNaturalSize(size);
    });
    return () => source.remove();
  }, [player, onNaturalSize]);
  return <VideoView player={player} contentFit="cover" nativeControls={false} surfaceType="textureView" style={crop ?? StyleSheet.absoluteFill} accessibilityLabel="Live profile banner" />;
}
