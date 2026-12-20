import { useCallback, useEffect, useState } from 'react';
import { Image, Pressable, Text, View } from 'react-native';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BiteError, BiteLoadingState, BiteSheet, layout } from './ui';
import { colors } from './tokens';

export function BitePhoto({ path, label, square = false, cover = square, radius = 0, aspect, onPress, actionLabel }: {
  path: string; label: string; square?: boolean; cover?: boolean; radius?: number; aspect?: number; onPress?: () => void; actionLabel?: string;
}) {
  const { api } = useAuth();
  const [expanded, setExpanded] = useState(false);
  const [ratio, setRatio] = useState(4 / 3);
  const load = useCallback(async (signal: AbortSignal) => {
    const blob = await api.image(path, signal);
    return await new Promise<string>((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result));
      reader.onerror = () => reject(new Error('Could not display this photo.'));
      reader.readAsDataURL(blob);
    });
  }, [api, path]);
  const photo = useResource(load);
  useEffect(() => {
    if (!photo.data) return;
    let active = true;
    Image.getSize(photo.data, (width, height) => {
      if (active && width > 0 && height > 0) setRatio(width / height);
    }, () => { /* Keep the default ratio if dimension decoding is unavailable. */ });
    return () => { active = false; };
  }, [photo.data]);
  return <View>
    {photo.loading && <View style={{ backgroundColor: colors.neutral, aspectRatio: square ? 1 : aspect ?? 4 / 3,
      justifyContent: 'center', alignItems: 'center', borderRadius: radius }}><BiteLoadingState /></View>}
    {photo.error && <BiteError message={photo.error} retry={photo.reload} />}
    {photo.data && <Pressable onPress={onPress ?? (() => setExpanded(true))} accessibilityRole="button"
      accessibilityLabel={actionLabel ?? "Open full photo"} style={({ pressed }) => ({ opacity: pressed ? 0.8 : 1 })}>
      <Image source={{ uri: photo.data }} accessibilityLabel={label}
        style={{ width: '100%', aspectRatio: square ? 1 : aspect ?? ratio, borderRadius: radius,
          backgroundColor: colors.neutral }} resizeMode={cover ? 'cover' : 'contain'} />
    </Pressable>}
    <BiteSheet title="Photo" visible={expanded} onClose={() => setExpanded(false)}>
      {photo.data && <Image source={{ uri: photo.data }} accessibilityLabel={'Full photo: ' + label}
        style={{ width: '100%', aspectRatio: ratio }} resizeMode="contain" />}
      <Text style={layout.subtitle}>{label}</Text>
    </BiteSheet>
  </View>;
}
