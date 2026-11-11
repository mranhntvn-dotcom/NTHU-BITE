import type { BottomTabBarProps } from 'expo-router/js-tabs';
import { useState } from 'react';
import { Platform, Pressable, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useAuth } from '../auth/AuthProvider';
import { BiteAvatar } from './BiteAvatar';
import { BiteIcon } from './BiteIcon';
import { colors, typography } from './tokens';
import { BiteWordmark, isFocusVisible } from './ui';
import { NotificationBell } from './NotificationBell';
import { useNotifications } from '../notifications/NotificationProvider';
import { UnreadBadge } from './UnreadBadge';

export const CLUB_RAIL_WIDTH = 220;
export const CLUB_RAIL_BREAKPOINT = 1000;
const icons = {
  index: ['compass-outline', 'compass'], planner: ['calendar-outline', 'calendar'],
  social: ['chatbubbles-outline', 'chatbubbles'], together: ['restaurant-outline', 'restaurant'],
  profile: ['person-circle-outline', 'person-circle'],
} as const;

export function BiteTabBar({ state, descriptors, emitter, navigateToTab }: BottomTabBarProps) {
  const { width } = useWindowDimensions(); const inset = useSafeAreaInsets();
  const { state: auth } = useAuth(); const { summary } = useNotifications();
  const [focusedRoute, setFocusedRoute] = useState<string | null>(null);
  const desktop = Platform.OS === 'web' && width >= CLUB_RAIL_BREAKPOINT;
  return <View testID={desktop ? 'club-sidebar' : 'club-bottom-bar'} style={desktop ? {
    width: CLUB_RAIL_WIDTH, height: '100%', backgroundColor: colors.background,
    borderRightWidth: 1, borderColor: colors.border, paddingTop: Math.max(inset.top, 24), paddingHorizontal: 16,
  } : { backgroundColor: colors.surface, borderTopWidth: 1, borderColor: colors.border,
    paddingBottom: Math.max(inset.bottom, 8), paddingLeft: inset.left, paddingRight: inset.right }}>
    {desktop && <View style={{ paddingHorizontal: 10, paddingBottom: 36 }}><BiteWordmark compact /></View>}
    <View style={{ flexDirection: desktop ? 'column' : 'row', gap: desktop ? 8 : 0, padding: desktop ? 0 : 4 }}>
      {state.routes.map((route, index) => {
        const focused = state.index === index;
        const title = descriptors[route.key].options.title ?? route.name;
        const icon = icons[route.name as keyof typeof icons] ?? icons.index;
        const unread = route.name === 'social' ? summary.social : route.name === 'together' ? summary.together : 0;
        return <Pressable key={route.key} accessibilityRole="tab"
          accessibilityLabel={title + (unread ? ', ' + unread + ' unread' : '')}
          {...(Platform.OS === 'web' ? { 'aria-selected': focused } : {})}
          accessibilityState={{ selected: focused }} onPress={() => {
            const event = emitter.emit({ type: 'tabPress', target: route.key, canPreventDefault: true });
            if (!focused && !event.defaultPrevented) navigateToTab(route.key);
          }} onLongPress={() => emitter.emit({ type: 'tabLongPress', target: route.key })}
          onFocus={() => setFocusedRoute(isFocusVisible() ? route.key : null)} onBlur={() => setFocusedRoute(null)}
          style={({ pressed }) => ({ flex: desktop ? undefined : 1, minHeight: 56,
            paddingHorizontal: desktop ? 14 : 0, paddingVertical: 8, borderRadius: desktop ? 14 : 28,
            flexDirection: desktop ? 'row' : 'column', alignItems: 'center', justifyContent: desktop ? 'flex-start' : 'center', gap: desktop ? 14 : 4,
            backgroundColor: focused || pressed ? colors.neutral : 'transparent', borderWidth: 2,
            borderColor: focusedRoute === route.key ? colors.primary : 'transparent' })}>
          {route.name === 'profile' ? <BiteAvatar name={auth.user?.display_name ?? 'You'} path={auth.user?.avatar_path} size={desktop ? 28 : 24} /> : <View>
            <BiteIcon name={icon[focused ? 1 : 0]} color={focused ? colors.primary : colors.secondary} size={desktop ? 24 : 23} /><UnreadBadge count={unread} />
          </View>}
          <Text style={{ fontFamily: focused ? typography.bodyBold : typography.bodyMedium,
            fontSize: desktop ? 15 : 10, lineHeight: desktop ? 22 : 16, color: focused ? colors.text : colors.secondary }}>{title}</Text>
        </Pressable>;
      })}
    </View>
    {desktop && <View style={{ marginTop: 'auto', paddingVertical: 24, gap: 16 }}><NotificationBell /><Text style={{ fontFamily: typography.body, color: colors.secondary, fontSize: 12, paddingHorizontal: 10 }}>NTHU campus · Hsinchu</Text></View>}
  </View>;
}
