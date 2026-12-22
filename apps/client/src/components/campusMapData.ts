export type MapLandmark = {
  id: string;
  label: string;
  sublabel?: string;
  /** Center position as percentage of map stage width/height. */
  xPct: number;
  yPct: number;
  kind: 'lake' | 'building' | 'canteen';
  canteenId?: number;
  fallbackName?: string;
  fallbackArea?: string;
};

/**
 * Spatial layout calibrated to the illustrated NTHU campus base artwork (16:9) around Cheng Kung Lake:
 * - Xiao Chi Bu (1001) occupies the westernmost dining building (housing McDonald's & 8 stalls).
 * - Old Auditorium sits centrally west of Cheng Kung Lake across the lakeside path.
 * - Shuimu (1002) sits along the south-west avenue below Old Auditorium and the lake.
 * - Fengyun (1003) sits at the south edge of Cheng Kung Lake, directly southeast of Shuimu.
 */
export const CAMPUS_LANDMARKS: readonly MapLandmark[] = [
  {
    id: 'cheng-kung-lake',
    label: 'Cheng Kung Lake',
    sublabel: '成功湖',
    xPct: 57,
    yPct: 36,
    kind: 'lake',
  },
  {
    id: 'old-auditorium',
    label: 'Old Auditorium',
    xPct: 46.5,
    yPct: 50,
    kind: 'building',
  },
  {
    id: 'xiao-chi-bu',
    label: 'Xiao Chi Bu · 小吃部',
    xPct: 19.5,
    yPct: 51.5,
    kind: 'canteen',
    canteenId: 1001,
    fallbackName: 'Xiao Chi Bu · 小吃部',
    fallbackArea: 'NTHU Main Campus',
  },
  {
    id: 'shuimu',
    label: 'Shuimu · 水木餐廳',
    xPct: 39,
    yPct: 66.5,
    kind: 'canteen',
    canteenId: 1002,
    fallbackName: 'Shuimu · 水木餐廳',
    fallbackArea: 'NTHU Main Campus',
  },
  {
    id: 'fengyun',
    label: 'Fengyun · 風雲樓',
    xPct: 47.5,
    yPct: 78.5,
    kind: 'canteen',
    canteenId: 1003,
    fallbackName: 'Fengyun · 風雲樓',
    fallbackArea: 'NTHU Main Campus',
  },
] as const;

export const CANTEEN_PINS = CAMPUS_LANDMARKS.filter(
  (item): item is MapLandmark & { canteenId: number } => item.kind === 'canteen' && item.canteenId !== undefined
);

export function formatShopSummary(shopNames: string[], maxVisible = 3): string {
  if (shopNames.length === 0) return 'Campus dining hall';
  if (shopNames.length <= maxVisible) return shopNames.join(' · ');
  const shown = shopNames.slice(0, maxVisible).join(' · ');
  return `${shown} +${shopNames.length - maxVisible} more`;
}
