/** "closes in 1 h 20 min" for a table chat. */
export function closesIn(expiresAt: number, now = Date.now()) {
  const minutes = Math.max(0, Math.round((expiresAt * 1000 - now) / 60000));
  if (minutes < 60) return `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  return hours >= 24 ? `${Math.round(hours / 24)} days` : `${hours} h ${minutes % 60} min`;
}
