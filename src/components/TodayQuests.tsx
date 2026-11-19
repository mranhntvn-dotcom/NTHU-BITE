import { CheckCircle2 } from 'lucide-react';
import { useBite } from '../state/BiteContext';
import { Receipt, ReceiptRule } from './BiteUI';

export function TodayQuests() {
  const { quests, claimQuest, state, level } = useBite();
  const doneCount = quests.filter((q) => q.progress >= q.target).length;

  return (
    <Receipt
      title="TODAY'S QUESTS"
      meta={`LV ${level} · ${state.xp} CP · ${doneCount}/${quests.length} DONE`}
      stamp={{ label: 'CLUB PASS', tone: 'var(--forest)' }}
    >
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {quests.map((q) => {
          const ready = q.progress >= q.target;
          return (
            <div
              key={q.id}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 10,
                padding: '6px 0',
              }}
            >
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ fontWeight: 700, fontSize: 13 }}>{q.title}</div>
                <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                  {q.progress}/{q.target} · +{q.xp} CP
                </div>
              </div>
              {q.claimed ? (
                <span
                  className="font-mono"
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 4,
                    fontSize: 11,
                    fontWeight: 700,
                    color: 'var(--forest)',
                  }}
                >
                  <CheckCircle2 size={14} /> CLAIMED
                </span>
              ) : ready ? (
                <button
                  type="button"
                  className="bite-btn mint"
                  style={{ minHeight: 34, padding: '4px 12px', fontSize: 12 }}
                  onClick={() => claimQuest(q.id)}
                >
                  Claim +{q.xp}
                </button>
              ) : (
                <span className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                  ACTIVE
                </span>
              )}
            </div>
          );
        })}
      </div>
      <ReceiptRule />
      <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
        Earn Club Points by logging meals, saving plans, and eating together.
      </div>
    </Receipt>
  );
}
