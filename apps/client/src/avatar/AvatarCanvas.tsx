/* R3F scene elements use Three.js properties rather than DOM attributes. */
/* eslint-disable react/no-unknown-property */
import { Suspense, useEffect, useState } from 'react';
import { Platform } from 'react-native';
import type { PropsWithChildren } from 'react';
import { Canvas, useThree } from './fiber';
import { avatarAssetSettled, loadAvatarAsset } from './AvatarFigure';

export type Vec = [number, number, number];
/** Keeps the camera on the requested framing; a change re-renders once (no idle loop). */
function CameraRig({ position, target }: { position: Vec; target: Vec }) {
  const camera = useThree(state => state.camera); const invalidate = useThree(state => state.invalidate);
  const [px, py, pz] = position; const [tx, ty, tz] = target;
  useEffect(() => {
    camera.position.set(px, py, pz); camera.lookAt(tx, ty, tz); camera.updateProjectionMatrix(); invalidate();
  }, [camera, invalidate, px, py, pz, tx, ty, tz]);
  return null;
}

/** Framings for the ≈1.25 m v3 chibi bodies (head centre ≈1.08 m, crotch ≈0.53-0.58 m). */
export const FRAMING = {
  body: { position: [0, 0.8, 3.2] as Vec, target: [0, 0.64, 0] as Vec },
  face: { position: [0, 1.1, 1.9] as Vec, target: [0, 1.05, 0] as Vec },
  legs: { position: [0, 0.4, 1.8] as Vec, target: [0, 0.26, 0] as Vec },
};

/** Shared lighting and camera; renders on demand. */
export function AvatarCanvas({ children, position = FRAMING.body.position, target = FRAMING.body.target, fov = 36 }: PropsWithChildren<{
  position?: Vec; target?: Vec; fov?: number;
}>) {
  // Mount the canvas only once both body GLBs have loaded or failed (see loadAvatarAsset).
  const [settled, setSettled] = useState(avatarAssetSettled);
  useEffect(() => {
    if (settled) return;
    let live = true;
    void loadAvatarAsset().then(() => { if (live) setSettled(true); });
    return () => { live = false; };
  }, [settled]);
  if (!settled) return null;
  // Native: expo-gl flickered on Android with on-demand frames; render every tick there (the idle pose animates anyway).
  // Tight near/far: Android GL often has a 16-bit depth buffer, and layered garments a few mm apart z-fight with the default 0.1-1000 range.
  return <Canvas frameloop={Platform.OS === 'web' ? 'demand' : 'always'} {...(Platform.OS === 'web' ? { dpr: [1, 1.5] } : {})} camera={{ position, fov, near: 0.3, far: 12 }} gl={{ antialias: true, alpha: true }}>
    <CameraRig position={position} target={target} />
    <hemisphereLight args={['#FFFDF6', '#C9BFA8', 1.5]} />
    <directionalLight position={[2.5, 4, 3]} intensity={2.0} />
    <directionalLight position={[-2.5, 2, -3]} intensity={0.9} color="#FFE2B8" />
    <Suspense fallback={null}>{children}</Suspense>
  </Canvas>;
}
