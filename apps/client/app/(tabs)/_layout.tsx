import { useEffect } from 'react';
import { Tabs } from 'expo-router/js-tabs';
import { Platform, View, useWindowDimensions } from 'react-native';
import { BiteTabBar, CLUB_RAIL_BREAKPOINT } from '../../src/components/BiteTabBar';
import { TutorialOverlay } from '../../src/tutorial/TutorialProvider';
import { loadAvatarAsset } from '../../src/avatar/AvatarFigure';

export default function TabLayout() {
  const { width } = useWindowDimensions();
  // Speed over memory: fetch both avatar GLBs (~19 MB) right after sign-in so Profile and the Studio open at once.
  useEffect(() => { void loadAvatarAsset(); }, []);
  return <View style={{ flex: 1 }}><Tabs tabBar={props => <BiteTabBar {...props} />} screenOptions={{
    headerShown: false, animation: 'none', lazy: false, // mount every tab up front: switching is instant, memory is not a concern here
    tabBarPosition: Platform.OS === 'web' && width >= CLUB_RAIL_BREAKPOINT ? 'left' : 'bottom',
  }}>
    <Tabs.Screen name="index" options={{ title: 'Discover' }} />
    <Tabs.Screen name="planner" options={{ title: 'Planner' }} />
    <Tabs.Screen name="social" options={{ title: 'Feed' }} />
    <Tabs.Screen name="together" options={{ title: 'Table' }} />
    <Tabs.Screen name="inbox" options={{ title: 'Chat' }} />
    <Tabs.Screen name="profile" options={{ title: 'Profile' }} />
  </Tabs><TutorialOverlay /></View>;
}
