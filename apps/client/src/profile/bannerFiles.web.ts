export async function blobSource(blob: Blob, _video: boolean) {
  const uri = URL.createObjectURL(blob);
  return { uri, dispose: () => URL.revokeObjectURL(uri) };
}
export async function fileBase64(uri: string, file?: File) {
  const blob = file ?? await (await fetch(uri)).blob();
  return new Promise<string>((resolve, reject) => {
    const reader = new FileReader(); reader.onload = () => resolve(String(reader.result).split(',')[1]); reader.onerror = () => reject(new Error('Could not read the selected banner')); reader.readAsDataURL(blob);
  });
}
