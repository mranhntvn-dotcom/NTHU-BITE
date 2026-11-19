import Ionicons from '@expo/vector-icons/Ionicons';
import { useEffect, useState } from 'react';
import { Text } from 'react-native';
import type { ComponentProps } from 'react';

type IconName = ComponentProps<typeof Ionicons>['name'];
let fontReady: Promise<boolean> | undefined;
const fallback: Partial<Record<IconName, string>> = {
  'restaurant-outline': '◇', 'wallet-outline': '▱', 'images-outline': '▧',
  'people-outline': '♡', 'person-circle-outline': '○',
  'compass-outline': '◇', 'nutrition-outline': '▱', 'home-outline': '⌂',
  'add-outline': '+', 'close-outline': '×', 'refresh-outline': '↻', 'trash-outline': '−',
  'compass': '◇', 'nutrition': '▱', 'home': '⌂', 'people': '♡', 'person-circle': '○',
  'add-circle-outline': '+', 'ellipsis-horizontal': '…', 'grid-outline': '▦', 'time-outline': '◷',
};

/** A failed local font fetch must never reject an icon's mount lifecycle. */
export function BiteIcon({ name, size, color }: { name: IconName; size: number; color: string }) {
  const [ready, setReady] = useState(false);
  useEffect(() => {
    let active = true;
    fontReady ??= Ionicons.loadFont().then(() => true, () => false);
    void fontReady.then(result => { if (active) setReady(result); });
    return () => { active = false; };
  }, []);
  return ready ? <Ionicons name={name} size={size} color={color} /> :
    <Text accessible={false} accessibilityElementsHidden importantForAccessibility="no-hide-descendants"
      style={{ color, fontSize: size, lineHeight: size + 4, textAlign: 'center' }}>
      {fallback[name] ?? '•'}
    </Text>;
}
