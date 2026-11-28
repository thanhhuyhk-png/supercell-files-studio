import React from 'react';
import { Letters, Place, type Anchor } from './glass';
import { clamp01, enter, fadeIn, leave, lerp } from './motion';
import { glow, rgba, UI, type Pair } from './theme';

// Name badge: introduces a character the first time it shows, as "nickname + one habit" (not a job title): a round
// avatar-style ring with a live dot, the nickname in the pair colour and the habit under it. It slides in from the side with
// the overshoot and the dot starts pulsing once it has landed.

export type BangTenProps = {
  f: number;
  at: number;
  until?: number;
  /** nickname, capitals */
  ten: string;
  /** one habit or quirk, one line (e.g. "3 GIỜ SÁNG VẪN ONLINE") */
  thoiQuen: string;
  pair: Pair;
  x?: number;
  y?: number;
  anchor?: Anchor;
  /** slide in from the left (default) or the right */
  tu?: 'trai' | 'phai';
  /** size of the nickname in px; the habit line is 0.5 of it */
  size?: number;
};

export const BangTen: React.FC<BangTenProps> = ({ f, at, until, ten, thoiQuen, pair, x = 960, y = 540, anchor = 'bl', tu = 'trai', size = 64 }) => {
  const e = enter(f, at, 11);
  const eText = enter(f, at + 4, 10);
  const o = fadeIn(f, at, 4) * leave(f, until, 6);
  const pulse = clamp01((f - (at + 12)) / 6) * (0.5 + 0.5 * Math.sin((f - at) * 0.35));
  const slide = (1 - Math.min(1.06, e)) * (tu === 'trai' ? -140 : 140);
  const sheen = clamp01((f - (at + 14)) / 16);
  const ring = size * 1.12;
  return (
    <Place x={x} y={y} anchor={anchor} opacity={o} dy={0}>
      <div style={{ transform: `translateX(${slide}px)`, display: 'flex', alignItems: 'center', gap: size * 0.3, padding: `${size * 0.18}px ${size * 0.5}px ${size * 0.18}px ${size * 0.2}px`, borderRadius: size, background: `linear-gradient(90deg, ${rgba(pair.deep, 0.95)}, rgba(8,6,16,0.92))`, border: `2px solid ${rgba(pair.main, 0.6)}`, boxShadow: `${glow(pair.main, 0.4, 28)}, 0 10px 24px rgba(0,0,0,0.45)`, overflow: 'hidden', position: 'relative' }}>
        <div style={{ width: ring, height: ring, borderRadius: ring, border: `4px solid ${pair.main}`, boxShadow: `${glow(pair.main, 0.6, 18)}, inset 0 0 14px ${rgba(pair.main, 0.35)}`, position: 'relative', flex: 'none', background: rgba(pair.main, 0.14) }}>
          <svg viewBox="0 0 100 100" width={ring - 8} height={ring - 8} style={{ position: 'absolute', left: 0, top: 0, right: 0, bottom: 0, margin: 'auto', filter: `drop-shadow(0 0 6px ${rgba(pair.main, 0.7)})` }}>
            {/* simple owl: ear tufts, round body, two big eyes, small beak */}
            <path d="M24 30 L30 12 L44 24 Z M76 30 L70 12 L56 24 Z" fill={pair.soft} />
            <ellipse cx="50" cy="56" rx="32" ry="34" fill={pair.soft} />
            <circle cx="36" cy="48" r="13" fill="#0B0714" />
            <circle cx="64" cy="48" r="13" fill="#0B0714" />
            <circle cx="36" cy="48" r="6" fill={pair.main} />
            <circle cx="64" cy="48" r="6" fill={pair.main} />
            <path d="M44 60 L56 60 L50 71 Z" fill={pair.deep} />
          </svg>
          <span style={{ position: 'absolute', right: -2, bottom: 2, width: ring * 0.24, height: ring * 0.24, borderRadius: ring, background: '#4CE08A', border: '3px solid #0B0714', boxShadow: `0 0 ${6 + 14 * pulse}px rgba(76, 224, 138, ${0.5 + 0.5 * pulse})` }} />
        </div>
        <div style={{ opacity: clamp01(eText * 1.5), transform: `translateX(${(1 - Math.min(1, eText)) * 24}px)` }}>
          <Letters size={size} spacing={4} color={pair.main} halo={pair.main} style={{ display: 'block' }}>
            {ten}
          </Letters>
          <Letters size={size * 0.5} weight={700} spacing={2} color={UI.ink} style={{ display: 'block' }}>
            {thoiQuen}
          </Letters>
        </div>
        <div style={{ position: 'absolute', top: 0, bottom: 0, width: 100, left: lerp(-160, 1100, sheen), background: `linear-gradient(100deg, transparent, ${rgba(UI.ink, 0.2)}, transparent)`, opacity: sheen > 0 && sheen < 1 ? 1 : 0 }} />
      </div>
    </Place>
  );
};
