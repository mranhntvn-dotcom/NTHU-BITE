import { createContext } from 'react';
import type { RefObject } from 'react';
import type { ScrollViewInstance, ViewInstance } from 'react-native';

/** Provided by Screen and BiteSheet; lives apart from ui.tsx so the tutorial can read it without a require cycle. */
export const ScrollArea = createContext<{ scroll: RefObject<ScrollViewInstance | null>; content: RefObject<ViewInstance | null> } | null>(null);
