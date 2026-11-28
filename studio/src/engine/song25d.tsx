import React from 'react';
import { Beam, Bloom, Pool, Mist, Wash, mixHex } from './sets2d/atmo';
import type { NvLight } from './goha-nv';

// Ánh sáng vẽ và sự sống môi trường cho cảnh 2.5D (Remotion + SVG). Mọi thành phần vẽ theo toạ độ thế giới, đặt trong
// `<Layer cam p>` của sets2d/cam.tsx (p < 1 xa, p > 1 gần). Mọi chuyển động là hàm thuần của khung `t` và `seed`: cùng t
// luôn ra cùng hình, không Math.random. Đọc studio/out/lie-shrink/25d/song/ghi-chu.md để biết cách đặt vào cảnh.

// ------------------------------------------------------------------ hàm tất định
/** Số giả ngẫu nhiên ổn định 0..1 cho (seed, i). */
export const hash = (seed: number, i = 0): number => {
  const x = Math.sin(seed * 91.345 + i * 47.853 + 0.618) * 43758.5453;
  return x - Math.floor(x);
};
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const clamp01 = (v: number) => Math.min(1, Math.max(0, v));
/** smoothstep 0..1 của u. */
const sm = (u: number) => {
  const k = clamp01(u);
  return k * k * (3 - 2 * k);
};
/** Gói v vào [0, w). */
const wrap = (v: number, w: number) => ((v % w) + w) % w;
/** Mờ dần ở hai mép một khoảng (để vật quay vòng không bật ra đột ngột). */
const edgeFade = (v: number, w: number, m: number) => sm(v / m) * sm((w - v) / m);

/** Vùng hoạt động (toạ độ thế giới). */
export type Vung = { x0: number; y0: number; w: number; h: number };

// ------------------------------------------------------------------ giờ trong ngày
export type GioName = 'sang' | 'trua' | 'chieu' | 'hoangHon' | 'dem';

/** Bảng ánh sáng của một giờ: màu trời, màu nắng, hướng nắng, độ mạnh tia/quầng/sương, và ánh sáng nhân vật. */
export type Gio = {
  /** trời: đỉnh, giữa, chân trời */
  sky: [string, string, string];
  /** màu nắng hay đèn chính (tia sáng, vũng sáng, viền nhân vật) */
  key: string;
  /** màu bóng tối của cảnh (bóng đổ, mặt khuất) */
  ambient: string;
  /** phía nắng tới trên màn hình, -1 trái .. 1 phải */
  sunX: number;
  /** độ thấp của nắng, 0 đỉnh đầu .. 1 sát chân trời (tia càng xiên, bóng càng dài) */
  sunY: number;
  beamO: number;
  bloomO: number;
  mist: string;
  mistO: number;
  /** màu phủ cả khung (soft-light) và độ đậm */
  wash: string;
  washO: number;
  /** độ dài bóng đổ dưới chân, theo chiều cao người */
  shadowLen: number;
  // ánh sáng nhân vật
  shade: number;
  shadeTint: string;
  tint: string;
  tintO: number;
  rimO: number;
  /** bề rộng viền sáng quanh hình bóng (px màn hình) và độ đục */
  edge: number;
  edgeO: number;
};

export const GIO: Record<GioName, Gio> = {
  sang: {
    sky: ['#8FC8F0', '#CFE8F4', '#FFF1D6'], key: '#FFF1D2', ambient: '#5A6696', sunX: -0.8, sunY: 0.65, beamO: 0.36, bloomO: 0.35,
    mist: '#FFF6E6', mistO: 0.2, wash: '#FFF2D8', washO: 0.08, shadowLen: 0.9,
    shade: 0.4, shadeTint: '#5A5A8A', tint: '#FFF0D0', tintO: 0.04, rimO: 0.7, edge: 3.5, edgeO: 0.6,
  },
  trua: {
    sky: ['#5FB0EC', '#A8D8F4', '#EAF6FA'], key: '#FFFBEE', ambient: '#6A78A8', sunX: -0.3, sunY: 0.1, beamO: 0.2, bloomO: 0.25,
    mist: '#FFFFFF', mistO: 0.1, wash: '#FFFFFF', washO: 0.04, shadowLen: 0.28,
    shade: 0.35, shadeTint: '#5A5A7A', tint: '#FFFFFF', tintO: 0, rimO: 0.5, edge: 2.5, edgeO: 0.45,
  },
  chieu: {
    sky: ['#6FA8E0', '#F4D6A8', '#FFD08A'], key: '#FFD08A', ambient: '#6A4A7A', sunX: 0.7, sunY: 0.55, beamO: 0.4, bloomO: 0.42,
    mist: '#FFE2B0', mistO: 0.22, wash: '#FFC870', washO: 0.1, shadowLen: 0.8,
    shade: 0.5, shadeTint: '#6A3E5E', tint: '#FFC070', tintO: 0.07, rimO: 0.85, edge: 4.5, edgeO: 0.72,
  },
  hoangHon: {
    sky: ['#3A2A86', '#E0607E', '#FFB070'], key: '#FF9A5A', ambient: '#4A2460', sunX: 0.95, sunY: 0.92, beamO: 0.5, bloomO: 0.6,
    mist: '#FF9A8A', mistO: 0.26, wash: '#FF7A4A', washO: 0.16, shadowLen: 1.4,
    shade: 0.6, shadeTint: '#5A2E6E', tint: '#B0608A', tintO: 0.12, rimO: 0.95, edge: 6, edgeO: 0.85,
  },
  dem: {
    sky: ['#141E52', '#2A3A7E', '#4E68B8'], key: '#FFC27A', ambient: '#1C1A50', sunX: 1, sunY: 0.3, beamO: 0.28, bloomO: 0.7,
    mist: '#3A5A9A', mistO: 0.14, wash: '#2A3A8A', washO: 0.16, shadowLen: 0.5,
    shade: 0.8, shadeTint: '#2A2F66', tint: '#5A5AA6', tintO: 0.1, rimO: 1, edge: 5, edgeO: 0.85,
  },
};

/** Trộn hai giờ (u 0 → a, 1 → b): màu trộn hex, số nội suy. */
export const gioMix = (a: Gio, b: Gio, u: number): Gio => {
  const k = clamp01(u);
  const c = (x: string, y: string) => mixHex(x, y, k);
  const n = (x: number, y: number) => lerp(x, y, k);
  return {
    sky: [c(a.sky[0], b.sky[0]), c(a.sky[1], b.sky[1]), c(a.sky[2], b.sky[2])],
    key: c(a.key, b.key), ambient: c(a.ambient, b.ambient), sunX: n(a.sunX, b.sunX), sunY: n(a.sunY, b.sunY),
    beamO: n(a.beamO, b.beamO), bloomO: n(a.bloomO, b.bloomO), mist: c(a.mist, b.mist), mistO: n(a.mistO, b.mistO),
    wash: c(a.wash, b.wash), washO: n(a.washO, b.washO), shadowLen: n(a.shadowLen, b.shadowLen),
    shade: n(a.shade, b.shade), shadeTint: c(a.shadeTint, b.shadeTint), tint: c(a.tint, b.tint), tintO: n(a.tintO, b.tintO),
    rimO: n(a.rimO, b.rimO), edge: n(a.edge, b.edge), edgeO: n(a.edgeO, b.edgeO),
  };
};

/** Giờ theo khung: các khoá [khung, giờ] tăng dần, êm giữa hai khoá. Giờ có thể là tên hoặc một Gio tự chỉnh. */
export const gioAt = (t: number, keys: [number, GioName | Gio][]): Gio => {
  const g = (v: GioName | Gio): Gio => (typeof v === 'string' ? GIO[v] : v);
  if (t <= keys[0][0]) return g(keys[0][1]);
  for (let i = 0; i < keys.length - 1; i++) {
    const [f0, a] = keys[i];
    const [f1, b] = keys[i + 1];
    if (t <= f1) return gioMix(g(a), g(b), sm((t - f0) / Math.max(1, f1 - f0)));
  }
  return g(keys[keys.length - 1][1]);
};

/**
 * Ánh sáng nhân vật khớp với giờ: viền sáng màu nắng phía nắng, bóng chân dài theo độ thấp của nắng, áo đổi sáng tối.
 * `from` ghi đè phía đèn (vd đèn treo giữa hai người). Gần trưa (nắng gần giữa) viền tự nhẹ đi để đổi phía không giật.
 */
export const gioNv = (g: Gio, extra: Partial<NvLight> = {}): NvLight => {
  const fade = 0.35 + 0.65 * sm(Math.abs(g.sunX) / 0.35);
  const from: -1 | 1 = extra.from ?? (g.sunX < 0 ? -1 : 1);
  return {
    from, shade: g.shade, shadeTint: g.shadeTint, tint: g.tint, tintO: g.tintO,
    rim: g.key, rimO: g.rimO * fade, rimW: 1.7, turn: 0.7,
    edge: g.edge * fade, edgeO: g.edgeO, edgeC: g.key, edgeGlow: 0.25,
    cast: g.shadowLen, castX: extra.from ?? g.sunX, castC: mixHex(g.ambient, '#000000', 0.35), castO: 0.36,
    ...extra,
  };
};

/** Góc tia nắng so với phương thẳng đứng (độ, dương là nghiêng sang phải khi đi xuống): nắng trái thì tia đổ sang phải. */
export const gioGoc = (g: Gio): number => -g.sunX * (12 + 48 * g.sunY);

/** Phủ màu của giờ lên cả khung (toạ độ màn hình, đặt ngoài mọi Layer). */
export const GioPhu: React.FC<{ g: Gio; k?: number }> = ({ g, k = 1 }) => <Wash c={g.wash} o={g.washO * k} blend="soft-light" />;

// ------------------------------------------------------------------ ánh sáng vẽ
export type TiaSangProps = {
  id: string;
  t: number;
  /** tâm mép đầu tia (cửa sổ, khe mây) */
  x: number;
  y: number;
  /** bề rộng đầu tia, độ dài, góc so với phương đứng (độ; gioGoc(g) cho đúng giờ), độ loe thêm ở cuối */
  w: number;
  len: number;
  goc?: number;
  loe?: number;
  c?: string;
  o?: number;
  /** số hạt bụi lơ lửng trong tia (0 = không) */
  bui?: number;
  /** độ chập chờn khi mây trôi qua, 0..1 */
  chop?: number;
  seed?: number;
};

/** Toạ độ một điểm trong tia: u dọc tia 0..1, v ngang -0.5..0.5. */
const tiaPt = (p: TiaSangProps, u: number, v: number) => {
  const a = ((p.goc ?? 0) * Math.PI) / 180;
  const wu = p.w + (p.loe ?? p.w * 0.6) * u;
  return { x: p.x + Math.sin(a) * p.len * u + Math.cos(a) * wu * v, y: p.y + Math.cos(a) * p.len * u - Math.sin(a) * wu * v };
};

/** Tia sáng chéo: hai lớp (rộng mềm + lõi hẹp sáng), chập chờn nhẹ, bụi lơ lửng trôi trong tia. */
export const TiaSang: React.FC<TiaSangProps> = (p) => {
  const { id, t, c = '#FFE9BC', o = 0.35, bui = 22, chop = 0.3, seed = 1 } = p;
  const pts = (k: number) => [tiaPt(p, 0, -0.5 * k), tiaPt(p, 0, 0.5 * k), tiaPt(p, 1, 0.5 * k), tiaPt(p, 1, -0.5 * k)].map((q) => `${q.x.toFixed(1)},${q.y.toFixed(1)}`).join(' ');
  const cloud = 1 - chop * 0.35 * (0.5 + 0.5 * Math.sin(t / 53 + seed * 2.1)) * (0.5 + 0.5 * Math.sin(t / 19 + seed));
  return (
    <g>
      <Beam id={`${id}a`} points={pts(1)} c={c} o={o * cloud} blur={16} />
      <Beam id={`${id}b`} points={pts(0.45)} c={c} o={o * 0.8 * cloud} blur={6} />
      {bui > 0 ? <BuiTia p={p} n={bui} t={t} seed={seed} c={c} o={Math.min(1, o * 2.2) * cloud} /> : null}
    </g>
  );
};

/** Bụi trong tia: hạt nhỏ trôi rất chậm, lấp lánh khi qua phần sáng nhất giữa tia. */
const BuiTia: React.FC<{ p: TiaSangProps; n: number; t: number; seed: number; c: string; o: number }> = ({ p, n, t, seed, c, o }) => (
  <g style={{ mixBlendMode: 'screen' }}>
    {Array.from({ length: n }).map((_, i) => {
      const sp = 0.4 + hash(seed + 3, i);
      const u = wrap(hash(seed, i) + t * 0.0011 * sp * (hash(seed + 7, i) > 0.5 ? 1 : -0.6), 1);
      const v = (hash(seed + 1, i) - 0.5) * 0.8 + 0.06 * Math.sin(t / 47 * sp + i);
      const q = tiaPt(p, u, v);
      const tw = 0.45 + 0.55 * Math.sin(t / 11 * sp + i * 1.9);
      const r = 1.2 + hash(seed + 2, i) * 2.4;
      return <circle key={i} cx={q.x} cy={q.y} r={r} fill={mixHex(c, '#FFFFFF', 0.5)} opacity={o * clamp01(tw) * edgeFade(u, 1, 0.15) * (1 - Math.abs(v))} />;
    })}
  </g>
);

/** Quầng đèn có nhịp: lớp rộng mềm, lõi sáng, nhịp thở chậm và (tuỳ) chập chờn nhẹ như bóng sợi đốt. */
export const QuangDen: React.FC<{ id: string; t: number; x: number; y: number; r: number; c?: string; o?: number; nhip?: number; chop?: number; seed?: number }> = ({
  id, t, x, y, r, c = '#FFC46A', o = 0.6, nhip = 0.08, chop = 0, seed = 1,
}) => {
  const breath = 1 + nhip * Math.sin((t / 90) * Math.PI * 2 + seed);
  const flick = 1 - chop * 0.18 * hash(seed, Math.floor(t / 3));
  const k = breath * flick;
  return (
    <g>
      <Bloom id={`${id}w`} x={x} y={y} r={r * (1 + 0.04 * (k - 1))} c={c} o={o * 0.6 * k} mid={0.25} />
      <Bloom id={`${id}c`} x={x} y={y} r={r * 0.32} c={mixHex(c, '#FFF6E0', 0.6)} o={Math.min(1, o * 1.2 * k)} mid={0.5} />
    </g>
  );
};

/** Vũng sáng trên sàn có thở nhẹ theo đèn. */
export const VungSang: React.FC<{ id: string; t: number; x: number; y: number; rx: number; ry: number; c?: string; o?: number; nhip?: number }> = ({
  id, t, x, y, rx, ry, c = '#FFC46A', o = 0.45, nhip = 0.05,
}) => <Pool id={id} x={x} y={y} rx={rx} ry={ry} c={c} o={o * (1 + nhip * Math.sin((t / 90) * Math.PI * 2))} />;

/**
 * Vệt nắng hình ô cửa đổ trên sàn hay tường: một hình bình hành chia ô (khung cửa thành khe tối), mép mềm. `xien` là
 * độ xô ngang của cạnh dưới so với cạnh trên (px): nắng thấp thì xô dài; lấy từ giờ: `-g.sunX * h * (0.4 + g.sunY)`.
 */
export const VetNangSan: React.FC<{ x: number; y: number; w: number; h: number; xien: number; c?: string; o?: number; cot?: number; hang?: number }> = ({
  x, y, w, h, xien, c = '#FFE2A8', o = 0.35, cot = 2, hang = 2,
}) => {
  const g = Math.min(w, h) * 0.05;
  const cells: string[] = [];
  for (let i = 0; i < cot; i++) {
    for (let j = 0; j < hang; j++) {
      const a = j / hang;
      const b = (j + 1) / hang;
      const xl = (u: number, v: number) => x + u * w + v * xien;
      const x0 = i / cot;
      const x1 = (i + 1) / cot;
      const yy = (v: number) => y + v * h;
      cells.push(`M ${xl(x0, a) + g} ${yy(a) + g} L ${xl(x1, a) - g} ${yy(a) + g} L ${xl(x1, b) - g} ${yy(b) - g} L ${xl(x0, b) + g} ${yy(b) - g} Z`);
    }
  }
  return (
    <g style={{ mixBlendMode: 'screen' }} filter="url(#blur6)" opacity={o}>
      <path d={cells.join(' ')} fill={c} />
    </g>
  );
};

/** Sương nhiều lớp: dải nền mỏng và các đám sương mềm trôi ngang ở các tốc độ khác nhau (lớp xa chậm). */
export const SuongLop: React.FC<{ id: string; t: number; y: number; h: number; c?: string; o?: number; lop?: number; x0?: number; w?: number; toc?: number; seed?: number }> = ({
  id, t, y, h, c = '#FFE9C8', o = 0.25, lop = 3, x0 = -400, w = 2720, toc = 0.35, seed = 1,
}) => (
  <g>
    <defs>
      <radialGradient id={`${id}blob`}>
        <stop offset="0" stopColor={c} stopOpacity={1} />
        <stop offset="0.5" stopColor={c} stopOpacity={0.45} />
        <stop offset="1" stopColor={c} stopOpacity={0} />
      </radialGradient>
    </defs>
    <Mist id={`${id}base`} y={y} h={h} c={c} o={o * 0.6} x0={x0} w={w} />
    {Array.from({ length: lop * 6 }).map((_, i) => {
      const L = i % lop;
      const sp = toc * (0.5 + L * 0.5) * (hash(seed, i) > 0.5 ? 1 : 0.8);
      const bx = x0 + wrap(hash(seed + 1, i) * w + t * sp, w);
      const by = y + (hash(seed + 2, i) - 0.5) * h * 0.6 + Math.sin(t / 70 + i) * h * 0.04;
      const rx = h * (0.9 + hash(seed + 3, i) * 1.1);
      return <ellipse key={i} cx={bx} cy={by} rx={rx} ry={rx * 0.28} fill={`url(#${id}blob)`} opacity={o * (0.5 + 0.2 * L) * edgeFade(bx - x0, w, 300)} />;
    })}
  </g>
);

// ------------------------------------------------------------------ giấy, lá bay
export type GiayBayProps = {
  t: number;
  seed: number;
  n: number;
  vung: Vung;
  loai?: 'giay' | 'la' | 'canhHoa';
  /** gió ngang px/khung (âm là sang trái) */
  gio?: number;
  /** tốc độ rơi px/khung */
  roi?: number;
  /** cỡ (px thế giới) */
  s?: number;
  mau?: string[];
  o?: number;
};

const PIECE: Record<NonNullable<GiayBayProps['loai']>, (s: number, c: string) => React.ReactNode> = {
  giay: (s, c) => (
    <g>
      <rect x={-s * 0.5} y={-s * 0.36} width={s} height={s * 0.72} rx={s * 0.06} fill={c} />
      <path d={`M ${-s * 0.32} ${-s * 0.12} H ${s * 0.3} M ${-s * 0.32} ${s * 0.08} H ${s * 0.18}`} stroke={mixHex(c, '#6A5A7A', 0.45)} strokeWidth={s * 0.06} />
    </g>
  ),
  la: (s, c) => (
    <g>
      <path d={`M ${-s * 0.5} 0 Q 0 ${-s * 0.42} ${s * 0.5} 0 Q 0 ${s * 0.42} ${-s * 0.5} 0 Z`} fill={c} />
      <path d={`M ${-s * 0.5} 0 L ${s * 0.38} 0`} stroke={mixHex(c, '#3A2A1A', 0.35)} strokeWidth={s * 0.06} />
    </g>
  ),
  canhHoa: (s, c) => <ellipse cx={0} cy={0} rx={s * 0.42} ry={s * 0.26} fill={c} />,
};
const PIECE_C: Record<NonNullable<GiayBayProps['loai']>, string[]> = {
  giay: ['#FFFDF6', '#F4ECDC', '#FFF3C8'],
  la: ['#E8963A', '#D4682E', '#F2C14E', '#B85A2A'],
  canhHoa: ['#FFC6D2', '#FFE0E6', '#F7A8BC'],
};

/** Giấy, lá hay cánh hoa bay: trôi theo gió, rơi chậm, đung đưa và lật (co ngang theo cos). Quay vòng trong vùng, mờ ở mép. */
export const GiayBay: React.FC<GiayBayProps> = ({ t, seed, n, vung, loai = 'la', gio = 1.4, roi = 0.5, s = 18, mau, o = 1 }) => {
  const cols = mau ?? PIECE_C[loai];
  return (
    <g>
      {Array.from({ length: n }).map((_, i) => {
        const sp = 0.6 + hash(seed, i) * 0.8;
        const px = wrap(hash(seed + 1, i) * vung.w + t * gio * sp, vung.w);
        const py = wrap(hash(seed + 2, i) * vung.h + t * roi * sp, vung.h);
        const sway = Math.sin(t / (18 + 10 * hash(seed + 3, i)) + i) * s * 1.6;
        const rotA = t * (2 + 3 * hash(seed + 4, i)) * (i % 2 ? 1 : -1) + i * 47;
        const flip = Math.cos(t / (9 + 8 * hash(seed + 5, i)) + i * 1.3);
        const fade = edgeFade(px, vung.w, 80) * edgeFade(py, vung.h, 60);
        const sz = s * (0.7 + 0.6 * hash(seed + 6, i));
        return (
          <g key={i} transform={`translate(${(vung.x0 + px + sway).toFixed(1)} ${(vung.y0 + py).toFixed(1)}) rotate(${rotA.toFixed(1)}) scale(${(0.15 + 0.85 * Math.abs(flip)).toFixed(3)} 1)`} opacity={o * fade}>
            {PIECE[loai](sz, cols[i % cols.length])}
          </g>
        );
      })}
    </g>
  );
};

// ------------------------------------------------------------------ chim
/** Một con chim: bay (cánh chữ M theo `vo` -1 cụp .. 1 giương) hoặc đậu (`dau`), quay về `huong`. */
export const Chim: React.FC<{ x: number; y: number; s: number; vo?: number; c?: string; huong?: 1 | -1; dau?: boolean; mo?: number }> = ({
  x, y, s, vo = 0, c = '#3A2A4A', huong = 1, dau = false, mo = 0,
}) =>
  dau ? (
    <g transform={`translate(${x} ${y}) scale(${huong} 1)`}>
      <path d={`M ${-s * 0.9} ${-s * 0.25} L ${-s * 0.35} ${-s * 0.35} L ${-s * 0.35} ${-s * 0.1} Z`} fill={c} />
      <ellipse cx={0} cy={-s * 0.32} rx={s * 0.5} ry={s * 0.3} fill={c} />
      <circle cx={s * 0.42 + mo * s * 0.2} cy={-s * 0.6 + mo * s * 0.35} r={s * 0.22} fill={c} />
      <path d={`M ${s * 0.6 + mo * s * 0.2} ${-s * 0.6 + mo * s * 0.35} l ${s * 0.22} ${s * 0.05} l ${-s * 0.2} ${s * 0.08} Z`} fill="#F2A63A" />
      <path d={`M ${-s * 0.1} ${-s * 0.05} V ${0} M ${s * 0.12} ${-s * 0.05} V ${0}`} stroke="#F2A63A" strokeWidth={s * 0.07} />
    </g>
  ) : (
    <g transform={`translate(${x} ${y}) scale(${huong} 1)`}>
      <path
        d={`M ${-s} ${-vo * s * 0.55} Q ${-s * 0.45} ${-s * 0.25 - vo * s * 0.3} 0 0 Q ${s * 0.45} ${-s * 0.25 - vo * s * 0.3} ${s} ${-vo * s * 0.55}`}
        stroke={c} strokeWidth={s * 0.16} fill="none" strokeLinecap="round" strokeLinejoin="round"
      />
      <ellipse cx={s * 0.05} cy={s * 0.04} rx={s * 0.26} ry={s * 0.12} fill={c} />
    </g>
  );

/** Nhịp vỗ cánh của một con chim: vỗ từng đợt rồi lượn (cánh giữ ngang hơi giương). */
const voCanh = (t: number, seed: number, i: number): number => {
  const rate = 0.42 + 0.12 * hash(seed + 9, i);
  const burst = sm((Math.sin(t / (34 + 14 * hash(seed + 8, i)) + i * 2.1) + 0.2) * 2.5);
  return burst * Math.sin(t * rate + i * 1.7) + (1 - burst) * 0.25;
};

/**
 * Đàn chim bay ngang theo đội hình chữ V lỏng, lượn sóng nhẹ, vỗ cánh từng đợt. Đi từ x0 tới x1 trong `dai` khung kể
 * từ `batDau`, lặp lại mỗi `lap` khung (0 = một lần). Đặt ở lớp xa (p 0,05–0,3) cho trời, p 0,5–1 cho chim gần.
 */
export const DanChim: React.FC<{ t: number; seed: number; n: number; x0: number; x1: number; y: number; dai: number; batDau?: number; lap?: number; s?: number; c?: string; song?: number }> = ({
  t, seed, n, x0, x1, y, dai, batDau = 0, lap = 0, s = 12, c = '#3A2A4A', song = 30,
}) => {
  const tt = lap > 0 ? wrap(t - batDau, lap) : t - batDau;
  const u = tt / dai;
  if (u < -0.2 || u > 1.4) return null;
  const huong: 1 | -1 = x1 >= x0 ? 1 : -1;
  return (
    <g>
      {Array.from({ length: n }).map((_, i) => {
        const row = Math.ceil(i / 2);
        const side = i === 0 ? 0 : i % 2 ? 1 : -1;
        const bx = lerp(x0, x1, u) - huong * row * s * (2.6 + hash(seed, i));
        const by = y + side * row * s * 1.3 + Math.sin(t / 40 + i * 0.7) * song * 0.3 + Math.sin(u * Math.PI * 2 + seed) * song + (hash(seed + 1, i) - 0.5) * s;
        return <Chim key={i} x={bx} y={by} s={s * (0.85 + 0.3 * hash(seed + 2, i))} vo={voCanh(t, seed, i)} c={c} huong={huong} />;
      })}
    </g>
  );
};

// ------------------------------------------------------------------ xe, máy bay xa
export type XeXaProps = {
  t: number;
  loai: 'mayBay' | 'xe' | 'xeBuyt';
  /** đường đi: từ x0 tới x1 ở độ cao y (chân bánh hoặc thân máy bay) */
  x0: number;
  x1: number;
  y: number;
  /** số khung cho một lượt, khung bắt đầu, lặp mỗi `lap` khung (0 = một lần) */
  dai: number;
  batDau?: number;
  lap?: number;
  /** cỡ: chiều dài thân (px thế giới) */
  s?: number;
  c?: string;
  /** bật đèn (đêm) 0..1 */
  den?: number;
};

const MayBay: React.FC<{ s: number; c: string; t: number; den: number; vet: number }> = ({ s, c, t, den, vet }) => (
  <g>
    <defs>
      <linearGradient id="songVet" x1="1" y1="0" x2="0" y2="0">
        <stop offset="0" stopColor="#FFFFFF" stopOpacity={0.7} />
        <stop offset="1" stopColor="#FFFFFF" stopOpacity={0} />
      </linearGradient>
    </defs>
    <rect x={-s * 0.5 - vet} y={-s * 0.03} width={vet} height={s * 0.06} fill="url(#songVet)" />
    <path d={`M ${-s * 0.5} 0 Q ${-s * 0.45} ${-s * 0.07} ${-s * 0.3} ${-s * 0.06} L ${s * 0.42} ${-s * 0.05} Q ${s * 0.52} 0 ${s * 0.42} ${s * 0.04} L ${-s * 0.4} ${s * 0.04} Z`} fill={c} />
    <path d={`M ${-s * 0.42} ${-s * 0.05} L ${-s * 0.5} ${-s * 0.2} L ${-s * 0.36} ${-s * 0.2} L ${-s * 0.26} ${-s * 0.05} Z`} fill={c} />
    <path d={`M ${-s * 0.02} 0 L ${-s * 0.18} ${s * 0.2} L ${-s * 0.06} ${s * 0.2} L ${s * 0.14} 0 Z`} fill={mixHex(c, '#000000', 0.15)} />
    {den > 0 ? <circle cx={s * 0.05} cy={s * 0.04} r={s * 0.03} fill="#FF5A4A" opacity={den * (Math.floor(t / 15) % 2 ? 1 : 0.15)} /> : null}
  </g>
);

const XeHoi: React.FC<{ s: number; c: string; t: number; den: number; buyt: boolean }> = ({ s, c, t, den, buyt }) => {
  const h = buyt ? s * 0.42 : s * 0.3;
  const bob = Math.sin(t * 0.9) * s * 0.006;
  const win = mixHex('#BFE4F4', '#FFD27A', den);
  return (
    <g transform={`translate(0 ${bob})`}>
      {buyt ? (
        <rect x={-s * 0.5} y={-h - s * 0.06} width={s} height={h} rx={s * 0.06} fill={c} />
      ) : (
        <path d={`M ${-s * 0.5} ${-s * 0.08} L ${-s * 0.5} ${-h * 0.62} L ${-s * 0.26} ${-h * 0.66} L ${-s * 0.14} ${-h - s * 0.04} L ${s * 0.22} ${-h - s * 0.04} L ${s * 0.34} ${-h * 0.66} L ${s * 0.5} ${-h * 0.56} L ${s * 0.5} ${-s * 0.08} Z`} fill={c} />
      )}
      {(buyt ? [-0.4, -0.2, 0, 0.2] : [-0.1, 0.12]).map((u, i) => (
        <rect key={i} x={s * u} y={-h - s * 0.02 + (buyt ? s * 0.05 : s * 0.02)} width={s * (buyt ? 0.16 : 0.14)} height={h * 0.32} rx={s * 0.02} fill={win} />
      ))}
      {[-0.3, 0.3].map((u, i) => (
        <circle key={i} cx={s * u} cy={-s * 0.06} r={s * 0.085} fill="#2A2238" />
      ))}
      {den > 0 ? <Bloom id="songDenXe" x={s * 0.52} y={-s * 0.14} r={s * 0.35} c="#FFE6A8" o={0.7 * den} /> : null}
    </g>
  );
};

/** Xe hơi, xe buýt hay máy bay đi ngang xa (đặt ở lớp p 0,05–0,5). Máy bay kéo vệt khói dài dần; xe nảy nhẹ, bật đèn đêm. */
export const XeXa: React.FC<XeXaProps> = ({ t, loai, x0, x1, y, dai, batDau = 0, lap = 0, s = 80, c, den = 0 }) => {
  const tt = lap > 0 ? wrap(t - batDau, lap) : t - batDau;
  const u = tt / dai;
  if (u < 0 || u > 1) return null;
  const huong = x1 >= x0 ? 1 : -1;
  const x = lerp(x0, x1, u);
  const body =
    loai === 'mayBay' ? (
      <MayBay s={s} c={c ?? '#F4F0F6'} t={t} den={den} vet={Math.min(s * 6, Math.abs(x1 - x0) * u)} />
    ) : (
      <XeHoi s={s} c={c ?? (loai === 'xeBuyt' ? '#F2B632' : '#E2603E')} t={t} den={den} buyt={loai === 'xeBuyt'} />
    );
  return <g transform={`translate(${x.toFixed(1)} ${y}) scale(${huong} 1)`}>{body}</g>;
};

// ------------------------------------------------------------------ người nền
export type ViecNen = 'diQua' | 'noiChuyen' | 'cuiNhat' | 'vayTay' | 'dung';

/** Tư thế người nền (độ): chân trước/sau, tay trái/phải (0 buông, 180 giơ thẳng lên), nghiêng thân, cúi đầu, nảy, xoay cả người. */
export type TuTheNen = { chanA: number; chanB: number; tayA: number; tayB: number; nghieng: number; cui: number; nay: number; xoay?: number };
const TT0: TuTheNen = { chanA: 0, chanB: 0, tayA: 8, tayB: 8, nghieng: 0, cui: 0, nay: 0 };

/** Tư thế theo việc và khung (đã cộng lệch pha). Mỗi việc là một vòng lặp chậm. */
export const tuTheNen = (viec: ViecNen, f: number): TuTheNen => {
  if (viec === 'diQua') {
    const ph = f * 0.22;
    return { ...TT0, chanA: Math.sin(ph) * 24, chanB: -Math.sin(ph) * 24, tayA: -Math.sin(ph) * 18 + 6, tayB: Math.sin(ph) * 18 + 6, nay: Math.abs(Math.cos(ph)) * 1.6 };
  }
  if (viec === 'noiChuyen') {
    const g = sm((Math.sin(f / 37) - 0.3) * 2);
    return { ...TT0, tayB: 8 + g * (55 + 15 * Math.sin(f / 6)), cui: Math.sin(f / 23) * 4, nghieng: Math.sin(f / 61) * 3 };
  }
  if (viec === 'cuiNhat') {
    const c = wrap(f, 160);
    const down = sm((c - 50) / 18) * (1 - sm((c - 100) / 18));
    return { ...TT0, nghieng: down * 62, cui: down * 20, tayA: 8 - down * 50, tayB: 8 + down * 40, chanA: down * 10, chanB: -down * 6 };
  }
  if (viec === 'vayTay') {
    const c = wrap(f, 130);
    const up = sm((c - 20) / 8) * (1 - sm((c - 70) / 10));
    return { ...TT0, tayB: 8 + up * (150 + 22 * Math.sin(f * 0.5)), cui: -up * 4 };
  }
  return { ...TT0, nghieng: Math.sin(f / 70) * 2, tayA: 8 + Math.sin(f / 50) * 3 };
};

export type NguoiNenProps = {
  t: number;
  viec?: ViecNen;
  /** chân (toạ độ thế giới) và chiều cao (px thế giới) */
  x: number;
  y: number;
  h: number;
  ao?: string;
  quan?: string;
  da?: string;
  toc?: string;
  huong?: 1 | -1;
  /** lệch pha (khung): hai người cùng việc đặt pha khác nhau để không động đồng loạt */
  pha?: number;
  /** đi qua: chạy giữa x0..x1 (quay vòng) với vận tốc v px/khung; x là điểm xuất phát */
  x0?: number;
  x1?: number;
  v?: number;
  /** nhoà vào nền: trộn mọi màu về `nen` (0..1, mặc định 0,35) để không cướp mắt khỏi nhân vật chính */
  mo?: number;
  nen?: string;
  o?: number;
  /** ghi đè tư thế (gag) */
  tuThe?: TuTheNen;
};

/** Vị trí x của người đi qua (quay vòng trong x0..x1, mờ ở hai đầu) và hướng đi. */
const diQuaX = (p: NguoiNenProps, f: number) => {
  const v = p.v ?? 1.2;
  const x0 = p.x0 ?? p.x - 400;
  const x1 = p.x1 ?? p.x + 400;
  const w = x1 - x0;
  const off = wrap(p.x - x0 + f * v, w);
  return { x: x0 + off, fade: edgeFade(off, w, 60), huong: (v >= 0 ? 1 : -1) as 1 | -1 };
};

/** Người nền vẽ gọn: đầu tròn có mái tóc, thân áo bo tròn, tay chân nét. Nhỏ, màu nhoà vào nền, chuyển động chậm. */
export const NguoiNen: React.FC<NguoiNenProps> = (p) => {
  const f = p.t + (p.pha ?? 0);
  const viec = p.viec ?? 'dung';
  const walk = viec === 'diQua' ? diQuaX(p, f) : { x: p.x, fade: 1, huong: p.huong ?? 1 };
  const T = p.tuThe ?? tuTheNen(viec, f);
  const m = (c: string) => mixHex(c, p.nen ?? '#B8A8C8', p.mo ?? 0.35);
  const u = p.h / 100;
  const ao = m(p.ao ?? '#5A8AC0');
  const quan = m(p.quan ?? '#3A3A5A');
  const da = m(p.da ?? '#F2C4A0');
  const toc = m(p.toc ?? '#3A2430');
  const leg = (a: number) => `M 0 -36 L ${(Math.sin((a * Math.PI) / 180) * 36).toFixed(1)} ${(-36 + Math.cos((a * Math.PI) / 180) * 36).toFixed(1)}`;
  const arm = (a: number, s: number) => `M ${s * 10} -64 l ${(s * Math.sin((a * Math.PI) / 180) * 25).toFixed(1)} ${(Math.cos((a * Math.PI) / 180) * 25).toFixed(1)}`;
  return (
    <g transform={`translate(${walk.x.toFixed(1)} ${p.y}) scale(${walk.huong * u} ${u}) rotate(${T.xoay ?? 0}) translate(0 ${-T.nay})`} opacity={(p.o ?? 1) * walk.fade}>
      <ellipse cx={0} cy={0} rx={16} ry={3} fill="#000" opacity={0.12} />
      <g stroke={quan} strokeWidth={8} strokeLinecap="round" fill="none">
        <path d={leg(T.chanA)} />
        <path d={leg(T.chanB)} />
      </g>
      <g transform={`rotate(${T.nghieng} 0 -36)`}>
        <path d={arm(T.tayA, -1)} stroke={mixHex(ao, '#000000', 0.12)} strokeWidth={7} strokeLinecap="round" />
        <rect x={-13} y={-70} width={26} height={36} rx={12} fill={ao} />
        <g transform={`rotate(${T.cui} 0 -70)`}>
          <circle cx={0} cy={-85} r={16} fill={da} />
          <path d="M -16.8 -85 Q -17.5 -105 0 -104 Q 17.5 -105 16.8 -85 Q 7 -95 -16.8 -85 Z" fill={toc} />
        </g>
        <path d={arm(T.tayB, 1)} stroke={ao} strokeWidth={7} strokeLinecap="round" />
      </g>
    </g>
  );
};

const AO_NEN = ['#5A8AC0', '#C05A6A', '#6AA87A', '#D9A040', '#8A6AB0', '#4AA0A8', '#C87A50'];
const TOC_NEN = ['#3A2430', '#5A3A28', '#2A2238', '#7A4A2A', '#1E1A2A'];
const VIEC_NEN: ViecNen[] = ['diQua', 'noiChuyen', 'dung', 'cuiNhat', 'vayTay', 'noiChuyen', 'diQua'];

/**
 * Một đám người nền rải trong vùng theo seed: người xa (y nhỏ) nhỏ hơn, mỗi người một việc, một màu áo, một pha.
 * `hXa`, `hGan` là chiều cao ở mép trên và mép dưới vùng. Người đi qua chạy trong toàn bề ngang vùng.
 */
export const DamNguoiNen: React.FC<{ t: number; seed: number; n: number; vung: Vung; hXa: number; hGan: number; viec?: ViecNen[]; mo?: number; nen?: string; o?: number }> = ({
  t, seed, n, vung, hXa, hGan, viec = VIEC_NEN, mo, nen, o,
}) => {
  const ppl = Array.from({ length: n }).map((_, i) => ({ i, d: hash(seed + 1, i) })).sort((a, b) => a.d - b.d);
  return (
    <g>
      {ppl.map(({ i, d }) => {
        const v = viec[i % viec.length];
        const y = vung.y0 + d * vung.h;
        return (
          <NguoiNen
            key={i} t={t} viec={v} x={vung.x0 + hash(seed, i) * vung.w} y={y} h={lerp(hXa, hGan, d)}
            ao={AO_NEN[i % AO_NEN.length]} toc={TOC_NEN[i % TOC_NEN.length]} huong={hash(seed + 2, i) > 0.5 ? 1 : -1}
            pha={Math.floor(hash(seed + 3, i) * 400)} x0={vung.x0} x1={vung.x0 + vung.w} v={(hash(seed + 4, i) > 0.5 ? 1 : -1) * (0.6 + 0.5 * hash(seed + 5, i)) * lerp(0.6, 1, d)}
            mo={mo} nen={nen} o={o}
          />
        );
      })}
    </g>
  );
};

// ------------------------------------------------------------------ gag nền
/** Tượng bán thân trên bệ (đồ của gag chim đậu đầu tượng): chân bệ ở (x, y), cao h, đỉnh đầu ở y - h. */
export const Tuong: React.FC<{ x: number; y: number; h: number; c?: string }> = ({ x, y, h, c = '#B9B2C8' }) => {
  const u = h / 100;
  const dk = mixHex(c, '#3A2A4A', 0.35);
  return (
    <g transform={`translate(${x} ${y}) scale(${u})`}>
      <rect x={-22} y={-40} width={44} height={40} fill={dk} />
      <rect x={-26} y={-44} width={52} height={7} fill={c} />
      <path d="M -24 -44 Q -22 -66 0 -68 Q 22 -66 24 -44 Z" fill={c} />
      <ellipse cx={0} cy={-84} rx={14} ry={16} fill={c} />
      <path d="M -14 -84 Q -6 -80 0 -84" stroke={dk} strokeWidth={1.4} fill="none" />
    </g>
  );
};

export type GagNenProps = {
  t: number;
  loai: 'vap' | 'chimDau';
  /** khung xảy ra cú gag (vấp; chim chạm đầu tượng) */
  at: number;
  /** chỗ xảy ra: chỗ vấp (chân) hoặc chân bệ tượng */
  x: number;
  y: number;
  /** cỡ: chiều cao người vấp hoặc chiều cao tượng (px thế giới) */
  h: number;
  /** vấp: vận tốc đi px/khung (dấu là hướng); chim: số khung đậu trước khi bay đi */
  v?: number;
  dau?: number;
  ao?: string;
  mo?: number;
  nen?: string;
};

/** Tư thế và độ dời của người vấp quanh khung `at`: vấp chới với, ngã sấp, nằm, đứng dậy phủi, đi tiếp. */
const vapPose = (dt: number): { T: TuTheNen; dx: number; walk: boolean } => {
  if (dt < 0) return { T: tuTheNen('diQua', dt), dx: dt, walk: true };
  if (dt < 9) {
    const k = dt / 9;
    return { T: { ...TT0, nghieng: 30 * k, tayA: 120 * k, tayB: 150 * k, chanA: -25, chanB: 30 * k, cui: -10, nay: 6 * Math.sin(k * Math.PI) }, dx: dt * 1.3, walk: false };
  }
  const down = 1 - sm((dt - 40) / 14);
  if (dt < 60) return { T: { ...TT0, xoay: 82 * down * sm((dt - 9) / 4), tayA: 160 * down, tayB: 170 * down, chanB: 10 * down }, dx: 12, walk: false };
  return { T: tuTheNen('diQua', dt - 60), dx: 12 + (dt - 60), walk: true };
};

/** Bụi tung lên khi ngã (vài vòng tròn nở ra rồi tan). */
const BuiNga: React.FC<{ x: number; y: number; h: number; dt: number }> = ({ x, y, h, dt }) =>
  dt < 12 || dt > 40 ? null : (
    <g opacity={0.55 * (1 - (dt - 12) / 28)}>
      {[-1, -0.4, 0.3, 0.9].map((u, i) => (
        <circle key={i} cx={x + u * h * 0.35 * (1 + (dt - 12) / 20)} cy={y - h * 0.04 - ((dt - 12) / 28) * h * 0.08} r={h * (0.04 + 0.03 * ((dt - 12) / 28))} fill="#F4E6D0" />
      ))}
    </g>
  );

/** Gag vấp: một người nền đi tới, vấp, ngã sấp có bụi, nằm, đứng dậy đi tiếp. Nhỏ và nhoà như mọi người nền. */
const GagVap: React.FC<GagNenProps> = ({ t, at, x, y, h, v = 1.1, ao = '#C05A6A', mo, nen }) => {
  const dt = t - at;
  const P = vapPose(dt);
  const dir = v >= 0 ? 1 : -1;
  const px = x + P.dx * Math.abs(v) * dir;
  if (Math.abs(px - x) > 900) return null;
  return (
    <g>
      <NguoiNen t={t} x={px} y={y} h={h} huong={dir as 1 | -1} ao={ao} tuThe={P.T} mo={mo} nen={nen} />
      <BuiNga x={x + dir * h * 0.5} y={y} h={h} dt={dt} />
    </g>
  );
};

/** Đường chim bay vào đậu đầu tượng: vòng cung xuống từ trên cao, đậu, mổ, rồi vụt bay đi phía bên kia. */
const chimDauPos = (dt: number, tx: number, ty: number, s: number, dau: number) => {
  if (dt < 0) {
    const k = clamp01(1 + dt / 40);
    return { x: tx - (1 - k) * s * 40, y: ty - Math.sin((1 - k) * Math.PI * 0.5) * s * 22, vo: Math.sin(dt * 0.6), dau: false, ok: k > 0 };
  }
  if (dt < dau) return { x: tx, y: ty, vo: 0, dau: true, ok: true };
  const k = (dt - dau) / 40;
  return { x: tx + k * s * 45, y: ty - Math.pow(k, 0.7) * s * 26, vo: Math.sin(dt * 0.7), dau: false, ok: k < 1 };
};

/** Gag chim đậu đầu tượng: chim lượn tới, đậu, mổ hai lần, tượng bị «đội chim», rồi chim bay đi. */
const GagChimDau: React.FC<GagNenProps> = ({ t, at, x, y, h, dau = 70 }) => {
  const dt = t - at;
  const s = h * 0.13;
  const head = { x, y: y - h * 0.995 };
  const c = chimDauPos(dt, head.x, head.y, s, dau);
  const peck = c.dau ? Math.max(0, Math.sin(clamp01((dt - 18) / 22) * Math.PI * 2)) : 0;
  return (
    <g>
      <Tuong x={x} y={y} h={h} />
      {c.ok ? <Chim x={c.x} y={c.y} s={s} vo={c.vo} dau={c.dau} mo={peck} c="#4A3A5A" /> : null}
    </g>
  );
};

/** Gag nền: sự kiện nhỏ hài ở hậu cảnh kích hoạt ở khung `at` (vấp ngã; chim đậu đầu tượng). Mỗi 30–40 s một cái. */
export const GagNen: React.FC<GagNenProps> = (p) => (p.loai === 'vap' ? <GagVap {...p} /> : <GagChimDau {...p} />);
