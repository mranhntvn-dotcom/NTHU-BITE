import { Text } from 'react-native';
import { BiteEmptyState, Screen, layout } from '../../src/components/ui';

export default function TogetherScreen() {
  return <Screen><Text style={layout.small}>NTHU BITE · TOGETHER</Text>
    <Text style={layout.title}>Better with company.</Text>
    <BiteEmptyState title="Together is not available yet"
      message="Shared check-ins, memories and streaks are not implemented in this build." />
  </Screen>;
}
