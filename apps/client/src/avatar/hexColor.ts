export function parseHex(value: unknown): string | null {
  return typeof value === 'string' && value.length === 7 && /^#[0-9a-f]{6}$/i.test(value)
    ? value.toUpperCase() : null;
}

export const channel = (hex: string, i: number) => parseInt(hex.slice(i, i + 2), 16);
const rgbHex = (channels: number[]) => '#' + channels.map(value =>
  Math.round(value).toString(16).padStart(2, '0')).join('').toUpperCase();

export function customAccent(hex: string): string {
  const rgb = [channel(hex, 1), channel(hex, 3), channel(hex, 5)];
  const brightness = rgb[0] * 0.3 + rgb[1] * 0.59 + rgb[2] * 0.11;
  const target = brightness > 128 ? 0 : 255;
  return rgbHex(rgb.map(value => value * 0.75 + target * 0.25));
}

type Hsl = { hue: number; saturation: number; lightness: number };

export function hexToHsl(hex: string): Hsl {
  const [r, g, b] = [1, 3, 5].map(i => channel(hex, i) / 255);
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  const delta = max - min, lightness = (max + min) / 2;
  if (!delta) return { hue: 0, saturation: 0, lightness: lightness * 100 };
  const sector = max === r ? (g - b) / delta : max === g ? (b - r) / delta + 2 : (r - g) / delta + 4;
  return {
    hue: (sector * 60 + 360) % 360,
    saturation: delta / (1 - Math.abs(2 * lightness - 1)) * 100,
    lightness: lightness * 100,
  };
}

export function hslToHex({ hue, saturation, lightness }: Hsl): string {
  const l = lightness / 100, a = saturation / 100 * Math.min(l, 1 - l);
  return rgbHex([0, 8, 4].map(n => {
    const k = (n + hue / 30) % 12;
    return 255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)));
  }));
}
