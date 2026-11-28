import React from 'react';
import { clamp01, easeIn3, leave, rnd, swing } from './motion';
import { UI } from './theme';

// Red slanted stamp, struck onto a shot: the slam lands in 5 frames (the cue for the thud SFX is `at + SLAM`), the ink has
// a speckled worn look from a seeded SVG noise filter (same pixels every render), and a tiny shake follows the impact.

/** frames from `at` to the impact: put the "thud" sound on `at + STAMP_SLAM` */
export const STAMP_SLAM = 5;

export type DauDongProps = {
  f: number;
  at: number;
  until?: number;
  text: string;
  x?: number;
  y?: number;
  /** degrees; the stamp is always slanted, negative = counter-clockwise */
  tilt?: number;
  size?: number;
  color?: string;
  /** seed of the worn-ink noise */
  seed?: number;
};

/** the camera-shake offset a stamp's impact asks of the layer below (px), for the caller to apply */
export const stampShake = (f: number, at: number, amp = 9): { x: number; y: number } => {
  const t = f - (at + STAMP_SLAM);
  return t < 0 || t > 10 ? { x: 0, y: 0 } : { x: swing(t, amp, 1.9, 0.35), y: swing(t, amp * 0.7, 2.3, 0.35) };
};

export const DauDong: React.FC<DauDongProps> = ({ f, at, until, text, x = 960, y = 540, tilt = -8, size = 150, color = UI.red, seed = 3 }) => {
  const t = f - at;
  if (t < 0) return null;
  const fall = clamp01(t / STAMP_SLAM);
  // before the hit: big and transparent, accelerating down onto the page; after: a small bounce of scale
  const scale = t < STAMP_SLAM ? 1 + 1.3 * (1 - easeIn3(fall)) : 1 + swing(t - STAMP_SLAM, 0.05, 1.3, 0.3);
  const o = clamp01(t / 3) * leave(f, until, 6) * (0.9 + 0.1 * clamp01((t - STAMP_SLAM) / 4));
  const id = `dd-${seed}-${text.length}`;
  const pad = size * 0.22;
  const bw = Math.max(6, size * 0.06);
  return (
    <div style={{ position: 'absolute', left: x, top: y, opacity: o, transform: `translate(-50%, -50%) rotate(${tilt}deg) scale(${scale})` }}>
      <svg width={0} height={0} style={{ position: 'absolute' }}>
        <filter id={id} x="-5%" y="-5%" width="110%" height="110%">
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} result="n" />
          <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  14 0 0 0 -9.4" result="holes" />
          <feComposite in="SourceGraphic" in2="holes" operator="out" />
        </filter>
      </svg>
      <div style={{ filter: `url(#${id})` }}>
        <div style={{ border: `${bw}px solid ${color}`, borderRadius: size * 0.1, padding: `${pad * 0.35}px ${pad}px`, boxShadow: `inset 0 0 0 ${bw * 0.45}px rgba(0,0,0,0), 0 0 0 ${bw * 0.5}px ${color}33` }}>
          <div style={{ border: `${bw * 0.4}px solid ${color}`, borderRadius: size * 0.05, padding: `${pad * 0.12}px ${pad * 0.5}px` }}>
            <span style={{ fontFamily: UI.font, fontWeight: 800, fontSize: size, letterSpacing: size * 0.04, color, lineHeight: 1.1, whiteSpace: 'nowrap', display: 'block' }}>{text}</span>
          </div>
        </div>
      </div>
      {/* a few flecks of ink around the strike, seeded */}
      {Array.from({ length: 7 }, (_, i) => {
        const a = rnd(seed, i) * Math.PI * 2;
        const d = size * (1.15 + rnd(seed + 1, i) * 0.9);
        const k = clamp01((t - STAMP_SLAM) / 5);
        return <span key={i} style={{ position: 'absolute', left: '50%', top: '50%', width: 6 + rnd(seed + 2, i) * 8, height: 6 + rnd(seed + 2, i) * 8, borderRadius: 8, background: color, opacity: k > 0 && k < 1 ? 0.7 * (1 - k) : 0, transform: `translate(${Math.cos(a) * d * k * 0.55}px, ${Math.sin(a) * d * k * 0.3}px)` }} />;
      })}
    </div>
  );
};
