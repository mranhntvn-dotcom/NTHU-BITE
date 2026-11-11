/** Taiwan-time formatting shared by Table views. */
const TAIPEI = 8 * 3600000;
export const localDay = (offset = 0, now = Date.now()) => new Date(now + TAIPEI + offset * 86400000).toISOString().slice(0, 10);
export const suggestedTime = (now = Date.now()) => new Date(Math.ceil((now + 30 * 60000) / 1800000) * 1800000 + TAIPEI).toISOString().slice(0, 16);
export const dateLabel = (date: string) => new Date(date + 'T12:00:00+08:00').toLocaleDateString('en-US', { timeZone: 'Asia/Taipei', weekday: 'short', month: 'short', day: 'numeric' });
export const mealTime = (seconds: number) => new Date(seconds * 1000).toLocaleString('en-US', { timeZone: 'Asia/Taipei', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });

/** Short relative hint such as "in 45 min", "in 3 h", "started 20 min ago". */
export function relativeTime(seconds: number, now = Date.now()) {
  const minutes = Math.round((seconds * 1000 - now) / 60000);
  const span = Math.abs(minutes);
  const text = span < 60 ? `${Math.max(1, span)} min` : span < 48 * 60 ? `${Math.round(span / 60)} h` : `${Math.round(span / 1440)} days`;
  return minutes >= 0 ? 'in ' + text : 'started ' + text + ' ago';
}

/** "Today 12:00", "Tomorrow 18:30" or "Wed, Nov 12 · 12:00" in Taiwan time. */
export function dayAndTime(seconds: number, now = Date.now()) {
  const local = new Date(seconds * 1000 + TAIPEI).toISOString();
  const day = local.slice(0, 10); const clock = local.slice(11, 16);
  if (day === localDay(0, now)) return 'Today ' + clock;
  if (day === localDay(1, now)) return 'Tomorrow ' + clock;
  return dateLabel(day) + ' · ' + clock;
}
