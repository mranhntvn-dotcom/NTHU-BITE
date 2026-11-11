import { Component, useCallback, useMemo, useRef, useState } from 'react';
import type { PropsWithChildren, ReactNode } from 'react';
import { PanResponder, Text, View } from 'react-native';
import { useIsFocused } from 'expo-router';
import { useReducedMotion } from 'react-native-reanimated';
import type { Appearance } from '../api/character';
import { useAuth } from '../auth/AuthProvider';
import { colors } from '../components/tokens';
import { layout } from '../components/ui';
import { AvatarCanvas, FRAMING } from './AvatarCanvas';
import { AvatarFigure } from './AvatarFigure';
import { PaperDoll } from './PaperDoll';
import { resolveLook, useWardrobeCatalog } from './look';

/** Falls back to the 2D doll if WebGL/GLB loading throws. */
export class SceneBoundary extends Component<PropsWithChildren<{ fallback: ReactNode; onFailure?: () => void }>, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  componentDidCatch() { this.props.onFailure?.(); }
  render() { return this.state.failed ? this.props.fallback : this.props.children; }
}

export function useAvatarMotion() {
  const { state } = useAuth(); const reduced = useReducedMotion();
  return !reduced && !state.user?.preferences?.reduced_motion;
}

/** Rotatable single avatar for Profile, person pages and the editor preview. */
export function CharacterStage({ appearance, height = 300, animate = true, framing = 'body' }: {
  appearance: Appearance; height?: number; animate?: boolean; framing?: keyof typeof FRAMING;
}) {
  const focused = useIsFocused(); const motion = useAvatarMotion();
  const catalog = useWardrobeCatalog();
  const look = useMemo(() => resolveLook(appearance, catalog.data), [appearance, catalog.data]);
  const [angle, setAngle] = useState(0); const origin = useRef(0); const angleRef = useRef(0); angleRef.current = angle;
  const [ready, setReady] = useState(false); const [failed, setFailed] = useState(false);
  const onFailure = useCallback(() => setFailed(true), []);
  const onReady = useCallback(() => setReady(true), []);
  const gesture = useMemo(() => PanResponder.create({
    onMoveShouldSetPanResponder: (_, g) => Math.abs(g.dx) > 8 && Math.abs(g.dx) > Math.abs(g.dy),
    onPanResponderGrant: () => { origin.current = angleRef.current; },
    onPanResponderMove: (_, g) => setAngle(origin.current + g.dx * 0.012),
  }), []);
  const fallback = <PaperDoll look={look} height={height * 0.8} />;
  return <View testID="character-stage" accessibilityLabel={ready ? '3D avatar, drag sideways to turn' : 'Avatar preview'} {...gesture.panHandlers} style={{ height, justifyContent: 'flex-end' }}>
    {focused && catalog.data ? <SceneBoundary fallback={fallback} onFailure={onFailure}>
      <AvatarCanvas position={FRAMING[framing].position.map((v, i) => i === 1 ? v * look.scale : v) as typeof FRAMING.body.position} target={FRAMING[framing].target.map((v, i) => i === 1 ? v * look.scale : v) as typeof FRAMING.body.target}><AvatarFigure look={look} rotation={angle} animate={animate && motion} onReady={onReady} /></AvatarCanvas>
    </SceneBoundary> : fallback}
    {focused && catalog.data && !ready && !failed && <Text style={[layout.small, { position: 'absolute', bottom: 0, alignSelf: 'center', color: colors.secondary }]}>Loading avatar…</Text>}
  </View>;
}
