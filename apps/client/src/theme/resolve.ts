/** Pure theme rules, kept free of React Native imports so node:test can cover them. */
export type ThemePreference = 'auto' | 'day' | 'night';

export const NIGHT_START_HOUR = 18;
export const NIGHT_END_HOUR = 5;

/** Hour of day in Asia/Taipei (UTC+8, no daylight saving). */
export function taipeiHour(now: Date) {
  return (now.getUTCHours() + 8) % 24;
}

export function resolveTheme(preference: ThemePreference, now: Date): 'day' | 'night' {
  if (preference !== 'auto') return preference;
  const hour = taipeiHour(now);
  return hour >= NIGHT_START_HOUR || hour < NIGHT_END_HOUR ? 'night' : 'day';
}
