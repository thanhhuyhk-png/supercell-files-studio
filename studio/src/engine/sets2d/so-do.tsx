import React from 'react';
import { makeRoom } from '../room';
import { WIDE, Layer, Mark, SetProps } from './cam';
import { Bloom, Vignette, LinGrad, Specks } from './atmo';

// Nền sơ đồ khoa học (S25–S29): xanh navy thoáng (không đen), lưới mảnh phát sáng nhẹ, quầng xanh giữa khung, hạt
// sáng trôi. Nét vẽ, nhãn, số đếm dùng lại `DrawOn`, `Arrow`, `SchLabel`, `CountUp` của engine/sets/schematic (xuất
// lại ở đây) với bảng màu SD bên dưới. `tilt` 0..1 nghiêng lưới thành mặt sàn phối cảnh (S28 "lưới nghiêng 3D").
// Chừa 1/3 trái khung cho người dẫn chuyện đứng (marks.host, k 2,2); vùng nội dung là `stage`.

export { DrawOn, Arrow, SchLabel, CountUp } from '../sets/schematic';

export const SD = {
  ground: '#2A4E98', groundHi: '#3A6CBC', grid: '#5A86D8', line: '#F6F1E6', dim: '#9AB4E6', live: '#FFB45A', red: '#FF5A6A', teal: '#5EE0D0',
};

export const SO_DO = {
  bounds: { x0: -320, x1: 2240, y0: -200, y1: 1280 },
  marks: {
    /** người dẫn chuyện đứng 1/3 trái */
    host: { x: 380, y: 980, k: 2.2 } as Mark,
  },
  /** vùng nội dung sơ đồ (toạ độ thế giới) */
  stage: { x: 760, y: 140, w: 1060, h: 800 },
};

const PERSP = makeRoom({ x: 960, y: 260 }, { x0: 360, x1: 1560, y0: 0, y1: 420 }, 5);

export const SoDoBack: React.FC<SetProps & { tilt?: number }> = ({ cam = WIDE, t, id = 'sd', tilt = 0 }) => {
  const flat = 1 - tilt;
  return (
    <g>
      <defs>
        <LinGrad id={`${id}g`} stops={[[0, '#22428A'], [0.55, SD.ground], [1, '#3A60AC']]} />
        <pattern id={`${id}grid`} width={48} height={48} patternUnits="userSpaceOnUse">
          <path d="M 48 0 L 0 0 0 48" fill="none" stroke={SD.grid} strokeWidth={1.2} opacity={0.35} />
        </pattern>
        <pattern id={`${id}grid4`} width={192} height={192} patternUnits="userSpaceOnUse">
          <path d="M 192 0 L 0 0 0 192" fill="none" stroke={SD.grid} strokeWidth={2.4} opacity={0.4} />
        </pattern>
      </defs>
      <Layer cam={cam} p={0.15}>
        <rect x={-400} y={-300} width={2720} height={1700} fill={`url(#${id}g)`} />
        <Bloom id={`${id}hi`} x={1200} y={500} r={900} ry={650} c={SD.groundHi} o={0.8} mid={0.6} />
        <Bloom id={`${id}tl`} x={1500} y={260} r={500} c={SD.teal} o={0.12} />
        <Specks seed={14} n={60} x0={-300} y0={-200} w={2520} h={1400} c="#CFE0FF" t={t} r={1.6} o={0.5} />
      </Layer>
      <Layer cam={cam} p={0.6}>
        <g opacity={flat} transform={`translate(${(t * 0.3) % 48} 0)`}>
          <rect x={-450} y={-300} width={2820} height={1700} fill={`url(#${id}grid)`} />
          <rect x={-450} y={-300} width={2820} height={1700} fill={`url(#${id}grid4)`} />
        </g>
        {tilt > 0 ? (
          <g opacity={tilt}>
            {Array.from({ length: 25 }).map((_, i) => {
              const u = -1 + i * (3 / 24);
              const a = PERSP.P(u, 1, 0);
              const b = PERSP.P(u, 1, 1.05);
              return <path key={`u${i}`} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke={SD.grid} strokeWidth={2} opacity={0.5} />;
            })}
            {Array.from({ length: 16 }).map((_, i) => {
              const w = i * 0.065;
              const a = PERSP.P(-1, 1, w);
              const b = PERSP.P(2, 1, w);
              return <path key={`w${i}`} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke={SD.grid} strokeWidth={2} opacity={0.5} />;
            })}
            <Bloom id={`${id}hz`} x={960} y={420} r={1100} ry={120} c="#7AA8FF" o={0.4} />
          </g>
        ) : null}
        {/* dấu góc bản vẽ */}
        {[
          [90, 80, 1, 1],
          [1830, 80, -1, 1],
          [90, 1000, 1, -1],
          [1830, 1000, -1, -1],
        ].map(([x, y, sx, sy], i) => (
          <path key={i} d={`M ${x} ${y + sy * 44} L ${x} ${y} L ${x + sx * 44} ${y}`} stroke={SD.dim} strokeWidth={3} fill="none" />
        ))}
      </Layer>
      <Layer cam={cam}>
        {/* bục sáng cho người dẫn chuyện đứng */}
        <ellipse cx={SO_DO.marks.host.x} cy={SO_DO.marks.host.y + 6} rx={200} ry={30} fill={SD.teal} opacity={0.18} />
        <ellipse cx={SO_DO.marks.host.x} cy={SO_DO.marks.host.y + 6} rx={200} ry={30} fill="none" stroke={SD.teal} strokeWidth={3} opacity={0.6} />
      </Layer>
    </g>
  );
};

export const SoDoFront: React.FC<SetProps> = ({ id = 'sd', vig = 0.3 }) => <Vignette id={`${id}vig`} o={vig} c="#16245A" />;

export const SoDo: React.FC<SetProps & { tilt?: number }> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <SoDoBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      <Layer cam={cam}>{p.front}</Layer>
      <SoDoFront {...p} cam={cam} />
    </g>
  );
};
