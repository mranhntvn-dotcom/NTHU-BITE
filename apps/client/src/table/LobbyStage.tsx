/* R3F scene elements use Three.js properties rather than DOM attributes. */
/* eslint-disable react/no-unknown-property */
import type { ReactNode } from 'react';
import { Suspense, useCallback, useMemo, useRef, useState } from 'react';
import { Text, View, useWindowDimensions } from 'react-native';
import { useIsFocused } from 'expo-router';
import { Vector3 } from 'three';
import type { Group } from 'three';
import type { TableLobbyState } from '../api/parties';
import { AvatarCanvas } from '../avatar/AvatarCanvas';
import type { Vec } from '../avatar/AvatarCanvas';
import { AvatarFigure } from '../avatar/AvatarFigure';
import { SceneBoundary, useAvatarMotion } from '../avatar/CharacterStage';
import { PaperDoll } from '../avatar/PaperDoll';
import { resolveLook, useWardrobeCatalog } from '../avatar/look';
import { useFrame, useThree } from '../avatar/fiber';
import { colors, typography } from '../components/tokens';

const WOOD = '#C9A27A', WOOD_DARK = '#6E4F37', CHAIR = '#8A5A3C';
const TABLE_Y = 0.62, SEAT_RADIUS = 0.98;

/** Seats on the far arc of a round table, everyone facing its centre; the host takes the middle. */
export function seatLayout(count: number) {
  const order = Array.from({ length: count }, (_, i) => i === 0 ? 0 : i % 2 ? Math.ceil(i / 2) : -Math.ceil(i / 2));
  const step = count <= 1 ? 0 : Math.min(0.95, (Math.PI * 1.15) / Math.max(1, count - 1));
  return order.map(k => { const a = k * step; return { position: [Math.sin(a) * SEAT_RADIUS, 0, -Math.cos(a) * SEAT_RADIUS] as Vec, rotation: -a }; });
}

function Table() {
  return <group>
    <mesh position={[0, TABLE_Y, 0]}><cylinderGeometry args={[0.58, 0.58, 0.05, 40]} /><meshToonMaterial color={WOOD} /></mesh>
    <mesh position={[0, TABLE_Y / 2, 0]}><cylinderGeometry args={[0.05, 0.07, TABLE_Y, 14]} /><meshToonMaterial color={WOOD_DARK} /></mesh>
    <mesh position={[0, 0.015, 0]}><cylinderGeometry args={[0.28, 0.32, 0.03, 24]} /><meshToonMaterial color={WOOD_DARK} /></mesh>
    <mesh position={[0.16, TABLE_Y + 0.05, 0.12]}><cylinderGeometry args={[0.11, 0.08, 0.06, 20]} /><meshToonMaterial color="#FFFDF6" /></mesh>
    <mesh position={[-0.2, TABLE_Y + 0.07, -0.05]}><cylinderGeometry args={[0.045, 0.038, 0.1, 14]} /><meshToonMaterial color="#C65332" /></mesh>
  </group>;
}

/** Chair in the seat's local frame: front edge at z = +0.18, seat top at y = 0.40 (contract). */
function Chair({ empty }: { empty?: boolean }) {
  const material = <meshToonMaterial color={CHAIR} transparent={empty} opacity={empty ? 0.45 : 1} />;
  return <group>
    <mesh position={[0, 0.38, -0.02]}><boxGeometry args={[0.4, 0.04, 0.4]} />{material}</mesh>
    <mesh position={[0, 0.62, -0.21]}><boxGeometry args={[0.4, 0.44, 0.04]} />{material}</mesh>
    {[[-0.17, 0.15], [0.17, 0.15], [-0.17, -0.19], [0.17, -0.19]].map(([x, z], i) => <mesh key={i} position={[x, 0.18, z]}><boxGeometry args={[0.035, 0.36, 0.035]} />{material}</mesh>)}
  </group>;
}

/** Reports screen positions of the given 3D anchors whenever the view changes. */
function Projector({ anchors, onProject }: { anchors: Vec[]; onProject: (points: { x: number; y: number }[]) => void }) {
  const camera = useThree(state => state.camera); const size = useThree(state => state.size);
  const last = useRef(''); const v = useMemo(() => new Vector3(), []);
  useFrame(() => {
    const points = anchors.map(a => { v.set(...a).project(camera); return { x: Math.round((v.x + 1) / 2 * size.width), y: Math.round((1 - v.y) / 2 * size.height) }; });
    const key = JSON.stringify(points);
    if (key !== last.current) { last.current = key; onProject(points); }
  });
  return null;
}

/** Pops a late joiner in (scale 0 to 1 with a small overshoot, ~400 ms); `animate` false just shows them. */
function Pop({ animate, children }: { animate: boolean; children: ReactNode }) {
  const ref = useRef<Group>(null); const t = useRef(animate ? 0 : 1);
  useFrame((_, delta) => {
    if (t.current >= 1) return;
    t.current = Math.min(1, t.current + delta / 0.4);
    const x = t.current - 1; ref.current?.scale.setScalar(Math.max(0.001, 1 + 2.70158 * x ** 3 + 1.70158 * x ** 2));
  });
  return <group ref={ref} scale={animate ? 0.001 : 1}>{children}</group>;
}

/** The table lobby: everyone sits around the table; open seats stay empty; host wears a crown. */
export function LobbyStage({ lobby }: { lobby: TableLobbyState }) {
  const focused = useIsFocused(); const motion = useAvatarMotion(); const { width } = useWindowDimensions();
  const catalog = useWardrobeCatalog();
  // Members already seated when the stage opened never pop; anyone who appears later does (unless reduced motion).
  const initial = useRef(new Set(lobby.seats.flatMap(s => s.member ? [s.member.user_id] : [])));
  const seats = useMemo(() => seatLayout(lobby.seats.length), [lobby.seats.length]);
  const looks = useMemo(() => lobby.seats.map(s => s.member ? resolveLook(s.member.appearance, catalog.data, 'Sit') : null), [lobby.seats, catalog.data]);
  const anchors = useMemo(() => seats.map((s, i) => [s.position[0], 1.12 * (looks[i]?.scale ?? 1), s.position[2]] as Vec), [seats, looks]);
  const [tags, setTags] = useState<{ x: number; y: number }[]>([]);
  const [ready, setReady] = useState(false); const onReady = useCallback(() => setReady(true), []);
  const height = Math.round(Math.min(340, Math.max(240, width * 0.6)));
  const filled = lobby.seats.filter(s => s.member).length;
  const fallback = <View style={{ flexDirection: 'row', justifyContent: 'center', alignItems: 'flex-end', gap: 12, height }}>
    {looks.map((look, i) => look ? <PaperDoll key={i} look={look} height={height * 0.55} /> : <View key={i} style={{ width: 34, height: height * 0.4, borderRadius: 17, borderWidth: 1.5, borderStyle: 'dashed', borderColor: colors.secondary }} />)}
  </View>;
  return <View testID="table-lobby-stage" accessibilityLabel={(ready ? '3D lobby ready' : 'Table lobby') + `, ${filled} of ${lobby.capacity} seats filled`}
    style={{ height, borderRadius: 24, overflow: 'hidden', backgroundColor: '#F3EBDD' }}>
    {focused && catalog.data ? <SceneBoundary fallback={fallback}>
      <AvatarCanvas position={[0, 1.9, 2.95]} target={[0, 0.55, -0.4]} fov={38}>
        <mesh rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[2.6, 48]} /><meshToonMaterial color="#EADBC4" /></mesh>
        <Table />
        {seats.map((seat, i) => {
          const member = lobby.seats[i]?.member; const look = looks[i];
          return <group key={member?.user_id ?? 'open-' + i} position={seat.position} rotation={[0, seat.rotation, 0]}>
            <group scale={look?.scale ?? 1}><Chair empty={!member} /></group>
            {member && look && <Suspense fallback={null}>
              <Pop animate={motion && !initial.current.has(member.user_id)}>
                <AvatarFigure look={look} animate={motion} shadow={false} onReady={i === 0 ? onReady : undefined} />
                {member.host && <mesh position={[0, 1.22 * look.scale, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.1, 0.03, 10, 24]} /><meshToonMaterial color="#F2B632" /></mesh>}
              </Pop>
            </Suspense>}
          </group>;
        })}
        <Projector anchors={anchors} onProject={setTags} />
      </AvatarCanvas>
    </SceneBoundary> : fallback}
    {focused && catalog.data && ready && lobby.seats.map((seat, i) => seat.member && tags[i] ? <View key={seat.member.user_id} pointerEvents="none"
      style={{ position: 'absolute', left: tags[i].x - 60, top: tags[i].y - 26, width: 120, alignItems: 'center' }}>
      <Text numberOfLines={1} style={{ maxWidth: 120, paddingHorizontal: 8, paddingVertical: 2, borderRadius: 10, overflow: 'hidden', fontFamily: typography.bodyBold, fontSize: 11,
        color: seat.member.me ? '#FFFFFF' : colors.text, backgroundColor: seat.member.me ? colors.terracotta : 'rgba(255,255,255,0.88)' }}>
        {(seat.member.me ? 'You' : seat.member.display_name) + (seat.member.checked_in ? ' ✓' : '')}
      </Text>
    </View> : null)}
    <View pointerEvents="none" style={{ position: 'absolute', left: 14, top: 12 }}>
      <Text style={{ fontFamily: typography.bodyBold, fontSize: 12, color: colors.primary, letterSpacing: 0.6 }}>LOBBY · {filled}/{lobby.capacity}{ready ? '' : ' · Loading avatars…'}</Text>
    </View>
  </View>;
}
