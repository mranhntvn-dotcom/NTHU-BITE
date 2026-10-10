import { Tabs } from 'expo-router';

export default function TabLayout() {
  return <Tabs screenOptions={{ headerShown: false, tabBarIcon: () => null }}>
    <Tabs.Screen name="index" options={{ title: 'Discover' }} />
    <Tabs.Screen name="planner" options={{ title: 'Planner' }} />
    <Tabs.Screen name="social" options={{ title: 'Social' }} />
    <Tabs.Screen name="together" options={{ title: 'Together' }} />
    <Tabs.Screen name="profile" options={{ title: 'Profile' }} />
  </Tabs>;
}
