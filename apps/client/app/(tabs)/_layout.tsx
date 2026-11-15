import { Tabs } from 'expo-router/js-tabs';
import { Platform, View, useWindowDimensions } from 'react-native';
import { BiteTabBar, CLUB_RAIL_BREAKPOINT } from '../../src/components/BiteTabBar';
import { TutorialOverlay } from '../../src/tutorial/TutorialProvider';

export default function TabLayout() {
  const { width } = useWindowDimensions();
  return <View style={{ flex: 1 }}><Tabs tabBar={props => <BiteTabBar {...props} />} screenOptions={{
    headerShown: false, animation: 'none',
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
