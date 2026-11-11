import { Text, View } from 'react-native';
import Animated, { FadeIn, ReduceMotion, useReducedMotion } from 'react-native-reanimated';
import type { Conversation } from '../api/together';
import { useAuth } from '../auth/AuthProvider';
import { Bibi } from './Bibi';
import { BitePhoto } from './BitePhoto';
import { BiteButton, BiteError, BiteSheet, layout } from './ui';

export function MatchMoment({ conversation, visible, busy, error, onClose }: {
  conversation: Conversation; visible: boolean; busy: boolean; error?: string; onClose: () => void;
}) {
  const { state } = useAuth();
  const systemReduce = useReducedMotion();
  const reduced = systemReduce || state.user?.preferences?.reduced_motion;
  const card = conversation.matching_card;
  const dating = Boolean(conversation.swipe_match_id);
  if (!visible || !card) return null;
  // Delight: a rare real-match introduction; opacity only, no repeated polling animation.
  return <BiteSheet title={dating ? "It's a match" : 'A new seat at your table'} visible={visible} onClose={onClose}>
    <Animated.View entering={reduced ? undefined : FadeIn.duration(240).reduceMotion(ReduceMotion.System)} style={{ gap: 20 }}>
      <View style={[layout.row, { flexWrap: 'nowrap' }]}>{!dating && <Bibi mood="wave" />}<View style={{ flex: 1 }}>
        <Text style={layout.heading}>Meet {card.display_name}</Text><Text style={layout.subtitle}>One good meal starts with hello.</Text>
      </View></View>
      {card.photo_path && <View style={{ width: 180, alignSelf: 'center' }}><BitePhoto path={card.photo_path} label={card.display_name + '’s chosen matching photo'} square /></View>}
      <Text style={layout.heading}>{card.display_name}, {card.age}</Text>
      {!!card.bio && <Text style={layout.subtitle}>{card.bio}</Text>}
      {conversation.common.map(common => <Text key={common} style={layout.subtitle}>{common}</Text>)}
      <Text style={layout.small}>Your chat is ready. You decide whether to follow each other or make a meal plan. Private profiles stay private.</Text>
      {!!error && <BiteError message={error} />}
      <BiteButton title={busy ? 'Opening chat…' : 'Say hello'} variant="primary" disabled={busy} onPress={onClose} />
      <BiteButton title="Skip introduction" disabled={busy} onPress={onClose} />
    </Animated.View>
  </BiteSheet>;
}
