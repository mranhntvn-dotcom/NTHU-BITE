import { useEffect, useRef } from 'react';
import type { ViewStyle } from 'react-native';
import type { BannerSize } from './bannerLayout';
export function BannerVideo({ uri, active, onError, focusY, onNaturalSize }: {
  uri: string; active: boolean; onError: () => void; focusY: number;
  crop?: ViewStyle; onNaturalSize: (size: BannerSize) => void;
}) {
  const video = useRef<HTMLVideoElement>(null);
  useEffect(() => {
    const element = video.current;
    const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
    const update = () => { if (active && !document.hidden && !preference.matches) void element?.play().catch(e => { if (e.name !== 'AbortError') onError(); }); else element?.pause(); };
    update(); document.addEventListener('visibilitychange', update); preference.addEventListener('change', update);
    return () => { document.removeEventListener('visibilitychange', update); preference.removeEventListener('change', update); element?.pause(); };
  }, [active, onError]);
  return <video ref={video} src={uri} loop muted playsInline preload="metadata" onError={onError}
    onLoadedMetadata={event => onNaturalSize({ width: event.currentTarget.videoWidth, height: event.currentTarget.videoHeight })}
    aria-label="Live profile banner" style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: `50% ${focusY}%`, position: 'absolute' }} />;
}
