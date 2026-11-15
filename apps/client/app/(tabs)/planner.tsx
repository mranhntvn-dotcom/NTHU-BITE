import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { Pressable, Text, View } from 'react-native';
import { ApiError } from '../../src/api/client.ts';
import type {
  DailyPlanResponse, DayScheduleSummary, DaySlot, Diet, Dish, MealSlot, Plan, PlannerMode, PlannerResponse, PreferenceTag,
} from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { BiteIcon } from '../../src/components/BiteIcon';
import { MealJournal } from '../../src/components/MealJournal';
import { Bibi } from '../../src/components/Bibi';
import { Receipt, ReceiptRule } from '../../src/components/Receipt';
import { MODES, NutritionMeters, PlanReceipt, SLOT_LABEL, WeekStrip, receiptDate } from '../../src/planner/PlannerParts';
import { MotionView } from '../../src/motion/MotionView';
import { brutal, colors, palette, typography } from '../../src/components/tokens';
import {
  BiteButton, BiteChip, BiteEmptyState, BiteError, BiteInput, BiteLoadingState,
  BiteSheet, IconButton, PageHeader, Screen, layout,
} from '../../src/components/ui';
import { toast } from '../../src/components/Toast';
import { ChatButton } from '../../src/chat/ChatButton';
import { useResource } from '../../src/hooks/useResource';
import { wholeTwd } from '../../src/validation.ts';
import { TutorialTarget, useTutorial } from '../../src/tutorial/TutorialProvider';

const tags: PreferenceTag[] = ['rice', 'noodles', 'soup', 'light', 'comfort'];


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


const DAY_SLOTS: DaySlot[] = ['breakfast', 'lunch', 'dinner'];

/** Slot of the i-th dish: the planner's own slot when it planned named meals, else day order. */
function slotFor(plan: Plan, index: number) {
  return plan.meal_slots?.[index] ?? (['breakfast', 'lunch', 'dinner'] as const)[index] ?? 'snack';
}

export default function PlannerScreen() {
  const { api } = useAuth();
  const { complete } = useTutorial();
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
  const [summaries, setSummaries] = useState<DayScheduleSummary[]>([]);

  // Generation Modal & Optimization State
  const [budget, setBudget] = useState('200');
  const [daySlots, setDaySlots] = useState<DaySlot[]>(['lunch', 'dinner']);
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
      days.push({
        dateStr,
        dayName: dayNames[i],
        dayNum: dateStr.split('-')[2],
        isToday,
        isSelected,
      });
    }
    return days;
  }, [selectedDate, weekOffset, todayStr]);

  // Load schedule summary for current month
  const refreshSchedule = useCallback(async () => {
    scheduleRequest.current?.abort();
    const controller = new AbortController(); scheduleRequest.current = controller;
    try {
      const startStr = addDays(selectedDate, -15);
      const endStr = addDays(selectedDate, 20);
      const list = await api.planSchedule(startStr, endStr, controller.signal);
      if (!controller.signal.aborted) setSummaries(list);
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
        meals: daySlots.length,
        slots: DAY_SLOTS.filter(slot => daySlots.includes(slot)),
        diet,
        preferred_tags: preferences,
        canteen_id: canteenId,
        mode,
        target_kcal: targetNum,
      }, controller.signal);
      if (!controller.signal.aborted) { setResult(response); if (response.options.length) complete('plan-print'); }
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
          slot: planToSave.meal_slots?.[idx] ?? slotNames[idx] ?? 'snack',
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
      complete('plan-save');
      toast(`Plan saved to ${receiptDate(selectedDate)}.`);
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
      setScheduleNotice(`Plan copied to ${targetDate}. Actual meals were not logged.`); toast(`Plan copied to ${targetDate}.`);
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
      setScheduleNotice(`Dish added to ${selectedDate}. Record it in your journal after eating.`); toast(`Dish added to ${selectedDate}.`);
      void refreshSchedule();
    } catch (reason) { setContextError(reason instanceof Error ? reason.message : 'Could not schedule this dish.'); }
    finally { mutationBusy.current = false; setSavingSchedule(false); }
  }

  const summaryMap = useMemo(() => new Map(summaries.map(item => [item.date, item])), [summaries]);
  const monthLabel = new Date(selectedDate + 'T00:00:00Z').toLocaleDateString('en-US', { timeZone: 'UTC', month: 'long', year: 'numeric' });
  const openBuilder = () => { setPreview(null); setGenerating(true); complete('plan-open'); };
  const goWeek = (delta: number) => { if (!mutationBusy.current) { setWeekOffset(w => w + delta); setSelectedDate(addDays(selectedDate, delta * 7)); } };
  const chip = (key: string, label: string, selected: boolean, onPress: () => void) =>
    <BiteChip key={key} label={label} selected={selected} onPress={() => { if (!busy) onPress(); }} />;
  const budgetNumber = Number(budget) || 0;
  const stepBudget = (delta: number) => { setBudget(String(Math.min(3000, Math.max(10, budgetNumber + delta)))); setResult(null); };

  return (
    <Screen>
      <PageHeader title="Planner" subtitle="Plan the day like a receipt. Stay inside your budget."
        action={<View style={layout.row}><ChatButton /><TutorialTarget id="planner-build"><BiteButton variant="primary" title="Build a plan" onPress={openBuilder} /></TutorialTarget></View>} />

      <WeekStrip days={weekDays} summaries={summaryMap} disabled={savingSchedule} monthLabel={monthLabel}
        onSelect={date => { if (!mutationBusy.current) setSelectedDate(date); }}
        onPrev={() => goWeek(-1)} onNext={() => goWeek(1)}
        onToday={() => { if (!mutationBusy.current) { setWeekOffset(0); setSelectedDate(todayStr); } }} />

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

      {loadingPlan ? <BiteLoadingState /> : planError ? null : preview ? (
        <MotionView variant="reveal" triggerKey={selectedDate} style={{ gap: 16 }}>
          <PlanReceipt testID="planner-preview" date={selectedDate} mode={preview.mode ?? mode}
            slots={preview.dishes.map((dish, index) => ({ slot: slotFor(preview, index), dish }))}
            budget={wholeTwd(budget) ?? preview.total_twd} total={preview.total_twd} stamp={{ label: 'PREVIEW', tone: colors.secondary }}>
            <Text style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 12, lineHeight: 18 }}>{preview.explanation}</Text>
          </PlanReceipt>
          <NutritionMeters dishes={preview.dishes} />
          <View style={layout.row}>
            <BiteButton variant="primary" title={savingSchedule ? 'Saving…' : 'Save this plan'}
              disabled={savingSchedule || loadingPlan} onPress={() => { void savePlanToDate(preview); }} />
            <BiteButton title="Back to options" disabled={savingSchedule} onPress={() => { setPreview(null); setGenerating(true); }} />
          </View>
        </MotionView>
      ) : savedPlan ? (
        <MotionView variant="reveal" triggerKey={selectedDate} style={{ gap: 16 }}>
          <TutorialTarget id="planner-saved"><PlanReceipt testID="planner-saved" date={savedPlan.plan_date} mode={savedPlan.mode} slots={savedPlan.meal_slots}
            budget={savedPlan.budget_twd} total={savedPlan.total_twd} stamp={{ label: 'PLANNED' }} /></TutorialTarget>
          <NutritionMeters dishes={savedPlan.dishes} />
          <Text style={layout.small}>A plan is not a meal log. After eating, record it in your journal below.</Text>
          <View style={layout.row}>
            <BiteButton title="Repeat tomorrow" disabled={savingSchedule} onPress={() => { void repeatPlan(1); }} />
            <BiteButton title="Repeat next week" disabled={savingSchedule} onPress={() => { void repeatPlan(7); }} />
            <BiteButton title="Re-plan" disabled={savingSchedule} onPress={openBuilder} />
            <BiteButton variant="destructive" title={savingSchedule ? 'Clearing…' : 'Clear plan'} disabled={savingSchedule}
              onPress={() => { void deleteCurrentPlan(); }} />
          </View>
        </MotionView>
      ) : (
        <Receipt testID="planner-empty" title="BITE · DAY PLAN" meta={receiptDate(selectedDate)}>
          <View style={{ alignItems: 'center', gap: 8, paddingVertical: 8 }}>
            <Bibi mood="thinking" small />
            <Text style={{ fontFamily: typography.displayBold, color: colors.text, fontSize: 20, textAlign: 'center' }}>Nothing planned yet</Text>
            <Text style={[layout.small, { textAlign: 'center' }]}>Set a budget, pick what matters, and get plan options from the current menu.</Text>
          </View>
          <ReceiptRule />
          <BiteButton variant="primary" title="Build a plan for this day" onPress={openBuilder} />
        </Receipt>
      )}

      <MealJournal key={selectedDate} date={selectedDate} plannedDishes={savedPlan?.dishes ?? []} future={selectedDate > todayStr}
        requestedDish={dishAction === 'log' ? chosenDish : null} onRequestConsumed={consumeLogRequest} />

      <BiteSheet title="Plan this dish" visible={dishAction === 'plan' && chosenDish !== null}
        onClose={() => { if (!savingSchedule) setDishAction(null); }}>
        {chosenDish && <>
          <Text style={layout.heading}>{chosenDish.name}</Text>
          <Text style={layout.subtitle}>{chosenDish.canteen.name} · NT$ {chosenDish.price_twd}</Text>
          <Text style={layout.small}>Add to {receiptDate(selectedDate)}{savedPlan ? ' alongside your saved meals' : ''}. This saves a plan; record the meal after eating.</Text>
          <Text style={layout.heading}>Meal slot</Text>
          <View style={layout.row}>{(['breakfast', 'lunch', 'dinner', 'snack'] as const).map(slot =>
            <BiteChip key={slot} label={SLOT_LABEL[slot]} selected={chosenSlot === slot}
              onPress={() => { if (!savingSchedule) setChosenSlot(slot); }} />)}</View>
          <Text style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 12 }}>PLAN BUDGET NT$ {Math.max(savedPlan?.budget_twd ?? 0,
            (savedPlan?.dishes ?? []).reduce((sum, dish) => sum + dish.price_twd, 0) + chosenDish.price_twd)}</Text>
          {contextError && <BiteError message={contextError} />}
          <BiteButton title={savingSchedule ? 'Saving…' : 'Add dish to this day'} variant="primary"
            disabled={savingSchedule || loadingPlan || !!planError} onPress={() => { void saveChosenDish(); }} />
        </>}
      </BiteSheet>

      <BiteSheet title={`Build a plan · ${receiptDate(selectedDate)}`} visible={generating}
        scrollKey={result ? 'result-' + result.options.length + '-' + result.budget_twd + '-' + daySlots.join('-') : 'form'}
        footer={<>
          {error && <BiteError message={error} retry={() => { void generate(); }} />}
          <TutorialTarget id="plan-print"><BiteButton variant="primary" title={busy ? 'Finding the best meals…' : result ? 'Print new options' : 'Print plan options'}
            disabled={busy} onPress={() => { void generate(); }} /></TutorialTarget>
        </>}
        onClose={() => { if (!savingSchedule) { request.current?.abort(); setBusy(false); setGenerating(false); } }}>
        {busy && <BiteLoadingState />}
        {result && <>
          <Text style={{ fontFamily: typography.monoBold, fontSize: 12, letterSpacing: 2, color: colors.secondary }}>YOUR OPTIONS · SCROLL DOWN TO CHANGE THE FILTERS</Text>
          <Text style={layout.heading}>{result.options.length} option{result.options.length === 1 ? '' : 's'} · NT$ {result.budget_twd} · {result.options[0]?.meal_slots?.length ? result.options[0].meal_slots.map(slot => SLOT_LABEL[slot]).join(' + ') : `${result.meals} meal${result.meals === 1 ? '' : 's'}`}</Text>
          {result.options.length === 0 && <BiteEmptyState title="No matching plan"
            message={result.no_match_reason ?? 'Try a different budget or preferences.'} />}
          {/* Wrapping cards: every option is visible without sideways scrolling (mouse users included). */}
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 14, paddingVertical: 10 }}>
            {result.options.map((option, index) => <MotionView key={index} variant="card" delay={index * 0.08}
              style={{ flexGrow: 1, flexBasis: 280, maxWidth: 460, gap: 10 }}>
              <PlanReceipt date={selectedDate} mode={option.mode ?? mode} budget={result.budget_twd} total={option.total_twd}
                slots={option.dishes.map((dish, i) => ({ slot: slotFor(option, i), dish }))}
                stamp={{ label: `#${index + 1}`, tone: colors.secondary }}>
                <Text numberOfLines={4} style={{ fontFamily: typography.mono, color: colors.secondary, fontSize: 11, lineHeight: 16 }}>{option.explanation}</Text>
              </PlanReceipt>
              <View style={layout.row}>
                {index === 0 ? <TutorialTarget id="plan-save"><BiteButton variant="primary" title="Save" disabled={savingSchedule || loadingPlan} onPress={() => { void savePlanToDate(option); }} /></TutorialTarget>
                  : <BiteButton variant="primary" title="Save" disabled={savingSchedule || loadingPlan} onPress={() => { void savePlanToDate(option); }} />}
                <BiteButton title="Preview" disabled={savingSchedule} onPress={() => { setPreview(option); setGenerating(false); }} />
              </View>
            </MotionView>)}
          </View>
        </>}
        {result && <View style={{ borderTopWidth: 2, borderStyle: 'dashed', borderColor: colors.ink, opacity: 0.5 }} />}
        <TutorialTarget id="plan-budget" style={{ gap: 16 }}><Text style={layout.heading}>Budget</Text>
        <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 8 }}>
          <IconButton title="Lower budget by 10" name="remove-outline" disabled={busy} onPress={() => stepBudget(-10)} />
          <View style={{ flex: 1 }}><BiteInput label="Total budget (NT$, 1–3000)" value={budget} editable={!busy}
            onChangeText={value => { setBudget(value); setResult(null); }} keyboardType="number-pad" maxLength={4} /></View>
          <IconButton title="Raise budget by 10" name="add-outline" disabled={busy} onPress={() => stepBudget(10)} />
        </View></TutorialTarget>
        <Text style={layout.heading}>Which meals?</Text>
        <View style={layout.row}>{DAY_SLOTS.map(slot => chip(slot, SLOT_LABEL[slot], daySlots.includes(slot), () => {
          // At least one meal stays selected; order always follows the day.
          setDaySlots(current => current.includes(slot) ? (current.length > 1 ? current.filter(s => s !== slot) : current) : [...current, slot]);
          setResult(null);
        }))}</View>
        <Text style={layout.heading}>What matters today?</Text>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>
          {MODES.map(item => {
            const on = mode === item.id;
            return <Pressable key={item.id} accessibilityRole="button" accessibilityLabel={`${item.label}: ${item.desc}`}
              accessibilityState={{ selected: on, disabled: busy || savingSchedule }} disabled={busy || savingSchedule}
              onPress={() => { setMode(item.id); setResult(null); }}
              style={{ flexGrow: 1, flexBasis: '45%', minHeight: 64, padding: 10, gap: 4, borderRadius: 14,
                ...brutal.slab(on ? 4 : 2, on ? palette.mint : colors.surface) }}>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                <BiteIcon name={item.icon} size={18} color={on ? colors.onAccent : colors.text} />
                <Text style={{ fontFamily: typography.bodyBold, color: on ? colors.onAccent : colors.text, fontSize: 14 }}>{item.label}</Text>
              </View>
              <Text style={{ fontFamily: typography.body, color: on ? colors.onAccent : colors.secondary, fontSize: 12 }}>{item.desc}</Text>
            </Pressable>;
          })}
        </View>
        {mode === 'calories' && <BiteInput label="Target calories (kcal, 100–5000)" value={targetKcal} editable={!busy}
          onChangeText={value => { setTargetKcal(value); setResult(null); }} keyboardType="number-pad" maxLength={4} />}
        <Text style={layout.heading}>Diet</Text>
        <View style={layout.row}>{(['any', 'vegetarian', 'vegan'] as const).map(value =>
          chip(value, value === 'any' ? 'Any diet' : value.charAt(0).toUpperCase() + value.slice(1), diet === value, () => { setDiet(value); setResult(null); }))}</View>
        <Text style={layout.heading}>Cravings (optional)</Text>
        <View style={layout.row}>{tags.map(tag => chip(tag, tag.charAt(0).toUpperCase() + tag.slice(1), preferences.includes(tag), () => {
          setPreferences(values => values.includes(tag) ? values.filter(v => v !== tag) : [...values, tag]); setResult(null);
        }))}</View>
        <Text style={layout.heading}>Canteen</Text>
        {canteens.loading && <BiteLoadingState />}
        {canteens.error && <BiteError message={canteens.error} retry={canteens.reload} />}
        <View style={layout.row}>
          {chip('all', 'All canteens', canteenId === undefined, () => { setCanteenId(undefined); setResult(null); })}
          {canteens.data?.map(canteen => chip(String(canteen.id), canteen.name.replace(/^\[DEMO\]\s*/, ''), canteenId === canteen.id,
            () => { setCanteenId(canteen.id); setResult(null); }))}
        </View>
      </BiteSheet>
    </Screen>
  );
}
