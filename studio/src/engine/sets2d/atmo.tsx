import React from 'react';
import { rnd } from '../anim';

// Đồ dùng chung cho ánh sáng và khí quyển của bối cảnh 2D: chuyển màu, vũng sáng, quầng đèn màu tuỳ ý, vệt nắng,
// sương màu, tối góc theo màn hình. Bóng đổ dùng màu sẫm cùng tông của cảnh, không dùng đen thuần (tránh xỉn).

export type Stop = [number, string, number?]; // offset 0..1, màu, độ đục

/** Một gradient dọc (hoặc ngang khi `h`) định nghĩa tại chỗ. */
export const LinGrad: React.FC<{ id: string; stops: Stop[]; h?: boolean; x1?: number; y1?: number; x2?: number; y2?: number }> = ({ id, stops, h, x1, y1, x2, y2 }) => (
  <linearGradient id={id} x1={x1 ?? 0} y1={y1 ?? 0} x2={x2 ?? (h ? 1 : 0)} y2={y2 ?? (h ? 0 : 1)}>
    {stops.map(([o, c, a], i) => (
      <stop key={i} offset={o} stopColor={c} stopOpacity={a ?? 1} />
    ))}
  </linearGradient>
);

/** Gradient tròn màu `c`, đặc ở tâm, tan ra mép. */
export const RadGrad: React.FC<{ id: string; c: string; mid?: number; o?: number }> = ({ id, c, mid = 0.35, o = 1 }) => (
  <radialGradient id={id}>
    <stop offset="0%" stopColor={c} stopOpacity={o} />
    <stop offset="35%" stopColor={c} stopOpacity={o * mid} />
    <stop offset="100%" stopColor={c} stopOpacity={0} />
  </radialGradient>
);

/** Quầng sáng màu tuỳ ý (cộng sáng). */
export const Bloom: React.FC<{ id: string; x: number; y: number; r: number; c: string; o?: number; ry?: number; mid?: number }> = ({ id, x, y, r, c, o = 0.6, ry, mid }) => (
  <g style={{ mixBlendMode: 'screen' }}>
    <defs>
      <RadGrad id={id} c={c} mid={mid} />
    </defs>
    <ellipse cx={x} cy={y} rx={r} ry={ry ?? r} fill={`url(#${id})`} opacity={o} />
  </g>
);

/** Vũng sáng trên sàn hay mặt bàn: elip dẹt, cộng sáng. */
export const Pool: React.FC<{ id: string; x: number; y: number; rx: number; ry: number; c: string; o?: number }> = ({ id, x, y, rx, ry, c, o = 0.5 }) => (
  <Bloom id={id} x={x} y={y} r={rx} ry={ry} c={c} o={o} mid={0.55} />
);

/** Vệt nắng qua cửa: một tứ giác mờ dần từ đầu `d` (điểm đầu) về cuối. */
export const Beam: React.FC<{ id: string; points: string; c: string; o?: number; x1?: number; y1?: number; x2?: number; y2?: number; blur?: 3 | 6 | 10 | 16 | 0 }> = ({ id, points, c, o = 0.35, x1 = 0, y1 = 0, x2 = 0, y2 = 1, blur = 10 }) => (
  <g style={{ mixBlendMode: 'screen' }} filter={blur ? `url(#blur${blur})` : undefined}>
    <defs>
      <LinGrad id={id} x1={x1} y1={y1} x2={x2} y2={y2} stops={[[0, c, o], [1, c, 0]]} />
    </defs>
    <polygon points={points} fill={`url(#${id})`} />
  </g>
);

/** Dải sương màu nằm ngang quanh y (thế giới), mỏng hai mép. */
export const Mist: React.FC<{ id: string; y: number; h: number; c: string; o?: number; x0?: number; w?: number }> = ({ id, y, h, c, o = 0.3, x0 = -800, w = 3600 }) => (
  <g>
    <defs>
      <LinGrad id={id} stops={[[0, c, 0], [0.5, c, o], [1, c, 0]]} />
    </defs>
    <rect x={x0} y={y - h / 2} width={w} height={h} fill={`url(#${id})`} />
  </g>
);

/** Phủ một lớp màu cả khung (ở toạ độ màn hình): để ngả tông cả cảnh, vd lạnh đi khi nhà ăn im. */
export const Wash: React.FC<{ c: string; o: number; blend?: React.CSSProperties['mixBlendMode'] }> = ({ c, o, blend = 'normal' }) =>
  o <= 0 ? null : <rect x={-10} y={-10} width={1940} height={1100} fill={c} opacity={o} style={{ mixBlendMode: blend }} />;

/** Tối góc nhẹ theo màn hình, màu sẫm cùng tông cảnh. */
export const Vignette: React.FC<{ id: string; o?: number; c?: string; cx?: number; cy?: number }> = ({ id, o = 0.35, c = '#0A0814', cx = 0.5, cy = 0.5 }) =>
  o <= 0 ? null : (
    <g>
      <defs>
        <radialGradient id={id} cx={cx} cy={cy} r="0.78">
          <stop offset="0.5" stopColor={c} stopOpacity={0} />
          <stop offset="1" stopColor={c} stopOpacity={o} />
        </radialGradient>
      </defs>
      <rect x={0} y={0} width={1920} height={1080} fill={`url(#${id})`} />
    </g>
  );

/** Bóng mềm dưới chân đồ vật hay người: elip mờ màu sẫm cùng tông. */
export const SoftShadow: React.FC<{ x: number; y: number; rx: number; ry?: number; c?: string; o?: number }> = ({ x, y, rx, ry, c = '#140C24', o = 0.35 }) => (
  <ellipse cx={x} cy={y} rx={rx} ry={ry ?? rx * 0.16} fill={c} opacity={o} filter="url(#blur6)" />
);

/** Đốm sáng bay xa xa (bokeh) màu tuỳ ý, cho hậu cảnh ngoài trời. */
export const Specks: React.FC<{ seed: number; n: number; x0: number; y0: number; w: number; h: number; c: string; t: number; r?: number; o?: number }> = ({ seed, n, x0, y0, w, h, c, t, r = 2, o = 0.7 }) => (
  <g style={{ mixBlendMode: 'screen' }}>
    {Array.from({ length: n }).map((_, i) => (
      <circle key={i} cx={x0 + rnd(seed, i) * w} cy={y0 + rnd(seed + 1, i) * h} r={r * (0.5 + rnd(seed + 2, i))} fill={c} opacity={o * (0.4 + 0.6 * (0.5 + 0.5 * Math.sin(t / 13 + i * 2.3)))} />
    ))}
  </g>
);

/** Trộn hai màu hex theo u (0 → a, 1 → b): để chuyển ấm ↔ lạnh, ngày ↔ đêm trơn tru. */
export const mixHex = (a: string, b: string, u: number): string => {
  const p = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const A = p(a);
  const B = p(b);
  const k = Math.min(1, Math.max(0, u));
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, '0')).join('');
};

const LAMP_STOPS: Record<string, Stop[]> = {
  warm: [[0, '#FFE6A8', 0.95], [0.16, '#FFBE6E', 0.72], [0.42, '#E8806E', 0.3], [0.72, '#7A4E9E', 0.12], [1, '#4A3A8A', 0]],
  cool: [[0, '#E4EEFF', 0.9], [0.2, '#9DBBFF', 0.5], [0.5, '#5A72D0', 0.2], [1, '#3A3A9A', 0]],
  sun: [[0, '#FFF7DE', 0.95], [0.2, '#FFE3A0', 0.6], [0.5, '#FFC27A', 0.25], [1, '#FFB070', 0]],
  red: [[0, '#FFD0C0', 0.9], [0.2, '#FF6A5A', 0.55], [0.5, '#C8203E', 0.22], [1, '#7A0F3A', 0]],
  pink: [[0, '#FFE8D8', 0.9], [0.2, '#FFB0A0', 0.55], [0.5, '#E0709A', 0.22], [1, '#8A4AA0', 0]],
};
/**
 * Ánh đèn đổ lên tường theo kiểu tranh minh hoạ: lõi vàng sáng, ra cam san hô, rìa tím rồi tan vào nền (hoà màu
 * thường, không cộng sáng, nên màu sạch, không ra nâu xám trên nền xanh than).
 */
export const LampLight: React.FC<{ id: string; x: number; y: number; rx: number; ry?: number; o?: number; hue?: keyof typeof LAMP_STOPS }> = ({ id, x, y, rx, ry, o = 1, hue = 'warm' }) => (
  <g opacity={o}>
    <defs>
      <radialGradient id={id}>
        {LAMP_STOPS[hue].map(([off, c, a], i) => (
          <stop key={i} offset={off} stopColor={c} stopOpacity={a ?? 1} />
        ))}
      </radialGradient>
    </defs>
    <ellipse cx={x} cy={y} rx={rx} ry={ry ?? rx} fill={`url(#${id})`} />
  </g>
);
