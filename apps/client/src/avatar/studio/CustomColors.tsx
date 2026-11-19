import { useEffect, useRef, useState } from 'react';
import type { ElementRef } from 'react';
import { AccessibilityInfo, findNodeHandle, Platform, Pressable, Text, View } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import type { Swatch } from '../../api/character';
import { colors, DAY, NIGHT } from '../../components/tokens';
import { BiteButton, BiteInput, isFocusVisible, layout } from '../../components/ui';
import type { LockInfo } from '../../progress/locks';
import { customAccent, hexToHsl, hslToHex, parseHex } from '../hexColor';
import { Swatches } from './StudioOptions';

const RECENTS_KEY = 'bite.avatar.recentColors';
let recentColors: string[] = [];
let loadedRecents: Promise<void> | undefined;
let pendingWrite = Promise.resolve();

function loadRecents() {
  return loadedRecents ??= (async () => {
    try {
      const raw = Platform.OS === 'web' ? globalThis.localStorage?.getItem(RECENTS_KEY)
        : await SecureStore.getItemAsync(RECENTS_KEY);
      const saved: unknown = raw ? JSON.parse(raw) : [];
      if (Array.isArray(saved)) {
        const valid = saved.map(parseHex).filter((hex): hex is string => hex !== null);
        recentColors = [...new Set([...recentColors, ...valid])].slice(0, 6);
      }
    } catch { /* Colors remain available for this session. */ }
  })();
}

function remember(color: string, accent?: string) {
  recentColors = [...new Set([color, ...(accent ? [accent] : []), ...recentColors])].slice(0, 6);
  pendingWrite = pendingWrite.then(loadRecents).then(async () => {
    const value = JSON.stringify(recentColors);
    if (Platform.OS === 'web') globalThis.localStorage?.setItem(RECENTS_KEY, value);
    else await SecureStore.setItemAsync(RECENTS_KEY, value);
  }).catch(() => { /* Saving a look never depends on device storage. */ });
}

const swatch = (hex: string): Swatch => ({ id: hex, label: hex, color: hex });
const PRESETS = [
  '#000000', DAY.ink, '#6B7280', '#B8BCC7', DAY.paper, '#FFFFFF',
  '#A42937', DAY.tomato, DAY.coral, DAY.amber, '#A97A4B', '#754632',
  DAY.forest, NIGHT.forest, DAY.mint, '#648B39', '#006AA6', '#24364B',
  '#6B2C91', '#8C83D6', '#5843CF', '#91195B', NIGHT.pink, DAY.pink,
].map(swatch);

const HUES = [
  [0, 'Red'], [60, 'Yellow'], [120, 'Green'], [180, 'Cyan'], [240, 'Blue'], [300, 'Magenta'],
] as const;
const LIGHTNESS = [0, 15, 30, 50, 70, 85, 100];

type Stop = { value: number; label: string; color: string };
function ColorStrip({ label, stops, selected, disabled, onChange }: {
  label: string; stops: Stop[]; selected: number | undefined; disabled: boolean; onChange: (v: number) => void;
}) {
  const [focus, setFocus] = useState<number | null>(null);
  return <View style={{ gap: 4 }}>
    <Text style={layout.small}>{label}</Text>
    <View style={{ flexDirection: 'row', gap: 2 }}>
      {stops.map(({ value, label: name, color }) => <Pressable key={value} accessibilityRole="button"
        accessibilityLabel={label + ', ' + name} disabled={disabled}
        accessibilityState={{ selected: selected === value, disabled }}
        {...(Platform.OS === 'web' ? { 'aria-pressed': selected === value } : {})}
        onFocus={() => setFocus(isFocusVisible() ? value : null)} onBlur={() => setFocus(null)}
        onPress={() => onChange(value)} style={{ flex: 1, minHeight: 44, justifyContent: 'center', padding: 2,
          borderWidth: 2, borderRadius: 8,
          borderColor: focus === value ? colors.link : selected === value ? colors.ink : 'transparent' }}>
        <View style={{ height: 20, backgroundColor: color, borderWidth: 1, borderColor: colors.border, borderRadius: 4 }} />
      </Pressable>)}
    </View>
  </View>;
}

type Hsl = ReturnType<typeof hexToHsl>;
const tone = (text: string, previous?: Hsl) => {
  const hex = parseHex(text);
  return { text, hex, hsl: hex ? hexToHsl(hex) : previous ?? hexToHsl('#808080') };
};

function Picker({ label, initialColor, initialAccent, hasAccent, disabled, onApply }: {
  label: string; initialColor: string; initialAccent?: string; hasAccent: boolean; disabled: boolean;
  onApply: (color: string, accent?: string) => void;
}) {
  const [base, setBase] = useState(() => tone(initialColor));
  const [accent, setAccent] = useState(() => initialAccent ? tone(initialAccent) : null);
  const [editingAccent, setEditingAccent] = useState(false);
  const [recents, setRecents] = useState(recentColors);
  useEffect(() => {
    let active = true;
    void loadRecents().then(() => { if (active) setRecents(recentColors); });
    return () => { active = false; };
  }, []);
  const automatic = customAccent(base.hex ?? initialColor);
  const current = editingAccent ? accent ?? tone(automatic) : base;
  const setCurrent = editingAccent ? setAccent : setBase;
  const { hex, hsl } = current;
  const changeHsl = (next: Hsl) => {
    const hex = hslToHex(next);
    setCurrent({ text: hex, hex, hsl: next });
  };
  const choose = (value: string) => setCurrent(tone(value, hsl));
  const apply = () => {
    if (!base.hex || (accent && !accent.hex)) return;
    remember(base.hex, accent?.hex ?? undefined);
    onApply(base.hex, accent?.hex ?? undefined);
  };
  const field = label + (editingAccent ? ' accent hex' : ' hex');
  const error = !hex ? 'Enter # followed by six hexadecimal digits.'
    : !base.hex ? 'Enter a valid base color.'
    : accent && !accent.hex ? 'Enter a valid accent color or use the automatic accent.' : null;
  return <View style={{ alignSelf: 'flex-start', width: '100%', maxWidth: 420, padding: 12, gap: 8,
    borderWidth: 1, borderColor: colors.border, borderRadius: 16, backgroundColor: colors.surface }}>
    {hasAccent && <View style={layout.row}>
      <BiteButton title="Base color" selected={!editingAccent} disabled={disabled} onPress={() => setEditingAccent(false)} />
      <BiteButton title="Accent color" selected={editingAccent} disabled={disabled} onPress={() => setEditingAccent(true)} />
    </View>}
    <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 8 }}>
      <View style={{ flex: 1, minWidth: 0 }}>
        <BiteInput label={field} value={current.text} onChangeText={choose} autoCapitalize="characters"
          autoCorrect={false} spellCheck={false} placeholder="#RRGGBB" editable={!disabled}
          style={{ fontFamily: 'monospace', fontSize: 16 }} />
      </View>
      <View accessible accessibilityRole="image" accessibilityLabel={hex ? 'Preview ' + hex : 'No valid color to preview'}
        style={{ width: 48, height: 48, borderRadius: 10, borderWidth: 2, borderColor: colors.border,
          backgroundColor: hex ?? colors.neutral }} />
    </View>
    {error && <Text accessibilityRole="alert" style={[layout.small, { color: colors.error }]}>{error}</Text>}
    {editingAccent && <BiteButton title="Use automatic accent" disabled={disabled || accent === null} onPress={() => setAccent(null)} />}
    <ColorStrip label="Hue" disabled={disabled} stops={HUES.map(([value, name]) => ({
      value, label: name, color: hslToHex({ hue: value, saturation: 85, lightness: 50 }),
    }))} selected={hsl.saturation ? (Math.round(hsl.hue / 60) % 6) * 60 : undefined}
      onChange={hue => changeHsl({ hue, saturation: hsl.saturation || 85,
        lightness: hsl.lightness > 0 && hsl.lightness < 100 ? hsl.lightness : 50 })} />
    <ColorStrip label="Lightness" disabled={disabled} stops={LIGHTNESS.map(value => ({
      value, label: value + '%', color: hslToHex({ ...hsl, lightness: value }),
    }))} selected={LIGHTNESS.reduce((a, b) => Math.abs(a - hsl.lightness) <= Math.abs(b - hsl.lightness) ? a : b)}
      onChange={lightness => changeHsl({ ...hsl, lightness })} />
    <Text style={layout.small}>Presets</Text>
    <Swatches label="Preset color" items={PRESETS} compact value={hex ?? ''} onChange={choose} disabled={disabled} />
    {!!recents.length && <>
      <Text style={layout.small}>Recent colors</Text>
      <Swatches label="Recent color" items={recents.map(swatch)} compact value={hex ?? ''} onChange={choose} disabled={disabled} />
    </>}
    <BiteButton title="Apply custom color" variant="primary" disabled={disabled || !!error} onPress={apply} />
  </View>;
}

export function ColorOptions({ label, items, value, accent, hasAccent = false, disabled, locks, onChange }: {
  label: string; items: Swatch[]; value: string; accent?: string; hasAccent?: boolean; disabled: boolean;
  locks?: Record<string, LockInfo>; onChange: (color: string, accent?: string) => void;
}) {
  const [open, setOpen] = useState(false);
  const [focused, setFocused] = useState(false);
  const control = useRef<ElementRef<typeof Pressable>>(null);
  const current = parseHex(value);
  const initial = current ?? items.find(s => s.id === value)?.color ?? items[0]?.color ?? '#808080';
  return <View style={{ gap: 8 }}>
    <Swatches label={label} items={items} value={value} disabled={disabled} locks={locks}
      onChange={color => { setOpen(false); onChange(color); }}>
      <Pressable ref={control} accessibilityRole="button" accessibilityLabel={'Custom ' + label.toLowerCase() + (current ? ', ' + current : '')}
        accessibilityState={{ expanded: open, selected: !!current, disabled }} disabled={disabled}
        onFocus={() => setFocused(isFocusVisible())} onBlur={() => setFocused(false)} onPress={() => setOpen(wasOpen => !wasOpen)}
        style={[layout.button, { flexDirection: 'row', gap: 6, borderColor: focused ? colors.link : colors.border,
          borderWidth: focused || current ? 3 : 2 }, disabled && layout.disabled]}>
        {current && <View style={{ width: 16, height: 16, borderRadius: 4, borderWidth: 1, borderColor: colors.border, backgroundColor: current }} />}
        <Text style={layout.buttonText}>Custom</Text>
      </Pressable>
    </Swatches>
    {open && <Picker label={label} initialColor={initial} initialAccent={parseHex(accent) ?? undefined}
      hasAccent={hasAccent} disabled={disabled} onApply={(color, accent) => {
        onChange(color, accent);
        setOpen(false);
        if (Platform.OS === 'web') control.current?.focus();
        else if (control.current) {
          const handle = findNodeHandle(control.current);
          if (handle) AccessibilityInfo.setAccessibilityFocus(handle);
        }
      }} />}
  </View>;
}
