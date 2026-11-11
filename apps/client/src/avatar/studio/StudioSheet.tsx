import { useEffect, useRef } from 'react';
import type { ElementRef, ReactNode } from 'react';
import { AccessibilityInfo, findNodeHandle, KeyboardAvoidingView, Modal, Platform, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { colors } from '../../components/tokens';
import { BiteButton, IconButton, layout } from '../../components/ui';

/** Fixed siblings own the height; only the caller's option region scrolls. */
export function StudioSheet({ children, confirmDiscard, busy, onClose, onKeep, onDiscard }: {
  children: ReactNode; confirmDiscard: boolean; busy: boolean;
  onClose: () => void; onKeep: () => void; onDiscard: () => void;
}) {
  const heading = useRef<ElementRef<typeof View>>(null);
  const wasConfirming = useRef(false);
  function focusHeading() {
    if (Platform.OS === 'web') heading.current?.focus();
    else if (heading.current) {
      const handle = findNodeHandle(heading.current);
      if (handle) AccessibilityInfo.setAccessibilityFocus(handle);
    }
  }
  useEffect(() => {
    if (confirmDiscard || wasConfirming.current) focusHeading();
    wasConfirming.current = confirmDiscard;
  }, [confirmDiscard]);
  return <Modal visible transparent animationType="none" onShow={focusHeading}
    onRequestClose={confirmDiscard ? onKeep : onClose}>
    <SafeAreaView style={{ flex: 1, backgroundColor: 'rgba(0,0,0,0.55)' }}>
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        style={{ flex: 1, padding: 8, justifyContent: 'center' }}>
        <View accessibilityViewIsModal testID="avatar-studio" style={{ height: '100%', maxHeight: 1000,
          width: '100%', maxWidth: 920, alignSelf: 'center', backgroundColor: colors.surface, borderRadius: 24, overflow: 'hidden' }}>
          <View style={{ paddingHorizontal: 16, minHeight: 60, flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <View ref={heading} tabIndex={-1} accessible accessibilityRole="header"
              accessibilityLabel={confirmDiscard ? 'Discard changes?' : 'Your avatar'} style={{ flex: 1 }}>
              <Text style={layout.heading}>{confirmDiscard ? 'Discard changes?' : 'Your avatar'}</Text>
            </View>
            <IconButton title={confirmDiscard ? 'Close discard confirmation' : 'Close'} name="close-outline" disabled={busy}
              onPress={confirmDiscard ? onKeep : onClose} />
          </View>
          {confirmDiscard && <View style={{ padding: 20, gap: 20 }}>
            <Text style={layout.subtitle}>Your avatar has unsaved changes.</Text>
            <BiteButton title="Keep editing" variant="primary" onPress={onKeep} />
            <BiteButton title="Discard changes" variant="destructive" onPress={onDiscard} />
          </View>}
          <View style={{ flex: 1, minHeight: 0, display: confirmDiscard ? 'none' : 'flex' }}>{children}</View>
        </View>
      </KeyboardAvoidingView>
    </SafeAreaView>
  </Modal>;
}
