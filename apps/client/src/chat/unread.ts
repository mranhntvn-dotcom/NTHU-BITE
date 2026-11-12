import { useEffect, useState } from 'react';
import { useAuth } from '../auth/AuthProvider';

type Counts = { messages: number; requests: number };
let counts: Counts = { messages: 0, requests: 0 };
const listeners = new Set<(value: Counts) => void>();
let fetcher: (() => Promise<Counts>) | null = null;
let timer: ReturnType<typeof setInterval> | undefined;

/** Ask the server now (after reading or sending) instead of waiting for the next poll. */
export function refreshChatUnread() {
  if (!fetcher) return;
  fetcher().then(next => {
    if (next.messages === counts.messages && next.requests === counts.requests) return;
    counts = next; listeners.forEach(listener => listener(counts));
  }, () => { /* offline: keep the last count */ });
}

/** Unread messages and pending requests for the Chat badges; one shared 20 s poll for the whole app. */
export function useChatUnread() {
  const { api, state } = useAuth();
  const [value, setValue] = useState(counts);
  const signedIn = state.phase === 'authenticated';
  useEffect(() => {
    if (!signedIn) return;
    fetcher = () => api.chatUnread();
    listeners.add(setValue);
    if (listeners.size === 1) { refreshChatUnread(); timer = setInterval(refreshChatUnread, 20000); }
    return () => { listeners.delete(setValue); if (listeners.size === 0) clearInterval(timer); };
  }, [api, signedIn]);
  return value;
}
