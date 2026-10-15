import { Platform } from 'react-native';
import * as Location from 'expo-location';
import type { LocationInput } from './api/types.ts';

/** One foreground reading only; no watcher, persistence or client timestamp. */
export async function requestLocation(): Promise<LocationInput> {
  if (Platform.OS !== 'web') {
    const permission = await Location.requestForegroundPermissionsAsync();
    if (!permission.granted) throw new Error('Allow location access to confirm at the canteen.');
    const result = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.High });
    if (result.coords.accuracy === null || result.coords.accuracy > 50) {
      throw new Error('GPS accuracy must be within 50 metres. Move nearer a window and retry.');
    }
    return { latitude: result.coords.latitude, longitude: result.coords.longitude, accuracy: result.coords.accuracy };
  }
  if (typeof navigator === 'undefined' || !navigator.geolocation) {
    throw new Error('Location is unavailable. Use a supported browser over HTTPS or the mobile app.');
  }
  return await new Promise((resolve, reject) => {
    navigator.geolocation.getCurrentPosition(position => {
      if (position.coords.accuracy > 50) {
        reject(new Error('GPS accuracy is over 50 metres. Move nearer a window and retry.'));
        return;
      }
      resolve({ latitude: position.coords.latitude, longitude: position.coords.longitude,
        accuracy: position.coords.accuracy });
    }, () => reject(new Error('Location permission or GPS is unavailable. Enable it and retry.')),
    { enableHighAccuracy: true, maximumAge: 0, timeout: 10000 });
  });
}
