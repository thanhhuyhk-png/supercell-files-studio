import React from 'react';
import { Letters } from './glass';
import { clamp01, easeInOut3, easeIn3, enter, fadeIn, leave, stag } from './motion';
import { rgba, UI, type Pair } from './theme';

// Chapter card: a night dial. The chapter number sits inside a ring of 60 ticks and a hand sweeps one turn while the card is
// up, lighting each tick it passes; the title is stacked word by word on the right, left-aligned. No heartbeat line and no
// side labels. The dial is the card's own metaphor (the chapter is a stretch of the night), not a trace across the frame.

export type TheChuongProps = {
  f: number;
  at: number;
  until: number;
  so: string;
  ten: string;
  phu?: string;
  pair: Pair;
  /** paint the night background (full-frame card); false overlays the card on a shot */
  nen?: boolean;
};

const R_IN = 232;
const R_OUT = 270;
const CX = 560;
const CY = 540;

export const TheChuong: React.FC<TheChuongProps> = ({ f, at, until, so, ten, phu, pair, nen = true }) => {
  const len = until - at;
  const o = fadeIn(f, at, 4) * leave(f, until, 6);
  const turn = easeInOut3((f - (at + 6)) / Math.max(1, len * 0.78)); // 0..1 of one revolution
  const handDeg = turn * 360;
  const e = (i: number) => enter(f, at + 2 + stag(i, 3), 10);
  const out = easeIn3((f - (until - 6)) / 6);
  const words = ten.split(' ');

  return (
    <div style={{ position: 'absolute', inset: 0, opacity: o, transform: `translateX(${-out * 40}px)` }}>
      {nen && <div style={{ position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 30% 50%, ${rgba(pair.deep, 0.95)} 0%, ${UI.night} 66%)` }} />}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0 }}>
        {Array.from({ length: 60 }, (_, i) => {
          const a = (i * 6 * Math.PI) / 180;
          const major = i % 5 === 0;
          const born = clamp01(enter(f, at + 1 + (i % 12) * 0.5, 8)); // ticks grow in around the ring
          const since = (turn * 60 - i + 60) % 60; // ticks behind the hand stay warm, then cool
          const lit = turn > 0 && turn < 1 ? clamp01(1 - since / 14) : turn >= 1 ? 0.5 : 0;
          const r0 = R_OUT - (major ? 40 : 24) * born;
          const col = lit > 0.05 ? pair.main : UI.ink;
          return <line key={i} x1={CX + Math.sin(a) * r0} y1={CY - Math.cos(a) * r0} x2={CX + Math.sin(a) * R_OUT} y2={CY - Math.cos(a) * R_OUT} stroke={col} strokeOpacity={lit > 0.05 ? 0.4 + 0.6 * lit : major ? 0.55 : 0.28} strokeWidth={major ? 6 : 3} strokeLinecap="round" style={{ filter: lit > 0.5 ? `drop-shadow(0 0 8px ${rgba(pair.main, 0.9)})` : undefined }} />;
        })}
        <circle cx={CX} cy={CY} r={R_IN - 14} fill={rgba(pair.deep, 0.5)} stroke={rgba(pair.main, 0.55)} strokeWidth={3} />
        <g transform={`rotate(${handDeg} ${CX} ${CY})`}>
          <line x1={CX} y1={CY + 26} x2={CX} y2={CY - (R_IN - 6)} stroke={UI.ink} strokeWidth={6} strokeLinecap="round" style={{ filter: `drop-shadow(0 0 10px ${rgba(pair.main, 0.9)})` }} />
          <circle cx={CX} cy={CY - (R_IN - 6)} r={9} fill={pair.main} />
        </g>
        <rect x={CX + R_OUT + 70} y={CY - 190 * clamp01(e(1))} width={6} height={380 * clamp01(e(1))} rx={3} fill={pair.main} style={{ filter: `drop-shadow(0 0 12px ${rgba(pair.main, 0.8)})` }} />
      </svg>
      <div style={{ position: 'absolute', left: CX - 120, top: CY - 80, width: 240, textAlign: 'center', transform: `scale(${0.7 + 0.3 * e(0)})`, opacity: clamp01(e(0) * 1.4) }}>
        <Letters size={140} color={UI.ink} halo={pair.main}>
          {so}
        </Letters>
      </div>
      <div style={{ position: 'absolute', left: CX + R_OUT + 120, top: CY - 40 - words.length * 66 }}>
        {words.map((w, i) => (
          <div key={i} style={{ transform: `translateX(${(1 - Math.min(1, e(i + 1))) * 60}px)`, opacity: clamp01(e(i + 1) * 1.6) }}>
            <Letters size={136} spacing={2} color={i === words.length - 1 ? pair.main : UI.ink} halo={pair.main} style={{ display: 'block' }}>
              {w}
            </Letters>
          </div>
        ))}
        {phu && (
          <div style={{ marginTop: 14, opacity: clamp01(e(words.length + 1) * 1.4), transform: `translateX(${(1 - Math.min(1, e(words.length + 1))) * 40}px)` }}>
            <Letters size={38} weight={600} spacing={4} color={rgba(UI.ink, 0.75)}>
              {phu}
            </Letters>
          </div>
        )}
      </div>
    </div>
  );
};
