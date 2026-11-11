import type { ViewStyle } from 'react-native';

/**
 * BITE Brutal (design system v2, docs/features/SHARED-BRUTAL-UI.md): cream paper,
 * ink outlines, hard offset shadows and saturated food colors.
 * Legacy keys (background, primary, border, ...) keep their roles so existing screens
 * pick up the new look without edits.
 */
export const palette = {
  paper: '#FFF4E0', surface: '#FFFFFF', ink: '#1B1B1B', inkSoft: '#4A4A4A',
  forest: '#1E7A55', amber: '#FFC531', tomato: '#FF6B4A', coral: '#FF8A6B',
  mint: '#8FE3C0', pink: '#FFB3C7', cream: '#FFE9C2',
} as const;

export const colors = {
  ...palette,
  background: palette.paper, text: palette.ink, secondary: palette.inkSoft,
  primary: palette.forest, border: palette.ink, neutral: palette.cream, muted: palette.inkSoft,
  link: palette.forest, accent: palette.amber, terracotta: palette.tomato,
  brandPink: palette.pink, brandPurple: palette.forest,
  error: '#AE2837', errorSurface: '#FFF0EE', notification: '#D93A2B',
};

export const typography = {
  display: 'BiteDisplay', displayBold: 'BiteDisplayBold',
  body: 'BiteSans', bodyMedium: 'BiteSansMedium', bodyBold: 'BiteSansBold',
};

/** Outline widths, radii and hard (no-blur) shadows. `boxShadow` works on iOS, Android and web. */
export const brutal = {
  outline: 2.5, thinOutline: 2,
  /** Minimum touch target (px) for any pressable control. */
  touchTarget: 48,
  radius: { card: 16, button: 14, chip: 999, dock: 20, tile: 12 },
  shadow: (offset = 4, color: string = palette.ink): ViewStyle => ({
    boxShadow: `${offset}px ${offset}px 0px 0px ${color}`,
  }),
  /** Card or control surface: outline plus hard shadow. */
  slab: (offset = 4, fill: string = palette.surface): ViewStyle => ({
    backgroundColor: fill, borderWidth: 2.5, borderColor: palette.ink,
    boxShadow: `${offset}px ${offset}px 0px 0px ${palette.ink}`,
  }),
};

/** Shared motion timings (docs/features/SHARED-BRUTAL-UI.md section 4). */
export const motion = { press: 90, enter: 240, stagger: 40, chip: 180, tab: 220 };
