import { Stack } from 'expo-router';
import { useFonts } from 'expo-font';
import { ActivityIndicator, View } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { NotificationProvider } from '../src/notifications/NotificationProvider';
import { AuthProvider, useAuth } from '../src/auth/AuthProvider';
import { BiteButton, BiteError, BiteLoadingState, Screen } from '../src/components/ui';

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
      <Stack.Screen name="chat" />
      <Stack.Screen name="match" />
    </Stack.Protected>
    <Stack.Protected guard={state.phase === 'anonymous'}>
      <Stack.Screen name="login" />
    </Stack.Protected>
  </Stack>;
}

export default function RootLayout() {
  const [fontsReady, fontError] = useFonts({
    ClubDisplay: require('../assets/fonts/ClubDisplay.ttf'),
    ClubDisplayBold: require('../assets/fonts/ClubDisplayBold.ttf'),
    ClubSans: require('../assets/fonts/ClubSans.ttf'),
    ClubSansMedium: require('../assets/fonts/ClubSansMedium.ttf'),
    ClubSansBold: require('../assets/fonts/ClubSansBold.ttf'),
  });
  if (!fontsReady && !fontError) return <View style={{ flex: 1, justifyContent: 'center' }}>
    <ActivityIndicator accessibilityLabel="Loading Club" color="#194E3C" />
  </View>;
  return <GestureHandlerRootView style={{ flex: 1 }}><SafeAreaProvider><AuthProvider>
    <NotificationProvider><Routes /></NotificationProvider>
  </AuthProvider></SafeAreaProvider></GestureHandlerRootView>;
}
