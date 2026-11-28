import React from 'react';
import { Glass, Letters, Place, type Anchor } from './glass';
import { clamp01, easeInOut3, enter, fadeIn, leave, lerp, swing } from './motion';
import { glow, rgba, UI, type Pair } from './theme';

// Needle gauge for a funny scale ("fine / ouch / migraine"): a half dial with colour bands, a needle that swings from rest
// to its value and rings out like a real needle (a damped oscillation), and the percentage chip beside it.

export type DongHoKimProps = {
  f: number;
  at: number;
  until?: number;
  tieuDe: string;
  /** labels of the bands, low to high; 3 to 5 */
  doan: string[];
  /** needle target 0..1 */
  value: number;
  /** frames the needle takes to reach the value (before it rings out) */
  run?: number;
  /** text of the percentage chip; omit for none */
  nhan?: string;
  pair: Pair;
  x?: number;
  y?: number;
  anchor?: Anchor;
  /** width in px */
  w?: number;
};

const RAMP = ['#4CB36B', '#B5C94A', '#F3C95A', '#F29B4E', '#E5483F'];
const R = 250;

const bandColors = (n: number): string[] => (n >= 5 ? RAMP : n === 4 ? [RAMP[0], RAMP[2], RAMP[3], RAMP[4]] : n === 3 ? [RAMP[0], RAMP[2], RAMP[4]] : n === 2 ? [RAMP[0], RAMP[4]] : [RAMP[2]]);

const arc = (r0: number, r1: number, a0: number, a1: number): string => {
  const p = (r: number, a: number) => `${(Math.cos(a) * r).toFixed(2)} ${(-Math.sin(a) * r).toFixed(2)}`;
  return `M ${p(r0, a0)} L ${p(r1, a0)} A ${r1} ${r1} 0 0 0 ${p(r1, a1)} L ${p(r0, a1)} A ${r0} ${r0} 0 0 1 ${p(r0, a0)} Z`;
};

/** Needle angle (radians; PI = far left, 0 = far right) at frame f: sweeps to the value, then rings out. */
export const needleAt = (f: number, at: number, run: number, value: number): number => {
  const t = f - (at + 6);
  const sweep = easeInOut3(t / Math.max(1, run));
  const target = Math.PI * (1 - clamp01(value));
  const rest = Math.PI * 0.985;
  const ring = swing(t - run, 0.16 * (1 - clamp01(value) * 0.2), 0.7, 0.13);
  return lerp(rest, target, sweep) + (t > run ? ring : 0);
};

export const DongHoKim: React.FC<DongHoKimProps> = ({ f, at, until, tieuDe, doan, value, run = 24, nhan, pair, x = 960, y = 560, anchor = 'c', w = 700 }) => {
  const e = enter(f, at, 11);
  const o = fadeIn(f, at, 4) * leave(f, until, 6);
  const n = doan.length;
  const cols = bandColors(n);
  const gap = 0.018;
  const ang = needleAt(f, at, run, value);
  const landed = clamp01((f - (at + 6 + run)) / 10);
  const k = w / (2 * R + 70);
  return (
    <Place x={x} y={y} anchor={anchor} scale={k * (0.82 + 0.18 * e)} opacity={o}>
      <Glass pair={pair} radius={34} style={{ width: 2 * R + 70, padding: '28px 35px 26px', boxSizing: 'border-box' }}>
        <svg width={2 * R} height={R + 40} viewBox={`${-R} ${-R - 12} ${2 * R} ${R + 40}`} style={{ display: 'block', overflow: 'visible' }}>
          {doan.map((d, i) => {
            const a0 = Math.PI * (1 - i / n) - (i === 0 ? 0 : gap);
            const a1 = Math.PI * (1 - (i + 1) / n) + (i === n - 1 ? 0 : gap);
            const mid = (a0 + a1) / 2;
            const rot = 90 - (mid * 180) / Math.PI;
            return (
              <g key={i}>
                <path d={arc(R * 0.5, R, a1, a0)} fill={cols[i]} opacity={0.94} style={{ filter: `drop-shadow(0 0 10px ${rgba(cols[i], 0.45)})` }} />
                <g transform={`translate(${Math.cos(mid) * R * 0.76} ${-Math.sin(mid) * R * 0.76}) rotate(${rot})`}>
                  <text textAnchor="middle" dominantBaseline="central" fontFamily={UI.font} fontWeight={800} fontSize={30} letterSpacing={2} fill="rgba(20,10,14,0.85)">
                    {d}
                  </text>
                </g>
              </g>
            );
          })}
          {Array.from({ length: 21 }, (_, i) => {
            const a = Math.PI * (1 - i / 20);
            const major = i % 5 === 0;
            return <line key={i} x1={Math.cos(a) * (R + 6)} y1={-Math.sin(a) * (R + 6)} x2={Math.cos(a) * (R + (major ? 22 : 14))} y2={-Math.sin(a) * (R + (major ? 22 : 14))} stroke={rgba(UI.ink, major ? 0.8 : 0.4)} strokeWidth={major ? 4 : 2} strokeLinecap="round" />;
          })}
          <g transform={`rotate(${(-ang * 180) / Math.PI})`}>
            <path d={`M 0 -9 L ${R * 0.9} 0 L 0 9 Z`} fill={UI.ink} style={{ filter: `drop-shadow(0 0 8px ${rgba(UI.ink, 0.7)})` }} />
            <path d={`M ${R * 0.7} -4 L ${R * 0.9} 0 L ${R * 0.7} 4 Z`} fill={UI.red} />
          </g>
          <circle cx={0} cy={0} r={26} fill="#161022" stroke={pair.main} strokeWidth={5} style={{ filter: `drop-shadow(0 0 10px ${rgba(pair.main, 0.6)})` }} />
          <circle cx={0} cy={0} r={8} fill={pair.main} />
        </svg>
        <div style={{ textAlign: 'center', marginTop: 4 }}>
          <Letters size={46} spacing={5} color={UI.ink} halo={pair.main}>
            {tieuDe}
          </Letters>
        </div>
        {nhan && (
          <div style={{ position: 'absolute', right: 26, top: -30, transform: `scale(${0.7 + 0.3 * Math.min(1.06, landed * 1.2)})`, opacity: landed }}>
            <div style={{ borderRadius: 40, padding: '6px 28px', background: UI.night, border: `3px solid ${pair.main}`, boxShadow: glow(pair.main, 0.6, 22) }}>
              <Letters size={52} color={pair.soft} halo={pair.main}>
                {nhan}
              </Letters>
            </div>
          </div>
        )}
      </Glass>
    </Place>
  );
};
