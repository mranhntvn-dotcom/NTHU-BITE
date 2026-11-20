import { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react';
import type { PropsWithChildren, ReactNode } from 'react';
import {
  ActivityIndicator, KeyboardAvoidingView, Modal, Platform, Pressable, ScrollView,
  StyleSheet, Text, TextInput, View, useWindowDimensions,
} from 'react-native';
import type { ScrollViewInstance, TextInputInstance, TextInputProps, ViewInstance } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import Animated, {
  useAnimatedStyle, useReducedMotion, useSharedValue, withSequence, withTiming,
} from 'react-native-reanimated';
import { BiteIcon } from './BiteIcon';
import { ScrollArea } from './scrollArea';
import { ToastHost, useSheetToastPresence } from './Toast';
import { brutal, colors, motion, onThemeChange, typography } from './tokens';
import { MotionView } from '../motion/MotionView';
import { SheetGuide, TutorialTarget } from '../tutorial/context';
import { useIsFocused } from 'expo-router';

/** Rebuilt in place on theme change, so `layout.x` read at render time follows the theme. */
const buildLayout = () => StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background },
  content: { padding: 20, paddingBottom: 40, gap: 28, width: '100%', maxWidth: 860,
    alignSelf: 'center', flexGrow: 1 },
  title: { fontFamily: typography.displayBold, fontSize: 30, fontWeight: '800', lineHeight: 36, letterSpacing: -0.6, color: colors.text },
  subtitle: { fontFamily: typography.body, fontSize: 15, lineHeight: 22, color: colors.secondary },
  heading: { fontFamily: typography.display, fontSize: 19, fontWeight: '700', lineHeight: 25, letterSpacing: -0.2, color: colors.text },
  small: { fontFamily: typography.body, fontSize: 13, lineHeight: 20, color: colors.secondary },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, alignItems: 'center' },
  between: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12 },
  card: { ...brutal.slab(4), borderRadius: brutal.radius.card, padding: 20, gap: 14 },
  input: { fontFamily: typography.body, color: colors.text, ...brutal.slab(3),
    borderRadius: brutal.radius.button, padding: 14, minHeight: 52, fontSize: 16 },
  button: { ...brutal.slab(3), borderRadius: brutal.radius.button, minHeight: 48,
    paddingHorizontal: 16, paddingVertical: 11, justifyContent: 'center', flexShrink: 1 },
  buttonText: { fontFamily: typography.bodyBold, color: colors.text, fontSize: 14, fontWeight: '700', textAlign: 'center', lineHeight: 20 },
  selected: { backgroundColor: colors.primary, borderColor: colors.ink },
  disabled: { opacity: 0.5 },
  section: { gap: 12 },
  divider: { height: 2, backgroundColor: colors.border, opacity: 0.12 },
});
export const layout = buildLayout();
onThemeChange(() => { Object.assign(layout, buildLayout()); });

/** Hard-shadow press: the control sinks into its shadow while held. */
function pressStyle(pressed: boolean, reduced: boolean, offset = 3) {
  const sink = pressed ? Math.max(offset - 1, 0) : 0;
  return {
    transform: [{ translateX: sink }, { translateY: sink }],
    boxShadow: `${offset - sink}px ${offset - sink}px 0px 0px ${colors.shadow}`,
    transitionProperty: ['transform', 'box-shadow'], transitionDuration: reduced ? 0 : motion.press,
    transitionTimingFunction: 'ease-out',
  } as const;
}

export function Screen({ children, wide = false, maxWidth = 760, edgeToEdge = false }: PropsWithChildren<{
  wide?: boolean; maxWidth?: number; edgeToEdge?: boolean;
}>) {
  const focused = useIsFocused();
  const { width } = useWindowDimensions();
  const desktop = width >= 1040;
  const scroll = useRef<ScrollViewInstance>(null); const content = useRef<ViewInstance>(null);
  const area = useMemo(() => ({ scroll, content }), []);
  return <SafeAreaView style={layout.screen} edges={['top', 'left', 'right']}>
    <KeyboardAvoidingView style={layout.screen} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView ref={scroll} contentContainerStyle={[layout.content, { maxWidth: wide ? 1306 : maxWidth },
        !desktop && { padding: 14, paddingBottom: 36, gap: 16 },
        edgeToEdge && { paddingHorizontal: 0 }]}
        keyboardShouldPersistTaps="handled" contentInsetAdjustmentBehavior="automatic">
        <ScrollArea.Provider value={area}>
          <View ref={content} collapsable={false} style={{ width: '100%' }}>
            <MotionView active={focused} style={{ gap: desktop ? 28 : 16, width: '100%' }}>{children}</MotionView>
          </View>
        </ScrollArea.Provider>
      </ScrollView>
    </KeyboardAvoidingView>
    {focused && <ToastHost screen />}
  </SafeAreaView>;
}

/**
 * Brings its content into view when it appears (or when `trigger` changes), so the result of an
 * action such as a confirmation, an error or new results is never hidden below the fold.
 * Without `trigger` it scrolls on mount; with one, only when the trigger changes.
 */
export function Reveal({ children, trigger, style }: PropsWithChildren<{ trigger?: unknown; style?: object }>) {
  const area = useContext(ScrollArea); const areaContent = area?.content; const areaScroll = area?.scroll; const node = useRef<ViewInstance>(null); const reduced = useReducedMotion();
  const mounted = useRef(false);
  useEffect(() => {
    // With a trigger, only later changes scroll: a page that just opened stays where it is.
    const first = !mounted.current; mounted.current = true;
    if (first && trigger !== undefined) return;
    const target = node.current as unknown as { scrollIntoView?: (o: object) => void } | null;
    if (Platform.OS === 'web' && target?.scrollIntoView) {
      const frame = requestAnimationFrame(() => target.scrollIntoView?.({ block: 'nearest', behavior: reduced ? 'auto' : 'smooth' }));
      return () => cancelAnimationFrame(frame);
    }
    const parent = areaContent?.current;
    if (!parent || !node.current) return;
    node.current.measureLayout(parent, (_x: number, y: number) => areaScroll?.current?.scrollTo({ y: Math.max(0, y - 24), animated: !reduced }), () => {});
  }, [trigger, areaContent, areaScroll, reduced]);
  return <View ref={node} collapsable={false} style={style}>{children}</View>;
}

export function BiteWordmark({ compact = false }: { compact?: boolean }) {
  const tile = compact ? 44 : 50;
  return <View style={{ flexDirection: 'row', gap: 12, alignItems: 'center' }}>
    <View style={{ width: tile, height: tile, ...brutal.slab(3, colors.amber), borderRadius: 14,
      alignItems: 'center', justifyContent: 'center', transform: [{ rotate: '-4deg' }] }}>
      <Text style={{ fontFamily: typography.displayBold, color: colors.onAccent, fontSize: compact ? 26 : 30,
        lineHeight: compact ? 32 : 36 }}>b</Text>
    </View>
    <View><Text style={{ fontFamily: typography.bodyBold, fontSize: 10, letterSpacing: 1.5,
      color: colors.secondary }}>NTHU</Text>
      <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, color: colors.text,
        fontSize: compact ? 24 : 28, lineHeight: compact ? 28 : 32, letterSpacing: -0.5 }}>BITE.</Text>
      {!compact && <Text style={{ fontFamily: typography.bodyMedium, fontSize: 11,
        color: colors.secondary }}>Discover. Eat. Connect.</Text>}
    </View>
  </View>;
}

/** Pointer focus does not need a ring; keyboard and native focus remain visible. */
export function isFocusVisible() {
  return Platform.OS !== 'web' || typeof document === 'undefined' ||
    document.activeElement?.matches(':focus-visible') === true;
}

export function PageHeader({ title, subtitle, action, brand = false }: {
  title: string; subtitle?: string; action?: React.ReactNode; brand?: boolean;
}) {
  const { width } = useWindowDimensions();
  if (brand && Platform.OS === 'web' && width >= 1000) return null;
  return <View style={[layout.section, { paddingBottom: 4 }]}>
    <View style={layout.between}>
      <View style={{ flex: 1, gap: 4 }}>
        {brand ? <BiteWordmark /> : <Text style={layout.title} accessibilityRole="header">{title}</Text>}
        {subtitle && <Text style={layout.subtitle}>{subtitle}</Text>}
      </View>
      {action}
    </View>
  </View>;
}

export function BiteButton({ title, onPress, disabled = false, selected, variant = 'secondary' }: {
  title: string; onPress: () => void; disabled?: boolean; selected?: boolean;
  variant?: 'primary' | 'secondary' | 'destructive';
}) {
  const [focused, setFocused] = useState(false);
  const reduced = useReducedMotion();
  return <Pressable accessibilityRole="button" accessibilityLabel={title}
    {...(Platform.OS === 'web' && selected !== undefined ? { 'aria-pressed': selected } : {})}
    accessibilityState={{ disabled, selected }} disabled={disabled} onPress={onPress}
    onFocus={() => setFocused(isFocusVisible())} onBlur={() => setFocused(false)}
    style={({ pressed }) => [layout.button,
      variant === 'primary' && { backgroundColor: colors.primary },
      variant === 'destructive' && { backgroundColor: colors.errorSurface, borderColor: colors.error },
      selected && layout.selected, focused && { borderColor: colors.primary, borderWidth: 3 },
      disabled && layout.disabled, pressStyle(pressed && !disabled, reduced)]}>
    <Text style={[layout.buttonText, (variant === 'primary' || selected) && { color: colors.onPrimary },
      variant === 'destructive' && { color: colors.error }]}>{title}</Text>
  </Pressable>;
}

/** Filter or choice pill; springs slightly when it becomes selected. */
export function BiteChip({ label, selected = false, onPress, tone = colors.surface, compact = false }: {
  label: string; selected?: boolean; onPress: () => void; tone?: string; compact?: boolean;
}) {
  const reduced = useReducedMotion();
  const scale = useSharedValue(1);
  useEffect(() => {
    if (!selected || reduced) return;
    scale.value = withSequence(withTiming(1.06, { duration: motion.chip / 2 }),
      withTiming(1, { duration: motion.chip / 2 }));
  }, [selected, reduced, scale]);
  const animated = useAnimatedStyle(() => ({ transform: [{ scale: scale.value }] }));
  return <Animated.View style={animated}>
    <Pressable accessibilityRole="button" accessibilityLabel={label} accessibilityState={{ selected }}
      {...(Platform.OS === 'web' ? { 'aria-pressed': selected } : {})} onPress={onPress}
      hitSlop={{ top: compact ? 6 : 4, bottom: compact ? 6 : 4 }}
      style={{ minHeight: compact ? 32 : 40, paddingHorizontal: compact ? 12 : 16, justifyContent: 'center', borderRadius: brutal.radius.chip,
        borderWidth: brutal.thinOutline, borderColor: colors.ink,
        backgroundColor: selected ? colors.ink : tone }}>
      <Text style={{ fontFamily: typography.bodyBold, fontSize: compact ? 12 : 13,
        color: selected ? colors.paper : colors.ink }}>{label}</Text>
    </Pressable>
  </Animated.View>;
}

export const FlatIconButtonContext = createContext<boolean>(false);

export function IconButton({ title, name, onPress, disabled = false, flat }: {
  title: string; name: React.ComponentProps<typeof BiteIcon>['name']; onPress: () => void; disabled?: boolean;
  flat?: boolean;
}) {
  const [focused, setFocused] = useState(false);
  const reduced = useReducedMotion();
  const contextFlat = useContext(FlatIconButtonContext);
  const isFlat = flat !== undefined ? flat : contextFlat;

  return <Pressable accessibilityRole="button" accessibilityLabel={title} disabled={disabled}
    accessibilityState={{ disabled }} onPress={onPress} onFocus={() => setFocused(isFocusVisible())}
    onBlur={() => setFocused(false)} style={(state) => {
      const pressed = state.pressed;
      const hovered = (state as { hovered?: boolean }).hovered;
      const active = pressed && !disabled;
      return [{
        width: 48, height: 48,
        borderRadius: brutal.radius.button, alignItems: 'center', justifyContent: 'center',
        backgroundColor: isFlat
          ? (active ? colors.cream : (hovered && !disabled ? colors.cream : colors.surface))
          : colors.surface,
        opacity: disabled ? 0.5 : (isFlat && active ? 0.8 : 1),
        borderWidth: focused ? 3 : (isFlat ? 1.5 : brutal.thinOutline),
        borderColor: focused ? colors.primary : colors.ink,
        ...(isFlat ? {
          boxShadow: 'none',
          transform: [{ scale: active ? 0.95 : 1 }],
        } : {}),
      }, !isFlat && pressStyle(pressed && !disabled, reduced, 3)];
    }}>
    <BiteIcon name={name} size={24} color={colors.text} />
  </Pressable>;
}

export function BiteInput({ label, inputRef, ...props }: TextInputProps & { label: string; inputRef?: React.Ref<TextInputInstance> }) {
  const [focused, setFocused] = useState(false);
  return <View style={{ gap: 6 }}>
    <Text style={[layout.small, { fontFamily: typography.bodyBold, color: colors.text }]}>{label}</Text>
    <TextInput ref={inputRef} {...props} accessibilityLabel={label} placeholderTextColor={colors.secondary}
      onFocus={event => { setFocused(true); props.onFocus?.(event); }}
      onBlur={event => { setFocused(false); props.onBlur?.(event); }}
      style={[layout.input, focused && { borderColor: colors.primary, ...brutal.shadow(3, colors.primary) },
        props.multiline && { minHeight: 96, textAlignVertical: 'top' }, props.style]} />
  </View>;
}

export function BiteCard({ children, tone = 'surface' }: PropsWithChildren<{
  tone?: 'surface' | 'soft' | 'error';
}>) {
  return <View style={[layout.card, {
    backgroundColor: tone === 'error' ? colors.errorSurface : tone === 'soft' ? colors.neutral : colors.surface,
    borderColor: tone === 'error' ? colors.error : colors.border,
  }]}>
    {children}
  </View>;
}

/**
 * Native modal provides escape/back dismissal; static transitions honor reduced motion.
 * `footer` stays pinned under the scroll area so the main actions are always visible, and
 * `scrollKey` returns to the top when the sheet moves to another step or record.
 */
export function BiteSheet({ title, visible, onClose, children, footer, scrollKey, receipt = false, guide = true }: PropsWithChildren<{
  title: string; visible: boolean; onClose: () => void; footer?: ReactNode; scrollKey?: string | number; receipt?: boolean;
  /** false for sheets the tutorial itself opens, so its guide does not dim them. */
  guide?: boolean;
}>) {
  const guideLayer = useContext(SheetGuide);
  const close = <IconButton title="Close" name="close-outline" onPress={onClose} />;
  const closeButton = guide ? <TutorialTarget id="sheet-close">{close}</TutorialTarget> : close;
  const scroll = useRef<ScrollViewInstance>(null); const content = useRef<ViewInstance>(null);
  const area = useMemo(() => ({ scroll, content }), []);
  useEffect(() => { scroll.current?.scrollTo({ y: 0, animated: false }); }, [scrollKey]);
  useSheetToastPresence(visible);
  return <Modal visible={visible} transparent animationType="none" onRequestClose={onClose}>
    <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      style={{ flex: 1, backgroundColor: 'rgba(27,27,27,0.55)', justifyContent: 'center', padding: 16 }}>
      <SafeAreaView accessibilityViewIsModal style={{ ...brutal.slab(6, colors.paper), borderRadius: receipt ? 8 : 22,
        maxHeight: '92%', width: '100%', maxWidth: 600, alignSelf: 'center', overflow: 'hidden' }}>
        <MotionView variant="dialog" triggerKey={String(visible)} style={{ padding: 24, paddingBottom: receipt ? 8 : 24, gap: 12 }}>
          {receipt ? <View style={layout.between}>
            <Text accessibilityRole="header" style={{ flex: 1, fontFamily: typography.monoBold, fontSize: 15, letterSpacing: 2,
              color: colors.text, textTransform: 'uppercase' }}>{title}</Text>
            {closeButton}
          </View> : <PageHeader title={title} action={closeButton} />}
        </MotionView>
        <ScrollView ref={scroll} keyboardShouldPersistTaps="handled" contentContainerStyle={{ padding: 20, paddingTop: 0 }}>
          <ScrollArea.Provider value={area}>
            <View ref={content} collapsable={false} style={{ gap: 16 }}>{children}</View>
          </ScrollArea.Provider>
        </ScrollView>
        {footer && <View style={{ paddingHorizontal: 20, paddingVertical: 14, gap: 10, borderTopWidth: 2,
          borderStyle: receipt ? 'dashed' : 'solid', borderColor: colors.ink, backgroundColor: colors.paper }}>{footer}</View>}
        <ToastHost />
      </SafeAreaView>
    </KeyboardAvoidingView>
    {guide && guideLayer}
  </Modal>;
}

export function BiteEmptyState({ title, message }: { title: string; message: string }) {
  return <View style={{ paddingVertical: 28, gap: 8 }}><Text style={layout.heading}>{title}</Text>
    <Text style={layout.subtitle}>{message}</Text></View>;
}

export function BiteLoadingState() {
  return <View style={layout.row}><ActivityIndicator color={colors.primary} accessibilityLabel="Loading" />
    <Text style={layout.subtitle}>Loading…</Text></View>;
}

export function FeedSkeleton() {
  return <View accessibilityLabel="Loading posts" style={{ gap: 16 }}>
    <View style={layout.row}>
      <View style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: colors.neutral }} />
      <View style={{ height: 14, width: '40%', borderRadius: 7, backgroundColor: colors.neutral }} />
    </View>
    <View style={{ aspectRatio: 4 / 3, backgroundColor: colors.neutral, borderRadius: brutal.radius.card }} />
    <BiteLoadingState />
  </View>;
}

export function BiteError({ message, retry }: { message: string; retry?: () => void }) {
  return <BiteCard tone="error"><Text style={{ color: colors.error, lineHeight: 24 }}
    accessibilityRole="alert">{message}</Text>
    {retry && <BiteButton title="Try again" onPress={retry} />}
  </BiteCard>;
}
