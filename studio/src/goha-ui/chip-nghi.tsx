import React from 'react';
import { Letters } from './glass';
import { clamp01, easeOut3, enter, fadeIn, leave, lerp, wob } from './motion';
import { glow, rgba, UI, type Pair } from './theme';

// Thought bubbles: the worries of a character float around its head as bubbles (each trailing three small dots back to the
// head), and a tall vertical bar beside the scene sinks with every worry that lands. Both are placed relative to the
// character, so the caller says where the head is. The bar value is the start plus the `delta` of every landed bubble.

export type Chip = {
  text: string;
  at: number;
  /** change of the bar when this bubble lands, in percent points */
  delta: number;
  tone?: 'pair' | 'red';
  /** where the bubble floats, as an offset from the head in px */
  dx?: number;
  dy?: number;
};

export type ChipNghiProps = {
  f: number;
  at: number;
  until?: number;
  /** centre of the character's head in frame px */
  dau: { x: number; y: number };
  chips: Chip[];
  /** starting value of the bar, 0..100 */
  start: number;
  /** label under the bar */
  nhan: string;
  pair: Pair;
  /** where the bar stands: x of its centre, top and height in px */
  thanh?: { x: number; y: number; h: number };
  /** size of the bubble text in px */
  size?: number;
};

/** default offsets from the head for the bubbles in order (upper side first); they wrap around */
const SLOTS: [number, number][] = [
  [-340, -250],
  [180, -330],
  [-560, -80],
  [430, -150],
  [-120, -430],
];

/** The bar value at f: start plus the deltas of landed bubbles, easing over 10 frames after each landing. */
export const barAt = (f: number, start: number, chips: Chip[]): number => {
  let v = start;
  let prev = start;
  let last = -999;
  for (const c of [...chips].sort((p, q) => p.at - q.at)) {
    if (f < c.at) break;
    prev = v;
    v = Math.max(0, Math.min(100, v + c.delta));
    last = c.at;
  }
  return lerp(prev, v, easeOut3((f - last) / 10));
};

export const ChipNghi: React.FC<ChipNghiProps> = ({ f, at, until, dau, chips, start, nhan, pair, thanh = { x: 170, y: 190, h: 640 }, size = 46 }) => {
  const o = fadeIn(f, at, 4) * leave(f, until, 6);
  const v = barAt(f, start, chips);
  const e = enter(f, at, 12);
  const low = v < 30;
  const col = low ? UI.red : pair.main;
  const BW = 74;
  const fillH = (thanh.h - 12) * (v / 100);
  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o }}>
      {/* the bar: a tall capsule, filling from the bottom */}
      <div style={{ position: 'absolute', left: thanh.x - BW / 2, top: thanh.y, width: BW, height: thanh.h, borderRadius: BW / 2, border: `5px solid ${rgba(col, 0.9)}`, background: 'rgba(12,8,22,0.82)', boxShadow: `${glow(col, 0.5, 28)}, inset 0 0 18px rgba(0,0,0,0.6)`, overflow: 'hidden', transform: `scaleY(${0.85 + 0.15 * Math.min(1.06, e)})`, transformOrigin: '50% 100%' }}>
        <div style={{ position: 'absolute', left: 6, right: 6, bottom: 6, height: Math.max(0, fillH), borderRadius: BW / 2 - 6, background: `linear-gradient(90deg, ${rgba(UI.ink, 0.45)} 0%, ${col} 35%, ${col} 100%)`, boxShadow: glow(col, 0.6, 14) }} />
        {Array.from({ length: 9 }, (_, i) => (
          <div key={i} style={{ position: 'absolute', right: 0, width: i % 2 === 0 ? 22 : 12, height: 3, bottom: 6 + ((thanh.h - 12) * (i + 1)) / 10, background: rgba(UI.ink, 0.35) }} />
        ))}
      </div>
      <div style={{ position: 'absolute', left: thanh.x - 150, width: 300, top: thanh.y - 78, textAlign: 'center', opacity: clamp01(e * 1.5) }}>
        <Letters size={64} color={low ? UI.red : UI.ink} halo={col}>
          {Math.round(v)}%
        </Letters>
      </div>
      <div style={{ position: 'absolute', left: thanh.x - 160, width: 320, top: thanh.y + thanh.h + 14, textAlign: 'center', opacity: clamp01(e * 1.5) }}>
        <Letters size={26} weight={700} spacing={2} color={pair.soft}>
          {nhan}
        </Letters>
      </div>

      {chips.map((c, i) => {
        if (f < c.at) return null;
        const slot = SLOTS[i % SLOTS.length];
        const dx = c.dx ?? slot[0];
        const dy = c.dy ?? slot[1];
        const ce = enter(f, c.at, 9);
        const drift = { x: wob(i + 1, f * 0.5) * 7, y: wob(i + 5, f * 0.45) * 6 };
        const bx = dau.x + dx + drift.x;
        const by = dau.y + dy + drift.y;
        const red = c.tone === 'red';
        const bubbleCol = red ? UI.red : '#F7EEF1';
        const textCol = red ? UI.ink : pair.deep;
        // three dots from the bubble toward the head, appearing one after another (2 frames apart)
        const dots = [0.78, 0.6, 0.44].map((k, di) => ({ x: lerp(dau.x, bx, k), y: lerp(dau.y, by, k), r: 8 + di * 3, p: clamp01((f - c.at - 3 - di * 2) / 4) }));
        return (
          <React.Fragment key={i}>
            {dots.map((d, di) => (
              <span key={di} style={{ position: 'absolute', left: d.x - d.r, top: d.y - d.r, width: d.r * 2, height: d.r * 2, borderRadius: d.r, background: bubbleCol, opacity: d.p * 0.95, transform: `scale(${d.p})`, boxShadow: glow(red ? UI.red : pair.main, 0.5, 12) }} />
            ))}
            <div style={{ position: 'absolute', left: bx, top: by, opacity: clamp01((f - c.at) / 3), transform: `translate(-50%, -50%) scale(${0.65 + 0.35 * ce})` }}>
              <div style={{ borderRadius: 44, padding: '10px 36px 14px', background: bubbleCol, boxShadow: `${glow(red ? UI.red : pair.main, 0.55, 30)}, 0 12px 22px rgba(0,0,0,0.4)` }}>
                <Letters size={size} color={textCol} style={{ textShadow: 'none' }}>
                  {c.text}
                </Letters>
              </div>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};
