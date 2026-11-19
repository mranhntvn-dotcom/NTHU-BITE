import { useEffect, useRef, useState } from 'react';
import type { ElementRef } from 'react';
import { AccessibilityInfo, findNodeHandle, Platform, Pressable, Text, View } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import type { Swatch } from '../../api/character';
import { colors, DAY, NIGHT } from '../../components/tokens';
import { BiteButton, BiteInput, isFocusVisible, layout } from '../../components/ui';
import type { LockInfo } from '../../progress/locks';
import { customAccent, hexToHsv, hsvToHex, parseHex } from '../hexColor';
import type { Hsv } from '../hexColor';
import { ColorPad } from './ColorPad';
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

const tone = (text: string, previous?: Hsv) => {
  const hex = parseHex(text);
  const parsed = hex ? hexToHsv(hex) : undefined;
  // Greys have no hue of their own, so keep the last one the user chose.
  const hsv = parsed ? previous && (!parsed.saturation || !parsed.value) ? { ...parsed, hue: previous.hue } : parsed
    : previous ?? hexToHsv('#808080');
  return { text, hex, hsv };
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
  const { hex, hsv } = current;
  const changeHsv = (next: Hsv) => {
    const hex = hsvToHex(next);
    setCurrent({ text: hex, hex, hsv: next });
  };
  const choose = (value: string) => setCurrent(tone(value, hsv));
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
    <ColorPad label={label} hsv={hsv} disabled={disabled} onChange={changeHsv} />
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
