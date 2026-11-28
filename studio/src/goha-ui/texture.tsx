import React from 'react';
import { Letters } from './glass';
import { rnd } from './motion';
import { glow, rgba, UI, type Pair } from './theme';

// Textures for the screens inside the Blender scenes: dark glowing graphics at 1280 x 720, each one a LOOP of `TEX_LOOP[kind]`
// frames at 30 fps (the last frame flows into the first), so Blender plays the image sequence on repeat as an emissive
// texture. All motion uses whole numbers of cycles per loop, which is what makes the loop seamless.

export type TexKind = 'cot' | 'radar' | 'song' | 'danh-sach' | 'dong-ho';
export const TEX_KINDS: TexKind[] = ['cot', 'radar', 'song', 'danh-sach', 'dong-ho'];
export const TEX_LOOP: Record<TexKind, number> = { cot: 60, radar: 90, song: 60, 'danh-sach': 120, 'dong-ho': 60 };
export const TEX_W = 1280;
export const TEX_H = 720;

/** screen shapes: 16:9 is the original; doc (9:19.5 phone), vuong (1:1), dai (8:1 strip) reuse the same five graphics re-laid-out */
export type TexShape = 'ngang' | 'doc' | 'vuong' | 'dai';
export const TEX_SHAPES: Record<TexShape, { w: number; h: number; suffix: string }> = {
  ngang: { w: 1280, h: 720, suffix: '' },
  doc: { w: 540, h: 1170, suffix: '-doc' },
  vuong: { w: 720, h: 720, suffix: '-vuong' },
  dai: { w: 1600, h: 200, suffix: '-dai' },
};

/** geometry of one screen: size, a chrome scale k, and the content box (clear of the title and the frame) */
type Geo = { w: number; h: number; k: number; strip: boolean; x0: number; y0: number; x1: number; y1: number; cx: number; cy: number };
const geo = (w: number, h: number): Geo => {
  const strip = w / h > 4;
  const k = Math.max(0.55, Math.min(1, Math.min(w, h) / 720));
  const x0 = strip ? 330 : 40 * k + 14;
  const y0 = strip ? 26 : 96 * k;
  const x1 = w - (strip ? 50 : 40 * k + 14);
  const y1 = h - (strip ? 26 : 40 * k);
  return { w, h, k, strip, x0, y0, x1, y1, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 };
};

const TAU = Math.PI * 2;

/** the common screen: night glass, glow vignette, a frame line, faint scanlines; `title` is the small label top-left */
const Screen: React.FC<{ pair: Pair; title: string; f: number; loop: number; g: Geo; children: React.ReactNode }> = ({ pair, title, f, loop, g, children }) => (
  <div style={{ position: 'absolute', inset: 0, width: g.w, height: g.h, overflow: 'hidden', background: `radial-gradient(ellipse at 50% 40%, ${rgba(pair.deep, 1)} 0%, #07050E 78%)` }}>
    <div style={{ position: 'absolute', inset: 0, backgroundImage: `linear-gradient(${rgba(pair.main, 0.06)} 1px, transparent 1px), linear-gradient(90deg, ${rgba(pair.main, 0.06)} 1px, transparent 1px)`, backgroundSize: `${64 * g.k}px ${64 * g.k}px` }} />
    {children}
    <div style={{ position: 'absolute', left: g.strip ? 50 : 40 * g.k, top: g.strip ? g.h / 2 - 24 : 30 * g.k }}>
      <Letters size={g.strip ? 40 : 30 * g.k} spacing={6} color={pair.main} halo={pair.main}>
        {title}
      </Letters>
    </div>
    <div style={{ position: 'absolute', inset: 14, borderRadius: g.strip ? 20 : 26, border: `3px solid ${rgba(pair.main, 0.55)}`, boxShadow: `inset 0 0 50px ${rgba(pair.main, 0.18)}` }} />
    <div style={{ position: 'absolute', inset: 0, backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.16) 0 2px, transparent 2px 5px)' }} />
    <div style={{ position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 50%, transparent 58%, rgba(0,0,0,0.55) 100%)`, opacity: 1 - 0.03 * Math.sin((f / loop) * TAU * 2) }} />
  </div>
);

export type TexProps = { f: number; pair: Pair; nhan: string; danh?: string[]; w?: number; h?: number };

const Cot: React.FC<TexProps> = ({ f, pair, nhan, w = TEX_W, h = TEX_H }) => {
  const g = geo(w, h);
  const L = TEX_LOOP.cot;
  const n = g.strip ? 22 : w < 600 ? 7 : 10;
  const gap = (g.x1 - g.x0) / n;
  const bw = gap * 0.72;
  const hot = Math.round(n * 0.65);
  const maxH = g.y1 - g.y0 - 8;
  return (
    <Screen pair={pair} title={nhan} f={f} loop={L} g={g}>
      {Array.from({ length: n }, (_, i) => {
        // each bar: a sum of two sines with whole cycles per loop
        const v = 0.55 + 0.25 * Math.sin((f / L) * TAU * (1 + (i % 2)) + i * 1.7) + 0.12 * Math.sin((f / L) * TAU * 2 + i * 0.9);
        const hgt = Math.max(0.12, Math.min(0.95, v)) * maxH;
        const isHot = i === hot;
        const c = isHot ? pair.soft : pair.main;
        return (
          <div key={i} style={{ position: 'absolute', left: g.x0 + i * gap + (gap - bw) / 2, bottom: h - g.y1 + 8, width: bw, height: hgt, borderRadius: '10px 10px 3px 3px', background: `linear-gradient(180deg, ${c}, ${rgba(c, 0.45)})`, boxShadow: glow(c, isHot ? 0.75 : 0.5, isHot ? 34 : 22) }}>
            <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 8, borderRadius: 6, background: UI.ink, opacity: 0.8 }} />
          </div>
        );
      })}
      <div style={{ position: 'absolute', left: g.x0 - 10, right: w - g.x1 - 10, bottom: h - g.y1, height: 4, borderRadius: 4, background: rgba(UI.ink, 0.5) }} />
    </Screen>
  );
};

const Radar: React.FC<TexProps> = ({ f, pair, nhan, w = TEX_W, h = TEX_H }) => {
  const g = geo(w, h);
  const L = TEX_LOOP.radar;
  const ang = (f / L) * 360; // degrees, clockwise from 12 o'clock
  if (g.strip) {
    // 8:1 strip: a flat scope, the sweep line runs left to right once per loop and the blips glow as it passes
    const bw = g.x1 - g.x0;
    const bh = g.y1 - g.y0;
    const sx = g.x0 + (f / L) * bw;
    const blips = Array.from({ length: 12 }, (_, i) => ({ u: rnd(4, i), v: 0.15 + rnd(5, i) * 0.7 }));
    return (
      <Screen pair={pair} title={nhan} f={f} loop={L} g={g}>
        <div style={{ position: 'absolute', left: g.x0, top: g.y0, width: bw, height: bh, border: `3px solid ${rgba(pair.main, 0.55)}`, borderRadius: 10 }} />
        <div style={{ position: 'absolute', left: Math.max(g.x0, sx - 220), top: g.y0, width: Math.min(220, sx - g.x0), height: bh, background: `linear-gradient(90deg, transparent, ${rgba(pair.main, 0.5)})` }} />
        <svg width={w} height={h} style={{ position: 'absolute', inset: 0 }}>
          {[0.25, 0.5, 0.75].map((k) => (
            <line key={k} x1={g.x0 + bw * k} y1={g.y0} x2={g.x0 + bw * k} y2={g.y1} stroke={rgba(pair.main, 0.35)} strokeWidth={2} />
          ))}
          <line x1={g.x0} y1={g.cy} x2={g.x1} y2={g.cy} stroke={rgba(pair.main, 0.4)} strokeWidth={2} />
          <line x1={sx} y1={g.y0} x2={sx} y2={g.y1} stroke={pair.soft} strokeWidth={5} strokeLinecap="round" style={{ filter: `drop-shadow(0 0 10px ${rgba(pair.main, 0.9)})` }} />
          {blips.map((b, i) => {
            const bx = g.x0 + b.u * bw;
            const since = ((((sx - bx) / bw) % 1) + 1) % 1;
            const kk = Math.max(0, 1 - since / 0.8);
            return <circle key={i} cx={bx} cy={g.y0 + b.v * bh} r={7 + 6 * kk} fill={pair.soft} opacity={0.15 + 0.85 * kk} style={{ filter: `drop-shadow(0 0 ${8 + 10 * kk}px ${rgba(pair.main, 0.9)})` }} />;
          })}
        </svg>
      </Screen>
    );
  }
  const R = (Math.min(g.x1 - g.x0, g.y1 - g.y0) / 2) * 0.96;
  const { cx, cy } = g;
  const blips = Array.from({ length: 7 }, (_, i) => ({ a: rnd(4, i) * 360, r: 0.25 + rnd(5, i) * 0.7 }));
  return (
    <Screen pair={pair} title={nhan} f={f} loop={L} g={g}>
      <div style={{ position: 'absolute', left: cx - R, top: cy - R, width: 2 * R, height: 2 * R, borderRadius: R, background: `conic-gradient(from ${ang - 100}deg, transparent 0deg, ${rgba(pair.main, 0.55)} 100deg, transparent 100.5deg)`, opacity: 0.75 }} />
      <svg width={w} height={h} style={{ position: 'absolute', inset: 0 }}>
        {[0.25, 0.5, 0.75, 1].map((k) => (
          <circle key={k} cx={cx} cy={cy} r={R * k} fill="none" stroke={rgba(pair.main, 0.55)} strokeWidth={k === 1 ? 4 : 2} />
        ))}
        <line x1={cx - R} y1={cy} x2={cx + R} y2={cy} stroke={rgba(pair.main, 0.4)} strokeWidth={2} />
        <line x1={cx} y1={cy - R} x2={cx} y2={cy + R} stroke={rgba(pair.main, 0.4)} strokeWidth={2} />
        <line x1={cx} y1={cy} x2={cx + Math.sin((ang * Math.PI) / 180) * R} y2={cy - Math.cos((ang * Math.PI) / 180) * R} stroke={pair.soft} strokeWidth={5} strokeLinecap="round" style={{ filter: `drop-shadow(0 0 10px ${rgba(pair.main, 0.9)})` }} />
        {blips.map((b, i) => {
          // a blip lights when the sweep passes it, then fades over the rest of the turn
          const since = (((ang - b.a) % 360) + 360) % 360;
          const k = Math.max(0, 1 - since / 300);
          const x = cx + Math.sin((b.a * Math.PI) / 180) * R * b.r;
          const y = cy - Math.cos((b.a * Math.PI) / 180) * R * b.r;
          return <circle key={i} cx={x} cy={y} r={9 + 7 * k} fill={pair.soft} opacity={0.15 + 0.85 * k} style={{ filter: `drop-shadow(0 0 ${8 + 12 * k}px ${rgba(pair.main, 0.9)})` }} />;
        })}
      </svg>
    </Screen>
  );
};

const Song: React.FC<TexProps> = ({ f, pair, nhan, w = TEX_W, h = TEX_H }) => {
  const g = geo(w, h);
  const L = TEX_LOOP.song;
  const bw = g.strip ? 10 : 12;
  const pitch = bw + (g.strip ? 8 : 10);
  const n = Math.floor((g.x1 - g.x0) / pitch);
  const x0 = g.x0 + (g.x1 - g.x0 - n * pitch) / 2;
  const half = (g.y1 - g.y0) / 2;
  const amp = half * (g.strip ? 0.55 : 0.5);
  const barMax = half * (g.strip ? 0.95 : 0.8);
  const line: string[] = [];
  for (let x = g.x0; x <= g.x1; x += 6) {
    const u = (x - g.x0) / (g.x1 - g.x0);
    const y = g.cy + Math.sin(u * TAU * 3 - (f / L) * TAU * 2) * amp * Math.sin(u * Math.PI) + Math.sin(u * TAU * 7 + (f / L) * TAU * 3) * amp * 0.3 * Math.sin(u * Math.PI);
    line.push(`${x},${y.toFixed(1)}`);
  }
  return (
    <Screen pair={pair} title={nhan} f={f} loop={L} g={g}>
      {Array.from({ length: n }, (_, i) => {
        const u = i / (n - 1);
        const env = Math.sin(u * Math.PI) ** 0.8;
        const v = 0.5 + 0.5 * Math.sin((f / L) * TAU * (1 + (i % 3)) + i * 0.8);
        const hgt = Math.min(barMax * 2, 12 + env * (barMax * 0.2 + barMax * 0.8 * v * (0.5 + 0.5 * Math.sin(u * TAU * 2 + (f / L) * TAU)) ** 2));
        return <div key={i} style={{ position: 'absolute', left: x0 + i * pitch, top: g.y1 - hgt, width: bw, height: hgt, borderRadius: 6, background: pair.main, opacity: 0.35 + 0.5 * env, boxShadow: glow(pair.main, 0.45, 14) }} />;
      })}
      <svg width={w} height={h} style={{ position: 'absolute', inset: 0 }}>
        <polyline points={line.join(' ')} fill="none" stroke={pair.soft} strokeWidth={g.strip ? 5 : 6} strokeLinejoin="round" strokeLinecap="round" style={{ filter: `drop-shadow(0 0 12px ${rgba(pair.main, 0.9)})` }} />
      </svg>
    </Screen>
  );
};

const DanhSach: React.FC<TexProps> = ({ f, pair, nhan, danh = [], w = TEX_W, h = TEX_H }) => {
  const g = geo(w, h);
  const L = TEX_LOOP['danh-sach'];
  const items = danh.length ? danh : ['—'];
  const box = (done: boolean, sz: number) => <div style={{ width: sz, height: sz, borderRadius: sz * 0.3, border: `4px solid ${pair.main}`, background: done ? pair.main : 'transparent', boxShadow: glow(pair.main, 0.5, 16), flex: 'none' }} />;
  if (g.strip) {
    // 8:1 strip: a ticker, items run right to left, one full pass through the list per loop
    const colW = 560;
    const period = items.length * colW;
    const off = (f / L) * period;
    const cols = Math.ceil((g.x1 - g.x0) / colW) + 2;
    const first = Math.floor(off / colW);
    return (
      <Screen pair={pair} title={nhan} f={f} loop={L} g={g}>
        <div style={{ position: 'absolute', left: g.x0, right: w - g.x1, top: g.y0, bottom: h - g.y1, overflow: 'hidden', maskImage: 'linear-gradient(90deg, transparent 0, #000 8%, #000 92%, transparent 100%)', WebkitMaskImage: 'linear-gradient(90deg, transparent 0, #000 8%, #000 92%, transparent 100%)' }}>
          {Array.from({ length: cols }, (_, k) => {
            const idx = first + k;
            const text = items[((idx % items.length) + items.length) % items.length];
            const done = idx % 3 === 1;
            return (
              <div key={idx} style={{ position: 'absolute', top: 0, bottom: 0, left: idx * colW - off, width: colW, display: 'flex', alignItems: 'center', gap: 20 }}>
                {box(done, 34)}
                <Letters size={42} weight={700} color={done ? rgba(UI.ink, 0.55) : UI.ink} halo={pair.main} style={{ whiteSpace: 'nowrap' }}>
                  {text}
                </Letters>
              </div>
            );
          })}
        </div>
      </Screen>
    );
  }
  const rowH = w < 600 ? 104 : 96;
  const period = items.length * rowH;
  const off = (f / L) * period; // one full pass through the list per loop: seamless
  const rows = Math.ceil((g.y1 - g.y0) / rowH) + 2;
  const first = Math.floor(off / rowH);
  const tsize = w < 600 ? 34 : w < 800 ? 44 : 50;
  return (
    <Screen pair={pair} title={nhan} f={f} loop={L} g={g}>
      <div style={{ position: 'absolute', left: g.x0 + 30, right: w - g.x1 + 20, top: g.y0 + 4, bottom: h - g.y1, overflow: 'hidden', maskImage: 'linear-gradient(180deg, transparent 0, #000 12%, #000 88%, transparent 100%)', WebkitMaskImage: 'linear-gradient(180deg, transparent 0, #000 12%, #000 88%, transparent 100%)' }}>
        {Array.from({ length: rows }, (_, k) => {
          const idx = first + k;
          const y = idx * rowH - off;
          const text = items[((idx % items.length) + items.length) % items.length];
          const done = idx % 3 === 1;
          return (
            <div key={idx} style={{ position: 'absolute', left: 0, right: 0, top: y, height: rowH, display: 'flex', alignItems: 'center', gap: 24 }}>
              {box(done, 40)}
              <Letters size={tsize} weight={700} color={done ? rgba(UI.ink, 0.55) : UI.ink} halo={pair.main} style={{ whiteSpace: 'nowrap' }}>
                {text}
              </Letters>
            </div>
          );
        })}
      </div>
    </Screen>
  );
};

const DongHo: React.FC<TexProps> = ({ f, pair, nhan, w = TEX_W, h = TEX_H }) => {
  const g = geo(w, h);
  const L = TEX_LOOP['dong-ho'];
  const { cx, cy } = g;
  const R = (Math.min(g.x1 - g.x0, g.y1 - g.y0) / 2) * 0.97;
  const sc = R / 270;
  const m = Math.max(0.6, sc);
  const hand = (deg: number, len: number, wd: number, c: string) => <line x1={cx} y1={cy} x2={cx + Math.sin((deg * Math.PI) / 180) * len} y2={cy - Math.cos((deg * Math.PI) / 180) * len} stroke={c} strokeWidth={wd * m} strokeLinecap="round" style={{ filter: `drop-shadow(0 0 10px ${rgba(pair.main, 0.8)})` }} />;
  return (
    <Screen pair={pair} title={nhan} f={f} loop={L} g={g}>
      <svg width={w} height={h} style={{ position: 'absolute', inset: 0 }}>
        {g.strip &&
          [-1, 1].map((sg) => (
            <g key={sg}>
              {Array.from({ length: 14 }, (_, i) => {
                const x = cx + sg * (R + 60 + i * 38);
                const lit = ((f / L) * 14 + (sg < 0 ? 14 - i : i)) % 14 < 3;
                return x > g.x0 - 100 && x < g.x1 + 100 ? <line key={i} x1={x} y1={cy - 30} x2={x} y2={cy + 30} stroke={lit ? pair.soft : rgba(pair.main, 0.35)} strokeWidth={5} strokeLinecap="round" /> : null;
              })}
            </g>
          ))}
        <circle cx={cx} cy={cy} r={R} fill={rgba(pair.deep, 0.55)} stroke={pair.main} strokeWidth={8 * m} style={{ filter: `drop-shadow(0 0 18px ${rgba(pair.main, 0.7)})` }} />
        {Array.from({ length: 60 }, (_, i) => {
          const a = (i * 6 * Math.PI) / 180;
          const major = i % 5 === 0;
          const r0 = R - (major ? 36 : 20) * sc;
          return <line key={i} x1={cx + Math.sin(a) * r0} y1={cy - Math.cos(a) * r0} x2={cx + Math.sin(a) * (R - 8 * sc)} y2={cy - Math.cos(a) * (R - 8 * sc)} stroke={major ? UI.ink : rgba(UI.ink, 0.5)} strokeWidth={(major ? 6 : 3) * m} strokeLinecap="round" />;
        })}
        {hand(305, R * 0.5, 14, UI.ink)}
        {hand(60, R * 0.74, 9, UI.ink)}
        {/* the second hand makes one turn per loop (2 s): stretch the sequence in Blender for a slower clock */}
        {hand((f / L) * 360, R * 0.86, 5, UI.red)}
        <circle cx={cx} cy={cy} r={14 * m} fill={pair.main} />
      </svg>
    </Screen>
  );
};

/** One texture frame. `f` is the frame inside the loop; `pair` tints it; `nhan` is the little title; `danh` feeds the list. */
export const Texture: React.FC<TexProps & { kind: TexKind }> = ({ kind, ...p }) => {
  switch (kind) {
    case 'cot':
      return <Cot {...p} />;
    case 'radar':
      return <Radar {...p} />;
    case 'song':
      return <Song {...p} />;
    case 'danh-sach':
      return <DanhSach {...p} />;
    case 'dong-ho':
      return <DongHo {...p} />;
  }
};
