/** BITE Vision: photo -> up to three catalog dish guesses. Calories always come from the catalog. */
export type VisionCandidate = {
  dish_id: number; name: string; venue: string; price_twd: number; kcal: number | null; confidence: number;
};
export type VisionResult = { status: 'ok' | 'unsure'; candidates: VisionCandidate[]; model_version: string };

type Request = <T>(path: string, init?: RequestInit) => Promise<T>;

export function createVisionApi(request: Request) {
  return {
    recognizeFood: (image_base64: string, signal?: AbortSignal) => request<VisionResult>('/vision/recognize', {
      method: 'POST', body: JSON.stringify({ image_base64 }), signal,
    }),
  };
}
