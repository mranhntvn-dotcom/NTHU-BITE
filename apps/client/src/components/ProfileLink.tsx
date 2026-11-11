import { useRouter } from 'expo-router';
import type { PropsWithChildren } from 'react';
import { Pressable } from 'react-native';
import type { StyleProp, ViewStyle } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { brutal } from './tokens';

/** One navigation policy for identities, including closing any parent sheet. */
export function ProfileLink({ userId, name, children, onNavigate, style }: PropsWithChildren<{
  userId: string; name: string; onNavigate?: () => void; style?: StyleProp<ViewStyle>;
}>) {
  const router = useRouter();
  const { state } = useAuth();
  return <Pressable accessibilityRole="button" accessibilityLabel={'View ' + name + "'s profile"}
    style={({ pressed }) => [{ minHeight: brutal.touchTarget, justifyContent: 'center', opacity: pressed ? 0.65 : 1 }, style]}
    onPress={() => {
      onNavigate?.();
      if (userId === state.user?.id) router.push('/profile');
      else router.push({ pathname: '/person', params: { id: userId } });
    }}>{children}</Pressable>;
}
