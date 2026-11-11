import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { Pressable, ScrollView, Text, View } from 'react-native';
import { ApiError } from '../../src/api/client.ts';
import type {
  DailyPlanResponse, Diet, Dish, MealSlot, Plan, PlannerMode, PlannerResponse, PreferenceTag,
} from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { BiteIcon } from '../../src/components/BiteIcon';
import { MealJournal } from '../../src/components/MealJournal';
import { DishCard } from '../../src/components/DishCard';
import { NutritionSummary, type NutritionTotals } from '../../src/components/NutritionSummary';
import { MotionView } from '../../src/motion/MotionView';
import { colors, typography } from '../../src/components/tokens';
import {
  BiteButton, BiteCard, BiteEmptyState, BiteError, BiteInput, BiteLoadingState,
  BiteSheet, IconButton, PageHeader, Screen, layout,
} from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { wholeTwd } from '../../src/validation.ts';

const tags: PreferenceTag[] = ['rice', 'noodles', 'soup', 'light', 'comfort'];

const MODES: { id: PlannerMode; label: string; icon: React.ComponentProps<typeof BiteIcon>['name']; desc: string }[] = [
  { id: 'balanced', label: 'Balanced', icon: 'options-outline', desc: 'Preferences & budget' },
  { id: 'budget', label: 'Cost Saver', icon: 'wallet-outline', desc: 'Lowest total cost' },
  { id: 'nutrition', label: 'High Protein', icon: 'nutrition-outline', desc: 'Maximize total protein' },
  { id: 'calories', label: 'Calorie Target', icon: 'flame-outline', desc: 'Match your calorie target' },
  { id: 'survival', label: 'End-of-Month Saver', icon: 'receipt-outline', desc: 'Maximize calories per TWD' },
];

function getTaipeiDate(d: Date = new Date()): string {
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Taipei', year: 'numeric', month: '2-digit', day: '2-digit',
  }).formatToParts(d);
  const year = parts.find(p => p.type === 'year')?.value ?? '2026';
  const month = parts.find(p => p.type === 'month')?.value ?? '10';
  const day = parts.find(p => p.type === 'day')?.value ?? '12';
  return `${year}-${month}-${day}`;
}

function addDays(dateStr: string, days: number): string {
  const [y, m, d] = dateStr.split('-').map(Number);
  const date = new Date(Date.UTC(y, m - 1, d + days));
  return date.toISOString().slice(0, 10);
}

function nutritionFor(dishes: Dish[]): NutritionTotals {
  function metric(field: 'kcal' | 'protein_g' | 'carb_g' | 'fat_g') {
    const values = dishes.map(dish => dish[field]).filter((value): value is number => value != null);
    return { total: values.length ? Math.round(values.reduce((sum, value) => sum + value, 0) * 10) / 10 : null,
      known_meals: values.length, total_meals: dishes.length };
  }
  return { energy_kcal: metric('kcal'), protein_g: metric('protein_g'), carbohydrate_g: metric('carb_g'), fat_g: metric('fat_g') };
}

export default function PlannerScreen() {
  const { api } = useAuth();
  const router = useRouter();
  const params = useLocalSearchParams<{ selectedDishId?: string; action?: string; dishName?: string; canteenId?: string }>();
  const [todayStr, setTodayStr] = useState(getTaipeiDate);
  const [chosenDish, setChosenDish] = useState<Dish | null>(null);
  const [dishAction, setDishAction] = useState<'plan' | 'log' | null>(null);
  const [contextLoading, setContextLoading] = useState(false);
  const [contextRevision, setContextRevision] = useState(0);
  const [contextError, setContextError] = useState<string | null>(null);
  const [chosenSlot, setChosenSlot] = useState<MealSlot>('lunch');
  const consumeLogRequest = useCallback(() => setDishAction(null), []);
  useEffect(() => {
    const timer = setInterval(() => setTodayStr(getTaipeiDate()), 60000);
    return () => clearInterval(timer);
  }, []);
  useEffect(() => {
    if (!params.selectedDishId) return;
    const controller = new AbortController();
    setChosenDish(null); setDishAction(null); setContextError(null);
    const id = typeof params.selectedDishId === 'string' ? Number(params.selectedDishId) : NaN;
    const action = params.action;
    if (typeof params.selectedDishId !== 'string' || !/^[1-9]\d*$/.test(params.selectedDishId) ||
        !Number.isSafeInteger(id) || (action !== 'plan' && action !== 'log')) {
      setContextLoading(false);
      setContextError('This dish link is invalid. Choose a dish from Discover.');
      return;
    }
    setContextLoading(true);
    void (async () => {
      try {
        // The link is only a hint. Resolve the ID against the current server catalog.
        let selected: Dish | undefined;
        let offset = 0;
        do {
          const page = await api.dishes({ offset, limit: 100 }, controller.signal);
          selected = page.items.find(dish => dish.id === id && dish.available);
          offset += page.items.length;
          if (selected || !page.items.length || offset >= page.total) break;
        } while (!controller.signal.aborted);
        if (controller.signal.aborted) return;
        if (!selected) throw new Error('This dish is no longer available. Choose another dish from Discover.');
        setChosenDish(selected); setDishAction(action);
        router.setParams({ selectedDishId: undefined, action: undefined, dishName: undefined, canteenId: undefined });
      } catch (reason) {
        if (!controller.signal.aborted) setContextError(reason instanceof Error ? reason.message : 'Could not load this dish.');
      } finally { if (!controller.signal.aborted) setContextLoading(false); }
    })();
    return () => controller.abort();
  }, [api, params.selectedDishId, params.action, router, contextRevision]);
  const [selectedDate, setSelectedDate] = useState<string>(todayStr);
  const [weekOffset, setWeekOffset] = useState<number>(0);

  // Daily Plan State for the selected date
  const [savedPlan, setSavedPlan] = useState<DailyPlanResponse | null>(null);
  const [loadingPlan, setLoadingPlan] = useState(false);
  const [scheduledDates, setScheduledDates] = useState<Set<string>>(new Set());

  // Generation Modal & Optimization State
  const [budget, setBudget] = useState('200');
  const [meals, setMeals] = useState(2);
  const [diet, setDiet] = useState<Diet>('any');
  const [preferences, setPreferences] = useState<PreferenceTag[]>([]);
  const [canteenId, setCanteenId] = useState<number | undefined>();
  const [mode, setMode] = useState<PlannerMode>('balanced');
  const [targetKcal, setTargetKcal] = useState('1500');

  const [result, setResult] = useState<PlannerResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [preview, setPreview] = useState<Plan | null>(null);
  const [savingSchedule, setSavingSchedule] = useState(false);
  const [scheduleNotice, setScheduleNotice] = useState<string | null>(null);
  const [planError, setPlanError] = useState<string | null>(null);
  const planRequest = useRef<AbortController | null>(null);
  const scheduleRequest = useRef<AbortController | null>(null);
  const mutationBusy = useRef(false);

  const request = useRef<AbortController | null>(null);
  const loadCanteens = useCallback((signal: AbortSignal) => api.canteens(signal), [api]);
  const canteens = useResource(loadCanteens);

  // Compute 7 days of the week based on weekOffset
  const weekDays = useMemo(() => {
    const [y, m, d] = todayStr.split('-').map(Number);
    const curr = new Date(Date.UTC(y, m - 1, d));
    // Determine Monday of the week
    const dayOfWeek = curr.getUTCDay(); // 0 is Sun, 1 is Mon
    const diffToMon = (dayOfWeek === 0 ? -6 : 1) - dayOfWeek + (weekOffset * 7);
    const mondayStr = addDays(todayStr, diffToMon);

    const days = [];
    const dayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    for (let i = 0; i < 7; i++) {
      const dateStr = addDays(mondayStr, i);
      const isToday = dateStr === todayStr;
      const isSelected = dateStr === selectedDate;
      const hasPlan = scheduledDates.has(dateStr);
      days.push({
        dateStr,
        dayName: dayNames[i],
        dayNum: dateStr.split('-')[2],
        isToday,
        isSelected,
        hasPlan,
      });
    }
    return days;
  }, [selectedDate, weekOffset, todayStr, scheduledDates]);

  // Load schedule summary for current month
  const refreshSchedule = useCallback(async () => {
    scheduleRequest.current?.abort();
    const controller = new AbortController(); scheduleRequest.current = controller;
    try {
      const startStr = addDays(selectedDate, -15);
      const endStr = addDays(selectedDate, 20);
      const summaries = await api.planSchedule(startStr, endStr, controller.signal);
      if (!controller.signal.aborted) setScheduledDates(new Set(summaries.map(s => s.date)));
    } catch {
      // non-fatal
    }
  }, [api, selectedDate]);

  // Load Daily Plan whenever selectedDate changes
  const loadDailyPlan = useCallback(async (date: string) => {
    planRequest.current?.abort();
    const controller = new AbortController();
    planRequest.current = controller;
    setLoadingPlan(true); setPlanError(null); setSavedPlan(null); setPreview(null); setError(null); setScheduleNotice(null);
    try {
      const plan = await api.dailyPlan(date, controller.signal);
      if (!controller.signal.aborted) setSavedPlan(plan);
    } catch (reason) {
      if (!controller.signal.aborted && !(reason instanceof ApiError && reason.status === 404)) {
        setPlanError(reason instanceof Error ? reason.message : 'Could not load this date.');
      }
    } finally {
      if (!controller.signal.aborted) setLoadingPlan(false);
    }
  }, [api]);

  useEffect(() => {
    void loadDailyPlan(selectedDate);
    void refreshSchedule();
  }, [selectedDate, loadDailyPlan, refreshSchedule]);

  useEffect(() => () => { request.current?.abort(); planRequest.current?.abort(); scheduleRequest.current?.abort(); }, []);

  async function generate() {
    if (busy) return;
    let amount: number;
    try {
      amount = wholeTwd(budget)!;
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Invalid budget.');
      return;
    }
    let targetNum: number | undefined;
    if (mode === 'calories') {
      const parsed = Number(targetKcal.trim());
      if (!/^\d+$/.test(targetKcal.trim()) || !Number.isSafeInteger(parsed) || parsed < 100 || parsed > 5000) {
        setError('Target kcal must be between 100 and 5000 kcal.');
        return;
      }
      targetNum = parsed;
    }

    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    setBusy(true);
    setResult(null);
    setError(null);
    try {
      const response = await api.plan({
        budget_twd: amount,
        meals,
        diet,
        preferred_tags: preferences,
        canteen_id: canteenId,
        mode,
        target_kcal: targetNum,
      }, controller.signal);
      if (!controller.signal.aborted) setResult(response);
    } catch (reason) {
      if (!controller.signal.aborted) {
        setError(reason instanceof ApiError ? reason.message : 'Could not plan meals.');
      }
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  }

  async function savePlanToDate(planToSave: Plan) {
    if (mutationBusy.current || loadingPlan) return;
    mutationBusy.current = true;
    setSavingSchedule(true);
    setError(null);
    try {
      const slots: { slot: 'breakfast' | 'lunch' | 'dinner' | 'snack'; dish_id: number }[] = [];
      const slotNames: ('breakfast' | 'lunch' | 'dinner' | 'snack')[] = ['breakfast', 'lunch', 'dinner', 'snack'];
      planToSave.dishes.forEach((d, idx) => {
        slots.push({
          slot: slotNames[idx] ?? 'snack',
          dish_id: d.id,
        });
      });

      const saved = await api.saveDailyPlan({
        plan_date: selectedDate,
        budget_twd: wholeTwd(budget) ?? planToSave.total_twd,
        dish_ids: planToSave.dishes.map(d => d.id),
        mode: planToSave.mode ?? mode,
        meal_slots: slots,
      });
      setSavedPlan(saved);
      setPreview(null);
      setGenerating(false);
      void refreshSchedule();
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : 'Cannot save plan to schedule.');
    } finally {
      mutationBusy.current = false; setSavingSchedule(false);
    }
  }

  async function repeatPlan(days: number) {
    if (!savedPlan || mutationBusy.current || savedPlan.plan_date !== selectedDate) return;
    mutationBusy.current = true;
    const targetDate = addDays(selectedDate, days);
    setSavingSchedule(true); setError(null); setScheduleNotice(null);
    try {
      try {
        const existing = await api.dailyPlan(targetDate);
        if (existing) {
          setError(`A plan already exists for ${targetDate}. Open that date to review it before replacing it.`);
          return;
        }
      } catch (reason) {
        if (!(reason instanceof ApiError && reason.status === 404)) throw reason;
      }
      await api.saveDailyPlan({ plan_date: targetDate, budget_twd: savedPlan.budget_twd,
        dish_ids: savedPlan.dishes.map(dish => dish.id), mode: savedPlan.mode as PlannerMode,
        meal_slots: savedPlan.meal_slots.map(item => ({ slot: item.slot as 'breakfast' | 'lunch' | 'dinner' | 'snack', dish_id: item.dish.id })) });
      setScheduleNotice(`Plan copied to ${targetDate}. Actual meals were not logged.`);
      void refreshSchedule();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not repeat this plan.');
    } finally { mutationBusy.current = false; setSavingSchedule(false); }
  }

  async function deleteCurrentPlan() {
    if (!savedPlan || mutationBusy.current || savedPlan.plan_date !== selectedDate) return;
    mutationBusy.current = true;
    setSavingSchedule(true);
    try {
      await api.deleteDailyPlan(selectedDate);
      setSavedPlan(null);
      void refreshSchedule();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not clear this plan.');
    } finally {
      mutationBusy.current = false; setSavingSchedule(false);
    }
  }

  async function saveChosenDish() {
    if (!chosenDish || mutationBusy.current || loadingPlan || planError || (savedPlan && savedPlan.plan_date !== selectedDate)) return;
    const existing = savedPlan?.dishes ?? [];
    if (existing.some(dish => dish.id === chosenDish.id)) {
      setContextError('This dish is already in this plan. Choose another dish or record it in your journal.'); return;
    }
    if (existing.length >= 6) { setContextError('This plan already has six dishes. Build a replacement plan to change it.'); return; }
    const nextDishes = [...existing, chosenDish];
    const nextBudget = Math.max(savedPlan?.budget_twd ?? 0, nextDishes.reduce((sum, dish) => sum + dish.price_twd, 0));
    if (nextBudget < 1 || nextBudget > 3000) { setContextError('The plan must fit a budget from NT$ 1 to 3000.'); return; }
    mutationBusy.current = true; setSavingSchedule(true); setContextError(null);
    try {
      const saved = await api.saveDailyPlan({ plan_date: selectedDate, budget_twd: nextBudget,
        dish_ids: nextDishes.map(dish => dish.id), mode: (savedPlan?.mode as PlannerMode) ?? 'balanced',
        meal_slots: [...(savedPlan?.meal_slots ?? []).map(item => ({ slot: item.slot as MealSlot, dish_id: item.dish.id })),
          { slot: chosenSlot, dish_id: chosenDish.id }] });
      setSavedPlan(saved); setDishAction(null); setChosenDish(null);
      setScheduleNotice(`Dish added to ${selectedDate}. Record it in your journal after eating.`);
      void refreshSchedule();
    } catch (reason) { setContextError(reason instanceof Error ? reason.message : 'Could not schedule this dish.'); }
    finally { mutationBusy.current = false; setSavingSchedule(false); }
  }

  return (
    <Screen>
      <PageHeader
        title="Make room for lunch."
        subtitle="Your meals, your budget, your week."
        action={
          <BiteButton
            variant="primary"
            title="Build a plan"
            onPress={() => {
              setPreview(null);
              setGenerating(true);
            }}
          />
        }
      />

      {/* Week strip scrolls within its card on small screens. */}
      <View style={{
        backgroundColor: colors.surface, borderRadius: 20, padding: 14,
        borderWidth: 1, borderColor: colors.border, gap: 12,
      }}>
        <View style={layout.between}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <Text style={{ fontSize: 16, fontFamily: typography.bodyBold, color: colors.text }}>
              {new Date(selectedDate + 'T00:00:00Z').toLocaleDateString(undefined, {
                timeZone: 'Asia/Taipei', month: 'long', year: 'numeric',
              })}
            </Text>
            {selectedDate === todayStr && (
              <View style={{
                backgroundColor: colors.accent, paddingHorizontal: 8, paddingVertical: 2,
                borderRadius: 10, borderWidth: 1, borderColor: colors.border,
              }}>
                <Text style={{ fontSize: 11, fontWeight: '700', color: colors.text }}>Today</Text>
              </View>
            )}
          </View>
          <View style={{ flexDirection: 'row', gap: 6 }}>
            <IconButton title="Previous week" name="chevron-back-outline" disabled={savingSchedule} onPress={() => { if (!mutationBusy.current) { setWeekOffset(w => w - 1); setSelectedDate(addDays(selectedDate, -7)); } }} />
            <BiteButton
              title="Today"
              selected={selectedDate === todayStr && weekOffset === 0}
              disabled={savingSchedule}
              onPress={() => {
                if (mutationBusy.current) return;
                setWeekOffset(0);
                setSelectedDate(todayStr);
              }}
            />
            <IconButton title="Next week" name="chevron-forward-outline" disabled={savingSchedule} onPress={() => { if (!mutationBusy.current) { setWeekOffset(w => w + 1); setSelectedDate(addDays(selectedDate, 7)); } }} />
          </View>
        </View>

        {/* 7-Day Row */}
        <ScrollView horizontal contentContainerStyle={{ flexGrow: 1, justifyContent: 'space-between', gap: 4 }}>
          {weekDays.map(item => (
            <Pressable
              key={item.dateStr}
              accessibilityRole="button"
              accessibilityLabel={`${item.dayName} ${item.dayNum}`}
              accessibilityState={{ selected: item.isSelected, disabled: savingSchedule }}
              disabled={savingSchedule}
              onPress={() => {
                if (!mutationBusy.current) setSelectedDate(item.dateStr);
              }}
              style={{
                alignItems: 'center',
                paddingVertical: 8,
                paddingHorizontal: 8,
                borderRadius: 10,
                minWidth: 44,
                backgroundColor: item.isSelected ? colors.primary : 'transparent',
                borderWidth: item.isToday && !item.isSelected ? 1 : 0,
                borderColor: colors.border,
              }}
            >
              <Text style={{
                fontSize: 11, fontWeight: '600',
                color: item.isSelected ? colors.surface : colors.muted,
              }}>
                {item.dayName}
              </Text>
              <Text style={{
                fontSize: 16, fontWeight: '700', marginTop: 2,
                color: item.isSelected ? colors.surface : colors.text,
              }}>
                {item.dayNum}
              </Text>
              {/* Dot indicator for scheduled days */}
              <View style={{
                width: 5, height: 5, borderRadius: 2.5, marginTop: 4,
                backgroundColor: item.hasPlan ? (item.isSelected ? colors.surface : colors.primary) : 'transparent',
              }} />
            </Pressable>
          ))}
        </ScrollView>
      </View>

      {contextLoading && <BiteLoadingState />}
      {contextError && <BiteError message={contextError} retry={params.selectedDishId ? () => setContextRevision(value => value + 1) : undefined} />}
      {chosenDish && (!dishAction || (dishAction === 'log' && selectedDate > todayStr)) && <View style={[layout.card, { gap: 10 }]}>
        <Text style={layout.small}>FROM DISCOVER</Text>
        {selectedDate > todayStr && <Text style={layout.small}>Choose Today or an earlier day to record a meal you have eaten.</Text>}
        <Text style={layout.heading}>{chosenDish.name}</Text>
        <View style={layout.row}>
          <BiteButton title="Plan this dish" onPress={() => { setDishAction('plan'); setContextError(null); }} />
          <BiteButton title="Log this dish" disabled={selectedDate > todayStr} onPress={() => setDishAction('log')} />
          <BiteButton title="Dismiss dish" onPress={() => setChosenDish(null)} />
        </View>
      </View>}
      {planError && <BiteError message={planError} retry={() => { void loadDailyPlan(selectedDate); }} />}
      {error && !generating && <BiteError message={error} />}
      {scheduleNotice && <Text style={layout.small} accessibilityLiveRegion="polite">{scheduleNotice}</Text>}
      {/* Main Content Area: Preview vs Saved Plan vs Empty State */}
      {loadingPlan ? (
        <BiteLoadingState />
      ) : planError ? null : preview ? (
        /* Previewing a newly generated plan option */
        <MotionView variant="reveal" triggerKey={selectedDate} style={{ gap: 16 }}>
          <View style={{
            backgroundColor: colors.surface, borderColor: colors.link, borderWidth: 2,
            borderRadius: 10, padding: 12, gap: 4,
          }}>
            <Text style={{ fontSize: 14, fontWeight: '700', color: colors.link }}>
              Previewing Plan for {selectedDate}
            </Text>
            <Text style={layout.small}>{preview.explanation}</Text>
          </View>

          <NutritionSummary
            nutrition={nutritionFor(preview.dishes)}
            totalTwd={preview.total_twd}
            budgetTwd={wholeTwd(budget) ?? preview.total_twd}
            meals={preview.dishes.length}
          />

          <View style={layout.row}>
            <BiteButton
              variant="primary"
              title={savingSchedule ? 'Saving…' : `Save to ${selectedDate}`}
              disabled={savingSchedule || loadingPlan}
              onPress={() => { void savePlanToDate(preview); }}
            />
            <BiteButton title="Cancel preview" disabled={savingSchedule} onPress={() => setPreview(null)} />
          </View>

          <Text style={layout.heading}>Meals breakdown</Text>
          {preview.dishes.map((dish, index) => {
            const slotTitle = index === 0 ? 'Breakfast' : index === 1 ? 'Lunch' : 'Dinner';
            return (
              <View key={dish.id} style={layout.section}>
                <View style={layout.between}>
                  <Text style={layout.heading}>{slotTitle}</Text>
                  {dish.kcal !== null && dish.kcal !== undefined && (
                    <Text style={{ fontSize: 13, fontWeight: '600', color: colors.muted }}>
                      {dish.kcal} kcal
                    </Text>
                  )}
                </View>
                <DishCard dish={dish} compact />
                <View style={layout.divider} />
              </View>
            );
          })}
        </MotionView>
      ) : savedPlan ? (
        /* View Saved Schedule for Selected Date (MyFitnessPal Style) */
        <View style={layout.section}>
          <View style={layout.between}>
            <View>
              <Text style={layout.heading}>Schedule for {savedPlan.plan_date}</Text>
              <Text style={layout.small}>
                Mode: {MODES.find(m => m.id === savedPlan.mode)?.label ?? savedPlan.mode}
              </Text>
            </View>
            <BiteButton
              variant="destructive"
              title={savingSchedule ? 'Deleting…' : 'Clear Plan'}
              disabled={savingSchedule}
              onPress={() => { void deleteCurrentPlan(); }}
            />
          </View>

          <NutritionSummary
            nutrition={nutritionFor(savedPlan.dishes)}
            totalTwd={savedPlan.total_twd}
            budgetTwd={savedPlan.budget_twd}
            meals={savedPlan.meal_slots.length}
          />

          <Text style={layout.small}>Planned meals · saving or repeating a plan does not record meals as eaten.</Text>
          <View style={layout.row}>
            <BiteButton title="Repeat tomorrow" disabled={savingSchedule} onPress={() => { void repeatPlan(1); }} />
            <BiteButton title="Repeat next week" disabled={savingSchedule} onPress={() => { void repeatPlan(7); }} />
          </View>
          <Text style={layout.heading}>Meals for the day</Text>
          {savedPlan.meal_slots.map((item, idx) => {
            const slotName = item.slot === 'breakfast' ? 'Breakfast'
              : item.slot === 'lunch' ? 'Lunch'
              : item.slot === 'dinner' ? 'Dinner'
              : 'Snack';
            return (
              <View key={idx} style={layout.section}>
                <View style={layout.between}>
                  <Text style={{ fontSize: 16, fontFamily: typography.bodyBold, color: colors.text }}>{slotName}</Text>
                  {item.dish.kcal !== null && item.dish.kcal !== undefined && (
                    <Text style={{ fontSize: 13, fontWeight: '600', color: colors.muted }}>
                      {item.dish.kcal} kcal
                    </Text>
                  )}
                </View>
                <DishCard dish={item.dish} compact />
                <View style={layout.divider} />
              </View>
            );
          })}

          <BiteButton
            title="Re-plan this date"
            onPress={() => {
              setPreview(null);
              setGenerating(true);
            }}
          />
        </View>
      ) : (
        /* Empty State: No Plan for Selected Date */
        <View style={layout.section}>
          <Text style={{ fontFamily: typography.displayBold, color: colors.text, fontSize: 30, lineHeight: 35 }}>Your day, one meal at a time.</Text>
          <NutritionSummary meals={0} />
          <BiteEmptyState
            title={`No plan for ${selectedDate}`}
            message="Set a budget and choose what matters today. We will build options from the current catalog."
          />
          <BiteButton
            variant="primary"
            title={`Build a plan for ${selectedDate}`}
            onPress={() => {
              setPreview(null);
              setGenerating(true);
            }}
          />
        </View>
      )}

      <MealJournal key={selectedDate} date={selectedDate} plannedDishes={savedPlan?.dishes ?? []} future={selectedDate > todayStr}
        requestedDish={dishAction === 'log' ? chosenDish : null} onRequestConsumed={consumeLogRequest} />
      <BiteSheet title="Plan this dish" visible={dishAction === 'plan' && chosenDish !== null}
        onClose={() => { if (!savingSchedule) setDishAction(null); }}>
        {chosenDish && <>
          <Text style={layout.heading}>{chosenDish.name}</Text>
          <Text style={layout.subtitle}>{chosenDish.canteen.name} · NT$ {chosenDish.price_twd}</Text>
          <Text style={layout.small}>Add to {selectedDate}{savedPlan ? ' alongside your saved meals' : ''}. This saves a plan; record the meal separately after eating.</Text>
          <Text style={layout.heading}>Meal slot</Text>
          <View style={layout.row}>{(['breakfast', 'lunch', 'dinner', 'snack'] as const).map(slot =>
            <BiteButton key={slot} title={slot.charAt(0).toUpperCase() + slot.slice(1)} selected={chosenSlot === slot}
              disabled={savingSchedule} onPress={() => setChosenSlot(slot)} />)}</View>
          <Text style={layout.small}>Plan budget: NT$ {Math.max(savedPlan?.budget_twd ?? 0,
            (savedPlan?.dishes ?? []).reduce((sum, dish) => sum + dish.price_twd, 0) + chosenDish.price_twd)}</Text>
          {contextError && <BiteError message={contextError} />}
          <BiteButton title={savingSchedule ? 'Saving…' : `Add dish to ${selectedDate}`} variant="primary"
            disabled={savingSchedule || loadingPlan || !!planError} onPress={() => { void saveChosenDish(); }} />
        </>}
      </BiteSheet>

      {/* Plan Generation Modal Sheet */}
      <BiteSheet
        title={`Plan Meals for ${selectedDate}`}
        visible={generating}
        onClose={() => { if (!savingSchedule) { request.current?.abort(); setBusy(false); setGenerating(false); } }}
      >
        <BiteInput
          label="Total budget (TWD, 1–3000)"
          value={budget}
          editable={!busy}
          onChangeText={value => { setBudget(value); setResult(null); }}
          keyboardType="number-pad"
          maxLength={4}
        />

        {/* Advance Sorting / Optimization Mode Switcher */}
        <Text style={layout.heading}>What matters for this plan?</Text>
        <View style={{ gap: 8 }}>
          {MODES.map(item => (
            <Pressable
              key={item.id}
              accessibilityRole="button"
              accessibilityLabel={item.label}
              accessibilityState={{ selected: mode === item.id, disabled: busy || savingSchedule }}
              disabled={busy || savingSchedule}
              onPress={() => {
                setMode(item.id);
                setResult(null);
              }}
              style={{
                flexDirection: 'row',
                alignItems: 'center',
                padding: 12,
                borderRadius: 8,
                borderWidth: 1.5,
                borderColor: mode === item.id ? colors.primary : colors.border,
                backgroundColor: mode === item.id ? colors.neutral : colors.surface,
              }}
            >
              <View style={{ marginRight: 10 }}><BiteIcon name={item.icon} size={22} color={colors.primary} /></View>
              <View style={{ flex: 1 }}>
                <Text style={{ fontSize: 14, fontWeight: '700', color: colors.text }}>{item.label}</Text>
                <Text style={layout.small}>{item.desc}</Text>
              </View>
              {mode === item.id && (
                <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: colors.primary }} />
              )}
            </Pressable>
          ))}
        </View>

        {mode === 'calories' && (
          <BiteInput
            label="Target calories (kcal, 100–5000)"
            value={targetKcal}
            editable={!busy}
            onChangeText={value => { setTargetKcal(value); setResult(null); }}
            keyboardType="number-pad"
            maxLength={4}
          />
        )}

        <Text style={layout.heading}>Number of meals</Text>
        <View style={layout.row}>
          {[1, 2, 3].map(value => (
            <BiteButton
              key={value}
              title={value + ' meal' + (value > 1 ? 's' : '')}
              selected={meals === value}
              disabled={busy}
              onPress={() => { setMeals(value); setResult(null); }}
            />
          ))}
        </View>

        <Text style={layout.heading}>Diet</Text>
        <View style={layout.row}>
          {(['any', 'vegetarian', 'vegan'] as const).map(value => (
            <BiteButton
              key={value}
              title={value === 'any' ? 'Any diet' : value}
              selected={diet === value}
              disabled={busy}
              onPress={() => { setDiet(value); setResult(null); }}
            />
          ))}
        </View>

        <Text style={layout.heading}>Preferences (optional)</Text>
        <View style={layout.row}>
          {tags.map(tag => (
            <BiteButton
              key={tag}
              title={tag}
              selected={preferences.includes(tag)}
              disabled={busy}
              onPress={() => {
                setPreferences(values =>
                  values.includes(tag) ? values.filter(v => v !== tag) : [...values, tag]
                );
                setResult(null);
              }}
            />
          ))}
        </View>

        <Text style={layout.heading}>Canteen</Text>
        {canteens.loading && <BiteLoadingState />}
        {canteens.error && <BiteError message={canteens.error} retry={canteens.reload} />}
        <View style={layout.row}>
          <BiteButton
            title="All canteens"
            selected={canteenId === undefined}
            disabled={busy}
            onPress={() => { setCanteenId(undefined); setResult(null); }}
          />
          {canteens.data?.map(canteen => (
            <BiteButton
              key={canteen.id}
              title={canteen.name}
              selected={canteenId === canteen.id}
              disabled={busy}
              onPress={() => { setCanteenId(canteen.id); setResult(null); }}
            />
          ))}
        </View>

        <BiteButton
          variant="primary"
          title={busy ? 'Finding best meals…' : 'Optimize Meal Plan'}
          disabled={busy}
          onPress={() => { void generate(); }}
        />

        {error && <BiteError message={error} retry={() => { void generate(); }} />}
        {busy && <BiteLoadingState />}

        {result && (
          <>
            <Text style={layout.heading}>
              Options for NT$ {result.budget_twd} · {result.meals} meals ({MODES.find(m => m.id === mode)?.label})
            </Text>
            {result.options.length === 0 && (
              <BiteEmptyState
                title="No matching plan"
                message={result.no_match_reason ?? 'Try a different budget or preferences.'}
              />
            )}
            {result.options.map((option, index) => (
              <BiteCard key={index}>
                <View style={layout.between}>
                  <Text style={layout.heading}>Option {index + 1} · NT$ {option.total_twd}</Text>
                  {option.total_kcal !== null && option.total_kcal !== undefined && (
                    <Text style={{ fontSize: 16, fontFamily: typography.bodyBold, color: colors.text }}>
                      {option.dishes.some(dish => dish.kcal == null) ? 'Known: ' : ''}{option.total_kcal} kcal
                    </Text>
                  )}
                </View>
                <Text style={{ fontSize: 13, color: colors.muted }}>
                  NT$ {option.remaining_twd} left in your budget
                  {option.total_protein_g !== null && option.total_protein_g !== undefined ? ` · ${option.total_protein_g}g ${option.dishes.some(dish => dish.protein_g == null) ? 'known ' : ''}protein` : ''}
                </Text>

                <View style={{
                  backgroundColor: colors.neutral, borderRadius: 8, padding: 10,
                  borderWidth: 1, borderColor: colors.border, marginVertical: 4,
                }}>
                  <Text style={{ fontSize: 12, lineHeight: 18, color: colors.text }}>
                    {option.explanation}
                  </Text>
                </View>

                {option.dishes.map(dish => (
                  <DishCard key={dish.id} dish={dish} compact />
                ))}

                <View style={[layout.row, { marginTop: 6 }]}>
                  <BiteButton
                    variant="primary"
                    title={`Schedule for ${selectedDate}`}
                    disabled={savingSchedule || loadingPlan}
                    onPress={() => { void savePlanToDate(option); }}
                  />
                  <BiteButton
                    title="Preview"
                    disabled={savingSchedule}
                    onPress={() => {
                      setPreview(option);
                      setGenerating(false);
                    }}
                  />
                </View>
              </BiteCard>
            ))}
          </>
        )}
      </BiteSheet>
    </Screen>
  );
}
