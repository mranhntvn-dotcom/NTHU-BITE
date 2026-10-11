import { Platform } from 'react-native';
import type { LocationInput } from './api/types.ts';

/** One foreground reading only; no watcher, persistence or client timestamp. */
export async function requestLocation(): Promise<LocationInput> {
  if (Platform.OS !== 'web' || typeof navigator === 'undefined' || !navigator.geolocation) {
    throw new Error('GPS is unavailable on this device. Use manual confirmation.');
  }
  return await new Promise((resolve, reject) => {
    navigator.geolocation.getCurrentPosition(position => {
      if (position.coords.accuracy > 50) {
        reject(new Error('GPS accuracy is over 50 metres. Try again or confirm manually.'));
        return;
      }
      resolve({ latitude: position.coords.latitude, longitude: position.coords.longitude,
        accuracy: position.coords.accuracy });
    }, () => reject(new Error('Location permission or GPS is unavailable. Confirm manually.')),
    { enableHighAccuracy: true, maximumAge: 0, timeout: 10000 });
  });
}
