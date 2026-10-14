import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { ApiError } from '../../src/api/client.ts';
import type {
  DailyPlanResponse, Diet, Plan, PlannerMode, PlannerResponse, PreferenceTag,
} from '../../src/api/types.ts';
import { useAuth } from '../../src/auth/AuthProvider';
import { DishCard } from '../../src/components/DishCard';
import { NutritionSummary } from '../../src/components/NutritionSummary';
import { colors } from '../../src/components/tokens';
import {
  BiteButton, BiteCard, BiteEmptyState, BiteError, BiteInput, BiteLoadingState,
  BiteSheet, PageHeader, Screen, layout,
} from '../../src/components/ui';
import { useResource } from '../../src/hooks/useResource';
import { wholeTwd } from '../../src/validation.ts';

const tags: PreferenceTag[] = ['rice', 'noodles', 'soup', 'light', 'comfort'];

const MODES: { id: PlannerMode; label: string; icon: string; desc: string }[] = [
  { id: 'balanced', label: 'Balanced', icon: '⚖️', desc: 'Sở thích & Ngân sách' },
  { id: 'budget', label: 'Cost Saver', icon: '💰', desc: 'Rẻ nhất có thể' },
  { id: 'nutrition', label: 'High Protein', icon: '💪', desc: 'Tối ưu lượng đạm' },
  { id: 'calories', label: 'Target Calo', icon: '🔥', desc: 'Bám sát calo mục tiêu' },
  { id: 'survival', label: 'Sinh tồn cuối tháng', icon: '🆘', desc: 'Max Calo/TWD siêu tiết kiệm' },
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

export default function PlannerScreen() {
  const { api } = useAuth();
  const todayStr = useMemo(() => getTaipeiDate(), []);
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

  const request = useRef<AbortController | null>(null);
  const loadCanteens = useCallback((signal: AbortSignal) => api.canteens(signal), [api]);
  const canteens = useResource(loadCanteens);

  // Compute 7 days of the week based on weekOffset
  const weekDays = useMemo(() => {
    const [y, m, d] = selectedDate.split('-').map(Number);
    const curr = new Date(Date.UTC(y, m - 1, d));
    // Determine Monday of the week
    const dayOfWeek = curr.getUTCDay(); // 0 is Sun, 1 is Mon
    const diffToMon = (dayOfWeek === 0 ? -6 : 1) - dayOfWeek + (weekOffset * 7);
    const mondayStr = addDays(selectedDate, diffToMon);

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
    try {
      const startStr = addDays(selectedDate, -15);
      const endStr = addDays(selectedDate, 20);
      const summaries = await api.planSchedule(startStr, endStr);
      setScheduledDates(new Set(summaries.map(s => s.date)));
    } catch {
      // non-fatal
    }
  }, [api, selectedDate]);

  // Load Daily Plan whenever selectedDate changes
  const loadDailyPlan = useCallback(async (date: string) => {
    setLoadingPlan(true);
    setPreview(null);
    try {
      const plan = await api.dailyPlan(date);
      setSavedPlan(plan);
    } catch {
      setSavedPlan(null);
    } finally {
      setLoadingPlan(false);
    }
  }, [api]);

  useEffect(() => {
    void loadDailyPlan(selectedDate);
    void refreshSchedule();
  }, [selectedDate, loadDailyPlan, refreshSchedule]);

  useEffect(() => () => { request.current?.abort(); }, []);

  async function generate() {
    let amount: number;
    try {
      amount = wholeTwd(budget)!;
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Invalid budget.');
      return;
    }
    let targetNum: number | undefined;
    if (mode === 'calories') {
      const parsed = parseInt(targetKcal, 10);
      if (isNaN(parsed) || parsed < 100 || parsed > 5000) {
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
      setSavingSchedule(false);
    }
  }

  async function deleteCurrentPlan() {
    if (!savedPlan) return;
    setSavingSchedule(true);
    try {
      await api.deleteDailyPlan(selectedDate);
      setSavedPlan(null);
      void refreshSchedule();
    } catch {
      // non-fatal
    } finally {
      setSavingSchedule(false);
    }
  }

  return (
    <Screen>
      <PageHeader
        title="Meal Planner"
        subtitle="MyFitnessPal Nutrition & Google Calendar Schedule"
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

      {/* Google Calendar-Style Week Strip */}
      <View style={{
        backgroundColor: colors.surface, borderRadius: 12, padding: 14,
        borderWidth: 1, borderColor: colors.border, gap: 12,
      }}>
        <View style={layout.between}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <Text style={{ fontSize: 16, fontWeight: '700', color: colors.text }}>
              {new Date(selectedDate + 'T00:00:00Z').toLocaleDateString(undefined, {
                timeZone: 'Asia/Taipei', month: 'long', year: 'numeric',
              })}
            </Text>
            {selectedDate === todayStr && (
              <View style={{
                backgroundColor: colors.neutral, paddingHorizontal: 8, paddingVertical: 2,
                borderRadius: 10, borderWidth: 1, borderColor: colors.border,
              }}>
                <Text style={{ fontSize: 11, fontWeight: '700', color: colors.text }}>Today</Text>
              </View>
            )}
          </View>
          <View style={{ flexDirection: 'row', gap: 6 }}>
            <BiteButton title="◀" onPress={() => setWeekOffset(w => w - 1)} />
            <BiteButton
              title="Today"
              selected={selectedDate === todayStr && weekOffset === 0}
              onPress={() => {
                setWeekOffset(0);
                setSelectedDate(todayStr);
              }}
            />
            <BiteButton title="▶" onPress={() => setWeekOffset(w => w + 1)} />
          </View>
        </View>

        {/* 7-Day Row */}
        <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
          {weekDays.map(item => (
            <Pressable
              key={item.dateStr}
              accessibilityRole="button"
              accessibilityLabel={`${item.dayName} ${item.dayNum}`}
              onPress={() => {
                setSelectedDate(item.dateStr);
              }}
              style={{
                alignItems: 'center',
                paddingVertical: 8,
                paddingHorizontal: 8,
                borderRadius: 10,
                minWidth: 42,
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
        </View>
      </View>

      {/* Main Content Area: Preview vs Saved Plan vs Empty State */}
      {loadingPlan ? (
        <BiteLoadingState />
      ) : preview ? (
        /* Previewing a newly generated plan option */
        <View style={layout.section}>
          <View style={{
            backgroundColor: '#F0F8FF', borderColor: colors.link, borderWidth: 1,
            borderRadius: 10, padding: 12, gap: 4,
          }}>
            <Text style={{ fontSize: 14, fontWeight: '700', color: colors.link }}>
              Previewing Plan for {selectedDate}
            </Text>
            <Text style={layout.small}>{preview.explanation}</Text>
          </View>

          <NutritionSummary
            kcal={preview.total_kcal}
            protein={preview.total_protein_g}
            carb={preview.total_carb_g}
            fat={preview.total_fat_g}
            totalTwd={preview.total_twd}
            budgetTwd={wholeTwd(budget) ?? preview.total_twd}
            meals={preview.dishes.length}
          />

          <View style={{ flexDirection: 'row', gap: 10 }}>
            <BiteButton
              variant="primary"
              title={savingSchedule ? 'Saving…' : `Save to ${selectedDate}`}
              disabled={savingSchedule}
              onPress={() => { void savePlanToDate(preview); }}
            />
            <BiteButton title="Cancel Preview" onPress={() => setPreview(null)} />
          </View>

          <Text style={layout.heading}>Meals breakdown</Text>
          {preview.dishes.map((dish, index) => {
            const slotTitle = index === 0 ? '☀️ Breakfast' : index === 1 ? '🍲 Lunch' : '🌙 Dinner';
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
        </View>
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
            kcal={savedPlan.total_kcal}
            protein={savedPlan.total_protein_g}
            carb={savedPlan.total_carb_g}
            fat={savedPlan.total_fat_g}
            totalTwd={savedPlan.total_twd}
            budgetTwd={savedPlan.budget_twd}
            meals={savedPlan.meal_slots.length}
          />

          <Text style={layout.heading}>Meals for the day</Text>
          {savedPlan.meal_slots.map((item, idx) => {
            const slotName = item.slot === 'breakfast' ? '☀️ Breakfast (Bữa sáng)'
              : item.slot === 'lunch' ? '🍲 Lunch (Bữa trưa)'
              : item.slot === 'dinner' ? '🌙 Dinner (Bữa tối)'
              : '🍪 Snack (Bữa phụ)';
            return (
              <View key={idx} style={layout.section}>
                <View style={layout.between}>
                  <Text style={{ fontSize: 16, fontWeight: '700', color: colors.text }}>{slotName}</Text>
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
          <Text style={layout.heading}>Your day, one meal at a time.</Text>
          <NutritionSummary meals={0} />
          <BiteEmptyState
            title={`No plan for ${selectedDate}`}
            message="Choose budget, calories target or survival mode to generate your optimal meal schedule."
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

      {/* Plan Generation Modal Sheet */}
      <BiteSheet
        title={`Plan Meals for ${selectedDate}`}
        visible={generating}
        onClose={() => setGenerating(false)}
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
        <Text style={layout.heading}>Optimization & Sorting Mode</Text>
        <View style={{ gap: 8 }}>
          {MODES.map(item => (
            <Pressable
              key={item.id}
              accessibilityRole="button"
              accessibilityLabel={item.label}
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
              <Text style={{ fontSize: 20, marginRight: 10 }}>{item.icon}</Text>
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
                    <Text style={{ fontSize: 16, fontWeight: '700', color: colors.text }}>
                      {option.total_kcal} kcal
                    </Text>
                  )}
                </View>
                <Text style={{ fontSize: 13, color: colors.muted }}>
                  NT$ {option.remaining_twd} left in your budget
                  {option.total_protein_g !== null && option.total_protein_g !== undefined ? ` · ${option.total_protein_g}g protein` : ''}
                </Text>

                <View style={{
                  backgroundColor: colors.neutral, borderRadius: 8, padding: 10,
                  borderLeftWidth: 3, borderLeftColor: colors.primary, marginVertical: 4,
                }}>
                  <Text style={{ fontSize: 12, lineHeight: 18, color: colors.text }}>
                    {option.explanation}
                  </Text>
                </View>

                {option.dishes.map(dish => (
                  <DishCard key={dish.id} dish={dish} compact />
                ))}

                <View style={{ flexDirection: 'row', gap: 8, marginTop: 6 }}>
                  <BiteButton
                    variant="primary"
                    title={`Schedule for ${selectedDate}`}
                    disabled={savingSchedule}
                    onPress={() => { void savePlanToDate(option); }}
                  />
                  <BiteButton
                    title="Preview"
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
