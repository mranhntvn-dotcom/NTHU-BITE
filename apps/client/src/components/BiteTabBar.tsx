import type { BottomTabBarProps } from 'expo-router/js-tabs';
import { useState } from 'react';
import { Platform, Pressable, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useAuth } from '../auth/AuthProvider';
import { BiteAvatar } from './BiteAvatar';
import { BiteIcon } from './BiteIcon';
import { brutal, colors, motion, typography } from './tokens';
import { BiteWordmark, isFocusVisible } from './ui';
import { NotificationBell } from './NotificationBell';
import { useNotifications } from '../notifications/NotificationProvider';
import { UnreadBadge } from './UnreadBadge';
import { useChatUnread } from '../chat/unread';
import { TutorialTarget, useTutorial } from '../tutorial/TutorialProvider';
import type { StepId } from '../tutorial/steps.ts';

export const CLUB_RAIL_WIDTH = 220;
export const CLUB_RAIL_BREAKPOINT = 1000;
const icons = {
  index: ['compass-outline', 'compass'], planner: ['calendar-outline', 'calendar'],
  social: ['chatbubbles-outline', 'chatbubbles'], together: ['restaurant-outline', 'restaurant'],
  profile: ['person-circle-outline', 'person-circle'], inbox: ['chatbubble-ellipses-outline', 'chatbubble-ellipses'],
} as const;

export function BiteTabBar({ state, descriptors, emitter, navigateToTab }: BottomTabBarProps) {
  const { width } = useWindowDimensions(); const inset = useSafeAreaInsets();
  const { state: auth } = useAuth(); const { summary } = useNotifications();
  const [focusedRoute, setFocusedRoute] = useState<string | null>(null);
  const chat = useChatUnread();
  const { complete } = useTutorial();
  const desktop = Platform.OS === 'web' && width >= CLUB_RAIL_BREAKPOINT;
  return <View testID={desktop ? 'club-sidebar' : 'club-bottom-bar'} style={desktop ? {
    width: CLUB_RAIL_WIDTH, height: '100%', backgroundColor: colors.background,
    borderRightWidth: brutal.outline, borderColor: colors.ink, paddingTop: Math.max(inset.top, 24), paddingHorizontal: 16,
  } : { backgroundColor: colors.background, paddingTop: 6,
    paddingBottom: Math.max(inset.bottom, 12), paddingLeft: inset.left + 12, paddingRight: inset.right + 12 }}>
    {desktop && <View style={{ paddingHorizontal: 10, paddingBottom: 36 }}><BiteWordmark compact /></View>}
    <View style={[{ flexDirection: desktop ? 'column' : 'row', gap: desktop ? 8 : 4, padding: desktop ? 0 : 6 },
      !desktop && { ...brutal.slab(4), borderRadius: brutal.radius.dock }]}>
      {state.routes.map((route, index) => {
        // Chat lives in the desktop rail; phones reach it from the chat bubble in each header.
        if (route.name === 'inbox' && !desktop) return null;
        const focused = state.index === index;
        const title = descriptors[route.key].options.title ?? route.name;
        const icon = icons[route.name as keyof typeof icons] ?? icons.index;
        const unread = route.name === 'social' ? summary.social : route.name === 'together' ? summary.together
          : route.name === 'inbox' ? chat.messages + chat.requests : 0;
        return <TutorialTarget key={route.key} id={'tab:' + route.name} style={desktop ? undefined : { flex: 1 }}><Pressable accessibilityRole="tab"
          accessibilityLabel={title + (unread ? ', ' + unread + ' unread' : '')}
          {...(Platform.OS === 'web' ? { 'aria-selected': focused } : {})}
          accessibilityState={{ selected: focused }} onPress={() => {
            const event = emitter.emit({ type: 'tabPress', target: route.key, canPreventDefault: true });
            if (!focused && !event.defaultPrevented) navigateToTab(route.key);
            // Finishes the "Open Planner" style step; other ids are ignored.
            complete(`go-${route.name}` as StepId);
          }} onLongPress={() => emitter.emit({ type: 'tabLongPress', target: route.key })}
          onFocus={() => setFocusedRoute(isFocusVisible() ? route.key : null)} onBlur={() => setFocusedRoute(null)}
          style={({ pressed }) => ({ flex: desktop ? undefined : 1, minHeight: desktop ? 52 : 54,
            paddingHorizontal: desktop ? 14 : 0, paddingVertical: 6, borderRadius: 14,
            flexDirection: desktop ? 'row' : 'column', alignItems: 'center', justifyContent: desktop ? 'flex-start' : 'center', gap: desktop ? 14 : 4,
            backgroundColor: focused ? colors.mint : pressed ? colors.neutral : 'transparent', borderWidth: 2,
            borderColor: focusedRoute === route.key ? colors.primary : focused ? colors.ink : 'transparent',
            transitionProperty: ['background-color', 'border-color'], transitionDuration: motion.tab })}>
          {route.name === 'profile' ? <BiteAvatar name={auth.user?.display_name ?? 'You'} path={auth.user?.avatar_path} size={desktop ? 28 : 24} /> : <View>
            <BiteIcon name={icon[focused ? 1 : 0]} color={focused ? colors.onAccent : colors.secondary} size={desktop ? 24 : 23} /><UnreadBadge count={unread} />
          </View>}
          <Text style={{ fontFamily: typography.bodyBold,
            fontSize: desktop ? 15 : 10, lineHeight: desktop ? 22 : 16, color: focused ? colors.onAccent : colors.secondary }}>{title}</Text>
        </Pressable></TutorialTarget>;
      })}
    </View>
    {desktop && <View style={{ marginTop: 'auto', paddingVertical: 24, gap: 16 }}><NotificationBell /><Text style={{ fontFamily: typography.body, color: colors.secondary, fontSize: 12, paddingHorizontal: 10 }}>NTHU campus · Hsinchu</Text></View>}
  </View>;
}
