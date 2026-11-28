import React from 'react';
import { Dust } from '../light';
import { WIDE, Layer, Mark, SetProps, dofCss, cmY } from './cam';
import { Bloom, Pool, Beam, Mist, Vignette, LinGrad, LampLight, mixHex } from './atmo';

// Khung cửa gỗ có vạch bút chì đo chiều cao qua các năm (gieo S11, gặt S35). Bối cảnh cận: khung cửa đứng giữa,
// tường hai bên, qua ô cửa là hành lang tối. `night` 1 = đêm, ánh bếp vàng hắt từ phải vào (S35); 0 = ban ngày.
// Vạch bút chì ở đúng cmY(marks.door, cm): người đứng ở marks.door cao X cm thì đỉnh đầu ngang vạch X.
// k = 4,4 px/cm (khung cửa 210 cm gần kín khung hình), sàn y 1010.

const K = 4.4;
const DOOR: Mark = { x: 900, y: 1010, k: K };
export type PencilMark = { cm: number; label?: string; o?: number; c?: string; /** nhãn bên trái thanh gỗ */ left?: boolean };

export const KHUNG_CUA = {
  k: K,
  bounds: { x0: -320, x1: 2240, y0: -200, y1: 1280 },
  marks: {
    /** đứng tựa trong khung cửa (lưng vào cạnh phải khung) */
    door: DOOR,
    /** đứng cạnh khung phía bếp (phải) */
    side: { x: 1460, y: 1010, k: K } as Mark,
  },
  /** cạnh khung nơi kẻ vạch: x mép trái của thanh gỗ phải */
  jamb: { x: 1100, w: 70 },
  /** vạch cũ của gia đình (con lớn dần), dùng làm mặc định */
  family: [
    { cm: 92, label: '4' },
    { cm: 110, label: '6' },
    { cm: 124, label: '8' },
    { cm: 139, label: '10' },
    { cm: 150, label: '12' },
    { cm: 156, label: 'NOW' },
    { cm: 160, label: 'MOM', c: '#C0306A', left: true },
  ] as PencilMark[],
};

export type KhungCuaProps = SetProps & { night?: number; marks?: PencilMark[] };

export const KhungCuaBack: React.FC<KhungCuaProps> = ({ cam = WIDE, t, id = 'kc', dofK = 0, night = 1, marks = KHUNG_CUA.family }) => {
  const n = night;
  const F = DOOR.y;
  const J = KHUNG_CUA.jamb;
  const topY = cmY(DOOR, 212);
  const wall = mixHex('#F6E2BC', '#4A4C96', n);
  const wall2 = mixHex('#EDD3A6', '#3C4088', n);
  const wood = mixHex('#E6A05E', '#B0706A', n);
  const woodHi = mixHex('#F4BE80', '#E0A080', n);
  const ink = mixHex('#5A3A2A', '#2A1A3A', n);
  return (
    <g style={dofCss(cam, dofK)}>
      <Layer cam={cam}>
        <defs>
          <LinGrad id={`${id}w`} stops={[[0, wall2], [1, wall]]} />
          <LinGrad id={`${id}hall`} stops={[[0, mixHex('#E8D0A8', '#262A6A', n)], [1, mixHex('#D8B890', '#343880', n)]]} />
          <LinGrad id={`${id}jam`} h stops={[[0, wood], [0.5, woodHi], [1, wood]]} />
        </defs>
        <rect x={-320} y={-200} width={2560} height={F + 200} fill={`url(#${id}w)`} />
        <rect x={-320} y={F} width={2560} height={300} fill={mixHex('#E2B47A', '#3A3A7E', n)} />
        {Array.from({ length: 8 }).map((_, i) => (
          <rect key={i} x={-320} y={F + 14 + i * 34} width={2560} height={3} fill={mixHex('#C98A50', '#2E2E6A', n)} opacity={0.5} />
        ))}
        {/* ô cửa: hành lang tối phía sau, một khung ảnh, một vệt sáng cửa phòng xa */}
        <rect x={720} y={topY} width={J.x - 720} height={F - topY} fill={`url(#${id}hall)`} />
        <rect x={780} y={cmY(DOOR, 150)} width={90} height={110} rx={4} fill={mixHex('#C98A5A', '#5A4E9A', n)} />
        <rect x={792} y={cmY(DOOR, 150) + 12} width={66} height={86} fill={mixHex('#9AD7FF', '#7A88D0', n)} />
        <rect x={1000} y={cmY(DOOR, 200)} width={26} height={F - cmY(DOOR, 200)} fill={mixHex('#FFF0C8', '#9A96E8', n)} opacity={0.45} filter="url(#blur6)" />
        {/* chân tường, công tắc, ổ điện */}
        <rect x={-320} y={F - 40} width={1040} height={40} fill={mixHex('#FFFFFF', '#6A6AB0', n)} />
        <rect x={J.x + J.w} y={F - 40} width={1200} height={40} fill={mixHex('#FFFFFF', '#6A6AB0', n)} />
        <rect x={1240} y={cmY(DOOR, 120)} width={44} height={70} rx={6} fill={mixHex('#FFFFFF', '#8A8AD0', n)} />
        <rect x={1254} y={cmY(DOOR, 120) + 22} width={16} height={26} rx={4} fill={mixHex('#E0E0E0', '#6A6AB0', n)} />
        {/* khung cửa gỗ: hai thanh đứng, thanh ngang */}
        <rect x={650} y={topY - 60} width={J.x + J.w - 650} height={60} fill={wood} />
        <rect x={650} y={topY - 60} width={J.x + J.w - 650} height={10} fill={woodHi} />
        <rect x={650} y={topY - 60} width={J.w} height={F - topY + 60} fill={`url(#${id}jam)`} />
        <rect x={J.x} y={topY - 60} width={J.w} height={F - topY + 60} fill={`url(#${id}jam)`} />
        <rect x={J.x + J.w - 8} y={topY - 60} width={8} height={F - topY + 60} fill={ink} opacity={0.18} />
        {/* vạch bút chì */}
        {marks.map((m, i) => {
          const y = cmY(DOOR, m.cm);
          return (
            <g key={i} opacity={m.o ?? 1}>
              <path d={`M ${J.x + 6} ${y} L ${J.x + J.w - 4} ${y}`} stroke={m.c ?? ink} strokeWidth={3.2} strokeLinecap="round" />
              {m.label ? (
                <text x={m.left ? J.x - 8 : J.x + J.w + 10} y={y + 7} textAnchor={m.left ? 'end' : 'start'} fontFamily="Patrick Hand" fontSize={24} fill={m.c ?? ink}>
                  {m.label}
                </text>
              ) : null}
            </g>
          );
        })}
        {/* ảnh gia đình và lịch trên tường phải, cây bên trái */}
        <rect x={1420} y={cmY(DOOR, 185)} width={200} height={150} rx={6} fill={mixHex('#C98A5A', '#7A5A9A', n)} />
        <rect x={1434} y={cmY(DOOR, 185) + 14} width={172} height={122} fill={mixHex('#FFE6B0', '#C0A0D8', n)} />
        <circle cx={1490} cy={cmY(DOOR, 185) + 70} r={26} fill={mixHex('#E9A93A', '#D0905A', n)} />
        <circle cx={1550} cy={cmY(DOOR, 185) + 62} r={30} fill={mixHex('#4F8C88', '#6A9AA8', n)} />
        <rect x={1700} y={cmY(DOOR, 175)} width={150} height={190} rx={6} fill={mixHex('#FFFFFF', '#9A9AD8', n)} />
        <rect x={1700} y={cmY(DOOR, 175)} width={150} height={44} rx={6} fill={mixHex('#E9644A', '#E0607A', n)} />
        <rect x={300} y={F - 200} width={110} height={160} rx={20} fill={mixHex('#E5884C', '#C0607E', n)} />
        {[-2, -1, 0, 1, 2].map((k) => (
          <ellipse key={k} cx={355 + k * 30} cy={F - 290 - Math.abs(k) * -20} rx={28} ry={86} transform={`rotate(${k * 16} 355 ${F - 200})`} fill={mixHex('#4CA86A', '#3E8A8A', n)} />
        ))}
        {/* ánh sáng: ngày = nắng dịu từ trái; đêm = ánh bếp vàng hắt từ phải, vệt sáng trên sàn và cạnh khung */}
        {n < 1 ? (
          <g opacity={1 - n} style={{ mixBlendMode: 'screen' }}>
            <LampLight id={`${id}day`} x={300} y={300} rx={900} ry={700} hue="sun" o={0.5} />
          </g>
        ) : null}
        {n > 0 ? (
          <g opacity={n}>
            <Beam id={`${id}kb`} points={`2240,${cmY(DOOR, 200)} 2240,${F} 900,${F + 260} 1180,${cmY(DOOR, 170)}`} c="#FFC870" o={0.3} x1={1} y1={0} x2={0} y2={0} blur={16} />
            <g style={{ mixBlendMode: 'screen' }}>
              <LampLight id={`${id}kl`} x={1900} y={cmY(DOOR, 110)} rx={900} ry={700} hue="warm" o={0.8} />
              <LampLight id={`${id}pk`} x={300} y={cmY(DOOR, 160)} rx={500} ry={420} hue="pink" o={0.3} />
            </g>
            <Pool id={`${id}fp`} x={1400} y={F + 60} rx={700} ry={90} c="#FFC870" o={0.55} />
            <Bloom id={`${id}jb`} x={J.x + J.w} y={cmY(DOOR, 120)} r={140} ry={520} c="#FFD490" o={0.35} />
          </g>
        ) : null}
      </Layer>
    </g>
  );
};

export const KhungCuaFront: React.FC<KhungCuaProps> = ({ cam = WIDE, t, id = 'kc', night = 1, noFg, vig = 0.25 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.4}>
        <g filter="url(#blur10)">
          <rect x={-360} y={-200} width={260} height={1500} fill={mixHex('#E6A05E', '#5A4E9A', night)} />
          <rect x={-120} y={-200} width={30} height={1500} fill={mixHex('#F4BE80', '#7A6AB0', night)} />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={37} x0={1100} y0={300} w={800} h={600} n={26} o={0.6} />
      <Mist id={`${id}m`} y={900} h={260} c={mixHex('#FFE9C0', '#8A80D8', night)} o={0.18} />
    </Layer>
    <Vignette id={`${id}vig`} o={vig} c={mixHex('#8A5A30', '#1E1450', night)} />
  </g>
);

export const KhungCua: React.FC<KhungCuaProps> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <KhungCuaBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      <Layer cam={cam}>{p.front}</Layer>
      <KhungCuaFront {...p} cam={cam} />
    </g>
  );
};
