import { Redirect, useLocalSearchParams } from 'expo-router';
import { Platform, useWindowDimensions } from 'react-native';
import { ChatView } from '../src/chat/ChatView';
import { CLUB_RAIL_BREAKPOINT } from '../src/components/BiteTabBar';

/** Phones open a chat full screen; wide web opens it inside the two-pane Chat tab. */
export default function ChatScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { width } = useWindowDimensions();
  if (Platform.OS === 'web' && width >= CLUB_RAIL_BREAKPOINT && id) return <Redirect href={{ pathname: '/inbox', params: { id } }} />;
  return <ChatView id={id} />;
}
