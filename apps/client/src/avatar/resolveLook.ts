/** Pure appearance → GLB look resolution (no React), shared by the renderer and unit tests. */
import { normalizeAppearance, SLOTS } from '../api/character.ts';
import type { Appearance, BodySlider, BodyType, Swatch, Tint, WardrobeCatalog } from '../api/character.ts';
import { channel, customAccent, parseHex } from './hexColor.ts';

export const SLIDERS: BodySlider[] = ['width', 'head', 'proportions'];
export type LookPose = 'Idle' | 'Wave' | 'Cheer' | 'Sit';
export type Look = {
  bodyType: BodyType; meshes: string[]; colors: Record<string, string>;
  morphs: Record<BodySlider, number>; scale: number; pose: LookPose;
  meshColors?: Record<string, Record<string, string>>;
  dressMeshes?: string[];
};

/** Materials that never come from a catalog item (docs/features/SHARED-AVATAR-V3.md). */
const FIXED_COLORS = { Underwear: '#FAFAFA', HairTie: '#8A6BC8', FaceInk: '#FFFFFF' };
const FALLBACK = { skin: '#E2B38F', hair: '#3A2A26', iris: '#5A3A2E' };

const shade = (hex: string, amount: number) => '#' + [1, 3, 5].map(i => Math.max(0, Math.min(255, Math.round(channel(hex, i) * amount))).toString(16).padStart(2, '0')).join('');
const isLight = (hex: string) => channel(hex, 1) * 0.3 + channel(hex, 3) * 0.59 + channel(hex, 5) * 0.11 > 170;
export const heightScale = (height: number) => (145 + Math.max(0, Math.min(100, height)) * 0.55) / 170;
export const heightFromCm = (cm: number) => Math.round((cm - 145) / 55 * 100);

/** Resolve one tint rule against the worn swatch. */
export function tintColor(rule: Tint, swatch: Swatch): string {
  if (rule === 'color') return swatch.color;
  if (rule === 'accent') return swatch.accent ?? shade(swatch.color, isLight(swatch.color) ? 0.86 : 1.25);
  if (rule === 'print') return isLight(swatch.color) ? '#6B2C91' : '#FFFFFF';
  return rule;
}

function resolveSwatch(value: string, palette?: Swatch[], accent?: string): Swatch | undefined {
  const color = parseHex(value);
  return color
    ? { id: color, label: color, color, accent: parseHex(accent) ?? customAccent(color) }
    : palette?.find(swatch => swatch.id === value);
}

export function visibleMeshes(look: Look, known: ReadonlySet<string>, onMissing: (mesh: string) => void): Set<string> {
  const shown = new Set<string>();
  for (const name of look.meshes) {
    if (known.has(name)) shown.add(name);
    else onMissing(name);
  }
  if (look.dressMeshes?.length && !look.dressMeshes.some(name => shown.has(name))) {
    for (const name of ['Under_top', 'Under_shorts']) if (known.has(name)) shown.add(name);
  }
  return shown;
}

/** True only for a complete v3 catalog; anything else (older server, stale state, partial) is ignored. */
export function isV3Catalog(value: unknown): value is WardrobeCatalog {
  const c = value as Partial<WardrobeCatalog> | null | undefined;
  return !!c && c.model_id === 'bite_avatar_v3' && Array.isArray(c.items) && Array.isArray(c.skins) && Array.isArray(c.faces)
    && Array.isArray(c.body_types) && !!c.hair && Array.isArray(c.hair.styles) && Array.isArray(c.hair.colors)
    && !!c.eyes && Array.isArray(c.eyes.colors) && Array.isArray(c.slots) && Array.isArray(c.poses);
}

/**
 * Turn an appearance into GLB mesh names and material colours. Layering is geometric (garment offsets
 * in the generator), so order does not matter here. Without a catalog the body type's contract default
 * is drawn with fallback colours.
 */
export function resolveLook(input: Appearance, maybeCatalog: WardrobeCatalog | null, pose?: LookPose): Look {
  const a = normalizeAppearance(input);
  const catalog = isV3Catalog(maybeCatalog) ? maybeCatalog : null;
  const morphs = Object.fromEntries(SLIDERS.map(s => [s, a.body?.[s] ?? 50])) as Record<BodySlider, number>;
  const base = { bodyType: a.body_type, morphs, scale: heightScale(a.body?.height ?? 45), pose: pose ?? a.pose };
  const colors: Record<string, string> = { ...FIXED_COLORS };
  const meshColors: NonNullable<Look['meshColors']> = {};
  let dressMeshes: string[] | undefined;
  const meshes = ['Body'];
  const faceMesh = catalog?.faces.find(f => f.id === a.face)?.mesh ?? 'Face_' + a.face;
  const hairMesh = catalog?.hair.styles.find(h => h.id === a.hair.style)?.mesh ?? 'Hair_' + a.hair.style;
  meshes.push(faceMesh, hairMesh);
  colors.Skin = catalog?.skins.find(s => s.id === a.skin)?.color ?? FALLBACK.skin;
  colors.Hair = resolveSwatch(a.hair.color, catalog?.hair.colors)?.color ?? FALLBACK.hair;
  colors.Iris = resolveSwatch(a.eyes.color, catalog?.eyes.colors)?.color ?? FALLBACK.iris;
  if (hairMesh === 'Hair_flash_knight') meshColors[hairMesh] = { HairTie: colors.Hair };
  if (hairMesh === 'Hair_vessel' || hairMesh === 'Hair_curse_king') {
    meshColors[hairMesh] = { SpecialSash: '#3D303B' };
  }
  const c = a.clothing;
  const worn = { ...c, ...(c.dress ? { top: null, bottom: null, neck: null } : {}) };
  for (const slot of SLOTS) {
    const equipped = worn[slot];
    const item = equipped && catalog?.items.find(i => i.id === equipped.item && i.slot === slot);
    if (!equipped || !item) continue;
    if (item.requires && !item.requires.items.includes(worn[item.requires.slot]?.item ?? '')) continue;
    const swatch = resolveSwatch(equipped.color, item.colors, equipped.accent) ?? item.colors[0];
    meshes.push(...item.meshes);
    if (slot === 'dress') dressMeshes = item.meshes;
    if (swatch) {
      const tints = Object.fromEntries(Object.entries(item.tint).map(([material, rule]) => [material, tintColor(rule, swatch)]));
      if (item.collection === 'special') {
        for (const mesh of item.meshes) meshColors[mesh] = tints;
      } else Object.assign(colors, tints);
    }
  }
  for (const equipped of a.accessories) {
    const item = catalog?.accessories?.items.find(i => i.id === equipped.item && i.point === equipped.point);
    const swatch = resolveSwatch(equipped.color, item?.colors);
    if (!item || !swatch) continue;
    meshes.push(item.mesh);
    meshColors[item.mesh] = Object.fromEntries(
      Object.entries(item.tint).map(([material, rule]) => [material, tintColor(rule, swatch)]));
  }
  if (!worn.top && !worn.dress) meshes.push('Under_top');
  if (!worn.bottom && !worn.dress) meshes.push('Under_shorts');
  if (!catalog) {
    // No catalog yet: show the default garments by mesh name so the figure is never undressed.
    const d = DEFAULT_MESHES[a.body_type];
    return { ...base, meshes: ['Body', faceMesh, hairMesh, ...d], colors: { ...colors, ...DEFAULT_COLORS } };
  }
  return { ...base, meshes, colors, meshColors, dressMeshes };
}

const DEFAULT_MESHES: Record<BodyType, string[]> = {
  male: ['Top_tee', 'Bottom_wide', 'Shoes_sneakers'],
  female: ['Top_shirt', 'Neck_tie', 'Bottom_pleated', 'Shoes_hightops'],
};
const DEFAULT_COLORS = { Top: '#FFFFFF', TopAccent: '#DBDBDB', Button: '#F2EFE8', Tie: '#8E2B3E', Bottom: '#2B2A33',
  Shoes: '#FFFFFF', ShoesAccent: '#DBDBDB', DetailWhite: '#FFFFFF' };
/** Shown while the catalog loads or if it is unavailable. */
export const DEFAULT_LOOK: Look = resolveLook(normalizeAppearance(null), null);

