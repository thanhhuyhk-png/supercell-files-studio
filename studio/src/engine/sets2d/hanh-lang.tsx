import React from 'react';
import { rnd } from '../anim';
import { Dust } from '../light';
import { makeRoom, pts } from '../room';
import { WIDE, Layer, Through, Mark, SetProps, dofCss } from './cam';
import { Bloom, Pool, Beam, Mist, Vignette, LinGrad, LampLight } from './atmo';

// Hành lang trường lúc chiều: phối cảnh một điểm tụ, cuối hành lang là ô cửa sổ lớn có nắng chiều; trái là dãy tủ đồ
// xanh ngọc (đối trọng lạnh cho áo mù tạt của "you"), phải là cửa lớp, bảng tin, bình cứu hoả, vòi nước; sàn bóng
// phản ánh cửa sổ. Một điểm (u ngang 0..1, v dọc 0..1, w sâu 0 ở tường cuối → 1 sát máy) qua HL.P(u, v, w).
// Tỉ lệ đổi theo độ sâu: dùng hallMark(u, w) để có chỗ đứng đúng px/cm.

export const HL = makeRoom({ x: 960, y: 470 }, { x0: 760, x1: 1160, y0: 330, y1: 610 }, 6);
const K_BACK = 280 / 300; // tường cuối cao 280 px = trần 300 cm

/** Chỗ đứng trong hành lang: u 0 (sát tủ trái) .. 1 (sát tường phải), w độ sâu (0.5 giữa, 0.8 gần máy). */
export const hallMark = (u: number, w: number): Mark => {
  const p = HL.P(u, 1, w);
  return { x: p.x, y: p.y, k: K_BACK * HL.s(w) };
};

export const HANH_LANG = {
  bounds: { x0: -300, x1: 2220, y0: -200, y1: 1280 },
  marks: {
    /** giữa hành lang, trung cảnh (k ≈ 2,0) */
    mid: hallMark(0.5, 0.72),
    /** trước tủ đồ trái */
    lockers: hallMark(0.2, 0.74),
    /** trước cửa lớp phải */
    door: hallMark(0.8, 0.72),
    /** xa, gần cửa sổ cuối (người tí hon đi lại) */
    far: hallMark(0.5, 0.35),
  },
};

const C = {
  ceil: '#FFF3DA', ceilEdge: '#F4DDB2', wallL: '#F3D7A6', wallR: '#F8E2B8', back: '#FBEACB', floorFar: '#F7D9A4', floorNear: '#E9B77C',
  locker: '#3A9E9C', lockerHi: '#5CC6BE', lockerLo: '#2A7A80', stripe: '#F2B632', door: '#E5884C', doorHi: '#F2A468', glass: '#FFF6DE',
  ink: '#6A4A3A',
};

const quad = (a: [number, number, number][]) => HL.Q(a);

const Lockers: React.FC = () => {
  const out: React.ReactNode[] = [];
  const n = 14;
  for (let i = 0; i < n; i++) {
    const w0 = 0.04 + (i / n) * 0.94;
    const w1 = w0 + 0.94 / n - 0.004;
    const c = i % 5 === 3 ? '#E9A93A' : C.locker; // một tủ mù tạt lẻ màu: tủ của "you"
    out.push(<polygon key={`b${i}`} points={quad([[0, 0.36, w0], [0, 0.36, w1], [0, 0.97, w1], [0, 0.97, w0]])} fill={c} />);
    out.push(<polygon key={`h${i}`} points={quad([[0, 0.36, w0], [0, 0.36, w1], [0, 0.39, w1], [0, 0.39, w0]])} fill={i % 5 === 3 ? '#F7C860' : C.lockerHi} />);
    // khe thông gió và tay nắm
    for (let k = 0; k < 3; k++) {
      const v = 0.43 + k * 0.025;
      out.push(<polygon key={`v${i}-${k}`} points={quad([[0, v, w0 + 0.012], [0, v, w1 - 0.012], [0, v + 0.008, w1 - 0.012], [0, v + 0.008, w0 + 0.012]])} fill={C.lockerLo} />);
    }
    const h = HL.P(0, 0.62, w1 - 0.01);
    const hs = HL.s(w1);
    out.push(<rect key={`k${i}`} x={h.x - 2 * hs} y={h.y} width={4 * hs} height={22 * hs} rx={2 * hs} fill="#E8EEF0" />);
    // giấy dán trên vài tủ
    if (rnd(7, i) > 0.62) {
      out.push(<polygon key={`s${i}`} points={quad([[0, 0.5, w0 + 0.02], [0, 0.5, w1 - 0.02], [0, 0.56, w1 - 0.02], [0, 0.56, w0 + 0.02]])} fill={['#FF8A8A', '#FFE07A', '#9AD7FF'][i % 3]} opacity={0.95} />);
    }
  }
  return <g>{out}</g>;
};

const RightWall: React.FC = () => {
  const out: React.ReactNode[] = [];
  // hai cửa lớp có ô kính sáng
  [0.18, 0.62].forEach((wa, i) => {
    const wb = wa + 0.14;
    out.push(<polygon key={`df${i}`} points={quad([[1, 0.3, wa - 0.01], [1, 0.3, wb + 0.01], [1, 1, wb + 0.01], [1, 1, wa - 0.01]])} fill="#C96A3A" />);
    out.push(<polygon key={`d${i}`} points={quad([[1, 0.33, wa], [1, 0.33, wb], [1, 1, wb], [1, 1, wa]])} fill={C.door} />);
    out.push(<polygon key={`g${i}`} points={quad([[1, 0.38, wa + 0.025], [1, 0.38, wb - 0.025], [1, 0.58, wb - 0.025], [1, 0.58, wa + 0.025]])} fill={C.glass} />);
    const k = HL.P(1, 0.66, wa + 0.02);
    out.push(<circle key={`k${i}`} cx={k.x} cy={k.y} r={6 * HL.s(wa)} fill="#FFE2A0" />);
    // biển số phòng
    out.push(<polygon key={`n${i}`} points={quad([[1, 0.24, wa + 0.03], [1, 0.24, wb - 0.03], [1, 0.29, wb - 0.03], [1, 0.29, wa + 0.03]])} fill="#2E6E8E" />);
  });
  // bảng tin với giấy màu
  out.push(<polygon key="bb" points={quad([[1, 0.34, 0.37], [1, 0.34, 0.56], [1, 0.62, 0.56], [1, 0.62, 0.37]])} fill="#D9A15A" />);
  out.push(<polygon key="bbi" points={quad([[1, 0.36, 0.375], [1, 0.36, 0.555], [1, 0.6, 0.555], [1, 0.6, 0.375]])} fill="#E8B872" />);
  const papers: [number, number, number, number, string][] = [
    [0.38, 0.39, 0.42, 0.47, '#FFFFFF'], [0.43, 0.37, 0.47, 0.44, '#FF9A8A'], [0.48, 0.4, 0.53, 0.5, '#9AD7FF'], [0.395, 0.5, 0.44, 0.58, '#FFE07A'], [0.46, 0.48, 0.5, 0.57, '#B8F0C0'], [0.51, 0.52, 0.545, 0.59, '#FFFFFF'],
  ];
  papers.forEach(([w0, v0, w1, v1, c], i) => out.push(<polygon key={`p${i}`} points={quad([[1, v0, w0], [1, v0, w1], [1, v1, w1], [1, v1, w0]])} fill={c} />));
  // tủ cúp kính gần máy
  out.push(<polygon key="tc" points={quad([[1, 0.34, 0.84], [1, 0.34, 0.99], [1, 0.8, 0.99], [1, 0.8, 0.84]])} fill="#8A5A3A" />);
  out.push(<polygon key="tcg" points={quad([[1, 0.36, 0.85], [1, 0.36, 0.98], [1, 0.78, 0.98], [1, 0.78, 0.85]])} fill="#BFE6F0" opacity={0.85} />);
  [0.5, 0.64].forEach((v, j) => out.push(<polygon key={`tcs${j}`} points={quad([[1, v, 0.85], [1, v, 0.98], [1, v + 0.01, 0.98], [1, v + 0.01, 0.85]])} fill="#8A5A3A" />));
  [[0.87, 0.5], [0.92, 0.5], [0.89, 0.64], [0.95, 0.64]].forEach(([w, v], j) => {
    const a = HL.P(1, v, w);
    const s = HL.s(w);
    out.push(
      <g key={`tr${j}`}>
        <path d={`M ${a.x - 10 * s} ${a.y - 34 * s} L ${a.x + 10 * s} ${a.y - 34 * s} Q ${a.x + 9 * s} ${a.y - 16 * s} ${a.x} ${a.y - 12 * s} Q ${a.x - 9 * s} ${a.y - 16 * s} ${a.x - 10 * s} ${a.y - 34 * s} Z`} fill="#F2C23A" />
        <rect x={a.x - 6 * s} y={a.y - 10 * s} width={12 * s} height={10 * s} fill="#C9952E" />
      </g>,
    );
  });
  // bình cứu hoả và vòi nước
  const fe = HL.P(1, 0.86, 0.79);
  const sf = HL.s(0.79);
  out.push(
    <g key="fe">
      <rect x={fe.x - 9 * sf} y={fe.y - 40 * sf} width={18 * sf} height={44 * sf} rx={8 * sf} fill="#E8443A" />
      <rect x={fe.x - 5 * sf} y={fe.y - 48 * sf} width={10 * sf} height={10 * sf} rx={3 * sf} fill="#3A3A4A" />
    </g>,
  );
  out.push(<polygon key="wf" points={quad([[1, 0.66, 0.06], [1, 0.66, 0.13], [1, 0.76, 0.13], [1, 0.76, 0.06]])} fill="#C9D6DE" />);
  return <g>{out}</g>;
};

const Ceiling: React.FC = () => {
  const out: React.ReactNode[] = [];
  for (let i = 0; i < 6; i++) {
    const w0 = 0.08 + i * 0.16;
    out.push(<polygon key={`l${i}`} points={quad([[0.36, 0, w0], [0.64, 0, w0], [0.64, 0, w0 + 0.05], [0.36, 0, w0 + 0.05]])} fill="#FFFBEE" />);
  }
  return <g>{out}</g>;
};

export type HanhLangProps = SetProps & { /** 0 nắng chiều ấm, 1 nắng lạnh hơn (đèn trần) */ cool?: number };

export const HanhLangBack: React.FC<HanhLangProps> = ({ cam = WIDE, t, id = 'hl', dofK = 1 }) => {
  const R = HL;
  const back = R.back;
  return (
    <g style={dofCss(cam, dofK)}>
      <Layer cam={cam}>
        <defs>
          <LinGrad id={`${id}fl`} stops={[[0, C.floorFar], [1, C.floorNear]]} />
          <LinGrad id={`${id}sky`} stops={[[0, '#8FD0EE'], [0.6, '#FFE7B0'], [1, '#FFC88A']]} />
          <LinGrad id={`${id}refl`} stops={[[0, '#FFF6DA', 0.85], [1, '#FFF6DA', 0]]} />
          <clipPath id={`${id}win`}>
            <rect x={820} y={360} width={280} height={190} rx={4} />
          </clipPath>
        </defs>
        {/* trần, tường trái, tường phải, sàn, tường cuối */}
        <polygon points={quad([[0, 0, 0], [1, 0, 0], [1, 0, 1.1], [0, 0, 1.1]])} fill={C.ceil} />
        <polygon points={quad([[0, 0, 0], [0, 0, 1.1], [0, 1, 1.1], [0, 1, 0]])} fill={C.wallL} />
        <polygon points={quad([[1, 0, 0], [1, 0, 1.1], [1, 1, 1.1], [1, 1, 0]])} fill={C.wallR} />
        <polygon points={quad([[0, 1, 0], [1, 1, 0], [1, 1, 1.1], [0, 1, 1.1]])} fill={`url(#${id}fl)`} />
        {/* gạch sàn: hàng ngang theo độ sâu, đường dọc tụ về điểm */}
        {Array.from({ length: 12 }).map((_, i) => (
          <polygon key={`fr${i}`} points={quad([[0, 1, i * 0.1], [1, 1, i * 0.1], [1, 1, i * 0.1 + 0.004], [0, 1, i * 0.1 + 0.004]])} fill="#D9A262" opacity={0.5} />
        ))}
        {[0.25, 0.5, 0.75].map((u) => (
          <polygon key={`fc${u}`} points={quad([[u - 0.003, 1, 0], [u + 0.003, 1, 0], [u + 0.003, 1, 1.1], [u - 0.003, 1, 1.1]])} fill="#D9A262" opacity={0.4} />
        ))}
        {/* vạch sơn mù tạt chạy dọc hai tường, chân tường */}
        <polygon points={quad([[0, 0.3, 0], [0, 0.3, 1.1], [0, 0.33, 1.1], [0, 0.33, 0]])} fill={C.stripe} />
        <polygon points={quad([[1, 0.3, 0], [1, 0.3, 1.1], [1, 0.33, 1.1], [1, 0.33, 0]])} fill={C.stripe} />
        <polygon points={quad([[1, 0.96, 0], [1, 0.96, 1.1], [1, 1, 1.1], [1, 1, 0]])} fill="#D99A50" />
        <LinGrad id={`${id}shL`} h stops={[[0, '#B8703A', 0.32], [1, '#B8703A', 0]]} x1={0} x2={1} />
        <LinGrad id={`${id}shR`} h stops={[[0, '#B8703A', 0], [1, '#B8703A', 0.28]]} x1={0} x2={1} />
        <LinGrad id={`${id}shC`} stops={[[0, '#C9884A', 0.3], [1, '#C9884A', 0]]} />
        <rect x={-300} y={-200} width={1060} height={1480} fill={`url(#${id}shL)`} />
        <rect x={1160} y={-200} width={1060} height={1480} fill={`url(#${id}shR)`} />
        <rect x={-300} y={-200} width={2520} height={530} fill={`url(#${id}shC)`} />
        <rect x={back.x0} y={back.y0} width={back.x1 - back.x0} height={back.y1 - back.y0} fill={C.back} />
        {/* cửa sổ cuối: trời, cây xa, trôi chậm */}
        <g clipPath={`url(#${id}win)`}>
          <Through cam={cam} p={0.3}>
            <rect x={780} y={330} width={360} height={260} fill={`url(#${id}sky)`} />
            <circle cx={1010} cy={470} r={34} fill="#FFF8DC" />
            {[860, 930, 1070].map((x, i) => (
              <ellipse key={x} cx={x} cy={540 - i * 6} rx={50 + i * 8} ry={44} fill={['#7CC07A', '#5FAE7A', '#8AC87A'][i]} />
            ))}
            <rect x={780} y={540} width={360} height={30} fill="#9ACB7A" />
          </Through>
        </g>
        <rect x={812} y={352} width={296} height={206} rx={8} fill="none" stroke="#FFFFFF" strokeWidth={10} />
        <path d="M 960 356 L 960 554 M 816 450 L 1104 450" stroke="#FFFFFF" strokeWidth={6} />
        <Ceiling />
        <Lockers />
        <RightWall />
        {(() => {
          const e = HL.P(0.5, 0.05, 0.55);
          const s = HL.s(0.55);
          return (
            <g>
              <rect x={e.x - 34 * s} y={e.y} width={68 * s} height={22 * s} rx={4 * s} fill="#2EB872" />
              <rect x={e.x - 26 * s} y={e.y + 6 * s} width={52 * s} height={10 * s} rx={3 * s} fill="#E8FFF0" opacity={0.85} />
            </g>
          );
        })()}
        {(() => {
          const c = HL.P(0, 0.2, 0.62);
          const s = HL.s(0.62);
          return (
            <g>
              <ellipse cx={c.x} cy={c.y} rx={16 * s} ry={22 * s} fill="#FFFFFF" />
              <ellipse cx={c.x} cy={c.y} rx={16 * s} ry={22 * s} fill="none" stroke={C.ink} strokeWidth={3 * s} />
              <path d={`M ${c.x} ${c.y} L ${c.x} ${c.y - 14 * s} M ${c.x} ${c.y} L ${c.x + 6 * s} ${c.y + 6 * s}`} stroke={C.ink} strokeWidth={2.4 * s} />
            </g>
          );
        })()}
        {/* nắng chiều: phản chiếu cửa sổ trên sàn bóng, vệt nắng, quầng */}
        <polygon points={quad([[0.12, 1, 0], [0.88, 1, 0], [0.98, 1, 0.9], [0.02, 1, 0.9]])} fill={`url(#${id}refl)`} opacity={0.55} style={{ mixBlendMode: 'screen' }} />
        <Beam id={`${id}b1`} points={pts([HL.P(0.08, 0.05, 0), HL.P(0.35, 0.05, 0), HL.P(0.55, 1, 0.75), HL.P(0.2, 1, 0.75)])} c="#FFF0C4" o={0.4} />
        <Beam id={`${id}b2`} points={pts([HL.P(0.55, 0.05, 0), HL.P(0.8, 0.05, 0), HL.P(0.98, 1, 0.6), HL.P(0.7, 1, 0.6)])} c="#FFF0C4" o={0.3} />
        <g style={{ mixBlendMode: 'screen' }}>
          <LampLight id={`${id}sun`} x={960} y={450} rx={460} ry={380} hue="sun" o={0.6} />
        </g>
        {[0.08, 0.24, 0.4, 0.56, 0.72, 0.88].map((w, i) => {
          const p = HL.P(0.5, 0, w + 0.025);
          return <Bloom key={w} id={`${id}cl${i}`} x={p.x} y={p.y + 8 * HL.s(w)} r={90 * HL.s(w)} ry={40 * HL.s(w)} c="#FFF6D8" o={0.45} />;
        })}
        <Pool id={`${id}pool`} x={960} y={HL.P(0.5, 1, 0.55).y} rx={520} ry={70} c="#FFE6A8" o={0.4} />
      </Layer>
    </g>
  );
};

/** Tiền cảnh và khí: mép cửa tủ mở sát máy bên trái, ba lô treo; bụi trong nắng; sương ấm; tối góc nhẹ. */
export const HanhLangFront: React.FC<HanhLangProps> = ({ cam = WIDE, t, id = 'hl', noFg, vig = 0.22 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.4}>
        <g filter="url(#blur10)">
          <path d="M -320 -220 L -60 -120 L -60 1300 L -320 1300 Z" fill="#2E8C8A" />
          <path d="M -60 -120 L -30 -110 L -30 1300 L -60 1300 Z" fill="#5CC6BE" />
          <ellipse cx={2150} cy={980} rx={190} ry={260} fill="#E2603E" />
          <rect x={2060} y={860} width={70} height={140} rx={20} fill="#B8442A" />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={13} x0={760} y0={330} w={420} h={520} n={34} o={0.7} />
      <Mist id={`${id}m`} y={600} h={300} c="#FFE9C0" o={0.25} />
    </Layer>
    <Vignette id={`${id}vig`} o={vig} c="#8A4A30" />
  </g>
);

export const HanhLang: React.FC<HanhLangProps> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <HanhLangBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      <Layer cam={cam}>{p.front}</Layer>
      <HanhLangFront {...p} cam={cam} />
    </g>
  );
};
