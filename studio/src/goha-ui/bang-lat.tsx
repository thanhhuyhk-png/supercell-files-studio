import React from 'react';
import { Glass, Letters, Place, type Anchor } from './glass';
import { enter, fadeIn, leave, rnd } from './motion';
import { glow, rgba, UI, type Pair } from './theme';

// Split-flap board (the station departures board): every character is a flap that turns through the alphabet until it lands
// on its target. Rows can be re-written later (the board "updates"). Each flap turn lasts 3 frames; `flapCues` lists the
// frames where flaps land so a flap-click sound effect can be laid on them later.

export type LatRow = {
  /** text the row shows first, padded to the board width with spaces */
  text: string;
  /** later rewrites: the row flips from its previous text to this one at `at` */
  then?: { at: number; text: string }[];
  /** colour of the row's letters; default is warm white */
  color?: string;
};

export type BangLatProps = {
  f: number;
  at: number;
  until?: number;
  tieuDe: string;
  rows: LatRow[];
  /** characters per row; make it 1 more than the longest text (a spare column keeps the last letter off the rim) */
  cols: number;
  pair: Pair;
  x?: number;
  y?: number;
  anchor?: Anchor;
  /** px width of one flap; the board grows with cols */
  cellW?: number;
};

const SET = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,?!%*:+-/';
const TURN = 3; // frames per flap turn
const MAX_TURNS = 9;

const base = (c: string): string => c.normalize('NFD').replace(/[̀-ͯ]/g, '').replace('Đ', 'D').toUpperCase();

/** the chain of characters one flap shows on its way from `a` to `b` (always ends on b; at most MAX_TURNS turns) */
const chain = (a: string, b: string, seed: number): string[] => {
  if (a === b) return [a];
  const ia = SET.indexOf(base(a));
  const ib = SET.indexOf(base(b));
  const need = ia < 0 || ib < 0 ? 2 + Math.floor(rnd(seed, 1) * 4) : (ib - ia + SET.length) % SET.length;
  const turns = Math.max(1, Math.min(MAX_TURNS, need));
  const out = [a];
  const end = ib < 0 ? Math.floor(rnd(seed, 2) * SET.length) : ib;
  for (let k = turns - 1; k >= 1; k--) out.push(SET[(end - k + SET.length * 2) % SET.length]);
  out.push(b);
  return out;
};

type Flap = { start: number; seq: string[] };

/** the turning timeline of every flap of every row: [row][col] → list of runs (a run per rewrite) */
export const flapTimeline = (rows: LatRow[], cols: number, at: number): Flap[][][] =>
  rows.map((row, ri) => {
    const texts = [{ at, text: row.text }, ...(row.then ?? [])];
    return Array.from({ length: cols }, (_, ci) => {
      const runs: Flap[] = [];
      let prev = ' ';
      texts.forEach((t, ti) => {
        const target = (t.text.padEnd(cols, ' ')[ci] ?? ' ').toUpperCase();
        // the board settles left to right, row by row: 1 frame per column, 4 frames per row (inside the 40-120 ms stagger)
        const start = t.at + (ti === 0 ? ri * 4 : ri * 2) + ci;
        const seq = chain(ti === 0 ? ' ' : prev, target, ri * 97 + ci * 7 + ti);
        if (seq.length > 1) runs.push({ start, seq });
        prev = target;
      });
      return runs;
    });
  });

/** the character a flap shows at f, the next one and how far into the turn it is (0..1); turn = false when at rest */
const flapAt = (runs: Flap[], f: number): { cur: string; next: string; p: number; turning: boolean } => {
  let cur = ' ';
  for (const r of runs) {
    if (f < r.start) break;
    const n = Math.floor((f - r.start) / TURN);
    if (n >= r.seq.length - 1) {
      cur = r.seq[r.seq.length - 1];
      continue;
    }
    return { cur: r.seq[n], next: r.seq[n + 1], p: ((f - r.start) % TURN) / TURN, turning: true };
  }
  return { cur, next: cur, p: 0, turning: false };
};

/** Frames where flaps land, with how many land together (for the sound: one click per group, louder with the count). */
export const flapCues = (rows: LatRow[], cols: number, at: number): { frame: number; count: number }[] => {
  const hits = new Map<number, number>();
  for (const row of flapTimeline(rows, cols, at))
    for (const runs of row)
      for (const r of runs)
        for (let k = 1; k < r.seq.length; k++) {
          const fr = r.start + k * TURN;
          hits.set(fr, (hits.get(fr) ?? 0) + 1);
        }
  // merge landings within 2 frames into one cue at the first frame
  const out: { frame: number; count: number }[] = [];
  for (const fr of [...hits.keys()].sort((a, b) => a - b)) {
    const last = out[out.length - 1];
    if (last && fr - last.frame <= 2) last.count += hits.get(fr) ?? 0;
    else out.push({ frame: fr, count: hits.get(fr) ?? 0 });
  }
  return out;
};

const CELL = '#171022';

const Half: React.FC<{ ch: string; top: boolean; w: number; h: number; rot?: number; color: string; z?: number }> = ({ ch, top, w, h, rot = 0, color, z }) => (
  <div
    style={{
      position: 'absolute',
      left: 0,
      top: top ? 0 : h / 2,
      width: w,
      height: h / 2,
      overflow: 'hidden',
      transformOrigin: top ? '50% 100%' : '50% 0%',
      transform: `rotateX(${rot}deg)`,
      backfaceVisibility: 'hidden',
      zIndex: z,
      background: top ? `linear-gradient(180deg, #241A33, ${CELL})` : `linear-gradient(180deg, ${CELL}, #120C1B)`,
      borderRadius: top ? '8px 8px 0 0' : '0 0 8px 8px',
    }}
  >
    <div style={{ position: 'absolute', left: 0, top: top ? 0 : -h / 2, width: w, height: h, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <Letters size={h * 0.74} color={color} style={{ textShadow: `0 0 12px ${rgba(color, 0.35)}` }}>
        {ch}
      </Letters>
    </div>
  </div>
);

const Cell: React.FC<{ runs: Flap[]; f: number; w: number; h: number; color: string }> = ({ runs, f, w, h, color }) => {
  const s = flapAt(runs, f);
  return (
    <div style={{ position: 'relative', width: w, height: h, perspective: 500 }}>
      <Half ch={s.turning ? s.next : s.cur} top w={w} h={h} color={color} />
      <Half ch={s.cur} top={false} w={w} h={h} color={color} />
      {s.turning && s.p < 0.5 && <Half ch={s.cur} top w={w} h={h} rot={-s.p * 180} color={color} z={3} />}
      {s.turning && s.p >= 0.5 && <Half ch={s.next} top={false} w={w} h={h} rot={90 - (s.p - 0.5) * 180} color={color} z={3} />}
      <div style={{ position: 'absolute', left: 0, right: 0, top: h / 2 - 1.5, height: 3, background: 'rgba(0,0,0,0.65)', zIndex: 4 }} />
    </div>
  );
};

export const BangLat: React.FC<BangLatProps> = ({ f, at, until, tieuDe, rows, cols, pair, x = 960, y = 540, anchor = 'c', cellW = 58 }) => {
  const e = enter(f, at, 10);
  const o = fadeIn(f, at, 4) * leave(f, until, 6);
  const h = cellW * 1.4;
  const gap = 5;
  const tl = flapTimeline(rows, cols, at + 8);
  return (
    <Place x={x} y={y} anchor={anchor} scale={0.86 + 0.14 * e} opacity={o}>
      <Glass pair={pair} radius={26} style={{ padding: '22px 52px 26px 40px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 16 }}>
          <span style={{ width: 14, height: 14, borderRadius: 14, background: pair.main, boxShadow: glow(pair.main, 0.9, 14) }} />
          <Letters size={34} spacing={6} color={pair.main} halo={pair.main}>
            {tieuDe}
          </Letters>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 9 }}>
          {rows.map((row, ri) => (
            <div key={ri} style={{ display: 'flex', gap }}>
              {Array.from({ length: cols }, (_, ci) => (
                <Cell key={ci} runs={tl[ri][ci]} f={f} w={cellW} h={h} color={row.color ?? UI.ink} />
              ))}
            </div>
          ))}
        </div>
      </Glass>
    </Place>
  );
};
