import { useEffect, useState } from 'react';
import { ApiError } from '../api/client.ts';

export function useResource<T>(load: (signal: AbortSignal) => Promise<T>,
  { revision = 0, retainData = false, minDelayMs = 0 }:
  { revision?: number; retainData?: boolean; minDelayMs?: number } = {}) {
  const [attempt, setAttempt] = useState(0);
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [version, setVersion] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    if (!retainData) setData(null);
    setError(null);
    setLoading(true);
    // A short floor on loading keeps fast local responses from flashing the layout.
    const floor = minDelayMs > 0 ? new Promise(resolve => setTimeout(resolve, minDelayMs)) : null;
    Promise.all([load(controller.signal), floor]).then(([result]) => {
      if (!controller.signal.aborted) { setData(result); setVersion(value => value + 1); }
    }).catch(reason => {
      if (!controller.signal.aborted) {
        setError(reason instanceof ApiError ? reason.message : 'Could not load this page.');
      }
    }).finally(() => {
      if (!controller.signal.aborted) setLoading(false);
    });
    return () => controller.abort();
  }, [load, attempt, revision, retainData, minDelayMs]);
  return { data, error, loading, version, reload: () => setAttempt(value => value + 1) };
}
