export type BannerSize = { width: number; height: number };

/** Cover the box, center horizontally and align the requested vertical crop. */
export function bannerCoverLayout(box: BannerSize, media: BannerSize, focusY: number) {
  if (box.width <= 0 || box.height <= 0 || media.width <= 0 || media.height <= 0) return null;
  const scale = Math.max(box.width / media.width, box.height / media.height);
  const width = media.width * scale;
  const height = media.height * scale;
  return {
    position: 'absolute' as const, width, height,
    left: (box.width - width) / 2,
    top: -(height - box.height) * Math.max(0, Math.min(100, focusY)) / 100 || 0,
  };
}

/** Moving media upward reveals its lower portion; no overflow means no movement. */
export function draggedBannerFocus(start: number, dy: number, overflow: number) {
  return overflow > 0 ? Math.round(Math.max(0, Math.min(100, start - dy / overflow * 100))) : start;
}
