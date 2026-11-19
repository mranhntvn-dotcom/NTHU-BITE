import { Redirect, useLocalSearchParams } from 'expo-router';
import { Platform, useWindowDimensions } from 'react-native';
import { ChatView } from '../src/chat/ChatView';
import { CLUB_RAIL_BREAKPOINT } from '../src/components/BiteTabBar';
import { useSeenConversation } from '../src/notifications/useSeenNotifications';

/** Phones open a chat full screen; wide web opens it inside the two-pane Chat tab. */
export default function ChatScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { width } = useWindowDimensions();
  useSeenConversation(Platform.OS === 'web' && width >= CLUB_RAIL_BREAKPOINT ? undefined : id);
  if (Platform.OS === 'web' && width >= CLUB_RAIL_BREAKPOINT && id) return <Redirect href={{ pathname: '/inbox', params: { id } }} />;
  return <ChatView id={id} />;
}
