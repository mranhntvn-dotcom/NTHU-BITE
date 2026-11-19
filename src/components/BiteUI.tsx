import { useEffect } from 'react';
import type { PropsWithChildren, ReactNode } from 'react';
import { X } from 'lucide-react';
import { dishArtUrl, dishPhotoUrl } from '../data/catalog';
import type { AvatarLook } from '../types';

export function BiteWordmark({ compact = false }: { compact?: boolean }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
      <div
        style={{
          width: compact ? 42 : 48,
          height: compact ? 42 : 48,
          background: 'var(--amber)',
          border: '2.5px solid var(--ink)',
          borderRadius: 14,
          boxShadow: '3px 3px 0 0 var(--shadow)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          transform: 'rotate(-4deg)',
          flexShrink: 0,
        }}
      >
        <span
          className="font-display"
          style={{ color: 'var(--on-accent)', fontWeight: 800, fontSize: compact ? 24 : 28, lineHeight: 1 }}
        >
          b
        </span>
      </div>
      <div>
        <div style={{ fontSize: 10, fontWeight: 700, letterSpacing: 1.5, color: 'var(--ink-soft)' }}>NTHU</div>
        <div
          className="font-display"
          style={{ fontSize: compact ? 22 : 26, fontWeight: 800, lineHeight: 1, letterSpacing: -0.5 }}
        >
          BITE.
        </div>
        {!compact && <div style={{ fontSize: 11, color: 'var(--ink-soft)', marginTop: 2 }}>Discover. Eat. Connect.</div>}
      </div>
    </div>
  );
}

export type BibiMood = 'wave' | 'curious' | 'thinking' | 'happy' | 'eating';

export function Bibi({ mood = 'wave', small = false }: { mood?: BibiMood; small?: boolean }) {
  const size = small ? 50 : 82;
  return (
    <div
      role="img"
      aria-label={`Bibi, your white bun food buddy, ${mood}`}
      style={{
        position: 'relative',
        width: size + 16,
        height: size + 14,
        display: 'flex',
        alignItems: 'flex-end',
        justifyContent: 'center',
        flexShrink: 0,
      }}
    >
      {/* Amber leaf */}
      <div
        style={{
          position: 'absolute',
          top: 2,
          left: size / 2,
          width: size * 0.24,
          height: size * 0.18,
          background: '#FFC531',
          border: '2px solid #1B1B1B',
          borderTopLeftRadius: 18,
          borderBottomRightRadius: 18,
          transform: 'rotate(-24deg)',
        }}
      />
      {/* White bun body */}
      <div
        style={{
          width: size,
          height: size * 0.82,
          background: '#FFFFFF',
          border: '2.5px solid #1B1B1B',
          borderTopLeftRadius: size * 0.55,
          borderTopRightRadius: size * 0.55,
          borderBottomLeftRadius: size * 0.4,
          borderBottomRightRadius: size * 0.4,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <div style={{ display: 'flex', gap: size * 0.2, marginTop: 6 }}>
          {[0, 1].map((i) => (
            <div
              key={i}
              style={{
                width: 4,
                height: mood === 'happy' ? 3 : mood === 'curious' ? 8 : 6,
                borderRadius: 4,
                background: '#1B1B1B',
              }}
            />
          ))}
        </div>
        <div style={{ display: 'flex', gap: size * 0.36, marginTop: 3 }}>
          {[0, 1].map((i) => (
            <div key={i} style={{ width: size * 0.12, height: 5, borderRadius: 8, background: '#FFC531' }} />
          ))}
        </div>
        <div
          style={{
            marginTop: 2,
            width: mood === 'thinking' ? 4 : 12,
            height: mood === 'eating' ? 9 : 5,
            borderBottom: '2px solid #1B1B1B',
            borderRadius: 8,
            background: mood === 'eating' ? '#FFC531' : 'transparent',
          }}
        />
      </div>
      {mood === 'wave' && (
        <div
          style={{
            position: 'absolute',
            right: 0,
            bottom: size * 0.32,
            width: 13,
            height: 21,
            border: '2px solid #1B1B1B',
            borderRadius: 12,
            background: '#FFFFFF',
            transform: 'rotate(25deg)',
          }}
        />
      )}
    </div>
  );
}

const TILE_TONES = ['var(--amber)', 'var(--mint)', 'var(--pink)', 'var(--coral)'];

export function DishArt({
  dish,
  size = 56,
}: {
  dish: { id: number; name: string; description?: string | null; tags?: readonly string[]; has_photo?: boolean };
  size?: number;
}) {
  const realPhoto = dishPhotoUrl(dish);
  const art = dishArtUrl(dish);
  const tone = TILE_TONES[dish.id % TILE_TONES.length];
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: 12,
        border: '2px solid var(--ink)',
        background: tone,
        overflow: 'hidden',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0,
      }}
    >
      <img
        src={realPhoto ?? art}
        alt=""
        loading="lazy"
        style={{
          width: realPhoto ? '100%' : '82%',
          height: realPhoto ? '100%' : '82%',
          objectFit: realPhoto ? 'cover' : 'contain',
        }}
      />
    </div>
  );
}

export function Receipt({
  title,
  meta,
  stamp,
  footer,
  children,
}: PropsWithChildren<{
  title: string;
  meta?: string;
  stamp?: { label: string; tone?: string } | null;
  footer?: ReactNode;
}>) {
  return (
    <div className="bite-receipt">
      <div className="bite-receipt-tear top" aria-hidden="true">
        {Array.from({ length: 24 }, (_, i) => (
          <div key={i} className="bite-receipt-hole" />
        ))}
      </div>
      <div style={{ paddingRight: stamp ? 92 : 0 }}>
        <div className="font-mono" style={{ fontWeight: 700, fontSize: 15, letterSpacing: 2 }}>
          {title}
        </div>
        {meta && (
          <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)', marginTop: 2 }}>
            {meta}
          </div>
        )}
      </div>
      <hr className="bite-receipt-rule" />
      {children}
      {footer}
      {stamp && (
        <div
          className="bite-stamp"
          style={stamp.tone ? { borderColor: stamp.tone, color: stamp.tone } : undefined}
        >
          {stamp.label}
        </div>
      )}
      <div className="bite-receipt-tear bottom" aria-hidden="true">
        {Array.from({ length: 24 }, (_, i) => (
          <div key={i} className="bite-receipt-hole" />
        ))}
      </div>
    </div>
  );
}

export function ReceiptRule() {
  return <hr className="bite-receipt-rule" />;
}

export function ReceiptLine({
  name,
  sub,
  amount,
  leading,
}: {
  name: string;
  sub?: string;
  amount?: string;
  leading?: ReactNode;
}) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, minHeight: 44 }}>
      {leading}
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{ fontWeight: 700, fontSize: 14, lineHeight: 1.3 }}>{name}</div>
        {sub && (
          <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', marginTop: 2 }}>
            {sub}
          </div>
        )}
      </div>
      {amount && (
        <div className="font-mono" style={{ fontWeight: 700, fontSize: 14, whiteSpace: 'nowrap' }}>
          {amount}
        </div>
      )}
    </div>
  );
}

export function ReceiptTotal({
  total,
  budget,
  label = 'TOTAL',
}: {
  total: number;
  budget?: number;
  label?: string;
}) {
  const over = budget !== undefined && total > budget;
  const ratio = budget ? Math.min(1, total / budget) : 0;
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
        <span className="font-mono" style={{ fontWeight: 700, fontSize: 15, letterSpacing: 1 }}>
          {label}
        </span>
        <span
          className="font-mono"
          style={{ fontWeight: 700, fontSize: 20, color: over ? 'var(--error)' : 'var(--ink)' }}
        >
          NT$ {total}
        </span>
      </div>
      {budget !== undefined && (
        <>
          <div
            style={{
              height: 10,
              borderRadius: 6,
              border: '2px solid var(--ink)',
              background: 'var(--cream)',
              overflow: 'hidden',
            }}
          >
            <div
              style={{
                width: `${Math.round(ratio * 100)}%`,
                height: '100%',
                background: over ? 'var(--tomato)' : 'var(--mint)',
              }}
            />
          </div>
          <div className="font-mono" style={{ fontSize: 12, color: over ? 'var(--error)' : 'var(--ink-soft)' }}>
            {over ? `NT$ ${total - budget} over the NT$ ${budget} budget` : `NT$ ${budget - total} left of NT$ ${budget}`}
          </div>
        </>
      )}
    </div>
  );
}

export function BiteSheet({
  title,
  visible,
  onClose,
  children,
  footer,
  receipt = false,
}: PropsWithChildren<{
  title: string;
  visible: boolean;
  onClose: () => void;
  footer?: ReactNode;
  receipt?: boolean;
}>) {
  useEffect(() => {
    if (!visible) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [visible, onClose]);

  if (!visible) return null;
  return (
    <div
      className="bite-modal-backdrop"
      role="dialog"
      aria-modal="true"
      aria-label={title}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div className={`bite-modal-card ${receipt ? 'receipt' : ''}`}>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: 12,
            padding: '18px 22px 10px',
          }}
        >
          <h2
            className={receipt ? 'font-mono' : 'font-display'}
            style={{
              margin: 0,
              fontSize: receipt ? 15 : 22,
              letterSpacing: receipt ? 2 : -0.3,
              fontWeight: 800,
            }}
          >
            {title}
          </h2>
          <button type="button" className="bite-icon-btn" aria-label="Close" onClick={onClose}>
            <X size={20} />
          </button>
        </div>
        <div className="bite-modal-body">{children}</div>
        {footer && <div className="bite-modal-footer">{footer}</div>}
      </div>
    </div>
  );
}

export function BiteAvatar({
  name,
  size = 44,
  ring = false,
}: {
  name: string;
  size?: number;
  ring?: boolean;
}) {
  const initials = name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p.charAt(0).toUpperCase())
    .join('');

  return (
    <div
      aria-label={`${name} avatar`}
      style={{
        width: size,
        height: size,
        borderRadius: '50%',
        background: 'var(--cream)',
        border: ring ? '3px solid var(--pink)' : '2px solid var(--ink)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontWeight: 800,
        fontSize: Math.round(size * 0.34),
        color: 'var(--ink)',
        flexShrink: 0,
      }}
    >
      {initials || '?'}
    </div>
  );
}

export function PaperDoll({ look, height = 210 }: { look: AvatarLook; height?: number }) {
  const u = height / 8;
  const isDress = look.topStyle === 'dress';
  const isSkirt = look.bottomStyle === 'skirt';
  const isShorts = look.bottomStyle === 'shorts';
  const longGarment = isDress || isSkirt;

  return (
    <div
      role="img"
      aria-label="Customizable NTHU student chibi avatar"
      style={{
        height,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'flex-end',
        position: 'relative',
        userSelect: 'none',
      }}
    >
      {/* Hair back for long/twintails/bob */}
      {(look.hairStyle === 'long' || look.hairStyle === 'twintails' || look.hairStyle === 'bob') && (
        <div
          style={{
            position: 'absolute',
            bottom: u * 4.2,
            width: look.hairStyle === 'twintails' ? u * 3.8 : u * 3.1,
            height: look.hairStyle === 'long' ? u * 3.0 : u * 2.1,
            borderRadius: u * 0.9,
            background: look.hairColor,
            border: '2px solid #1B1B1B',
          }}
        />
      )}
      {look.hairStyle === 'bun' && (
        <div
          style={{
            width: u * 1.1,
            height: u * 0.9,
            borderRadius: '50%',
            background: look.hairColor,
            border: '2px solid #1B1B1B',
            marginBottom: -u * 0.35,
            zIndex: 2,
          }}
        />
      )}
      {/* Head */}
      <div
        style={{
          position: 'relative',
          width: u * 2.55,
          height: u * 2.35,
          borderRadius: u * 1.2,
          background: look.skin,
          border: '2.5px solid #1B1B1B',
          borderTopWidth: u * 0.68,
          borderTopColor: look.hairColor,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 2,
        }}
      >
        {/* Eyes */}
        <div style={{ display: 'flex', gap: u * 0.55, marginTop: u * 0.1 }}>
          <div
            style={{
              width: look.expression === 'cool' ? u * 0.36 : 5,
              height: look.expression === 'cool' ? 4 : 6,
              borderRadius: 4,
              background: '#1B1B1B',
            }}
          />
          <div
            style={{
              width: look.expression === 'cool' ? u * 0.36 : 5,
              height: look.expression === 'wink' ? 2.5 : look.expression === 'cool' ? 4 : 6,
              borderRadius: 4,
              background: '#1B1B1B',
              marginTop: look.expression === 'wink' ? 2 : 0,
            }}
          />
        </div>
        {/* Cheeks */}
        <div style={{ display: 'flex', gap: u * 0.95, marginTop: 2 }}>
          <div style={{ width: u * 0.28, height: 4, borderRadius: 4, background: '#FF8A6B', opacity: 0.7 }} />
          <div style={{ width: u * 0.28, height: 4, borderRadius: 4, background: '#FF8A6B', opacity: 0.7 }} />
        </div>
        {/* Mouth */}
        <div
          style={{
            marginTop: 3,
            width: look.expression === 'grin' ? u * 0.45 : u * 0.3,
            height: look.expression === 'grin' ? u * 0.22 : 4,
            borderBottom: '2px solid #1B1B1B',
            borderRadius: '0 0 8px 8px',
            background: look.expression === 'grin' ? '#FF6B4A' : 'transparent',
          }}
        />
      </div>

      {/* Torso / Top / Dress */}
      <div
        style={{
          position: 'relative',
          width: u * (isDress ? 2.4 : 2.15),
          height: u * (longGarment ? 2.5 : 1.75),
          marginTop: u * 0.05,
          borderTopLeftRadius: u * 0.55,
          borderTopRightRadius: u * 0.55,
          borderBottomLeftRadius: longGarment ? u * 0.4 : 6,
          borderBottomRightRadius: longGarment ? u * 0.4 : 6,
          background: look.topColor,
          border: '2.5px solid #1B1B1B',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 2,
        }}
      >
        {look.topStyle === 'varsity' && (
          <div style={{ width: 4, height: '82%', background: '#FFF4E0', borderRadius: 2 }} />
        )}
        {look.topStyle === 'hoodie' && (
          <div
            style={{
              width: u * 0.9,
              height: u * 0.5,
              border: '2px solid #1B1B1B',
              borderRadius: 6,
              marginTop: u * 0.5,
              background: 'rgba(255,255,255,0.22)',
            }}
          />
        )}
        {look.topStyle === 'shirt' && (
          <div
            style={{
              position: 'absolute',
              top: 0,
              width: u * 0.65,
              height: u * 0.35,
              borderBottom: '2px solid #1B1B1B',
              borderLeft: '2px solid #1B1B1B',
              borderRight: '2px solid #1B1B1B',
              background: '#FFFFFF',
            }}
          />
        )}
      </div>

      {/* Pants / Shorts */}
      {!longGarment && (
        <div style={{ display: 'flex', gap: u * 0.14, zIndex: 2 }}>
          {[0, 1].map((i) => (
            <div
              key={i}
              style={{
                width: u * 0.88,
                height: u * (isShorts ? 0.72 : 1.38),
                background: look.bottomColor,
                border: '2px solid #1B1B1B',
                borderRadius: 4,
              }}
            />
          ))}
        </div>
      )}

      {/* Legs */}
      <div style={{ display: 'flex', gap: u * 0.35, zIndex: 1 }}>
        {[0, 1].map((i) => (
          <div
            key={i}
            style={{
              width: u * 0.52,
              height: u * (isShorts || longGarment ? 0.72 : 0.16),
              background: look.skin,
              borderLeft: '2px solid #1B1B1B',
              borderRight: '2px solid #1B1B1B',
            }}
          />
        ))}
      </div>

      {/* Shoes */}
      <div style={{ display: 'flex', gap: u * 0.22, zIndex: 2 }}>
        {[0, 1].map((i) => (
          <div
            key={i}
            style={{
              width: u * 0.92,
              height: u * 0.42,
              borderRadius: u * 0.22,
              background: look.shoesColor,
              border: '2px solid #1B1B1B',
            }}
          />
        ))}
      </div>
    </div>
  );
}
