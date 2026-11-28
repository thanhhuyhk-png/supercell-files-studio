import React from 'react';
import { WIDE, Layer, SetProps } from './cam';
import { Vignette, LampLight, mixHex, Wash } from './atmo';

// Nhà ăn nhìn từ trên cao (S15 bàn ăn, S30 cả phòng): sàn ca rô, bàn dài xếp 3 hàng x 2 cột, ghế băng hai bên, khay
// màu. Ở zoom 1 thấy cả 6 bàn; đẩy vào một bàn: lấy NA_TREN.tables[i]. `cold` 0 ấm, 1 lạnh như NhaAn. k = 4 px/cm.

export const NA_TREN = {
  k: 4,
  tables: [0, 1, 2].flatMap((r) => [0, 1].map((c) => ({ x: 210 + c * 860, y: 120 + r * 330, w: 640, h: 170 }))),
};

const W = { floor: '#F2C98E', line: '#E2A866', top: '#FFB27A', bench: '#3EA6A0' };
const CO = { floor: '#A9CCD6', line: '#8EB6C4', top: '#A8C8DE', bench: '#5E94A8' };
const TRAYS = ['#FFF4E0', '#9AD7FF', '#FFE07A', '#FF9A8A'];

export const NhaAnTren: React.FC<SetProps & { cold?: number }> = ({ cam = WIDE, id = 'nat', cold = 0, children, front, vig = 0.25 }) => {
  const c = (k: keyof typeof W) => mixHex(W[k], CO[k], cold);
  return (
    <g>
      <Layer cam={cam} p={0.9}>
        <rect x={-400} y={-300} width={2720} height={1700} fill={c('floor')} />
        {Array.from({ length: 34 }).map((_, i) =>
          Array.from({ length: 22 }).map((_, j) => ((i + j) % 2 ? <rect key={`${i}-${j}`} x={-400 + i * 80} y={-300 + j * 80} width={80} height={80} fill={c('line')} opacity={0.35} /> : null)),
        )}
      </Layer>
      <Layer cam={cam}>
        {NA_TREN.tables.map((tb, i) => (
          <g key={i}>
            <rect x={tb.x + 10} y={tb.y + 16} width={tb.w} height={tb.h} rx={14} fill="#3A2A5A" opacity={0.3} filter="url(#blur6)" />
            <rect x={tb.x} y={tb.y - 46} width={tb.w} height={34} rx={12} fill={c('bench')} />
            <rect x={tb.x} y={tb.y + tb.h + 12} width={tb.w} height={34} rx={12} fill={c('bench')} />
            <rect x={tb.x} y={tb.y} width={tb.w} height={tb.h} rx={14} fill={c('top')} />
            {Array.from({ length: 4 }).map((_, k) => (
              <g key={k}>
                <rect x={tb.x + 30 + k * 155} y={tb.y + 18} width={110} height={56} rx={10} fill={mixHex(TRAYS[(k + i) % 4], '#C8DCE6', cold)} />
                <rect x={tb.x + 50 + k * 155} y={tb.y + 98} width={110} height={56} rx={10} fill={mixHex(TRAYS[(k + i + 3) % 4], '#C8DCE6', cold)} />
              </g>
            ))}
          </g>
        ))}
        {children}
        <g style={{ mixBlendMode: 'screen' }} opacity={1 - cold}>
          <LampLight id={`${id}sun`} x={700} y={300} rx={1100} ry={700} hue="sun" o={0.4} />
        </g>
        {front}
      </Layer>
      <Wash c="#7FB8D0" o={0.12 * cold} blend="multiply" />
      <Vignette id={`${id}vig`} o={vig} c={mixHex('#8A4A30', '#2A4A6A', cold)} />
    </g>
  );
};
