import type { AccessoryItem, Appearance, BodyType, CatalogItem, Clothing, Slot, StyleSet, WardrobeCatalog } from '../../api/character';

export type Category = 'body' | 'face' | Slot | 'accessories' | 'outfits';
export const studioCategories = (c?: WardrobeCatalog | null): { id: Category; label: string }[] => [
  { id: 'body', label: 'Body' }, { id: 'face', label: 'Face & hair' },
  ...(c?.slots ?? []), { id: 'accessories', label: 'Accessories' }, { id: 'outfits', label: 'Outfits' },
];
export const framingFor = (c: Category) => c === 'face' ? 'face' as const : c === 'bottom' || c === 'legwear' || c === 'shoes' ? 'legs' as const : 'body' as const;
export const MAX_ACCESSORIES = 4;
const pick = <T,>(list: T[]): T | undefined => list[Math.floor(Math.random() * list.length)];
const equipped = (item: CatalogItem) => ({ item: item.id, color: item.colors[0].id });
const available = (c: WardrobeCatalog, slot: Slot) => c.items.filter(i => i.slot === slot && i.colors.length);

export function styleGroups<T extends { set: StyleSet }>(items: T[], bodyType: BodyType) {
  const sets: StyleSet[] = bodyType === 'female' ? ['girl', 'boy'] : ['boy', 'girl'];
  return sets.map(set => ({ label: set === 'boy' ? 'Boy styles' : 'Girl styles', items: items.filter(i => i.set === set) }));
}

/** Compare visual defaults, excluding owner height, preview pose and revision. */
export function selectBodyType(c: WardrobeCatalog, draft: Appearance, bodyType: BodyType): Appearance {
  const target = c.body_types.find(t => t.id === bodyType);
  if (!target || bodyType === draft.body_type) return draft;
  const current = c.body_types.find(t => t.id === draft.body_type)?.default;
  const untouched = current && draft.skin === current.skin && draft.face === current.face
    && draft.hair.style === current.hair.style && draft.hair.color === current.hair.color && draft.eyes.color === current.eyes.color
    && c.body.sliders.every(s => draft.body[s.id] === current.body[s.id])
    && c.slots.every(s => draft.clothing[s.id]?.item === current.clothing[s.id]?.item && draft.clothing[s.id]?.color === current.clothing[s.id]?.color)
    && !draft.accessories.length;
  if (!untouched) return { ...draft, body_type: bodyType };
  const look = target.default;
  return { ...draft, body_type: bodyType, body: { ...draft.body, ...look.body }, skin: look.skin, face: look.face,
    hair: { ...look.hair }, eyes: { ...look.eyes }, clothing: { ...look.clothing }, accessories: [...look.accessories] };
}

function fillSeparates(c: WardrobeCatalog, clothing: Clothing): Clothing | null {
  const next = { ...clothing };
  for (const slot of ['top', 'bottom'] as const) {
    if (!next[slot]) {
      const item = available(c, slot)[0];
      if (!item) return null;
      next[slot] = equipped(item);
    }
  }
  return { ...next, dress: null };
}

/** Catalog-only selections; prerequisites are resolved before changing the draft. */
export function wear(c: WardrobeCatalog, clothing: Clothing, candidate: CatalogItem, color?: string): Clothing {
  const item = c.items.find(i => i.id === candidate.id && i.slot === candidate.slot);
  if (!item) return clothing;
  const swatch = color ?? (clothing[item.slot]?.item === item.id ? clothing[item.slot]!.color : item.colors[0]?.id);
  if (!item.colors.some(s => s.id === swatch)) return clothing;
  let next = { ...clothing, [item.slot]: { item: item.id, color: swatch! } };
  if (item.slot === 'dress') { next.top = null; next.bottom = null; next.neck = null; }
  if (item.requires && !item.requires.items.includes(next[item.requires.slot]?.item ?? '')) {
    const required = c.items.find(i => i.slot === item.requires!.slot && i.id === item.requires!.items[0] && i.colors.length);
    if (!required) return clothing;
    next[required.slot] = equipped(required);
  }
  if (item.slot === 'top' || item.slot === 'bottom' || item.requires?.slot === 'top') {
    const paired = fillSeparates(c, next);
    if (!paired) return clothing;
    next = paired;
  }
  if (next.neck) {
    const neck = c.items.find(i => i.slot === 'neck' && i.id === next.neck!.item);
    if (!neck || (neck.requires && !neck.requires.items.includes(next[neck.requires.slot]?.item ?? ''))) next.neck = null;
  }
  return next;
}

/** None cannot create a look rejected by the contract's conditional top/bottom rule. */
export function removeWear(c: WardrobeCatalog, clothing: Clothing, slot: Slot): Clothing {
  if (slot === 'shoes' || c.slots.find(s => s.id === slot)?.required !== false) return clothing;
  if ((slot === 'top' || slot === 'bottom') && !clothing.dress) return clothing;
  if (slot === 'dress' && clothing.dress) return fillSeparates(c, { ...clothing, dress: null }) ?? clothing;
  return { ...clothing, [slot]: null };
}

export function wearAccessory(worn: Appearance['accessories'], item: AccessoryItem, color?: string): Appearance['accessories'] {
  const current = worn.find(w => w.point === item.point);
  const swatch = color ?? (current?.item === item.id ? current.color : item.colors[0]?.id);
  if (!item.colors.some(s => s.id === swatch)) return worn;
  const others = worn.filter(w => w.point !== item.point);
  return others.length >= MAX_ACCESSORIES ? worn : [...others, { item: item.id, point: item.point, color: swatch! }];
}

export function randomLook(c: WardrobeCatalog, draft: Appearance): Appearance {
  const top = pick(available(c, 'top')), bottom = pick(available(c, 'bottom')), dress = pick(available(c, 'dress'));
  let clothing = { ...draft.clothing };
  const choose = (item: CatalogItem) => { clothing = wear(c, clothing, item, pick(item.colors)?.id); };
  if (dress && (!(top && bottom) || Math.random() < 0.25)) choose(dress);
  else if (top && bottom) { choose(top); choose(bottom); }
  for (const slot of ['neck', 'outer', 'legwear'] as const) {
    clothing = { ...clothing, [slot]: null };
    const item = pick(available(c, slot));
    if (item && !(slot === 'neck' && clothing.dress) && Math.random() < 0.4) choose(item);
  }
  const shoes = pick(available(c, 'shoes')); if (shoes) choose(shoes);
  return { ...draft, skin: pick(c.skins)?.id ?? draft.skin, face: pick(c.faces)?.id ?? draft.face,
    hair: { style: pick(c.hair.styles)?.id ?? draft.hair.style, color: pick(c.hair.colors)?.id ?? draft.hair.color },
    eyes: { color: pick(c.eyes.colors)?.id ?? draft.eyes.color }, clothing, accessories: [],
  };
}
