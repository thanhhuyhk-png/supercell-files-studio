import React from 'react';
import { Dust } from '../light';
import { makeRoom, pts } from '../room';
import { WIDE, Layer, Through, Mark, SetProps, dofCss, Cam } from './cam';
import { Bloom, Pool, Beam, Mist, Vignette, LinGrad, LampLight, mixHex, Wash } from './atmo';

// Nhà ăn trường. Phối cảnh một điểm: tường sau có dãy cửa sổ dài nắng trưa, quầy thức ăn bên trái, ba hàng bàn dài
// song song tường sau (w 0.25, 0.5, 0.78). `cold` 0 = ấm, náo nhiệt (cờ dây, đèn ấm, nắng); 1 = "goes quiet": lạnh
// xanh ngọc nhạt, đèn huỳnh quang, nắng tắt (vẫn sáng vừa, không chìm đen). Trộn trơn được theo khung.
// Người ngồi sau hàng bàn gần nhất (children) bị mép bàn che; người đứng trước bàn để ở `front`.

export const NA = makeRoom({ x: 960, y: 420 }, { x0: 230, x1: 1690, y0: 170, y1: 620 }, 4.3);
const K_BACK = 450 / 400; // tường sau cao 450 px = 400 cm

export const cafMark = (u: number, w: number): Mark => {
  const p = NA.P(u, 1, w);
  return { x: p.x, y: p.y, k: K_BACK * NA.s(w) };
};
export const NA_ROWS = [0.22, 0.5, 0.78];
const TABLE_CM = 74;

export const NHA_AN = {
  bounds: { x0: -320, x1: 2240, y0: -200, y1: 1280 },
  rows: NA_ROWS,
  marks: {
    /** ngồi sau bàn gần (giữa, trái, phải): người ngồi, hông ở cm 45 */
    seat: cafMark(0.5, NA_ROWS[2] - 0.035),
    seatL: cafMark(0.33, NA_ROWS[2] - 0.035),
    seatR: cafMark(0.67, NA_ROWS[2] - 0.035),
    /** đứng ở lối đi trước bàn gần (S22 bước vào) */
    aisle: cafMark(0.5, 0.92),
    /** ngồi sau bàn giữa */
    seatMid: cafMark(0.5, NA_ROWS[1] - 0.035),
  },
  /** y mặt bàn của hàng r tại u */
  tableTopY: (r: number, u = 0.5) => cafMark(u, NA_ROWS[r]).y - TABLE_CM * cafMark(u, NA_ROWS[r]).k,
};

const W = { wall: '#FBE3B4', side: '#F6D49C', floor: '#F2C98E', floorLine: '#E2A866', table: '#F28C5A', tableTop: '#FFB27A', bench: '#3EA6A0', ceil: '#FFF1D2' };
const CO = { wall: '#C9E4E8', side: '#B4D6DE', floor: '#A9CCD6', floorLine: '#8EB6C4', table: '#7FA6C4', tableTop: '#A8C8DE', bench: '#5E94A8', ceil: '#DCEEF0' };
const mixP = (u: number) => Object.fromEntries(Object.keys(W).map((k) => [k, mixHex(W[k as keyof typeof W], CO[k as keyof typeof W], u)])) as typeof W;

const Tables: React.FC<{ rows: number[]; u: number }> = ({ rows, u }) => {
  const P = mixP(u);
  return (
    <g>
      {rows.map((r) => {
        const w = NA_ROWS[r];
        const segs = [
          [0.08, 0.42],
          [0.58, 0.92],
        ];
        return (
          <g key={r}>
            {segs.map(([a, b], j) => {
              const m0 = cafMark(a, w);
              const k = m0.k;
              const top = (x: number) => NA.P(x, 1, w).y - TABLE_CM * k;
              const L = NA.P(a, 1, w).x;
              const R = NA.P(b, 1, w).x;
              const y = top(a);
              const depth = 22 * k;
              const bench = NA.P(a, 1, w + 0.05).y - 45 * cafMark(a, w + 0.05).k;
              return (
                <g key={j}>
                  <ellipse cx={(L + R) / 2} cy={NA.P(0.5, 1, w).y + 4} rx={(R - L) * 0.55} ry={10 * k} fill="#6A4A80" opacity={0.18} filter="url(#blur6)" />
                  {/* bench in front */}
                  <rect x={L + 10 * k} y={bench} width={R - L - 20 * k} height={8 * k} rx={3 * k} fill={P.bench} />
                  {[L + 30 * k, R - 34 * k].map((x) => (
                    <rect key={x} x={x} y={bench + 8 * k} width={5 * k} height={NA.P(a, 1, w + 0.05).y - bench - 8 * k} fill={mixHex(P.bench, '#1E4A5A', 0.4)} />
                  ))}
                  <polygon points={pts([{ x: L + 8 * k, y: y - depth }, { x: R - 8 * k, y: y - depth }, { x: R, y }, { x: L, y }])} fill={P.tableTop} />
                  <rect x={L} y={y} width={R - L} height={7 * k} rx={2 * k} fill={P.table} />
                  {[L + 14 * k, R - 18 * k].map((x) => (
                    <rect key={x} x={x} y={y + 7 * k} width={4 * k} height={TABLE_CM * k - 7 * k} fill={mixHex(P.table, '#5A2A3A', 0.35)} />
                  ))}
                  {/* khay và hộp sữa trên bàn xa */}
                  {r < 2
                    ? Array.from({ length: 4 }).map((_, i) => {
                        const x = L + (R - L) * (0.15 + i * 0.22);
                        return (
                          <g key={i}>
                            <rect x={x - 14 * k} y={y - 12 * k} width={28 * k} height={6 * k} rx={2 * k} fill={['#FFF4E0', '#9AD7FF', '#FFE07A', '#FF9A8A'][(i + r) % 4]} />
                            <rect x={x + 6 * k} y={y - 22 * k} width={7 * k} height={11 * k} fill="#FFFFFF" />
                          </g>
                        );
                      })
                    : null}
                </g>
              );
            })}
          </g>
        );
      })}
    </g>
  );
};

export type NhaAnProps = SetProps & { cold?: number };

export const NhaAnBack: React.FC<NhaAnProps & { rows?: number[] }> = ({ cam = WIDE, t, id = 'na', dofK = 1, cold = 0, rows = [0, 1] }) => {
  const P = mixP(cold);
  const Q = NA.Q;
  const b = NA.back;
  const warm = 1 - cold;
  return (
    <g style={dofCss(cam, dofK)}>
      <Layer cam={cam}>
        <defs>
          <LinGrad id={`${id}sky`} stops={[[0, mixHex('#7CC8F0', '#9CB8C8', cold)], [1, mixHex('#FFF0C8', '#D8E6EA', cold)]]} />
          <LinGrad id={`${id}fl`} stops={[[0, P.floor], [1, mixHex(P.floor, '#C97A4A', 0.25 * warm)]]} />
          <clipPath id={`${id}win`}>
            {[0, 1, 2, 3].map((i) => (
              <rect key={i} x={420 + i * 280} y={240} width={240} height={200} rx={6} />
            ))}
          </clipPath>
        </defs>
        <polygon points={Q([[0, 0, 0], [1, 0, 0], [1, 0, 1.1], [0, 0, 1.1]])} fill={P.ceil} />
        <polygon points={Q([[0, 0, 0], [0, 0, 1.1], [0, 1, 1.1], [0, 1, 0]])} fill={P.side} />
        <polygon points={Q([[1, 0, 0], [1, 0, 1.1], [1, 1, 1.1], [1, 1, 0]])} fill={P.side} />
        <polygon points={Q([[0, 1, 0], [1, 1, 0], [1, 1, 1.1], [0, 1, 1.1]])} fill={`url(#${id}fl)`} />
        {/* sàn ca rô lớn */}
        {Array.from({ length: 11 }).map((_, i) => (
          <polygon key={`r${i}`} points={Q([[0, 1, i * 0.1], [1, 1, i * 0.1], [1, 1, i * 0.1 + 0.003], [0, 1, i * 0.1 + 0.003]])} fill={P.floorLine} opacity={0.55} />
        ))}
        {Array.from({ length: 9 }).map((_, i) => (
          <polygon key={`c${i}`} points={Q([[0.1 + i * 0.1 - 0.002, 1, 0], [0.1 + i * 0.1 + 0.002, 1, 0], [0.1 + i * 0.1 + 0.002, 1, 1.1], [0.1 + i * 0.1 - 0.002, 1, 1.1]])} fill={P.floorLine} opacity={0.45} />
        ))}
        <rect x={b.x0} y={b.y0} width={b.x1 - b.x0} height={b.y1 - b.y0} fill={P.wall} />
        {/* ốp chân tường xanh ngọc */}
        <rect x={b.x0} y={520} width={b.x1 - b.x0} height={100} fill={mixHex('#3EA6A0', '#6E9EAE', cold)} />
        <rect x={b.x0} y={516} width={b.x1 - b.x0} height={8} fill={mixHex('#F2B632', '#A8C0C8', cold)} />
        {/* cửa sổ dài: trời, cây sân trường */}
        <g clipPath={`url(#${id}win)`}>
          <Through cam={cam} p={0.35}>
            <rect x={300} y={200} width={1320} height={300} fill={`url(#${id}sky)`} />
            {[460, 600, 780, 980, 1150, 1330, 1480].map((x, i) => (
              <ellipse key={x} cx={x} cy={420 - (i % 2) * 18} rx={90} ry={70} fill={mixHex(['#6DBA6E', '#58A86E', '#82C46E'][i % 3], '#7AA0A0', cold)} />
            ))}
            <rect x={300} y={430} width={1320} height={40} fill={mixHex('#9ACB7A', '#9AB4B0', cold)} />
          </Through>
        </g>
        {[0, 1, 2, 3].map((i) => (
          <g key={i}>
            <rect x={414 + i * 280} y={234} width={252} height={212} rx={8} fill="none" stroke="#FFFFFF" strokeWidth={10} />
            <path d={`M ${540 + i * 280} 238 L ${540 + i * 280} 442`} stroke="#FFFFFF" strokeWidth={6} />
          </g>
        ))}
        {/* bảng thực đơn, đồng hồ, áp phích */}
        <rect x={262} y={250} width={130} height={170} rx={8} fill={mixHex('#2E6E5E', '#4A6E7A', cold)} />
        <text x={327} y={286} textAnchor="middle" fontFamily="Patrick Hand" fontSize={28} fill="#FFF6DA">
          LUNCH
        </text>
        {[0, 1, 2, 3].map((i) => (
          <rect key={i} x={282} y={304 + i * 26} width={60 + (i % 2) * 28} height={8} rx={4} fill="#FFF6DA" opacity={0.7} />
        ))}
        <g transform="translate(1600 290)">
          <circle r={36} fill="#FFFFFF" />
          <circle r={36} fill="none" stroke={mixHex('#E5884C', '#7A98A8', cold)} strokeWidth={7} />
          <path d="M 0 0 L 0 -24 M 0 0 L 16 8" stroke="#4A3A3A" strokeWidth={4} strokeLinecap="round" />
        </g>
        <rect x={1555} y={360} width={95} height={120} rx={6} fill={mixHex('#FF9A8A', '#B8C8D4', cold)} />
        <circle cx={1602} cy={405} r={26} fill={mixHex('#FFE07A', '#E8EEF0', cold)} />
        <rect x={1572} y={442} width={60} height={10} rx={5} fill="#FFFFFF" opacity={0.8} />
        {/* quầy thức ăn ở tường trái, có tấm kính chắn và khay */}
        <polygon points={Q([[0, 0.62, 0.05], [0, 0.62, 0.42], [0, 1, 0.42], [0, 1, 0.05]])} fill={mixHex('#E5884C', '#7898A8', cold)} />
        <polygon points={Q([[0, 0.6, 0.05], [0.04, 0.6, 0.05], [0.04, 0.6, 0.42], [0, 0.6, 0.42]])} fill="#F4F0E8" />
        <polygon points={Q([[0.02, 0.44, 0.06], [0.02, 0.44, 0.41], [0.02, 0.6, 0.41], [0.02, 0.6, 0.06]])} fill="#D6F0F8" opacity={0.55} />
        {[0.1, 0.18, 0.26, 0.34].map((w, i) => {
          const a = NA.P(0.02, 0.6, w);
          const s = NA.s(w);
          return <ellipse key={w} cx={a.x} cy={a.y - 4 * s} rx={16 * s} ry={6 * s} fill={['#F2C23A', '#7CC07A', '#E8443A', '#F28C5A'][i]} />;
        })}
        {/* thùng rác phân loại và cây ở tường phải */}
        {[0.18, 0.26].map((w, i) => (
          <polygon key={w} points={Q([[1, 0.78, w], [1, 0.78, w + 0.06], [1, 1, w + 0.06], [1, 1, w]])} fill={i ? '#3E8EE0' : '#4CB86A'} />
        ))}
        {(() => {
          const a = NA.P(1, 1, 0.62);
          const s = NA.s(0.62);
          return (
            <g>
              <rect x={a.x - 70 * s} y={a.y - 40 * s} width={34 * s} height={40 * s} rx={6 * s} fill="#E5884C" />
              {[-1, 0, 1].map((k) => (
                <ellipse key={k} cx={a.x - 53 * s + k * 12 * s} cy={a.y - 62 * s} rx={10 * s} ry={28 * s} transform={`rotate(${k * 22} ${a.x - 53 * s} ${a.y - 40 * s})`} fill={mixHex('#4CA86A', '#5E8E8A', cold)} />
              ))}
            </g>
          );
        })()}
        {/* cờ dây (chỉ lúc ấm) */}
        <g opacity={warm}>
          {[0.25, 0.55].map((w, j) => {
            const a = NA.P(0, 0.08, w);
            const c = NA.P(1, 0.08, w);
            const sag = 60 * NA.s(w);
            const n = 14;
            return (
              <g key={w}>
                <path d={`M ${a.x} ${a.y} Q ${(a.x + c.x) / 2} ${a.y + sag * 2} ${c.x} ${c.y}`} stroke="#8A5A3A" strokeWidth={2 * NA.s(w)} fill="none" />
                {Array.from({ length: n }).map((_, i) => {
                  const u = (i + 0.5) / n;
                  const x = a.x + (c.x - a.x) * u;
                  const y = a.y + 2 * u * (1 - u) * sag * 2 + Math.sin(t / 14 + i + j) * 2;
                  const s = 14 * NA.s(w);
                  return <path key={i} d={`M ${x - s} ${y} L ${x + s} ${y} L ${x} ${y + s * 1.6} Z`} fill={['#F2B632', '#E8443A', '#3EA6A0', '#FF9A8A', '#6E8EE0'][i % 5]} />;
                })}
              </g>
            );
          })}
        </g>
        {/* đèn trần tròn */}
        {[0.3, 0.62, 0.9].map((w) =>
          [0.25, 0.5, 0.75].map((u) => {
            const a = NA.P(u, 0, w);
            const s = NA.s(w);
            return (
              <g key={`${w}-${u}`}>
                <path d={`M ${a.x} ${a.y} L ${a.x} ${a.y + 40 * s}`} stroke="#8A7A7A" strokeWidth={1.5 * s} />
                <ellipse cx={a.x} cy={a.y + 46 * s} rx={22 * s} ry={8 * s} fill={mixHex('#FFFBEA', '#F0FAFF', cold)} />
                <Bloom id={`${id}lb${w}${u}`} x={a.x} y={a.y + 52 * s} r={80 * s} ry={50 * s} c={mixHex('#FFE6A8', '#D8F4FF', cold)} o={0.5} />
              </g>
            );
          }),
        )}
        <Tables rows={rows} u={cold} />
        {/* nắng qua cửa sổ đổ xuống sàn (tắt dần khi lạnh) */}
        <g opacity={warm}>
          {[0, 1, 2, 3].map((i) => (
            <Beam key={i} id={`${id}sb${i}`} points={pts([{ x: 430 + i * 280, y: 250 }, { x: 650 + i * 280, y: 250 }, { x: 900 + i * 380 - 300, y: 1280 }, { x: 360 + i * 380 - 300, y: 1280 }])} c="#FFF2C8" o={0.22} />
          ))}
          <g style={{ mixBlendMode: 'screen' }}>
            <LampLight id={`${id}sun`} x={960} y={340} rx={900} ry={360} hue="sun" o={0.45} />
          </g>
        </g>
        <Pool id={`${id}fp`} x={960} y={880} rx={800} ry={160} c={mixHex('#FFE2A0', '#CFF0FF', cold)} o={0.3} />
      </Layer>
    </g>
  );
};

/** Lớp che: hàng bàn gần nhất (và hàng giữa nếu muốn người ngồi sau nó). */
export const NhaAnOver: React.FC<{ cam?: Cam; cold?: number; rows?: number[] }> = ({ cam = WIDE, cold = 0, rows = [2] }) => (
  <Layer cam={cam}>
    <Tables rows={rows} u={cold} />
  </Layer>
);

export const NhaAnFront: React.FC<NhaAnProps> = ({ cam = WIDE, t, id = 'na', cold = 0, noFg, vig = 0.22 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.4}>
        <g filter="url(#blur10)">
          {/* khay và hộp sữa ở mép bàn sát máy, góc dưới phải */}
          <rect x={1420} y={1010} width={800} height={300} rx={30} fill={mixHex('#F28C5A', '#6E90AE', cold)} />
          <rect x={1560} y={850} width={130} height={170} rx={14} fill="#FFFFFF" />
          <rect x={1560} y={850} width={130} height={50} rx={14} fill={mixHex('#3E8EE0', '#7FA6C4', cold)} />
          <ellipse cx={-120} cy={1180} rx={300} ry={130} fill={mixHex('#FFB27A', '#A8C8DE', cold)} />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={21} x0={400} y0={260} w={1100} h={600} n={30} o={0.6 * (1 - cold)} />
      <Mist id={`${id}m`} y={560} h={360} c={mixHex('#FFE9C0', '#DDF4FA', cold)} o={0.22} />
    </Layer>
    <Wash c="#7FB8D0" o={0.12 * cold} blend="multiply" />
    <Vignette id={`${id}vig`} o={vig + 0.1 * cold} c={mixHex('#8A4A30', '#2A4A6A', cold)} />
  </g>
);

/** Cả nhà ăn: hậu (2 hàng bàn xa) → children (ngồi sau bàn gần) → bàn gần → front → tiền và khí. */
export const NhaAn: React.FC<NhaAnProps> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <NhaAnBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      <NhaAnOver cam={cam} cold={p.cold} />
      <Layer cam={cam}>{p.front}</Layer>
      <NhaAnFront {...p} cam={cam} />
    </g>
  );
};
