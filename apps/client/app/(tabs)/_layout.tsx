import { Tabs } from 'expo-router';
import { Platform, useWindowDimensions } from 'react-native';
import { BiteTabBar } from '../../src/components/BiteTabBar';

export default function TabLayout() {
  const { width } = useWindowDimensions();
  return <Tabs tabBar={props => <BiteTabBar {...props} />} screenOptions={{
    headerShown: false, animation: 'none',
    tabBarPosition: Platform.OS === 'web' && width >= 1000 ? 'left' : 'bottom',
  }}>
    <Tabs.Screen name="index" options={{ title: 'Discover' }} />
    <Tabs.Screen name="planner" options={{ title: 'Planner' }} />
    <Tabs.Screen name="social" options={{ title: 'Social' }} />
    <Tabs.Screen name="together" options={{ title: 'Together' }} />
    <Tabs.Screen name="profile" options={{ title: 'Profile' }} />
  </Tabs>;
}
