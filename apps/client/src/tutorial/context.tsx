// Context and the target wrapper only, with no import from components/ui, so BiteSheet can use them without a require cycle.
import { createContext, useContext, useEffect, useRef } from 'react';
import type { PropsWithChildren, ReactNode } from 'react';
import { Platform, View } from 'react-native';
import type { ViewInstance, ViewStyle } from 'react-native';
import { useReducedMotion } from 'react-native-reanimated';
import { ScrollArea } from '../components/scrollArea';
import type { Progress, Rect, StepId } from './steps.ts';
import type { TipId } from './tips.ts';

export type TutorialContextValue = {
  progress: Progress; tab: string | null; sheetOpen: boolean; target: string | null; rect: Rect | null;
  setRect: (id: string, rect: Rect | null) => void;
  /** A guided sheet mounts (+1) or unmounts (-1). */
  trackSheet: (delta: 1 | -1) => void;
  complete: (event: StepId) => void;
  /** Starts the tutorial for an account that was just created. */
  begin: (userId: string) => void;
  replay: () => void;
  finish: () => void;
  /** The tip on screen now (at most one), if any. */
  tip: TipId | null;
  /** A focused place asks for its tip; the returned function withdraws the request. */
  requestTip: (id: TipId, inSheet?: boolean) => () => void;
  dismissTip: (id: TipId) => void;
};
export const TutorialContext = createContext<TutorialContextValue | null>(null);
const idle: TutorialContextValue = {
  progress: null, tab: null, sheetOpen: false, target: null, rect: null,
  setRect: () => {}, trackSheet: () => {}, complete: () => {}, begin: () => {}, replay: () => {}, finish: () => {},
  tip: null, requestTip: () => () => {}, dismissTip: () => {},
};
export const useTutorial = () => useContext(TutorialContext) ?? idle;

/** The overlay BiteSheet renders inside its Modal: native modals sit above the tab-level overlay. */
export const SheetGuide = createContext<ReactNode>(null);

/** Wraps a control the tutorial may point at; it only measures while it is the current target. */
export function TutorialTarget({ id, style, children }: PropsWithChildren<{ id: string; style?: ViewStyle }>) {
  const { target, setRect } = useTutorial();
  const ref = useRef<ViewInstance>(null);
  const active = target === id;
  const area = useContext(ScrollArea); const scroll = area?.scroll, content = area?.content; const reduced = useReducedMotion();
  useEffect(() => {
    if (!active) return;
    // shortcut: scrolls once on activation (same approach as Reveal); a target that moves later is not followed.
    const node = ref.current as unknown as { scrollIntoView?: (o: object) => void } | null;
    // Delayed: a parent sheet resets its scroll to the top in its own effect, which runs after this one.
    const reveal = setTimeout(() => {
      if (Platform.OS === 'web') { node?.scrollIntoView?.({ block: 'center', behavior: 'smooth' }); return; }
      const parent = content?.current;
      if (parent) ref.current?.measureLayout(parent, (_x: number, y: number) =>
        scroll?.current?.scrollTo({ y: Math.max(0, y - 120), animated: !reduced }), () => {});
    }, 250);
    const measure = () => ref.current?.measureInWindow((x, y, width, height) =>
      setRect(id, width > 0 && height > 0 ? { x, y, width, height } : null));
    measure();
    // shortcut: polling catches scrolls and keyboard resizes without wiring every ScrollView; event-driven if it ever costs.
    const timer = setInterval(measure, 300);
    return () => { clearTimeout(reveal); clearInterval(timer); setRect(id, null); };
  }, [active, id, setRect, scroll, content, reduced]);
  return <View ref={ref} collapsable={false} style={style}>{children}</View>;
}
