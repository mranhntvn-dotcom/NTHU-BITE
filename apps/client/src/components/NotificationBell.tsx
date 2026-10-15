import { useRouter } from 'expo-router';
import { View } from 'react-native';
import { useNotifications } from '../notifications/NotificationProvider';
import { IconButton } from './ui';
import { UnreadBadge } from './UnreadBadge';

export function NotificationBell() {
  const { summary } = useNotifications();
  const router = useRouter();
  return <View><IconButton name="notifications-outline" title={'Notifications, ' + summary.total + ' unread'}
    onPress={() => router.push('/notifications')} /><UnreadBadge count={summary.total} /></View>;
}
