// Pure tutorial rules: no React Native import, so node --test can load this file.

export type TutorialTab = 'index' | 'planner' | 'social' | 'together' | 'profile';
/** Index of the current step, or 'done'. `null` means this account never started the tutorial. */
export type Progress = number | 'done' | null;

/**
 * One tap per step. A step advances when the screen reports its id (event), when the user reaches `goTo` (tab),
 * or when the user presses `next` (reading steps). `sheet` steps live inside an open sheet; if that sheet is
 * closed early, `reopen` points back at the control that opens it again.
 */
export type TutorialStep = {
  id: string; stop: string; title: string; body: string;
  target: string | null; tab?: TutorialTab; goTo?: TutorialTab; next?: string; optional?: boolean;
  sheet?: boolean; compact?: boolean; reopen?: { target: string; body: string };
};

export const TAB_LABEL: Record<TutorialTab, string> = {
  index: 'Discover', planner: 'Planner', social: 'Feed', together: 'Table', profile: 'Profile',
};

const goTo = (tab: TutorialTab, body: string): TutorialStep =>
  ({ id: 'go-' + tab, stop: TAB_LABEL[tab], goTo: tab, target: 'tab:' + tab, title: `Open ${TAB_LABEL[tab]}`, body });
const reopenPlan = { target: 'planner-build', body: 'The plan builder closed. Tap Build a plan to open it again.' };

export const STEPS = [
  { id: 'welcome', stop: 'Welcome', target: null, next: 'Start', title: 'Welcome to NTHU BITE',
    body: 'A quick tour in 5 stops: find a dish, plan your day, ask the campus, eat together and set up your profile. About two minutes. You do every step yourself.' },

  { id: 'bibi-ask', stop: 'Discover', tab: 'index', target: 'bibi', title: 'Ask Bibi',
    body: 'Type what you feel like and your budget, then tap the arrow. No idea? Tap one of the idea chips.' },
  { id: 'bibi-dish', stop: 'Discover', tab: 'index', target: 'bibi-dish', title: 'Open a dish',
    body: 'Bibi only picks real dishes from the campus menu. Tap the first one to see its receipt.' },
  { id: 'dish-close', compact: true, stop: 'Discover', tab: 'index', sheet: true, target: 'sheet-close', title: 'Read the receipt',
    body: 'Price, stall and canteen at a glance. Tap ✕ to continue.' },

  goTo('planner', 'Next, plan a whole day of meals. Tap Planner.'),
  { id: 'plan-open', stop: 'Planner', tab: 'planner', target: 'planner-build', title: 'Build a plan',
    body: 'Tap Build a plan to open the plan builder.' },
  { id: 'plan-budget', stop: 'Planner', tab: 'planner', sheet: true, reopen: reopenPlan, target: 'plan-budget', next: 'Next',
    title: 'Set a budget', body: 'This is the total for the day. NT$ 200 is a good start. Use − and + to change it.' },
  { id: 'plan-print', stop: 'Planner', tab: 'planner', sheet: true, reopen: reopenPlan, target: 'plan-print',
    title: 'Get options', body: 'Tap Print plan options. Bibi builds plans from today’s menu that fit your budget.' },
  { id: 'plan-save', stop: 'Planner', tab: 'planner', sheet: true, reopen: reopenPlan, target: 'plan-save',
    title: 'Save a plan', body: 'Each receipt is one plan. Tap Save on the first one to put it on today.' },
  { id: 'plan-done', stop: 'Planner', tab: 'planner', target: 'planner-saved', next: 'Next', title: 'Your day plan',
    body: 'This is today’s plan. Re-plan anytime, or repeat it tomorrow.' },

  goTo('social', 'Now see what the campus is eating. Tap Feed.'),
  { id: 'feed-open', stop: 'Feed', tab: 'social', target: 'feed-ask', title: 'Ask the campus',
    body: 'Tap Ask the campus to write a post for everyone on campus.' },
  { id: 'feed-close', compact: true, stop: 'Feed', tab: 'social', sheet: true, target: 'sheet-close', title: 'Write a post',
    body: 'Share a meal story, ask a question or run a poll here. No need to post now. Tap ✕ to continue.' },

  goTo('together', 'Want company for lunch? Tap Table.'),
  { id: 'table-open', stop: 'Table', tab: 'together', target: 'table-create', title: 'Open a table',
    body: 'Tap Open a table (the + button on phones) to invite people to a meal.' },
  { id: 'table-close', compact: true, stop: 'Table', tab: 'together', sheet: true, target: 'sheet-close', title: 'Set up a table',
    body: 'Choose a time, a canteen and seats here. Friends join with a room code. Tap ✕ to continue.' },

  goTo('profile', 'Last stop: your profile. Tap Profile.'),
  { id: 'profile-open', stop: 'Profile', tab: 'profile', target: 'profile-options', title: 'Profile options',
    body: 'Tap ⋯ to open your profile options.' },
  { id: 'profile-edit', stop: 'Profile', tab: 'profile', sheet: true, reopen: { target: 'profile-options', body: 'Tap ⋯ to open your profile options again.' },
    target: 'profile-edit', title: 'Edit profile', body: 'Tap Edit profile.' },
  { id: 'profile-bio', stop: 'Profile', tab: 'profile', sheet: true, optional: true, target: 'profile-bio', title: 'Say hi',
    body: 'Add a short bio so people know who you are, then tap Save profile. Or do it later.' },

  { id: 'finish', stop: 'Done', target: null, next: 'Finish', title: 'You’re all set',
    body: 'You can replay this tutorial anytime in Profile → ⋯ → Settings.' },
] as const satisfies readonly TutorialStep[];

export type StepId = (typeof STEPS)[number]['id'];
const step = (index: number): TutorialStep => STEPS[index];

export function storageKey(userId: string): string {
  // SecureStore keys allow only letters, digits, ".", "-" and "_".
  return 'nthu-bite.tutorial.v1.' + userId.replace(/[^A-Za-z0-9._-]/g, '_');
}

/** A reload resumes at the start of the stop: sheets and Bibi results do not survive it. */
export function parseProgress(value: string | null | undefined): Progress {
  if (value === 'done') return 'done';
  if (value == null || !/^\d+$/.test(value)) return null;
  let index = Number(value);
  if (index >= STEPS.length) return 'done';
  while (index > 0 && step(index - 1).stop === step(index).stop) index -= 1;
  return index;
}

export function serializeProgress(progress: Exclude<Progress, null>): string {
  return String(progress);
}

/** Moves on only when the event is the current step; out-of-order actions are ignored. */
export function advance(progress: Progress, event: StepId): Progress {
  if (typeof progress !== 'number' || STEPS[progress]?.id !== event) return progress;
  return progress + 1 < STEPS.length ? progress + 1 : 'done';
}

/** Where the user must tap now. `sheetOpen` says whether a guided sheet is on screen. */
export function activeTarget(progress: Progress, currentTab: string | null, sheetOpen = false): string | null {
  if (typeof progress !== 'number') return null;
  const s = step(progress);
  if (s.sheet && sheetOpen) return s.target;
  if (s.goTo) return s.target;
  if (s.tab && currentTab !== s.tab) return 'tab:' + s.tab;
  return s.sheet ? s.reopen?.target ?? null : s.target;
}

/** The card text for the same situation as activeTarget. */
export function cardBody(progress: number, currentTab: string | null, sheetOpen = false): string {
  const s = step(progress);
  if ((s.sheet && sheetOpen) || s.goTo) return s.body;
  if (s.tab && currentTab !== s.tab) return `Go back to the ${TAB_LABEL[s.tab]} tab to continue.`;
  return s.sheet ? s.reopen?.body ?? s.body : s.body;
}

/** Position inside the current stop: Planner, step 2 of 6 → { stop: 'Planner', index: 2, count: 6 }. */
export function stopPosition(progress: number): { stop: string; index: number; count: number } {
  const s = step(progress);
  const inStop = STEPS.map((item, index) => ({ item, index })).filter(({ item }) => item.stop === s.stop);
  return { stop: s.stop, index: inStop.findIndex(({ index }) => index === progress) + 1, count: inStop.length };
}

/** The tab stops, in order, for the welcome card. */
export const TOUR_STOPS: readonly string[] = Object.values(TAB_LABEL);

/** Expo Router pathname → tab route name. */
export function tabFromPath(path: string): string | null {
  if (path === '/' || path === '/index') return 'index';
  const name = path.split('/')[1];
  return name in TAB_LABEL ? name : null;
}

export type Rect = { x: number; y: number; width: number; height: number };
export type Edges = { x: number; y: number; right: number; bottom: number };
export type CardPlacement = { left: number; top: number; arrow: 'top' | 'bottom' | null; arrowX: number };

const clamp = (value: number, min: number, max: number) => Math.min(Math.max(value, min), Math.max(min, max));

/**
 * Puts the card right next to the highlighted control, below it when it fits, else above, with the arrow
 * pointing at it. A control too tall for either side gets the card on its roomier half, with no arrow.
 * Without a control the card sits at `fallbackTop` (or the vertical center when that is null).
 */
export function placeCard(hole: Edges | null, bounds: { width: number; height: number },
  card: { width: number; height: number }, fallbackTop: number | null, gap = 14, margin = 12): CardPlacement {
  const centered = { left: (bounds.width - card.width) / 2, arrow: null, arrowX: 0 };
  if (!hole) return { ...centered, top: fallbackTop ?? (bounds.height - card.height) / 2 };
  const middle = (hole.x + hole.right) / 2;
  const left = clamp(middle - card.width / 2, margin, bounds.width - card.width - margin);
  const arrowX = clamp(middle - left, 24, card.width - 24);
  const below = hole.bottom + gap, above = hole.y - gap - card.height;
  if (below + card.height <= bounds.height - margin) return { left, top: below, arrow: 'top', arrowX };
  if (above >= margin) return { left, top: above, arrow: 'bottom', arrowX };
  const roomBelow = bounds.height - hole.bottom, roomAbove = hole.y;
  return { left, top: roomBelow > roomAbove ? bounds.height - card.height - margin : margin, arrow: null, arrowX };
}

/** The part of the target inside the overlay, or null when too little shows to tap. */
export function visibleHole(target: Rect | null, bounds: Rect, min = 24): Rect | null {
  if (!target) return null;
  const x = Math.max(target.x, bounds.x), y = Math.max(target.y, bounds.y);
  const right = Math.min(target.x + target.width, bounds.x + bounds.width);
  const bottom = Math.min(target.y + target.height, bounds.y + bounds.height);
  if (right - x < min || bottom - y < min) return null;
  return { x: x - bounds.x, y: y - bounds.y, width: right - x, height: bottom - y };
}
