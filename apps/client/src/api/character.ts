/** Appearance v3 contract: docs/features/SHARED-AVATAR-V3.md. Python owns validation. */
export type Pose = 'Idle' | 'Wave' | 'Cheer';
/** Picks the GLB: male → bite-avatar-boy.glb, female → bite-avatar-girl.glb. */
export type BodyType = 'male' | 'female';
export type Slot = 'top' | 'neck' | 'outer' | 'bottom' | 'dress' | 'legwear' | 'shoes';
export const SLOTS: Slot[] = ['top', 'neck', 'outer', 'bottom', 'dress', 'legwear', 'shoes'];
export type BodySlider = 'width' | 'head' | 'proportions';
export type Body = Record<BodySlider, number> & { height_cm: number | null; height: number };
export type Equipped = { item: string; color: string };
export type Garment = Equipped & { accent?: string };
export type EquippedAccessory = Equipped & { point: AccessoryPoint };
/** The face picks lashes and shape; only the eye colour is separate (tints material Iris). */
export type Eyes = { color: string };
export type Clothing = { top: Garment | null; neck: Garment | null; outer: Garment | null; bottom: Garment | null;
  dress: Garment | null; legwear: Garment | null; shoes: Garment };
export type Appearance = {
  model_id: 'bite_avatar_v3';
  body_type: BodyType;
  body: Body;
  skin: string;
  face: string;
  hair: { style: string; color: string };
  eyes: Eyes;
  clothing: Clothing;
  accessories: EquippedAccessory[];
  pose: Pose;
  revision: number;
};
/** Other viewers never receive the exact height in centimeters. */
export type PublicAppearance = Appearance;
/** A saved look: no revision, pose or height. */
export type Outfit = Omit<Appearance, 'model_id' | 'revision' | 'pose' | 'body'> & { body: Record<BodySlider, number> };
export type OutfitSlot = { slot: 1 | 2 | 3; name: string; code: string; outfit: Outfit; updated_at: number };
export type Swatch = { id: string; label: string; color: string; accent?: string };
export type AccessoryPoint = 'head' | 'face' | 'neck' | 'back' | 'waist' | 'hand' | 'tail';
type Rarity = 'Common' | 'Rare' | 'Epic' | 'Legendary' | 'Seasonal';
type CatalogIcon = { icon: string; fallback_icon?: string; retired?: boolean };
export type AccessoryItem = CatalogIcon & { id: string; point: AccessoryPoint; label: string; collection: 'special';
  rarity: Rarity; mesh: string; tint: Record<string, Tint>; colors: Swatch[]; description: string };
/** How a worn item colours its materials: swatch colour, swatch accent, contrast print, or a fixed hex. */
export type Tint = 'color' | 'accent' | 'print' | `#${string}`;
export type CatalogItem = CatalogIcon & {
  id: string; slot: Slot; label: string; collection: 'basic' | 'nthu' | 'special'; set: StyleSet; rarity: Rarity;
  meshes: string[]; tint: Record<string, Tint>; colors: Swatch[]; description: string;
  requires: { slot: Slot; items: string[] } | null;
};
export type StyleSet = 'boy' | 'girl' | 'both';
export type FaceOption = CatalogIcon & { id: string; label: string; mesh: string; set: Exclude<StyleSet, 'both'>; collection?: 'special'; rarity?: Rarity };
export type HairStyle = CatalogIcon & { id: string; label: string; mesh: string; set: StyleSet; collection?: 'special'; rarity?: Rarity };
export type SpecialOutfit = Pick<Appearance, 'hair' | 'clothing' | 'accessories'> & Partial<Pick<Appearance, 'skin' | 'face' | 'eyes'>> & {
  id: string; label: string; set: StyleSet; collection: 'special'; rarity: Rarity;
};
export type WardrobeCatalog = {
  model_id: 'bite_avatar_v3'; version: number;
  body_types: { id: BodyType; label: string; asset: 'boy' | 'girl'; default: Outfit }[];
  body: { height_cm: { min: number; max: number; default: number }; sliders: { id: BodySlider; label: string; default: number }[] };
  skins: Swatch[];
  faces: FaceOption[];
  eyes: { colors: Swatch[] };
  hair: { styles: HairStyle[]; colors: Swatch[] };
  slots: { id: Slot; label: string; required: boolean }[];
  items: CatalogItem[];
  accessories: { points: AccessoryPoint[]; items: AccessoryItem[] };
  presets: SpecialOutfit[];
  poses: Pose[];
};
export type AppearanceInput = Omit<Appearance, 'model_id' | 'body'> & { body: Record<BodySlider, number> & { height_cm: number } };
const eq = (item: string, color: string): Equipped => ({ item, color });
/** Contract defaults per body type (docs/features/SHARED-AVATAR-V3.md, "Defaults"). */
export const DEFAULT_OUTFIT: Record<BodyType, Omit<Outfit, 'body_type' | 'body'>> = {
  male: { skin: 'tone_3', face: 'bright', hair: { style: 'short', color: 'black' }, eyes: { color: 'brown' },
    clothing: { top: eq('tee', 'white'), neck: null, outer: null, bottom: eq('wide_pants', 'black'), dress: null, legwear: null, shoes: eq('sneakers', 'white') },
    accessories: [] },
  female: { skin: 'tone_2', face: 'sweet', hair: { style: 'bob', color: 'brown' }, eyes: { color: 'brown' },
    clothing: { top: eq('shirt', 'white'), neck: eq('tie', 'wine'), outer: null, bottom: eq('pleated_skirt', 'grey'), dress: null, legwear: null, shoes: eq('high_tops', 'white') },
    accessories: [] },
};
/**
 * Accept any stored or in-memory shape and return a valid v3 appearance. Python converts v1/v2
 * rows on read, but stale client state (e.g. after a hot reload) or an older server may still hand
 * us an old object: keep its body type, sliders and height, and use that body type's default look.
 */
export function normalizeAppearance(raw: unknown): Appearance {
  const a = (raw && typeof raw === 'object' ? raw : {}) as Partial<Appearance> & { body?: Partial<Body> };
  const v3 = a.model_id === 'bite_avatar_v3' && !!a.clothing && !!a.hair && !!a.body && !!a.eyes;
  const bodyType: BodyType = a.body_type === 'female' ? 'female' : 'male';
  const body: Partial<Body> = a.body ?? {};
  const num = (v: unknown, fallback: number) => typeof v === 'number' ? v : fallback;
  const base = DEFAULT_OUTFIT[bodyType];
  const c = v3 ? a.clothing! : base.clothing;
  return {
    model_id: 'bite_avatar_v3',
    body_type: bodyType,
    body: { height_cm: typeof body.height_cm === 'number' ? body.height_cm : null, height: num(body.height, 45),
      width: num(body.width, 50), head: num(body.head, 50), proportions: num(body.proportions, 50) },
    skin: typeof a.skin === 'string' && a.skin ? a.skin : base.skin,
    face: v3 && a.face ? a.face : base.face,
    hair: v3 ? a.hair! : { style: base.hair.style, color: typeof a.hair?.color === 'string' ? a.hair.color : base.hair.color },
    eyes: v3 ? { color: a.eyes!.color } : base.eyes,
    clothing: { top: c.top ?? null, neck: c.neck ?? null, outer: c.outer ?? null, bottom: c.bottom ?? null,
      dress: c.dress ?? null, legwear: c.legwear ?? null, shoes: c.shoes ?? base.clothing.shoes },
    accessories: v3 && Array.isArray(a.accessories) ? a.accessories : [],
    pose: a.pose === 'Wave' || a.pose === 'Cheer' ? a.pose : 'Idle',
    revision: num(a.revision, 0),
  };
}
type Request = <T>(path: string, init?: RequestInit) => Promise<T>;
export function createCharacterApi(request: Request) {
  return {
    wardrobe: (signal?: AbortSignal) => request<WardrobeCatalog>('/club/wardrobe', { signal }),
    character: (signal?: AbortSignal) => request<Appearance>('/club/avatar', { signal }).then(normalizeAppearance),
    personCharacter: (id: string, signal?: AbortSignal) => request<PublicAppearance>('/club/avatars/' + encodeURIComponent(id), { signal }).then(normalizeAppearance),
    equipCharacter: (data: AppearanceInput) => request<Appearance>('/club/avatar', { method: 'PUT', body: JSON.stringify(data) }).then(normalizeAppearance),
    outfits: (signal?: AbortSignal) => request<{ slots: (OutfitSlot | null)[] }>('/club/outfits', { signal }),
    saveOutfit: (slot: number, name: string, outfit: Outfit) => request<OutfitSlot>('/club/outfits/' + slot, { method: 'PUT', body: JSON.stringify({ name, outfit }) }),
    deleteOutfit: (slot: number) => request<null>('/club/outfits/' + slot, { method: 'DELETE' }),
    decodeOutfit: (code: string) => request<{ outfit: Outfit }>('/club/outfits/decode', { method: 'POST', body: JSON.stringify({ code }) }),
  };
}
