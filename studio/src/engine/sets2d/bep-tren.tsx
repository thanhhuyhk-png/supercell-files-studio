import React from 'react';
import { Dust } from '../light';
import { WIDE, Layer, SetProps } from './cam';
import { Vignette, LinGrad, LampLight } from './atmo';

// Bàn bếp đêm nhìn thẳng từ trên xuống (S34, S38, S41, S42, S44, S45, S48): mặt gỗ ấm giữa vũng đèn treo, mép bàn
// tan vào sàn xanh than. Ở zoom 1 tâm bàn ở (960, 540); bàn 1500 x 760 px ≈ 150 x 76 cm (k = 10 px/cm).
// Chỗ của bạn bên trái, chỗ của mẹ bên phải (giữ trục bếp). children: đồ trên bàn, dưới quầng đèn; front: trên quầng.

export const BEP_TREN = {
  k: 10,
  table: { x: 210, y: 160, w: 1500, h: 760 },
  you: { x: 520, y: 560 },
  mom: { x: 1400, y: 560 },
  center: { x: 960, y: 540 },
};

export const BepTren: React.FC<SetProps & { lamp?: number; placemats?: boolean }> = ({ cam = WIDE, t, id = 'bept', lamp = 1, placemats = true, children, front, vig = 0.35 }) => {
  const T = BEP_TREN.table;
  return (
    <g>
      <Layer cam={cam} p={0.85}>
        <rect x={-400} y={-300} width={2720} height={1700} fill="#3A3A7C" />
        {Array.from({ length: 30 }).map((_, i) => (
          <g key={i}>
            <rect x={-400 + i * 100} y={-300} width={3} height={1700} fill="#4E4C96" />
            <rect x={-400} y={-300 + i * 100} width={2720} height={3} fill="#4E4C96" />
          </g>
        ))}
        {/* ghế hai đầu bàn */}
        {[90, 1830].map((x) => (
          <rect key={x} x={x - 60} y={400} width={120} height={280} rx={30} fill="#C8607E" />
        ))}
      </Layer>
      <Layer cam={cam}>
        <defs>
          <LinGrad id={`${id}wd`} stops={[[0, '#E89A6A'], [1, '#D07E5E']]} />
        </defs>
        <rect x={T.x + 16} y={T.y + 24} width={T.w} height={T.h} rx={26} fill="#1C1A50" opacity={0.5} filter="url(#blur10)" />
        <rect x={T.x} y={T.y} width={T.w} height={T.h} rx={26} fill={`url(#${id}wd)`} />
        {Array.from({ length: 9 }).map((_, i) => (
          <path key={i} d={`M ${T.x + 20} ${T.y + 60 + i * 80} Q ${T.x + T.w / 2} ${T.y + 50 + i * 80 + (i % 2 ? 14 : -10)} ${T.x + T.w - 20} ${T.y + 64 + i * 80}`} stroke="#B8664E" strokeWidth={3} fill="none" opacity={0.35} />
        ))}
        {placemats
          ? [BEP_TREN.you, BEP_TREN.mom].map((p, i) => (
              <g key={i}>
                <rect x={p.x - 190} y={p.y - 140} width={380} height={280} rx={30} fill={i ? '#4F8C88' : '#E9A93A'} opacity={0.85} />
                <rect x={p.x - 170} y={p.y - 120} width={340} height={240} rx={22} fill="none" stroke="#FFF3D6" strokeWidth={4} opacity={0.5} />
              </g>
            ))
          : null}
        {children}
        <g style={{ mixBlendMode: 'screen' }}>
          <LampLight id={`${id}pool`} x={960} y={540} rx={760 * (0.7 + 0.3 * lamp)} ry={560 * (0.7 + 0.3 * lamp)} hue="warm" o={0.75 * lamp} />
        </g>
        {front}
        <Dust t={t} seed={51} x0={500} y0={200} w={900} h={700} n={20} o={0.45 * lamp} />
      </Layer>
      <Vignette id={`${id}vig`} o={vig} c="#141040" />
    </g>
  );
};

/** Đĩa nhìn từ trên: có nắp úp (vòm tròn, núm giữa) hoặc không nắp (cơm vàng, `food` 0..1). r là bán kính px. */
export const PlateTop: React.FC<{ x: number; y: number; r?: number; lid?: boolean; food?: number }> = ({ x, y, r = 120, lid = true, food = 1 }) => (
  <g>
    <circle cx={x + r * 0.08} cy={y + r * 0.12} r={r} fill="#1C1A50" opacity={0.3} filter="url(#blur6)" />
    <circle cx={x} cy={y} r={r} fill="#F4F2F8" />
    <circle cx={x} cy={y} r={r * 0.74} fill="#E2E0EC" />
    {!lid && food > 0 ? <circle cx={x} cy={y} r={r * 0.6 * food} fill="#F6D27A" /> : null}
    {lid ? (
      <g>
        <circle cx={x} cy={y} r={r * 0.86} fill="#C9D3E6" />
        <circle cx={x - r * 0.2} cy={y - r * 0.2} r={r * 0.5} fill="#FFFFFF" opacity={0.35} />
        <circle cx={x} cy={y} r={r * 0.16} fill="#8E98C8" />
      </g>
    ) : null}
  </g>
);
