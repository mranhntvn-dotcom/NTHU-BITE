import { useFocusEffect } from 'expo-router';
import { useCallback } from 'react';
import { useAuth } from '../auth/AuthProvider';
import { useNotifications } from './NotificationProvider';

export function useSeenNotifications(targetType: string, targetId?: string) {
  const { markTarget } = useNotifications();
  useFocusEffect(useCallback(() => {
    if (targetId) void markTarget(targetType, targetId);
  }, [markTarget, targetType, targetId]));
}

export function useSeenConversation(id?: string) {
  const { api } = useAuth();
  const { markTarget } = useNotifications();
  useFocusEffect(useCallback(() => {
    if (!id) return;
    let focused = true;
    void api.conversation(id).then(conversation => {
      if (focused && conversation.id === id) return markTarget('conversation', id);
    }).catch(() => undefined);
    return () => { focused = false; };
  }, [api, id, markTarget]));
}
