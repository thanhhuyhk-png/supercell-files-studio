import React from 'react';
import { Glass, Letters } from './glass';
import { clamp01, easeIn3, easeOut3, enter, fadeIn, lerp, leave } from './motion';
import { glow, rgba, UI, type Pair } from './theme';

// Scoreboard: a small plaque docked in the top-left corner all through a film. At a turning point it FLIPS over like a board
// on a hinge: the small face turns away and a big face of the same plaque turns in at the middle of the frame, then back.
// Goha's own layout: a lit well per side (label over a rolling number), a diamond between them and a tug bar under both
// whose notch slides toward the side that leads.

export type Side = { label: string; pair: Pair; start?: number; steps?: { at: number; to: number }[] };

/** The score shown at frame f, the one before it, and the frame it last changed (for the flash). */
export const scoreAt = (f: number, s: Side): { v: number; prev: number; changed: number } => {
  let v = s.start ?? 0;
  let prev = v;
  let changed = -999;
  for (const st of s.steps ?? []) {
    if (f < st.at) break;
    prev = v;
    v = st.to;
    changed = st.at;
  }
  return { v, prev, changed };
};

const Num: React.FC<{ f: number; side: Side; color: string }> = ({ f, side, color }) => {
  const { v, prev, changed } = scoreAt(f, side);
  const roll = easeOut3((f - changed) / 7);
  const h = 74;
  const cell = (n: number, top: number) => (
    <div style={{ position: 'absolute', left: 0, right: 0, top, textAlign: 'center' }}>
      <Letters size={64} color={color} halo={side.pair.main}>
        {n}
      </Letters>
    </div>
  );
  return (
    <div style={{ position: 'relative', width: 96, height: h, overflow: 'hidden' }}>
      {roll < 1 && prev !== v ? (
        <>
          {cell(prev, -roll * h)}
          {cell(v, (1 - roll) * h)}
        </>
      ) : (
        cell(v, 0)
      )}
    </div>
  );
};

export type BangDiemProps = {
  f: number;
  a: Side;
  b: Side;
  /** frame the plaque first appears */
  at?: number;
  until?: number;
  /** spans where the plaque flips to the big face in the middle of the frame */
  big?: { at: number; until: number }[];
  /** scale of the big face */
  bigScale?: number;
  /** top-left corner of the docked plaque, px */
  dock?: { x: number; y: number };
};

const BIG_IN = 14;
const BIG_OUT = 10;

/** 0 = docked, 1 = blown up: eases out with the 6 % overshoot going in, a short ease-in coming back. */
export const bigAt = (f: number, big: { at: number; until: number }[] | undefined): number => {
  let p = 0;
  for (const g of big ?? []) {
    if (f >= g.at && f < g.until - BIG_OUT) p = Math.max(p, enter(f, g.at, BIG_IN));
    else if (f >= g.until - BIG_OUT && f < g.until) p = Math.max(p, 1 - easeIn3((f - (g.until - BIG_OUT)) / BIG_OUT));
  }
  return p;
};

const mix = (x: string, y: string): string => {
  const n = (h: string, k: number) => parseInt(h.replace('#', '').slice(k, k + 2), 16);
  const c = (k: number) => Math.round((n(x, k) + n(y, k)) / 2).toString(16).padStart(2, '0');
  return `#${c(0)}${c(2)}${c(4)}`;
};
/** the plaque's own rim colour: halfway between the two sides, so it reads as neutral */
const midPair = (p: Pair, q: Pair): Pair => ({ id: `${p.id}-${q.id}`, main: mix(p.main, q.main), deep: mix(p.deep, q.deep), soft: mix(p.soft, q.soft) });

const Plaque: React.FC<{ f: number; a: Side; b: Side }> = ({ f, a, b }) => {
  const sa = scoreAt(f, a);
  const sb = scoreAt(f, b);
  const share = (x: number, y: number) => (x + y === 0 ? 0.5 : x / (x + y));
  const last = Math.max(sa.changed, sb.changed);
  const notch = lerp(share(sa.prev, sb.prev), share(sa.v, sb.v), easeOut3((f - last) / 12));
  const flash = (s: Side) => 1 - clamp01((f - scoreAt(f, s).changed) / 18);
  const well = (s: Side) => (
    <div style={{ width: 150, textAlign: 'center', position: 'relative' }}>
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 7, height: 22 }}>
        <span style={{ width: 9, height: 9, borderRadius: 9, background: s.pair.main, boxShadow: glow(s.pair.main, 0.9, 10) }} />
        <Letters size={19} weight={800} spacing={2} color={s.pair.main} halo={s.pair.main}>
          {s.label}
        </Letters>
      </div>
      <div style={{ display: 'flex', justifyContent: 'center' }}>
        <Num f={f} side={s} color={flash(s) > 0.4 ? s.pair.soft : UI.ink} />
      </div>
      <div style={{ position: 'absolute', left: 14, right: 14, bottom: -2, height: 3, borderRadius: 3, background: s.pair.main, opacity: 0.25 + 0.75 * flash(s), boxShadow: glow(s.pair.main, 0.8 * flash(s), 14) }} />
    </div>
  );
  return (
    <Glass pair={midPair(a.pair, b.pair)} radius={26} strength={0.85} style={{ width: 468, padding: '10px 18px 16px', boxSizing: 'border-box' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        {well(a)}
        <svg width={30} height={30} viewBox="-15 -15 30 30">
          <path d="M0 -11 L11 0 L0 11 L-11 0 Z" fill="none" stroke={rgba(UI.ink, 0.55)} strokeWidth={2} strokeLinejoin="round" />
          <path d="M0 -5 L5 0 L0 5 L-5 0 Z" fill={rgba(UI.ink, 0.8)} />
        </svg>
        {well(b)}
      </div>
      <div style={{ position: 'relative', marginTop: 8, height: 8, borderRadius: 8, overflow: 'hidden', background: 'rgba(255,255,255,0.07)' }}>
        <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${notch * 100}%`, background: a.pair.main, boxShadow: glow(a.pair.main, 0.6, 10) }} />
        <div style={{ position: 'absolute', right: 0, top: 0, bottom: 0, width: `${(1 - notch) * 100}%`, background: b.pair.main, boxShadow: glow(b.pair.main, 0.6, 10) }} />
        <div style={{ position: 'absolute', left: `${notch * 100}%`, top: -2, bottom: -2, width: 4, marginLeft: -2, background: UI.ink, boxShadow: glow(UI.ink, 0.9, 8) }} />
      </div>
    </Glass>
  );
};

export const BangDiem: React.FC<BangDiemProps> = ({ f, a, b, at = 0, until, big, bigScale = 2.2, dock = { x: 48, y: 36 } }) => {
  const e = enter(f, at, 9);
  const o = fadeIn(f, at) * leave(f, until);
  const bp = bigAt(f, big);
  // first half of the flip: the docked face turns away (0 → -90 deg); second half: the big face turns in (90 → 0, with the overshoot)
  const outDeg = -Math.min(1, bp / 0.5) * 90;
  const inDeg = bp < 0.5 ? 90 : 90 * (1 - (bp - 0.5) / 0.5);
  const showSmall = bp < 0.5;
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, perspective: 1600, perspectiveOrigin: '50% 50%', pointerEvents: 'none' }}>
      {showSmall && (
        <div style={{ position: 'absolute', left: dock.x, top: dock.y, transformOrigin: '0% 50%', transform: `scale(${0.82 + 0.18 * Math.min(1.06, e)}) rotateX(${outDeg}deg)` }}>
          <Plaque f={f} a={a} b={b} />
        </div>
      )}
      {!showSmall && (
        <div style={{ position: 'absolute', left: 960, top: 540, transformOrigin: '50% 50%', transform: `translate(-50%, -50%) scale(${bigScale}) rotateX(${inDeg}deg)`, filter: 'drop-shadow(0 30px 40px rgba(0,0,0,0.55))' }}>
          <Plaque f={f} a={a} b={b} />
        </div>
      )}
    </div>
  );
};
