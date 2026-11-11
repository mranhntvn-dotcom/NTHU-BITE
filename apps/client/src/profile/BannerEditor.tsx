import * as DocumentPicker from 'expo-document-picker';
import { useEffect, useMemo, useRef, useState } from 'react';
import { PanResponder, Platform, Text, View } from 'react-native';
import type { ViewStyle } from 'react-native';
import type { ProfileBanner } from '../api/presentation';
import { useAuth } from '../auth/AuthProvider';
import { BiteButton, BiteError, BiteSheet, layout } from '../components/ui';
import { ClubAction } from '../components/ClubControls';
import { BannerSurface } from './BannerSurface';
import { fileBase64 } from './bannerFiles';
import { draggedBannerFocus } from './bannerLayout';

export function BannerEditor({ value, visible, onClose, onSaved }: { value: ProfileBanner; visible: boolean; onClose: () => void; onSaved: (b: ProfileBanner) => void }) {
  const { api } = useAuth();
  const [selected, setSelected] = useState<{ uri: string; video: boolean; data: string } | null>(null);
  const [busy, setBusy] = useState(false); const [error, setError] = useState(''); const [removing, setRemoving] = useState(false); const pending = useRef(false);
  const [focusY, setFocusY] = useState(value.focus_y);
  const focusRef = useRef(focusY); focusRef.current = focusY;
  const dragStart = useRef(focusY); const overflow = useRef(0);
  const canAdjust = !!selected || value.kind !== 'none';
  useEffect(() => { setFocusY(value.focus_y); }, [visible, value.focus_y, value.revision]);
  const drag = useMemo(() => PanResponder.create({
    onStartShouldSetPanResponder: () => canAdjust && !busy,
    onMoveShouldSetPanResponder: (_, gesture) => canAdjust && !busy && Math.abs(gesture.dy) > 3 && Math.abs(gesture.dy) > Math.abs(gesture.dx),
    onPanResponderGrant: () => { dragStart.current = focusRef.current; },
    onPanResponderMove: (_, gesture) => setFocusY(draggedBannerFocus(dragStart.current, gesture.dy, overflow.current)),
    onPanResponderTerminationRequest: () => false,
  }), [busy, canAdjust]);
  async function choose() {
    setError('');
    try {
      const result = await DocumentPicker.getDocumentAsync({ type: ['image/jpeg', 'image/png', 'image/gif', 'video/mp4', 'video/webm'], copyToCacheDirectory: true, multiple: false });
      if (result.canceled) return;
      const asset = result.assets[0];
      if (asset.size !== undefined && asset.size > 10_000_000) throw new Error('Choose a file up to 10 MB.');
      const data = await fileBase64(asset.uri, asset.file);
      if (data.length > 13_333_336) throw new Error('Choose a file up to 10 MB.');
      setSelected({ uri: asset.uri, data, video: asset.mimeType?.startsWith('video/') ?? false }); setFocusY(50); setRemoving(false);
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not read this banner.'); }
  }
  async function save(remove = false) {
    if (pending.current || (!selected && !remove && (!canAdjust || focusY === value.focus_y))) return;
    pending.current = true; setBusy(true); setError('');
    try {
      const result = remove ? await api.removeBanner(value.revision)
        : selected ? await api.saveBanner(selected.data, value.revision, focusY)
          : await api.setBannerFocus(focusY, value.revision);
      onSaved(result); setSelected(null); setRemoving(false); onClose();
    }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not save this banner.'); }
    finally { pending.current = false; setBusy(false); }
  }
  function close() { if (!busy) { setSelected(null); setFocusY(value.focus_y); setRemoving(false); setError(''); onClose(); } }
  return <BiteSheet title="Profile banner" visible={visible} onClose={close}>
    {visible && <View {...drag.panHandlers} accessible accessibilityRole="adjustable"
      accessibilityLabel={`Banner position, ${focusY} percent from top`}
      accessibilityValue={{ min: 0, max: 100, now: focusY, text: `${focusY} percent from top` }}
      accessibilityState={{ disabled: busy || !canAdjust }}
      accessibilityActions={[{ name: 'increment', label: 'Move down' }, { name: 'decrement', label: 'Move up' }]}
      onAccessibilityAction={event => {
        if (!busy && canAdjust) setFocusY(v => Math.max(0, Math.min(100, v + (event.nativeEvent.actionName === 'increment' ? 10 : -10))));
      }}
      style={Platform.OS === 'web' ? { touchAction: 'none', userSelect: 'none' } as ViewStyle : undefined}>
      <BannerSurface value={value} local={selected ?? undefined} focusY={focusY} onOverflowChange={pixels => { overflow.current = pixels; }} />
    </View>}
    <Text style={layout.small}>Choose a JPEG, PNG, GIF, MP4 or WebM up to 10 MB. Animations must be 15 seconds or shorter. Video is saved without audio or source metadata.</Text>
    <Text style={layout.small}>Banners show as a 4:1 crop, like the preview above. Nothing changes until you save.</Text>
    <Text style={layout.small}>Drag the preview up or down to choose which part shows.</Text>
    {canAdjust && <View style={layout.row}>
      <BiteButton title="Move up" disabled={busy || focusY === 0} onPress={() => setFocusY(v => Math.max(0, v - 10))} />
      <BiteButton title="Move down" disabled={busy || focusY === 100} onPress={() => setFocusY(v => Math.min(100, v + 10))} />
    </View>}
    <BiteButton title={selected ? 'Choose another banner' : 'Choose banner file'} disabled={busy} onPress={() => { void choose(); }} />
    {(selected || (canAdjust && focusY !== value.focus_y)) && <BiteButton title={busy ? 'Saving banner…' : 'Save banner'} variant="primary" disabled={busy} onPress={() => { void save(); }} />}
    {value.kind !== 'none' && !removing && <ClubAction title="Remove banner" disabled={busy} onPress={() => setRemoving(true)} />}
    {removing && <View style={layout.section}><Text style={layout.subtitle}>Remove the current banner and use the page background?</Text><BiteButton title="Confirm remove banner" variant="destructive" disabled={busy} onPress={() => { void save(true); }} /></View>}
    {error !== '' && <><BiteError message={error} /><ClubAction title="Reload saved banner" disabled={busy} onPress={() => { void api.profileBanner().then(b => { onSaved(b); setSelected(null); setFocusY(b.focus_y); setError(''); }).catch(e => setError(e.message)); }} /></>}
    <ClubAction title="Cancel banner changes" disabled={busy} onPress={close} />
  </BiteSheet>;
}
