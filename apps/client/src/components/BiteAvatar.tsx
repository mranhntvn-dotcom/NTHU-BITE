import { useCallback, useState } from 'react';
import { Image, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { colors } from './tokens';

export function BiteAvatar({ name, size = 44, path, ring = false }: {
  name: string; size?: number; path?: string | null; ring?: boolean;
}) {
  const { api } = useAuth();
  const [failedPath, setFailedPath] = useState<string | null>(null);
  const load = useCallback(async (signal: AbortSignal) => {
    if (!path) return null;
    const blob = await api.image(path, signal);
    const uri = await new Promise<string>((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result));
      reader.onerror = () => reject(new Error('Avatar unavailable'));
      reader.readAsDataURL(blob);
    });
    return { uri, path };
  }, [api, path]);
  const photo = useResource(load);
  const initials = name.trim().split(/\s+/).slice(0, 2).map(part => Array.from(part)[0] ?? '').join('').toLocaleUpperCase();
  const imageSize = ring ? size - 10 : size;
  return <View accessibilityLabel={name + ' avatar'} style={{ width: size, height: size,
    borderRadius: size / 2, backgroundColor: ring ? colors.surface : colors.neutral,
    borderWidth: ring ? 2 : 0, borderColor: colors.brandPink,
    borderBottomColor: colors.brandPurple, borderRightColor: colors.brandPurple,
    justifyContent: 'center', alignItems: 'center', flexShrink: 0 }}>
    {photo.data && photo.data.path === path && failedPath !== path ? <Image source={{ uri: photo.data.uri }}
      accessibilityLabel={name + ' photo'} onError={() => setFailedPath(path ?? null)}
      style={{ width: imageSize, height: imageSize, borderRadius: imageSize / 2 }} resizeMode="cover" /> :
      <View style={{ width: imageSize, height: imageSize, borderRadius: imageSize / 2,
        backgroundColor: colors.neutral, alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ fontSize: size * 0.32, fontWeight: '600', color: colors.text }}>{initials || '?'}</Text>
      </View>}
  </View>;
}
