import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { PropsWithChildren } from 'react';
import { AccessibilityInfo, Platform, Pressable, Text, View } from 'react-native';
import Animated, { useAnimatedStyle, useReducedMotion, useSharedValue, withRepeat, withTiming } from 'react-native-reanimated';
import type { ViewInstance, ViewStyle } from 'react-native';
import { usePathname } from 'expo-router';
import * as SecureStore from 'expo-secure-store';
import { useAuth } from '../auth/AuthProvider';
import { BiteButton, BiteSheet, layout } from '../components/ui';
import { Bibi } from '../components/Bibi';
import { brutal, colors, palette, typography } from '../components/tokens';
import { SheetGuide, TutorialContext, useTutorial } from './context';
import type { TutorialContextValue } from './context';
import {
  STEPS, TOUR_STOPS, activeTarget, advance, cardBody, parseProgress, placeCard, serializeProgress, stopPosition, storageKey, tabFromPath, visibleHole,
} from './steps.ts';
import type { Progress, Rect, StepId, TutorialStep } from './steps.ts';
import { markSeen, nextTip, parseSeen, resetSeen, serializeSeen, tipsKey } from './tips.ts';
import type { TipId, TipRequest } from './tips.ts';

export { TutorialTarget, useTutorial } from './context';

async function readProgress(key: string): Promise<Progress> {
  try {
    return parseProgress(Platform.OS === 'web' ? globalThis.localStorage?.getItem(key) : await SecureStore.getItemAsync(key));
  } catch { return null; }
}

async function writeProgress(key: string, progress: Exclude<Progress, null>) {
  try {
    if (Platform.OS === 'web') globalThis.localStorage?.setItem(key, serializeProgress(progress));
    else await SecureStore.setItemAsync(key, serializeProgress(progress));
  } catch { /* the tutorial still runs for this session */ }
}

async function readSeen(key: string): Promise<TipId[]> {
  try {
    return parseSeen(Platform.OS === 'web' ? globalThis.localStorage?.getItem(key) : await SecureStore.getItemAsync(key));
  } catch { return []; }
}

async function writeSeen(key: string, seen: TipId[]) {
  try {
    if (Platform.OS === 'web') globalThis.localStorage?.setItem(key, serializeSeen(seen));
    else await SecureStore.setItemAsync(key, serializeSeen(seen));
  } catch { /* the tip may show again next session */ }
}

/** Mount above NotificationProvider and ThemeProvider: both remount their children, which would drop begin(). */
export function TutorialProvider({ children }: PropsWithChildren) {
  const { state } = useAuth();
  const userId = state.user?.id ?? null;
  const [stored, setStored] = useState<{ owner: string; value: Progress } | null>(null);
  const progress = stored?.owner === userId ? stored.value : null; // owner-tagged: never shows another user's value, and no reset effect for Fast Refresh to trip on
  const [rect, setRectState] = useState<{ id: string; rect: Rect } | null>(null);
  const [sheets, setSheets] = useState(0);
  const started = useRef<string | null>(null);
  const tab = tabFromPath(usePathname());
  const sheetOpen = sheets > 0;
  const target = activeTarget(progress, tab, sheetOpen);
  const [seenStore, setSeenStore] = useState<{ owner: string; ids: TipId[] } | null>(null);
  const [requested, setRequested] = useState<TipRequest[]>([]);
  // Until this account's seen list is read, no tip: it could already be dismissed.
  const tip = userId && seenStore?.owner === userId ? nextTip(progress, seenStore.ids, requested, sheetOpen) : null;

  useEffect(() => {
    if (!userId) return;
    let alive = true;
    void readSeen(tipsKey(userId)).then(ids => { if (alive) setSeenStore({ owner: userId, ids }); });
    return () => { alive = false; };
  }, [userId]);
  const requestTip = useCallback((id: TipId, inSheet?: boolean) => {
    const request: TipRequest = { id, inSheet };
    setRequested(list => [...list, request]);
    return () => setRequested(list => list.filter(r => r !== request));
  }, []);
  const dismissTip = useCallback((id: TipId) => {
    if (!userId) return;
    const ids = markSeen(seenStore?.ids ?? [], id);
    setSeenStore({ owner: userId, ids });
    void writeSeen(tipsKey(userId), ids);
  }, [userId, seenStore]);

  useEffect(() => {
    if (!userId) return;
    let alive = true;
    // Always re-read: Fast Refresh re-runs this effect with the same userId, and `started` may still be set.
    // A just-created account was already started by begin(); do not let a slow read overwrite it.
    void readProgress(storageKey(userId)).then(saved => {
      if (!alive) return;
      if (started.current === userId) { started.current = null; return; }
      setStored({ owner: userId, value: saved });
    });
    return () => { alive = false; };
  }, [userId]);

  const save = useCallback((next: Progress) => {
    if (userId) setStored({ owner: userId, value: next });
    if (userId && next !== null) void writeProgress(storageKey(userId), next);
  }, [userId]);

  const replay = useCallback(() => {
    save(0);
    if (!userId) return;
    setSeenStore({ owner: userId, ids: resetSeen() });
    void writeSeen(tipsKey(userId), resetSeen());
  }, [save, userId]);

  const begin = useCallback((id: string) => {
    started.current = id;
    void writeProgress(storageKey(id), 0);
    setStored({ owner: id, value: 0 });
  }, []);

  // Side effects stay out of setState updaters: React may run those during render.
  const complete = useCallback((event: StepId) => {
    const next = advance(progress, event);
    if (next !== progress) save(next);
  }, [progress, save]);

  const setRect = useCallback((id: string, next: Rect | null) => {
    setRectState(current => {
      if (!next) return current?.id === id ? null : current;
      const same = current?.id === id && current.rect.x === next.x && current.rect.y === next.y
        && current.rect.width === next.width && current.rect.height === next.height;
      return same ? current : { id, rect: next };
    });
  }, []);
  const trackSheet = useCallback((delta: 1 | -1) => setSheets(count => Math.max(0, count + delta)), []);

  const value = useMemo<TutorialContextValue>(() => ({
    progress, tab, sheetOpen, target, rect: rect && rect.id === target ? rect.rect : null, setRect, trackSheet, complete, begin,
    replay, finish: () => save('done'), tip, requestTip, dismissTip,
  }), [progress, tab, sheetOpen, target, rect, setRect, trackSheet, complete, begin, save, replay, tip, requestTip, dismissTip]);
  return <TutorialContext.Provider value={value}>
    <SheetGuide.Provider value={sheetOverlay}>{children}</SheetGuide.Provider>
  </TutorialContext.Provider>;
}

/** Rendered by every guided BiteSheet while it is open. */
const sheetOverlay = <SheetOverlay />;
function SheetOverlay() {
  const { trackSheet } = useTutorial();
  useEffect(() => { trackSheet(1); return () => trackSheet(-1); }, [trackSheet]);
  return <Guide inSheet />;
}

/** Mounted over the tabs. Sheet steps draw inside the sheet instead. */
export function TutorialOverlay() {
  return <Guide inSheet={false} />;
}

// Lighter inside sheets: the sheet already sits on its own backdrop and its content must stay readable.
const DIM = 'rgba(27,27,27,0.62)', SHEET_DIM = 'rgba(27,27,27,0.32)';
const CARD_MAX = 360, ESTIMATE = 190, MOVE = { duration: 280 };

/** Dims everything except the control to tap; touches pass through only the hole. The card follows the control. */
function Guide({ inSheet }: { inSheet: boolean }) {
  const { progress, tab, sheetOpen, target, rect, finish, complete } = useTutorial();
  const ref = useRef<ViewInstance>(null);
  const [bounds, setBounds] = useState<Rect | null>(null);
  const [confirmSkip, setConfirmSkip] = useState(false);
  const [cardHeight, setCardHeight] = useState(0);
  const reduced = useReducedMotion();
  const step: TutorialStep | null = typeof progress === 'number' ? STEPS[progress] : null;
  // Welcome and finish cards have no target: they show on top of whatever is open.
  const sheetCard = !!step && (!!step.sheet || step.target === null);
  const shown = !!step && (inSheet ? sheetCard : !(sheetCard && sheetOpen));
  useEffect(() => {
    if (!shown) return;
    const measure = () => ref.current?.measureInWindow((x, y, width, height) => setBounds(current =>
      current && current.x === x && current.y === y && current.width === width && current.height === height
        ? current : { x, y, width, height }));
    measure();
    const timer = setInterval(measure, 1000);
    return () => clearInterval(timer);
  }, [shown]);

  const fullDim = step?.target === null;
  const hole = bounds ? visibleHole(rect, bounds) : null;
  const pad = 6;
  const h = hole && bounds ? {
    x: Math.max(0, hole.x - pad), y: Math.max(0, hole.y - pad),
    right: Math.min(bounds.width, hole.x + hole.width + pad), bottom: Math.min(bounds.height, hole.y + hole.height + pad),
  } : null;
  const cardWidth = bounds ? Math.min(bounds.width - 24, CARD_MAX) : CARD_MAX;
  const height = cardHeight || ESTIMATE;
  // Without a visible control the card waits above the tab bar (or the sheet edge); welcome and finish are centered.
  const place = bounds ? placeCard(h, bounds, { width: cardWidth, height },
    fullDim ? null : bounds.height - height - (inSheet ? 16 : 96)) : null;

  const left = useSharedValue(0), top = useSharedValue(0), pulse = useSharedValue(0);
  const placed = useRef(false);
  useEffect(() => {
    if (!place) return;
    // The first placement jumps; later ones glide so the eye can follow the card to the next control.
    const glide = placed.current && !reduced;
    left.value = glide ? withTiming(place.left, MOVE) : place.left;
    top.value = glide ? withTiming(place.top, MOVE) : place.top;
    placed.current = true;
  }, [place?.left, place?.top, reduced, left, top]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    pulse.value = reduced ? 0 : withRepeat(withTiming(1, { duration: 1200 }), -1, false);
  }, [reduced, pulse]);
  const cardMotion = useAnimatedStyle(() => ({ transform: [{ translateX: left.value }, { translateY: top.value }] }));
  const ringMotion = useAnimatedStyle(() => ({ opacity: 0.9 * (1 - pulse.value), transform: [{ scale: 1 + 0.08 * pulse.value }] }));

  const spoken = useRef('');
  useEffect(() => {
    if (!shown || typeof progress !== 'number' || !step) { spoken.current = ''; return; }
    const text = `${step.title}. ${cardBody(progress, tab, sheetOpen)}`;
    if (text === spoken.current) return;
    spoken.current = text;
    AccessibilityInfo.announceForAccessibility(text);
  }, [shown, progress, tab, sheetOpen, step]);

  if (!shown || typeof progress !== 'number' || !step) return null;
  // Next and Later only count where the step's own control is on screen, not on a detour back to it.
  const onStep = fullDim || target === step.target;
  const position = stopPosition(progress);
  const dimColor = inSheet ? SHEET_DIM : DIM;
  const dim: ViewStyle = { position: 'absolute', backgroundColor: dimColor };
  const block: ViewStyle = { position: 'absolute' }; // transparent: only swallows touches outside the hole
  const B = bounds ? Math.max(bounds.width, bounds.height) + 100 : 0;
  const ink = palette.ink;

  return <View ref={ref} collapsable={false} pointerEvents="box-none"
    style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0 }}>
    {fullDim && <View style={[dim, { top: 0, left: 0, right: 0, bottom: 0 }]} />}
    {h && <>
      <View style={[block, { top: 0, left: 0, right: 0, height: h.y }]} />
      <View style={[block, { top: h.bottom, left: 0, right: 0, bottom: 0 }]} />
      <View style={[block, { top: h.y, left: 0, width: h.x, height: h.bottom - h.y }]} />
      <View style={[block, { top: h.y, left: h.right, right: 0, height: h.bottom - h.y }]} />
      {/* Huge border = dim with a rounded hole whose inner edge (radius 14) meets the ring. */}
      <View pointerEvents="none" style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, overflow: 'hidden' }}>
        <View style={{ position: 'absolute', top: h.y - B, left: h.x - B, width: h.right - h.x + 2 * B,
          height: h.bottom - h.y + 2 * B, borderWidth: B, borderColor: dimColor, borderRadius: 14 + B }} />
      </View>
      <Animated.View pointerEvents="none" style={[{ position: 'absolute', top: h.y, left: h.x, width: h.right - h.x,
        height: h.bottom - h.y, borderRadius: 16, borderWidth: 3, borderColor: palette.amber }, ringMotion]} />
      <View pointerEvents="none" style={{ position: 'absolute', top: h.y, left: h.x, width: h.right - h.x,
        height: h.bottom - h.y, borderRadius: 14, borderWidth: 3, borderColor: palette.amber }} />
    </>}
    <Animated.View accessibilityLiveRegion="polite" accessibilityLabel={`Tutorial: ${step.title}`} onLayout={event => setCardHeight(event.nativeEvent.layout.height)}
      style={[{ position: 'absolute', top: 0, left: 0, width: cardWidth, opacity: place && cardHeight ? 1 : 0,
        ...brutal.slab(5, colors.background), borderRadius: 18, padding: 16, gap: 10 }, cardMotion]}>
      {place?.arrow && <View pointerEvents="none" style={{ position: 'absolute', left: place.arrowX - 10,
        [place.arrow]: -11.5, width: 20, height: 20, backgroundColor: colors.background, borderColor: ink,
        transform: [{ rotate: '45deg' }], ...(place.arrow === 'top'
          ? { borderTopWidth: 2.5, borderLeftWidth: 2.5 } : { borderBottomWidth: 2.5, borderRightWidth: 2.5 }) }} />}
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <Text style={{ fontFamily: typography.monoBold, fontSize: 11, letterSpacing: 1.5, color: ink, backgroundColor: palette.amber,
          borderWidth: 2, borderColor: ink, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 3, overflow: 'hidden' }}>
          {position.stop.toUpperCase()}</Text>
        {position.count > 1 && <Text style={{ fontFamily: typography.mono, fontSize: 12, color: colors.secondary }}>
          {position.index} / {position.count}</Text>}
        <View style={{ flex: 1 }} />
        {step.id !== 'finish' && <Pressable accessibilityRole="button" accessibilityLabel="Skip tutorial" hitSlop={10}
          onPress={() => setConfirmSkip(true)} style={{ paddingVertical: 4, paddingHorizontal: 2 }}>
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 13, color: colors.secondary, textDecorationLine: 'underline' }}>Skip</Text>
        </Pressable>}
      </View>
      {position.count > 1 && !step.compact && <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants"
        style={{ flexDirection: 'row', gap: 4 }}>
        {Array.from({ length: position.count }, (_, i) => <View key={i} style={{ flex: 1, height: 5, borderRadius: 3,
          backgroundColor: i < position.index ? colors.primary : colors.border, opacity: i < position.index ? 1 : 0.2 }} />)}
      </View>}
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        {fullDim && <Bibi small mood={step.id === 'finish' ? 'happy' : 'wave'} />}
        <View style={{ flex: 1, gap: 6 }}>
          {!step.compact && <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, fontSize: 20, lineHeight: 25, color: colors.text }}>{step.title}</Text>}
          <Text style={{ fontFamily: typography.body, fontSize: 15, lineHeight: 21, color: colors.text }}>{cardBody(progress, tab, sheetOpen)}</Text>
        </View>
      </View>
      {step.id === 'welcome' && <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
        {TOUR_STOPS.map((stop, i) => <Text key={stop} style={{ fontFamily: typography.monoBold, fontSize: 11, color: ink,
          borderWidth: 1.5, borderColor: ink, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 }}>{i + 1} {stop}</Text>)}
      </View>}
      {!fullDim && target && !hole && <Text style={layout.small}>Scroll until the highlighted control is on screen.</Text>}
      {((step.next && onStep) || (step.optional && onStep)) && <View style={layout.row}>
        {step.next && onStep && <BiteButton variant="primary" title={step.next} onPress={() => complete(step.id)} />}
        {step.optional && onStep && <BiteButton title="Later" onPress={() => complete(step.id)} />}
      </View>}
    </Animated.View>
    <BiteSheet guide={false} title="Skip the tutorial?" visible={confirmSkip} onClose={() => setConfirmSkip(false)} footer={<>
      <BiteButton variant="primary" title="Continue tutorial" onPress={() => setConfirmSkip(false)} />
      <BiteButton title="Skip anyway" onPress={() => { setConfirmSkip(false); finish(); }} />
    </>}>
      <Text style={layout.subtitle}>If you skip, you’re on your own: we’re not responsible if you can’t find your way around the app later.</Text>
      <Text style={layout.small}>You can replay it anytime in Settings.</Text>
    </BiteSheet>
  </View>;
}
