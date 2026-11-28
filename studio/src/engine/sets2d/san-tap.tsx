import React from 'react';
import { Dust } from '../light';
import { makeRoom, pts } from '../room';
import { WIDE, Layer, Mark, SetProps, dofCss } from './cam';
import { Bloom, Pool, Beam, Mist, Vignette, LinGrad, LampLight } from './atmo';

// Sân tập trong nhà sau trận thua: tường xanh dương đậm có dãy cửa sổ cao sáng, khán đài gấp bên trái, bảng tỉ số
// giữa tường (HOME 12 – 31 AWAY), bảng rổ bên phải, sàn gỗ phong vàng mật ong có vạch sân, đèn tròn treo cao.
// Tỉ số đổi qua props `home`, `away`. Chỗ đứng theo độ sâu: gymMark(u, w).

export const GYM = makeRoom({ x: 960, y: 400 }, { x0: 120, x1: 1800, y0: 60, y1: 560 }, 3.4);
const K_BACK = 500 / 900; // tường sau cao 500 px = 9 m

export const gymMark = (u: number, w: number): Mark => {
  const p = GYM.P(u, 1, w);
  return { x: p.x, y: p.y, k: K_BACK * GYM.s(w) };
};

export const SAN_TAP = {
  bounds: { x0: -320, x1: 2240, y0: -200, y1: 1280 },
  marks: {
    /** HLV đứng gần máy bên phải */
    coach: gymMark(0.66, 0.8),
    /** đội 5 người đứng thành hàng ở giữa sân */
    team: [0.34, 0.41, 0.48, 0.55, 0.62].map((u) => gymMark(u, 0.6)),
    /** giữa sân, trung cảnh */
    mid: gymMark(0.5, 0.75),
  },
};

const C = { wallTop: '#24488E', wallBot: '#3366B4', pad: '#E8443A', padHi: '#FF6A5A', floor: '#F6B866', floorFar: '#F9CB84', line: '#FFF6E6', key: '#E8443A', bleach: '#7A8AC8', bleachHi: '#A0B0E8', ceil: '#1C3A78' };

export type SanTapProps = SetProps & { home?: number; away?: number };

export const SanTapBack: React.FC<SanTapProps> = ({ cam = WIDE, t, id = 'st', dofK = 1, home = 12, away = 31 }) => {
  const Q = GYM.Q;
  const b = GYM.back;
  const fl = (u: number, w: number) => GYM.P(u, 1, w);
  // vòng tròn giữa sân trong phối cảnh
  const circ = Array.from({ length: 40 }, (_, i) => {
    const a = (i / 40) * Math.PI * 2;
    return fl(0.5 + Math.cos(a) * 0.09, 0.62 + Math.sin(a) * 0.12);
  });
  return (
    <g style={dofCss(cam, dofK)}>
      <Layer cam={cam}>
        <defs>
          <LinGrad id={`${id}w`} stops={[[0, C.wallTop], [1, C.wallBot]]} />
          <LinGrad id={`${id}f`} stops={[[0, C.floorFar], [1, C.floor]]} />
        </defs>
        <polygon points={Q([[0, 0, 0], [1, 0, 0], [1, 0, 1.1], [0, 0, 1.1]])} fill={C.ceil} />
        <polygon points={Q([[0, 0, 0], [0, 0, 1.1], [0, 1, 1.1], [0, 1, 0]])} fill={C.wallTop} />
        <polygon points={Q([[1, 0, 0], [1, 0, 1.1], [1, 1, 1.1], [1, 1, 0]])} fill={C.wallTop} />
        <polygon points={Q([[0, 1, 0], [1, 1, 0], [1, 1, 1.1], [0, 1, 1.1]])} fill={`url(#${id}f)`} />
        {/* ván sàn */}
        {Array.from({ length: 28 }).map((_, i) => (
          <polygon key={i} points={Q([[i / 28, 1, 0], [i / 28 + 0.0015, 1, 0], [i / 28 + 0.0015, 1, 1.1], [i / 28, 1, 1.1]])} fill="#E39A4A" opacity={0.35} />
        ))}
        {/* vạch sân: biên, giữa, vòng tròn, vùng cấm đỏ */}
        <polygon points={Q([[0.06, 1, 0.08], [0.94, 1, 0.08], [0.94, 1, 0.083], [0.06, 1, 0.083]])} fill={C.line} />
        <polygon points={Q([[0.06, 1, 0.08], [0.064, 1, 0.08], [0.064, 1, 1.1], [0.06, 1, 1.1]])} fill={C.line} />
        <polygon points={Q([[0.936, 1, 0.08], [0.94, 1, 0.08], [0.94, 1, 1.1], [0.936, 1, 1.1]])} fill={C.line} />
        <polygon points={Q([[0.498, 1, 0.08], [0.502, 1, 0.08], [0.502, 1, 1.1], [0.498, 1, 1.1]])} fill={C.line} />
        <polygon points={pts(circ)} fill="none" stroke={C.line} strokeWidth={5} />
        <polygon points={Q([[0.78, 1, 0.08], [0.94, 1, 0.08], [0.94, 1, 0.4], [0.78, 1, 0.4]])} fill={C.key} opacity={0.8} />
        <rect x={b.x0} y={b.y0} width={b.x1 - b.x0} height={b.y1 - b.y0} fill={`url(#${id}w)`} />
        {/* dãy cửa sổ cao, nắng chiều trắng ấm */}
        {Array.from({ length: 8 }).map((_, i) => (
          <g key={i}>
            <rect x={200 + i * 200} y={90} width={150} height={110} rx={6} fill="#FFF3D6" />
            <path d={`M ${275 + i * 200} 90 L ${275 + i * 200} 200`} stroke={C.wallTop} strokeWidth={6} />
          </g>
        ))}
        {/* đệm tường đỏ chân tường sau */}
        {Array.from({ length: 12 }).map((_, i) => (
          <rect key={i} x={b.x0 + i * 140 + 4} y={460} width={132} height={100} rx={10} fill={i % 2 ? C.pad : C.padHi} />
        ))}
        {/* bảng tỉ số */}
        <g transform="translate(960 300)">
          <rect x={-200} y={-80} width={400} height={170} rx={16} fill="#14204A" />
          <rect x={-188} y={-68} width={376} height={146} rx={10} fill="#1E2E66" />
          <text x={-95} y={-38} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={24} fill="#9AD7FF">HOME</text>
          <text x={95} y={-38} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={24} fill="#9AD7FF">AWAY</text>
          <text x={-95} y={50} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={84} fill="#FF7A5A">{home}</text>
          <text x={95} y={50} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={84} fill="#FFD25A">{away}</text>
          <rect x={-6} y={-20} width={12} height={60} rx={6} fill="#5A6AA8" />
        </g>
        <Bloom id={`${id}sb`} x={960} y={300} r={300} ry={180} c="#6AA8FF" o={0.35} />
        {/* cờ vô địch các năm treo tường */}
        {[220, 330, 1590, 1700].map((x, i) => (
          <path key={x} d={`M ${x} 240 L ${x + 80} 240 L ${x + 80} 380 L ${x + 40} 350 L ${x} 380 Z`} fill={['#F2B632', '#FFFFFF', '#E8443A', '#F2B632'][i]} opacity={0.95} />
        ))}
        {/* khán đài gấp bên trái */}
        {Array.from({ length: 6 }).map((_, i) => {
          const v0 = 0.45 + i * 0.09;
          return <polygon key={i} points={Q([[0, v0, 0.05 + i * 0.012], [0, v0, 0.6], [0.035 + i * 0.006, v0 + 0.09, 0.6], [0.035 + i * 0.006, v0 + 0.09, 0.05 + i * 0.012]])} fill={i % 2 ? C.bleach : C.bleachHi} />;
        })}
        {/* bảng rổ bên phải */}
        {(() => {
          const pole = GYM.P(0.93, 1, 0.3);
          const top = GYM.P(0.93, 0.34, 0.3);
          const s = GYM.s(0.3);
          const bx = GYM.P(0.86, 0.38, 0.3);
          return (
            <g>
              <rect x={pole.x - 8 * s} y={top.y} width={16 * s} height={pole.y - top.y} fill="#5A6AA8" />
              <rect x={bx.x - 70 * s} y={bx.y - 50 * s} width={140 * s} height={95 * s} rx={6 * s} fill="#FFFFFF" opacity={0.92} />
              <rect x={bx.x - 30 * s} y={bx.y - 4 * s} width={60 * s} height={40 * s} fill="none" stroke="#E8443A" strokeWidth={5 * s} />
              <ellipse cx={bx.x} cy={bx.y + 52 * s} rx={34 * s} ry={9 * s} fill="none" stroke="#FF7A2A" strokeWidth={6 * s} />
              <path d={`M ${bx.x - 32 * s} ${bx.y + 54 * s} L ${bx.x - 18 * s} ${bx.y + 110 * s} L ${bx.x + 18 * s} ${bx.y + 110 * s} L ${bx.x + 32 * s} ${bx.y + 54 * s}`} fill="none" stroke="#FFFFFF" strokeWidth={2.5 * s} />
            </g>
          );
        })()}
        {/* xe đẩy bóng và bóng lăn trên sàn */}
        {(() => {
          const a = GYM.P(0.12, 1, 0.42);
          const s = GYM.s(0.42);
          return (
            <g>
              <rect x={a.x - 50 * s} y={a.y - 70 * s} width={100 * s} height={60 * s} rx={8 * s} fill="none" stroke="#C9D6E6" strokeWidth={4 * s} />
              {[-30, -5, 20, -18, 8].map((dx, i) => (
                <circle key={i} cx={a.x + dx * s} cy={a.y - (i > 2 ? 72 : 50) * s} r={14 * s} fill="#FF8A3A" />
              ))}
              <circle cx={a.x - 34 * s} cy={a.y} r={6 * s} fill="#3A3A5A" />
              <circle cx={a.x + 34 * s} cy={a.y} r={6 * s} fill="#3A3A5A" />
            </g>
          );
        })()}
        {(() => {
          const a = GYM.P(0.3, 1, 0.82);
          const s = GYM.s(0.82);
          return <circle cx={a.x} cy={a.y - 14 * s} r={14 * s} fill="#FF8A3A" />;
        })()}
        {/* đèn tròn treo cao, nắng xiên từ cửa sổ cao */}
        {[0.25, 0.5, 0.75].map((u) =>
          [0.3, 0.7].map((w) => {
            const a = GYM.P(u, 0.04, w);
            const s = GYM.s(w);
            return (
              <g key={`${u}${w}`}>
                <ellipse cx={a.x} cy={a.y} rx={36 * s} ry={10 * s} fill="#FFF8E6" />
                <Bloom id={`${id}l${u}${w}`} x={a.x} y={a.y + 10 * s} r={140 * s} ry={70 * s} c="#FFF0C8" o={0.6} />
              </g>
            );
          }),
        )}
        {[0, 1, 2, 3].map((i) => (
          <Beam key={i} id={`${id}bm${i}`} points={pts([{ x: 200 + i * 400, y: 200 }, { x: 350 + i * 400, y: 200 }, { x: 520 + i * 480, y: 1200 }, { x: 260 + i * 480, y: 1200 }])} c="#FFF0C8" o={0.18} />
        ))}
        <g style={{ mixBlendMode: 'screen' }}>
          <LampLight id={`${id}sun`} x={960} y={160} rx={900} ry={260} hue="sun" o={0.4} />
        </g>
        <Pool id={`${id}fp`} x={960} y={860} rx={820} ry={200} c="#FFE2A0" o={0.45} />
      </Layer>
    </g>
  );
};

export const SanTapFront: React.FC<SanTapProps> = ({ cam = WIDE, t, id = 'st', noFg, vig = 0.25 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.45}>
        <g filter="url(#blur10)">
          {/* ghế băng và chai nước sát máy, góc dưới trái */}
          <rect x={-340} y={1000} width={760} height={60} rx={20} fill="#3366B4" />
          <rect x={-300} y={1060} width={40} height={260} fill="#24488E" />
          <rect x={240} y={880} width={60} height={130} rx={20} fill="#5CC6E8" />
          <rect x={248} y={860} width={44} height={30} rx={8} fill="#E8443A" />
          <path d="M 1900 1000 Q 2000 900 2180 960 L 2200 1300 L 1880 1300 Z" fill="#E8443A" />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={17} x0={200} y0={200} w={1500} h={700} n={40} o={0.55} />
      <Mist id={`${id}m`} y={520} h={320} c="#BFD8FF" o={0.2} />
    </Layer>
    <Vignette id={`${id}vig`} o={vig} c="#10204A" />
  </g>
);

export const SanTap: React.FC<SanTapProps> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <SanTapBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      <Layer cam={cam}>{p.front}</Layer>
      <SanTapFront {...p} cam={cam} />
    </g>
  );
};
