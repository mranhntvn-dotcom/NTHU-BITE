const TAIPEI_OFFSET_MS = 8 * 60 * 60 * 1000;

/** Parse the user's Taiwan wall time without normalizing impossible calendar dates. */
export function parseTaipeiMealTime(value: string): number | null {
  if (!/^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$/.test(value)) return null;
  const timestamp = Date.parse(value.replace(' ', 'T') + ':00+08:00');
  if (!Number.isFinite(timestamp)) return null;
  const roundTrip = new Date(timestamp + TAIPEI_OFFSET_MS).toISOString().slice(0, 16).replace('T', ' ');
  return roundTrip === value ? timestamp : null;
}

/** Display guidance only: the server authorizes attendance using its own clock. */
export function attendanceWindow(scheduledAt: number | null | undefined, now = Date.now()) {
  if (!scheduledAt || now < scheduledAt * 1000) return 'upcoming';
  return now <= (scheduledAt + 86400) * 1000 ? 'open' : 'closed';
}
