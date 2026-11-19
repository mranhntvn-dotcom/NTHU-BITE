import { useMemo, useState } from 'react';
import { DISHES, cleanLabel } from '../data/catalog';
import { useBite } from '../state/BiteContext';
import type { Dish } from '../types';
import { BiteSheet, DishArt } from './BiteUI';

export function MealJournal({
  date,
  plannedDishes = [],
  future = false,
  requestedDish,
  onRequestConsumed,
}: {
  date: string;
  plannedDishes?: Dish[];
  future?: boolean;
  requestedDish?: Dish | null;
  onRequestConsumed?: () => void;
}) {
  const { state, logMeal, removeMealLog, showToast } = useBite();
  const [open, setOpen] = useState(false);
  const [pickedDish, setPickedDish] = useState<Dish | null>(null);
  const [spend, setSpend] = useState('');
  const [finderQuery, setFinderQuery] = useState('');
  const [error, setError] = useState<string | null>(null);

  if (requestedDish && !future && !open) {
    setPickedDish(requestedDish);
    setOpen(true);
    setSpend('');
    setError(null);
    onRequestConsumed?.();
  }

  const entries = useMemo(
    () => state.mealLogs.filter((m) => m.meal_date === date),
    [state.mealLogs, date]
  );

  const finderMatches = useMemo(() => {
    const q = finderQuery.trim().toLowerCase();
    const list = q
      ? DISHES.filter((d) => `${d.name} ${d.description} ${d.canteen.name}`.toLowerCase().includes(q))
      : DISHES;
    return list.slice(0, 12);
  }, [finderQuery]);

  const knownSpend = entries.filter((e) => e.actual_spend_twd != null);
  const knownNutrition = entries.filter((e) => e.calories_kcal != null);
  const spendTotal = knownSpend.reduce((s, e) => s + (e.actual_spend_twd ?? 0), 0);
  const kcalTotal = knownNutrition.reduce((s, e) => s + (e.calories_kcal ?? 0), 0);

  function submitLog() {
    if (!pickedDish || future) return;
    const trimmed = spend.trim();
    let amount: number | null = null;
    if (trimmed !== '') {
      const parsed = Number(trimmed);
      if (!/^\d+$/.test(trimmed) || parsed < 0 || parsed > 100000) {
        setError('Enter a whole TWD amount from 0 to 100000, or leave blank.');
        return;
      }
      amount = parsed;
    }
    logMeal(pickedDish, date, amount);
    setOpen(false);
    setPickedDish(null);
    setSpend('');
    setError(null);
    showToast('Meal recorded in your private journal.');
  }

  return (
    <section
      style={{
        borderTop: '2.5px solid var(--forest)',
        paddingTop: 22,
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
      }}
    >
      <div className="font-mono" style={{ fontSize: 12, letterSpacing: 1.5, color: 'var(--tomato)', fontWeight: 700 }}>
        YOUR PRIVATE JOURNAL
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
        <h2 className="font-display" style={{ margin: 0, fontSize: 26, fontWeight: 800 }}>
          What you actually ate
        </h2>
        <button
          type="button"
          className="bite-btn primary"
          disabled={future}
          onClick={() => {
            setPickedDish(null);
            setSpend('');
            setError(null);
            setOpen(true);
          }}
        >
          Log a meal
        </button>
      </div>
      <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
        Private journal · {date}. Planned meals appear here only after you record them.
      </div>
      {future && (
        <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
          You can record actual meals on this date once it arrives in Taiwan.
        </div>
      )}

      {entries.length === 0 ? (
        <div className="bite-slab" style={{ padding: 20 }}>
          <div style={{ fontWeight: 700, fontSize: 16 }}>No meals recorded</div>
          <div style={{ fontSize: 13, color: 'var(--ink-soft)', marginTop: 4 }}>
            A saved plan is a plan. Log a meal after you have eaten it.
          </div>
        </div>
      ) : (
        <>
          <div
            style={{
              padding: 18,
              background: 'var(--cream)',
              border: '2px solid var(--ink)',
              borderRadius: 16,
              display: 'flex',
              flexDirection: 'column',
              gap: 6,
            }}
          >
            <div style={{ fontWeight: 700, fontSize: 17 }}>
              {entries.length} {entries.length === 1 ? 'meal' : 'meals'} recorded
            </div>
            <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
              {knownSpend.length ? `NT$ ${spendTotal} recorded spending` : 'Spending not recorded'} ·{' '}
              {knownSpend.length}/{entries.length} meals with an actual amount
            </div>
            <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
              {knownNutrition.length ? `${kcalTotal} known kcal` : 'Nutrition unavailable'} ·{' '}
              {knownNutrition.length}/{entries.length} meals with catalog nutrition
            </div>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {entries.map((item) => (
              <div
                key={item.id}
                className="bite-slab-sm"
                style={{
                  padding: 14,
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: 12,
                }}
              >
                <div style={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
                  <div style={{ fontWeight: 700, fontSize: 15 }}>{cleanLabel(item.dish_name)}</div>
                  <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
                    {cleanLabel(item.canteen_name)} ·{' '}
                    {item.actual_spend_twd == null ? 'Actual spend unknown' : `NT$ ${item.actual_spend_twd} spent`}
                  </div>
                  <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
                    {item.calories_kcal == null
                      ? 'Nutrition unavailable'
                      : `${item.calories_kcal} kcal · ${item.protein_g ?? 0}g P · ${item.carbs_g ?? 0}g C · ${item.fat_g ?? 0}g F`}
                  </div>
                </div>
                <button
                  type="button"
                  className="bite-btn destructive"
                  style={{ minHeight: 38, padding: '6px 12px', fontSize: 12 }}
                  onClick={() => {
                    removeMealLog(item.id);
                    showToast('Meal removed from journal.');
                  }}
                >
                  Remove meal
                </button>
              </div>
            ))}
          </div>
        </>
      )}

      <BiteSheet title="Record a meal" visible={open} onClose={() => setOpen(false)}>
        <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
          Record a meal you ate on {date}. Catalog nutrition is an estimate; actual spending is optional.
        </div>

        {!pickedDish ? (
          <>
            {plannedDishes.length > 0 && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                <div style={{ fontWeight: 700, fontSize: 15 }}>Choose from your plan</div>
                {plannedDishes.map((d, idx) => (
                  <button
                    key={`${d.id}-${idx}`}
                    type="button"
                    className="bite-btn"
                    style={{ justifyContent: 'flex-start' }}
                    onClick={() => {
                      setPickedDish(d);
                      setSpend(String(d.price_twd));
                    }}
                  >
                    <DishArt dish={d} size={32} />
                    <span>
                      {cleanLabel(d.name)} · NT$ {d.price_twd}
                    </span>
                  </button>
                ))}
              </div>
            )}

            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              <label style={{ fontWeight: 700, fontSize: 14 }}>Find any campus dish</label>
              <input
                className="bite-input"
                value={finderQuery}
                onChange={(e) => setFinderQuery(e.target.value)}
                placeholder="Search curry, dumplings, burger…"
              />
              <div style={{ display: 'flex', flexDirection: 'column', gap: 6, maxHeight: 260, overflowY: 'auto' }}>
                {finderMatches.map((d) => (
                  <button
                    key={d.id}
                    type="button"
                    onClick={() => {
                      setPickedDish(d);
                      setSpend(String(d.price_twd));
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 10,
                      padding: 8,
                      borderRadius: 10,
                      border: '1.5px solid var(--ink)',
                      background: 'var(--surface)',
                      cursor: 'pointer',
                      textAlign: 'left',
                    }}
                  >
                    <DishArt dish={d} size={36} />
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ fontWeight: 700, fontSize: 13 }}>{cleanLabel(d.name)}</div>
                      <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                        {cleanLabel(d.canteen.name)}
                      </div>
                    </div>
                    <span className="font-mono" style={{ fontWeight: 700, fontSize: 13 }}>
                      NT$ {d.price_twd}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          </>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <DishArt dish={pickedDish} size={48} />
              <div>
                <div style={{ fontWeight: 700, fontSize: 16 }}>{cleanLabel(pickedDish.name)}</div>
                <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
                  {cleanLabel(pickedDish.canteen.name)} · NT$ {pickedDish.price_twd} catalog price
                </div>
              </div>
            </div>

            <div>
              <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
                Actual amount paid (TWD, optional)
              </label>
              <input
                className="bite-input"
                type="number"
                min={0}
                max={100000}
                value={spend}
                onChange={(e) => setSpend(e.target.value)}
                placeholder="Leave blank if unknown"
              />
            </div>

            {error && <div style={{ color: 'var(--error)', fontWeight: 700, fontSize: 13 }}>{error}</div>}

            <button type="button" className="bite-btn primary" onClick={submitLog}>
              I ate this · record meal
            </button>
            <button type="button" className="bite-btn" onClick={() => setPickedDish(null)}>
              Choose another dish
            </button>
          </div>
        )}
      </BiteSheet>
    </section>
  );
}
