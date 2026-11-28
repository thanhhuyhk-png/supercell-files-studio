import React from 'react';
import { glow, halo, rgba, UI, type Pair } from './theme';

/** Dark glass panel with a coloured rim and bloom. The base of every chip, plaque and board of the kit. */
export const Glass: React.FC<{
  pair: Pair;
  radius?: number;
  strength?: number;
  style?: React.CSSProperties;
  children?: React.ReactNode;
}> = ({ pair, radius = UI.radius, strength = 1, style, children }) => (
  <div
    style={{
      position: 'relative',
      borderRadius: radius,
      background: `linear-gradient(180deg, ${rgba(pair.deep, 0.97)} 0%, rgba(8,6,16,0.97) 100%)`,
      border: `2px solid ${rgba(pair.main, 0.55 * strength)}`,
      boxShadow: `${glow(pair.main, 0.38 * strength, 34)}, inset 0 1px 0 rgba(255,255,255,0.12), inset 0 0 40px ${rgba(pair.main, 0.08 * strength)}`,
      ...style,
    }}
  >
    {children}
  </div>
);

/** Heavy sans-serif text with a coloured halo. `size` in px; Vietnamese diacritics render in Be Vietnam Pro. */
export const Letters: React.FC<{
  color?: string;
  halo?: string;
  size: number;
  weight?: 600 | 700 | 800;
  spacing?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ color = UI.ink, halo: h, size, weight = 800, spacing = 0, style, children }) => (
  <span
    style={{
      fontFamily: UI.font,
      fontWeight: weight,
      fontSize: size,
      letterSpacing: spacing,
      lineHeight: 1.12,
      color,
      textShadow: h ? halo(h) : '0 2px 0 rgba(0,0,0,0.35)',
      whiteSpace: 'nowrap',
      ...style,
    }}
  >
    {children}
  </span>
);

/** Absolute placement: (x, y) is the anchor point of the child, `anchor` says which point of the child sits there. */
export type Anchor = 'c' | 'tl' | 'tc' | 'tr' | 'bl' | 'bc' | 'br' | 'cl' | 'cr';
const FRAC: Record<Anchor, [number, number]> = { c: [0.5, 0.5], tl: [0, 0], tc: [0.5, 0], tr: [1, 0], bl: [0, 1], bc: [0.5, 1], br: [1, 1], cl: [0, 0.5], cr: [1, 0.5] };

export const Place: React.FC<{
  x: number;
  y: number;
  anchor?: Anchor;
  scale?: number;
  rot?: number;
  opacity?: number;
  dy?: number;
  children: React.ReactNode;
}> = ({ x, y, anchor = 'c', scale = 1, rot = 0, opacity = 1, dy = 0, children }) => {
  const [fx, fy] = FRAC[anchor];
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        opacity,
        transformOrigin: `${fx * 100}% ${fy * 100}%`,
        transform: `translate(${-fx * 100}%, ${-fy * 100}%) translateY(${dy}px) rotate(${rot}deg) scale(${scale})`,
      }}
    >
      {children}
    </div>
  );
};
