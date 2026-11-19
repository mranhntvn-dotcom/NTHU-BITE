import { Text, View } from 'react-native';
import { colors } from './tokens';

export function UnreadBadge({ count, number = false }: { count: number; number?: boolean }) {
  if (count <= 0) return null;
  return <View accessibilityLabel={count + ' unread'} style={{
    position: 'absolute', top: -3, right: -5, backgroundColor: colors.notification,
    borderWidth: 2, borderColor: colors.surface, borderRadius: 12,
    minWidth: number ? 20 : 10, height: number ? 20 : 10,
    paddingHorizontal: number ? 3 : 0, alignItems: 'center', justifyContent: 'center',
  }}>{number && <Text style={{ color: colors.surface, fontSize: 10, fontWeight: '700' }}>{count > 99 ? '99+' : count}</Text>}</View>;
}
