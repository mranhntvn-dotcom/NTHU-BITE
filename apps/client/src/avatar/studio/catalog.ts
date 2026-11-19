import type { AccessoryItem, Appearance, BodyType, CatalogItem, Clothing, Slot, SpecialOutfit, StyleSet, WardrobeCatalog } from '../../api/character';
import { parseHex } from '../hexColor.ts';

export type Category = 'body' | 'face' | Slot | 'accessories' | 'outfits';
export const studioCategories = (c?: WardrobeCatalog | null): { id: Category; label: string }[] => [
  { id: 'body', label: 'Body' }, { id: 'face', label: 'Face & hair' },
  ...(c?.slots ?? []), { id: 'accessories', label: 'Accessories' }, { id: 'outfits', label: 'Outfits' },
];
export const framingFor = (c: Category) => c === 'face' ? 'face' as const : c === 'bottom' || c === 'legwear' || c === 'shoes' ? 'legs' as const : 'body' as const;
export const MAX_ACCESSORIES = 4;
const pick = <T,>(list: T[]): T | undefined => list[Math.floor(Math.random() * list.length)];
const equipped = (item: CatalogItem) => ({ item: item.id, color: item.colors[0].id });
const fitsBody = (item: { set?: StyleSet }, bodyType: BodyType) =>
  !item.set || item.set === 'both' || item.set === (bodyType === 'female' ? 'girl' : 'boy');
export const forBody = <T extends { set?: StyleSet },>(items: T[], bodyType: BodyType) =>
  items.filter(item => fitsBody(item, bodyType));
/** Hide retired entries from pickers, but keep the one currently worn so it can be switched away from. */
export const offered = <T extends { id: string; retired?: boolean },>(items: T[], selectedId?: string) =>
  items.filter(item => !item.retired || item.id === selectedId);
const available = (c: WardrobeCatalog, slot: Slot, bodyType: BodyType) =>
  forBody(c.items, bodyType).filter(i => i.slot === slot && i.colors.length && !i.retired);

export function applyPreset(draft: Appearance, preset: SpecialOutfit): Appearance {
  if (!fitsBody(preset, draft.body_type)) return draft;
  const { skin = draft.skin, face = draft.face, eyes = draft.eyes, hair, clothing, accessories } = preset;
  return { ...draft, skin, face, eyes, hair, clothing, accessories };
}

/** Carry compatible custom choices across bodies and update each untouched default. */
export function selectBodyType(c: WardrobeCatalog, draft: Appearance, bodyType: BodyType): Appearance {
  const current = c.body_types.find(t => t.id === draft.body_type)?.default;
  const target = c.body_types.find(t => t.id === bodyType)?.default;
  if (!current || !target || bodyType === draft.body_type) return draft;
  const swap = <T,>(value: T, before: T, after: T) => value === before ? after : value;
  const hair = c.hair.styles.find(style => style.id === draft.hair.style);
  const face = c.faces.find(style => style.id === draft.face);
  const body = { ...draft.body };
  for (const { id } of c.body.sliders) body[id] = swap(body[id], current.body[id], target.body[id]);
  const clothing = { ...draft.clothing };
  for (const { id } of c.slots) {
    const worn = clothing[id], before = current.clothing[id];
    const item = c.items.find(i => i.id === worn?.item);
    const untouched = worn?.item === before?.item && worn?.color === before?.color;
    if (untouched || (item && !fitsBody(item, bodyType))) {
      Object.assign(clothing, { [id]: target.clothing[id] });
    }
  }
  if (clothing.dress) Object.assign(clothing, { top: null, bottom: null, neck: null });
  else {
    clothing.top ??= target.clothing.top;
    clothing.bottom ??= target.clothing.bottom;
    clearInvalidNeck(c, clothing);
  }
  return {
    ...draft, body_type: bodyType, body, clothing,
    skin: swap(draft.skin, current.skin, target.skin),
    face: face?.collection === 'special' && !fitsBody(face, bodyType) ? target.face
      : swap(draft.face, current.face, target.face),
    hair: {
      style: hair?.collection === 'special' && !fitsBody(hair, bodyType) ? target.hair.style
        : swap(draft.hair.style, current.hair.style, target.hair.style),
      color: swap(draft.hair.color, current.hair.color, target.hair.color),
    },
    eyes: { color: swap(draft.eyes.color, current.eyes.color, target.eyes.color) },
  };
}

function fillSeparates(c: WardrobeCatalog, clothing: Clothing, bodyType: BodyType): Clothing | null {
  const next = { ...clothing };
  for (const slot of ['top', 'bottom'] as const) {
    if (!next[slot]) {
      const item = available(c, slot, bodyType)[0];
      if (!item) return null;
      next[slot] = equipped(item);
    }
  }
  return { ...next, dress: null };
}

function clearInvalidNeck(c: WardrobeCatalog, clothing: Clothing) {
  if (!clothing.neck) return;
  const neck = c.items.find(i => i.slot === 'neck' && i.id === clothing.neck?.item);
  if (!neck || (neck.requires && !neck.requires.items.includes(clothing[neck.requires.slot]?.item ?? ''))) {
    clothing.neck = null;
  }
}

/** Resolve prerequisites before changing the draft. */
export function wear(c: WardrobeCatalog, clothing: Clothing, candidate: CatalogItem, color?: string, bodyType: BodyType = 'male', accent?: string): Clothing {
  const item = available(c, candidate.slot, bodyType).find(i => i.id === candidate.id);
  if (!item) return clothing;
  const current = clothing[item.slot];
  const sameItem = current?.item === item.id;
  const value = color ?? (sameItem ? current.color : item.colors[0]?.id);
  const hex = parseHex(value);
  const swatch = hex ?? item.colors.find(s => s.id === value)?.id;
  if (!swatch) return clothing;
  const customAccent = hex && parseHex(color === undefined && sameItem ? current.accent : accent);
  let next = { ...clothing, [item.slot]: { item: item.id, color: swatch,
    ...(customAccent && Object.values(item.tint).includes('accent') ? { accent: customAccent } : {}) } };
  if (item.slot === 'dress') { next.top = null; next.bottom = null; next.neck = null; }
  if (item.requires && !item.requires.items.includes(next[item.requires.slot]?.item ?? '')) {
    const required = available(c, item.requires.slot, bodyType).find(i => i.id === item.requires!.items[0]);
    if (!required) return clothing;
    next[required.slot] = equipped(required);
  }
  if (item.slot === 'top' || item.slot === 'bottom' || item.requires?.slot === 'top') {
    const paired = fillSeparates(c, next, bodyType);
    if (!paired) return clothing;
    next = paired;
  }
  clearInvalidNeck(c, next);
  return next;
}

/** None cannot create a look rejected by the contract's conditional top/bottom rule. */
export function removeWear(c: WardrobeCatalog, clothing: Clothing, slot: Slot, bodyType: BodyType = 'male'): Clothing {
  if (slot === 'shoes' || c.slots.find(s => s.id === slot)?.required !== false) return clothing;
  if ((slot === 'top' || slot === 'bottom') && !clothing.dress) return clothing;
  if (slot === 'dress' && clothing.dress) return fillSeparates(c, clothing, bodyType) ?? clothing;
  return { ...clothing, [slot]: null };
}

export function wearAccessory(worn: Appearance['accessories'], item: AccessoryItem, color?: string): Appearance['accessories'] {
  const current = worn.find(w => w.point === item.point);
  const value = color ?? (current?.item === item.id ? current.color : item.colors[0]?.id);
  const swatch = parseHex(value) ?? item.colors.find(s => s.id === value)?.id;
  if (!swatch) return worn;
  const others = worn.filter(w => w.point !== item.point);
  return others.length >= MAX_ACCESSORIES ? worn : [...others, { item: item.id, point: item.point, color: swatch }];
}

export function randomLook(c: WardrobeCatalog, draft: Appearance): Appearance {
  const bodyType = draft.body_type;
  const option = (slot: Slot) => pick(available(c, slot, bodyType));
  const top = option('top'), bottom = option('bottom'), dress = option('dress');
  let clothing = { ...draft.clothing };
  const choose = (item: CatalogItem) => { clothing = wear(c, clothing, item, pick(item.colors)?.id, bodyType); };
  if (dress && (!(top && bottom) || Math.random() < 0.25)) choose(dress);
  else if (top && bottom) { choose(top); choose(bottom); }
  for (const slot of ['neck', 'outer', 'legwear'] as const) {
    clothing = { ...clothing, [slot]: null };
    const item = option(slot);
    if (item && !(slot === 'neck' && clothing.dress) && Math.random() < 0.4) choose(item);
  }
  const shoes = option('shoes'); if (shoes) choose(shoes);
  return { ...draft, skin: pick(c.skins)?.id ?? draft.skin, face: pick(offered(forBody(c.faces, bodyType)))?.id ?? draft.face,
    hair: { style: pick(offered(forBody(c.hair.styles, bodyType)))?.id ?? draft.hair.style, color: pick(c.hair.colors)?.id ?? draft.hair.color },
    eyes: { color: pick(c.eyes.colors)?.id ?? draft.eyes.color }, clothing, accessories: [],
  };
}
