import { useMemo, useState } from 'react';
import { CheckCircle2, MessageSquare, Plus, Users } from 'lucide-react';
import { CANTEENS, getTaiwanNowParts } from '../data/catalog';
import { useBite } from '../state/BiteContext';
import type { MealParty } from '../types';
import { Bibi, BiteAvatar, BiteSheet } from '../components/BiteUI';

function taipeiIso(sec: number): string {
  return new Date(sec * 1000 + 8 * 3600000).toISOString();
}

function clockStr(sec: number): string {
  return taipeiIso(sec).slice(11, 16);
}

function dayStr(sec: number): string {
  return taipeiIso(sec).slice(0, 10);
}

function relativeHint(sec: number): string {
  const diffMin = Math.round((sec - Math.floor(Date.now() / 1000)) / 60);
  if (diffMin < -30) return 'earlier';
  if (diffMin <= 15) return 'starting soon';
  if (diffMin < 60) return `in ${diffMin} min`;
  const hrs = Math.round(diffMin / 60);
  if (hrs < 24) return `in ${hrs}h`;
  return `in ${Math.round(hrs / 24)}d`;
}

export function TablePage() {
  const {
    state,
    createParty,
    joinParty,
    joinPartyByCode,
    leaveParty,
    cancelParty,
    checkInParty,
    openChat,
    showToast,
  } = useBite();

  const today = getTaiwanNowParts().dateStr;
  const tomorrow = useMemo(() => {
    const [y, m, d] = today.split('-').map(Number);
    return new Date(Date.UTC(y, m - 1, d + 1)).toISOString().slice(0, 10);
  }, [today]);

  const [scope, setScope] = useState<'explore' | 'mine'>('explore');
  const [history, setHistory] = useState(false);
  const [dateFilter, setDateFilter] = useState<string | undefined>();
  const [mealFilter, setMealFilter] = useState<'any' | 'lunch' | 'dinner'>('any');
  const [canteenFilter, setCanteenFilter] = useState<number | undefined>();
  const [selectedId, setSelectedId] = useState<string | null>(state.parties[0]?.id ?? null);

  const [createOpen, setCreateOpen] = useState(false);
  const [codeOpen, setCodeOpen] = useState(false);
  const [roomCodeInput, setRoomCodeInput] = useState('');

  // Create form
  const [title, setTitle] = useState('');
  const [canteenId, setCanteenId] = useState(CANTEENS[0].id);
  const [meal, setMeal] = useState<'lunch' | 'dinner'>('lunch');
  const [dayChoice, setDayChoice] = useState<'today' | 'tomorrow'>('today');
  const [timeInput, setTimeInput] = useState('12:15');
  const [capacity, setCapacity] = useState(4);
  const [visibility, setVisibility] = useState<'public' | 'private'>('public');
  const [note, setNote] = useState('');

  const myJoined = useMemo(
    () =>
      state.parties.filter(
        (p) => p.status === 'open' && p.members.some((m) => m.user_id === state.user.id)
      ),
    [state.parties, state.user.id]
  );

  const nextMeal = myJoined[0] ?? null;

  const filteredParties = useMemo(() => {
    return state.parties.filter((p) => {
      const isMine = p.members.some((m) => m.user_id === state.user.id);
      if (scope === 'mine' && !isMine) return false;
      if (history) {
        if (p.status !== 'cancelled') return false;
      } else if (p.status !== 'open') {
        return false;
      }
      if (scope === 'explore' && p.visibility === 'private' && !isMine) return false;
      if (dateFilter && dayStr(p.scheduled_at) !== dateFilter) return false;
      if (mealFilter !== 'any' && p.meal !== mealFilter) return false;
      if (canteenFilter && p.canteen_id !== canteenFilter) return false;
      return true;
    });
  }, [state.parties, state.user.id, scope, history, dateFilter, mealFilter, canteenFilter]);

  const selectedParty = state.parties.find((p) => p.id === selectedId) ?? null;

  function submitCreate() {
    if (!title.trim()) return;
    const [hh, mm] = timeInput.split(':').map(Number);
    const base = dayChoice === 'today' ? today : tomorrow;
    const [y, m, d] = base.split('-').map(Number);
    const sec = Math.floor(Date.UTC(y, m - 1, d, (hh || 12) - 8, mm || 0) / 1000);
    const created = createParty({
      title,
      canteen_id: canteenId,
      meal,
      scheduled_at: sec,
      capacity,
      visibility,
      note,
    });
    setTitle('');
    setNote('');
    setCreateOpen(false);
    setScope('mine');
    setHistory(false);
    setSelectedId(created.id);
    showToast(`Table opened! Room code: ${created.room_code}`);
  }

  function handleJoinCode() {
    const joined = joinPartyByCode(roomCodeInput);
    if (!joined) {
      showToast('No open table matches that 6-character code.');
      return;
    }
    setRoomCodeInput('');
    setCodeOpen(false);
    setScope('mine');
    setSelectedId(joined.id);
    showToast(`Joined "${joined.title}"!`);
  }

  const renderDetails = (party: MealParty) => {
    const isMember = party.members.some((m) => m.user_id === state.user.id);
    const isHost = party.host_id === state.user.id;
    const meMember = party.members.find((m) => m.user_id === state.user.id);
    const openSeats = Math.max(0, party.capacity - party.members.length);

    return (
      <div className="bite-slab" style={{ padding: 20, display: 'flex', flexDirection: 'column', gap: 14 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 10 }}>
          <div>
            <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, color: 'var(--forest)' }}>
              {party.status === 'cancelled'
                ? 'CANCELLED'
                : isHost
                  ? 'HOSTING'
                  : isMember
                    ? 'YOUR TABLE'
                    : `${openSeats} SEATS LEFT`}
            </div>
            <h2 className="font-display" style={{ margin: '4px 0 0', fontSize: 22, fontWeight: 800 }}>
              {party.title}
            </h2>
            <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)', marginTop: 2 }}>
              {party.canteen_name} · {dayStr(party.scheduled_at)} · {clockStr(party.scheduled_at)}
            </div>
          </div>
          <div
            style={{
              padding: '6px 10px',
              borderRadius: 10,
              border: '2px solid var(--ink)',
              background: 'var(--cream)',
              textAlign: 'center',
            }}
          >
            <div className="font-mono" style={{ fontSize: 9, letterSpacing: 1.5 }}>
              ROOM CODE
            </div>
            <div className="font-mono" style={{ fontWeight: 700, fontSize: 15, letterSpacing: 2 }}>
              {party.room_code}
            </div>
          </div>
        </div>

        {party.note && (
          <div style={{ padding: 12, borderRadius: 12, background: 'var(--paper)', border: '1.5px solid var(--ink)', fontSize: 13 }}>
            {party.note}
          </div>
        )}

        <div>
          <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, marginBottom: 8 }}>
            SEATED ({party.members.length}/{party.capacity})
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {party.members.map((m) => (
              <div key={m.user_id} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <BiteAvatar name={m.display_name} size={34} />
                  <span style={{ fontWeight: 700, fontSize: 14 }}>
                    {m.display_name} {m.user_id === party.host_id ? '(Host)' : ''}
                  </span>
                </div>
                {m.checked_in && (
                  <span className="font-mono" style={{ fontSize: 11, fontWeight: 700, color: 'var(--forest)', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                    <CheckCircle2 size={14} /> CHECKED IN
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>

        {party.status === 'open' && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {!isMember ? (
              <button
                type="button"
                className="bite-btn primary"
                disabled={openSeats === 0}
                onClick={() => {
                  joinParty(party.id);
                  showToast('Seat reserved! Table chat unlocked.');
                }}
              >
                Take a seat ({openSeats} left)
              </button>
            ) : (
              <>
                <button
                  type="button"
                  className="bite-btn primary"
                  onClick={() => openChat(party.conversation_id)}
                >
                  <MessageSquare size={16} /> Open table chat
                </button>
                {!meMember?.checked_in && (
                  <button
                    type="button"
                    className="bite-btn amber"
                    onClick={() => {
                      checkInParty(party.id);
                      showToast('Checked in at the table! +30 CP');
                    }}
                  >
                    I&apos;m here · check in
                  </button>
                )}
                {isHost ? (
                  <button
                    type="button"
                    className="bite-btn destructive"
                    onClick={() => {
                      cancelParty(party.id);
                      showToast('Table cancelled.');
                    }}
                  >
                    Cancel table
                  </button>
                ) : (
                  <button
                    type="button"
                    className="bite-btn destructive"
                    onClick={() => {
                      leaveParty(party.id);
                      showToast('Left table.');
                    }}
                  >
                    Leave table
                  </button>
                )}
              </>
            )}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="bite-screen" style={{ maxWidth: 1180 }}>
      {/* Header */}
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
        <h1 className="font-display" style={{ margin: 0, fontSize: 36, fontWeight: 800 }}>
          Table
        </h1>
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          <button type="button" className="bite-btn" onClick={() => setCodeOpen(true)}>
            Join with code
          </button>
          <button type="button" className="bite-btn primary" onClick={() => setCreateOpen(true)}>
            <Plus size={16} /> Open a table
          </button>
        </div>
      </header>

      {/* Next Meal Boarding Pass */}
      {nextMeal && (
        <div
          onClick={() => setSelectedId(nextMeal.id)}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === 'Enter') setSelectedId(nextMeal.id);
          }}
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            background: '#FFC531',
            color: '#1B1B1B',
            border: '2.5px solid #1B1B1B',
            borderRadius: 16,
            boxShadow: '5px 5px 0 0 var(--shadow)',
            overflow: 'hidden',
            cursor: 'pointer',
          }}
        >
          <div style={{ flex: '2 1 320px', padding: 20, display: 'flex', flexDirection: 'column', gap: 6 }}>
            <div className="font-mono" style={{ fontSize: 12, fontWeight: 700, letterSpacing: 1.5 }}>
              YOUR NEXT MEAL · {relativeHint(nextMeal.scheduled_at).toUpperCase()}
            </div>
            <div className="font-display" style={{ fontSize: 28, fontWeight: 800, lineHeight: 1.15 }}>
              {nextMeal.title}
            </div>
            <div style={{ fontSize: 14 }}>
              {nextMeal.canteen_name} · {nextMeal.members.length}/{nextMeal.capacity} seated
            </div>
            <div style={{ display: 'flex', gap: 8, marginTop: 6, flexWrap: 'wrap' }}>
              <button
                type="button"
                className="bite-btn"
                style={{ background: '#1B1B1B', color: '#FFF4E0', borderColor: '#1B1B1B' }}
                onClick={(e) => {
                  e.stopPropagation();
                  openChat(nextMeal.conversation_id);
                }}
              >
                Open table chat
              </button>
              {!nextMeal.members.find((m) => m.user_id === state.user.id)?.checked_in && (
                <button
                  type="button"
                  className="bite-btn"
                  style={{ background: '#FFFFFF', color: '#1B1B1B', borderColor: '#1B1B1B' }}
                  onClick={(e) => {
                    e.stopPropagation();
                    checkInParty(nextMeal.id);
                    showToast('Checked in at the table! +30 CP');
                  }}
                >
                  I&apos;m here · check in
                </button>
              )}
            </div>
          </div>
          <div
            style={{
              flex: '0 0 200px',
              borderLeft: '2px dashed #1B1B1B',
              background: '#FFF4E0',
              padding: 18,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              gap: 4,
            }}
          >
            <div className="font-mono" style={{ fontSize: 11, letterSpacing: 2 }}>
              {dayStr(nextMeal.scheduled_at) === today ? 'TODAY' : 'UPCOMING'}
            </div>
            <div className="font-mono" style={{ fontSize: 40, fontWeight: 800, lineHeight: 1 }}>
              {clockStr(nextMeal.scheduled_at)}
            </div>
            <div className="font-mono" style={{ fontSize: 10, letterSpacing: 2, marginTop: 6 }}>
              ROOM CODE
            </div>
            <div className="font-mono" style={{ fontSize: 17, fontWeight: 800, letterSpacing: 3 }}>
              {nextMeal.room_code}
            </div>
          </div>
        </div>
      )}

      {/* Filter Chips */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
        <button
          type="button"
          className={`bite-chip ${scope === 'explore' ? 'selected' : ''}`}
          onClick={() => {
            setScope('explore');
            setHistory(false);
          }}
        >
          Explore
        </button>
        <button
          type="button"
          className={`bite-chip ${scope === 'mine' && !history ? 'selected' : ''}`}
          onClick={() => {
            setScope('mine');
            setHistory(false);
          }}
        >
          My plans
        </button>
        {scope === 'mine' && (
          <button
            type="button"
            className={`bite-chip ${history ? 'selected' : ''}`}
            onClick={() => setHistory((h) => !h)}
          >
            Past / Cancelled
          </button>
        )}
        <button
          type="button"
          className={`bite-chip ${dateFilter === today ? 'selected' : ''}`}
          onClick={() => setDateFilter((d) => (d === today ? undefined : today))}
        >
          Today
        </button>
        <button
          type="button"
          className={`bite-chip ${dateFilter === tomorrow ? 'selected' : ''}`}
          onClick={() => setDateFilter((d) => (d === tomorrow ? undefined : tomorrow))}
        >
          Tomorrow
        </button>
        <button
          type="button"
          className={`bite-chip ${mealFilter === 'lunch' ? 'selected' : ''}`}
          onClick={() => setMealFilter((m) => (m === 'lunch' ? 'any' : 'lunch'))}
        >
          Lunch
        </button>
        <button
          type="button"
          className={`bite-chip ${mealFilter === 'dinner' ? 'selected' : ''}`}
          onClick={() => setMealFilter((m) => (m === 'dinner' ? 'any' : 'dinner'))}
        >
          Dinner
        </button>
        {CANTEENS.map((c) => (
          <button
            key={c.id}
            type="button"
            className={`bite-chip ${canteenFilter === c.id ? 'selected' : ''}`}
            onClick={() => setCanteenFilter((cur) => (cur === c.id ? undefined : c.id))}
          >
            {c.name.split('·')[0].trim()}
          </button>
        ))}
      </div>

      {/* Split View: Tickets List + Lobby Details */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 22, alignItems: 'flex-start' }}>
        <div style={{ flex: '1.3 1 380px', minWidth: 0, display: 'flex', flexDirection: 'column', gap: 12 }}>
          {filteredParties.length === 0 ? (
            <div className="bite-slab" style={{ padding: 18, display: 'flex', alignItems: 'center', gap: 14 }}>
              <Bibi small mood="curious" />
              <div>
                <div style={{ fontWeight: 700, fontSize: 16 }}>No tables match these filters</div>
                <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
                  Open a table above and classmates can take a seat.
                </div>
              </div>
            </div>
          ) : (
            filteredParties.map((party) => {
              const isSelected = party.id === selectedId;
              const isJoined = party.members.some((m) => m.user_id === state.user.id);
              const openSeats = Math.max(0, party.capacity - party.members.length);
              return (
                <div
                  key={party.id}
                  onClick={() => setSelectedId(party.id)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') setSelectedId(party.id);
                  }}
                  style={{
                    display: 'flex',
                    borderRadius: 14,
                    border: '2.5px solid var(--ink)',
                    background: 'var(--surface)',
                    boxShadow: `${isSelected ? 5 : 3}px ${isSelected ? 5 : 3}px 0 0 ${
                      isSelected ? 'var(--forest)' : 'var(--shadow)'
                    }`,
                    overflow: 'hidden',
                    cursor: 'pointer',
                  }}
                >
                  <div
                    style={{
                      width: 84,
                      borderRight: '2px dashed var(--ink)',
                      background: isSelected ? 'var(--mint)' : 'var(--paper)',
                      color: isSelected ? 'var(--on-accent)' : 'var(--ink)',
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      padding: '12px 6px',
                      flexShrink: 0,
                    }}
                  >
                    <div className="font-mono" style={{ fontSize: 20, fontWeight: 800 }}>
                      {clockStr(party.scheduled_at)}
                    </div>
                    <div className="font-mono" style={{ fontSize: 10, marginTop: 2 }}>
                      {dayStr(party.scheduled_at) === today ? 'TODAY' : dayStr(party.scheduled_at).slice(5)}
                    </div>
                  </div>
                  <div style={{ flex: 1, minWidth: 0, padding: '12px 14px', display: 'flex', flexDirection: 'column', gap: 6 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <span className="font-mono" style={{ fontSize: 11, fontWeight: 700, color: isJoined ? 'var(--forest)' : 'var(--ink-soft)' }}>
                        {party.host_id === state.user.id
                          ? 'HOSTING'
                          : isJoined
                            ? 'YOUR TABLE'
                            : openSeats === 0
                              ? 'FULL'
                              : `${openSeats} SEATS LEFT`}
                      </span>
                      <span className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                        {party.meal.toUpperCase()}
                      </span>
                    </div>
                    <div className="font-display" style={{ fontSize: 18, fontWeight: 800 }}>
                      {party.title}
                    </div>
                    <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
                      {party.canteen_name} · host {party.host_name}
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 2 }}>
                      <div style={{ display: 'flex', gap: 4 }}>
                        {Array.from({ length: party.capacity }, (_, i) => {
                          const m = party.members[i];
                          return (
                            <div
                              key={i}
                              style={{
                                width: 24,
                                height: 24,
                                borderRadius: '50%',
                                border: `2px ${m ? 'solid' : 'dashed'} var(--ink)`,
                                background: m ? 'var(--cream)' : 'var(--surface)',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                fontSize: 10,
                                fontWeight: 700,
                              }}
                            >
                              {m ? m.display_name.charAt(0).toUpperCase() : ''}
                            </div>
                          );
                        })}
                      </div>
                      {!isJoined && party.status === 'open' && openSeats > 0 && (
                        <button
                          type="button"
                          className="bite-btn mint"
                          style={{ minHeight: 34, padding: '4px 12px', fontSize: 12 }}
                          onClick={(e) => {
                            e.stopPropagation();
                            joinParty(party.id);
                            setSelectedId(party.id);
                            showToast('Seat reserved!');
                          }}
                        >
                          Join
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              );
            })
          )}
        </div>

        <div style={{ flex: '1 1 320px', minWidth: 0 }}>
          {selectedParty ? (
            renderDetails(selectedParty)
          ) : (
            <div className="bite-slab" style={{ padding: 24, textAlign: 'center', color: 'var(--ink-soft)' }}>
              <Users size={36} style={{ marginBottom: 8 }} />
              <div>Select a table to inspect the lobby and room code.</div>
            </div>
          )}
        </div>
      </div>

      {/* Create Table Modal */}
      <BiteSheet
        title="Open a table"
        visible={createOpen}
        onClose={() => setCreateOpen(false)}
        footer={
          <button type="button" className="bite-btn primary" disabled={!title.trim()} onClick={submitCreate}>
            Open table
          </button>
        }
      >
        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Table title</label>
          <input
            className="bite-input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Quick curry lunch before 1pm lecture"
          />
        </div>
        <div>
          <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Canteen</div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {CANTEENS.map((c) => (
              <button
                key={c.id}
                type="button"
                className={`bite-chip ${canteenId === c.id ? 'selected' : ''}`}
                onClick={() => setCanteenId(c.id)}
              >
                {c.name}
              </button>
            ))}
          </div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
          <div>
            <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Day</div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button type="button" className={`bite-chip ${dayChoice === 'today' ? 'selected' : ''}`} onClick={() => setDayChoice('today')}>
                Today
              </button>
              <button type="button" className={`bite-chip ${dayChoice === 'tomorrow' ? 'selected' : ''}`} onClick={() => setDayChoice('tomorrow')}>
                Tomorrow
              </button>
            </div>
          </div>
          <div>
            <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Meal</div>
            <div style={{ display: 'flex', gap: 8 }}>
              <button
                type="button"
                className={`bite-chip ${meal === 'lunch' ? 'selected' : ''}`}
                onClick={() => {
                  setMeal('lunch');
                  setTimeInput('12:15');
                }}
              >
                Lunch
              </button>
              <button
                type="button"
                className={`bite-chip ${meal === 'dinner' ? 'selected' : ''}`}
                onClick={() => {
                  setMeal('dinner');
                  setTimeInput('18:00');
                }}
              >
                Dinner
              </button>
            </div>
          </div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
          <div>
            <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Meet time</label>
            <input className="bite-input" type="time" value={timeInput} onChange={(e) => setTimeInput(e.target.value)} />
          </div>
          <div>
            <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Seats (2–8)</label>
            <input
              className="bite-input"
              type="number"
              min={2}
              max={8}
              value={capacity}
              onChange={(e) => setCapacity(Math.min(8, Math.max(2, Number(e.target.value) || 4)))}
            />
          </div>
        </div>
        <div>
          <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Visibility</div>
          <div style={{ display: 'flex', gap: 8 }}>
            <button type="button" className={`bite-chip ${visibility === 'public' ? 'selected' : ''}`} onClick={() => setVisibility('public')}>
              Campus public
            </button>
            <button type="button" className={`bite-chip ${visibility === 'private' ? 'selected' : ''}`} onClick={() => setVisibility('private')}>
              Private (code only)
            </button>
          </div>
        </div>
        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Meeting spot note</label>
          <input
            className="bite-input"
            value={note}
            onChange={(e) => setNote(e.target.value)}
            placeholder="Outside FamilyMart / window tables"
          />
        </div>
      </BiteSheet>

      {/* Join with Room Code */}
      <BiteSheet
        title="Join with a room code"
        visible={codeOpen}
        onClose={() => setCodeOpen(false)}
        footer={
          <button
            type="button"
            className="bite-btn primary"
            disabled={roomCodeInput.trim().length !== 6}
            onClick={handleJoinCode}
          >
            Join table
          </button>
        }
      >
        <div style={{ fontSize: 14, color: 'var(--ink-soft)' }}>
          Enter the 6-character code shared by a table member (try <strong>NTHU26</strong> or <strong>SHUIMU</strong>).
        </div>
        <input
          className="bite-input font-mono"
          maxLength={6}
          value={roomCodeInput}
          onChange={(e) => setRoomCodeInput(e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6))}
          placeholder="NTHU26"
        />
      </BiteSheet>
    </div>
  );
}
