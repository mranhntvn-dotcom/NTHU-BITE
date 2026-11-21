/** Ids present in `next` but not in `previous`; `null` previous (first load) yields none, so nothing animates. */
export function newMemberIds(previous: readonly string[] | null, next: readonly string[]): string[] {
  if (!previous) return [];
  const known = new Set(previous);
  return next.filter(id => !known.has(id));
}
