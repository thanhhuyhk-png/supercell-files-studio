import React from 'react';
import { clamp } from './anim';

// The Goha graphics kit: the text and motion-graphic layer laid over a finished shot. One look for every element, a
// cut-corner ticket: warm paper, ink letters, an accent bar on the left edge, always upright. It slides out from the
// left like a ticket pulled from a slot and settles; it leaves on the cut, or fades in 3 frames.
// Kept apart on purpose from the genre's other signatures: no thick black outline, no tilt, no tape, no hatching, no
// boiling line.
//
// The layer is data: an episode's graphics.json lists items with cues (the grammar of engine/cue.ts), resolved to
// frames once by resolveGfx. Episode draws it above the colour grade, so the brand colours stay exact.

export const GOHA = {
  paper: '#efe2c4',
  ink: '#14101c',
  amber: '#FFB347',
  coral: '#ff6a55',
  smoke: '#7f9cc9',
  shadow: 'drop-shadow(0 10px 18px rgba(8,6,14,0.5))',
  head: 'Be Vietnam Pro, sans-serif',
  mono: 'IBM Plex Mono, monospace',
} as const;

export type Accent = 'amber' | 'coral' | 'smoke';
type Align = 'left' | 'center' | 'right';

export type GfxItem =
  | { kind: 'label'; at: number; until: number; text: string; x: number; y: number; align?: Align; accent?: Accent; size?: number; fade?: boolean }
  | { kind: 'speech'; at: number; until: number; text: string; x: number; y: number; align?: Align; tail?: 'left' | 'right'; size?: number; fade?: boolean }
  | { kind: 'chapter'; at: number; until: number; text: string; sub?: string; fade?: boolean }
  | { kind: 'icon'; at: number; until: number; glyph: string; x: number; y: number; size?: number; accent?: Accent }
  | { kind: 'card'; at: number; until: number; title: string; rows: { text: string; at: number; accent?: Accent }[]; x: number; y: number; w?: number; fade?: boolean }
  | { kind: 'hud'; at: number; until: number; label: string; unit?: string; start: number; steps: { at: number; to: number; run?: number }[] }
  | { kind: 'rays'; at: number; until: number };

/** Layer moves on the cut: a push that settles (the camera "lands" on the new shot) or a 5-frame blur-zoom. */
export type GfxMove = { kind: 'push' | 'blurzoom'; at: number; len?: number; amt?: number };
export type GfxSpec = { items: GfxItem[]; moves: GfxMove[] };

/** graphics.json as written: the same shapes with cue strings where frames go. */
export type GfxRaw = {
  items: Array<Record<string, unknown>>;
  moves?: Array<Record<string, unknown>>;
};

const FRAME_KEYS = new Set(['at', 'until']);

/** Every cue string in graphics.json to a frame (rows and steps too); throws on an unknown cue, so a typo fails the build. */
export const resolveGfx = (raw: GfxRaw, cue: (c: string) => number): GfxSpec => {
  const fix = (o: Record<string, unknown>): Record<string, unknown> =>
    Object.fromEntries(
      Object.entries(o).map(([k, v]) => {
        if (FRAME_KEYS.has(k) && typeof v === 'string') return [k, cue(v)];
        if ((k === 'rows' || k === 'steps') && Array.isArray(v)) return [k, v.map((r) => fix(r as Record<string, unknown>))];
        return [k, v];
      }),
    );
  return {
    items: raw.items.map((i) => fix(i) as unknown as GfxItem),
    moves: (raw.moves ?? []).map((m) => fix(m) as unknown as GfxMove),
  };
};

// ------------------------------------------------------------------ motion

const easeOut = (p: number) => 1 - (1 - clamp(p)) ** 3;
const color = (a: Accent | undefined) => GOHA[a ?? 'amber'];

/** How far a ticket has slid out (0..1, 6 frames), the settle offset in px, and the exit opacity. */
const enter = (f: number, at: number, until: number, fade = false) => {
  const r = easeOut((f - at) / 6);
  const settle = (1 - easeOut((f - at) / 10)) * -16;
  const out = fade ? clamp((until - f) / 3) : 1;
  return { r, settle, o: out };
};

const shift = (align: Align = 'left') => (align === 'center' ? '-50%' : align === 'right' ? '-100%' : '0%');

/** The ticket: paper, ink, accent bar, top-right corner cut. `r` reveals it from the left (the cut corner travels). */
export const Ticket: React.FC<{ r?: number; accent?: string; bg?: string; ink?: string; cut?: number; pad?: string; children: React.ReactNode }> = ({
  r = 1,
  accent = GOHA.amber,
  bg = GOHA.paper,
  ink = GOHA.ink,
  cut = 18,
  pad = '14px 30px 14px 34px',
  children,
}) => {
  const X = `${(r * 100).toFixed(2)}%`;
  return (
    <div style={{ filter: GOHA.shadow }}>
      <div
        style={{
          position: 'relative',
          background: bg,
          color: ink,
          padding: pad,
          whiteSpace: 'nowrap',
          clipPath: `polygon(0 0, calc(${X} - ${cut}px) 0, ${X} ${cut}px, ${X} 100%, 0 100%)`,
        }}
      >
        <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: 12, background: accent }} />
        {children}
      </div>
    </div>
  );
};

const Place: React.FC<{ x: number; y: number; align?: Align; dx?: number; o?: number; children: React.ReactNode }> = ({ x, y, align, dx = 0, o = 1, children }) => (
  <div style={{ position: 'absolute', left: x, top: y, opacity: o, transform: `translate(calc(${shift(align)} + ${dx}px), -50%)` }}>{children}</div>
);

// ------------------------------------------------------------------ the elements

/** G1: a keyword label, 1-4 words in capitals, beside the character it is about. */
export const Label: React.FC<{ f: number; item: Extract<GfxItem, { kind: 'label' }> }> = ({ f, item: it }) => {
  const e = enter(f, it.at, it.until, it.fade);
  return (
    <Place x={it.x} y={it.y} align={it.align} dx={e.settle} o={e.o}>
      <Ticket r={e.r} accent={color(it.accent)}>
        <span style={{ fontFamily: GOHA.head, fontWeight: 800, fontSize: it.size ?? 64, letterSpacing: 1.5, lineHeight: 1.1 }}>{it.text}</span>
      </Ticket>
    </Place>
  );
};

/** G9: a supporting character's line as text, with a tail toward the speaker. */
export const Speech: React.FC<{ f: number; item: Extract<GfxItem, { kind: 'speech' }> }> = ({ f, item: it }) => {
  const e = enter(f, it.at, it.until, it.fade);
  const tail = it.tail ?? 'left';
  return (
    <Place x={it.x} y={it.y} align={it.align} dx={e.settle} o={e.o}>
      <div style={{ position: 'relative' }}>
        <Ticket r={e.r} accent={GOHA.smoke} pad="12px 28px 12px 32px">
          <span style={{ fontFamily: GOHA.head, fontWeight: 800, fontSize: it.size ?? 54, letterSpacing: 1 }}>{it.text}</span>
        </Ticket>
        <div
          style={{
            position: 'absolute',
            top: '100%',
            [tail]: 34,
            width: 0,
            height: 0,
            opacity: e.r > 0.6 ? 1 : 0,
            borderLeft: '16px solid transparent',
            borderRight: '16px solid transparent',
            borderTop: `22px solid ${GOHA.paper}`,
            filter: GOHA.shadow,
          }}
        />
      </div>
    </Place>
  );
};

/** G6: the day, the place, the night: large, top left. */
export const Chapter: React.FC<{ f: number; item: Extract<GfxItem, { kind: 'chapter' }> }> = ({ f, item: it }) => {
  const e = enter(f, it.at, it.until, it.fade);
  return (
    <Place x={92} y={118} dx={e.settle} o={e.o}>
      <Ticket r={e.r} pad="10px 34px 12px 36px">
        <div style={{ fontFamily: GOHA.head, fontWeight: 800, fontSize: 88, lineHeight: 1.05, letterSpacing: 2 }}>{it.text}</div>
        {it.sub ? <div style={{ fontFamily: GOHA.head, fontWeight: 700, fontSize: 40, letterSpacing: 4, opacity: 0.8 }}>{it.sub}</div> : null}
      </Ticket>
    </Place>
  );
};

/** G7: a glyph or a sound word by a head: pops in 6 frames with one overshoot, then drifts up a little. */
export const Icon: React.FC<{ f: number; item: Extract<GfxItem, { kind: 'icon' }> }> = ({ f, item: it }) => {
  const p = clamp((f - it.at) / 6);
  const s = p < 0.6 ? 0.4 + (1.12 - 0.4) * (p / 0.6) : 1.12 - 0.12 * ((p - 0.6) / 0.4);
  const o = clamp((it.until - f) / 4);
  return (
    <div
      style={{
        position: 'absolute',
        left: it.x,
        top: it.y - (f - it.at) * 0.4,
        transform: `translate(-50%, -50%) scale(${s})`,
        opacity: o,
        fontFamily: GOHA.head,
        fontWeight: 800,
        fontSize: it.size ?? 140,
        color: it.accent ? color(it.accent) : GOHA.paper,
        WebkitTextStroke: `9px ${GOHA.ink}`,
        paintOrder: 'stroke fill',
        filter: GOHA.shadow,
        whiteSpace: 'nowrap',
      }}
    >
      {it.glyph}
    </div>
  );
};

/** G5: a card of rows that land one by one on their cues: a tally, a comparison, a count. */
export const Card: React.FC<{ f: number; item: Extract<GfxItem, { kind: 'card' }> }> = ({ f, item: it }) => {
  const e = enter(f, it.at, it.until, it.fade);
  return (
    <Place x={it.x} y={it.y} dx={e.settle} o={e.o}>
      <Ticket r={e.r} pad="22px 36px 24px 40px">
        <div style={{ width: it.w ?? 560 }}>
          <div style={{ fontFamily: GOHA.head, fontWeight: 800, fontSize: 42, letterSpacing: 4, opacity: 0.85, marginBottom: 12 }}>{it.title}</div>
          {it.rows.map((row, i) => {
            const p = easeOut((f - row.at) / 7);
            // a row that has not landed yet shows as a faint empty slot, so the card never reads as a blank box
            return (
              <div key={i} style={{ position: 'relative', display: 'flex', alignItems: 'center', gap: 16, fontFamily: GOHA.head, fontWeight: 800, fontSize: 52, lineHeight: 1.3 }}>
                <span style={{ width: 14, height: 14, background: color(row.accent), flex: 'none', opacity: 0.2 + 0.8 * p }} />
                <span style={{ opacity: p, transform: `translateX(${(1 - p) * -20}px)` }}>{row.text}</span>
                <span style={{ position: 'absolute', left: 30, right: 0, top: '50%', height: 6, borderRadius: 3, background: GOHA.ink, opacity: 0.12 * (1 - p) }} />
              </div>
            );
          })}
        </div>
      </Ticket>
    </Place>
  );
};

/** The HUD's value at f: the last step's target, counted through when a step has a run, plus the frame it last moved. */
export const hudValue = (f: number, start: number, steps: { at: number; to: number; run?: number }[]) => {
  let v = start;
  let prev = start;
  let moved = -999;
  for (const s of steps) {
    if (f < s.at) break;
    const from = v;
    const run = s.run ?? 0;
    if (run > 0) {
      // counted through: every frame shows the running value (no roll), the bar stays hot until the count stops
      v = f < s.at + run ? Math.round(from + (s.to - from) * ((f - s.at) / run)) : s.to;
      prev = v;
      moved = Math.min(f, s.at + run);
    } else {
      prev = from;
      v = s.to;
      moved = s.at;
    }
  }
  return { v, prev, moved };
};

/** G3: a running count in the top right, for the whole act. The number rolls on each step; the bar flashes coral. */
export const Hud: React.FC<{ f: number; item: Extract<GfxItem, { kind: 'hud' }> }> = ({ f, item: it }) => {
  const e = enter(f, it.at, it.until, true);
  const { v, prev, moved } = hudValue(f, it.start, it.steps);
  const roll = easeOut((f - moved) / 7);
  const hot = clamp(1 - (f - moved) / 16);
  const digits = (n: number, k: string) => (
    <span key={k} style={{ display: 'inline-block' }}>
      {n}
      {it.unit ? <span style={{ fontSize: 34, marginLeft: 8 }}>{it.unit}</span> : null}
    </span>
  );
  return (
    <Place x={1840} y={140} align="right" dx={-e.settle} o={e.o}>
      <Ticket r={e.r} accent={hot > 0 ? GOHA.coral : GOHA.amber} pad="12px 30px 12px 36px">
        <div style={{ fontFamily: GOHA.head, fontWeight: 800, fontSize: 40, letterSpacing: 3, lineHeight: 1.15, opacity: 0.85 }}>{it.label}</div>
        <div style={{ position: 'relative', height: 84, overflow: 'hidden', fontFamily: GOHA.head, fontWeight: 800, fontSize: 72, lineHeight: '84px', color: hot > 0.5 ? GOHA.coral : GOHA.ink, minWidth: 180, textAlign: 'right' }}>
          {roll < 1 && prev !== v ? (
            <>
              <div style={{ position: 'absolute', right: 0, top: -roll * 84 }}>{digits(prev, 'a')}</div>
              <div style={{ position: 'absolute', right: 0, top: (1 - roll) * 84 }}>{digits(v, 'b')}</div>
            </>
          ) : (
            <div style={{ position: 'absolute', right: 0, top: 0 }}>{digits(v, 'c')}</div>
          )}
        </div>
      </Ticket>
    </Place>
  );
};

/** G10: thin rays from the centre for a hit line, drawn outward over 6 frames and gone by `until`. */
export const HitRays: React.FC<{ f: number; item: Extract<GfxItem, { kind: 'rays' }> }> = ({ f, item: it }) => {
  const p = easeOut((f - it.at) / 6);
  const o = clamp((it.until - f) / 6) * 0.55;
  const n = 30;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, opacity: o }}>
      {Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 + (i % 2) * 0.05;
        const r0 = 420 + (i % 3) * 60;
        const r1 = r0 + (360 + (i % 4) * 90) * p;
        return <line key={i} x1={960 + Math.cos(a) * r0} y1={540 + Math.sin(a) * r0} x2={960 + Math.cos(a) * r1} y2={540 + Math.sin(a) * r1} stroke={GOHA.paper} strokeWidth={4 + (i % 3) * 2} strokeLinecap="round" />;
      })}
    </svg>
  );
};

/** The layer: every item live at f. */
export const GfxLayer: React.FC<{ f: number; spec: GfxSpec }> = ({ f, spec }) => (
  <>
    {spec.items
      .filter((it) => f >= it.at && f < it.until)
      .map((it, i) => {
        const k = `${it.kind}${it.at}${i}`;
        switch (it.kind) {
          case 'label':
            return <Label key={k} f={f} item={it} />;
          case 'speech':
            return <Speech key={k} f={f} item={it} />;
          case 'chapter':
            return <Chapter key={k} f={f} item={it} />;
          case 'icon':
            return <Icon key={k} f={f} item={it} />;
          case 'card':
            return <Card key={k} f={f} item={it} />;
          case 'hud':
            return <Hud key={k} f={f} item={it} />;
          case 'rays':
            return <HitRays key={k} f={f} item={it} />;
          default:
            return null;
        }
      })}
  </>
);

/** The shot layer's extra scale and blur at f from the moves (a push settles over `len`, a blur-zoom lasts 5 frames). */
export const moveAt = (f: number, moves: GfxMove[]) => {
  let scale = 1;
  let blur = 0;
  for (const m of moves) {
    if (m.kind === 'push') {
      const len = m.len ?? 18;
      if (f >= m.at && f < m.at + len) scale *= 1 + (m.amt ?? 0.04) * (1 - easeOut((f - m.at) / len));
    } else if (m.kind === 'blurzoom') {
      const len = m.len ?? 5;
      if (f >= m.at && f < m.at + len) {
        const k = 1 - (f - m.at) / len;
        scale *= 1 + (m.amt ?? 0.08) * k;
        blur = Math.max(blur, 10 * k);
      }
    }
  }
  return { scale, blur };
};

/** S10-S12: a rule as a short tag, not a board: "RULE 1" in a mono chip, the rule in a few words beside it. */
export const RuleTag: React.FC<{ f: number; at: number; n: number; text: string; x?: number; y?: number }> = ({ f, at, n, text, x = 92, y = 960 }) => {
  if (f < at) return null;
  const e = enter(f, at, 1e9);
  return (
    <Place x={x} y={y} dx={e.settle}>
      <Ticket r={e.r} pad="12px 30px 12px 34px">
        <span style={{ fontFamily: GOHA.head, fontWeight: 700, fontSize: 40, letterSpacing: 4, marginRight: 22, verticalAlign: 'middle', opacity: 0.8 }}>RULE {n}</span>
        <span style={{ fontFamily: GOHA.head, fontWeight: 800, fontSize: 58, letterSpacing: 1, verticalAlign: 'middle' }}>{text}</span>
      </Ticket>
    </Place>
  );
};
