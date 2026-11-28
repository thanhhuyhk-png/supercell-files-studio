import React from 'react';
import { rnd } from '../anim';
import { Sun } from '../kit';
import { Dust } from '../light';
import { WIDE, Layer, Mark, SetProps } from './cam';
import { Bloom, Mist, Vignette, LinGrad, LampLight, Specks } from './atmo';

// Sân trường lúc hoàng hôn (cảnh tiêu đề S9), ngoài trời, năm lớp parallax: trời tím → hồng → cam (p 0.05), đồi và
// phố xa tím (p 0.2), dãy lớp học hai tầng có tháp đồng hồ và cửa sổ sáng ấm (p 0.5), sân, cây, cột cờ, bảng rổ
// (p 1, nơi người tí hon đi qua), bụi cây và hàng rào sát máy (p 1.5). Mặt trời thấp sau tháp đồng hồ.
// Chừa trời trống phía trên giữa cho thẻ tiêu đề hai dòng. Người đi trên đường sân y ≈ 930, k = 0,9 (người tí hon).

export const SAN_TRUONG = {
  bounds: { x0: -320, x1: 2240, y0: -200, y1: 1280 },
  marks: {
    /** đường sân trước dãy lớp: học sinh tí hon đi ngang */
    path: { x: 960, y: 930, k: 0.9 } as Mark,
    /** gần máy hơn, trên bãi cỏ */
    near: { x: 700, y: 1040, k: 1.3 } as Mark,
  },
  /** vùng trời trống cho thẻ tiêu đề (toạ độ màn hình ở khung xa) */
  titleBox: { x: 460, y: 90, w: 1000, h: 300 },
};

const School: React.FC<{ t: number }> = ({ t }) => {
  const win: React.ReactNode[] = [];
  for (let f = 0; f < 2; f++) {
    for (let i = 0; i < 14; i++) {
      const x = 330 + i * 92 + (i >= 7 ? 140 : 0);
      const y = 640 + f * 110;
      const lit = rnd(f + 3, i) > 0.3;
      win.push(<rect key={`${f}-${i}`} x={x} y={y} width={56} height={70} rx={6} fill={lit ? '#FFD27A' : '#8A5A9A'} />);
      if (lit) win.push(<rect key={`g${f}-${i}`} x={x} y={y} width={56} height={14} rx={6} fill="#FFF0C0" opacity={0.7} />);
    }
  }
  return (
    <g>
      {/* thân nhà hai cánh và tháp đồng hồ giữa */}
      <rect x={290} y={600} width={1340} height={270} rx={8} fill="#B4568A" />
      <rect x={290} y={600} width={1340} height={20} fill="#D07898" />
      <path d="M 270 600 L 960 540 L 1650 600 Z" fill="#8A3E7A" />
      <rect x={880} y={430} width={160} height={440} fill="#C0628E" />
      <path d="M 860 440 L 960 340 L 1060 440 Z" fill="#7A3470" />
      <circle cx={960} cy={500} r={46} fill="#FFF3D6" />
      <path d={`M 960 500 L 960 468 M 960 500 L ${960 + 20 * Math.cos(t / 300)} ${500 + 20 * Math.sin(t / 300)}`} stroke="#7A3470" strokeWidth={5} strokeLinecap="round" />
      <rect x={910} y={760} width={100} height={110} rx={50} fill="#7A3470" />
      <rect x={918} y={770} width={84} height={100} rx={42} fill="#FFC870" opacity={0.9} />
      {win}
      {/* cột cờ */}
      <rect x={1760} y={420} width={8} height={460} fill="#7A3470" />
      <path d={`M 1768 430 Q ${1820 + Math.sin(t / 10) * 6} ${440} 1870 432 L 1870 486 Q 1820 ${494 + Math.sin(t / 10) * 6} 1768 484 Z`} fill="#FFD25A" />
    </g>
  );
};

export const SanTruongBack: React.FC<SetProps> = ({ cam = WIDE, t, id = 'sct' }) => (
  <g>
    <defs>
      <LinGrad id={`${id}sky`} stops={[[0, '#3A2A86'], [0.38, '#8A3E9A'], [0.62, '#E0607E'], [0.82, '#FF9A5A'], [1, '#FFD490']]} />
      <LinGrad id={`${id}gr`} stops={[[0, '#D0708A'], [1, '#8A4A8E']]} />
    </defs>
    <Layer cam={cam} p={0.05}>
      <rect x={-400} y={-300} width={2720} height={1300} fill={`url(#${id}sky)`} />
      <Specks seed={3} n={40} x0={-300} y0={-200} w={2520} h={420} c="#FFF0E0" t={t} r={1.8} o={0.8} />
      <g filter="url(#blur6)">
        {[[300, 260, 340], [1500, 220, 420], [900, 360, 520], [1700, 420, 300]].map(([x, y, w], i) => (
          <g key={i}>
            <path d={`M ${x - w} ${y + 20} Q ${x - w * 0.7} ${y - 30} ${x - w * 0.35} ${y - 10} Q ${x - w * 0.1} ${y - 60} ${x + w * 0.25} ${y - 20} Q ${x + w * 0.6} ${y - 50} ${x + w} ${y + 20} Z`} fill="#FFB0B8" opacity={0.55} />
            <path d={`M ${x - w * 0.8} ${y + 20} Q ${x} ${y + 34} ${x + w * 0.8} ${y + 20}`} stroke="#FFE0C8" strokeWidth={6} fill="none" opacity={0.6} />
          </g>
        ))}
      </g>
      <Sun x={1180} y={560} r={70} t={t} />
    </Layer>
    <Layer cam={cam} p={0.2}>
      <path d="M -400 700 Q -100 560 240 640 Q 560 540 900 630 Q 1300 520 1640 620 Q 1960 560 2320 650 L 2320 1100 L -400 1100 Z" fill="#9A4E8E" opacity={0.85} />
      {Array.from({ length: 22 }).map((_, i) => (
        <rect key={i} x={-300 + i * 120 + rnd(4, i) * 40} y={640 - rnd(5, i) * 90} width={70} height={rnd(5, i) * 90 + 80} fill="#7E3E80" />
      ))}
    </Layer>
    <Layer cam={cam} p={0.5}>
      <rect x={-400} y={850} width={2720} height={400} fill="#9A4E8A" />
      <School t={t} />
      {/* cây hai bên dãy lớp */}
      {[180, 1720, 60].map((x, i) => (
        <g key={x}>
          <rect x={x - 10} y={700} width={20} height={170} fill="#5A2A62" />
          <circle cx={x} cy={680 - i * 10} r={110} fill="#6A3070" />
          <circle cx={x + 50} cy={640} r={70} fill="#7A3A7A" />
        </g>
      ))}
    </Layer>
    <Layer cam={cam}>
      <rect x={-400} y={880} width={2720} height={420} fill={`url(#${id}gr)`} />
      {/* đường sân và vạch kẻ */}
      <path d="M -400 920 L 2320 920 L 2320 960 L -400 960 Z" fill="#F0A08A" opacity={0.75} />
      <path d="M 300 1280 Q 800 1000 960 940 Q 1120 1000 1620 1280 Z" fill="#E88A8A" opacity={0.55} />
      {/* bảng rổ, ghế đá, cây gần */}
      <rect x={1560} y={720} width={12} height={210} fill="#5A2A62" />
      <rect x={1510} y={700} width={110} height={70} rx={6} fill="#FFE8E0" opacity={0.9} />
      <ellipse cx={1565} cy={782} rx={26} ry={6} fill="none" stroke="#FF7A4A" strokeWidth={5} />
      <rect x={380} y={890} width={160} height={14} rx={6} fill="#6A3070" />
      <rect x={392} y={904} width={10} height={30} fill="#5A2A62" />
      <rect x={518} y={904} width={10} height={30} fill="#5A2A62" />
      <rect x={-130} y={540} width={34} height={420} fill="#4A2058" />
      <circle cx={-110} cy={500} r={200} fill="#5A2A66" />
      <circle cx={30} cy={600} r={130} fill="#66306E" />
    </Layer>
    <g style={{ mixBlendMode: 'screen' }}>
      <Layer cam={cam} p={0.3}>
        <LampLight id={`${id}sunl`} x={1180} y={600} rx={900} ry={520} hue="sun" o={0.55} />
      </Layer>
    </g>
    <Layer cam={cam} p={0.5}>
      <Mist id={`${id}m1`} y={800} h={200} c="#FFC0A0" o={0.35} />
    </Layer>
  </g>
);

export const SanTruongFront: React.FC<SetProps> = ({ cam = WIDE, t, id = 'sct', noFg, vig = 0.28 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.5}>
        <g filter="url(#blur6)">
          {/* hàng rào sắt và bụi cây sát máy, viền sáng hồng */}
          <path d="M -400 1100 Q -200 960 0 1040 Q 160 940 340 1060 L 340 1300 L -400 1300 Z" fill="#4A1E5A" />
          <path d="M 1640 1080 Q 1820 940 2000 1020 Q 2160 960 2320 1040 L 2320 1300 L 1640 1300 Z" fill="#4A1E5A" />
          {Array.from({ length: 10 }).map((_, i) => (
            <rect key={i} x={1660 + i * 66} y={900} width={10} height={300} fill="#3A1650" />
          ))}
          <rect x={1640} y={930} width={700} height={12} fill="#3A1650" />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={5} x0={0} y0={500} w={1920} h={500} n={50} o={0.7} />
    </Layer>
    <Layer cam={cam} p={0.05}>
      <Bloom id={`${id}fl`} x={1180} y={560} r={300} c="#FFE0A0" o={0.25} />
    </Layer>
    <Vignette id={`${id}vig`} o={vig} c="#2A1450" />
  </g>
);

export const SanTruong: React.FC<SetProps> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <SanTruongBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      <Layer cam={cam}>{p.front}</Layer>
      <SanTruongFront {...p} cam={cam} />
    </g>
  );
};
