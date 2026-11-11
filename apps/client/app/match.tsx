import { useRouter } from 'expo-router';
import { View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { SwipeTogether } from '../src/components/SwipeTogether';
import { ClubAction } from '../src/components/ClubControls';
import { colors } from '../src/components/tokens';

/** One-to-one meal buddy matching, reachable from Table. */
export default function MatchScreen() {
  const router = useRouter();
  return <SafeAreaView style={{ flex: 1, backgroundColor: colors.background }} edges={['top', 'left', 'right']}>
    <View style={{ paddingHorizontal: 16, alignItems: 'flex-start' }}>
      <ClubAction title="Back to Table" icon="arrow-back-outline" onPress={() => router.canGoBack() ? router.back() : router.replace('/together')} />
    </View>
    <SwipeTogether />
  </SafeAreaView>;
}
