import { Text } from 'react-native';
import { BiteEmptyState, Screen, layout } from '../../src/components/ui';

export default function SocialScreen() {
  return <Screen><Text style={layout.small}>NTHU BITE · SOCIAL</Text>
    <Text style={layout.title}>Food brings stories.</Text>
    <BiteEmptyState title="Social is not available yet"
      message="Photo posts and the feed will become available after the sharing and visibility rules are agreed." />
  </Screen>;
}
