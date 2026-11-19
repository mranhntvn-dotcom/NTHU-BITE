import { ApiError } from './api/client.ts';
import type { Audience } from './api/types.ts';

export type PhotoBoothPayload = {
  purpose: 'blog'; caption: string; visibility: Audience;
  image_base64: string; capture_ticket?: string; photo_source: 'camera' | 'upload';
};

/** A capture ticket deduplicates on the server, so ambiguous retries must keep its original consent. */
export function createPhotoBoothPublisher<T>(publish: (payload: PhotoBoothPayload) => Promise<T>) {
  let attempt: Readonly<PhotoBoothPayload> | null = null;
  let uncertain = false;
  return {
    pendingAttempt: () => attempt,
    async publish(draft: PhotoBoothPayload) {
      const payload = attempt ?? Object.freeze({ ...draft });
      attempt = payload;
      try {
        const result = await publish(payload);
        attempt = null; uncertain = false;
        return result;
      } catch (error) {
        const rejected = error instanceof ApiError && error.status >= 400 && error.status < 500;
        // A first validation/expiry rejection allows a fresh capture. Once any
        // result is ambiguous, even a later 4xx cannot prove the first request
        // did not commit; preserve its consent until a successful recovery.
        if (rejected && !uncertain) attempt = null;
        else uncertain = true;
        throw error;
      }
    },
  };
}
