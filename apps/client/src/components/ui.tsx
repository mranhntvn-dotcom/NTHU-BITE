import type { PropsWithChildren } from 'react';
import {
  ActivityIndicator, KeyboardAvoidingView, Platform, Pressable, ScrollView,
  StyleSheet, Text, TextInput, View,
} from 'react-native';
import type { TextInputProps } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

// Layout only. Exact color/icon tokens await owner approval; see docs/UI_STATUS.md.
export const layout = StyleSheet.create({
  screen: { flex: 1 },
  content: { padding: 24, gap: 16, width: '100%', maxWidth: 680, alignSelf: 'center', flexGrow: 1 },
  title: { fontSize: 32, fontWeight: '700', lineHeight: 40 },
  subtitle: { fontSize: 16, lineHeight: 24 },
  heading: { fontSize: 20, fontWeight: '600' },
  small: { fontSize: 13, lineHeight: 20 },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8, alignItems: 'center' },
  card: { borderWidth: 1, borderRadius: 16, padding: 16, gap: 8 },
  input: { borderWidth: 1, borderRadius: 12, padding: 12, minHeight: 48, fontSize: 16 },
  button: { borderWidth: 1, borderRadius: 12, minHeight: 48, padding: 12, justifyContent: 'center' },
  buttonText: { fontSize: 16, fontWeight: '600', textAlign: 'center' },
  selected: { borderWidth: 2 },
  disabled: { opacity: 0.5 },
  section: { gap: 8 },
});

export function Screen({ children }: PropsWithChildren) {
  return <SafeAreaView style={layout.screen} edges={['top', 'left', 'right']}>
    <KeyboardAvoidingView style={layout.screen} behavior={Platform.OS === 'ios' ? 'padding' : undefined}>
      <ScrollView contentContainerStyle={layout.content} keyboardShouldPersistTaps="handled">
        {children}
      </ScrollView>
    </KeyboardAvoidingView>
  </SafeAreaView>;
}

export function BiteButton({ title, onPress, disabled = false, selected = false }: {
  title: string; onPress: () => void; disabled?: boolean; selected?: boolean;
}) {
  return <Pressable accessibilityRole="button" accessibilityLabel={title}
    accessibilityState={{ disabled, selected }} disabled={disabled} onPress={onPress}
    style={({ pressed }) => [layout.button, selected && layout.selected,
      (disabled || pressed) && layout.disabled]}>
    <Text style={layout.buttonText}>{title}</Text>
  </Pressable>;
}

export function BiteInput({ label, ...props }: TextInputProps & { label: string }) {
  return <View style={layout.section}>
    <Text style={layout.small}>{label}</Text>
    <TextInput {...props} accessibilityLabel={label}
      style={[layout.input, props.multiline && { minHeight: 96 }, props.style]} />
  </View>;
}

export function BiteCard({ children }: PropsWithChildren) {
  return <View style={layout.card}>{children}</View>;
}

export function BiteEmptyState({ title, message }: { title: string; message: string }) {
  return <BiteCard><Text style={layout.heading}>{title}</Text><Text style={layout.subtitle}>{message}</Text></BiteCard>;
}

export function BiteLoadingState() {
  return <View style={layout.row}><ActivityIndicator accessibilityLabel="Loading" /><Text>Loading…</Text></View>;
}

export function BiteError({ message, retry }: { message: string; retry?: () => void }) {
  return <BiteCard><Text accessibilityRole="alert">{message}</Text>
    {retry && <BiteButton title="Try again" onPress={retry} />}
  </BiteCard>;
}
