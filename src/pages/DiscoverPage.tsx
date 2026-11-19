import { useMemo, useState } from 'react';
import { ChevronRight, RotateCcw, SlidersHorizontal } from 'lucide-react';
import { CANTEENS, DISHES, SHOPS, cleanLabel, getTaiwanNowParts, shopStatus } from '../data/catalog';
import { useBite } from '../state/BiteContext';
import type { Diet, Dish, PreferenceTag, SortOption } from '../types';
import { BibiSearch } from '../components/BibiSearch';
import { DishArt } from '../components/BiteUI';
import { DishSheet } from '../components/DishSheet';
import { TodayQuests } from '../components/TodayQuests';

const CATEGORIES: { label: string; value: PreferenceTag }[] = [
  { label: 'Rice', value: 'rice' },
  { label: 'Noodles', value: 'noodles' },
  { label: 'Soup', value: 'soup' },
  { label: 'Light', value: 'light' },
  { label: 'Comfort', value: 'comfort' },
];

const SORT_OPTIONS: { label: string; value: SortOption }[] = [
  { label: 'Default', value: 'id' },
  { label: 'Price: Low–High', value: 'price_asc' },
  { label: 'Price: High–Low', value: 'price_desc' },
  { label: 'Name: A–Z', value: 'name' },
];

const TONES = ['var(--coral)', 'var(--mint)', 'var(--pink)', 'var(--amber)', 'var(--cream)'];

function mealWindowLabel() {
  const tw = getTaiwanNowParts();
  const day = `${tw.weekdayShort.toUpperCase()} ${tw.dateStr}`;
  if (tw.totalMinutes >= 660 && tw.totalMinutes <= 810) {
    return { greeting: 'Lunch time', label: `${day} · LUNCH WINDOW 11:00–13:30` };
  }
  if (tw.totalMinutes >= 1020 && tw.totalMinutes <= 1200) {
    return { greeting: 'Dinner time', label: `${day} · DINNER WINDOW 17:00–20:00` };
  }
  if (tw.totalMinutes < 660) {
    return { greeting: 'Morning', label: `${day} · LUNCH OPENS 11:00` };
  }
  if (tw.totalMinutes < 1020) {
    return { greeting: "Snack o'clock", label: `${day} · DINNER OPENS 17:00` };
  }
  return { greeting: 'Still hungry', label: `${day} · PLAN TOMORROW` };
}

export function DiscoverPage() {
  const { state, level, quests, setActiveTab, openPlannerForDish } = useBite();
  const [search, setSearch] = useState('');
  const [minPrice, setMinPrice] = useState('');
  const [maxPrice, setMaxPrice] = useState('');
  const [diet, setDiet] = useState<Diet>('any');
  const [tag, setTag] = useState<PreferenceTag | undefined>();
  const [canteenId, setCanteenId] = useState<number | undefined>();
  const [sortBy, setSortBy] = useState<SortOption>('id');
  const [showFilters, setShowFilters] = useState(false);
  const [page, setPage] = useState(0);
  const [selectedDish, setSelectedDish] = useState<Dish | null>(null);

  const filteredDishes = useMemo(() => {
    const q = search.trim().toLowerCase();
    const min = minPrice.trim() ? Number(minPrice) : undefined;
    const max = maxPrice.trim() ? Number(maxPrice) : undefined;

    const list = DISHES.filter((d) => {
      if (canteenId && d.canteen_id !== canteenId) return false;
      if (diet === 'vegan' && d.diet !== 'vegan') return false;
      if (diet === 'vegetarian' && d.diet === 'omnivore') return false;
      if (min != null && !Number.isNaN(min) && d.price_twd < min) return false;
      if (max != null && !Number.isNaN(max) && d.price_twd > max) return false;
      if (tag && !d.tags.includes(tag)) {
        const hay = `${d.name} ${d.description}`.toLowerCase();
        if (!hay.includes(tag === 'noodles' ? 'noodle' : tag)) return false;
      }
      if (q) {
        const hay = `${d.name} ${d.description} ${d.canteen.name}`.toLowerCase();
        if (!q.split(/\s+/).every((term) => hay.includes(term))) return false;
      }
      return true;
    });

    if (sortBy === 'price_asc') return [...list].sort((a, b) => a.price_twd - b.price_twd || a.id - b.id);
    if (sortBy === 'price_desc') return [...list].sort((a, b) => b.price_twd - a.price_twd || a.id - b.id);
    if (sortBy === 'name') return [...list].sort((a, b) => cleanLabel(a.name).localeCompare(cleanLabel(b.name)));
    return list;
  }, [search, minPrice, maxPrice, diet, tag, canteenId, sortBy]);

  const pageSize = 18;
  const totalPages = Math.max(1, Math.ceil(filteredDishes.length / pageSize));
  const safePage = Math.min(page, totalPages - 1);
  const pagedDishes = filteredDishes.slice(safePage * pageSize, safePage * pageSize + pageSize);

  const openTables = state.parties.filter((p) => p.status === 'open').slice(0, 3);
  const doneQuests = quests.filter((q) => q.progress >= q.target).length;
  const firstName = state.user.display_name.split(' ')[0];
  const win = mealWindowLabel();
  const upTo100 = maxPrice === '100' && minPrice === '';

  const openShopsCount = useMemo(
    () => SHOPS.filter((s) => shopStatus(s).openNow === true).length,
    []
  );

  function resetFilters() {
    setSearch('');
    setMinPrice('');
    setMaxPrice('');
    setDiet('any');
    setTag(undefined);
    setCanteenId(undefined);
    setSortBy('id');
    setPage(0);
  }

  return (
    <div className="bite-screen wide">
      {/* Header */}
      <header style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'flex-end', gap: 12 }}>
        <div>
          <div className="font-mono" style={{ fontSize: 12, letterSpacing: 2 }}>
            {win.label}
          </div>
          <h1 className="font-display" style={{ margin: '4px 0 0', fontSize: 'clamp(28px, 4vw, 44px)', lineHeight: 1.08, fontWeight: 800 }}>
            {win.greeting}, {firstName}?
          </h1>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
          <button
            type="button"
            className="bite-chip"
            onClick={() => setActiveTab('profile')}
            title="View Club Pass"
          >
            <span className="font-mono" style={{ fontWeight: 700, fontSize: 12 }}>
              LV {level} · {doneQuests}/{quests.length} QUESTS
            </span>
          </button>
          <span className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
            {openShopsCount} stalls open now
          </span>
        </div>
      </header>

      <BibiSearch />

      {/* Two-column layout on wide screens */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 24, alignItems: 'flex-start' }}>
        <div style={{ flex: '2 1 560px', minWidth: 0, display: 'flex', flexDirection: 'column', gap: 14 }}>
          {/* Category & Quick Filter Chips */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' }}>
            <button
              type="button"
              className={`bite-chip ${tag === undefined ? 'selected' : ''}`}
              onClick={() => {
                setTag(undefined);
                setPage(0);
              }}
            >
              All
            </button>
            {CATEGORIES.map((cat) => (
              <button
                key={cat.value}
                type="button"
                className={`bite-chip ${tag === cat.value ? 'selected' : ''}`}
                onClick={() => {
                  setTag((cur) => (cur === cat.value ? undefined : cat.value));
                  setPage(0);
                }}
              >
                {cat.label}
              </button>
            ))}
            <button
              type="button"
              className={`bite-chip ${upTo100 ? 'selected' : ''}`}
              onClick={() => {
                setMaxPrice(upTo100 ? '' : '100');
                setMinPrice('');
                setPage(0);
              }}
            >
              Up to NT$ 100
            </button>
            <button
              type="button"
              className={`bite-chip ${showFilters ? 'selected' : ''}`}
              onClick={() => setShowFilters((v) => !v)}
            >
              <SlidersHorizontal size={14} />
              {showFilters ? 'Hide filters' : 'Filters · Sort'}
            </button>
          </div>

          {showFilters && (
            <div className="bite-slab" style={{ padding: 18, display: 'flex', flexDirection: 'column', gap: 14 }}>
              <div>
                <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
                  Search dishes or canteens
                </label>
                <input
                  className="bite-input"
                  value={search}
                  onChange={(e) => {
                    setSearch(e.target.value);
                    setPage(0);
                  }}
                  placeholder="Curry, dumplings, Haofu, Shuimu…"
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div>
                  <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
                    Min price (TWD)
                  </label>
                  <input
                    className="bite-input"
                    type="number"
                    min={0}
                    max={3000}
                    value={minPrice}
                    onChange={(e) => {
                      setMinPrice(e.target.value);
                      setPage(0);
                    }}
                    placeholder="0"
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
                    Max price (TWD)
                  </label>
                  <input
                    className="bite-input"
                    type="number"
                    min={0}
                    max={3000}
                    value={maxPrice}
                    onChange={(e) => {
                      setMaxPrice(e.target.value);
                      setPage(0);
                    }}
                    placeholder="300"
                  />
                </div>
              </div>

              <div>
                <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 8 }}>Diet</div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                  {(['any', 'vegetarian', 'vegan'] as const).map((d) => (
                    <button
                      key={d}
                      type="button"
                      className={`bite-btn ${diet === d ? 'selected' : ''}`}
                      onClick={() => {
                        setDiet(d);
                        setPage(0);
                      }}
                    >
                      {d === 'any' ? 'Any diet' : d.charAt(0).toUpperCase() + d.slice(1)}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 8 }}>Canteen</div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                  <button
                    type="button"
                    className={`bite-btn ${canteenId === undefined ? 'selected' : ''}`}
                    onClick={() => {
                      setCanteenId(undefined);
                      setPage(0);
                    }}
                  >
                    All canteens
                  </button>
                  {CANTEENS.map((c) => (
                    <button
                      key={c.id}
                      type="button"
                      className={`bite-btn ${canteenId === c.id ? 'selected' : ''}`}
                      onClick={() => {
                        setCanteenId(c.id);
                        setPage(0);
                      }}
                    >
                      {c.name}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 8 }}>Sort by</div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                  {SORT_OPTIONS.map((opt) => (
                    <button
                      key={opt.value}
                      type="button"
                      className={`bite-btn ${sortBy === opt.value ? 'selected' : ''}`}
                      onClick={() => {
                        setSortBy(opt.value);
                        setPage(0);
                      }}
                    >
                      {opt.label}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <button type="button" className="bite-btn" onClick={resetFilters}>
                  <RotateCcw size={15} /> Clear filters
                </button>
              </div>
            </div>
          )}

          {/* Menu Count Header */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
            <h2 className="font-display" style={{ margin: 0, fontSize: 26, fontWeight: 800 }}>
              Today&apos;s menu
            </h2>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <span className="font-mono" style={{ fontSize: 12 }}>
                {filteredDishes.length} {filteredDishes.length === 1 ? 'DISH' : 'DISHES'} ·{' '}
                {(SORT_OPTIONS.find((s) => s.value === sortBy)?.label ?? 'Default').toUpperCase()}
              </span>
              {(search || minPrice || maxPrice || diet !== 'any' || tag || canteenId || sortBy !== 'id') && (
                <button
                  type="button"
                  className="bite-btn"
                  style={{ minHeight: 36, padding: '6px 12px', fontSize: 12 }}
                  onClick={resetFilters}
                >
                  Reset
                </button>
              )}
            </div>
          </div>

          {/* Dish Grid */}
          {pagedDishes.length === 0 ? (
            <div className="bite-slab" style={{ padding: 24, textAlign: 'center' }}>
              <div className="font-display" style={{ fontSize: 20, fontWeight: 800 }}>
                No dishes to show
              </div>
              <p style={{ color: 'var(--ink-soft)', margin: '8px 0 14px' }}>
                Try a different search, canteen, diet, category, or price range.
              </p>
              <button type="button" className="bite-btn primary" onClick={resetFilters}>
                Show all {DISHES.length} dishes
              </button>
            </div>
          ) : (
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(210px, 1fr))',
                gap: 14,
              }}
            >
              {pagedDishes.map((dish) => {
                const name = cleanLabel(dish.name);
                const canteen = cleanLabel(dish.canteen.name);
                const bandTone = TONES[dish.id % TONES.length];
                return (
                  <article
                    key={dish.id}
                    className="bite-slab"
                    style={{
                      display: 'flex',
                      flexDirection: 'column',
                      overflow: 'hidden',
                    }}
                  >
                    <button
                      type="button"
                      onClick={() => setSelectedDish(dish)}
                      style={{
                        border: 0,
                        background: 'transparent',
                        padding: 0,
                        cursor: 'pointer',
                        textAlign: 'left',
                        flex: 1,
                        display: 'flex',
                        flexDirection: 'column',
                      }}
                    >
                      <div
                        style={{
                          width: '100%',
                          height: 118,
                          background: bandTone,
                          borderBottom: '2px solid var(--ink)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                        }}
                      >
                        <DishArt dish={dish} size={78} />
                      </div>
                      <div style={{ padding: '12px 14px 4px', display: 'flex', flexDirection: 'column', gap: 4 }}>
                        <div style={{ fontWeight: 700, fontSize: 15, lineHeight: 1.3 }}>{name}</div>
                        <div
                          className="font-mono"
                          style={{ fontSize: 11, color: 'var(--ink-soft)', textTransform: 'uppercase' }}
                        >
                          {canteen}
                          {dish.kcal != null ? ` · ${dish.kcal} kcal` : ''}
                        </div>
                      </div>
                    </button>
                    <div
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        gap: 8,
                        padding: '8px 14px 12px',
                      }}
                    >
                      <span className="font-mono" style={{ fontWeight: 700, fontSize: 15 }}>
                        NT$ {dish.price_twd}
                      </span>
                      <button
                        type="button"
                        className="bite-btn mint"
                        style={{ minHeight: 38, padding: '6px 12px', fontSize: 13 }}
                        onClick={() => openPlannerForDish(dish.id, 'plan')}
                      >
                        + Plan
                      </button>
                    </div>
                  </article>
                );
              })}
            </div>
          )}

          {/* Pagination */}
          {totalPages > 1 && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
              <button
                type="button"
                className="bite-btn"
                disabled={safePage === 0}
                onClick={() => setPage((p) => Math.max(0, p - 1))}
              >
                Previous page
              </button>
              <span className="font-mono" style={{ fontSize: 13 }}>
                Page {safePage + 1} of {totalPages}
              </span>
              <button
                type="button"
                className="bite-btn"
                disabled={safePage + 1 >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
              >
                Next page
              </button>
            </div>
          )}
        </div>

        {/* Right Column */}
        <aside style={{ flex: '1 1 300px', minWidth: 0, display: 'flex', flexDirection: 'column', gap: 18 }}>
          {/* Open Tables Card */}
          <div className="bite-slab" style={{ padding: 18, display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <div className="font-mono" style={{ fontSize: 11, letterSpacing: 1.5, color: 'var(--ink-soft)' }}>
                  EAT TOGETHER
                </div>
                <h3 className="font-display" style={{ margin: 0, fontSize: 20, fontWeight: 800 }}>
                  Open tables
                </h3>
              </div>
              <button
                type="button"
                className="bite-btn"
                style={{ minHeight: 38, padding: '6px 12px', fontSize: 12 }}
                onClick={() => setActiveTab('table')}
              >
                All tables
              </button>
            </div>
            {openTables.map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => setActiveTab('table')}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 10,
                  padding: '10px 12px',
                  borderRadius: 12,
                  border: '2px solid var(--ink)',
                  background: 'var(--paper)',
                  cursor: 'pointer',
                  textAlign: 'left',
                }}
              >
                <div style={{ minWidth: 0 }}>
                  <div style={{ fontWeight: 700, fontSize: 14 }}>{p.title}</div>
                  <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                    {p.canteen_name} · {p.members.length}/{p.capacity} seated
                  </div>
                </div>
                <ChevronRight size={18} />
              </button>
            ))}
          </div>

          <TodayQuests />

          {/* Food Passport Summary */}
          <div className="bite-slab" style={{ padding: 18, display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3 className="font-display" style={{ margin: 0, fontSize: 19, fontWeight: 800 }}>
                Food passport
              </h3>
              <button
                type="button"
                className="bite-btn"
                style={{ minHeight: 36, padding: '4px 12px', fontSize: 12 }}
                onClick={() => setActiveTab('profile')}
              >
                Open
              </button>
            </div>
            <div style={{ fontSize: 15, fontWeight: 600 }}>
              {state.passport.invite_line || 'Set your food invitation line on Profile.'}
            </div>
            <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
              {state.passport.favorite_dish_ids.length} favorite dishes · {state.passport.want_to_try_shop_ids.length} shops on list
            </div>
          </div>
        </aside>
      </div>

      {selectedDish && <DishSheet dish={selectedDish} visible onClose={() => setSelectedDish(null)} />}
    </div>
  );
}
