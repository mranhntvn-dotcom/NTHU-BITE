import { useEffect, useState } from 'react';
import { ApiError } from '../api/client.ts';

export function useResource<T>(load: (signal: AbortSignal) => Promise<T>,
  { revision = 0, retainData = false }: { revision?: number; retainData?: boolean } = {}) {
  const [attempt, setAttempt] = useState(0);
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    const controller = new AbortController();
    if (!retainData) setData(null);
    setError(null);
    setLoading(true);
    load(controller.signal).then(result => {
      if (!controller.signal.aborted) setData(result);
    }).catch(reason => {
      if (!controller.signal.aborted) {
        setError(reason instanceof ApiError ? reason.message : 'Could not load this page.');
      }
    }).finally(() => {
      if (!controller.signal.aborted) setLoading(false);
    });
    return () => controller.abort();
  }, [load, attempt, revision, retainData]);
  return { data, error, loading, reload: () => setAttempt(value => value + 1) };
}
