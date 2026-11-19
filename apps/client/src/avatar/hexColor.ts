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

export type Hsv = { hue: number; saturation: number; value: number }; // 0-360, 0-100, 0-100

export function hexToHsv(hex: string): Hsv {
  const [r, g, b] = [1, 3, 5].map(i => channel(hex, i) / 255);
  const max = Math.max(r, g, b), delta = max - Math.min(r, g, b);
  const sector = !delta ? 0 : max === r ? (g - b) / delta : max === g ? (b - r) / delta + 2 : (r - g) / delta + 4;
  return { hue: (sector * 60 + 360) % 360, saturation: max ? delta / max * 100 : 0, value: max * 100 };
}

export function hsvToHex({ hue, saturation, value }: Hsv): string {
  const s = Math.min(100, Math.max(0, saturation)) / 100, v = Math.min(100, Math.max(0, value)) / 100;
  const h = (((hue % 360) + 360) % 360) / 60;
  return rgbHex([5, 3, 1].map(n => {
    const k = (n + h) % 6;
    return 255 * v * (1 - s * Math.max(0, Math.min(k, 4 - k, 1)));
  }));
}
