import { useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore } from 'react';
import type { ElementRef } from 'react';
import { ScrollView, Text, View, useWindowDimensions } from 'react-native';
import type { Appearance, Outfit, OutfitSlot, Pose, Slot } from '../api/character';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { ClubTabs } from '../components/ClubControls';
import { colors, typography } from '../components/tokens';
import { BiteButton, BiteEmptyState, BiteError, BiteInput, BiteLoadingState, IconButton, layout } from '../components/ui';
import { CharacterStage } from './CharacterStage';
import { heightFromCm, useWardrobeCatalog } from './look';
import { createStudioSession } from './studio/session';
import { applyPreset, forBody, offered, framingFor, MAX_ACCESSORIES, randomLook, removeWear, selectBodyType, studioCategories, wear, wearAccessory } from './studio/catalog';
import type { Category } from './studio/catalog';
import { OptionCard as Card, OptionGrid, Swatches } from './studio/StudioOptions';
import { ColorOptions } from './studio/CustomColors';
import { StudioSheet } from './studio/StudioSheet';
import { colorLocks, lockMap, wornLocked } from '../progress/locks';
import { RarityTag } from '../progress/ProgressParts';
import { Tip } from '../tutorial/TipBubble';

function Stepper({ label, value, display, min, max, step, disabled, onChange }: {
  label: string; value: number; display?: string; min: number; max: number; step: number; disabled: boolean; onChange: (v: number) => void;
}) {
  return <View style={[layout.between, { flexWrap: 'nowrap', minHeight: 48, gap: 4 }]}>
    <Text style={[layout.subtitle, { flex: 1, color: colors.text }]}>{label}</Text>
    <IconButton title={'Decrease ' + label} name="remove-outline" disabled={disabled || value <= min} onPress={() => onChange(Math.max(min, value - step))} />
    <View style={{ width: 40, height: 8, borderRadius: 4, backgroundColor: colors.neutral, overflow: 'hidden' }}>
      <View style={{ width: `${((value - min) / (max - min)) * 100}%`, height: 8, backgroundColor: colors.primary }} />
    </View>
    <Text accessibilityLiveRegion="polite" numberOfLines={1} style={{ width: 54, textAlign: 'center', fontFamily: typography.bodyBold, fontSize: 14, color: colors.text }}>{display ?? value}</Text>
    <IconButton title={'Increase ' + label} name="add-outline" disabled={disabled || value >= max} onPress={() => onChange(Math.min(max, value + step))} />
  </View>;
}

function toOutfit(a: Appearance): Outfit {
  return { body_type: a.body_type, body: { width: a.body.width, head: a.body.head, proportions: a.body.proportions }, skin: a.skin, face: a.face, hair: a.hair, eyes: a.eyes, clothing: a.clothing, accessories: a.accessories };
}

/** Three saved looks with shareable codes; Wear loads one into the draft. */
function OutfitsPanel({ draft, onApply, session }: { draft: Appearance; onApply: (o: Outfit) => void; session: ReturnType<typeof createStudioSession> }) {
  const { api } = useAuth(); const [revision, setRevision] = useState(0);
  const outfits = useResource(useCallback((signal: AbortSignal) => api.outfits(signal), [api]), { revision, retainData: true });
  const [names, setNames] = useState<Record<number, string>>({}); const [code, setCode] = useState('');
  const { busy } = useSyncExternalStore(session.subscribe, session.getSnapshot);
  const [notice, setNotice] = useState('');
  async function run(task: (apply: (o: Outfit) => void) => Promise<unknown>, message: string, mutation = true) {
    setNotice('');
    const success = await session.runOutfit(task, mutation ? () => api.character() : undefined);
    if (mutation) setRevision(v => v + 1);
    if (success) setNotice(message);
  }
  const slots: (OutfitSlot | null)[] = outfits.data?.slots ?? [];
  return <View style={layout.section}>
    <Text style={layout.small}>Save looks to your outfit slots. Each gets a code you can share; height is never included.</Text>
    {outfits.loading && !outfits.data && <BiteLoadingState />}{outfits.error && <BiteError message={outfits.error} retry={outfits.reload} />}
    {slots.map((saved, i) => <View key={i} style={[layout.card, { padding: 14, gap: 8 }]}>
      <Text style={{ fontFamily: typography.bodyBold, color: colors.secondary, fontSize: 12 }}>OUTFIT {i + 1}</Text>
      {saved ? <>
        <Text style={layout.heading}>{saved.name}</Text>
        <Text selectable accessibilityLabel={'Outfit code ' + saved.code} style={{ fontFamily: typography.bodyBold, letterSpacing: 1, color: colors.primary }}>{saved.code}</Text>
        <View style={layout.row}>
          <BiteButton title={'Wear ' + saved.name} variant="primary" disabled={busy} onPress={() => { onApply(saved.outfit); setNotice('Outfit loaded. Save avatar to keep it.'); }} />
          <BiteButton title={'Replace outfit ' + (i + 1)} disabled={busy} onPress={() => { void run(() => api.saveOutfit(i + 1, saved.name, toOutfit(draft)), 'Outfit updated.'); }} />
          <BiteButton title={'Delete outfit ' + (i + 1)} variant="destructive" disabled={busy} onPress={() => { void run(() => api.deleteOutfit(i + 1), 'Outfit deleted.'); }} />
        </View>
      </> : <>
        <BiteInput label={'Name for outfit ' + (i + 1)} value={names[i] ?? ''} onChangeText={v => setNames(n => ({ ...n, [i]: v }))} maxLength={30} placeholder="Campus day" editable={!busy} />
        <BiteButton title={'Save current look as outfit ' + (i + 1)} disabled={busy || !(names[i] ?? '').trim()} onPress={() => { void run(() => api.saveOutfit(i + 1, names[i].trim(), toOutfit(draft)), 'Outfit saved.'); }} />
      </>}
    </View>)}
    <Text style={layout.heading}>Try a code</Text>
    <BiteInput label="Outfit code" value={code} onChangeText={v => setCode(v.toUpperCase())} autoCapitalize="characters" placeholder="BITE-…" editable={!busy} />
    <BiteButton title="Wear this code" disabled={busy || !code.trim()} onPress={() => { void run(async apply => { const { outfit } = await api.decodeOutfit(code.trim()); apply(outfit); }, 'Code loaded. Save avatar to keep it.', false); }} />
    {!!notice && <Text accessibilityLiveRegion="polite" style={[layout.small, { color: colors.primary }]}>{notice}</Text>}
  </View>;
}

type StudioProps = { value: Appearance; visible: boolean; onClose: () => void; onSaved: (a: Appearance) => void };

/** Unmount on dismissal: later parent renders cannot reset a draft during an opening. */
export function AvatarStudio(props: StudioProps) {
  return props.visible ? <OpenStudio {...props} /> : null;
}

function OpenStudio({ value, onClose, onSaved }: StudioProps) {
  const { api } = useAuth(); const catalog = useWardrobeCatalog();
  const [session] = useState(() => createStudioSession(value));
  const active = useRef(true);
  useEffect(() => { active.current = true; return () => { active.current = false; }; }, []);
  const { draft, dirty, busy, status, error, confirmDiscard } = useSyncExternalStore(session.subscribe, session.getSnapshot);
  const [category, setCategory] = useState<Category>('body');
  const { height } = useWindowDimensions();
  const [availableHeight, setAvailableHeight] = useState(height);
  const options = useRef<ElementRef<typeof ScrollView>>(null);
  const c = catalog.data;
  const [collectionRevision, setCollectionRevision] = useState(0);
  const collection = useResource(useCallback((signal: AbortSignal) => api.collection(signal), [api]), { revision: collectionRevision });
  const locks = useMemo(() => lockMap(collection.data?.items), [collection.data]);
  const [buying, setBuying] = useState<string | null>(null); const [buyError, setBuyError] = useState<string | null>(null);
  const heightCm = draft.body.height_cm ?? c?.body.height_cm.default;
  const [footerHeight, setFooterHeight] = useState(112);
  const previewHeight = Math.max(48, Math.min(260, availableHeight * 0.36, availableHeight - footerHeight - 108));
  const categories = studioCategories(c);
  const activeCategory = categories.some(t => t.id === category) ? category : 'body';
  const change = session.change;
  const setBody = (patch: Partial<Appearance['body']>) => change(d => ({ ...d, body: { ...d.body, ...patch } }));
  const apply = (outfit: Outfit) => session.applyOutfit(outfit);
  const close = () => { if (session.requestClose()) onClose(); };
  const empty = <BiteEmptyState title="No options available" message="This category has no items in the current wardrobe." />;
  const worn = [...Object.values(draft.clothing).filter((w): w is { item: string; color: string } => !!w && typeof w === 'object' && 'item' in w),
    ...draft.accessories];
  const locked = wornLocked(locks, worn);
  async function buy(key: string) {
    if (buying) return;
    setBuying(key); setBuyError(null);
    try { await api.buyItem(key); setCollectionRevision(v => v + 1); }
    catch (e) { setBuyError(e instanceof Error ? e.message : 'Could not buy this item.'); }
    finally { setBuying(null); }
  }
  async function save() {
    if (heightCm === undefined) return;
    const saved = await session.save(input => api.equipCharacter(input), heightCm, () => api.character());
    if (saved && active.current) onSaved(saved);
  }
  const slotPanel = (slot: Slot) => {
    if (!c) return null;
    const items = forBody(c.items, draft.body_type).filter(i => i.slot === slot); const current = draft.clothing[slot];
    const selected = items.find(i => i.id === current?.item);
    const shown = offered(items, current?.item);
    return <View style={layout.section}>
      {slot === 'dress' && <Text style={layout.small}>A dress replaces your top, bottom and neckwear.</Text>}
      {(slot === 'top' || slot === 'bottom') && <Text style={layout.small}>A top and bottom are required unless you wear a dress.</Text>}
      {!shown.length && empty}<OptionGrid>
        {c.slots.find(s => s.id === slot)?.required === false && <Card label="None" selected={!current}
          disabled={busy || ((slot === 'top' || slot === 'bottom') && !draft.clothing.dress)}
          onPress={() => change(d => ({ ...d, clothing: removeWear(c, d.clothing, slot, d.body_type) }))} />}
        {shown.map(item => <Card key={item.id} label={item.label} icon={item.icon} fallbackIcon={item.fallback_icon} disabled={busy || !item.colors.length}
          selected={current?.item === item.id} onPress={() => change(d => ({ ...d, clothing: wear(c, d.clothing, item, undefined, d.body_type) }))} />)}
      </OptionGrid>
      {selected && current && selected.colors.length > 0 && <View style={{ gap: 6 }}>
        <Text style={layout.heading}>{selected.label} color</Text>
        <ColorOptions key={selected.id} label={selected.label + ' color'} items={selected.colors} value={current.color}
          accent={current.accent} hasAccent={Object.values(selected.tint).includes('accent')} disabled={busy} locks={colorLocks(locks, selected.id)}
          onChange={(color, accent) => change(d => ({ ...d, clothing: wear(c, d.clothing, selected, color, d.body_type, accent) }))} />
      </View>}
      {selected && !!selected.description && <Text style={layout.small}>{selected.description}</Text>}
    </View>;
  };

  return <StudioSheet confirmDiscard={confirmDiscard} busy={busy} onClose={close} onKeep={session.keepEditing} onDiscard={onClose}>
    <View style={{ flex: 1, minHeight: 0 }} onLayout={event => { if (event.nativeEvent.layout.height > 0) setAvailableHeight(event.nativeEvent.layout.height); }}>
      <View testID="avatar-studio-preview" style={{ marginHorizontal: 12, borderRadius: 20, backgroundColor: colors.neutral, overflow: 'hidden', flexShrink: 0 }}>
        <CharacterStage appearance={heightCm === undefined ? draft : { ...draft, body: { ...draft.body, height: heightFromCm(heightCm) } }}
          height={previewHeight} framing={framingFor(activeCategory)} animate={!confirmDiscard} />
        <View style={{ position: 'absolute', right: 8, top: 8 }}>
          <IconButton title="Random look" name="shuffle-outline" disabled={busy || !c} onPress={() => { if (c) change(d => randomLook(c, d)); }} />
        </View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} accessibilityLabel="Preview poses" style={{ position: 'absolute', left: 0, right: 56, bottom: 0, flexGrow: 0 }}
          contentContainerStyle={{ paddingHorizontal: 8, paddingBottom: 8, gap: 6 }}>
          {c?.poses.map((p: Pose) => <BiteButton key={p} title={p} selected={draft.pose === p} disabled={busy} onPress={() => change(d => ({ ...d, pose: p }))} />)}
        </ScrollView>
      </View>
      <Tip id="tip-studio" inSheet><ClubTabs<Category> items={categories} value={activeCategory} onChange={next => {
        if (session.getSnapshot().busy) return;
        setCategory(next); options.current?.scrollTo({ y: 0, animated: false });
      }} /></Tip>
      <ScrollView ref={options} testID="avatar-studio-options" keyboardShouldPersistTaps="handled" keyboardDismissMode="on-drag"
        style={{ flex: 1, minHeight: 0 }} contentContainerStyle={{ padding: 12, gap: 12 }}>
        {catalog.loading && !c && <BiteLoadingState />}
        {catalog.error && <BiteError message={catalog.error} retry={catalog.reload} />}
        {c && <>
          {activeCategory === 'body' && <View style={layout.section}>
            {!c.body_types.length ? empty : <OptionGrid>{c.body_types.map(t => <Card key={t.id} label={t.label} selected={draft.body_type === t.id} disabled={busy}
              onPress={() => change(d => selectBodyType(c, d, t.id))} />)}</OptionGrid>}
            <Text style={layout.small}>Switching bodies updates the defaults and keeps compatible custom choices.</Text>
            <Stepper label="Height" value={heightCm!} display={heightCm + ' cm'} min={c.body.height_cm.min} max={c.body.height_cm.max} step={1} disabled={busy}
              onChange={v => setBody({ height_cm: v, height: heightFromCm(v) })} />
            {c.body.sliders.map(s => <Stepper key={s.id} label={s.label} value={draft.body[s.id]} min={0} max={100} step={10} disabled={busy} onChange={v => setBody({ [s.id]: v })} />)}
            <Text style={layout.small}>Only you see your height in centimeters.</Text>
            <BiteButton title="Reset body" disabled={busy} onPress={() => setBody({ ...Object.fromEntries(c.body.sliders.map(s => [s.id, s.default])),
              height_cm: c.body.height_cm.default, height: heightFromCm(c.body.height_cm.default) })} />
          </View>}
          {activeCategory === 'face' && <View style={layout.section}>
            <Text style={layout.heading}>Face</Text>
            {!c.faces.length ? empty : <OptionGrid>{offered(forBody(c.faces, draft.body_type), draft.face).map(f =>
              <Card key={f.id} label={f.label} icon={f.icon} fallbackIcon={f.fallback_icon} selected={draft.face === f.id} disabled={busy}
                onPress={() => change(d => ({ ...d, face: f.id }))} />)}</OptionGrid>}
            <Text style={layout.heading}>Hair</Text>
            {!c.hair.styles.length ? empty : <OptionGrid>{offered(forBody(c.hair.styles, draft.body_type), draft.hair.style).map(s =>
              <Card key={s.id} label={s.label} icon={s.icon} fallbackIcon={s.fallback_icon} disabled={busy}
                selected={draft.hair.style === s.id} onPress={() => change(d => ({ ...d, hair: { ...d.hair, style: s.id } }))} />)}</OptionGrid>}
            <Text style={layout.heading}>Eye color</Text>
            {!c.eyes.colors.length ? empty : <ColorOptions label="Eye color" items={c.eyes.colors} value={draft.eyes.color} disabled={busy}
              onChange={color => change(d => ({ ...d, eyes: { color } }))} />}
            <Text style={layout.heading}>Hair color</Text>
            {!c.hair.colors.length ? empty : <ColorOptions label="Hair color" items={c.hair.colors} value={draft.hair.color} disabled={busy}
              onChange={color => change(d => ({ ...d, hair: { ...d.hair, color } }))} />}
            <Text style={layout.heading}>Skin tone</Text>
            {!c.skins.length ? empty : <Swatches label="Skin tone" items={c.skins} value={draft.skin} disabled={busy} onChange={skin => change(d => ({ ...d, skin }))} />}
          </View>}
          {c.slots.some(s => s.id === activeCategory) && slotPanel(activeCategory as Slot)}
          {activeCategory === 'accessories' && (!c.accessories?.items?.length ? <BiteEmptyState title="Accessories" message="Accessories are coming soon." /> : <View style={layout.section}>
            <Text style={layout.small}>Tap a worn item to take it off. {draft.accessories.length}/{MAX_ACCESSORIES} accessories worn.</Text>
            {c.accessories.points.map(point => {
              const all = c.accessories.items.filter(i => i.point === point);
              const worn = draft.accessories.find(w => w.point === point); const selected = all.find(i => i.id === worn?.item);
              const items = offered(all, worn?.item); if (!items.length) return null;
              const full = !worn && draft.accessories.length >= MAX_ACCESSORIES;
              return <View key={point} style={{ gap: 8 }}>
                <Text style={layout.heading}>{point.charAt(0).toUpperCase() + point.slice(1)}</Text>
                <OptionGrid>{items.map(item => <Card key={item.id} label={item.label} icon={item.icon} fallbackIcon={item.fallback_icon} disabled={busy || full || !item.colors.length}
                  selected={worn?.item === item.id}
                  onPress={() => change(d => ({ ...d, accessories: d.accessories.some(w => w.item === item.id)
                    ? d.accessories.filter(w => w.point !== point) : wearAccessory(d.accessories, item) }))} />)}</OptionGrid>
                {full && <Text style={layout.small}>Take an accessory off to use this spot.</Text>}
                {selected && worn && <ColorOptions key={selected.id} label={selected.label + ' color'} items={selected.colors} value={worn.color} disabled={busy} locks={colorLocks(locks, selected.id)}
                  onChange={color => change(d => ({ ...d, accessories: wearAccessory(d.accessories, selected, color) }))} />}
              </View>;
            })}
          </View>)}
          {activeCategory === 'outfits' && <>
            {!!c.presets?.length && <View style={layout.section}>
              <Text style={layout.heading}>Special</Text>
              <View style={layout.row}>{forBody(c.presets, draft.body_type).map(preset =>
                <BiteButton key={preset.id} title={preset.label} disabled={busy}
                  onPress={() => change(d => applyPreset(d, preset))} />)}</View>
            </View>}
            <OutfitsPanel draft={draft} onApply={apply} session={session} />
          </>}
        </>}
      </ScrollView>
      <View testID="avatar-studio-actions" onLayout={event => setFooterHeight(event.nativeEvent.layout.height)} accessibilityState={{ busy }} style={{ padding: 12, gap: 8, borderTopWidth: 1, borderColor: colors.border, backgroundColor: colors.surface }}>
        {locked.length > 0 && <View testID="studio-locked" style={{ gap: 6, padding: 10, borderRadius: 12, borderWidth: 2, borderStyle: 'dashed', borderColor: colors.ink }}>
          <Text style={{ fontFamily: typography.bodyBold, color: colors.text, fontSize: 13 }}>Trying on {locked.length === 1 ? 'a locked item' : `${locked.length} locked items`}. Unlock to save this look.</Text>
          {locked.map(lock => <View key={lock.key} style={{ flexDirection: 'row', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
            <RarityTag rarity={lock.rarity} />
            <Text style={{ flex: 1, minWidth: 140, fontFamily: typography.mono, color: colors.secondary, fontSize: 12 }}>
              {lock.label}: {lock.text}{lock.target != null && lock.progress != null ? ` (${lock.progress}/${lock.target})` : ''}</Text>
            {lock.price != null && <BiteButton title={buying === lock.key ? 'Buying…' : `Buy · ${lock.price} coins`} disabled={!!buying}
              onPress={() => { void buy(lock.key); }} />}
          </View>)}
          {buyError && <Text accessibilityRole="alert" style={[layout.small, { color: colors.error }]}>{buyError}</Text>}
        </View>}
        <Text accessibilityRole={error ? 'alert' : undefined} accessibilityLiveRegion="polite" numberOfLines={3}
          style={[layout.small, { color: error ? colors.error : colors.primary }]}>
          {error || (status === 'saving' ? 'Saving your avatar…' : status === 'outfit' ? 'Updating outfit…' : status === 'saved' ? 'Avatar saved.' : dirty ? 'Unsaved changes' : 'Your look is up to date.')}
        </Text>
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <View style={{ flex: 1.4 }}><BiteButton title={status === 'saving' ? 'Saving…' : 'Save avatar'} variant="primary" disabled={busy || !dirty || !c || locked.length > 0} onPress={() => { void save(); }} /></View>
          <View style={{ flex: 1 }}><BiteButton title="Cancel" disabled={busy} onPress={close} /></View>
          <View style={{ flex: 1 }}><BiteButton title="Undo" disabled={busy || !dirty} onPress={session.undo} /></View>
        </View>
      </View>
    </View>
  </StudioSheet>;
}
