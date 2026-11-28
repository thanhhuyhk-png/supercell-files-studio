import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Hero, basePose, Pose, LOOKS, VnCastName, KitDefs, SetDefs, Study, FONT } from './engine';

// The Vietnamese cast sheet (Goha): every person on the one rig, turned both ways so the bun, the ponytail and the
// reading glasses can be checked as the head turns, plus a row of acting on «bạn» and mẹ. Render after any look change:
//   npx remotion still src/index.ts CastVN out/cast-vn.png

const P = (o: Partial<Pose>): Pose => ({ ...basePose, ...o });
const CAST: { id: VnCastName; name: string; scale: number }[] = [
  { id: 'ban', name: 'BẠN', scale: 0.82 },
  { id: 'me', name: 'MẸ', scale: 0.8 },
  { id: 'baSau', name: 'BÀ SÁU', scale: 0.78 },
  { id: 'chau', name: 'CHÁU', scale: 0.58 },
  { id: 'chiKol', name: 'CHỊ KOL', scale: 0.8 },
  { id: 'chu', name: 'CHÚ', scale: 0.82 },
  { id: 'co', name: 'CÔ', scale: 0.8 },
  { id: 'ong', name: 'ÔNG', scale: 0.8 },
];
const ACTING: { who: VnCastName; name: string; p: Partial<Pose> }[] = [
  { who: 'ban', name: 'bạn · smug', p: { expr: 'smug', yaw: 0.35, armR: { a: 95, b: -5 }, handR: 'point' } },
  { who: 'ban', name: 'bạn · worried', p: { expr: 'worried', yaw: -0.3, headTilt: 6, armR: { a: 20, b: -40 } } },
  { who: 'ban', name: 'bạn · oops', p: { expr: 'oops', yaw: 0.2, armL: { a: 40, b: 80 }, armR: { a: 40, b: 80 } } },
  { who: 'me', name: 'mẹ · tự hào', p: { expr: 'happy', yaw: -0.25, armR: { a: 150, b: 10 } } },
  { who: 'me', name: 'mẹ · tay chắp', p: { expr: 'neutral', yaw: 0.15, headTilt: 10, look: -0.4, armL: { a: -10, b: -70 }, armR: { a: -10, b: -70 } } },
];

const Label: React.FC<{ x: number; y: number; text: string }> = ({ x, y, text }) => (
  <text x={x} y={y} textAnchor="middle" fontFamily={FONT.ui} fontSize={24} fill="#F6EFE3" letterSpacing={2}>
    {text}
  </text>
);

export const CastVN: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: '#14101C' }}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <KitDefs />
      <SetDefs />
      <g filter="url(#blur10)">
        <Study t={0} id="castvn" />
      </g>
      <rect width={1920} height={1080} fill="#0B0816" opacity={0.45} />
      {CAST.map((c, i) => {
        const x = 130 + i * 237;
        const y = 400 + (0.82 - c.scale) * 340;
        return (
          <g key={c.id}>
            <Hero look={LOOKS[c.id]} pose={P({ x: x - 40, y, scale: c.scale * 0.92, yaw: 0.45, look: 0.5, expr: 'happy' })} shadow={0.6} />
            <Hero look={LOOKS[c.id]} pose={P({ x: x + 44, y, scale: c.scale * 0.92, yaw: -0.45, look: -0.5, expr: 'neutral' })} shadow={0.6} />
            <Label x={x} y={575} text={c.name} />
          </g>
        );
      })}
      {ACTING.map((q, i) => (
        <g key={q.name}>
          <Hero look={LOOKS[q.who]} pose={P({ x: 230 + i * 365, y: 860, scale: 0.72, ...q.p })} shadow={0.6} />
          <Label x={230 + i * 365} y={1010} text={q.name.toUpperCase()} />
        </g>
      ))}
    </svg>
  </AbsoluteFill>
);
