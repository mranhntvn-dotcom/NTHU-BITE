import type { ViewStyle } from 'react-native';

/**
 * BITE Brutal (design system v2, docs/features/SHARED-BRUTAL-UI.md) with two themes
 * (docs/features/SHARED-PROGRESSION.md section 7):
 * - Day "Receipt": cream paper, ink outlines, hard ink shadows, saturated food colors.
 * - Night "Night Market": deep indigo, light outlines, lantern-colored hard shadows.
 *
 * `palette` and `colors` are mutable on purpose. `applyTheme()` rewrites them in place and the
 * ThemeProvider remounts the tree, so the 40+ files that read `colors.x` at render time switch
 * without edits. Legacy keys (background, primary, border, ...) keep their roles.
 *
 * `onAccent` is the text color for bright fills (amber, mint, pink, coral, tomato); it stays dark
 * in both themes. `shadow` is the hard-shadow color.
 */
export type ThemeName = 'day' | 'night';

type Palette = {
  paper: string; surface: string; ink: string; inkSoft: string; forest: string; amber: string;
  tomato: string; coral: string; mint: string; pink: string; cream: string; shadow: string;
  onAccent: string; lantern: string;
};

export const DAY: Palette = {
  paper: '#FFF4E0', surface: '#FFFFFF', ink: '#1B1B1B', inkSoft: '#4A4A4A',
  forest: '#1E7A55', amber: '#FFC531', tomato: '#FF6B4A', coral: '#FF8A6B',
  mint: '#8FE3C0', pink: '#FFB3C7', cream: '#FFE9C2', shadow: '#1B1B1B',
  onAccent: '#1B1B1B', lantern: '#FF6B4A',
};

export const NIGHT: Palette = {
  paper: '#17122B', surface: '#231B3D', ink: '#F5EBDD', inkSoft: '#CFC4E4',
  forest: '#3BE8D0', amber: '#FFC531', tomato: '#FF6B4A', coral: '#FF8A6B',
  mint: '#8FE3C0', pink: '#FF5FA2', cream: '#2E2450', shadow: '#FF5FA2',
  onAccent: '#17122B', lantern: '#FF5FA2',
};

const STATUS = {
  day: { error: '#AE2837', errorSurface: '#FFF0EE', notification: '#D93A2B' },
  night: { error: '#FF9AA8', errorSurface: '#3A1A2E', notification: '#FF5F5F' },
};

function derive(p: Palette, name: ThemeName) {
  return {
    ...p,
    background: p.paper, text: p.ink, secondary: p.inkSoft,
    primary: p.forest, border: p.ink, neutral: p.cream, muted: p.inkSoft,
    link: p.forest, accent: p.amber, terracotta: p.tomato,
    brandPink: p.pink, brandPurple: p.forest,
    /** Text on `primary` fills. */
    onPrimary: name === 'day' ? '#FFFFFF' : p.paper,
    ...STATUS[name],
  };
}

export const palette: Palette = { ...DAY };
export const colors = derive(DAY, 'day');

let current: ThemeName = 'day';
const listeners = new Set<(name: ThemeName) => void>();

export function currentTheme() { return current; }

/** Rewrites `palette` and `colors` in place, then notifies listeners (e.g. `layout` in ui.tsx). */
export function applyTheme(name: ThemeName) {
  if (name === current) return;
  current = name;
  const source = name === 'night' ? NIGHT : DAY;
  Object.assign(palette, source);
  Object.assign(colors, derive(source, name));
  listeners.forEach(listener => listener(name));
}

export function onThemeChange(listener: (name: ThemeName) => void) {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

export const typography = {
  display: 'BiteDisplay', displayBold: 'BiteDisplayBold',
  body: 'BiteSans', bodyMedium: 'BiteSansMedium', bodyBold: 'BiteSansBold',
  /** Receipt numbers, prices and counters. */
  mono: 'BiteMono', monoBold: 'BiteMonoBold',
};

/** Outline widths, radii and hard (no-blur) shadows. `boxShadow` works on iOS, Android and web. */
export const brutal = {
  outline: 2.5, thinOutline: 2,
  /** Minimum touch target (px) for any pressable control. */
  touchTarget: 48,
  radius: { card: 16, button: 14, chip: 999, dock: 20, tile: 12 },
  shadow: (offset = 4, color: string = palette.shadow): ViewStyle => ({
    boxShadow: `${offset}px ${offset}px 0px 0px ${color}`,
  }),
  /** Card or control surface: outline plus hard shadow. */
  slab: (offset = 4, fill: string = palette.surface): ViewStyle => ({
    backgroundColor: fill, borderWidth: 2.5, borderColor: palette.ink,
    boxShadow: `${offset}px ${offset}px 0px 0px ${palette.shadow}`,
  }),
};

/** Text color for a given fill: dark on bright fills, theme text elsewhere. */
export function inkOn(fill?: string) {
  if (!fill) return colors.text;
  const bright = [palette.amber, palette.mint, palette.pink, palette.coral, palette.tomato];
  return bright.includes(fill) ? palette.onAccent : colors.text;
}

/** Shared motion timings (docs/features/SHARED-BRUTAL-UI.md section 4). */
export const motion = { press: 90, enter: 240, stagger: 40, chip: 180, tab: 220, theme: 200 };
