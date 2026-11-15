import { Stack } from 'expo-router';
import { useFonts } from 'expo-font';
import { ActivityIndicator, View } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { NotificationProvider } from '../src/notifications/NotificationProvider';
import { AuthProvider, useAuth } from '../src/auth/AuthProvider';
import { BiteButton, BiteError, BiteLoadingState, Screen } from '../src/components/ui';
import { colors } from '../src/components/tokens';
import { LaunchIntro } from '../src/motion/LaunchIntro';
import { ThemeProvider } from '../src/theme/ThemeProvider';
import { TutorialProvider } from '../src/tutorial/TutorialProvider';

function Routes() {
  const { state, manager } = useAuth();
  if (state.phase === 'restoring') return <Screen><BiteLoadingState /></Screen>;
  if (state.phase === 'connection-error') return <Screen>
    <BiteError message={state.message ?? 'Could not restore your session.'} retry={() => { void manager.restore(); }} />
    <BiteButton title="Use another account on this device" onPress={() => { void manager.clear(); }} />
  </Screen>;
  return <Stack screenOptions={{ headerShown: false }}>
    <Stack.Protected guard={state.phase === 'authenticated'}>
      <Stack.Screen name="(tabs)" />
      <Stack.Screen name="notifications" />
      <Stack.Screen name="post" />
      <Stack.Screen name="person" />
      <Stack.Screen name="settings" />
      <Stack.Screen name="progress" />
      <Stack.Screen name="chat" />
    </Stack.Protected>
    <Stack.Protected guard={state.phase === 'anonymous'}>
      <Stack.Screen name="login" />
    </Stack.Protected>
  </Stack>;
}

export default function RootLayout() {
  const [fontsReady, fontError] = useFonts({
    BiteDisplay: require('../assets/fonts/BiteDisplay.ttf'),
    BiteDisplayBold: require('../assets/fonts/BiteDisplayBold.ttf'),
    BiteSans: require('../assets/fonts/BiteSans.ttf'),
    BiteSansMedium: require('../assets/fonts/BiteSansMedium.ttf'),
    BiteSansBold: require('../assets/fonts/BiteSansBold.ttf'),
    BiteMono: require('../assets/fonts/BiteMono.ttf'),
    BiteMonoBold: require('../assets/fonts/BiteMonoBold.ttf'),
  });
  if (!fontsReady && !fontError) return <View style={{ flex: 1, justifyContent: 'center', backgroundColor: colors.background }}>
    <ActivityIndicator accessibilityLabel="Loading BITE" color={colors.primary} />
  </View>;
  return <GestureHandlerRootView style={{ flex: 1 }}><SafeAreaProvider><AuthProvider>
    <TutorialProvider><ThemeProvider><NotificationProvider><Routes /></NotificationProvider></ThemeProvider></TutorialProvider>
  </AuthProvider><LaunchIntro /></SafeAreaProvider></GestureHandlerRootView>;
}
