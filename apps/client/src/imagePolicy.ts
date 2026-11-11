export const MAX_IMAGE_BYTES = 5_000_000;

/** Base64 padding matters at the exact 5 MB boundary. */
export function imageFitsUpload(base64: string | null | undefined): base64 is string {
  if (!base64) return false;
  const padding = base64.endsWith('==') ? 2 : base64.endsWith('=') ? 1 : 0;
  return base64.length % 4 === 0 && (base64.length / 4) * 3 - padding <= MAX_IMAGE_BYTES;
}
