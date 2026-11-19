import { useRouter } from 'expo-router';
import { View } from 'react-native';
import { useNotifications } from '../notifications/NotificationProvider';
import { IconButton } from './ui';
import { UnreadBadge } from './UnreadBadge';

export function NotificationBell() {
  const { summary } = useNotifications();
  const router = useRouter();
  // alignSelf: in the desktop rail the wrapper would stretch and push the badge to the far edge.
  return <View style={{ alignSelf: 'flex-start' }}><IconButton name="notifications-outline" title={'Notifications, ' + summary.total + ' unread'}
    onPress={() => router.push('/notifications')} /><UnreadBadge count={summary.total} /></View>;
}
