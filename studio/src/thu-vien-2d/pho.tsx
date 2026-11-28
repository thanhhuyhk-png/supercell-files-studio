/**
 * Thư viện 2D vector "phố Mỹ trước bão" (kênh Supercell Files) — bản thử kiểu minh họa chi tiết.
 * Nguyên tắc (rút từ ảnh tham chiếu chủ kênh gửi, không chép tạo hình):
 *   1. nhiều chi tiết nhỏ (cửa chớp, viền, hiên, gara, ống khói, hòm thư, bụi cây)
 *   2. cửa sổ sáng ấm (amber) trên nền trời bão lạnh (teal) — tương phản ấm/lạnh
 *   3. mỗi mặt 2–3 sắc: mặt sáng, mặt tối, bóng dưới mái; tán cây nhiều cụm có viền tối
 *   4. lớp trước/giữa/sau che nhau tạo chiều sâu
 *   5. cả cảnh chung một tông (lớp phủ màu bão); mây là dải lượn sóng
 * Mọi thành phần nhận tọa độ chân (x giữa, y mặt đất) và tỉ lệ s.
 */
import React from 'react';

export const M = {
  troiTren: '#0A1820', troiChan: '#4A6A6C', may: '#132A31', mayToi: '#0C1C22', mayVien: '#1E3A42',
  amber: '#F2A93B', denCua: '#FFD27A', denCua2: '#F5B34E', teal: '#3FD1C7',
  co: '#3E5B45', coToi: '#2F4837', coSang: '#4C6D52', duong: '#2A3236', viaHe: '#8C9693', viaHeToi: '#6F7976',
  vien: '#1A2226', trang: '#E9ECE6', trangToi: '#BFC6C0',
  la: '#4E7A50', laSang: '#6A9663', laToi: '#35583A', than: '#4A3628',
};

/** sinh số giả ngẫu nhiên ổn định theo seed */
export const rnd = (seed: number, i: number) => {
  const x = Math.sin(seed * 127.1 + i * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// ------------------------------------------------------------------ bầu trời, mây, lốc, mưa
export type MauTroi = { tren: string; giua: string; chan: string; sang: string };
export const TROI_BAO: MauTroi = { tren: M.troiTren, giua: '#1C3A40', chan: '#4A6C6A', sang: '#8A9C8A' };
/** Trời 4 dải màu (đỉnh -> giữa -> gần chân trời -> sát chân trời). Mặc định: trời bão; đổi theo bảng màu đoạn phim. */
export const TroiBao: React.FC<{ mau?: MauTroi }> = ({ mau = TROI_BAO }) => (
  <g>
    <defs>
      <linearGradient id="tb-troi" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={mau.tren} />
        <stop offset="0.3" stopColor={mau.giua} />
        <stop offset="0.55" stopColor={mau.chan} />
        <stop offset="0.66" stopColor={mau.sang} />
        <stop offset="1" stopColor={mau.sang} />
      </linearGradient>
    </defs>
    <rect width={1920} height={1080} fill="url(#tb-troi)" />
  </g>
);

/** Dải mây lượn sóng (mép dưới là chuỗi cung tròn) phủ từ đỉnh xuống y. */
export const DaiMay: React.FC<{ y: number; buoc?: number; mau?: string; vien?: string; lech?: number; seed?: number }> = ({
  y, buoc = 90, mau = M.may, vien = M.mayVien, lech = 0, seed = 1,
}) => {
  let d = `M -200 -10 L -200 ${y}`;
  for (let x = -200; x < 2120; x += buoc) {
    const r = buoc / 2;
    const yy = y + (rnd(seed, x) - 0.5) * 22;
    d += ` A ${r} ${r * 0.72} 0 0 0 ${x + buoc} ${yy}`;
  }
  d += ' L 2120 -10 Z';
  return (
    <g transform={`translate(${lech} 0)`}>
      <path d={d} fill={mau} stroke={vien} strokeWidth={3} />
    </g>
  );
};

/** Mây dẹt trôi giữa trời (vệt dài bo tròn). */
export const VetMay: React.FC<{ x: number; y: number; w: number; mau?: string; o?: number }> = ({ x, y, w, mau = '#2A484E', o = 0.8 }) => (
  <rect x={x - w / 2} y={y} width={w} height={w * 0.06} rx={w * 0.03} fill={mau} opacity={o} />
);

/** Lốc: cột mây tối thuôn từ chân mây xuống đất, dải xoắn sáng chạy theo t, chân mờ trong bụi. */
export const Loc: React.FC<{ x: number; yDinh: number; yChan: number; rDinh: number; rChan: number; t: number; o?: number }> = ({
  x, yDinh, yChan, rDinh, rChan, t, o = 1,
}) => {
  const h = yChan - yDinh;
  const than = `M ${x - rDinh} ${yDinh} C ${x - rDinh * 0.9} ${yDinh + h * 0.5}, ${x - rChan * 1.3} ${yChan - h * 0.25}, ${x - rChan} ${yChan}
    L ${x + rChan} ${yChan} C ${x + rChan * 1.3} ${yChan - h * 0.25}, ${x + rDinh * 0.9} ${yDinh + h * 0.5}, ${x + rDinh} ${yDinh} Z`;
  const dai = Array.from({ length: 7 }, (_, i) => {
    const p = ((i / 7 + t * 0.012) % 1);
    const yy = yDinh + p * h;
    const r = rDinh + (rChan - rDinh) * p;
    return <path key={i} d={`M ${x - r * 0.95} ${yy} Q ${x} ${yy + 26 + p * 30} ${x + r * 0.95} ${yy - 8}`} fill="none"
      stroke="#4E6E72" strokeWidth={9 + p * 8} strokeLinecap="round" opacity={0.7 * Math.sin(p * Math.PI)} />;
  });
  return (
    <g opacity={o}>
      <defs>
        <linearGradient id="loc-than" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#0B171B" />
          <stop offset="0.5" stopColor="#16292E" />
          <stop offset="1" stopColor="#070F12" />
        </linearGradient>
        <clipPath id="loc-cat"><path d={than} /></clipPath>
      </defs>
      <path d={than} fill="url(#loc-than)" stroke="#2C474C" strokeWidth={4} />
      <g clipPath="url(#loc-cat)">{dai}</g>
      {/* bụi xoáy ở chân: cụm tròn mờ */}
      {Array.from({ length: 9 }, (_, i) => (
        <circle key={i} cx={x + (i - 4) * rChan * 0.42 + Math.sin(t / 9 + i) * 6} cy={yChan - 10 - rnd(4, i) * 40}
          r={rChan * (0.45 + rnd(5, i) * 0.35)} fill="#24383B" opacity={0.95} />
      ))}
    </g>
  );
};

export const Mua: React.FC<{ t: number; n?: number; o?: number }> = ({ t, n = 90, o = 0.35 }) => (
  <g opacity={o} stroke="#9FB8B8" strokeWidth={2} strokeLinecap="round">
    {Array.from({ length: n }, (_, i) => {
      const x = (rnd(7, i) * 2200 + t * 14) % 2200 - 140;
      const y = (rnd(8, i) * 1200 + t * 38 + i * 13) % 1200 - 120;
      return <line key={i} x1={x} y1={y} x2={x - 14} y2={y + 46} />;
    })}
  </g>
);

// ------------------------------------------------------------------ cây, bụi
/** Cây tán nhiều cụm: viền tối (cụm tối to hơn phía sau) + 2 sắc lá + vài vệt sáng. lac: độ lắc theo gió. */
export const Cay: React.FC<{ x: number; y: number; s?: number; seed?: number; lac?: number }> = ({ x, y, s = 1, seed = 1, lac = 0 }) => {
  const cum = Array.from({ length: 14 }, (_, i) => {
    const a = rnd(seed, i) * Math.PI * 2;
    const rr = rnd(seed, i + 40) * 70;
    return { cx: Math.cos(a) * rr * 1.15, cy: -200 + Math.sin(a) * rr * 0.85, r: 34 + rnd(seed, i + 80) * 26 };
  });
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={8} cy={2} rx={95} ry={12} fill="#22352A" opacity={0.6} />
      <path d="M -11 0 L -7 -150 L 7 -150 L 11 0 Z" fill={M.than} stroke={M.vien} strokeWidth={3} />
      <path d="M -2 -120 L -38 -175 M 2 -135 L 34 -185" stroke={M.than} strokeWidth={8} strokeLinecap="round" />
      <g transform={`rotate(${lac} 0 -150)`}>
        {cum.map((c, i) => <circle key={`v${i}`} cx={c.cx} cy={c.cy} r={c.r + 5} fill={M.vien} />)}
        {cum.map((c, i) => <circle key={`t${i}`} cx={c.cx} cy={c.cy} r={c.r} fill={M.laToi} />)}
        {cum.map((c, i) => <circle key={`l${i}`} cx={c.cx - 4} cy={c.cy - 5} r={c.r * 0.82} fill={M.la} />)}
        {cum.filter((_, i) => i % 3 === 0).map((c, i) => (
          <path key={`s${i}`} d={`M ${c.cx - c.r * 0.5} ${c.cy - c.r * 0.2} A ${c.r * 0.6} ${c.r * 0.6} 0 0 1 ${c.cx + c.r * 0.2} ${c.cy - c.r * 0.6}`}
            fill="none" stroke={M.laSang} strokeWidth={5} strokeLinecap="round" />
        ))}
      </g>
    </g>
  );
};

export const Bui: React.FC<{ x: number; y: number; w?: number; seed?: number }> = ({ x, y, w = 90, seed = 3 }) => {
  const n = Math.max(3, Math.round(w / 28));
  return (
    <g transform={`translate(${x} ${y})`}>
      {Array.from({ length: n }, (_, i) => {
        const cx = -w / 2 + (i + 0.5) * (w / n);
        const r = w / n * 0.62 + rnd(seed, i) * 6;
        return (
          <g key={i}>
            <circle cx={cx} cy={-r * 0.8} r={r + 3} fill={M.vien} />
            <circle cx={cx} cy={-r * 0.8} r={r} fill={M.laToi} />
            <circle cx={cx - 3} cy={-r * 0.95} r={r * 0.7} fill={M.la} />
          </g>
        );
      })}
    </g>
  );
};

// ------------------------------------------------------------------ nhà
/** Cửa sổ khung trắng, kính sáng ấm (hoặc tối), song chia 4 ô, cửa chớp hai bên. */
export const CuaSo: React.FC<{ x: number; y: number; w?: number; h?: number; sang?: number; chop?: string; vo?: boolean }> = ({
  x, y, w = 56, h = 78, sang = 1, chop = '#26323A', vo = false,
}) => (
  <g>
    <rect x={x - w / 2 - 22} y={y} width={18} height={h} fill={chop} stroke={M.vien} strokeWidth={2} />
    <rect x={x + w / 2 + 4} y={y} width={18} height={h} fill={chop} stroke={M.vien} strokeWidth={2} />
    <rect x={x - w / 2 - 4} y={y - 4} width={w + 8} height={h + 8} fill={M.trang} stroke={M.vien} strokeWidth={2} />
    <rect x={x - w / 2} y={y} width={w} height={h} fill={sang > 0.5 ? M.denCua : '#22313A'} />
    {sang > 0.5 && <rect x={x - w / 2} y={y + h * 0.55} width={w} height={h * 0.45} fill={M.denCua2} />}
    <path d={`M ${x} ${y} V ${y + h} M ${x - w / 2} ${y + h / 2} H ${x + w / 2}`} stroke={M.trang} strokeWidth={4} />
    <rect x={x - w / 2 - 8} y={y + h + 2} width={w + 16} height={7} fill={M.trangToi} stroke={M.vien} strokeWidth={2} />
    {vo && <g>
      <rect x={x - w / 2} y={y} width={w} height={h} fill="#141C21" />
      <path d={`M ${x - w / 2} ${y + h * 0.3} L ${x - 4} ${y + h * 0.45} L ${x + w / 2} ${y + h * 0.2} M ${x - 4} ${y + h * 0.45} L ${x + 6} ${y + h}
        M ${x - w / 2} ${y} L ${x - w * 0.2} ${y + h * 0.25} L ${x - w / 2} ${y + h * 0.55}`} stroke="#9CB4BE" strokeWidth={2} fill="none" opacity={0.7} />
    </g>}
  </g>
);

export type KieuNha = { tuong: string; tuongToi: string; mai: string; maiToi: string; cua: string };
export const MAU_NHA: KieuNha[] = [
  { tuong: '#D8CBAE', tuongToi: '#B8AB8E', mai: '#3E4556', maiToi: '#2C3240', cua: '#2E5A3A' },
  { tuong: '#9FB4C6', tuongToi: '#8196A8', mai: '#3E4556', maiToi: '#2C3240', cua: '#24365A' },
  { tuong: '#D5D6CF', tuongToi: '#B4B6AE', mai: '#463E3E', maiToi: '#332C2C', cua: '#5A2E2E' },
];

/** Nhà hai tầng kiểu thuộc địa Mỹ: thân chính + cánh gara, mái ngói tối, ống khói gạch, hiên cột có mái tam giác,
 *  cửa sổ sáng ấm có cửa chớp, vách gỗ ngang, bóng dưới mái. y = mặt đất.
 *  hu (0..2, liên tục, làm hoạt hình được): 0 nguyên -> 0..1 kính vỡ, mái nhấc lên, xoay, bay khỏi khung (lộ kèo gãy)
 *  -> 1..2 tường sụp từ trên xuống, đống vụn lớn dần ở chân. Thứ tự hỏng NIST ghi cho nhà gỗ: mái trước, tường sau. */
export const NhaThuocDia: React.FC<{ x: number; y: number; s?: number; kieu?: number; gara?: 'phai' | 'trai' | null; den?: number; hu?: number }> = ({
  x, y, s = 1, kieu = 0, gara = 'phai', den = 1, hu = 0,
}) => {
  const K = MAU_NHA[kieu % MAU_NHA.length];
  const W = 320, H = 240;
  const k1 = Math.min(1, Math.max(0, hu));
  const k2 = Math.min(1, Math.max(0, hu - 1));
  const vo = hu > 0.2;
  const sang = vo ? 0 : den;
  const id = `nha-${Math.round(x)}-${kieu}`;
  const tuong = (x0: number, y0: number, w: number, h: number, k: string) => (
    <g key={k}>
      <rect x={x0} y={y0} width={w} height={h} fill={K.tuong} stroke={M.vien} strokeWidth={3} />
      {Array.from({ length: Math.floor(h / 14) }, (_, i) => (
        <line key={i} x1={x0 + 2} x2={x0 + w - 2} y1={y0 + 12 + i * 14} y2={y0 + 12 + i * 14} stroke={K.tuongToi} strokeWidth={1.5} opacity={0.6} />
      ))}
    </g>
  );
  const gx = gara === 'phai' ? W / 2 - 6 : -W / 2 - 200 + 6;
  // mép sụp: đường răng cưa hạ dần từ trên đỉnh nhà xuống còn ~30 px trên mặt đất
  const yCat = -H - 200 + k2 * (H + 170);
  let cat = `M -700 20 L -700 ${yCat}`;
  for (let i = 0; i <= 28; i++) cat += ` L ${-700 + i * 50} ${yCat + (k2 > 0 ? (rnd(kieu + 7, i) - 0.3) * 60 * k2 : 0)}`;
  cat += ' L 700 20 Z';
  const maiTf = `translate(${-k1 * 90} ${-k1 * k1 * 520}) rotate(${-k1 * 38} 0 ${-H})`;
  const maiO = k1 < 0.75 ? 1 : Math.max(0, 1 - (k1 - 0.75) / 0.25);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <defs><clipPath id={id}><path d={cat} /></clipPath></defs>
      <g clipPath={k2 > 0 ? `url(#${id})` : undefined}>
        {gara && (
          <g>
            {tuong(gx, -150, 200, 150, 'g')}
            <rect x={gx + 28} y={-110} width={150} height={110} fill={M.trang} stroke={M.vien} strokeWidth={3} />
            {[0, 1, 2, 3].map((i) => <line key={i} x1={gx + 30} x2={gx + 176} y1={-84 + i * 26} y2={-84 + i * 26} stroke={M.trangToi} strokeWidth={3} />)}
            {[0, 1, 2, 3].map((i) => <rect key={i} x={gx + 40 + i * 34} y={-102} width={24} height={12} fill={sang ? M.denCua2 : '#22313A'} opacity={0.9} />)}
          </g>
        )}
        {tuong(-W / 2, -H, W, H, 'c')}
        <rect x={-W / 2} y={-H + 6} width={W} height={14} fill={K.tuongToi} opacity={0.8} />
        {[-100, 0, 100].map((dx) => <CuaSo key={`t${dx}`} x={dx} y={-H + 40} w={46} h={64} sang={sang && dx !== 0 ? 1 : sang * 0.8} vo={vo} />)}
        {[-100, 100].map((dx) => <CuaSo key={`d${dx}`} x={dx} y={-H + 140} w={52} h={76} sang={sang} vo={vo} />)}
        <rect x={-26} y={-92} width={52} height={92} fill={K.cua} stroke={M.vien} strokeWidth={3} />
        <rect x={-18} y={-82} width={36} height={30} fill={M.trangToi} opacity={0.35} />
        <circle cx={14} cy={-44} r={3} fill={M.amber} />
        <rect x={-52} y={-112} width={10} height={112} fill={M.trang} stroke={M.vien} strokeWidth={2} />
        <rect x={42} y={-112} width={10} height={112} fill={M.trang} stroke={M.vien} strokeWidth={2} />
        <path d="M -66 -112 L 0 -150 L 66 -112 Z" fill={M.trang} stroke={M.vien} strokeWidth={3} />
        <path d="M -50 -116 L 0 -142 L 50 -116 Z" fill={M.trangToi} />
        {sang > 0.5 && <circle cx={0} cy={-100} r={22} fill={M.denCua} opacity={0.25} />}
        {k1 > 0.15 && [-120, -60, 0, 60, 120].map((dx, i) => (
          <path key={`k${i}`} d={`M ${dx} ${-H} L ${dx + (rnd(kieu, i) - 0.5) * 30} ${-H - 20 - rnd(kieu, i + 9) * 40 * k1}`} stroke="#B98B5E" strokeWidth={7} strokeLinecap="round" />
        ))}
        {k1 > 0.15 && gara && <path d={`M ${gx} -150 L ${gx + 200} -150`} stroke="#B98B5E" strokeWidth={6} />}
      </g>
      {maiO > 0 && (
        <g transform={maiTf} opacity={maiO}>
          {gara && <>
            <path d={`M ${gx - 12} -150 L ${gx + 20} -196 L ${gx + 180} -196 L ${gx + 212} -150 Z`} fill={K.mai} stroke={M.vien} strokeWidth={3} />
            <rect x={gx} y={-150} width={200} height={12} fill={K.maiToi} opacity={0.7} />
          </>}
          <rect x={-W / 2 + 40} y={-H - 120} width={40} height={100} fill="#8E4A3A" stroke={M.vien} strokeWidth={3} />
          {[0, 1, 2, 3, 4].map((i) => <line key={i} x1={-W / 2 + 42} x2={-W / 2 + 78} y1={-H - 100 + i * 18} y2={-H - 100 + i * 18} stroke="#6E3A2E" strokeWidth={2} />)}
          <rect x={-W / 2 + 34} y={-H - 126} width={52} height={10} fill="#5A2E26" stroke={M.vien} strokeWidth={2} />
          <path d={`M ${-W / 2 - 22} ${-H} L ${-W / 2 + 40} ${-H - 78} L ${W / 2 - 40} ${-H - 78} L ${W / 2 + 22} ${-H} Z`} fill={K.mai} stroke={M.vien} strokeWidth={3} />
          {[1, 2, 3].map((i) => <line key={i} x1={-W / 2 - 22 + i * 15} x2={W / 2 + 22 - i * 15} y1={-H - i * 19.5} y2={-H - i * 19.5} stroke={K.maiToi} strokeWidth={2} />)}
          <rect x={-W / 2 - 22} y={-H - 2} width={W + 44} height={8} fill={M.trang} stroke={M.vien} strokeWidth={2} />
        </g>
      )}
      {k1 > 0.05 && k1 < 1 && Array.from({ length: 14 }, (_, i) => {
        const q = Math.min(1, k1 * 1.6 + rnd(kieu + 3, i) * 0.3);
        const nx = -W / 2 + rnd(kieu + 4, i) * W - q * 160;
        const ny = -H - 40 - q * (260 + rnd(kieu + 5, i) * 260);
        return <rect key={`n${i}`} x={nx} y={ny} width={18} height={9} fill={i % 3 ? K.mai : '#B98B5E'}
          transform={`rotate(${q * 400 + i * 30} ${nx} ${ny})`} opacity={1 - q * 0.6} />;
      })}
      {k2 > 0 && Array.from({ length: 36 }, (_, i) => {
        const w = 30 + rnd(kieu + 11, i) * 60;
        const xx = -W / 2 - 60 + rnd(kieu + 12, i) * (W + 320);
        const hh = 8 + rnd(kieu + 13, i) * 14;
        const yy = -hh - rnd(kieu + 14, i) * 50 * k2;
        return <rect key={`v${i}`} x={xx} y={yy} width={w * k2} height={hh} fill={[K.tuong, K.tuongToi, '#B98B5E', K.mai][i % 4]}
          stroke={M.vien} strokeWidth={2} transform={`rotate(${(rnd(kieu + 15, i) - 0.5) * 50} ${xx} ${yy})`} />;
      })}
      <rect x={-W / 2 - 4} y={-10} width={W + 8} height={10} fill="#7A7F78" stroke={M.vien} strokeWidth={2} />
      <rect x={-40} y={-6} width={80} height={6} fill="#9AA09A" stroke={M.vien} strokeWidth={2} />
    </g>
  );
};

// ------------------------------------------------------------------ xe, hòm thư, nền
export const Xe: React.FC<{ x: number; y: number; s?: number; mau?: string; den?: boolean }> = ({ x, y, s = 1, mau = '#2F4E78', den = true }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse cx={0} cy={2} rx={95} ry={10} fill="#1A2226" opacity={0.6} />
    <path d="M -88 -20 L -86 -52 Q -84 -60 -74 -62 L -46 -64 L -30 -96 Q -26 -102 -16 -102 L 34 -102 Q 44 -102 48 -94 L 62 -64 L 82 -60 Q 92 -58 92 -46 L 92 -20 Z"
      fill={mau} stroke={M.vien} strokeWidth={3} />
    <path d="M -24 -66 L -12 -92 L 30 -92 L 42 -66 Z" fill="#9CC0D0" stroke={M.vien} strokeWidth={2} />
    <line x1={10} y1={-92} x2={10} y2={-66} stroke={M.vien} strokeWidth={3} />
    <rect x={-88} y={-40} width={180} height={6} fill="#1E3550" opacity={0.6} />
    {den && <><ellipse cx={86} cy={-46} rx={9} ry={6} fill="#FFF3C8" /><ellipse cx={130} cy={-40} rx={46} ry={14} fill="#FFF3C8" opacity={0.18} /></>}
    {[-52, 56].map((cx) => <g key={cx}><circle cx={cx} cy={-18} r={20} fill="#111619" /><circle cx={cx} cy={-18} r={9} fill="#9AA4A6" /></g>)}
  </g>
);

export const HomThu: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-3} y={-60} width={6} height={60} fill="#3A3A36" />
    <path d="M -16 -60 L -16 -76 Q -16 -86 -4 -86 L 16 -86 L 16 -60 Z" fill="#2A3036" stroke={M.vien} strokeWidth={2} />
    <rect x={10} y={-92} width={4} height={18} fill="#C8553D" />
  </g>
);

/** Thảm cỏ + vỉa hè + đường; lối đi vào từng nhà (danh sách x). */
export const NenPho: React.FC<{ yCo: number; loiDi?: number[]; duongXe?: number[]; phanChieu?: number[] }> = ({ yCo, loiDi = [], duongXe = [], phanChieu = [] }) => (
  <g>
    <rect x={0} y={yCo} width={1920} height={1080 - yCo} fill={M.co} />
    <rect x={0} y={yCo} width={1920} height={10} fill={M.coToi} opacity={0.8} />
    {Array.from({ length: 70 }, (_, i) => (
      <path key={i} d={`M ${(i * 29) % 1920} ${yCo + 30 + (i % 5) * 14} l 4 -10 l 4 10`} stroke={M.coSang} strokeWidth={2} fill="none" opacity={0.5} />
    ))}
    {loiDi.map((x, i) => <path key={i} d={`M ${x - 20} ${yCo} L ${x + 20} ${yCo} L ${x + 40} ${yCo + 108} L ${x - 40} ${yCo + 108} Z`} fill={M.viaHe} stroke={M.vien} strokeWidth={2} />)}
    {duongXe.map((x, i) => <path key={i} d={`M ${x - 80} ${yCo} L ${x + 80} ${yCo} L ${x + 110} ${yCo + 108} L ${x - 110} ${yCo + 108} Z`} fill={M.viaHeToi} stroke={M.vien} strokeWidth={2} />)}
    <rect x={0} y={yCo + 108} width={1920} height={28} fill={M.viaHe} stroke={M.vien} strokeWidth={2} />
    {Array.from({ length: 24 }, (_, i) => <line key={i} x1={i * 84} x2={i * 84} y1={yCo + 108} y2={yCo + 136} stroke={M.viaHeToi} strokeWidth={2} />)}
    <rect x={0} y={yCo + 136} width={1920} height={1080} fill={M.duong} />
    {phanChieu.map((x, i) => (
      <g key={`pc${i}`} opacity={0.32}>
        {[0, 1, 2, 3, 4].map((k) => <rect key={k} x={x - 22 + (k % 2) * 6} y={yCo + 150 + k * 22} width={44 - k * 6} height={6} rx={3} fill={M.denCua2} opacity={1 - k * 0.18} />)}
      </g>
    ))}
    <rect x={0} y={yCo + 136} width={1920} height={4} fill="#3C474C" />
  </g>
);
