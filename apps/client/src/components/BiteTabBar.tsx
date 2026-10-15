import type { BottomTabBarProps } from '@react-navigation/bottom-tabs';
import { useState } from 'react';
import { Platform, Pressable, Text, View, useWindowDimensions } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useAuth } from '../auth/AuthProvider';
import { BiteAvatar } from './BiteAvatar';
import { BiteIcon } from './BiteIcon';
import { colors } from './tokens';
import { BiteWordmark, isFocusVisible } from './ui';
import { useNotifications } from '../notifications/NotificationProvider';
import { UnreadBadge } from './UnreadBadge';

const icons = {
  index: ['compass-outline', 'compass'], planner: ['nutrition-outline', 'nutrition'],
  social: ['home-outline', 'home'], together: ['people-outline', 'people'],
  profile: ['person-circle-outline', 'person-circle'],
} as const;

export function BiteTabBar({ state, descriptors, navigation }: BottomTabBarProps) {
  const { width } = useWindowDimensions();
  const inset = useSafeAreaInsets();
  const { state: auth } = useAuth();
  const { summary } = useNotifications();
  const [focusedRoute, setFocusedRoute] = useState<string | null>(null);
  const sidebar = Platform.OS === 'web' && width >= 1000;
  return <View style={sidebar ? {
    width: 220, flexShrink: 0, borderRightWidth: 1, borderRightColor: colors.border,
    backgroundColor: colors.surface, paddingHorizontal: 12, paddingTop: 32, gap: 12,
  } : {
    flexDirection: 'row', backgroundColor: colors.surface, borderTopWidth: 1,
    borderTopColor: colors.border, paddingTop: 4, paddingBottom: Math.max(inset.bottom, 8),
    paddingLeft: inset.left, paddingRight: inset.right,
  }}>
    {sidebar && <View style={{ paddingHorizontal: 12, marginBottom: 32 }}><BiteWordmark compact /></View>}
    {state.routes.map((route, index) => {
      const focused = state.index === index;
      const title = descriptors[route.key].options.title ?? route.name;
      const icon = icons[route.name as keyof typeof icons] ?? icons.index;
      const unread = route.name === 'social' ? summary.social : route.name === 'together' ? summary.together : 0;
      return <Pressable key={route.key} accessibilityRole="tab" accessibilityLabel={title + (unread ? ', ' + unread + ' unread' : '')}
        accessibilityState={{ selected: focused }}
        onPress={() => {
          const event = navigation.emit({ type: 'tabPress', target: route.key, canPreventDefault: true });
          if (!focused && !event.defaultPrevented) navigation.navigate(route.name, route.params);
        }} onLongPress={() => navigation.emit({ type: 'tabLongPress', target: route.key })}
        onFocus={() => setFocusedRoute(isFocusVisible() ? route.key : null)} onBlur={() => setFocusedRoute(null)}
        style={({ pressed }) => ({
          flex: sidebar ? undefined : 1, minHeight: 56, paddingHorizontal: sidebar ? 12 : 0,
          paddingVertical: 8, borderRadius: 8, flexDirection: sidebar ? 'row' : 'column',
          alignItems: 'center', justifyContent: sidebar ? 'flex-start' : 'center', gap: sidebar ? 16 : 4,
          backgroundColor: pressed ? colors.neutral : colors.surface,
          borderWidth: 2, borderColor: focusedRoute === route.key ? colors.link : 'transparent',
        })}>
        {route.name === 'profile' ? <View style={{ borderRadius: 18, padding: 2, borderWidth: 1,
          borderColor: focused ? colors.text : 'transparent' }}>
          <BiteAvatar name={auth.user?.display_name ?? 'You'} path={auth.user?.avatar_path} size={24} />
        </View> : <View><BiteIcon name={icon[focused ? 1 : 0]} color={colors.text} size={26} /><UnreadBadge count={unread} /></View>}
        <Text style={{ fontSize: sidebar ? 16 : 10, lineHeight: sidebar ? 24 : 16,
          fontWeight: focused ? '700' : '400', color: colors.text, flexShrink: 1 }}>{title}</Text>
      </Pressable>;
    })}
    {sidebar && <View style={{ marginTop: 'auto', padding: 12, paddingBottom: 32 }}>
      <Text style={{ color: colors.secondary, fontSize: 12, lineHeight: 18 }}>Your campus food diary.</Text>
    </View>}
  </View>;
}
