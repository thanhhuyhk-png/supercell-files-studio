import React from 'react';
import { Glass, Letters, Place, clamp01, countUp, enter, fadeIn, glow, leave, rgba, UI, type Pair } from '../goha-ui';
import type { Anchor } from '../goha-ui/glass';

// American-English twin of goha-ui ChipSoLieu (goha-ui hard-codes the Vietnamese number format 1.000 / 4,5; this copy prints 1,000 / 4.5).
// Figure chip: a big number over a one-line label, the number counting up to its value. Every figure of a film uses this
// one chip (a number is always "number + label"), so viewers read it without thinking.

export type ChipSoLieuEnProps = {
  f: number;
  at: number;
  until?: number;
  /** final value */
  value: number;
  from?: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  /** one line, capitals */
  label: string;
  pair: Pair;
  x?: number;
  y?: number;
  anchor?: Anchor;
  /** frames the count takes */
  run?: number;
  /** font size of the number in px; the label is 0.3 of it */
  size?: number;
};

/** digits sit in fixed-width cells so the number never jitters while it counts */
const Digits: React.FC<{ text: string; size: number; color: string; halo: string }> = ({ text, size, color, halo }) => (
  <span style={{ display: 'inline-flex', alignItems: 'baseline' }}>
    {text.replace(/ /g, ' ').split('').map((c, i) => {
      const isDigit = c >= '0' && c <= '9';
      return (
        <span key={i} style={{ display: 'inline-block', width: isDigit ? size * 0.62 : undefined, textAlign: 'center' }}>
          <Letters size={size} color={color} halo={halo}>
            {c}
          </Letters>
        </span>
      );
    })}
  </span>
);

export const ChipSoLieuEn: React.FC<ChipSoLieuEnProps> = ({ f, at, until, value, from = 0, decimals = 0, prefix = '', suffix = '', label, pair, x = 960, y = 540, anchor = 'c', run = 26, size = 132 }) => {
  const e = enter(f, at, 10);
  const o = fadeIn(f, at, 4) * leave(f, until);
  const v = countUp(f, at + 3, run, from, value);
  const landed = clamp01((f - (at + 3 + run)) / 14);
  const ring = landed > 0 && landed < 1 ? 1 - landed : 0;
  const text = `${prefix}${fmtEn(v, decimals)}${suffix}`;
  return (
    <Place x={x} y={y} anchor={anchor} scale={0.8 + 0.2 * e} opacity={o} dy={(1 - Math.min(1, e)) * 24}>
      <div style={{ position: 'relative' }}>
        <Glass pair={pair} radius={28} style={{ padding: `${size * 0.14}px ${size * 0.32}px ${size * 0.2}px`, textAlign: 'center' }}>
          <Digits text={text} size={size} color={UI.ink} halo={pair.main} />
          <div style={{ margin: `${size * 0.04}px auto ${size * 0.09}px`, height: 4, width: `${40 + 60 * landed}%`, borderRadius: 4, background: pair.main, boxShadow: glow(pair.main, 0.8, 12) }} />
          <Letters size={size * 0.27} weight={700} spacing={size * 0.025} color={pair.soft}>
            {label}
          </Letters>
        </Glass>
        <div style={{ position: 'absolute', inset: -10 * ring, borderRadius: 34, border: `3px solid ${rgba(pair.main, 0.7 * ring)}`, opacity: ring, pointerEvents: 'none' }} />
      </div>
    </Place>
  );
};

/** US number format: comma for thousands, dot for decimals (1000 -> "1,000", 4.5 -> "4.5") */
export const fmtEn = (n: number, decimals = 0): string => {
  const [i, d] = Math.abs(n).toFixed(decimals).split('.');
  const grouped = i.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  return (n < 0 ? '-' : '') + (d ? `${grouped}.${d}` : grouped);
};
