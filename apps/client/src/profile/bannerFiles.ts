import { File, Paths } from 'expo-file-system';
async function dataUrl(blob: Blob) {
  return new Promise<string>((resolve, reject) => {
    const reader = new FileReader(); reader.onload = () => resolve(String(reader.result)); reader.onerror = () => reject(new Error('Could not read this banner')); reader.readAsDataURL(blob);
  });
}
export async function blobSource(blob: Blob, video: boolean) {
  const data = await dataUrl(blob);
  if (!video) return { uri: data, dispose: () => {} };
  const file = new File(Paths.cache, 'bite-banner-' + Date.now() + '-' + Math.random().toString(36).slice(2) + '.mp4');
  file.create();
  file.write(data.split(',')[1], { encoding: 'base64' });
  return { uri: file.uri, dispose: () => { if (file.exists) file.delete(); } };
}
/**
 * Reads a picked banner as base64. expo-file-system's File API can refuse picker copies it does not consider
 * in scope (Expo Go on Android: "Missing 'READ' permission"), so fall back to fetch + FileReader.
 */
export async function fileBase64(uri: string, _file?: unknown) {
  try { return await new File(uri).base64(); }
  catch {
    const blob = await (await fetch(uri)).blob();
    return (await dataUrl(blob)).split(',')[1];
  }
}
