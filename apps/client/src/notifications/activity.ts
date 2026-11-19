import type { Activity } from '../api/types.ts';

const messages: Record<string, string> = {
  friend_request: 'sent you a request to connect', friend_accepted: 'accepted your friend request. You follow each other now',
  table_invite: 'invited you to a table', message_request: 'sent you a message request',
  message_accepted: 'accepted your message request',
  reconnection: 'would like to reconnect and follow each other',
  match: 'matched with you', message: 'sent a message', group_invite: 'invited you to a group',
  follow_approved: 'approved your follow request',
  follow: 'started following you', like: 'liked your post', comment: 'commented on your post',
  meal_invite: 'invited you to a meal', meal_accepted: 'accepted your meal invitation',
  meal_gps: 'confirmed at the canteen', meal_photo: 'sent their meal photo',
  meal_completed: 'completed your shared meal', memory: 'added a shared memory',
  venue_request: 'proposed a different canteen', venue_accepted: 'accepted the new canteen',
  venue_declined: 'declined the canteen change',
};

export function activityText(item: Activity) {
  return item.actor_name + ' ' + (messages[item.kind] ?? 'shared an update');
}

export function sameActivityTarget(item: Pick<Activity, 'target_type' | 'target_id'>, targetType: string, targetId: string) {
  return item.target_type === targetType && item.target_id === targetId;
}

export function activityDestination(item: Activity) {
  if (item.target_type === 'party') return { pathname: '/together' as const, params: { tableId: item.target_id } };
  if (item.target_type === 'reconnection') return { pathname: '/together' as const, params: { section: 'friends' } };
  if (item.target_type === 'conversation') return { pathname: '/chat' as const, params: { id: item.target_id } };
  if (item.target_type === 'group') return { pathname: '/together' as const, params: { section: 'groups' } };
  if (item.target_type === 'post') return { pathname: '/post' as const,
    params: { id: item.target_id, commentId: item.detail_id ?? '' } };
  if (item.target_type === 'session') return { pathname: '/together' as const,
    params: { sessionId: item.target_id, notificationId: String(item.id) } };
  return { pathname: '/social' as const, params: { connections: item.kind === 'friend_request' ? 'incoming' :
    item.kind === 'follow' ? 'followers' : 'friends', personId: item.target_id, notificationId: String(item.id) } };
}
