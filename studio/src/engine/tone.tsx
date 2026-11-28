import React from 'react';
import { getInputProps } from 'remotion';

// A whole-episode colour grade (split toning): where pure black, mid grey and pure white land, plus saturation and how
// much of it to apply. One definition recolours every shot (3D or SVG) without touching a set, so a palette can be
// tried, compared and changed late. The height tag's red and the faces stay readable as long as `amount` stays < 1.

export type ToneDef = {
  /** the colour pure black becomes (the shadows' tint) */
  black: string;
  /** the colour mid grey becomes (the mid tones' tint) */
  mid: string;
  /** the colour pure white becomes (the highlights' tint) */
  white: string;
  /** saturation before toning: 1 keeps it, < 1 mutes, > 1 pushes */
  sat?: number;
  /** 0..1: how much of the toning curve replaces the original values */
  amount?: number;
};

const ch = (hex: string): [number, number, number] => {
  const h = hex.replace('#', '');
  if (!/^[0-9a-fA-F]{6}$/.test(h)) throw new Error(`Tone colour must be #rrggbb, got "${hex}"`);
  return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255) as [number, number, number];
};

/** Quadratic through (0, b), (0.5, m), (1, w), blended with the identity by `amount`, sampled for feFuncX tableValues. */
export const toneTable = (b: number, m: number, w: number, amount: number, n = 33): string =>
  Array.from({ length: n }, (_, i) => {
    const x = i / (n - 1);
    const f = b * 2 * (x - 0.5) * (x - 1) - m * 4 * x * (x - 1) + w * 2 * x * (x - 0.5);
    const v = x + (Math.min(1, Math.max(0, f)) - x) * amount;
    return v.toFixed(4);
  }).join(' ');

export const TONE_FILTER_ID = 'epTone';

/** The SVG filter the shot layer points at with `filter: url(#epTone)`. Render once per frame, anywhere in the page. */
export const ToneFilter: React.FC<{ tone: ToneDef }> = ({ tone }) => {
  const [b, m, w] = [ch(tone.black), ch(tone.mid), ch(tone.white)];
  const amount = tone.amount ?? 0.7;
  return (
    <svg width={0} height={0} style={{ position: 'absolute' }} aria-hidden>
      <filter id={TONE_FILTER_ID} colorInterpolationFilters="sRGB" x="0" y="0" width="100%" height="100%">
        <feColorMatrix type="saturate" values={String(tone.sat ?? 1)} />
        <feComponentTransfer>
          <feFuncR type="table" tableValues={toneTable(b[0], m[0], w[0], amount)} />
          <feFuncG type="table" tableValues={toneTable(b[1], m[1], w[1], amount)} />
          <feFuncB type="table" tableValues={toneTable(b[2], m[2], w[2], amount)} />
        </feComponentTransfer>
      </filter>
    </svg>
  );
};

/** The tone in force: `--props='{"tone":"<name>"}'` at render time wins over the episode's default (to compare palettes). */
export const pickTone = (tones: Record<string, ToneDef> | undefined, fallback: string | undefined): ToneDef | undefined => {
  const asked = (getInputProps() as { tone?: unknown }).tone;
  const name = typeof asked === 'string' ? asked : fallback;
  if (!name || name === 'none') return undefined;
  const t = tones?.[name];
  if (!t) throw new Error(`Unknown tone "${name}" (have: ${Object.keys(tones ?? {}).join(', ') || 'none'})`);
  return t;
};
