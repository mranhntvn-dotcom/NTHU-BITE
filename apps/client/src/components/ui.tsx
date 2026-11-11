import { useState } from 'react';
import type { PropsWithChildren } from 'react';
import {
  ActivityIndicator, KeyboardAvoidingView, Modal, Platform, Pressable, ScrollView,
  StyleSheet, Text, TextInput, View, useWindowDimensions,
} from 'react-native';
import type { TextInputInstance, TextInputProps } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import Animated, { useReducedMotion } from 'react-native-reanimated';
import { BiteIcon } from './BiteIcon';
import { colors, typography } from './tokens';
import { MotionView } from '../motion/MotionView';
import { useIsFocused } from 'expo-router';

export const layout = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background },
  content: { padding: 20, paddingBottom: 40, gap: 28, width: '100%', maxWidth: 860,
    alignSelf: 'center', flexGrow: 1 },
  title: { fontFamily: typography.displayBold, fontSize: 36, fontWeight: '800', lineHeight: 38, letterSpacing: -1.1, color: colors.text },
  subtitle: { fontFamily: typography.body, fontSize: 15, lineHeight: 22, color: colors.secondary },
  heading: { fontFamily: typography.display, fontSize: 22, fontWeight: '700', lineHeight: 27, letterSpacing: -0.4, color: colors.text },
  small: { fontFamily: typography.body, fontSize: 13, lineHeight: 20, color: colors.secondary },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, alignItems: 'center' },
  between: { flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 12 },
  card: { backgroundColor: colors.surface, borderRadius: 24, borderWidth: 1,
    borderColor: colors.border, padding: 20, gap: 14 },
  input: { fontFamily: typography.body, color: colors.text, backgroundColor: colors.surface, borderColor: colors.border,
    borderWidth: 1, borderRadius: 14, padding: 14, minHeight: 50, fontSize: 16 },
  button: { backgroundColor: colors.surface, borderColor: colors.border, borderWidth: 1,
    borderRadius: 24, minHeight: 48, paddingHorizontal: 16, paddingVertical: 11,
    justifyContent: 'center', flexShrink: 1 },
  buttonText: { fontFamily: typography.bodyBold, color: colors.text, fontSize: 14, fontWeight: '700', textAlign: 'center', lineHeight: 20 },
  selected: { backgroundColor: colors.primary, borderColor: colors.primary },
  disabled: { opacity: 0.5 },
  section: { gap: 12 },
  divider: { height: 1, backgroundColor: colors.border },
});

export function Screen({ children, wide = false, maxWidth = 760, edgeToEdge = false }: PropsWithChildren<{
  wide?: boolean; maxWidth?: number; edgeToEdge?: boolean;
}>) {
  const focused = useIsFocused();
  return <SafeAreaView style={layout.screen} edges={['top', 'left', 'right']}>
    <KeyboardAvoidingView style={layout.screen} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={[layout.content, { maxWidth: wide ? 1306 : maxWidth },
        edgeToEdge && { paddingHorizontal: 0 }]}
        keyboardShouldPersistTaps="handled" contentInsetAdjustmentBehavior="automatic">
        <MotionView active={focused} style={{ gap: 28, width: '100%' }}>{children}</MotionView>
      </ScrollView>
    </KeyboardAvoidingView>
  </SafeAreaView>;
}

export function BiteWordmark({ compact = false }: { compact?: boolean }) {
  return <View style={{ flexDirection: 'row', gap: 10, alignItems: 'center' }}>
    <View style={{ width: compact ? 42 : 48, height: compact ? 46 : 52,
      backgroundColor: colors.accent, borderRadius: 15, borderBottomLeftRadius: 5,
      alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
      <Text style={{ fontFamily: typography.displayBold, color: colors.text, fontSize: compact ? 43 : 48,
        lineHeight: compact ? 50 : 56, marginTop: -5 }}>b</Text>
      <View style={{ position: 'absolute', top: -2, right: -2, width: 15, height: 15,
        backgroundColor: colors.background, borderRadius: 10 }} />
    </View>
    <View><Text style={{ fontFamily: typography.bodyBold, fontSize: 10, letterSpacing: 1.5,
      color: colors.secondary }}>NTHU</Text>
      <Text accessibilityRole="header" style={{ fontFamily: typography.displayBold, color: colors.text,
        fontSize: compact ? 27 : 32, lineHeight: compact ? 28 : 34, letterSpacing: -1 }}>BITE.</Text>
      {!compact && <Text style={{ fontFamily: typography.body, fontSize: 10,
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

const AnimatedPressable = Animated.createAnimatedComponent(Pressable);

export function BiteButton({ title, onPress, disabled = false, selected, variant = 'secondary' }: {
  title: string; onPress: () => void; disabled?: boolean; selected?: boolean;
  variant?: 'primary' | 'secondary' | 'destructive';
}) {
  const [focused, setFocused] = useState(false);
  const [pressed, setPressed] = useState(false);
  const reducedMotion = useReducedMotion();
  return <AnimatedPressable accessibilityRole="button" accessibilityLabel={title}
    {...(Platform.OS === 'web' && selected !== undefined ? { 'aria-pressed': selected } : {})}
    accessibilityState={{ disabled, selected }} disabled={disabled} onPress={onPress}
    onPressIn={() => setPressed(true)} onPressOut={() => setPressed(false)}
    onFocus={() => setFocused(isFocusVisible())} onBlur={() => setFocused(false)}
    style={[layout.button,
      variant === 'primary' && { backgroundColor: colors.primary, borderColor: colors.primary },
      variant === 'destructive' && { backgroundColor: colors.errorSurface, borderColor: colors.error },
      selected && layout.selected, focused && { borderColor: colors.text, borderWidth: 2 },
      disabled && layout.disabled, { opacity: pressed && !disabled ? 0.8 : disabled ? 0.5 : 1,
        transform: [{ scale: pressed && !disabled && !reducedMotion ? 0.97 : 1 }],
        transitionProperty: ['transform', 'opacity'], transitionDuration: reducedMotion ? 0 : 120,
        transitionTimingFunction: 'ease-out' }]}>
    <Text style={[layout.buttonText, (variant === 'primary' || selected) && { color: colors.surface },
      variant === 'destructive' && { color: colors.error }]}>{title}</Text>
  </AnimatedPressable>;
}

export function IconButton({ title, name, onPress, disabled = false }: {
  title: string; name: React.ComponentProps<typeof BiteIcon>['name']; onPress: () => void; disabled?: boolean;
}) {
  const [focused, setFocused] = useState(false);
  return <Pressable accessibilityRole="button" accessibilityLabel={title} disabled={disabled}
    accessibilityState={{ disabled }} onPress={onPress} onFocus={() => setFocused(isFocusVisible())}
    onBlur={() => setFocused(false)} style={({ pressed }) => ({ width: 48, height: 48,
      borderRadius: 14, alignItems: 'center', justifyContent: 'center',
      backgroundColor: pressed ? colors.neutral : colors.surface,
      opacity: disabled ? 0.5 : 1, borderWidth: 2,
      borderColor: focused ? colors.link : 'transparent' })}>
    <BiteIcon name={name} size={26} color={colors.text} />
  </Pressable>;
}

export function BiteInput({ label, inputRef, ...props }: TextInputProps & { label: string; inputRef?: React.Ref<TextInputInstance> }) {
  const [focused, setFocused] = useState(false);
  return <View style={{ gap: 6 }}>
    <Text style={layout.small}>{label}</Text>
    <TextInput ref={inputRef} {...props} accessibilityLabel={label} placeholderTextColor={colors.secondary}
      onFocus={event => { setFocused(true); props.onFocus?.(event); }}
      onBlur={event => { setFocused(false); props.onBlur?.(event); }}
      style={[layout.input, focused && { borderColor: colors.primary },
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

/** Native modal provides escape/back dismissal; static transitions honor reduced motion. */
export function BiteSheet({ title, visible, onClose, children }: PropsWithChildren<{
  title: string; visible: boolean; onClose: () => void;
}>) {
  return <Modal visible={visible} transparent animationType="none" onRequestClose={onClose}>
    <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      style={{ flex: 1, backgroundColor: 'rgba(0,0,0,0.55)', justifyContent: 'center', padding: 16 }}>
      <SafeAreaView accessibilityViewIsModal style={{ backgroundColor: colors.surface, borderRadius: 24,
        maxHeight: '92%', width: '100%', maxWidth: 600, alignSelf: 'center', overflow: 'hidden' }}>
        <MotionView variant="dialog" triggerKey={String(visible)} style={{ padding: 24, gap: 12 }}>
          <PageHeader title={title} action={<IconButton title="Close" name="close-outline" onPress={onClose} />} />
        </MotionView>
        <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ padding: 20, paddingTop: 0, gap: 16 }}>
          {children}
        </ScrollView>
      </SafeAreaView>
    </KeyboardAvoidingView>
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
    <View style={{ aspectRatio: 4 / 3, backgroundColor: colors.neutral }} />
    <BiteLoadingState />
  </View>;
}

export function BiteError({ message, retry }: { message: string; retry?: () => void }) {
  return <BiteCard tone="error"><Text style={{ color: colors.error, lineHeight: 24 }}
    accessibilityRole="alert">{message}</Text>
    {retry && <BiteButton title="Try again" onPress={retry} />}
  </BiteCard>;
}
