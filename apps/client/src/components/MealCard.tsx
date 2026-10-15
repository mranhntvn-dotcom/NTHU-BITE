import { useEffect, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import Animated, { Extrapolation, interpolate, measure, useAnimatedRef, useAnimatedStyle,
  useReducedMotion, useSharedValue, withSpring } from 'react-native-reanimated';
import type { AnimatedRef, SharedValue } from 'react-native-reanimated';
import type { TogetherSession } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { requestLocation } from '../location';
import { useNotifications } from '../notifications/NotificationProvider';
import { BitePhoto } from './BitePhoto';
import { CameraCapture } from './CameraCapture';
import { MemoryAlbum } from './MemoryAlbum';
import { ShopPicker, VenuePicker } from './VenuePicker';
import { UnreadBadge } from './UnreadBadge';
import { colors } from './tokens';
import { BiteButton, BiteError, BiteSheet, layout } from './ui';

function CardPhoto({ photo, index, scrollY, cardRef, viewportRef, opening, detail, shop }: {
  photo: TogetherSession['photos'][number]; index: number; scrollY: SharedValue<number>;
  cardRef: AnimatedRef<View>; viewportRef: AnimatedRef<View>; opening: SharedValue<number>;
  detail: boolean; shop?: string;
}) {
  const reduced = useReducedMotion();
  const style = useAnimatedStyle(() => {
    scrollY.get();
    let progress = 1;
    if (!reduced && detail) progress = opening.get();
    else if (!reduced) {
      const box = measure(cardRef);
      const viewport = measure(viewportRef);
      if (box && viewport) progress = interpolate(box.pageY - viewport.pageY,
        [viewport.height * 0.85, viewport.height * 0.5], [0, 1], Extrapolation.CLAMP);
    }
    return { opacity: 0.8 + progress * 0.2, transform: [
      { translateX: (index === 0 ? 1 : -1) * (1 - progress) * (detail ? 24 : 38) },
      { translateY: (1 - progress) * 12 }, { scale: 0.96 + progress * 0.04 },
      { rotate: ((index === 0 ? -4 : 4) * (1 - progress)) + 'deg' },
    ] };
  });
  return <Animated.View style={[{ flex: 1, minWidth: 0, gap: 6 }, style]}>
    <BitePhoto path={photo.image_path} label={photo.author_name + '’s meal photo'} square radius={16} />
    <Text style={{ color: colors.text, fontSize: 13, fontWeight: '600' }}>{photo.author_name}</Text>
    {!!shop && <Text style={layout.small}>{shop}</Text>}
  </Animated.View>;
}

export function MealCard({ session, scrollY, viewportRef, onChanged, initialOpen = false, recoverable = false }: {
  session: TogetherSession; scrollY: SharedValue<number>; viewportRef: AnimatedRef<View>;
  onChanged: (value: TogetherSession) => void; initialOpen?: boolean; recoverable?: boolean;
}) {
  const { api, state } = useAuth();
  const notifications = useNotifications();
  const ref = useAnimatedRef<View>();
  const opening = useSharedValue(0);
  const reduced = useReducedMotion();
  const [open, setOpen] = useState(initialOpen);
  const [camera, setCamera] = useState(false);
  const [venuePanel, setVenuePanel] = useState(false);
  const [newVenue, setNewVenue] = useState<number | undefined>();
  const [shopPanel, setShopPanel] = useState(false);
  const [shopDraft, setShopDraft] = useState<number | undefined>();
  const [cancel, setCancel] = useState(false);
  const [recover, setRecover] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const ownPhoto = session.photos.find(p => p.owner_id === state.user?.id);
  const testing = session.confirmation_mode === 'test';
  const photoExpired = !!ownPhoto && Date.now() / 1000 - ownPhoto.created_at > 600;
  const ownShop = session.shops.find(s => s.user_id === state.user?.id);
  const ownConfirmed = session.inviter_id === state.user?.id ? session.inviter_confirmed : session.invitee_confirmed;
  const waiting = session.status === 'invited' || session.status === 'accepted';
  const unread = notifications.summary.targets.filter(t => t.target_type === 'session' && t.target_id === session.id)
    .reduce((n, t) => n + t.count, 0);
  useEffect(() => {
    opening.set(0);
    if (open) {
      const frame = requestAnimationFrame(() => opening.set(reduced ? 1 : withSpring(1, { duration: 400, dampingRatio: 1 })));
      return () => cancelAnimationFrame(frame);
    }
  }, [open, opening, reduced]);
  async function update(action: () => Promise<TogetherSession>) {
    if (busy) return;
    setBusy(true); setError(null);
    try { onChanged(await action()); await notifications.refresh(); }
    catch (reason) { setError(reason instanceof Error ? reason.message : 'Could not update this meal.'); }
    finally { setBusy(false); }
  }
  function show() {
    setOpen(true);
    void notifications.acknowledge('session', session.id, session.status === 'completed' && session.friendship_active
      ? ['meal_invite', 'meal_accepted', 'meal_gps', 'meal_photo', 'meal_completed', 'venue_request', 'venue_accepted', 'venue_declined']
      : ['meal_invite', 'meal_accepted', 'meal_gps', 'meal_cancelled', 'venue_request', 'venue_accepted', 'venue_declined'])
      .catch(() => setError('Could not save read status.'));
  }
  const photos = (detail: boolean) => <View style={{ flexDirection: 'row', gap: 12, paddingTop: 8 }}>
    {session.photos.map((photo, index) => <CardPhoto key={photo.id} photo={photo} index={index}
      scrollY={scrollY} cardRef={ref} viewportRef={viewportRef} opening={opening} detail={detail}
      shop={session.shops.find(s => s.user_id === photo.owner_id)?.shop_name} />)}
    {session.photos.length === 1 && <View style={{ flex: 1, aspectRatio: 1, borderRadius: 16, backgroundColor: colors.neutral,
      alignItems: 'center', justifyContent: 'center', padding: 12 }}><Text style={layout.small}>Waiting for the other photo</Text></View>}
  </View>;
  const controls = <View style={{ gap: 12 }}>
    {testing && <Text style={{ color: colors.brandPurple, fontWeight: '600' }}>Dorm test · GPS disabled. This meal is not location verified.</Text>}
    {!session.friendship_active && <Text style={layout.subtitle}>Reconnect as friends to continue or view this shared album.</Text>}
    {session.policy_version !== 2 && waiting && <Text style={layout.subtitle}>This older invitation needs to be cancelled and sent again with a canteen.</Text>}
    {session.friendship_active && session.policy_version === 2 && <>
      {session.status === 'invited' && (session.invitee_id === state.user?.id ?
        <BiteButton title="Accept meal invitation" variant="primary" disabled={busy}
          onPress={() => { void update(() => api.acceptSession(session.id)); }} /> :
        <Text style={layout.subtitle}>Waiting for your partner to accept.</Text>)}
      {waiting && !session.venue_locked && <BiteButton title="Propose a different canteen" disabled={busy}
        onPress={() => setVenuePanel(true)} />}
      {session.venue_change && !session.venue_locked && <View style={layout.card}>
        <Text style={layout.subtitle}>Proposed canteen: {session.venue_change.canteen_name}</Text>
        {session.venue_change.requester_id !== state.user?.id && <BiteButton title="Accept canteen change" disabled={busy}
          onPress={() => { void update(() => api.acceptVenue(session.id, session.venue_change!.id)); }} />}
        <BiteButton title={session.venue_change.requester_id === state.user?.id ? 'Withdraw proposal' : 'Decline canteen change'} disabled={busy}
          onPress={() => { void update(() => api.rejectVenue(session.id, session.venue_change!.id)); }} />
      </View>}
      {session.status === 'accepted' && <>
        <Text style={layout.subtitle}>{testing ? 'Both people confirm here, then take a photo each. No location permission needed.' : session.gps_ready ? 'Both people confirmed at the canteen. Take your meal photos.' :
          ownConfirmed ? 'Your GPS confirmation is saved. Both people need recent GPS to unlock the camera.' : 'Confirm GPS when you arrive at the canteen.'}</Text>
        <BiteButton title={testing ? (ownConfirmed ? 'Refresh dorm test confirmation' : 'Confirm dorm test (no GPS)') : ownConfirmed ? 'Refresh venue GPS' : 'Confirm at canteen with GPS'} variant="primary" disabled={busy}
          onPress={() => { void update(async () => api.confirmSession(session.id, testing ? { method: 'test', recover } : { method: 'gps', location: await requestLocation(), recover })); }} />
        {recoverable && <BiteButton title={recover ? 'Recovery selected' : 'Use recovery for this meal'} selected={recover} disabled={busy}
          onPress={() => setRecover(v => !v)} />}
        {(!ownPhoto || photoExpired) && <BiteButton title={photoExpired ? 'Retake expired meal photo' : 'Take my meal photo'} disabled={!session.gps_ready || busy}
          onPress={() => setCamera(true)} />}
        {!!ownPhoto && !photoExpired && <Text style={layout.small}>Your photo is saved. Waiting for your partner’s photo.</Text>}
        {photoExpired && <Text style={layout.small}>Photos for this check-in must be taken within ten minutes. Refresh confirmation and retake your photo.</Text>}
      </>}
      {session.venue_locked && session.canteen_id && session.status !== 'cancelled' && <>
        <Text style={layout.small}>Canteen locked after first confirmation.</Text>
        {ownShop ? <Text style={layout.subtitle}>Your shop: {ownShop.shop_name}</Text> :
          <BiteButton title="Choose my shop (optional, one time)" disabled={busy} onPress={() => setShopPanel(true)} />}
      </>}
    </>}
    {session.status === 'completed' && <Text style={layout.subtitle}>{session.credited ?
      session.recovered ? 'Meal completed · streak recovered +1' : 'Meal completed · +1 streak point' :
      'Meal completed · no extra streak point yet (3-hour spacing or daily limit).'}</Text>}
    {waiting && <BiteButton title="Cancel meal" variant="destructive" disabled={busy} onPress={() => setCancel(true)} />}
    {error && <BiteError message={error} />}
  </View>;
  return <Animated.View ref={ref} style={[layout.card, { marginBottom: 16, overflow: 'visible' }]}>
    <Pressable accessibilityRole="button" accessibilityLabel={'Open meal with ' + session.partner_name + (unread ? ', unread updates' : '')}
      onPress={show} style={({ pressed }) => ({ opacity: pressed ? 0.65 : 1, minHeight: 48, gap: 5 })}>
      <View style={layout.between}><Text style={[layout.heading, { flex: 1 }]}>{session.canteen_name ?? 'Past meal'} · {session.partner_name}</Text>
        <View style={{ width: 10, height: 10 }}><UnreadBadge count={unread} /></View></View>
      <Text style={layout.small}>{new Date((session.completed_at ?? session.created_at) * 1000).toLocaleString()} · {session.status}</Text>
      {session.verification === 'gps' && <Text style={layout.small}>GPS confirmed at canteen</Text>}
      {session.verification === 'test' && <Text style={layout.small}>Dorm test · no GPS verification</Text>}
    </Pressable>
    {session.photos.length > 0 && photos(false)}
    {controls}
    <BiteSheet title="Your shared meal" visible={open} onClose={() => setOpen(false)}>
      <Text style={layout.heading}>{session.canteen_name ?? 'Past meal'} · {session.partner_name}</Text>
      {session.photos.length > 0 && photos(true)}
      {controls}
      {session.policy_version === 1 && session.status === 'completed' && session.friendship_active && <MemoryAlbum sessionId={session.id} />}
    </BiteSheet>
    <BiteSheet title="Take your meal photo" visible={camera} onClose={() => setCamera(false)}>
      {camera && <CameraCapture purpose="together" sessionId={session.id} onCancel={() => setCamera(false)}
        onCaptured={async photo => { const result = await api.mealPhoto(session.id, photo.base64, photo.ticket);
          onChanged(result); setCamera(false); await notifications.refresh(); }} />}
    </BiteSheet>
    <BiteSheet title="Propose another canteen" visible={venuePanel} onClose={() => setVenuePanel(false)}>
      {venuePanel && <VenuePicker gpsOnly selected={newVenue} onSelect={setNewVenue} />}
      <Text style={layout.small}>Your current canteen stays in place until your partner accepts. Changes stop after either person confirms.</Text>
      <BiteButton title="Send canteen proposal" disabled={busy || !newVenue || newVenue === session.canteen_id}
        onPress={() => { if (newVenue) void update(async () => { const result = await api.proposeVenue(session.id, newVenue, session.venue_version);
          setVenuePanel(false); return result; }); }} />
      {error && <BiteError message={error} />}
    </BiteSheet>
    <BiteSheet title="Your shop for this meal" visible={shopPanel} onClose={() => setShopPanel(false)}>
      <Text style={layout.subtitle}>Optional. You can choose after the meal. Once saved, your choice cannot be changed.</Text>
      {shopPanel && session.canteen_id && <ShopPicker canteenId={session.canteen_id} selected={shopDraft} onSelect={setShopDraft} />}
      <BiteButton title="Save my one-time choice" disabled={busy || !shopDraft} onPress={() => {
        if (shopDraft) void update(async () => { const result = await api.chooseMealShop(session.id, shopDraft);
          setShopPanel(false); return result; });
      }} />
      {error && <BiteError message={error} />}
    </BiteSheet>
    <BiteSheet title="Cancel this meal?" visible={cancel} onClose={() => setCancel(false)}>
      {error && <BiteError message={error} />}
      <Text style={layout.subtitle}>This meal will not be completed or earn a streak point.</Text>
      <BiteButton title="Confirm cancellation" variant="destructive" disabled={busy} onPress={() => {
        void update(async () => { const result = await api.cancelSession(session.id); setCancel(false); return result; });
      }} />
    </BiteSheet>
  </Animated.View>;
}
