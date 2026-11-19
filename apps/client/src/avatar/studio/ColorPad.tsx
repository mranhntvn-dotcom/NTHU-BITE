import { useMemo, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import { PanResponder, Platform, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { colors } from '../../components/tokens';
import { isFocusVisible } from '../../components/ui';
import { hsvToHex } from '../hexColor';
import type { Hsv } from '../hexColor';

const clamp = (n: number, max: number) => Math.min(max, Math.max(0, n));
const THUMB = 26;
const HUE_STOPS = [0, 60, 120, 180, 240, 300, 360].map(h => hsvToHex({ hue: h, saturation: 100, value: 100 }));

// One draggable surface; `pick` maps a clamped fraction (0-1) of width/height to a colour change.
function Surface({ label, text, height, disabled, thumb, pick, step, children }: {
  label: string; text: string; height: number; disabled: boolean; thumb: { x: number; y: number; color: string };
  pick: (fx: number, fy: number) => void; step: (key: string) => void; children: ReactNode;
}) {
  const size = useRef({ w: 1, h: height });
  const start = useRef({ x: 0, y: 0 });
  const [focus, setFocus] = useState(false);
  const [width, setWidth] = useState(0);
  const live = useRef({ disabled, pick });
  live.current = { disabled, pick };
  const move = (x: number, y: number) => live.current.pick(
    clamp(x, size.current.w) / size.current.w, clamp(y, size.current.h) / size.current.h);
  const gesture = useMemo(() => PanResponder.create({
    onStartShouldSetPanResponder: () => !live.current.disabled,
    onMoveShouldSetPanResponder: () => !live.current.disabled,
    onPanResponderTerminationRequest: () => false,
    onPanResponderGrant: evt => {
      start.current = { x: evt.nativeEvent.locationX, y: evt.nativeEvent.locationY };
      move(start.current.x, start.current.y);
    },
    onPanResponderMove: (_, g) => move(start.current.x + g.dx, start.current.y + g.dy),
  }), []); // eslint-disable-line react-hooks/exhaustive-deps
  const web = Platform.OS === 'web' ? {
    tabIndex: disabled ? -1 : 0,
    onKeyDown: (e: unknown) => {
      const { key, preventDefault } = e as { key: string; preventDefault: () => void };
      if (disabled || !key.startsWith('Arrow')) return;
      preventDefault.call(e);
      step(key);
    },
  } as object : {};
  const actions = (name: string) => { if (!disabled) step(name === 'increment' ? 'ArrowUp' : 'ArrowDown'); };
  return <View accessible accessibilityRole="adjustable" accessibilityLabel={label} accessibilityValue={{ text }}
    accessibilityState={{ disabled }} accessibilityActions={[{ name: 'increment' }, { name: 'decrement' }]}
    onAccessibilityAction={e => actions(e.nativeEvent.actionName)}
    onLayout={e => { size.current = { w: e.nativeEvent.layout.width || 1, h: e.nativeEvent.layout.height || 1 };
      setWidth(e.nativeEvent.layout.width); }}
    onFocus={() => setFocus(isFocusVisible())} onBlur={() => setFocus(false)}
    {...gesture.panHandlers} {...web}
    style={[{ height, borderRadius: 10, borderWidth: focus ? 3 : 1, borderColor: focus ? colors.link : colors.border,
      overflow: 'hidden', opacity: disabled ? 0.5 : 1 }, Platform.OS === 'web' ? { touchAction: 'none', cursor: 'pointer' } as object : null]}>
    {children}
    <View pointerEvents="none" style={{ position: 'absolute', width: THUMB, height: THUMB, borderRadius: THUMB / 2,
      borderWidth: 3, borderColor: '#FFFFFF', backgroundColor: thumb.color,
      left: thumb.x * width - THUMB / 2, top: thumb.y * height - THUMB / 2,
      shadowColor: '#000000', shadowOpacity: 0.5, shadowRadius: 2, elevation: 3 }} />
  </View>;
}

export function ColorPad({ label, hsv, disabled, onChange }: {
  label: string; hsv: Hsv; disabled: boolean; onChange: (next: Hsv) => void;
}) {
  const fill = { position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 } as const;
  const sat = Math.round(hsv.saturation), val = Math.round(hsv.value), hue = Math.round(hsv.hue);
  return <View style={{ gap: 8 }}>
    <Surface label={label + ' saturation and brightness'} text={`saturation ${sat}%, brightness ${val}%`} height={160}
      disabled={disabled} thumb={{ x: hsv.saturation / 100, y: 1 - hsv.value / 100, color: hsvToHex(hsv) }}
      pick={(fx, fy) => onChange({ ...hsv, saturation: fx * 100, value: (1 - fy) * 100 })}
      step={key => onChange({ ...hsv,
        saturation: clamp(hsv.saturation + (key === 'ArrowRight' ? 5 : key === 'ArrowLeft' ? -5 : 0), 100),
        value: clamp(hsv.value + (key === 'ArrowUp' ? 5 : key === 'ArrowDown' ? -5 : 0), 100) })}>
      <LinearGradient colors={['#FFFFFF', hsvToHex({ hue: hsv.hue, saturation: 100, value: 100 })]}
        start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={fill} />
      <LinearGradient colors={['rgba(0,0,0,0)', '#000000']} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={fill} />
    </Surface>
    <Surface label={label + ' hue'} text={`hue ${hue}°`} height={44} disabled={disabled}
      thumb={{ x: hsv.hue / 360, y: 0.5, color: hsvToHex({ hue: hsv.hue, saturation: 100, value: 100 }) }}
      pick={fx => onChange({ ...hsv, hue: fx * 360 })}
      step={key => onChange({ ...hsv, hue: (hsv.hue + (key === 'ArrowRight' || key === 'ArrowUp' ? 10 : key === 'ArrowLeft' || key === 'ArrowDown' ? -10 : 0) + 360) % 360 })}>
      <LinearGradient colors={HUE_STOPS as [string, string, ...string[]]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={fill} />
    </Surface>
  </View>;
}
