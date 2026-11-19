import { useMemo, useRef, useState } from 'react';
import { Image, Pressable, Text, View } from 'react-native';
import type { Audience } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { createPhotoBoothPublisher } from '../photoBoothPublish';
import { CameraCapture } from './CameraCapture';
import type { CameraPhoto } from './CameraCapture';
import { MotionView } from '../motion/MotionView';
import { colors, typography } from './tokens';
import { BiteButton, BiteError, BiteInput, Reveal, layout } from './ui';

/** Camera captures stay on the device until the owner selects a frame and publishes. */
export function PhotoBooth({ onPublished }: { onPublished: () => void }) {
  const { api, state } = useAuth();
  const [frames, setFrames] = useState<CameraPhoto[]>([]);
  const [selected, setSelected] = useState(0);
  const [camera, setCamera] = useState(false);
  const [caption, setCaption] = useState('');
  const [audience, setAudience] = useState<Audience>(state.user?.preferences?.default_post_visibility ?? 'private');
  const [busy, setBusy] = useState(false);
  const pending = useRef(false);
  const publisher = useMemo(() => createPhotoBoothPublisher(api.createPost), [api]);
  const [unresolved, setUnresolved] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const frame = frames[selected];

  async function publish() {
    if (!frame || !caption.trim() || pending.current) return;
    pending.current = true; setBusy(true); setError(null);
    try {
      await publisher.publish({ purpose: 'blog', caption: caption.trim(), visibility: audience,
        image_base64: frame.base64, photo_source: frame.source,
        ...(frame.source === 'camera' ? { capture_ticket: frame.ticket } : {}) });
      setUnresolved(false); setFrames([]); onPublished();
    } catch (reason) {
      setUnresolved(publisher.pendingAttempt() !== null);
      setError(reason instanceof Error ? reason.message : 'Could not publish this frame.');
    } finally { pending.current = false; setBusy(false); }
  }

  if (camera) return <CameraCapture purpose="blog" onCancel={() => setCamera(false)}
    onCaptured={async photo => {
      setFrames(value => [...value, photo]); setSelected(frames.length); setCamera(false);
      setError(null);
    }} />;

  return <View style={{ gap: 16 }}>
    <View style={{ backgroundColor: colors.accent, borderRadius: 20, padding: 20, gap: 8 }}>
      <Text style={{ fontFamily: typography.displayBold, fontSize: 28, lineHeight: 33, color: colors.onAccent }}>One frame. Your story.</Text>
      <Text style={[layout.subtitle, { color: colors.onAccent }]}>Take up to four photos or pick them from your library, then choose one. Nothing is posted until you publish.</Text>
    </View>
    <Text style={layout.small}>{frames.length === 0 ? 'Start with your camera' : `${frames.length}/4 frames captured · Frame ${selected + 1} selected`}</Text>
    {frames.length > 0 && <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 12 }}>
      {frames.map((photo, index) => <Pressable key={index} accessibilityRole="button"
        accessibilityLabel={'Select photo ' + (index + 1)} accessibilityState={{ selected: index === selected, disabled: busy || unresolved }}
        disabled={busy || unresolved} onPress={() => setSelected(index)} style={({ pressed }) => ({
          width: '46%', borderWidth: 3, borderColor: selected === index ? colors.primary : colors.border,
          padding: 7, gap: 6, borderRadius: 14, backgroundColor: colors.surface, opacity: pressed ? 0.7 : 1,
        })}>
        <Image source={{ uri: photo.uri }} accessibilityLabel={'Photo ' + (index + 1) + ' preview'}
          style={{ width: '100%', aspectRatio: 4 / 5 }} />
        <Text style={layout.small}>{selected === index ? 'Selected · ' : ''}Frame {index + 1}{photo.source === 'upload' ? ' · library' : ''}</Text>
      </Pressable>)}
    </View>}
    <View style={layout.row}>
      {frames.length < 4 && <BiteButton title={frames.length ? 'Add another frame' : 'Add a photo'}
        disabled={busy || unresolved} onPress={() => setCamera(true)} variant={frames.length ? 'secondary' : 'primary'} />}
      {frames.length > 0 && <BiteButton title="Start over" disabled={busy || unresolved}
        onPress={() => { setFrames([]); setSelected(0); setError(null); }} />}
    </View>
    {frame && <Reveal trigger={frames.length}><MotionView variant="reveal" style={{ gap: 16 }}>
      <BiteInput label="Your meal story" value={caption} onChangeText={setCaption}
        multiline maxLength={1000} editable={!busy && !unresolved} placeholder="What’s on your table?" />
      <Text style={layout.heading}>Who can see this frame?</Text>
      <View style={layout.row}>
        {([['private', 'Only me'], ['friends', 'Friends'], ['public', 'Community']] as const).map(([value, label]) =>
          <BiteButton key={value} title={label} selected={audience === value} disabled={busy || unresolved}
            onPress={() => setAudience(value)} />)}
      </View>
      <Text style={layout.small}>Only the selected frame is published to BITE. Other frames stay in this preview. Fresh captures expire after 10 minutes; library photos do not count as meal proof.</Text>
      {unresolved && <Text accessibilityLiveRegion="polite" style={layout.subtitle}>
        The publish result is uncertain; this frame may already be in your feed. Retry to recover the same post with its original story and audience ({audience === 'public' ? 'Community' : audience === 'friends' ? 'Friends' : 'Only me'}). Editing is paused until the result is confirmed. If you close this preview, check your feed before publishing another frame.
      </Text>}
      {error && <Reveal><BiteError message={error} /></Reveal>}
      <BiteButton title={busy ? 'Publishing frame…' : unresolved ? 'Retry publishing same frame' : 'Publish selected frame'} variant="primary"
        disabled={busy || !caption.trim()} onPress={() => { void publish(); }} />
    </MotionView></Reveal>}
  </View>;
}
