import React from 'react';
import { rnd } from '../anim';
import { Dust } from '../light';
import { Sun } from '../kit';
import { WIDE, Layer, Through, Mark, SetProps, dofCss } from './cam';
import { Bloom, Pool, Beam, Mist, Vignette, LinGrad, LampLight, SoftShadow } from './atmo';

// Gara lúc hoàng hôn, nhìn chính diện từ trong ra: tường sau là cửa cuốn mở toang, ngoài là phố hoàng hôn tím cam
// (trời trôi chậm p 0.25, nhà và cột điện p 0.5). Trong gara: bảng treo dụng cụ, bàn thợ, kệ hộp sơn, bóng đèn trần,
// vệt nắng cam đổ dài trên sàn về phía máy. Người đứng trong gara bị ngược sáng: viền sáng cam do P1 thêm.
// Tỉ lệ cố định k = 2,3 px/cm (sàn y 930).

const K = 2.3;
export const GARA = {
  k: K,
  bounds: { x0: -320, x1: 2240, y0: -200, y1: 1280 },
  floorY: 930,
  marks: {
    /** người bán, cạnh xe đạp */
    seller: { x: 1250, y: 940, k: K } as Mark,
    /** "you" bên trái */
    you: { x: 620, y: 950, k: K } as Mark,
    /** chỗ đặt xe đạp (tâm giữa hai bánh, chân bánh ở y) */
    bike: { x: 960, y: 950, k: K } as Mark,
  },
};

/** Xe đạp xanh, nhìn ngang, bánh chạm y. `scratch` vẽ vết trầy trên khung (S20). */
export const XeDap: React.FC<{ x: number; y: number; k?: number; scratch?: boolean; c?: string }> = ({ x, y, k = K, scratch = true, c = '#2F9AD0' }) => {
  const r = 34 * k; // bánh 68 cm
  const L = x - 52 * k;
  const R = x + 52 * k;
  const cy = y - r;
  const seat = { x: x - 18 * k, y: cy - 52 * k };
  const bar = { x: x + 36 * k, y: cy - 58 * k };
  const crank = { x: x - 4 * k, y: cy };
  return (
    <g>
      <SoftShadow x={x} y={y + 3} rx={110 * k} c="#2A1440" o={0.45} />
      {[L, R].map((wx) => (
        <g key={wx}>
          <circle cx={wx} cy={cy} r={r} fill="none" stroke="#2A2440" strokeWidth={5 * k} />
          <circle cx={wx} cy={cy} r={r - 4 * k} fill="none" stroke="#C9D3E6" strokeWidth={1.2 * k} opacity={0.7} />
          <circle cx={wx} cy={cy} r={3 * k} fill="#C9D3E6" />
        </g>
      ))}
      <path d={`M ${L} ${cy} L ${crank.x} ${crank.y} L ${seat.x + 4 * k} ${seat.y + 8 * k} Z M ${crank.x} ${crank.y} L ${bar.x - 6 * k} ${bar.y + 12 * k} L ${seat.x + 4 * k} ${seat.y + 8 * k} M ${bar.x - 6 * k} ${bar.y + 12 * k} L ${R} ${cy}`} stroke={c} strokeWidth={4.5 * k} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      <path d={`M ${seat.x - 10 * k} ${seat.y} L ${seat.x + 12 * k} ${seat.y}`} stroke="#2A2440" strokeWidth={5 * k} strokeLinecap="round" />
      <path d={`M ${bar.x - 6 * k} ${bar.y + 12 * k} L ${bar.x} ${bar.y} L ${bar.x + 12 * k} ${bar.y - 2 * k}`} stroke="#2A2440" strokeWidth={3.5 * k} fill="none" strokeLinecap="round" />
      <circle cx={crank.x} cy={crank.y} r={6 * k} fill="none" stroke="#2A2440" strokeWidth={2.5 * k} />
      {scratch ? <path d={`M ${x - 12 * k} ${cy - 26 * k} l ${8 * k} ${-5 * k} M ${x - 9 * k} ${cy - 22 * k} l ${9 * k} ${-6 * k}`} stroke="#E8EEF6" strokeWidth={1.6 * k} strokeLinecap="round" /> : null}
    </g>
  );
};

export type GaraProps = SetProps & { bike?: boolean };

export const GaraBack: React.FC<GaraProps> = ({ cam = WIDE, t, id = 'ga', dofK = 1, bike = true }) => {
  const F = GARA.floorY;
  const door = { x0: 470, x1: 1450, y0: 250, y1: F - 10 };
  return (
    <g style={dofCss(cam, dofK)}>
      <Layer cam={cam}>
        <defs>
          <LinGrad id={`${id}sky`} stops={[[0, '#4A2E8A'], [0.45, '#B4488E'], [0.75, '#FF8A5A'], [1, '#FFD08A']]} />
          <LinGrad id={`${id}wall`} stops={[[0, '#4E3E86'], [1, '#6A4E96']]} />
          <LinGrad id={`${id}fl`} stops={[[0, '#8A5E9A'], [1, '#6A4A8A']]} />
          <clipPath id={`${id}door`}>
            <rect x={door.x0} y={door.y0} width={door.x1 - door.x0} height={door.y1 - door.y0} />
          </clipPath>
        </defs>
        <rect x={-320} y={-200} width={2560} height={F + 200} fill={`url(#${id}wall)`} />
        <rect x={-320} y={F} width={2560} height={400} fill={`url(#${id}fl)`} />
        {/* ngoài cửa: trời, mặt trời thấp, mái nhà và cột điện, mặt đường */}
        <g clipPath={`url(#${id}door)`}>
          <Through cam={cam} p={0.25}>
            <rect x={300} y={150} width={1320} height={800} fill={`url(#${id}sky)`} />
            <Sun x={1120} y={700} r={56} t={t} />
            {[[620, 420, 260], [1260, 470, 320]].map(([x, y, w], i) => (
              <ellipse key={i} cx={x} cy={y} rx={w} ry={26} fill="#FFB8A0" opacity={0.55} />
            ))}
          </Through>
          <Through cam={cam} p={0.55}>
            <path d="M 420 940 L 420 690 L 520 620 L 620 690 L 620 940 Z M 650 940 L 650 720 L 840 720 L 840 940 Z M 1300 940 L 1300 650 L 1420 580 L 1540 650 L 1540 940 Z" fill="#5A2E6E" />
            {[[460, 740], [560, 760], [700, 760], [780, 790], [1340, 700], [1460, 720]].map(([x, y], i) => (
              <rect key={i} x={x} y={y} width={26} height={30} rx={3} fill="#FFC870" opacity={0.85} />
            ))}
            <rect x={980} y={560} width={10} height={380} fill="#3A1E52" />
            <path d="M 900 600 L 1070 600 M 400 640 Q 700 700 985 600 Q 1250 690 1600 640" stroke="#3A1E52" strokeWidth={4} fill="none" />
            {[0, 1, 2].map((i) => (
              <ellipse key={i} cx={880 + i * 70} cy={860 - (i % 2) * 20} rx={60} ry={70} fill="#6A3A7A" />
            ))}
          </Through>
          <rect x={door.x0} y={door.y1 - 60} width={door.x1 - door.x0} height={60} fill="#C87A8A" />
        </g>
        {/* cửa cuốn cuộn ở trên, ray hai bên */}
        <rect x={door.x0 - 30} y={door.y0 - 70} width={door.x1 - door.x0 + 60} height={80} rx={10} fill="#8A7AB8" />
        {Array.from({ length: 4 }).map((_, i) => (
          <rect key={i} x={door.x0 - 30} y={door.y0 - 62 + i * 18} width={door.x1 - door.x0 + 60} height={4} fill="#6A5A9A" />
        ))}
        <rect x={door.x0 - 24} y={door.y0} width={24} height={door.y1 - door.y0} fill="#7A6AA8" />
        <rect x={door.x1} y={door.y0} width={24} height={door.y1 - door.y0} fill="#7A6AA8" />
        {/* bảng treo dụng cụ bên trái */}
        <rect x={20} y={300} width={380} height={280} rx={10} fill="#C98A5A" />
        {Array.from({ length: 70 }).map((_, i) => (
          <circle key={i} cx={40 + (i % 10) * 38} cy={318 + Math.floor(i / 10) * 38} r={3} fill="#8A5A3A" />
        ))}
        <path d="M 70 350 L 70 470 M 56 350 L 84 350" stroke="#3A3A5A" strokeWidth={10} strokeLinecap="round" />
        <path d="M 130 340 L 150 470" stroke="#E8443A" strokeWidth={12} strokeLinecap="round" />
        <circle cx={230} cy={400} r={46} fill="none" stroke="#F2B632" strokeWidth={10} />
        <path d="M 310 340 L 310 440 L 350 470" stroke="#9AA8C8" strokeWidth={9} fill="none" strokeLinecap="round" />
        <rect x={90} y={500} width={120} height={50} rx={6} fill="#3EA6A0" />
        {/* bàn thợ dưới bảng: hộp đồ đỏ, đèn kẹp */}
        <rect x={0} y={640} width={430} height={24} rx={6} fill="#B07A5A" />
        <rect x={20} y={664} width={20} height={F - 664} fill="#7A4E4A" />
        <rect x={390} y={664} width={20} height={F - 664} fill="#7A4E4A" />
        <rect x={60} y={590} width={130} height={50} rx={8} fill="#E8443A" />
        <rect x={60} y={584} width={130} height={14} rx={6} fill="#FF6A5A" />
        <rect x={260} y={610} width={60} height={30} rx={6} fill="#F2B632" />
        {/* kệ hộp sơn và thùng bên phải */}
        {[420, 560, 700].map((y, i) => (
          <g key={y}>
            <rect x={1530} y={y} width={360} height={14} rx={4} fill="#B07A5A" />
            {Array.from({ length: 5 }).map((_, j) => {
              const h = 50 + rnd(i + 9, j) * 50;
              return <rect key={j} x={1545 + j * 68} y={y - h} width={56} height={h} rx={6} fill={['#F2B632', '#3EA6A0', '#E8443A', '#9AD7FF', '#C98A5A'][(i * 2 + j) % 5]} />;
            })}
          </g>
        ))}
        <rect x={1530} y={410} width={14} height={F - 410} fill="#7A4E4A" />
        <rect x={1876} y={410} width={14} height={F - 410} fill="#7A4E4A" />
        <rect x={1560} y={760} width={150} height={170} rx={10} fill="#C98A5A" />
        <rect x={1720} y={800} width={150} height={130} rx={10} fill="#D9A06A" />
        {/* lốp xe dựng tường, bình tưới cây */}
        <circle cx={1460} cy={F - 60} r={58} fill="#2A2440" />
        <circle cx={1460} cy={F - 60} r={28} fill="#6A4E96" />
        {/* bóng đèn trần */}
        <path d="M 960 -200 L 960 120" stroke="#2A2440" strokeWidth={3} />
        <circle cx={960} cy={134} r={16} fill="#FFF0C0" />
        <Bloom id={`${id}bulb`} x={960} y={134} r={240} c="#FFC870" o={0.6} />
        {/* nắng cam xuyên cửa đổ dài về phía máy */}
        <Beam id={`${id}sb`} points={`${door.x0},${door.y1} ${door.x1},${door.y1} 2000,1280 -80,1280`} c="#FF9A5A" o={0.55} y1={0} y2={1} />
        <Beam id={`${id}sb2`} points={`${door.x0},${door.y0} ${door.x1},${door.y0} ${door.x1 + 200},${door.y1} ${door.x0 - 200},${door.y1}`} c="#FFB070" o={0.2} />
        <g style={{ mixBlendMode: 'screen' }}>
          <LampLight id={`${id}door`} x={1100} y={720} rx={760} ry={480} hue="sun" o={0.55} />
          <LampLight id={`${id}pk`} x={400} y={500} rx={600} ry={500} hue="pink" o={0.25} />
        </g>
        <Pool id={`${id}fp`} x={960} y={1060} rx={900} ry={160} c="#FFB070" o={0.4} />
        {bike ? <XeDap x={GARA.marks.bike.x} y={GARA.marks.bike.y} /> : null}
      </Layer>
    </g>
  );
};

export const GaraFront: React.FC<GaraProps> = ({ cam = WIDE, t, id = 'ga', noFg, vig = 0.25 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.45}>
        <g filter="url(#blur10)">
          {/* thùng các tông và mép kệ sát máy */}
          <rect x={-340} y={820} width={420} height={500} rx={20} fill="#C98A5A" />
          <rect x={-340} y={820} width={420} height={40} fill="#E0A86E" />
          <rect x={2000} y={-200} width={260} height={1500} fill="#4E3E86" />
          <rect x={1980} y={300} width={300} height={24} fill="#B07A5A" />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={29} x0={500} y0={300} w={1000} h={700} n={44} o={0.8} />
      <Mist id={`${id}m`} y={820} h={300} c="#FFB890" o={0.22} />
    </Layer>
    <Vignette id={`${id}vig`} o={vig} c="#2A1450" />
  </g>
);

export const Gara: React.FC<GaraProps> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <GaraBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      <Layer cam={cam}>{p.front}</Layer>
      <GaraFront {...p} cam={cam} />
    </g>
  );
};
