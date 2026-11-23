/** BITE Vision: photo -> up to three catalog dish guesses. Calories always come from the catalog. */
export type VisionCandidate = {
  dish_id: number; name: string; venue: string; price_twd: number; kcal: number | null; confidence: number;
};
export type VisionResult = { status: 'ok' | 'unsure'; candidates: VisionCandidate[]; model_version: string };

export type ReceiptItem = {
  name: string; name_en: string | null; qty: number; price_twd: number; candidates: VisionCandidate[];
};
export type ReceiptResult = {
  status: 'ok' | 'unreadable'; store: string | null; total_twd: number | null; items: ReceiptItem[]; provider: string;
};

type Request = <T>(path: string, init?: RequestInit, protectedRequest?: boolean, format?: 'json', timeoutMs?: number) => Promise<T>;

export function createVisionApi(request: Request) {
  return {
    recognizeFood: (image_base64: string, signal?: AbortSignal) => request<VisionResult>('/vision/recognize', {
      method: 'POST', body: JSON.stringify({ image_base64 }), signal,
    }),
    // The server allows 100 s for agy after the photo arrives. Leave room for the upload.
    readReceipt: (image_base64: string, signal?: AbortSignal) => request<ReceiptResult>('/vision/receipt', {
      method: 'POST', body: JSON.stringify({ image_base64 }), signal,
    }, true, 'json', 130_000),
  };
}
