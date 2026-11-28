import React from 'react';
import { clamp01, easeOut3, enter, lerp } from './motion';
import { glow, rgba, UI, type Pair } from './theme';

// Split screen: two shots side by side with a coloured dividing line. The line carries the two colours of the pair (each
// half glows its own side), so the viewer knows whose side is whose without a word. `ratio` is the share of the frame
// the left shot takes (0.5 = even); animate it to push the line.

export type ChiaDoiProps = {
  f: number;
  /** shots, each filling the whole frame (they are clipped by the line) */
  trai: React.ReactNode;
  phai: React.ReactNode;
  a: Pair;
  b: Pair;
  ratio?: number;
  /** vertical line (default) or horizontal */
  doc?: boolean;
  /** frame the line is drawn in; the panels follow. Omit for a split that is already there. */
  at?: number;
  w?: number;
  h?: number;
};

/** Ratio at f from keyframes [frame, ratio] with an ease-out between them (a push of the line). */
export const ratioAt = (f: number, keys: [number, number][]): number => {
  if (f <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [f0, v0] = keys[i];
    const [f1, v1] = keys[i + 1];
    if (f <= f1) return lerp(v0, v1, easeOut3((f - f0) / Math.max(1, f1 - f0)));
  }
  return keys[keys.length - 1][1];
};

export const ChiaDoi: React.FC<ChiaDoiProps> = ({ f, trai, phai, a, b, ratio = 0.5, doc = true, at, w = 1920, h = 1080 }) => {
  const draw = at === undefined ? 1 : clamp01(enter(f, at, 10));
  const panels = at === undefined ? 1 : clamp01(enter(f, at + 4, 10));
  const span = doc ? w : h;
  const pos = span * ratio;
  const lw = 10;
  const clipL = doc ? `inset(0 ${w - pos}px 0 0)` : `inset(0 0 ${h - pos}px 0)`;
  const clipR = doc ? `inset(0 0 0 ${pos}px)` : `inset(${pos}px 0 0 0)`;
  const shiftL = doc ? { transform: `translateX(${(1 - panels) * -60}px)` } : { transform: `translateY(${(1 - panels) * -60}px)` };
  const shiftR = doc ? { transform: `translateX(${(1 - panels) * 60}px)` } : { transform: `translateY(${(1 - panels) * 60}px)` };
  const full = doc ? { top: 0, bottom: 0, left: pos - lw / 2, width: lw } : { left: 0, right: 0, top: pos - lw / 2, height: lw };
  const GL = 70;
  const half = (p: Pair, first: boolean): React.CSSProperties => {
    const start = first ? pos - lw / 2 - GL : pos + lw / 2;
    const dir = doc ? (first ? 90 : 270) : first ? 180 : 0;
    const rect = doc ? { top: 0, bottom: 0, left: start, width: GL } : { left: 0, right: 0, top: start, height: GL };
    return { position: 'absolute', ...rect, background: `linear-gradient(${dir}deg, transparent, ${rgba(p.main, 0.28)})`, opacity: panels };
  };
  return (
    <div style={{ position: 'absolute', inset: 0, width: w, height: h, overflow: 'hidden' }}>
      <div style={{ position: 'absolute', inset: 0, clipPath: clipL, opacity: panels, ...shiftL }}>{trai}</div>
      <div style={{ position: 'absolute', inset: 0, clipPath: clipR, opacity: panels, ...shiftR }}>{phai}</div>
      <div style={{ position: 'absolute', ...full, clipPath: doc ? `inset(0 0 ${(1 - draw) * 100}% 0)` : `inset(0 ${(1 - draw) * 100}% 0 0)` }}>
        <div style={{ position: 'absolute', inset: 0, background: doc ? `linear-gradient(90deg, ${a.main} 50%, ${b.main} 50%)` : `linear-gradient(180deg, ${a.main} 50%, ${b.main} 50%)`, boxShadow: `0 0 26px ${rgba(a.main, 0.45)}, 0 0 26px ${rgba(b.main, 0.45)}` }} />
        <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(${doc ? 180 : 90}deg, ${rgba(UI.ink, 0.22)}, transparent 40%, transparent 60%, ${rgba(UI.ink, 0.12)})` }} />
      </div>
      <div style={half(a, true)} />
      <div style={half(b, false)} />
    </div>
  );
};
