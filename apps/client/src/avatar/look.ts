import { useCallback, useEffect } from 'react';
import type { WardrobeCatalog } from '../api/character';
import { isV3Catalog } from './resolveLook';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';

export { DEFAULT_LOOK, SLIDERS, heightFromCm, heightScale, isV3Catalog, resolveLook, tintColor } from './resolveLook';
export type { Look, LookPose } from './resolveLook';

let cached: { api: unknown; promise: Promise<WardrobeCatalog> } | null = null;
/** One catalog request per session; shared by Profile, person pages and lobbies. */
export function useWardrobeCatalog() {
  const { api } = useAuth();
  const resource = useResource(useCallback(() => {
    if (!cached || cached.api !== api) {
      const promise = api.wardrobe();
      cached = { api, promise };
      promise.catch(() => { if (cached?.promise === promise) cached = null; });
    }
    return cached.promise;
  }, [api]));
  const stale = resource.data !== null && !isV3Catalog(resource.data);
  const { reload } = resource;
  // A non-v3 catalog (older server, or state kept across a hot reload) is dropped and fetched again.
  useEffect(() => { if (stale) { cached = null; reload(); } }, [stale]); // eslint-disable-line react-hooks/exhaustive-deps
  return { ...resource, data: stale ? null : resource.data };
}
