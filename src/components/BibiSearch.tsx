import { useState } from 'react';
import { ArrowUp, ChevronRight } from 'lucide-react';
import { searchBibi, type BibiSearchResult } from '../engine/bibi';
import { cleanLabel } from '../data/catalog';
import type { Dish } from '../types';
import { Bibi, DishArt } from './BiteUI';
import { DishSheet } from './DishSheet';

const IDEAS = ['Noodles under 100', 'Something vegetarian', 'Comfort food', 'Surprise me'];

const UNSUPPORTED_WORDS: Record<string, string> = {
  allergens: 'allergens',
  spice: 'spice level',
  texture: 'texture',
  nutrition: 'calories or nutrition',
  location: 'location or opening hours',
  unrecognized: 'some other parts',
};

function understoodChips(result: BibiSearchResult): string[] {
  const i = result.intent;
  return [
    i.diet !== 'any' ? i.diet : '',
    i.tag ?? '',
    i.query ? `“${i.query}”` : '',
    i.min_price_twd != null
      ? i.max_price_twd != null
        ? `NT$ ${i.min_price_twd}–${i.max_price_twd}`
        : `from NT$ ${i.min_price_twd}`
      : i.max_price_twd != null
        ? `up to NT$ ${i.max_price_twd}`
        : '',
    i.min_protein_g != null ? `${i.min_protein_g}g+ protein` : '',
    i.order === 'random' ? 'random pick' : i.order === 'price_asc' ? 'cheapest first' : 'best match',
  ].filter(Boolean);
}

function replyMessage(result: BibiSearchResult): string {
  const unsupported = result.intent.unsupported_constraints;
  if (unsupported.includes('allergens')) {
    return "I can't check allergens from the catalog. Please ask the stall directly.";
  }
  const found =
    result.total === 1
      ? 'Found one that fits.'
      : `Found ${result.total} that fit. Here are the best ${Math.min(result.total, result.dishes.length)}.`;
  if (unsupported.length && result.total > 0) {
    const words = [...new Set(unsupported.map((u) => UNSUPPORTED_WORDS[u] ?? 'some other parts'))];
    return `${found} I couldn't check ${words.join(', ')}, so ask the stall about that.`;
  }
  if (result.total === 0) {
    return result.intent.query
      ? `Nothing called “${result.intent.query}” on the menu right now.`
      : 'No dish fits all of that. Loosen one thing and ask again?';
  }
  return found;
}

export function BibiSearch() {
  const [prompt, setPrompt] = useState('');
  const [asked, setAsked] = useState('');
  const [result, setResult] = useState<BibiSearchResult | null>(null);
  const [openDish, setOpenDish] = useState<Dish | null>(null);

  function runSearch(text = prompt) {
    const trimmed = text.trim();
    if (!trimmed) return;
    setAsked(trimmed);
    setPrompt('');
    setResult(searchBibi(trimmed, 6));
  }

  return (
    <section
      aria-label="Ask Bibi menu search"
      style={{
        background: '#FFC531',
        border: '2.5px solid #1B1B1B',
        borderRadius: 20,
        boxShadow: '5px 5px 0 0 var(--shadow)',
        padding: '20px 22px',
        display: 'flex',
        flexDirection: 'column',
        gap: 14,
        color: '#1B1B1B',
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: 18, flexWrap: 'wrap' }}>
        <Bibi mood={result?.total ? 'happy' : 'wave'} />
        <div style={{ flex: 1, minWidth: 220, display: 'flex', flexDirection: 'column', gap: 10 }}>
          <h2 className="font-display" style={{ margin: 0, fontSize: 26, lineHeight: 1.15, fontWeight: 800, color: '#1B1B1B' }}>
            Tell Bibi what you&apos;re craving.
          </h2>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {IDEAS.map((idea) => (
              <button
                key={idea}
                type="button"
                onClick={() => runSearch(idea)}
                style={{
                  padding: '6px 13px',
                  borderRadius: 999,
                  border: '1.5px solid #1B1B1B',
                  background: '#FFF4E0',
                  color: '#1B1B1B',
                  fontWeight: 700,
                  fontSize: 13,
                  cursor: 'pointer',
                }}
              >
                {idea}
              </button>
            ))}
          </div>
        </div>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          runSearch();
        }}
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 8,
          border: '2px solid #1B1B1B',
          borderRadius: 999,
          padding: '4px 6px 4px 18px',
          minHeight: 54,
          background: '#FFF4E0',
        }}
      >
        <input
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          aria-label="Ask Bibi for a meal"
          placeholder="vegetarian noodles under 100"
          maxLength={300}
          style={{
            flex: 1,
            minWidth: 0,
            border: 0,
            background: 'transparent',
            color: '#1B1B1B',
            fontSize: 16,
            outline: 'none',
          }}
        />
        <button
          type="submit"
          aria-label="Ask Bibi"
          disabled={!prompt.trim()}
          style={{
            width: 42,
            height: 42,
            borderRadius: '50%',
            border: 0,
            background: '#1E7A55',
            color: '#FFFFFF',
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: prompt.trim() ? 'pointer' : 'not-allowed',
            opacity: prompt.trim() ? 1 : 0.45,
          }}
        >
          <ArrowUp size={20} />
        </button>
      </form>

      {asked && result && (
        <div
          style={{
            background: 'var(--paper)',
            color: 'var(--ink)',
            border: '2px solid var(--ink)',
            borderRadius: 14,
            padding: 14,
            display: 'flex',
            flexDirection: 'column',
            gap: 12,
          }}
        >
          <div
            style={{
              alignSelf: 'flex-end',
              background: 'var(--ink)',
              color: 'var(--paper)',
              border: '2px solid var(--ink)',
              borderRadius: '16px 16px 4px 16px',
              padding: '8px 14px',
              fontSize: 14,
            }}
          >
            {asked}
          </div>

          <div
            style={{
              alignSelf: 'flex-start',
              maxWidth: '90%',
              background: 'var(--surface)',
              border: '2px solid var(--ink)',
              borderRadius: '16px 16px 16px 4px',
              padding: '10px 14px',
              display: 'flex',
              flexDirection: 'column',
              gap: 8,
            }}
          >
            <div style={{ fontWeight: 700, fontSize: 14 }}>{replyMessage(result)}</div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {understoodChips(result).map((chip) => (
                <span
                  key={chip}
                  className="font-mono"
                  style={{
                    fontSize: 11,
                    border: '1.5px solid var(--ink)',
                    borderRadius: 999,
                    padding: '2px 9px',
                  }}
                >
                  {chip}
                </span>
              ))}
            </div>
          </div>

          {result.dishes.length > 0 && (
            <div
              style={{
                background: 'var(--surface)',
                border: '2px dashed var(--ink)',
                borderRadius: 12,
                padding: '4px 8px',
                display: 'flex',
                flexDirection: 'column',
              }}
            >
              {result.dishes.map((dish, idx) => (
                <div key={dish.id}>
                  {idx > 0 && <div style={{ borderTop: '1px solid var(--border-subtle)', margin: '0 4px' }} />}
                  <button
                    type="button"
                    onClick={() => setOpenDish(dish)}
                    style={{
                      width: '100%',
                      display: 'flex',
                      alignItems: 'center',
                      gap: 12,
                      padding: '10px 6px',
                      background: 'transparent',
                      border: 0,
                      cursor: 'pointer',
                      textAlign: 'left',
                    }}
                  >
                    <DishArt dish={dish} size={46} />
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ fontWeight: 700, fontSize: 14, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {cleanLabel(dish.name)}
                      </div>
                      <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                        {cleanLabel(dish.canteen.name)}
                        {dish.kcal != null ? ` · ${dish.kcal} kcal` : ''}
                      </div>
                      {result.reasons[idx]?.length > 0 && (
                        <div style={{ display: 'flex', gap: 6, marginTop: 4, flexWrap: 'wrap' }}>
                          {result.reasons[idx].map((r) => (
                            <span
                              key={r}
                              className="font-mono"
                              style={{
                                fontSize: 10,
                                border: '1px solid var(--ink)',
                                borderRadius: 999,
                                padding: '1px 7px',
                              }}
                            >
                              {r}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                    <span className="font-mono" style={{ fontWeight: 700, fontSize: 14 }}>
                      NT$ {dish.price_twd}
                    </span>
                    <ChevronRight size={18} color="var(--ink-soft)" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {openDish && <DishSheet dish={openDish} visible onClose={() => setOpenDish(null)} />}
    </section>
  );
}
