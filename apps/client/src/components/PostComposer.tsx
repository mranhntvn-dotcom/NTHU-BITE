import { useRef, useState } from 'react';
import { Image, Text, View } from 'react-native';
import type { Audience, PostPurpose, Verdict } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { useNotifications } from '../notifications/NotificationProvider';
import { CameraCapture } from './CameraCapture';
import type { CameraPhoto } from './CameraCapture';
import { ShopPicker, VenuePicker } from './VenuePicker';
import { BiteButton, BiteChip, BiteError, BiteInput, Reveal, layout } from './ui';

export function PostComposer({ reference, initialPurpose = 'blog', onCreated }: {
  initialPurpose?: PostPurpose;
  reference?: { dish_id: number; canteen_id: number; name: string } | null;
  onCreated: () => void;
}) {
  const { api, state } = useAuth();
  const notifications = useNotifications();
  const defaultAudience = (p: PostPurpose): Audience =>
    p === 'blog' ? state.user?.preferences?.default_post_visibility ?? 'private' : 'public';
  const [purpose, setPurpose] = useState<PostPurpose>(initialPurpose);
  const [audienceTouched, setAudienceTouched] = useState(false);
  const [caption, setCaption] = useState('');
  const [audience, setAudience] = useState<Audience>(defaultAudience(initialPurpose));
  const [canteen, setCanteen] = useState<number | undefined>(reference?.canteen_id);
  const [shop, setShop] = useState<number | undefined>();
  const [options, setOptions] = useState(['', '']);
  const [verdict, setVerdict] = useState<Verdict | undefined>();
  const [photos, setPhotos] = useState<Partial<Record<PostPurpose, CameraPhoto>>>({});
  const [camera, setCamera] = useState(false);
  const [busy, setBusy] = useState(false);
  const busyRef = useRef(false);
  const [error, setError] = useState<string | null>(null);
  const photo = photos[purpose];
  async function submit() {
    if (busyRef.current) return;
    busyRef.current = true; setBusy(true); setError(null);
    try {
      await api.createPost({ purpose, caption: caption.trim(), visibility: audience,
        canteen_id: canteen, shop_id: shop, verdict: purpose !== 'poll' && canteen !== undefined ? verdict : undefined,
        dish_id: canteen === reference?.canteen_id ? reference?.dish_id : undefined,
        ...(purpose === 'poll' ? { poll_options: options } : {
          image_base64: photo?.base64, photo_source: photo?.source,
          capture_ticket: photo?.source === 'camera' ? photo.ticket : undefined,
        }) });
      await notifications.refresh(); onCreated();
    } catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not publish your post.'); }
    finally { setBusy(false); busyRef.current = false; }
  }
  if (camera) return <CameraCapture purpose={purpose}
    onCaptured={async captured => { setPhotos(v => ({ ...v, [purpose]: captured })); setCamera(false); }}
    onCancel={() => setCamera(false)} />;
  return <View style={{ gap: 16 }}>
    <View style={layout.row}>{([['blog', 'Meal blog'], ['question', 'Question'], ['poll', 'Poll']] as const).map(([value, label]) =>
      <BiteButton key={value} title={label} selected={purpose === value} disabled={busy} onPress={() => { setPurpose(value); if (!audienceTouched) setAudience(defaultAudience(value)); }} />)}</View>
    <BiteInput label={purpose === 'blog' ? 'Your meal story' : 'Your question'} multiline
      value={caption} onChangeText={setCaption} maxLength={1000} editable={!busy} />
    {purpose === 'poll' ? <>
      {options.map((value, index) => <BiteInput key={index} label={'Option ' + (index + 1)} value={value}
        maxLength={100} editable={!busy} onChangeText={text => setOptions(v => v.map((o, i) => i === index ? text : o))} />)}
      <View style={layout.row}>
        {options.length < 4 && <BiteButton title="Add option" disabled={busy} onPress={() => setOptions(v => [...v, ''])} />}
        {options.length > 2 && <BiteButton title="Remove last option" disabled={busy} onPress={() => setOptions(v => v.slice(0, -1))} />}
      </View>
      <Text style={layout.small}>One choice per person. Votes can be changed. Results appear after voting.</Text>
    </> : <>
      {photo && <Image source={{ uri: photo.uri }} accessibilityLabel="Your captured meal photo"
        style={{ width: '100%', aspectRatio: 4 / 5, borderRadius: 12 }} />}
      <BiteButton title={photo ? 'Change photo' : purpose === 'question' ? 'Add a photo (optional)' : 'Add meal photo'}
        disabled={busy} onPress={() => setCamera(true)} />
      {purpose === 'question' && photo && <BiteButton title="Remove photo" disabled={busy}
        onPress={() => setPhotos(v => ({ ...v, question: undefined }))} />}
    </>}
    <VenuePicker optional selected={canteen} disabled={busy} onSelect={value => { setCanteen(value); setShop(undefined); }} />
    {canteen !== undefined && <><Text style={layout.subtitle}>Shop (optional)</Text>
      <ShopPicker canteenId={canteen} selected={shop} onSelect={setShop} disabled={busy} /></>}
    {canteen !== undefined && purpose !== 'poll' && <>
      <Text style={layout.heading}>Stamp your receipt (optional)</Text>
      <View style={layout.row}>{([['worth_it', 'Worth it'], ['okay', 'Okay'], ['skip', 'Skip it']] as const).map(([value, label]) =>
        <BiteChip key={value} label={label} selected={verdict === value} onPress={() => setVerdict(v => v === value ? undefined : value)} />)}</View>
    </>}
    <Text style={layout.heading}>Who can see this?</Text>
    <View style={layout.row}>{([['private', 'Only me'], ['friends', 'Friends'], ['public', 'Community']] as const).map(([value, label]) =>
      <BiteButton key={value} title={label} selected={audience === value} disabled={busy} onPress={() => { setAudienceTouched(true); setAudience(value); }} />)}</View>
    {reference && <Text style={layout.small}>Linked dish: {reference.name}</Text>}
    {error && <Reveal><BiteError message={error} /></Reveal>}
    <BiteButton title={busy ? 'Publishing…' : 'Publish ' + (purpose === 'blog' ? 'meal blog' : purpose)} variant="primary"
      disabled={busy || !caption.trim() || (purpose === 'blog' && !photo) ||
        (purpose === 'poll' && (options.some(v => !v.trim()) || new Set(options.map(v => v.trim().toLowerCase())).size !== options.length))}
      onPress={() => { void submit(); }} />
  </View>;
}
