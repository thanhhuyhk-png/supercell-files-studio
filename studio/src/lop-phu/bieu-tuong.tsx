import React from 'react';
import { random, spring, interpolate, Easing } from 'remotion';
import { FONT } from '../engine/fonts';
import { soNghin, tr } from './ngon-ngu';

// Bộ biểu tượng và chữ 2D của Goha cho lớp phủ lồng cảnh 3D. Ngôn ngữ hình: giấy cắt dán (cùng chất với tóc giấy của
// nhân vật): mép xé răng cưa không đều, viền espresso dày, bóng đổ cứng lệch xuống phải, tông Cà phê đêm (đen, nâu, tím).
// Học chức năng của thể loại (ký hiệu cảm xúc, chữ nổ, nhãn, chú thích, bảng đếm), không chép hình của kênh mẫu.

export const MAU = {
  den: '#140D0B', espresso: '#2E1E18', nau: '#6B4A3A', dong: '#C27A3A', caramel: '#D29A4A', latte: '#EAD4BA',
  kem: '#F6E8D2', tim: '#8E6E8E', timSang: '#C2A0E6', caTim: '#5A3450', man: '#A8456A', kraft: '#C9A27A', lavender: '#CDB8F0',
};
const VIEN = 5; // độ dày viền espresso ở cỡ biểu tượng 100 px
const BONG = { dx: 5, dy: 7, o: 0.55 };

export type Diem = { x: number; y: number };

/** Nảy vào: lò xo vượt quá 1 rồi về, kiểu bật của giấy. */
export const nay = (f: number, fps: number, damping = 9) =>
  f < 0 ? 0 : spring({ frame: f, fps, config: { damping, stiffness: 190, mass: 0.6 } });

/** Mờ ra trong 6 khung trước khi hết. */
export const mo = (f: number, het?: number) => (het === undefined ? 1 : interpolate(f, [het - 6, het], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));

/** Đường viền giấy xé quanh một elip: nhiều răng nhỏ không đều (không phải ngôi sao đều cánh). */
export const giayXe = (rx: number, ry: number, seed: string, rang = 46, sau = 0.09): string => {
  const pts: string[] = [];
  for (let i = 0; i < rang; i++) {
    const a = (i / rang) * Math.PI * 2;
    const k = 1 - (i % 2 ? sau * (0.5 + random(`${seed}${i}`)) : sau * 0.3 * random(`${seed}b${i}`));
    pts.push(`${(Math.cos(a) * rx * k).toFixed(1)},${(Math.sin(a) * ry * k).toFixed(1)}`);
  }
  return `M${pts.join('L')}Z`;
};

/** Một mảnh giấy: bóng cứng, nền, viền espresso. */
const Manh: React.FC<{ d: string; fill: string; s?: number; bong?: boolean }> = ({ d, fill, s = 1, bong = true }) => (
  <>
    {bong ? <path d={d} transform={`translate(${BONG.dx * s},${BONG.dy * s})`} fill={MAU.den} opacity={BONG.o} /> : null}
    <path d={d} fill={fill} stroke={MAU.den} strokeWidth={VIEN * s} strokeLinejoin="round" />
  </>
);

const Chu: React.FC<{ y?: number; size: number; fill: string; children: React.ReactNode; font?: string; w?: number; stroke?: number; ls?: number; anchor?: 'middle' | 'start' }> = ({
  y = 0, size, fill, children, font = FONT.title, w = 800, stroke = 0, ls = 0, anchor = 'middle',
}) => (
  <text y={y} textAnchor={anchor} dominantBaseline="central" fontFamily={font} fontWeight={w} fontSize={size} fill={fill}
    stroke={stroke ? MAU.den : undefined} strokeWidth={stroke} paintOrder="stroke" strokeLinejoin="round" letterSpacing={ls}>
    {children}
  </text>
);

/** Chữ nổ âm thanh: hai lớp giấy xé (cà tím dưới, caramel trên), chữ kem viền đậm, nghiêng. */
export const ChuNo: React.FC<{ p: Diem; chu: string; f: number; fps: number; co: number; seed: string }> = ({ p, chu, f, fps, co, seed }) => {
  const k = nay(f, fps, 8);
  const rung = f < 8 ? Math.sin(f * 2.2) * (8 - f) * 0.6 : 0;
  const rx = Math.max(co * 0.62, chu.length * co * 0.2 + co * 0.28);
  const ry = co * 0.44;
  const s = co / 100;
  return (
    <g transform={`translate(${p.x},${p.y}) rotate(${-7 + rung}) scale(${k})`}>
      <g transform="rotate(9) scale(1.12)"><Manh d={giayXe(rx, ry, `${seed}n`, 54, 0.16)} fill={MAU.caTim} s={s} /></g>
      <Manh d={giayXe(rx, ry, seed, 50, 0.12)} fill={MAU.caramel} s={s} bong={false} />
      <g transform="skewX(-8)">
        <Chu size={co * 0.42} fill={MAU.kem} stroke={co * 0.08} ls={co * 0.01}>{chu}</Chu>
      </g>
    </g>
  );
};

/** Tia ý tưởng: sao bốn cánh cong bằng giấy caramel, hai sao nhỏ, toả quầng ấm. Thay chức năng "bóng đèn". */
export const TiaYTuong: React.FC<{ p: Diem; f: number; fps: number; co: number }> = ({ p, f, fps, co }) => {
  const k = nay(f, fps, 7);
  const sao = (r: number) => `M0,${-r} Q${r * 0.16},${-r * 0.16} ${r},0 Q${r * 0.16},${r * 0.16} 0,${r} Q${-r * 0.16},${r * 0.16} ${-r},0 Q${-r * 0.16},${-r * 0.16} 0,${-r}Z`;
  const nhap = 0.75 + 0.25 * Math.sin(f * 0.5);
  const s = co / 100;
  return (
    <g transform={`translate(${p.x},${p.y}) scale(${k}) rotate(${f * 0.6})`}>
      <circle r={co * 0.62} fill={MAU.caramel} opacity={0.22 * nhap} />
      <Manh d={sao(co * 0.5)} fill={MAU.caramel} s={s} />
      <path d={sao(co * 0.22)} fill={MAU.kem} />
      <g transform={`translate(${co * 0.55},${-co * 0.38}) scale(${0.32 + 0.06 * nhap})`}><Manh d={sao(co * 0.5)} fill={MAU.latte} s={s * 2} /></g>
      <g transform={`translate(${-co * 0.5},${co * 0.42}) scale(0.22)`}><Manh d={sao(co * 0.5)} fill={MAU.timSang} s={s * 3} /></g>
    </g>
  );
};

/** Giọt mồ hôi: giọt giấy lavender viền espresso, chấm sáng, trượt xuống chậm. */
export const GiotMoHoi: React.FC<{ p: Diem; f: number; fps: number; co: number; ben: number }> = ({ p, f, fps, co, ben }) => {
  const k = nay(f, fps, 10);
  const truot = Math.min(1, f / (fps * 1.6)) * co * 0.35;
  const giot = (dx: number, dy: number, r: number, i: number) => (
    <g key={i} transform={`translate(${dx},${dy + truot * (1 - i * 0.4)}) rotate(${ben * -14})`}>
      <Manh d={`M0,${-r * 1.7} C${r * 0.5},${-r * 0.7} ${r},${-r * 0.2} ${r},${r * 0.25} A${r},${r} 0 0 1 ${-r},${r * 0.25} C${-r},${-r * 0.2} ${-r * 0.5},${-r * 0.7} 0,${-r * 1.7}Z`} fill={MAU.lavender} s={r / 30} />
      <ellipse cx={-r * 0.35} cy={0} rx={r * 0.18} ry={r * 0.32} fill={MAU.kem} opacity={0.9} />
    </g>
  );
  return (
    <g transform={`translate(${p.x},${p.y}) scale(${k})`}>
      {giot(0, 0, co * 0.5, 0)}
      {f > fps * 0.25 ? giot(ben * co * 0.6, co * 0.55, co * 0.28, 1) : null}
    </g>
  );
};

/** Dấu bật "!" / "?": chữ to bằng giấy caramel viền đậm, ba tia giấy ngắn, bật trong 2–3 khung. */
export const DauBat: React.FC<{ p: Diem; chu: string; f: number; fps: number; co: number }> = ({ p, chu, f, fps, co }) => {
  const k = nay(f, fps, 6);
  const tia = [-38, 0, 38].map((a, i) => {
    const r0 = co * 0.62, r1 = co * 0.86;
    const ra = ((a - 90) * Math.PI) / 180;
    return <line key={i} x1={Math.cos(ra) * r0} y1={Math.sin(ra) * r0 + co * 0.05} x2={Math.cos(ra) * r1} y2={Math.sin(ra) * r1 + co * 0.05} stroke={MAU.latte} strokeWidth={co * 0.07} strokeLinecap="round" />;
  });
  return (
    <g transform={`translate(${p.x},${p.y}) scale(${k}) rotate(${chu.includes('?') ? 8 : -6})`}>
      {tia}
      <g transform={`translate(${BONG.dx},${BONG.dy})`} opacity={BONG.o}><Chu size={co * 1.05} fill={MAU.den}>{chu}</Chu></g>
      <Chu size={co * 1.05} fill={chu.includes('?') ? MAU.timSang : MAU.caramel} stroke={co * 0.09}>{chu}</Chu>
    </g>
  );
};

/** Tim giấy mận, bay lên chậm, phập phồng. */
export const TimGiay: React.FC<{ p: Diem; f: number; fps: number; co: number }> = ({ p, f, fps, co }) => {
  const k = nay(f, fps, 9) * (1 + 0.05 * Math.sin(f * 0.35));
  const r = co * 0.5;
  const d = `M0,${r * 0.9} C${-r * 1.2},${r * 0.1} ${-r * 1.05},${-r * 0.95} ${-r * 0.5},${-r * 0.95} C${-r * 0.2},${-r * 0.95} 0,${-r * 0.7} 0,${-r * 0.45} C0,${-r * 0.7} ${r * 0.2},${-r * 0.95} ${r * 0.5},${-r * 0.95} C${r * 1.05},${-r * 0.95} ${r * 1.2},${r * 0.1} 0,${r * 0.9}Z`;
  const bay = -Math.min(1, f / (fps * 2)) * co * 0.3;
  return (
    <g transform={`translate(${p.x},${p.y + bay}) scale(${k}) rotate(-8)`}>
      <Manh d={d} fill={MAU.man} s={co / 100} />
      <ellipse cx={-r * 0.45} cy={-r * 0.45} rx={r * 0.18} ry={r * 0.12} fill={MAU.kem} opacity={0.8} transform={`rotate(-35 ${-r * 0.45} ${-r * 0.45})`} />
    </g>
  );
};

/** Ba chữ z viết tay bay chéo lên, mờ dần, lặp. */
export const Zzz: React.FC<{ p: Diem; f: number; fps: number; co: number; ben: number }> = ({ p, f, fps, co, ben }) => (
  <g transform={`translate(${p.x},${p.y})`}>
    {[0, 1, 2].map((i) => {
      const t = ((f / fps + i * 0.6) % 1.8) / 1.8;
      return (
        <g key={i} opacity={interpolate(t, [0, 0.2, 0.8, 1], [0, 1, 1, 0])} transform={`translate(${ben * t * co * 0.9},${-t * co * 1.1}) rotate(${ben * 12})`}>
          <Chu size={co * (0.35 + i * 0.12)} fill={MAU.latte} font={FONT.hand} w={400} stroke={co * 0.05}>z</Chu>
        </g>
      );
    })}
  </g>
);

/** Thẻ nhãn treo: thẻ giấy kraft góc vát, lỗ xỏ dây, dây nối xuống điểm gắn (bỏ dây khi vật không có trên khung), đung đưa nhẹ. */
export const TheNhan: React.FC<{ p: Diem; neo: Diem; chu: string; f: number; fps: number; co: number; day?: boolean }> = ({ p, neo, chu, f, fps, co, day: coDay = true }) => {
  const k = nay(f, fps, 11);
  const fs = co * 0.3;
  const w = Math.max(co * 1.2, chu.length * fs * 0.66 + co * 0.5);
  const h = co * 0.56;
  const v = h * 0.42;
  const the = `M${-w / 2 + v},${-h / 2} L${w / 2},${-h / 2} L${w / 2},${h / 2} L${-w / 2 + v},${h / 2} L${-w / 2},0 Z`;
  const lac = Math.sin(f * 0.12) * 2.5 * Math.exp(-f / (fps * 3));
  const day = interpolate(k, [0, 1], [0, 1], { extrapolateRight: 'clamp' });
  return (
    <g opacity={Math.min(1, k * 1.5)}>
      {coDay ? <><path d={`M${neo.x},${neo.y} Q${(neo.x + p.x - w / 2 + v * 0.6) / 2},${Math.max(neo.y, p.y) + 18} ${p.x - w / 2 + v * 0.6},${p.y}`} fill="none" stroke={MAU.latte} strokeWidth={3} strokeDasharray={`${day * 2000} 2000`} />
      <circle cx={neo.x} cy={neo.y} r={6} fill={MAU.latte} stroke={MAU.den} strokeWidth={2.5} /></> : null}
      <g transform={`translate(${p.x},${p.y}) rotate(${-4 + lac}) scale(${k})`}>
        <Manh d={the} fill={MAU.kraft} s={co / 110} />
        <circle cx={-w / 2 + v * 0.6} cy={0} r={h * 0.1} fill={MAU.espresso} />
        <line x1={-w / 2 + v + 4} y1={-h / 2 + 6} x2={w / 2 - 6} y2={-h / 2 + 6} stroke={MAU.nau} strokeWidth={2} strokeDasharray="6 5" opacity={0.6} />
        <Chu size={fs} fill={MAU.espresso} ls={fs * 0.06}><tspan x={v * 0.45}>{chu}</tspan></Chu>
      </g>
    </g>
  );
};

/** Chú thích đùa: dải băng keo vải cà tím đậm hai đầu răng cưa, chữ viết tay kem, dán lệch một góc (đọc được trên cát sáng lẫn đêm). */
export const BangKeo: React.FC<{ p: Diem; chu: string; f: number; fps: number; co: number; seed: string }> = ({ p, chu, f, fps, co, seed }) => {
  const k = nay(f, fps, 13);
  const fs = co * 0.36;
  const w = chu.length * fs * 0.47 + co * 0.6;
  const h = fs * 1.55;
  const rang = (x: number, dir: number) => Array.from({ length: 7 }, (_, i) => `${x + dir * (i % 2 ? 7 : 0) * (0.6 + random(`${seed}${x}${i}`))},${-h / 2 + (h * i) / 6}`).join(' L');
  const d = `M${-w / 2},${-h / 2} L${w / 2},${-h / 2} L${rang(w / 2, 1)} L${-w / 2},${h / 2} L${rang(-w / 2, -1).split(' L').reverse().join(' L')} Z`;
  const goc = (random(seed) - 0.5) * 7;
  const hien = Math.min(chu.length, Math.floor(f / 0.7)); // viết dần, khoảng 40 ký tự mỗi giây
  return (
    <g transform={`translate(${p.x},${p.y}) rotate(${goc}) scale(${k})`}>
      <path d={d} transform={`translate(${BONG.dx * 0.6},${BONG.dy * 0.6})`} fill={MAU.den} opacity={0.4} />
      <path d={d} fill="#3A2432" opacity={0.93} />
      <path d={d} fill="none" stroke={MAU.tim} strokeWidth={2.5} opacity={0.9} />
      <Chu size={fs} fill={MAU.kem} font={FONT.hand} w={400}>{chu.slice(0, hien)}</Chu>
    </g>
  );
};

/** Nhãn thời gian góc trên trái: thanh gỗ espresso, khắc mép caramel, trượt vào từ trái. */
export const TheGio: React.FC<{ chu: string; f: number; fps: number; y?: number }> = ({ chu, f, fps, y = 86 }) => {
  const k = nay(f, fps, 14);
  const fs = 44;
  const w = chu.length * fs * 0.68 + 70;
  return (
    <g transform={`translate(${interpolate(k, [0, 1], [-w - 40, 70])},${y}) rotate(-2)`}>
      <rect x={6} y={8} width={w} height={74} rx={10} fill={MAU.den} opacity={0.6} />
      <rect width={w} height={74} rx={10} fill={MAU.espresso} stroke={MAU.den} strokeWidth={5} />
      <rect x={9} y={9} width={w - 18} height={56} rx={6} fill="none" stroke={MAU.caramel} strokeWidth={2} strokeDasharray="10 7" opacity={0.8} />
      <circle cx={28} cy={37} r={8} fill={MAU.caramel} />
      <Chu y={38} size={fs} fill={MAU.latte} ls={4} anchor="start"><tspan x={48}>{chu}</tspan></Chu>
    </g>
  );
};

/** Số chạy từ a tới b, nhanh rồi chậm dần, đáp đúng số. */
const chay = (f: number, fps: number, a: number, b: number) =>
  Math.round(interpolate(f, [fps * 0.15, fps * 1.3], [a, b], { easing: Easing.out(Easing.cubic), extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
const so = soNghin; // ngăn nghìn theo ngôn ngữ (chấm kiểu Việt, phẩy kiểu Anh)

/** Chữ số trên tấm bảng 3D ngoài trời: NAM nâu đồng · NỮ tím, số chạy; hoặc một tổng. Vừa khít hộp bảng. */
export const BangDem: React.FC<{ hop: [number, number, number, number]; f: number; fps: number; nam?: number; nu?: number; tu?: { nam: number; nu: number }; tong?: number; chu?: string }> = ({ hop, f, fps, nam, nu, tu, tong, chu }) => {
  const [x0, y0, x1, y1] = hop;
  const w = x1 - x0, h = y1 - y0, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  const sang = 0.85 + 0.15 * Math.sin(f * 0.3);
  const loc = 'url(#lpSang)';
  if (nam !== undefined && nu !== undefined) {
    const vn = chay(f, fps, tu?.nam ?? nam, nam), vu = chay(f, fps, tu?.nu ?? nu, nu);
    const nhay = (a: number, b: number) => (a !== b && f > fps * 1.3 && f < fps * 1.6 ? 1.12 : 1);
    const fs = Math.min(h * 0.46, w * 0.13);
    const cot = (dx: number, nhanChu: string, v: number, mau: string, k: number) => (
      <g transform={`translate(${cx + dx},${cy})`}>
        <Chu y={-h * 0.24} size={fs * 0.42} fill={mau} ls={fs * 0.1}>{nhanChu}</Chu>
        <g transform={`translate(0,${h * 0.1}) scale(${k})`} filter={loc}><Chu size={fs} fill={MAU.kem}>{so(v)}</Chu></g>
      </g>
    );
    return (
      <g opacity={Math.min(1, f / 5) * sang}>
        {cot(-w * 0.24, tr('NAM'), vn, MAU.dong, nhay(tu?.nam ?? nam, nam))}
        <circle cx={cx} cy={cy + h * 0.06} r={fs * 0.1} fill={MAU.latte} />
        {cot(w * 0.24, tr('NỮ'), vu, MAU.timSang, nhay(tu?.nu ?? nu, nu))}
      </g>
    );
  }
  const noi = tong !== undefined ? so(chay(f, fps, 0, tong)) : chu ?? '';
  const fs = Math.min(h * 0.5, (w * 0.9) / Math.max(3, noi.length * 0.62));
  return <g opacity={Math.min(1, f / 5) * sang} filter={loc} transform={`translate(${cx},${cy})`}><Chu size={fs} fill={MAU.kem}>{noi}</Chu></g>;
};

/** Viền đen điện ảnh kéo vào trên dưới. */
export const VienPhim: React.FC<{ f: number; fps: number }> = ({ f, fps }) => {
  const h = interpolate(f, [0, fps * 0.7], [0, 118], { easing: Easing.inOut(Easing.cubic), extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <g>
      <rect x={0} y={0} width={1920} height={h} fill="#000" />
      <rect x={0} y={1080 - h} width={1920} height={h} fill="#000" />
    </g>
  );
};

/** Chữ tiêu đề giữa khung trên dải giấy tối. */
export const TieuDe: React.FC<{ chu: string; f: number; fps: number }> = ({ chu, f, fps }) => {
  const k = nay(f, fps, 14);
  const fs = 84;
  const w = chu.length * fs * 0.66 + 120;
  return (
    <g transform={`translate(960,540) scale(${k})`}>
      <Manh d={giayXe(w / 2, 78, 'tieude', 70, 0.05)} fill={MAU.espresso} s={1.2} />
      <Chu size={fs} fill={MAU.latte} ls={8}>{chu}</Chu>
    </g>
  );
};

/** Bộ lọc dùng chung đặt trong <defs>: quầng sáng chữ bảng đếm, hạt phim. */
export const LopPhuDefs: React.FC<{ f: number }> = ({ f }) => (
  <defs>
    <filter id="lpSang" x="-30%" y="-60%" width="160%" height="220%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="7" result="m" />
      <feColorMatrix in="m" type="matrix" values="1 0 0 0 0.25  0 0.8 0 0 0.12  0 0 0.6 0 0  0 0 0 0.9 0" result="am" />
      <feMerge><feMergeNode in="am" /><feMergeNode in="SourceGraphic" /></feMerge>
    </filter>
    <filter id="lpHat" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 7} result="n" />
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.3  0 0 0 0 0.22  0 0 0 0 0.14  0 0 0 0.35 0" />
    </filter>
    <radialGradient id="lpToi" cx="50%" cy="50%" r="70%">
      <stop offset="55%" stopColor="#000" stopOpacity={0} />
      <stop offset="100%" stopColor="#140D0B" stopOpacity={0.75} />
    </radialGradient>
  </defs>
);
