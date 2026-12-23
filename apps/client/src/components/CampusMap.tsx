import { useCallback, useRef, useState } from 'react';
import { Image, Pressable, ScrollView, Text, View, useWindowDimensions } from 'react-native';
import type { ScrollViewInstance } from 'react-native';
import type { Canteen } from '../api/types.ts';
import { useAuth } from '../auth/AuthProvider';
import { useResource } from '../hooks/useResource';
import { BiteIcon } from './BiteIcon';
import { CANTEEN_PINS, CAMPUS_LANDMARKS, formatShopSummary } from './campusMapData';
import { brutal, colors, currentTheme, palette, typography } from './tokens';
import { BiteError } from './ui';

const MAP_BASE = require('../../assets/campus-map-base.jpg');
const PIN_SIZE = 36;

const LAKE = CAMPUS_LANDMARKS.find(item => item.id === 'cheng-kung-lake')!;
const OLD_AUDITORIUM = CAMPUS_LANDMARKS.find(item => item.id === 'old-auditorium')!;

export function CampusMap({
  canteens,
  activeCanteenId,
  onSelectCanteen,
  onResetCanteen,
}: {
  canteens: Canteen[];
  activeCanteenId?: number;
  onSelectCanteen: (canteenId: number) => void;
  onResetCanteen?: () => void;
}) {
  const { api } = useAuth();
  const { width } = useWindowDimensions();
  const wide = width >= 768;
  const isNight = currentTheme() === 'night';

  const activePin = CANTEEN_PINS.find(pin => pin.canteenId === activeCanteenId);
  const [selection, setSelection] = useState({
    filter: activeCanteenId,
    id: activePin?.canteenId ?? CANTEEN_PINS[0].canteenId,
  });
  const [zoom, setZoom] = useState<number>(1);
  const mobileScrollRef = useRef<ScrollViewInstance>(null);
  const centeredMobile = useRef(false);

  if (selection.filter !== activeCanteenId) {
    setSelection({ filter: activeCanteenId, id: activePin?.canteenId ?? selection.id });
  }

  const selectedPin = CANTEEN_PINS.find(p => p.canteenId === selection.id) ?? CANTEEN_PINS[0];
  const matchedCanteen = canteens.find(c => c.id === selectedPin.canteenId);
  const canteenId = matchedCanteen?.id;
  const loadCanteenMeta = useCallback(async (signal: AbortSignal) => {
    if (canteenId === undefined) return null;
    const [dishPage, shops] = await Promise.all([
      api.dishes({ canteen_id: canteenId, limit: 1 }, signal),
      api.shops(canteenId, signal),
    ]);
    return { canteenId, dishCount: dishPage.total, shopNames: shops.map(shop => shop.name) };
  }, [api, canteenId]);
  const metadata = useResource(loadCanteenMeta);
  const meta = metadata.data?.canteenId === canteenId ? metadata.data : null;

  const title = matchedCanteen?.name ?? selectedPin.fallbackName ?? selectedPin.label;
  const area = matchedCanteen?.area ?? selectedPin.fallbackArea ?? 'NTHU Main Campus';
  const dishCount = meta?.dishCount;
  const countLabel = canteenId === undefined || metadata.error
    ? 'UNAVAILABLE'
    : dishCount === undefined ? 'LOADING…' : `${dishCount} ${dishCount === 1 ? 'DISH' : 'DISHES'}`;
  const alreadyFilteringThis = activeCanteenId === selectedPin.canteenId;

  const previewCard = (
    <View
      style={{
        width: wide ? 256 : '100%',
        padding: 14,
        gap: 9,
        borderRadius: 16,
        ...brutal.slab(4, colors.surface),
      }}
    >
      <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
        <View
          style={{
            paddingHorizontal: 10,
            paddingVertical: 4,
            borderRadius: 999,
            borderWidth: 1.5,
            borderColor: colors.ink,
            backgroundColor: palette.mint,
          }}
        >
          <Text style={{ fontFamily: typography.monoBold, fontSize: 10, letterSpacing: 1, color: palette.onAccent }}>
            SELECTED CANTEEN
          </Text>
        </View>
        <View
          style={{
            paddingHorizontal: 9,
            paddingVertical: 4,
            borderRadius: 999,
            backgroundColor: isNight ? colors.neutral : '#E3F6ED',
            borderWidth: 1.5,
            borderColor: colors.ink,
          }}
        >
          <Text accessibilityLiveRegion="polite" style={{ fontFamily: typography.monoBold, fontSize: 11, color: colors.primary }}>
            {countLabel}
          </Text>
        </View>
      </View>

      <View style={{ gap: 2 }}>
        <Text numberOfLines={1} style={{ fontFamily: typography.displayBold, fontSize: 18, lineHeight: 24, color: colors.text }}>
          {title}
        </Text>
        <Text style={{ fontFamily: typography.body, fontSize: 13, color: colors.secondary }}>
          {area}
        </Text>
      </View>

      <View style={{ borderTopWidth: 1.5, borderStyle: 'dashed', borderColor: colors.border, opacity: 0.35 }} />

      {canteenId === undefined && <Text style={{ fontFamily: typography.bodyMedium, fontSize: 13, color: colors.text }}>
        This canteen is unavailable in the current catalog.
      </Text>}
      {canteenId !== undefined && metadata.error &&
        <BiteError message="Could not load the canteen summary." retry={metadata.reload} />}
      {meta && <Text numberOfLines={2} style={{ fontFamily: typography.bodyMedium, fontSize: 13, lineHeight: 18, color: colors.text }}>
        {formatShopSummary(meta.shopNames)}
      </Text>}

      <View style={{ flexDirection: 'row', gap: 8, alignItems: 'center' }}>
        {canteenId !== undefined && <Pressable
          accessibilityRole="button"
          accessibilityLabel={`View menu for ${title}`}
          onPress={() => onSelectCanteen(canteenId)}
          style={({ pressed }) => ({
            flex: 1,
            minHeight: 42,
            borderRadius: brutal.radius.button,
            paddingHorizontal: 14,
            justifyContent: 'center',
            alignItems: 'center',
            ...brutal.slab(3, alreadyFilteringThis ? palette.amber : palette.mint),
            transform: [{ translateY: pressed ? 2 : 0 }],
          })}
        >
          <Text style={{ fontFamily: typography.bodyBold, fontSize: 14, color: palette.onAccent }}>
            {alreadyFilteringThis ? 'Filtering this menu ✓' : 'View menu →'}
          </Text>
        </Pressable>}
        {alreadyFilteringThis && onResetCanteen && (
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Show all canteens"
            onPress={onResetCanteen}
            style={({ pressed }) => ({
              minHeight: 42,
              borderRadius: brutal.radius.button,
              paddingHorizontal: 12,
              justifyContent: 'center',
              alignItems: 'center',
              ...brutal.slab(3, colors.surface),
              transform: [{ translateY: pressed ? 2 : 0 }],
            })}
          >
            <Text style={{ fontFamily: typography.bodyBold, fontSize: 12, color: colors.text }}>All</Text>
          </Pressable>
        )}
      </View>
    </View>
  );

  // Exact 16:9 canvas so pin coordinates stay aligned with the base map artwork on every screen.
  const mapStage = (
    <View
      style={{
        width: wide ? '100%' : 528,
        height: wide ? undefined : 297,
        aspectRatio: wide ? 16 / 9 : undefined,
        transform: [{ scale: zoom }],
      }}
    >
      <Image
        source={MAP_BASE}
        accessibilityLabel="Illustrated map of NTHU campus canteens around Cheng Kung Lake"
        resizeMode="cover"
        style={wide ? { width: '100%', height: '100%' } : { width: 528, height: 297 }}
      />

      {isNight && (
        <View
          pointerEvents="none"
          style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(23, 18, 43, 0.28)',
          }}
        />
      )}

      {/* Cheng Kung Lake Label */}
      <View
        pointerEvents="none"
        style={{
          position: 'absolute',
          left: `${LAKE.xPct}%`,
          top: `${LAKE.yPct}%`,
          transform: [{ translateX: wide ? -56 : -72 }, { translateY: -18 }],
          alignItems: 'center',
        }}
      >
        <Text style={{ fontFamily: typography.bodyBold, fontSize: wide ? 14 : 12, color: '#1B1B1B' }}>
          {LAKE.label}
        </Text>
        <Text style={{ fontFamily: typography.bodyBold, fontSize: wide ? 13 : 11, color: '#1B1B1B' }}>
          {LAKE.sublabel}
        </Text>
      </View>

      {/* Old Auditorium Landmark Label */}
      <View
        pointerEvents="none"
        style={{
          position: 'absolute',
          left: `${OLD_AUDITORIUM.xPct}%`,
          top: `${OLD_AUDITORIUM.yPct}%`,
          transform: [{ translateX: -48 }, { translateY: -11 }],
          paddingHorizontal: 7,
          paddingVertical: 2,
          borderRadius: 6,
          backgroundColor: 'rgba(255, 253, 249, 0.88)',
          borderWidth: 1,
          borderColor: 'rgba(27, 27, 27, 0.35)',
        }}
      >
        <Text style={{ fontFamily: typography.bodyBold, fontSize: wide ? 11 : 10, color: '#1B1B1B' }}>
          {OLD_AUDITORIUM.label}
        </Text>
      </View>

      {/* Interactive Canteen Building Highlights + Clickable Pins */}
      {CANTEEN_PINS.map(pin => {
        const isSelected = selectedPin.canteenId === pin.canteenId;
        const pinCanteen = canteens.find(c => c.id === pin.canteenId);
        const pinLabel = pinCanteen?.name ?? pin.label;
        const pinDishes = isSelected ? dishCount : undefined;

        return (
          <View
            key={pin.id}
            pointerEvents="box-none"
            style={{
              position: 'absolute',
              left: `${pin.xPct}%`,
              top: `${pin.yPct}%`,
              zIndex: isSelected ? 30 : 20,
            }}
          >
            {/* Target dot pinned directly onto the building */}
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={`Select ${pinLabel}${pinDishes != null ? `, ${pinDishes} dishes` : ''}`}
              accessibilityState={{ selected: isSelected }}
              onPress={() => setSelection({ filter: activeCanteenId, id: pin.canteenId })}
              style={({ pressed }) => ({
                position: 'absolute',
                left: -PIN_SIZE / 2,
                top: -PIN_SIZE / 2,
                width: PIN_SIZE,
                height: PIN_SIZE,
                alignItems: 'center',
                justifyContent: 'center',
                transform: [{ scale: pressed ? 0.96 : 1 }],
              })}
            >
              <View
                style={{
                  width: isSelected ? 18 : 12,
                  height: isSelected ? 18 : 12,
                  borderRadius: 999,
                  backgroundColor: isSelected ? palette.mint : colors.surface,
                  borderWidth: 2,
                  borderColor: colors.ink,
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                {isSelected && (
                  <View
                    style={{
                      width: 6,
                      height: 6,
                      borderRadius: 999,
                      backgroundColor: colors.ink,
                    }}
                  />
                )}
              </View>
            </Pressable>

            {/* Clickable speech-bubble pin floating cleanly above the target dot */}
            <View
              pointerEvents="box-none"
              style={{
                position: 'absolute',
                left: -120,
                width: 240,
                bottom: isSelected ? 14 : 11,
                alignItems: 'center',
              }}
            >
              <Pressable
                accessibilityRole="button"
                accessibilityLabel={`Select ${pinLabel}${pinDishes != null ? `, ${pinDishes} dishes` : ''}`}
                accessibilityState={{ selected: isSelected }}
                onPress={() => setSelection({ filter: activeCanteenId, id: pin.canteenId })}
                style={({ pressed }) => ({
                  flexDirection: 'row',
                  alignItems: 'center',
                  gap: 6,
                  paddingHorizontal: wide ? 11 : 9,
                  paddingVertical: wide ? 6 : 5,
                  borderRadius: 999,
                  transform: [{ scale: pressed ? 0.96 : 1 }],
                  ...brutal.slab(isSelected ? 3 : 2, isSelected ? palette.mint : colors.surface),
                })}
              >
                <BiteIcon
                  name="restaurant-outline"
                  size={wide ? 14 : 12}
                  color={isSelected ? palette.onAccent : colors.primary}
                />
                <View>
                  <Text
                    numberOfLines={1}
                    style={{
                      fontFamily: typography.bodyBold,
                      fontSize: wide ? 12 : 11,
                      color: isSelected ? palette.onAccent : colors.text,
                    }}
                  >
                    {pinLabel}
                  </Text>
                  {isSelected && pinDishes != null && (
                    <Text
                      style={{
                        fontFamily: typography.monoBold,
                        fontSize: 10,
                        color: palette.onAccent,
                      }}
                    >
                      {pinDishes} {pinDishes === 1 ? 'dish' : 'dishes'}
                    </Text>
                  )}
                </View>
              </Pressable>
            </View>
          </View>
        );
      })}
    </View>
  );

  return (
    <View style={{ gap: 12 }}>
      <View
        style={{
          width: '100%',
          borderRadius: 18,
          overflow: 'hidden',
          ...brutal.slab(4, '#F7EEDB'),
        }}
      >
        {wide ? (
          mapStage
        ) : (
          <ScrollView
            ref={mobileScrollRef}
            horizontal
            showsHorizontalScrollIndicator={false}
            contentOffset={{ x: 32, y: 0 }}
            onLayout={() => {
              if (!centeredMobile.current) {
                centeredMobile.current = true;
                mobileScrollRef.current?.scrollTo({ x: 32, animated: false });
              }
            }}
          >
            {mapStage}
          </ScrollView>
        )}

        {/* Keep mobile zoom controls away from the canteen pins. */}
        <View
          style={{
            position: 'absolute',
            left: 12,
            top: wide ? undefined : 12,
            bottom: wide ? 12 : undefined,
            gap: 6,
            zIndex: 40,
          }}
        >
          <View style={{ ...brutal.slab(2, colors.surface), borderRadius: 10, overflow: 'hidden' }}>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Zoom in map"
              onPress={() => setZoom(z => Math.min(1.4, Number((z + 0.2).toFixed(2))))}
              style={({ pressed }) => ({
                width: 34,
                height: 34,
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: pressed ? colors.cream : colors.surface,
                borderBottomWidth: 1.5,
                borderColor: colors.ink,
              })}
            >
              <BiteIcon name="add-outline" size={18} color={colors.text} />
            </Pressable>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Zoom out map"
              onPress={() => setZoom(z => Math.max(1, Number((z - 0.2).toFixed(2))))}
              style={({ pressed }) => ({
                width: 34,
                height: 34,
                alignItems: 'center',
                justifyContent: 'center',
                backgroundColor: pressed ? colors.cream : colors.surface,
              })}
            >
              <BiteIcon name="remove-outline" size={18} color={colors.text} />
            </Pressable>
          </View>
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Reset map zoom"
            onPress={() => setZoom(1)}
            style={({ pressed }) => ({
              width: 34,
              height: 34,
              borderRadius: 10,
              alignItems: 'center',
              justifyContent: 'center',
              ...brutal.slab(2, pressed ? colors.cream : colors.surface),
            })}
          >
            <BiteIcon name="locate-outline" size={18} color={colors.text} />
          </Pressable>
        </View>

        {/* Desktop Floating Preview Card (Bottom-Right over Open Lawn) */}
        {wide && (
          <View style={{ position: 'absolute', right: 14, bottom: 14, zIndex: 40 }}>
            {previewCard}
          </View>
        )}
      </View>

      {/* Mobile Docked Preview Card Below Map */}
      {!wide && previewCard}
    </View>
  );
}
