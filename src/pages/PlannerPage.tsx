import { useMemo, useState } from 'react';
import { ChevronLeft, ChevronRight, Minus, Plus } from 'lucide-react';
import { CANTEENS, DISH_MAP, cleanLabel, getTaiwanNowParts } from '../data/catalog';
import { generatePlans } from '../engine/planner';
import { useBite } from '../state/BiteContext';
import type { DaySlot, Diet, Dish, MealSlot, Plan, PlannerMode, PreferenceTag } from '../types';
import { Bibi, BiteSheet, DishArt, Receipt, ReceiptLine, ReceiptRule, ReceiptTotal } from '../components/BiteUI';
import { MealJournal } from '../components/MealJournal';

const MODES: { id: PlannerMode; label: string; desc: string }[] = [
  { id: 'balanced', label: 'Balanced', desc: 'Preferences and budget' },
  { id: 'budget', label: 'Cost saver', desc: 'Lowest total cost' },
  { id: 'nutrition', label: 'High protein', desc: 'Most protein' },
  { id: 'calories', label: 'Calorie target', desc: 'Close to kcal target' },
  { id: 'survival', label: 'Month-end saver', desc: 'Most kcal per NT$' },
];

const SLOT_LABEL: Record<string, string> = {
  breakfast: 'Breakfast',
  lunch: 'Lunch',
  dinner: 'Dinner',
  snack: 'Snack',
};

const DAY_SLOTS: DaySlot[] = ['breakfast', 'lunch', 'dinner'];
const TAGS: PreferenceTag[] = ['rice', 'noodles', 'soup', 'light', 'comfort'];

function addDays(dateStr: string, days: number): string {
  const [y, m, d] = dateStr.split('-').map(Number);
  return new Date(Date.UTC(y, m - 1, d + days)).toISOString().slice(0, 10);
}

function receiptDate(iso: string): string {
  const d = new Date(iso + 'T00:00:00Z');
  const wd = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'][d.getUTCDay()];
  const mo = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'][d.getUTCMonth()];
  return `${wd} ${d.getUTCDate()} ${mo} ${d.getUTCFullYear()}`;
}

function NutritionMeters({ dishes }: { dishes: Dish[] }) {
  const sum = (fn: (d: Dish) => number | null) => {
    const vals = dishes.map(fn).filter((v): v is number => v != null);
    return vals.length ? Math.round(vals.reduce((a, b) => a + b, 0)) : null;
  };
  const knownCount = dishes.filter((d) => d.kcal != null).length;
  const tiles = [
    { label: 'Energy', val: sum((d) => d.kcal), unit: 'kcal', bg: 'var(--amber)' },
    { label: 'Protein', val: sum((d) => d.protein_g), unit: 'g', bg: 'var(--mint)' },
    { label: 'Carbs', val: sum((d) => d.carb_g), unit: 'g', bg: 'var(--pink)' },
    { label: 'Fat', val: sum((d) => d.fat_g), unit: 'g', bg: 'var(--coral)' },
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, minmax(0, 1fr))', gap: 8 }}>
        {tiles.map((t) => (
          <div
            key={t.label}
            style={{
              background: t.bg,
              color: 'var(--on-accent)',
              border: '2px solid var(--ink)',
              borderRadius: 12,
              boxShadow: '2px 2px 0 0 var(--shadow)',
              padding: '8px 10px',
            }}
          >
            <div style={{ fontWeight: 700, fontSize: 11 }}>{t.label}</div>
            <div className="font-mono" style={{ fontWeight: 700, fontSize: 17, marginTop: 2 }}>
              {t.val == null ? '?' : t.val}
            </div>
            <div className="font-mono" style={{ fontSize: 10 }}>
              {t.unit}
            </div>
          </div>
        ))}
      </div>
      {dishes.length > 0 && knownCount < dishes.length && (
        <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
          Catalog estimates for {knownCount} of {dishes.length} dishes; ? = no data.
        </div>
      )}
    </div>
  );
}

export function PlannerPage() {
  const { state, plannerLink, clearPlannerLink, saveDailyPlan, deleteDailyPlan, showToast } = useBite();
  const todayStr = getTaiwanNowParts().dateStr;
  const [selectedDate, setSelectedDate] = useState(todayStr);
  const [weekOffset, setWeekOffset] = useState(0);

  // Dish-from-Discover link handling
  const [linkedDish, setLinkedDish] = useState<Dish | null>(null);
  const [linkedAction, setLinkedAction] = useState<'plan' | 'log' | null>(null);
  const [chosenSlot, setChosenSlot] = useState<MealSlot>('lunch');

  if (plannerLink) {
    const d = DISH_MAP.get(plannerLink.dishId) ?? null;
    clearPlannerLink();
    if (d) {
      setLinkedDish(d);
      setLinkedAction(plannerLink.action);
    }
  }

  // Builder Modal State
  const [builderOpen, setBuilderOpen] = useState(false);
  const [budget, setBudget] = useState('220');
  const [daySlots, setDaySlots] = useState<DaySlot[]>(['lunch', 'dinner']);
  const [mode, setMode] = useState<PlannerMode>('balanced');
  const [targetKcal, setTargetKcal] = useState('1500');
  const [diet, setDiet] = useState<Diet>('any');
  const [preferences, setPreferences] = useState<PreferenceTag[]>([]);
  const [canteenId, setCanteenId] = useState<number | undefined>();
  const [options, setOptions] = useState<Plan[] | null>(null);
  const [noMatchReason, setNoMatchReason] = useState<string | null>(null);
  const [preview, setPreview] = useState<Plan | null>(null);
  const [builderError, setBuilderError] = useState<string | null>(null);

  const weekDays = useMemo(() => {
    const [y, m, d] = todayStr.split('-').map(Number);
    const curr = new Date(Date.UTC(y, m - 1, d));
    const dow = curr.getUTCDay();
    const diffToMon = (dow === 0 ? -6 : 1) - dow + weekOffset * 7;
    const mondayStr = addDays(todayStr, diffToMon);
    const names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    return Array.from({ length: 7 }, (_, i) => {
      const dateStr = addDays(mondayStr, i);
      return {
        dateStr,
        dayName: names[i],
        dayNum: Number(dateStr.split('-')[2]),
        isToday: dateStr === todayStr,
        isSelected: dateStr === selectedDate,
      };
    });
  }, [todayStr, weekOffset, selectedDate]);

  const monthLabel = new Date(selectedDate + 'T00:00:00Z').toLocaleDateString('en-US', {
    timeZone: 'UTC',
    month: 'long',
    year: 'numeric',
  });

  const savedPlan = state.plans[selectedDate] ?? null;
  const savedSlots = useMemo(() => {
    if (!savedPlan) return [];
    return savedPlan.meal_slots
      .map((ms) => ({ slot: ms.slot, dish: DISH_MAP.get(ms.dish_id) }))
      .filter((x): x is { slot: MealSlot; dish: Dish } => Boolean(x.dish));
  }, [savedPlan]);

  function runGenerator() {
    const b = Number(budget.trim());
    if (!/^\d+$/.test(budget.trim()) || b < 1 || b > 3000) {
      setBuilderError('Enter a whole TWD budget from 1 to 3000.');
      return;
    }
    let tk: number | undefined;
    if (mode === 'calories') {
      const parsed = Number(targetKcal.trim());
      if (!/^\d+$/.test(targetKcal.trim()) || parsed < 100 || parsed > 5000) {
        setBuilderError('Target kcal must be between 100 and 5000.');
        return;
      }
      tk = parsed;
    }
    setBuilderError(null);
    const res = generatePlans({
      budget_twd: b,
      slots: DAY_SLOTS.filter((s) => daySlots.includes(s)),
      diet,
      preferred_tags: preferences,
      canteen_id: canteenId,
      mode,
      target_kcal: tk,
    });
    setOptions(res.options);
    setNoMatchReason(res.no_match_reason);
  }

  function savePlanOption(plan: Plan) {
    saveDailyPlan({
      plan_date: selectedDate,
      budget_twd: Number(budget) || plan.total_twd,
      total_twd: plan.total_twd,
      mode: plan.mode,
      meal_slots: plan.dishes.map((d, idx) => ({
        slot: plan.meal_slots[idx] ?? 'lunch',
        dish_id: d.id,
      })),
      created_at: Math.floor(Date.now() / 1000),
    });
    setPreview(null);
    setBuilderOpen(false);
    showToast(`Plan saved to ${receiptDate(selectedDate)}.`);
  }

  function addLinkedDishToPlan() {
    if (!linkedDish) return;
    const existing = savedPlan?.meal_slots ?? [];
    if (existing.some((x) => x.dish_id === linkedDish.id)) {
      showToast('This dish is already in this day plan.');
      setLinkedAction(null);
      setLinkedDish(null);
      return;
    }
    const nextSlots = [...existing, { slot: chosenSlot, dish_id: linkedDish.id }];
    const total = nextSlots.reduce((s, item) => s + (DISH_MAP.get(item.dish_id)?.price_twd ?? 0), 0);
    saveDailyPlan({
      plan_date: selectedDate,
      budget_twd: Math.max(savedPlan?.budget_twd ?? 0, total),
      total_twd: total,
      mode: savedPlan?.mode ?? 'balanced',
      meal_slots: nextSlots,
      created_at: savedPlan?.created_at ?? Math.floor(Date.now() / 1000),
    });
    showToast(`Added ${cleanLabel(linkedDish.name)} to ${selectedDate}.`);
    setLinkedAction(null);
    setLinkedDish(null);
  }

  function repeatPlan(daysAhead: number) {
    if (!savedPlan) return;
    const targetDate = addDays(selectedDate, daysAhead);
    saveDailyPlan({
      ...savedPlan,
      plan_date: targetDate,
      created_at: Math.floor(Date.now() / 1000),
    });
    showToast(`Plan copied to ${targetDate}.`);
  }

  return (
    <div className="bite-screen">
      {/* Page Header */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h1 className="font-display" style={{ margin: 0, fontSize: 32, fontWeight: 800 }}>
            Planner
          </h1>
          <div style={{ fontSize: 15, color: 'var(--ink-soft)' }}>
            Plan the day like a receipt. Stay inside your budget.
          </div>
        </div>
        <button
          type="button"
          className="bite-btn primary"
          onClick={() => {
            setPreview(null);
            setBuilderOpen(true);
          }}
        >
          Build a plan
        </button>
      </header>

      {/* Week Strip */}
      <section style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <div className="font-display" style={{ flex: 1, fontSize: 18, fontWeight: 800 }}>
            {monthLabel}
          </div>
          <button
            type="button"
            className="bite-icon-btn"
            aria-label="Previous week"
            onClick={() => {
              setWeekOffset((w) => w - 1);
              setSelectedDate((d) => addDays(d, -7));
            }}
          >
            <ChevronLeft size={18} />
          </button>
          <button
            type="button"
            className="bite-btn amber"
            onClick={() => {
              setWeekOffset(0);
              setSelectedDate(todayStr);
            }}
          >
            Today
          </button>
          <button
            type="button"
            className="bite-icon-btn"
            aria-label="Next week"
            onClick={() => {
              setWeekOffset((w) => w + 1);
              setSelectedDate((d) => addDays(d, 7));
            }}
          >
            <ChevronRight size={18} />
          </button>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, minmax(0, 1fr))', gap: 6 }}>
          {weekDays.map((day) => {
            const p = state.plans[day.dateStr];
            return (
              <button
                key={day.dateStr}
                type="button"
                onClick={() => {
                  setSelectedDate(day.dateStr);
                  setPreview(null);
                }}
                style={{
                  padding: '8px 4px',
                  borderRadius: 12,
                  border: `2px ${day.isToday && !day.isSelected ? 'dashed' : 'solid'} var(--ink)`,
                  background: day.isSelected ? 'var(--mint)' : 'var(--surface)',
                  color: day.isSelected ? 'var(--on-accent)' : 'var(--ink)',
                  boxShadow: `${day.isSelected ? 4 : 2}px ${day.isSelected ? 4 : 2}px 0 0 var(--shadow)`,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  gap: 2,
                  cursor: 'pointer',
                }}
              >
                <span style={{ fontSize: 10, fontWeight: 700 }}>{day.dayName.toUpperCase()}</span>
                <span className="font-display" style={{ fontSize: 19, fontWeight: 800, lineHeight: 1.15 }}>
                  {day.dayNum}
                </span>
                <span className="font-mono" style={{ fontSize: 10, opacity: p ? 1 : 0.6 }}>
                  {p ? `$${p.total_twd}` : '—'}
                </span>
              </button>
            );
          })}
        </div>
      </section>

      {/* Active Plan / Preview / Empty Receipt */}
      {preview ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <Receipt
            title="BITE · DAY PLAN"
            meta={`${receiptDate(selectedDate)} · ${(MODES.find((m) => m.id === preview.mode)?.label ?? '').toUpperCase()}`}
            stamp={{ label: 'PREVIEW', tone: 'var(--ink-soft)' }}
            footer={
              <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
                {preview.explanation}
              </div>
            }
          >
            {preview.dishes.map((dish, idx) => (
              <ReceiptLine
                key={`${dish.id}-${idx}`}
                leading={<DishArt dish={dish} size={42} />}
                name={cleanLabel(dish.name)}
                sub={`${(SLOT_LABEL[preview.meal_slots[idx] ?? 'lunch'] ?? 'MEAL').toUpperCase()} · ${cleanLabel(dish.canteen.name)}${
                  dish.kcal != null ? ` · ${dish.kcal} kcal` : ''
                }`}
                amount={`$${dish.price_twd}`}
              />
            ))}
            <ReceiptRule />
            <ReceiptTotal total={preview.total_twd} budget={Number(budget) || preview.total_twd} />
          </Receipt>
          <NutritionMeters dishes={preview.dishes} />
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <button type="button" className="bite-btn primary" onClick={() => savePlanOption(preview)}>
              Save this plan
            </button>
            <button
              type="button"
              className="bite-btn"
              onClick={() => {
                setPreview(null);
                setBuilderOpen(true);
              }}
            >
              Back to options
            </button>
          </div>
        </div>
      ) : savedPlan ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <Receipt
            title="BITE · DAY PLAN"
            meta={`${receiptDate(selectedDate)} · ${(MODES.find((m) => m.id === savedPlan.mode)?.label ?? '').toUpperCase()}`}
            stamp={{ label: 'PLANNED', tone: 'var(--forest)' }}
          >
            {savedSlots.map((item, idx) => (
              <ReceiptLine
                key={`${item.dish.id}-${idx}`}
                leading={<DishArt dish={item.dish} size={42} />}
                name={cleanLabel(item.dish.name)}
                sub={`${(SLOT_LABEL[item.slot] ?? item.slot).toUpperCase()} · ${cleanLabel(item.dish.canteen.name)}${
                  item.dish.kcal != null ? ` · ${item.dish.kcal} kcal` : ''
                }`}
                amount={`$${item.dish.price_twd}`}
              />
            ))}
            <ReceiptRule />
            <ReceiptTotal total={savedPlan.total_twd} budget={savedPlan.budget_twd} />
          </Receipt>
          <NutritionMeters dishes={savedSlots.map((s) => s.dish)} />
          <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
            A plan is not a meal log. After eating, record it in your journal below.
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            <button type="button" className="bite-btn" onClick={() => repeatPlan(1)}>
              Repeat tomorrow
            </button>
            <button type="button" className="bite-btn" onClick={() => repeatPlan(7)}>
              Repeat next week
            </button>
            <button type="button" className="bite-btn" onClick={() => setBuilderOpen(true)}>
              Re-plan
            </button>
            <button
              type="button"
              className="bite-btn destructive"
              onClick={() => {
                deleteDailyPlan(selectedDate);
                showToast('Day plan cleared.');
              }}
            >
              Clear plan
            </button>
          </div>
        </div>
      ) : (
        <Receipt title="BITE · DAY PLAN" meta={receiptDate(selectedDate)}>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8, padding: '8px 0' }}>
            <Bibi mood="thinking" small />
            <div className="font-display" style={{ fontSize: 20, fontWeight: 800 }}>
              Nothing planned yet
            </div>
            <div style={{ fontSize: 13, color: 'var(--ink-soft)', textAlign: 'center' }}>
              Set a budget, pick what matters, and get plan options from the current campus menu.
            </div>
          </div>
          <ReceiptRule />
          <button type="button" className="bite-btn primary" onClick={() => setBuilderOpen(true)}>
            Build a plan for this day
          </button>
        </Receipt>
      )}

      <MealJournal
        date={selectedDate}
        plannedDishes={savedSlots.map((s) => s.dish)}
        future={selectedDate > todayStr}
        requestedDish={linkedAction === 'log' ? linkedDish : null}
        onRequestConsumed={() => {
          setLinkedAction(null);
          setLinkedDish(null);
        }}
      />

      {/* Plan a single dish from Discover */}
      <BiteSheet
        title="Plan this dish"
        visible={linkedAction === 'plan' && linkedDish !== null}
        onClose={() => {
          setLinkedAction(null);
          setLinkedDish(null);
        }}
      >
        {linkedDish && (
          <>
            <div style={{ fontWeight: 700, fontSize: 17 }}>{cleanLabel(linkedDish.name)}</div>
            <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
              {cleanLabel(linkedDish.canteen.name)} · NT$ {linkedDish.price_twd}
            </div>
            <div style={{ fontWeight: 700, fontSize: 14 }}>Meal slot</div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              {(['breakfast', 'lunch', 'dinner', 'snack'] as MealSlot[]).map((slot) => (
                <button
                  key={slot}
                  type="button"
                  className={`bite-chip ${chosenSlot === slot ? 'selected' : ''}`}
                  onClick={() => setChosenSlot(slot)}
                >
                  {SLOT_LABEL[slot]}
                </button>
              ))}
            </div>
            <button type="button" className="bite-btn primary" onClick={addLinkedDishToPlan}>
              Add dish to {receiptDate(selectedDate)}
            </button>
          </>
        )}
      </BiteSheet>

      {/* Builder Modal */}
      <BiteSheet
        title={`Build a plan · ${receiptDate(selectedDate)}`}
        visible={builderOpen}
        onClose={() => setBuilderOpen(false)}
        footer={
          <>
            {builderError && <div style={{ color: 'var(--error)', fontWeight: 700, fontSize: 13 }}>{builderError}</div>}
            <button type="button" className="bite-btn primary" onClick={runGenerator}>
              {options ? 'Print new options' : 'Print plan options'}
            </button>
          </>
        }
      >
        {options && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div className="font-mono" style={{ fontSize: 11, letterSpacing: 1.5, color: 'var(--ink-soft)' }}>
              YOUR OPTIONS · {options.length} FOUND
            </div>
            {options.length === 0 ? (
              <div className="bite-slab" style={{ padding: 14 }}>
                <div style={{ fontWeight: 700 }}>No matching plan</div>
                <div style={{ fontSize: 13, color: 'var(--ink-soft)', marginTop: 4 }}>{noMatchReason}</div>
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                {options.map((opt, idx) => (
                  <div key={idx} style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                    <Receipt
                      title="BITE · DAY PLAN"
                      meta={`${receiptDate(selectedDate)} · ${(MODES.find((m) => m.id === opt.mode)?.label ?? '').toUpperCase()}`}
                      stamp={{ label: `#${idx + 1}`, tone: 'var(--ink-soft)' }}
                      footer={
                        <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                          {opt.explanation}
                        </div>
                      }
                    >
                      {opt.dishes.map((dish, i) => (
                        <ReceiptLine
                          key={`${dish.id}-${i}`}
                          leading={<DishArt dish={dish} size={38} />}
                          name={cleanLabel(dish.name)}
                          sub={`${(SLOT_LABEL[opt.meal_slots[i] ?? 'lunch'] ?? 'MEAL').toUpperCase()} · ${cleanLabel(dish.canteen.name)}`}
                          amount={`$${dish.price_twd}`}
                        />
                      ))}
                      <ReceiptRule />
                      <ReceiptTotal total={opt.total_twd} budget={Number(budget) || opt.total_twd} />
                    </Receipt>
                    <div style={{ display: 'flex', gap: 8 }}>
                      <button type="button" className="bite-btn primary" style={{ flex: 1 }} onClick={() => savePlanOption(opt)}>
                        Save
                      </button>
                      <button
                        type="button"
                        className="bite-btn"
                        style={{ flex: 1 }}
                        onClick={() => {
                          setPreview(opt);
                          setBuilderOpen(false);
                        }}
                      >
                        Preview
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
            <hr className="bite-receipt-rule" />
          </div>
        )}

        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 14, marginBottom: 6 }}>
            Total budget (NT$, 1–3000)
          </label>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            <button
              type="button"
              className="bite-icon-btn"
              aria-label="Lower budget by 10"
              onClick={() => {
                setBudget(String(Math.max(10, (Number(budget) || 0) - 10)));
                setOptions(null);
              }}
            >
              <Minus size={18} />
            </button>
            <input
              className="bite-input"
              type="number"
              min={1}
              max={3000}
              value={budget}
              onChange={(e) => {
                setBudget(e.target.value);
                setOptions(null);
              }}
            />
            <button
              type="button"
              className="bite-icon-btn"
              aria-label="Raise budget by 10"
              onClick={() => {
                setBudget(String(Math.min(3000, (Number(budget) || 0) + 10)));
                setOptions(null);
              }}
            >
              <Plus size={18} />
            </button>
          </div>
        </div>

        <div>
          <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 8 }}>Which meals?</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {DAY_SLOTS.map((slot) => {
              const on = daySlots.includes(slot);
              return (
                <button
                  key={slot}
                  type="button"
                  className={`bite-chip ${on ? 'selected' : ''}`}
                  onClick={() => {
                    setDaySlots((cur) =>
                      cur.includes(slot) ? (cur.length > 1 ? cur.filter((s) => s !== slot) : cur) : [...cur, slot]
                    );
                    setOptions(null);
                  }}
                >
                  {SLOT_LABEL[slot]}
                </button>
              );
            })}
          </div>
        </div>

        <div>
          <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 8 }}>What matters today?</div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(180px, 1fr))', gap: 8 }}>
            {MODES.map((m) => {
              const on = mode === m.id;
              return (
                <button
                  key={m.id}
                  type="button"
                  onClick={() => {
                    setMode(m.id);
                    setOptions(null);
                  }}
                  style={{
                    padding: 10,
                    borderRadius: 12,
                    border: '2px solid var(--ink)',
                    background: on ? 'var(--mint)' : 'var(--surface)',
                    color: on ? 'var(--on-accent)' : 'var(--ink)',
                    boxShadow: `${on ? 3 : 2}px ${on ? 3 : 2}px 0 0 var(--shadow)`,
                    textAlign: 'left',
                    cursor: 'pointer',
                  }}
                >
                  <div style={{ fontWeight: 700, fontSize: 13 }}>{m.label}</div>
                  <div style={{ fontSize: 11, opacity: 0.8, marginTop: 2 }}>{m.desc}</div>
                </button>
              );
            })}
          </div>
        </div>

        {mode === 'calories' && (
          <div>
            <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
              Target calories (kcal, 100–5000)
            </label>
            <input
              className="bite-input"
              type="number"
              min={100}
              max={5000}
              value={targetKcal}
              onChange={(e) => {
                setTargetKcal(e.target.value);
                setOptions(null);
              }}
            />
          </div>
        )}

        <div>
          <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 8 }}>Diet</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {(['any', 'vegetarian', 'vegan'] as Diet[]).map((d) => (
              <button
                key={d}
                type="button"
                className={`bite-chip ${diet === d ? 'selected' : ''}`}
                onClick={() => {
                  setDiet(d);
                  setOptions(null);
                }}
              >
                {d === 'any' ? 'Any diet' : d.charAt(0).toUpperCase() + d.slice(1)}
              </button>
            ))}
          </div>
        </div>

        <div>
          <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 8 }}>Cravings (optional)</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {TAGS.map((t) => (
              <button
                key={t}
                type="button"
                className={`bite-chip ${preferences.includes(t) ? 'selected' : ''}`}
                onClick={() => {
                  setPreferences((cur) => (cur.includes(t) ? cur.filter((x) => x !== t) : [...cur, t]));
                  setOptions(null);
                }}
              >
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </button>
            ))}
          </div>
        </div>

        <div>
          <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 8 }}>Canteen</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            <button
              type="button"
              className={`bite-chip ${canteenId === undefined ? 'selected' : ''}`}
              onClick={() => {
                setCanteenId(undefined);
                setOptions(null);
              }}
            >
              All canteens
            </button>
            {CANTEENS.map((c) => (
              <button
                key={c.id}
                type="button"
                className={`bite-chip ${canteenId === c.id ? 'selected' : ''}`}
                onClick={() => {
                  setCanteenId(c.id);
                  setOptions(null);
                }}
              >
                {c.name}
              </button>
            ))}
          </div>
        </div>
      </BiteSheet>
    </div>
  );
}
