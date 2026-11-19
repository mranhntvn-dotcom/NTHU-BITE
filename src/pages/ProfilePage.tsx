import { useMemo, useState } from 'react';
import { Award, Moon, RotateCcw, Settings, Sparkles, Sun, Utensils } from 'lucide-react';
import { DISHES, DISH_MAP, SHOPS, cleanLabel, getTaiwanNowParts } from '../data/catalog';
import { useBite } from '../state/BiteContext';
import type { AvatarLook, Dish, FoodPassportData } from '../types';
import { BiteAvatar, BiteSheet, DishArt, PaperDoll } from '../components/BiteUI';
import { DishSheet } from '../components/DishSheet';
import { MealJournal } from '../components/MealJournal';
import { TodayQuests } from '../components/TodayQuests';

const SKIN_SWATCHES = ['#FCE3D0', '#F5C9A6', '#E4A97E', '#C48458', '#8E5A3C'];
const HAIR_SWATCHES = ['#2B211E', '#5D3D2E', '#1E7A55', '#FFC531', '#FFB3C7', '#4B5E8C'];
const CLOTH_SWATCHES = ['#1E7A55', '#FFC531', '#FF6B4A', '#FFB3C7', '#8FE3C0', '#2B3A4A', '#1B1B1B', '#FFF4E0'];

const HAIR_STYLES: { id: AvatarLook['hairStyle']; label: string }[] = [
  { id: 'part', label: 'Parted' },
  { id: 'short', label: 'Short' },
  { id: 'bob', label: 'Bob' },
  { id: 'long', label: 'Long' },
  { id: 'bun', label: 'Bun' },
  { id: 'twintails', label: 'Twintails' },
];

const EXPRESSIONS: { id: AvatarLook['expression']; label: string }[] = [
  { id: 'bright', label: 'Bright' },
  { id: 'grin', label: 'Grin' },
  { id: 'cool', label: 'Cool' },
  { id: 'shy', label: 'Shy' },
  { id: 'wink', label: 'Wink' },
];

const TOP_STYLES: { id: AvatarLook['topStyle']; label: string }[] = [
  { id: 'varsity', label: 'Varsity' },
  { id: 'hoodie', label: 'Hoodie' },
  { id: 'tee', label: 'Tee' },
  { id: 'shirt', label: 'Collar shirt' },
  { id: 'dress', label: 'One-piece' },
];

const BOTTOM_STYLES: { id: AvatarLook['bottomStyle']; label: string }[] = [
  { id: 'pants', label: 'Pants' },
  { id: 'shorts', label: 'Shorts' },
  { id: 'skirt', label: 'Skirt' },
];

function shiftDate(dateStr: string, offset: number): string {
  const [y, m, d] = dateStr.split('-').map(Number);
  return new Date(Date.UTC(y, m - 1, d + offset)).toISOString().slice(0, 10);
}

export function ProfilePage() {
  const {
    state,
    level,
    toggleTheme,
    updateProfile,
    updateAvatar,
    updatePassport,
    setActiveTab,
    resetDemoData,
    showToast,
  } = useBite();

  const today = getTaiwanNowParts().dateStr;
  const [tab, setTab] = useState<'posts' | 'tables' | 'locker' | 'private'>('posts');
  const [journalDate, setJournalDate] = useState(today);
  const [inspectDish, setInspectDish] = useState<Dish | null>(null);

  // Sheets
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [editProfileOpen, setEditProfileOpen] = useState(false);
  const [studioOpen, setStudioOpen] = useState(false);
  const [passportOpen, setPassportOpen] = useState(false);

  // Edit profile form
  const [displayName, setDisplayName] = useState(state.user.display_name);
  const [bio, setBio] = useState(state.user.bio);

  // Avatar studio draft
  const [draftLook, setDraftLook] = useState<AvatarLook>(state.avatar);

  // Passport draft
  const [draftPassport, setDraftPassport] = useState<FoodPassportData>(state.passport);
  const [favQuery, setFavQuery] = useState('');

  const myPosts = useMemo(
    () => state.posts.filter((p) => p.owner_id === state.user.id),
    [state.posts, state.user.id]
  );

  const myTables = useMemo(
    () =>
      state.parties.filter(
        (p) => p.status === 'open' && p.members.some((m) => m.user_id === state.user.id)
      ),
    [state.parties, state.user.id]
  );

  const stats = useMemo(() => {
    const totalMeals = state.mealLogs.length;
    const totalSpend = state.mealLogs.reduce((s, m) => s + (m.actual_spend_twd ?? 0), 0);
    const knownKcalLogs = state.mealLogs.filter((m) => m.calories_kcal != null);
    const totalKcal = knownKcalLogs.reduce((s, m) => s + (m.calories_kcal ?? 0), 0);
    const freq = new Map<string, number>();
    for (const m of state.mealLogs) {
      freq.set(m.dish_name, (freq.get(m.dish_name) ?? 0) + 1);
    }
    let topDish = 'None logged yet';
    let topCount = 0;
    for (const [name, count] of freq.entries()) {
      if (count > topCount) {
        topDish = cleanLabel(name);
        topCount = count;
      }
    }
    const likesReceived = myPosts.reduce((s, p) => s + p.likes_count, 0);
    return { totalMeals, totalSpend, totalKcal, knownKcalCount: knownKcalLogs.length, topDish, likesReceived };
  }, [state.mealLogs, myPosts]);

  const favDishes = useMemo(
    () => state.passport.favorite_dish_ids.map((id) => DISH_MAP.get(id)).filter((d): d is Dish => Boolean(d)),
    [state.passport.favorite_dish_ids]
  );

  const wantToTryShops = useMemo(
    () => SHOPS.filter((s) => state.passport.want_to_try_shop_ids.includes(s.id)),
    [state.passport.want_to_try_shop_ids]
  );

  const favMatches = useMemo(() => {
    const q = favQuery.trim().toLowerCase();
    const list = q
      ? DISHES.filter((d) => `${d.name} ${d.canteen.name}`.toLowerCase().includes(q))
      : DISHES;
    return list.slice(0, 10);
  }, [favQuery]);

  const xpIntoLevel = state.xp % 100;

  return (
    <div className="bite-screen wide">
      {/* Header */}
      <header style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: 14 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <BiteAvatar name={state.user.display_name} size={64} ring />
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
              <h1 className="font-display" style={{ margin: 0, fontSize: 28, fontWeight: 800 }}>
                {state.user.display_name}
              </h1>
              <span
                className="font-mono"
                style={{
                  background: 'var(--amber)',
                  color: 'var(--on-accent)',
                  border: '2px solid var(--ink)',
                  borderRadius: 999,
                  padding: '2px 10px',
                  fontSize: 12,
                  fontWeight: 700,
                }}
              >
                LV {level} · {state.xp} CP
              </span>
            </div>
            <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)', marginTop: 2 }}>
              @{state.user.username} · {state.user.following_count} following · {state.user.followers_count} followers
            </div>
            <p style={{ margin: '6px 0 0', fontSize: 14, color: 'var(--ink-soft)', maxWidth: 560 }}>
              {state.user.bio}
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <button
            type="button"
            className="bite-btn"
            onClick={() => {
              setDisplayName(state.user.display_name);
              setBio(state.user.bio);
              setEditProfileOpen(true);
            }}
          >
            Edit profile
          </button>
          <button
            type="button"
            className="bite-icon-btn"
            aria-label="Settings and theme"
            onClick={() => setSettingsOpen(true)}
          >
            <Settings size={20} />
          </button>
        </div>
      </header>

      {/* Bento Overview */}
      <section className="bite-profile-bento">
        <div
          className="bite-slab"
          style={{
            background: 'var(--cream)',
            padding: 18,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 12,
          }}
        >
          <div className="font-mono" style={{ fontSize: 11, letterSpacing: 1.5, fontWeight: 700, alignSelf: 'flex-start' }}>
            CAMPUS CHARACTER
          </div>
          <PaperDoll look={state.avatar} height={190} />
          <button
            type="button"
            className="bite-btn amber"
            style={{ width: '100%' }}
            onClick={() => {
              setDraftLook(state.avatar);
              setStudioOpen(true);
            }}
          >
            <Sparkles size={16} /> Customize avatar
          </button>
        </div>

        <div className="bite-profile-stats">
          <div className="bite-slab" style={{ padding: 16, background: 'var(--mint)', color: 'var(--on-accent)' }}>
            <div className="font-mono" style={{ fontSize: 11, fontWeight: 700 }}>MEALS LOGGED</div>
            <div className="font-display" style={{ fontSize: 30, fontWeight: 800, marginTop: 4 }}>
              {stats.totalMeals}
            </div>
            <div className="font-mono" style={{ fontSize: 11, marginTop: 4 }}>
              Private food journal
            </div>
          </div>

          <div className="bite-slab" style={{ padding: 16, background: 'var(--amber)', color: 'var(--on-accent)' }}>
            <div className="font-mono" style={{ fontSize: 11, fontWeight: 700 }}>RECORDED SPEND</div>
            <div className="font-display" style={{ fontSize: 30, fontWeight: 800, marginTop: 4 }}>
              NT$ {stats.totalSpend}
            </div>
            <div className="font-mono" style={{ fontSize: 11, marginTop: 4 }}>
              Across logged meals
            </div>
          </div>

          <div className="bite-slab" style={{ padding: 16 }}>
            <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, color: 'var(--ink-soft)' }}>
              KNOWN ENERGY
            </div>
            <div className="font-display" style={{ fontSize: 28, fontWeight: 800, marginTop: 4 }}>
              {stats.knownKcalCount > 0 ? `${stats.totalKcal} kcal` : '—'}
            </div>
            <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', marginTop: 4 }}>
              {stats.knownKcalCount}/{stats.totalMeals} meals with catalog nutrition
            </div>
          </div>

          <div className="bite-slab" style={{ padding: 16 }}>
            <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, color: 'var(--ink-soft)' }}>
              GO-TO DISH
            </div>
            <div style={{ fontWeight: 800, fontSize: 17, marginTop: 6, lineHeight: 1.3 }}>
              {stats.topDish}
            </div>
            <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', marginTop: 6 }}>
              {stats.likesReceived} campus post likes
            </div>
          </div>
        </div>
      </section>

      {/* Profile Section Tabs */}
      <div className="bite-hscroll">
        {(
          [
            ['posts', 'Food Passport & Posts'],
            ['tables', `Tables (${myTables.length})`],
            ['locker', 'Avatar Locker'],
            ['private', 'Only You · Quests & Journal'],
          ] as const
        ).map(([id, label]) => (
          <button
            key={id}
            type="button"
            className={`bite-chip ${tab === id ? 'selected' : ''}`}
            onClick={() => setTab(id)}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {tab === 'posts' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          <div className="bite-slab" style={{ padding: 20, display: 'flex', flexDirection: 'column', gap: 14 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}>
              <div>
                <div className="font-mono" style={{ fontSize: 11, letterSpacing: 1.5, color: 'var(--forest)', fontWeight: 700 }}>
                  FOOD PASSPORT · {state.passport.visibility.toUpperCase()}
                </div>
                <div style={{ fontWeight: 700, fontSize: 17, marginTop: 4 }}>
                  {state.passport.invite_line}
                </div>
              </div>
              <button
                type="button"
                className="bite-btn"
                onClick={() => {
                  setDraftPassport(state.passport);
                  setFavQuery('');
                  setPassportOpen(true);
                }}
              >
                Edit passport
              </button>
            </div>

            <div>
              <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, color: 'var(--ink-soft)', marginBottom: 8 }}>
                FAVORITE CAMPUS DISHES
              </div>
              <div className="bite-hscroll">
                {favDishes.map((d) => (
                  <button
                    key={d.id}
                    type="button"
                    onClick={() => setInspectDish(d)}
                    className="bite-slab-sm"
                    style={{
                      padding: 10,
                      minWidth: 210,
                      display: 'flex',
                      alignItems: 'center',
                      gap: 10,
                      cursor: 'pointer',
                      textAlign: 'left',
                    }}
                  >
                    <DishArt dish={d} size={40} />
                    <div style={{ minWidth: 0 }}>
                      <div style={{ fontWeight: 700, fontSize: 13, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {cleanLabel(d.name)}
                      </div>
                      <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                        NT$ {d.price_twd}
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </div>

            {wantToTryShops.length > 0 && (
              <div>
                <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, color: 'var(--ink-soft)', marginBottom: 6 }}>
                  STALLS ON MY RADAR
                </div>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                  {wantToTryShops.map((s) => (
                    <span key={s.id} className="bite-chip compact">
                      <Utensils size={12} /> {s.name}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {state.passport.stories[0]?.answer && (
              <div style={{ padding: 12, borderRadius: 12, background: 'var(--cream)', border: '1.5px solid var(--ink)' }}>
                <div className="font-mono" style={{ fontSize: 11, fontWeight: 700 }}>COMFORT FOOD NOTE</div>
                <div style={{ fontSize: 14, marginTop: 4 }}>{state.passport.stories[0].answer}</div>
              </div>
            )}
          </div>

          <div className="bite-slab" style={{ padding: 20 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <h2 className="font-display" style={{ margin: 0, fontSize: 20, fontWeight: 800 }}>
                Your campus posts ({myPosts.length})
              </h2>
              <button type="button" className="bite-btn" onClick={() => setActiveTab('feed')}>
                Open Feed
              </button>
            </div>
            {myPosts.length === 0 ? (
              <div style={{ fontSize: 14, color: 'var(--ink-soft)' }}>
                You have not posted yet. Snap a tray or ask the campus in Feed!
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                {myPosts.map((p) => (
                  <div key={p.id} className="bite-slab-sm" style={{ padding: 14 }}>
                    <div style={{ fontSize: 14 }}>{p.caption}</div>
                    <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', marginTop: 6 }}>
                      {p.purpose.toUpperCase()} · {p.visibility.toUpperCase()} · {p.likes_count} likes · {p.comments.length} comments
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {tab === 'tables' && (
        <div className="bite-slab" style={{ padding: 20, display: 'flex', flexDirection: 'column', gap: 12 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h2 className="font-display" style={{ margin: 0, fontSize: 20, fontWeight: 800 }}>
              Joined & hosted tables
            </h2>
            <button type="button" className="bite-btn primary" onClick={() => setActiveTab('table')}>
              Browse Tables
            </button>
          </div>
          {myTables.length === 0 ? (
            <div style={{ fontSize: 14, color: 'var(--ink-soft)' }}>
              No active meal tables right now. Join one with a code or open your own in Table.
            </div>
          ) : (
            myTables.map((party) => (
              <div
                key={party.id}
                className="bite-slab-sm"
                style={{ padding: 14, display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 10 }}
              >
                <div>
                  <div style={{ fontWeight: 700, fontSize: 16 }}>{party.title}</div>
                  <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
                    {party.canteen_name} · CODE {party.room_code} · {party.members.length}/{party.capacity} seats
                  </div>
                </div>
                <button type="button" className="bite-btn" onClick={() => setActiveTab('table')}>
                  Open boarding pass
                </button>
              </div>
            ))
          )}
        </div>
      )}

      {tab === 'locker' && (
        <div
          className="bite-slab"
          style={{
            padding: 24,
            background: 'var(--cream)',
            display: 'flex',
            flexWrap: 'wrap',
            alignItems: 'center',
            justifyContent: 'space-around',
            gap: 24,
          }}
        >
          <PaperDoll look={state.avatar} height={240} />
          <div style={{ maxWidth: 360, display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div className="font-mono" style={{ fontSize: 11, letterSpacing: 1.5, fontWeight: 700 }}>
              LOCKER & WARDROBE
            </div>
            <h2 className="font-display" style={{ margin: 0, fontSize: 24, fontWeight: 800 }}>
              {state.user.display_name}’s campus look
            </h2>
            <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)', lineHeight: 1.7 }}>
              HAIR: {state.avatar.hairStyle.toUpperCase()} · EXPRESSION: {state.avatar.expression.toUpperCase()}
              <br />
              TOP: {state.avatar.topStyle.toUpperCase()} · BOTTOM: {state.avatar.bottomStyle.toUpperCase()}
            </div>
            <button
              type="button"
              className="bite-btn amber"
              onClick={() => {
                setDraftLook(state.avatar);
                setStudioOpen(true);
              }}
            >
              <Sparkles size={16} /> Open Avatar Studio
            </button>
          </div>
        </div>
      )}

      {tab === 'private' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 22 }}>
          <div className="bite-profile-private-grid">
            <TodayQuests />

            <div className="bite-slab" style={{ padding: 20, display: 'flex', flexDirection: 'column', gap: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <div
                  style={{
                    width: 42,
                    height: 42,
                    borderRadius: 12,
                    background: 'var(--amber)',
                    border: '2px solid var(--ink)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  <Award size={22} color="#1B1B1B" />
                </div>
                <div>
                  <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                    CAMPUS CLUB PASS
                  </div>
                  <div className="font-display" style={{ fontSize: 22, fontWeight: 800 }}>
                    Level {level} · {state.xp} CP
                  </div>
                </div>
              </div>

              <div
                style={{
                  height: 12,
                  borderRadius: 999,
                  border: '2px solid var(--ink)',
                  background: 'var(--cream)',
                  overflow: 'hidden',
                }}
              >
                <div style={{ width: `${xpIntoLevel}%`, height: '100%', background: 'var(--forest)' }} />
              </div>
              <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
                {100 - xpIntoLevel} CP until Level {level + 1}
              </div>
              <p style={{ margin: 0, fontSize: 13, color: 'var(--ink-soft)' }}>
                Your journal, spending summary, and daily quests are visible only to you.
              </p>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 10 }}>
            <div className="font-mono" style={{ fontSize: 12, fontWeight: 700 }}>
              JOURNAL DATE: {journalDate}
            </div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button type="button" className="bite-chip compact" onClick={() => setJournalDate((d) => shiftDate(d, -1))}>
                Previous day
              </button>
              <button type="button" className="bite-chip compact" onClick={() => setJournalDate(today)}>
                Today
              </button>
              <button
                type="button"
                className="bite-chip compact"
                disabled={journalDate >= today}
                onClick={() => setJournalDate((d) => shiftDate(d, 1))}
              >
                Next day
              </button>
            </div>
          </div>

          <MealJournal date={journalDate} future={journalDate > today} />
        </div>
      )}

      {/* Settings Sheet */}
      <BiteSheet title="Settings & appearance" visible={settingsOpen} onClose={() => setSettingsOpen(false)}>
        <div
          className="bite-slab-sm"
          style={{ padding: 14, display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}
        >
          <div>
            <div style={{ fontWeight: 700, fontSize: 15 }}>
              {state.theme === 'day' ? 'Day "Receipt" theme' : 'Night "Night Market" theme'}
            </div>
            <div style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
              Switch between warm cream paper and night market neon.
            </div>
          </div>
          <button type="button" className="bite-btn amber" onClick={toggleTheme}>
            {state.theme === 'day' ? <Moon size={16} /> : <Sun size={16} />}
            {state.theme === 'day' ? 'Night' : 'Day'}
          </button>
        </div>

        <div
          className="bite-slab-sm"
          style={{ padding: 14, display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}
        >
          <div>
            <div style={{ fontWeight: 700, fontSize: 15 }}>Reset demo workspace</div>
            <div style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
              Restore seeded tables, posts, chats, and journal entries.
            </div>
          </div>
          <button
            type="button"
            className="bite-btn destructive"
            onClick={() => {
              resetDemoData();
              setSettingsOpen(false);
            }}
          >
            <RotateCcw size={16} /> Reset
          </button>
        </div>
      </BiteSheet>

      {/* Edit Profile Sheet */}
      <BiteSheet title="Edit profile" visible={editProfileOpen} onClose={() => setEditProfileOpen(false)}>
        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Display name</label>
          <input className="bite-input" value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
        </div>
        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Campus bio</label>
          <textarea
            className="bite-input"
            style={{ minHeight: 88, resize: 'vertical' }}
            value={bio}
            onChange={(e) => setBio(e.target.value)}
          />
        </div>
        <button
          type="button"
          className="bite-btn primary"
          onClick={() => {
            updateProfile(displayName, bio);
            setEditProfileOpen(false);
            showToast('Profile saved.');
          }}
        >
          Save profile
        </button>
      </BiteSheet>

      {/* Avatar Studio Sheet */}
      <BiteSheet title="Avatar Studio" visible={studioOpen} onClose={() => setStudioOpen(false)}>
        <div
          style={{
            background: 'var(--cream)',
            border: '2px solid var(--ink)',
            borderRadius: 14,
            padding: 16,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <PaperDoll look={draftLook} height={180} />
        </div>

        <div>
          <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, marginBottom: 6 }}>SKIN TONE</div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {SKIN_SWATCHES.map((c) => (
              <button
                key={c}
                type="button"
                aria-label={`Skin ${c}`}
                onClick={() => setDraftLook((l) => ({ ...l, skin: c }))}
                style={{
                  width: 32,
                  height: 32,
                  borderRadius: '50%',
                  background: c,
                  border: draftLook.skin === c ? '3px solid var(--forest)' : '2px solid var(--ink)',
                  cursor: 'pointer',
                }}
              />
            ))}
          </div>
        </div>

        <div>
          <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, marginBottom: 6 }}>HAIR STYLE</div>
          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
            {HAIR_STYLES.map((h) => (
              <button
                key={h.id}
                type="button"
                className={`bite-chip compact ${draftLook.hairStyle === h.id ? 'selected' : ''}`}
                onClick={() => setDraftLook((l) => ({ ...l, hairStyle: h.id }))}
              >
                {h.label}
              </button>
            ))}
          </div>
        </div>

        <div>
          <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, marginBottom: 6 }}>HAIR COLOR</div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {HAIR_SWATCHES.map((c) => (
              <button
                key={c}
                type="button"
                aria-label={`Hair color ${c}`}
                onClick={() => setDraftLook((l) => ({ ...l, hairColor: c }))}
                style={{
                  width: 30,
                  height: 30,
                  borderRadius: '50%',
                  background: c,
                  border: draftLook.hairColor === c ? '3px solid var(--forest)' : '2px solid var(--ink)',
                  cursor: 'pointer',
                }}
              />
            ))}
          </div>
        </div>

        <div>
          <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, marginBottom: 6 }}>EXPRESSION</div>
          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
            {EXPRESSIONS.map((e) => (
              <button
                key={e.id}
                type="button"
                className={`bite-chip compact ${draftLook.expression === e.id ? 'selected' : ''}`}
                onClick={() => setDraftLook((l) => ({ ...l, expression: e.id }))}
              >
                {e.label}
              </button>
            ))}
          </div>
        </div>

        <div>
          <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, marginBottom: 6 }}>TOP STYLE & COLOR</div>
          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 8 }}>
            {TOP_STYLES.map((t) => (
              <button
                key={t.id}
                type="button"
                className={`bite-chip compact ${draftLook.topStyle === t.id ? 'selected' : ''}`}
                onClick={() => setDraftLook((l) => ({ ...l, topStyle: t.id }))}
              >
                {t.label}
              </button>
            ))}
          </div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {CLOTH_SWATCHES.map((c) => (
              <button
                key={c}
                type="button"
                aria-label={`Top color ${c}`}
                onClick={() => setDraftLook((l) => ({ ...l, topColor: c }))}
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: 8,
                  background: c,
                  border: draftLook.topColor === c ? '3px solid var(--forest)' : '2px solid var(--ink)',
                  cursor: 'pointer',
                }}
              />
            ))}
          </div>
        </div>

        <div>
          <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, marginBottom: 6 }}>BOTTOMS & COLOR</div>
          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 8 }}>
            {BOTTOM_STYLES.map((b) => (
              <button
                key={b.id}
                type="button"
                className={`bite-chip compact ${draftLook.bottomStyle === b.id ? 'selected' : ''}`}
                onClick={() => setDraftLook((l) => ({ ...l, bottomStyle: b.id }))}
              >
                {b.label}
              </button>
            ))}
          </div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {CLOTH_SWATCHES.map((c) => (
              <button
                key={c}
                type="button"
                aria-label={`Bottom color ${c}`}
                onClick={() => setDraftLook((l) => ({ ...l, bottomColor: c }))}
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: 8,
                  background: c,
                  border: draftLook.bottomColor === c ? '3px solid var(--forest)' : '2px solid var(--ink)',
                  cursor: 'pointer',
                }}
              />
            ))}
          </div>
        </div>

        <button
          type="button"
          className="bite-btn primary"
          onClick={() => {
            updateAvatar(draftLook);
            setStudioOpen(false);
            showToast('Campus look saved.');
          }}
        >
          Save campus look
        </button>
      </BiteSheet>

      {/* Edit Food Passport Sheet */}
      <BiteSheet title="Edit Food Passport" visible={passportOpen} onClose={() => setPassportOpen(false)}>
        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Visibility</label>
          <div style={{ display: 'flex', gap: 8 }}>
            {(['public', 'followers', 'private'] as const).map((v) => (
              <button
                key={v}
                type="button"
                className={`bite-chip compact ${draftPassport.visibility === v ? 'selected' : ''}`}
                onClick={() => setDraftPassport((p) => ({ ...p, visibility: v }))}
              >
                {v}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Table invite line</label>
          <input
            className="bite-input"
            value={draftPassport.invite_line}
            onChange={(e) => setDraftPassport((p) => ({ ...p, invite_line: e.target.value }))}
          />
        </div>

        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Comfort food story</label>
          <textarea
            className="bite-input"
            style={{ minHeight: 72 }}
            value={draftPassport.stories[0]?.answer ?? ''}
            onChange={(e) =>
              setDraftPassport((p) => ({
                ...p,
                stories: [{ prompt_id: 'comfort', answer: e.target.value }],
              }))
            }
          />
        </div>

        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
            Pin favorite dishes ({draftPassport.favorite_dish_ids.length}/5)
          </label>
          <input
            className="bite-input"
            value={favQuery}
            onChange={(e) => setFavQuery(e.target.value)}
            placeholder="Search dishes to pin…"
          />
          <div style={{ display: 'flex', flexDirection: 'column', gap: 6, marginTop: 8, maxHeight: 190, overflowY: 'auto' }}>
            {favMatches.map((d) => {
              const pinned = draftPassport.favorite_dish_ids.includes(d.id);
              return (
                <button
                  key={d.id}
                  type="button"
                  onClick={() =>
                    setDraftPassport((p) => {
                      if (pinned) {
                        return { ...p, favorite_dish_ids: p.favorite_dish_ids.filter((id) => id !== d.id) };
                      }
                      if (p.favorite_dish_ids.length >= 5) return p;
                      return { ...p, favorite_dish_ids: [...p.favorite_dish_ids, d.id] };
                    })
                  }
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '8px 10px',
                    borderRadius: 10,
                    border: '1.5px solid var(--ink)',
                    background: pinned ? 'var(--amber)' : 'var(--surface)',
                    color: pinned ? 'var(--on-accent)' : 'var(--ink)',
                    cursor: 'pointer',
                    textAlign: 'left',
                  }}
                >
                  <span style={{ fontWeight: 700, fontSize: 13 }}>{cleanLabel(d.name)}</span>
                  <span className="font-mono" style={{ fontSize: 11 }}>{pinned ? 'PINNED' : `NT$ ${d.price_twd}`}</span>
                </button>
              );
            })}
          </div>
        </div>

        <button
          type="button"
          className="bite-btn primary"
          onClick={() => {
            updatePassport(draftPassport);
            setPassportOpen(false);
            showToast('Food Passport updated.');
          }}
        >
          Save Food Passport
        </button>
      </BiteSheet>

      {inspectDish && <DishSheet dish={inspectDish} visible onClose={() => setInspectDish(null)} />}
    </div>
  );
}
