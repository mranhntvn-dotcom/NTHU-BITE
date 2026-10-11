import { useState } from 'react';
import type { PropsWithChildren } from 'react';
import {
  ActivityIndicator, KeyboardAvoidingView, Modal, Platform, Pressable, ScrollView,
  StyleSheet, Text, TextInput, View,
} from 'react-native';
import type { TextInputProps } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { BiteIcon } from './BiteIcon';
import { colors } from './tokens';

export const layout = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background },
  content: { padding: 16, paddingBottom: 32, gap: 20, width: '100%', maxWidth: 760,
    alignSelf: 'center', flexGrow: 1 },
  title: { fontSize: 24, fontWeight: '700', lineHeight: 32, letterSpacing: -0.5, color: colors.text },
  subtitle: { fontSize: 14, lineHeight: 22, color: colors.secondary },
  heading: { fontSize: 18, fontWeight: '600', lineHeight: 25, letterSpacing: -0.2, color: colors.text },
  small: { fontSize: 13, lineHeight: 20, color: colors.secondary },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, alignItems: 'center' },
  between: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 12 },
  card: { backgroundColor: colors.surface, borderRadius: 8, borderWidth: 1,
    borderColor: colors.border, padding: 16, gap: 12 },
  input: { color: colors.text, backgroundColor: colors.neutral, borderColor: colors.border,
    borderWidth: 1, borderRadius: 8, padding: 12, minHeight: 48, fontSize: 16 },
  button: { backgroundColor: colors.neutral, borderColor: 'transparent', borderWidth: 2,
    borderRadius: 8, minHeight: 48, paddingHorizontal: 14, paddingVertical: 10,
    justifyContent: 'center', flexShrink: 1 },
  buttonText: { color: colors.text, fontSize: 14, fontWeight: '600', textAlign: 'center', lineHeight: 20 },
  selected: { backgroundColor: colors.primary, borderColor: colors.primary },
  disabled: { opacity: 0.5 },
  section: { gap: 12 },
  divider: { height: 1, backgroundColor: colors.border },
});

export function Screen({ children, wide = false, maxWidth = 760, edgeToEdge = false }: PropsWithChildren<{
  wide?: boolean; maxWidth?: number; edgeToEdge?: boolean;
}>) {
  return <SafeAreaView style={layout.screen} edges={['top', 'left', 'right']}>
    <KeyboardAvoidingView style={layout.screen} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={[layout.content, { maxWidth: wide ? 960 : maxWidth },
        edgeToEdge && { paddingHorizontal: 0 }]}
        keyboardShouldPersistTaps="handled" contentInsetAdjustmentBehavior="automatic">
        {children}
      </ScrollView>
    </KeyboardAvoidingView>
  </SafeAreaView>;
}

export function BiteWordmark({ compact = false }: { compact?: boolean }) {
  return <Text accessibilityRole="header" style={{ color: colors.text, fontSize: compact ? 24 : 30, lineHeight: 40,
    fontFamily: Platform.select({ web: '"Segoe Script", "Brush Script MT", cursive',
      ios: 'Snell Roundhand', default: 'serif' }),
    fontWeight: '700', letterSpacing: -1 }}>NTHU bite</Text>;
}

/** Pointer focus does not need a ring; keyboard and native focus remain visible. */
export function isFocusVisible() {
  return Platform.OS !== 'web' || typeof document === 'undefined' ||
    document.activeElement?.matches(':focus-visible') === true;
}

export function PageHeader({ title, subtitle, action, brand = false }: {
  title: string; subtitle?: string; action?: React.ReactNode; brand?: boolean;
}) {
  return <View style={[layout.section, { paddingBottom: 12, borderBottomWidth: 1, borderBottomColor: colors.border }]}>
    <View style={layout.between}>
      <View style={{ flex: 1, gap: 4 }}>
        {brand ? <BiteWordmark /> : <Text style={layout.title} accessibilityRole="header">{title}</Text>}
        {subtitle && <Text style={layout.subtitle}>{subtitle}</Text>}
      </View>
      {action}
    </View>
  </View>;
}

export function BiteButton({ title, onPress, disabled = false, selected = false, variant = 'secondary' }: {
  title: string; onPress: () => void; disabled?: boolean; selected?: boolean;
  variant?: 'primary' | 'secondary' | 'destructive';
}) {
  const [focused, setFocused] = useState(false);
  return <Pressable accessibilityRole="button" accessibilityLabel={title}
    accessibilityState={{ disabled, selected }} disabled={disabled} onPress={onPress}
    onFocus={() => setFocused(isFocusVisible())} onBlur={() => setFocused(false)}
    style={({ pressed }) => [layout.button,
      variant === 'primary' && { backgroundColor: colors.primary },
      variant === 'destructive' && { backgroundColor: colors.errorSurface },
      selected && layout.selected, focused && { borderColor: colors.link },
      disabled && layout.disabled, pressed && { opacity: 0.75 }]}>
    <Text style={[layout.buttonText, (variant === 'primary' || selected) && { color: colors.surface },
      variant === 'destructive' && { color: colors.error }]}>{title}</Text>
  </Pressable>;
}

export function IconButton({ title, name, onPress, disabled = false }: {
  title: string; name: React.ComponentProps<typeof BiteIcon>['name']; onPress: () => void; disabled?: boolean;
}) {
  const [focused, setFocused] = useState(false);
  return <Pressable accessibilityRole="button" accessibilityLabel={title} disabled={disabled}
    accessibilityState={{ disabled }} onPress={onPress} onFocus={() => setFocused(isFocusVisible())}
    onBlur={() => setFocused(false)} style={({ pressed }) => ({ width: 48, height: 48,
      borderRadius: 8, alignItems: 'center', justifyContent: 'center',
      backgroundColor: pressed ? colors.neutral : colors.surface,
      opacity: disabled ? 0.5 : 1, borderWidth: 2,
      borderColor: focused ? colors.link : 'transparent' })}>
    <BiteIcon name={name} size={26} color={colors.text} />
  </Pressable>;
}

export function BiteInput({ label, ...props }: TextInputProps & { label: string }) {
  const [focused, setFocused] = useState(false);
  return <View style={{ gap: 6 }}>
    <Text style={layout.small}>{label}</Text>
    <TextInput {...props} accessibilityLabel={label} placeholderTextColor={colors.secondary}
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
    borderColor: tone === 'error' ? colors.errorSurface : colors.border,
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
      <SafeAreaView accessibilityViewIsModal style={{ backgroundColor: colors.surface, borderRadius: 12,
        maxHeight: '92%', width: '100%', maxWidth: 600, alignSelf: 'center', overflow: 'hidden' }}>
        <View style={{ padding: 20, gap: 12 }}>
          <PageHeader title={title} action={<IconButton title="Close" name="close-outline" onPress={onClose} />} />
        </View>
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
