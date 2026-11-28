/**
 * Bộ kỹ thuật dựng phim (đợt 2) — dùng chung mọi tập.
 *
 *   BANG.<doan>                    bảng màu theo đoạn phim (color script): chieu_yen | bao_toi | cu_danh | cuu_ho | tuong_niem
 *   tronBang(a, b, p)              trộn hai bảng màu (chuyển đoạn mượt)
 *   <PhuTong bang />               lớp phủ tông màu của đoạn (đặt gần cuối, trước vân hạt)
 *   <LayNet mo={px}>…</LayNet>     làm mờ một lớp (độ sâu trường ảnh); keoNet(t, [khung, mờ]…) tạo đường chuyển nét
 *   <DenCuuHo t diem />            đèn xe cứu hộ đỏ–xanh nhấp nháy, hắt màu lên cảnh
 *   <ChuyenCanh p kieu A B />      chuyển cảnh liền mạch: 'tron' | 'iris' (vòng tròn mở từ một điểm) | 'zoom_vao' (lao vào
 *                                  một điểm, ví dụ ô cửa sổ, rồi sang cảnh sau) | 'gat_may' (dải mây quét ngang thay cảnh)
 *   rungMay(t, manh, seed)         độ lệch rung tay (px) cho đoạn cú đánh
 */
import React from 'react';
import { MauTroi, rnd } from './pho';

export type BangMau = { troi: MauTroi; phu: string; phuO: number; den: number; mua: number; may: string; mayToi: string };

export const BANG: Record<'chieu_yen' | 'bao_toi' | 'cu_danh' | 'cuu_ho' | 'tuong_niem', BangMau> = {
  // chiều yên ả: trời xanh nắng, chân trời vàng ấm, đèn tắt (ban ngày), không mưa
  chieu_yen: { troi: { tren: '#3E7898', giua: '#6FA2BC', chan: '#D9BC8E', sang: '#EBCB98' }, phu: '#F2A93B', phuO: 0.06, den: 0, mua: 0, may: '#7C98A4', mayToi: '#5E7C8A' },
  // bão tới: xanh xám teal, đèn bật, mưa
  bao_toi: { troi: { tren: '#0A1820', giua: '#1C3A40', chan: '#4A6C6A', sang: '#8A9C8A' }, phu: '#0E2A30', phuO: 0.14, den: 1, mua: 1, may: '#132A31', mayToi: '#0C1C22' },
  // cú đánh: gần đen, chỉ còn chớp
  cu_danh: { troi: { tren: '#03080A', giua: '#0A161A', chan: '#1A2C30', sang: '#2C3E42' }, phu: '#02070A', phuO: 0.3, den: 0, mua: 1, may: '#0A1518', mayToi: '#050C0E' },
  // cứu hộ trong đêm: xanh đêm, đèn đỏ–xanh của xe cứu hộ
  cuu_ho: { troi: { tren: '#03060C', giua: '#0A1424', chan: '#14223A', sang: '#1E2E46' }, phu: '#06101C', phuO: 0.28, den: 0, mua: 0.3, may: '#0E1A2A', mayToi: '#08111C' },
  // tưởng niệm: bình minh hồng nhạt, yên lặng
  tuong_niem: { troi: { tren: '#2C3858', giua: '#6A6888', chan: '#D4A29C', sang: '#F0C6A6' }, phu: '#F2B8A0', phuO: 0.08, den: 0, mua: 0, may: '#5E5A78', mayToi: '#48465E' },
};

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export const tronMau = (a: string, b: string, p: number) => {
  const A = hex(a), B = hex(b);
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * p).toString(16).padStart(2, '0')).join('');
};
export const tronBang = (a: BangMau, b: BangMau, p: number): BangMau => {
  const q = Math.min(1, Math.max(0, p));
  const so = (x: number, y: number) => x + (y - x) * q;
  return {
    troi: { tren: tronMau(a.troi.tren, b.troi.tren, q), giua: tronMau(a.troi.giua, b.troi.giua, q), chan: tronMau(a.troi.chan, b.troi.chan, q), sang: tronMau(a.troi.sang, b.troi.sang, q) },
    phu: tronMau(a.phu, b.phu, q), phuO: so(a.phuO, b.phuO), den: so(a.den, b.den), mua: so(a.mua, b.mua),
    may: tronMau(a.may, b.may, q), mayToi: tronMau(a.mayToi, b.mayToi, q),
  };
};

export const PhuTong: React.FC<{ bang: BangMau }> = ({ bang }) => <rect width={1920} height={1080} fill={bang.phu} opacity={bang.phuO} />;

let _n = 0;
export const LayNet: React.FC<{ mo: number; children: React.ReactNode }> = ({ mo, children }) => {
  const id = React.useMemo(() => `net-${++_n}`, []);
  if (mo < 0.3) return <g>{children}</g>;
  return (
    <g>
      <defs><filter id={id} x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation={mo} /></filter></defs>
      <g filter={`url(#${id})`}>{children}</g>
    </g>
  );
};

/** Nội suy giá trị theo các mốc [[khung, giá trị], …], êm (smoothstep) giữa hai mốc. */
export const keoNet = (t: number, moc: [number, number][]) => {
  if (t <= moc[0][0]) return moc[0][1];
  for (let i = 1; i < moc.length; i++) {
    const [k0, v0] = moc[i - 1], [k1, v1] = moc[i];
    if (t <= k1) {
      const p = (t - k0) / (k1 - k0);
      return v0 + (v1 - v0) * p * p * (3 - 2 * p);
    }
  }
  return moc[moc.length - 1][1];
};

export const rungMay = (t: number, manh: number, seed = 1) =>
  manh <= 0 ? [0, 0] : [(rnd(seed, t) - 0.5) * 2 * manh, (rnd(seed + 1, t) - 0.5) * 2 * manh];

export const DenCuuHo: React.FC<{ t: number; diem: { x: number; y: number }[]; o?: number }> = ({ t, diem, o = 1 }) => (
  <g opacity={o}>
    <defs>
      <radialGradient id="cuuho-do"><stop offset="0" stopColor="#FF4A3A" stopOpacity={0.7} /><stop offset="1" stopColor="#FF4A3A" stopOpacity={0} /></radialGradient>
      <radialGradient id="cuuho-xanh"><stop offset="0" stopColor="#3A7BFF" stopOpacity={0.7} /><stop offset="1" stopColor="#3A7BFF" stopOpacity={0} /></radialGradient>
    </defs>
    {diem.map((d, i) => {
      const pha = Math.floor((t + i * 5) / 6) % 2;
      return (
        <g key={i} style={{ mixBlendMode: 'screen' }}>
          <circle cx={d.x} cy={d.y} r={520} fill={`url(#cuuho-${pha ? 'do' : 'xanh'})`} />
          <rect x={d.x - 30} y={d.y - 8} width={28} height={12} rx={4} fill={pha ? '#FF6A5A' : '#30406A'} />
          <rect x={d.x + 2} y={d.y - 8} width={28} height={12} rx={4} fill={pha ? '#40303A' : '#6A9BFF'} />
        </g>
      );
    })}
  </g>
);

export type KieuChuyen = 'tron' | 'iris' | 'zoom_vao' | 'gat_may';

export const ChuyenCanh: React.FC<{ p: number; kieu: KieuChuyen; A: React.ReactNode; B: React.ReactNode; cx?: number; cy?: number }> = ({
  p, kieu, A, B, cx = 960, cy = 540,
}) => {
  const q = Math.min(1, Math.max(0, p));
  const e = q * q * (3 - 2 * q);
  if (q <= 0) return <g>{A}</g>;
  if (q >= 1) return <g>{B}</g>;
  if (kieu === 'tron') return <g>{A}<g opacity={e}>{B}</g></g>;
  if (kieu === 'iris') {
    return (
      <g>
        {A}
        <defs><clipPath id="cc-iris"><circle cx={cx} cy={cy} r={e * 2300} /></clipPath></defs>
        <g clipPath="url(#cc-iris)">{B}</g>
        <circle cx={cx} cy={cy} r={e * 2300} fill="none" stroke="#F2F5F4" strokeWidth={6} opacity={0.5 * (1 - e)} />
      </g>
    );
  }
  if (kieu === 'zoom_vao') {
    const s = 1 + Math.pow(q, 3) * 14;
    const oB = Math.max(0, (q - 0.65) / 0.35);
    return (
      <g>
        <g transform={`translate(${cx} ${cy}) scale(${s}) translate(${-cx} ${-cy})`}>{A}</g>
        <g opacity={oB}>{B}</g>
      </g>
    );
  }
  // gat_may: dải mây quét từ trái sang phải, cảnh B lộ ra phía sau dải
  const x = -600 + e * 3200;
  let d = `M ${x} -50`;
  for (let y = -50; y < 1150; y += 90) d += ` A 60 46 0 0 1 ${x} ${y + 90}`;
  return (
    <g>
      <defs><clipPath id="cc-gat"><rect x={-100} y={-100} width={Math.max(0, x - 120)} height={1300} /></clipPath></defs>
      {A}
      <g clipPath="url(#cc-gat)">{B}</g>
      <path d={d + ` L ${x - 240} 1150 L ${x - 240} -50 Z`} fill="#0C1A20" stroke="#1E3A42" strokeWidth={4} />
    </g>
  );
};
