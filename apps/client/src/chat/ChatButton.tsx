import { useRouter } from 'expo-router';
import { Platform, View, useWindowDimensions } from 'react-native';
import { CLUB_RAIL_BREAKPOINT } from '../components/BiteTabBar';
import { IconButton } from '../components/ui';
import { UnreadBadge } from '../components/UnreadBadge';
import { useChatUnread } from './unread';

/** Header chat bubble with the unread count. Hidden where the desktop rail already shows Chat. */
export function ChatButton() {
  const router = useRouter(); const { width } = useWindowDimensions();
  const unread = useChatUnread();
  if (Platform.OS === 'web' && width >= CLUB_RAIL_BREAKPOINT) return null;
  const count = unread.messages + unread.requests;
  return <View>
    <IconButton title={count ? `Chat, ${count} unread` : 'Chat'} name="chatbubble-ellipses-outline" onPress={() => router.push('/inbox')} />
    <UnreadBadge count={count} />
  </View>;
}
