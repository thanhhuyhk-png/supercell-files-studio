import React from 'react';
import { clamp, kf, easeOut, rnd } from '../../engine';
import { P, Chu, The } from '../EP001-joplin-2011/kit';
import { CanhPho } from '../../thu-vien-2d/ThuDot2';
import { BANG, BangMau, tronBang } from '../../thu-vien-2d/dung-phim';
import { TroiBao, DaiMay, Mua, NhaThuocDia, Xe, Cay, Loc } from '../../thu-vien-2d/pho';
import { SuongLop, VanHat } from '../../thu-vien-2d/hieu-ung';
import { LayNet } from '../../thu-vien-2d/dung-phim';
import { Quang, DoiXa, BuiBay } from './k2';

// Bộ khối hình riêng của EP002 Moore 2013 (Supercell Files). Dùng lại thư viện 2D (phố, lốc, bảng màu) và khối HUD của EP001.
// Không tên trường, không tên bệnh viện, không tên nạn nhân; người là bóng không mặt.
export { P, Chu, The, CanhPho, BANG, tronBang, TroiBao, DaiMay, Mua, NhaThuocDia, Xe, Cay, Loc, SuongLop, VanHat };
export type { BangMau };
export { BongNguoi, Pheu, BenhVien, Coi, ThangEF, XeX, DongHo } from '../EP001-joplin-2011/kit';
export { clamp, kf, easeOut, rnd };

export const p01 = (t: number, len: number) => clamp(t / Math.max(1, len));

// ---------------------------------------------------------------- bản đồ trung Oklahoma (sơ đồ, tọa độ thật gần đúng)
// [SUY LUẬN — kiểm lại ở B5 với bản đồ đường lốc NWS Norman] Toạ độ thành phố: trung tâm hành chính (độ thập phân).
// Đường lốc kẻ theo mô tả chữ của NWS-OUN (1999 A9, 2003, 2013) và NIST 2.1 (2010); điểm chạm đất 2013 theo báo cáo
// sơ bộ NWS "NEWCASTLE 35.25N 97.60W". Đây là sơ đồ minh hoạ, không phải bản đồ đo đạc.
type LL = [number, number];
export const TP: Record<string, LL> = {
  'Oklahoma City': [35.468, -97.516], Moore: [35.339, -97.487], Norman: [35.222, -97.439], Newcastle: [35.247, -97.600],
  'Bridge Creek': [35.236, -97.740], Amber: [35.162, -97.884], Chickasha: [35.052, -97.936], 'Del City': [35.442, -97.441],
  'Midwest City': [35.449, -97.397], Choctaw: [35.497, -97.269], Shawnee: [35.327, -96.925], Harrah: [35.489, -97.164],
};
export const DUONG: Record<'y1999' | 'y2003' | 'y2010' | 'y2013', LL[]> = {
  y1999: [[35.14, -97.90], [35.21, -97.78], [35.265, -97.64], [35.33, -97.555], [35.362, -97.49], [35.41, -97.45], [35.44, -97.42], [35.47, -97.37]],
  y2003: [[35.352, -97.505], [35.375, -97.47], [35.40, -97.43], [35.42, -97.39], [35.46, -97.33], [35.50, -97.27]],
  y2010: [[35.255, -97.45], [35.31, -97.415], [35.37, -97.33], [35.43, -97.24], [35.49, -97.165]],
  y2013: [[35.258, -97.665], [35.275, -97.615], [35.30, -97.575], [35.325, -97.545], [35.330, -97.50], [35.334, -97.475], [35.338, -97.44], [35.335, -97.405]],
};
const DUONG_XA: LL[][] = [
  [[35.15, -97.48], [35.25, -97.47], [35.33, -97.485], [35.42, -97.50], [35.55, -97.50]],          // I-35
  [[35.12, -97.80], [35.22, -97.66], [35.30, -97.575], [35.40, -97.555], [35.48, -97.53]],         // I-44
  [[35.44, -97.95], [35.445, -97.60], [35.44, -97.40], [35.45, -97.10]],                           // I-40
];
const LECH: Record<string, [number, number, 'start' | 'end']> = {
  'Del City': [-14, 34, 'end'], 'Midwest City': [16, -14, 'start'], 'Oklahoma City': [-16, -16, 'end'], Choctaw: [16, -14, 'start'],
};
// Sông Canadian (giữa Moore và Norman) và nhánh North Canadian (qua OKC); hồ Thunderbird, Stanley Draper — vị trí gần đúng.
const SONG: LL[][] = [
  [[35.02, -98.05], [35.10, -97.85], [35.17, -97.66], [35.22, -97.52], [35.25, -97.40], [35.30, -97.20], [35.35, -96.95]],
  [[35.52, -97.90], [35.49, -97.70], [35.46, -97.55], [35.45, -97.42], [35.48, -97.25], [35.52, -97.05]],
];
const HO: [LL, number][] = [[[35.23, -97.24], 60], [[35.35, -97.36], 34]];
export const MAU_DUONG = { y1999: '#F2A93B', y2003: '#8FA7AE', y2010: '#8FA7AE', y2013: '#3FD1C7' };

/** Chiếu (vĩ, kinh) → toạ độ khung. Mặc định khung bao trung Oklahoma; cx/cy/zoom để phóng vào Moore. */
export const chieu = (ll: LL, zoom = 1, cLat = 35.30, cLon = -97.52): [number, number] => {
  const k = 1500 * zoom;                     // px mỗi độ kinh
  const x = 960 + (ll[1] - cLon) * k * Math.cos((35.3 * Math.PI) / 180);
  const y = 540 - (ll[0] - cLat) * k;
  return [x, y];
};
const doDai = (pts: [number, number][]) => pts.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1]), 0);
const catDuong = (pts: [number, number][], p: number) => {
  const L = doDai(pts) * clamp(p); const out: [number, number][] = [pts[0]]; let d = 0;
  for (let i = 1; i < pts.length; i++) {
    const s = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (d + s >= L) { const u = (L - d) / Math.max(1e-6, s); out.push([pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u]); return out; }
    out.push(pts[i]); d += s;
  }
  return out;
};
const dPath = (pts: [number, number][]) => pts.map((q, i) => `${i ? 'L' : 'M'} ${q[0].toFixed(1)} ${q[1].toFixed(1)}`).join(' ');

export const BanDoOK: React.FC<{
  t: number; zoom?: number; cLat?: number; cLon?: number; tp?: string[];
  duong?: Partial<Record<keyof typeof DUONG, number>>;   // tỷ lệ đã kẻ 0..1
  sang?: keyof typeof DUONG; cham?: { ll: LL; c?: string; r?: number; o?: number }[]; nghieng?: number; children?: React.ReactNode;
}> = ({ t, zoom = 1, cLat = 35.30, cLon = -97.52, tp = Object.keys(TP), duong = {}, sang, cham = [], nghieng = 0.35, children }) => {
  const c = (ll: LL) => chieu(ll, zoom, cLat, cLon);
  return (
    <g>
      <defs><radialGradient id="bdNen" cx="0.5" cy="0.45" r="0.8"><stop offset="0" stopColor="#173038" /><stop offset="1" stopColor="#060E12" /></radialGradient></defs>
      <rect width={1920} height={1080} fill="url(#bdNen)" />
      <g transform={`translate(960 540) scale(1 ${1 - nghieng * 0.35}) translate(-960 -540)`}>
        {/* nền địa hình: mảng đồng cỏ/đất đậm nhạt (minh hoạ, không phải dữ liệu) */}
        <LayNet mo={18}>{Array.from({ length: 34 }, (_, i) => (
          <ellipse key={i} cx={rnd(61, i) * 2400 - 240} cy={rnd(62, i) * 1500 - 210} rx={160 + rnd(63, i) * 340} ry={90 + rnd(64, i) * 200}
            fill={i % 3 ? '#20403A' : '#2E3A28'} opacity={0.45} />
        ))}</LayNet>
        {SONG.map((d, i) => <path key={i} d={dPath(d.map(c))} stroke="#2E6A80" strokeWidth={i ? 4 : 7} fill="none" opacity={0.55} strokeLinecap="round" strokeLinejoin="round" />)}
        {HO.map(([ll, r], i) => { const [x, y] = c(ll); return <ellipse key={i} cx={x} cy={y} rx={r * zoom} ry={r * zoom * 0.6} fill="#2E6A80" opacity={0.5} />; })}
      </g>
      <g transform={`translate(960 540) scale(1 ${1 - nghieng * 0.35}) translate(-960 -540)`}>
        {/* lưới quận (hình học, không phải ranh giới thật) */}
        {Array.from({ length: 40 }, (_, i) => <line key={`v${i}`} x1={(i * 120 + (t * 0.2) % 120) - 600} y1={-400} x2={(i * 120 + (t * 0.2) % 120) - 600} y2={1500} stroke={P.may} strokeWidth={1} opacity={0.35} />)}
        {Array.from({ length: 24 }, (_, i) => <line key={`h${i}`} x1={-600} y1={i * 120 - 400} x2={2600} y2={i * 120 - 400} stroke={P.may} strokeWidth={1} opacity={0.35} />)}
        {DUONG_XA.map((d, i) => <path key={i} d={dPath(d.map(c))} stroke={P.mo} strokeWidth={4} fill="none" opacity={0.45} strokeDasharray="2 10" strokeLinecap="round" />)}
        {(Object.keys(DUONG) as (keyof typeof DUONG)[]).map((k) => {
          const p = duong[k]; if (p === undefined || p <= 0) return null;
          const pts = catDuong(DUONG[k].map(c), p);
          const noi = sang === k;
          return (
            <g key={k}>
              {noi ? <LayNet mo={14}><path d={dPath(pts)} stroke={MAU_DUONG[k]} strokeWidth={46} strokeLinecap="round" fill="none" opacity={0.45} /></LayNet> : null}
              <path d={dPath(pts)} stroke={MAU_DUONG[k]} strokeWidth={noi ? 30 * zoom : 18 * zoom} strokeLinecap="round" fill="none" opacity={noi ? 0.28 : 0.16} />
              <path d={dPath(pts)} stroke={MAU_DUONG[k]} strokeWidth={noi ? 7 : 4} strokeLinecap="round" fill="none" opacity={noi ? 1 : 0.7} />
              {p < 1 ? <circle cx={pts[pts.length - 1][0]} cy={pts[pts.length - 1][1]} r={noi ? 14 : 9} fill={MAU_DUONG[k]} opacity={0.6 + 0.4 * Math.sin(t / 4)} /> : null}
            </g>
          );
        })}
        {tp.map((n) => {
          const [x, y] = c(TP[n]);
          if (x < -100 || x > 2020 || y < -100 || y > 1180) return null;
          const [lx, ly, la] = LECH[n] ?? [16, -14, 'start'];
          return (
            <g key={n}>
              <circle cx={x} cy={y} r={n === 'Moore' ? 12 : 7} fill={n === 'Moore' ? P.amber : P.trang} opacity={0.9} />
              <Chu x={x + lx} y={y + ly} s={n === 'Moore' ? 36 : 26} font="ui" w={n === 'Moore' ? 700 : 400} a={la} c={n === 'Moore' ? P.amber : P.mo}>{n}</Chu>
            </g>
          );
        })}
        {cham.map((d, i) => { const [x, y] = c(d.ll); return <circle key={i} cx={x} cy={y} r={d.r ?? 8} fill={d.c ?? P.teal} opacity={d.o ?? 1} />; })}
        {tp.map((n) => { const [x, y] = c(TP[n]); return x > -100 && x < 2020 && y > -100 && y < 1180 ? <Quang key={`q${n}`} x={x} y={y} r={n === 'Moore' ? 150 : 90} mau={n === 'Moore' ? '#F2A93B' : '#E8D9A0'} o={0.35} /> : null; })}
        {children}
      </g>
      {/* bóng mây trôi chậm trên bản đồ + mây mỏng tiền cảnh mờ (độ sâu) */}
      <g opacity={0.5}>{Array.from({ length: 5 }, (_, i) => (
        <ellipse key={i} cx={((i * 520 + t * (0.8 + i * 0.2)) % 2700) - 400} cy={180 + i * 190} rx={420} ry={150} fill="#000" opacity={0.28} />
      ))}</g>
      <LayNet mo={22}>{Array.from({ length: 3 }, (_, i) => (
        <ellipse key={i} cx={((i * 900 + t * 2.2) % 3000) - 500} cy={i % 2 ? 120 : 980} rx={600} ry={140} fill="#C9D8DC" opacity={0.1} />
      ))}</LayNet>
      <Chu x={1880} y={1050} s={20} font="ui" w={400} a="end" c={P.mo} o={0.7}>schematic map · tracks after NWS Norman surveys</Chu>
    </g>
  );
};

/** Nhãn năm trên đường lốc (chú giải góc). */
export const ChuGiai: React.FC<{ nam: (keyof typeof DUONG)[]; t: number }> = ({ nam, t }) => (
  <g transform="translate(80 120)" opacity={clamp(t / 10)}>
    {nam.map((k, i) => (
      <g key={k} transform={`translate(0 ${i * 52})`}>
        <line x1={0} y1={-10} x2={60} y2={-10} stroke={MAU_DUONG[k]} strokeWidth={8} strokeLinecap="round" />
        <Chu x={80} y={0} s={30} font="ui" w={500} a="start" c={P.trang}>{k.slice(1)}</Chu>
      </g>
    ))}
  </g>
);

// ---------------------------------------------------------------- cảnh và vật
/** Phố Moore (khuôn CanhPho của thư viện) với bảng màu theo đoạn. */
export const Pho: React.FC<{ t: number; bang: BangMau; locO?: number; hu?: number[]; den?: number[]; zoom?: number; chop?: number; rung?: number; cuuHo?: boolean; moGan?: number }> =
  ({ t, bang, locO = 0, hu = [0, 0, 0], den = [1, 1, 1], zoom = 0, chop = 0, rung = 0, cuuHo = false, moGan = 0 }) => (
    <CanhPho t={t} bang={bang} locO={locO} hu={hu} den={den} zoom={zoom} chop={chop} rung={rung} cuuHo={cuuHo} moGan={moGan} laBay={locO > 0 ? 1 : 0} />
  );

/** Trời + đất phẳng dùng chung (đồng bằng Oklahoma). */
export const DongBang: React.FC<{ t: number; bang: BangMau; yDat?: number; mua?: boolean }> = ({ t, bang, yDat = 760, mua = true }) => (
  <g>
    <TroiBao mau={bang.troi} />
    <DaiMay y={150 - (1 - bang.mua) * 90} buoc={110} mau={bang.mayToi} vien={bang.may} seed={5} lech={-t * 0.3} />
    <SuongLop y0={yDat - 300} y1={yDat} mau={bang.troi.sang} do={0.3} />
    <rect y={yDat} width={1920} height={1080 - yDat} fill="#2A3A33" />
    {Array.from({ length: 18 }, (_, i) => <line key={i} x1={i * 120 - (t * 0.6) % 120} y1={yDat + 40 + (i % 3) * 60} x2={i * 120 + 70 - (t * 0.6) % 120} y2={yDat + 40 + (i % 3) * 60} stroke="#3C5246" strokeWidth={3} />)}
    {mua && bang.mua > 0.05 ? <Mua t={t} n={Math.round(110 * bang.mua)} o={0.35} /> : null}
  </g>
);

/** Trường tiểu học một tầng (không tên). hu 0..1: mái mất, tường đổ (một khối gạch giữa đứng vững hơn khi giuPhong). */
export const Truong: React.FC<{ t: number; x?: number; y?: number; s?: number; hu?: number; den?: number; giuPhong?: boolean; nhan?: boolean }> =
  ({ t, x = 960, y = 800, s = 1, hu = 0, den = 0, giuPhong = false, nhan = false }) => (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-700} y={-220} width={1400} height={220} fill="#7A4E3A" opacity={hu > 0.6 ? 0.35 : 1} />
      {Array.from({ length: 14 }, (_, i) => <line key={i} x1={-700} y1={-200 + i * 15} x2={700} y2={-200 + i * 15} stroke="#5E3A2A" strokeWidth={2} opacity={hu > 0.6 ? 0.2 : 0.6} />)}
      {hu < 0.3 ? <path d="M -740 -220 L 740 -220 L 700 -260 L -700 -260 Z" fill="#3B4A4C" /> : null}
      {Array.from({ length: 10 }, (_, i) => {
        const vo = hu > 0.2 && rnd(7, i) < hu;
        return <rect key={i} x={-640 + i * 130} y={-170} width={80} height={90} fill={vo ? P.toi : den > 0 ? '#F2D08A' : P.kinh} opacity={vo ? 0.9 : 0.55 + den * 0.3} />;
      })}
      <rect x={-60} y={-140} width={120} height={140} fill="#2E2A26" />
      {giuPhong ? <rect x={260} y={-200} width={160} height={200} fill="#9AA4A6" stroke={P.teal} strokeWidth={5} /> : null}
      {hu > 0.4 ? Array.from({ length: 26 }, (_, i) => (
        <rect key={`m${i}`} x={-700 + rnd(3, i) * 1400} y={-30 - rnd(5, i) * 70 * hu} width={30 + rnd(9, i) * 70} height={14 + rnd(2, i) * 20}
          fill={i % 3 ? '#6A4434' : '#4A5A5C'} transform={`rotate(${rnd(4, i) * 60 - 30} ${-700 + rnd(3, i) * 1400} 0)`} />
      )) : null}
      {nhan ? <Chu x={0} y={-290} s={40} font="ui" w={600} c={P.trang}>SCHOOL</Chu> : null}
      <rect x={-900} y={0} width={1800} height={200} fill="#2A3A33" />
    </g>
  );

/** Xe buýt trường học (không chữ). */
export const XeBuyt: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-170} y={-110} width={340} height={100} rx={14} fill="#E2A22A" />
    <rect x={-170} y={-60} width={340} height={8} fill="#2A2620" />
    {Array.from({ length: 5 }, (_, i) => <rect key={i} x={-150 + i * 58} y={-98} width={44} height={30} fill="#33454A" />)}
    {[-110, 110].map((dx) => <circle key={dx} cx={dx} cy={-6} r={24} fill="#1A1A1A" />)}
  </g>
);

/** Nắp hầm trú sân sau (viền teal). mo 0..1: nắp mở. */
export const NapHam: React.FC<{ x: number; y: number; s?: number; mo?: number; o?: number }> = ({ x, y, s = 1, mo = 0, o = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
    <ellipse cx={0} cy={10} rx={120} ry={26} fill="#1E2A26" opacity={0.6} />
    <path d="M -90 0 L 90 0 L 70 -28 L -70 -28 Z" fill="#6E7C80" stroke={P.teal} strokeWidth={5} />
    <g transform={`rotate(${-70 * mo} -70 -28)`}><rect x={-70} y={-40} width={140} height={14} fill="#8A989C" stroke={P.teal} strokeWidth={3} /></g>
    {mo > 0.3 ? <rect x={-50} y={-30} width={100} height={30} fill="#F2D08A" opacity={0.5 * mo} /> : null}
  </g>
);

/** Màn hình máy tính/CRT có chữ gõ dần. */
export const ManHinh: React.FC<{ t: number; x?: number; y?: number; s?: number; dong: string[]; crt?: boolean; c?: string; toc?: number }> =
  ({ t, x = 960, y = 540, s = 1, dong, crt = false, c = P.amber, toc = 1.4 }) => {
    let con = Math.floor(t * toc);
    return (
      <g transform={`translate(${x} ${y}) scale(${s})`}>
        <rect x={-560} y={-330} width={1120} height={660} rx={crt ? 60 : 14} fill={crt ? '#20302C' : '#1A2226'} stroke="#46545A" strokeWidth={14} />
        <rect x={-520} y={-290} width={1040} height={580} rx={crt ? 44 : 6} fill={crt ? '#05140E' : '#081218'} />
        {dong.map((d, i) => {
          const n = Math.max(0, Math.min(d.length, con)); con -= d.length;
          return <Chu key={i} x={-480} y={-200 + i * 80} s={i === 0 ? 62 : 38} font="ui" w={i === 0 ? 800 : 400} a="start" c={i === 0 ? c : P.trang}>{d.slice(0, n)}{n < d.length && n > 0 && Math.floor(t / 8) % 2 ? '▌' : ''}</Chu>;
        })}
        {crt ? Array.from({ length: 30 }, (_, i) => <line key={i} x1={-520} y1={-290 + i * 20} x2={520} y2={-290 + i * 20} stroke="#000" strokeWidth={4} opacity={0.25} />) : null}
        <rect x={-520} y={-290} width={1040} height={580} fill={c} opacity={0.04 + 0.02 * Math.sin(t / 3)} />
      </g>
    );
  };

/** Chấm sáng tưởng niệm (không ghim bản đồ). mo 0..1 = mờ dần; giu = số chấm còn sáng nhẹ. */
export const ChamSang: React.FC<{ t: number; n: number; mo?: number; cx?: number; cy?: number; r?: number; rong?: number; c?: string; giuTu?: number }> =
  ({ t, n, mo = 0, cx = 960, cy = 540, r = 9, rong = 900, c = '#F6D9A8', giuTu = 1e9 }) => (
    <g>
      {Array.from({ length: n }, (_, i) => {
        const cot = Math.ceil(Math.sqrt(n * 2.2)); const hang = Math.ceil(n / cot);
        const x = cx - rong / 2 + ((i % cot) + 0.5 + (Math.floor(i / cot) % 2) * 0.5) * (rong / cot) + (rnd(11, i) - 0.5) * 30;
        const y = cy - (hang * 70) / 2 + Math.floor(i / cot) * 70 + (rnd(12, i) - 0.5) * 24;
        const nhip = 0.85 + 0.15 * Math.sin(t / 18 + i);
        const o = (i >= giuTu ? 0.55 : 1 - mo * (0.6 + 0.4 * rnd(13, i))) * nhip;
        return (
          <g key={i}>
            <circle cx={x} cy={y} r={r * 3.2} fill={c} opacity={Math.max(0, o) * 0.12} />
            <circle cx={x} cy={y} r={r} fill={c} opacity={Math.max(0, o)} />
          </g>
        );
      })}
    </g>
  );

/** Trời tối trơn cho tưởng niệm. */
export const TroiTron: React.FC<{ t: number; bang?: BangMau }> = ({ t, bang = BANG.cuu_ho }) => (
  <g>
    <defs><linearGradient id="k2tron" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={bang.troi.tren} /><stop offset="0.7" stopColor={bang.troi.giua} /><stop offset="1" stopColor={bang.troi.chan} /></linearGradient></defs>
    <rect width={1920} height={1080} fill="url(#k2tron)" />
    <Quang x={960} y={900} r={900} mau={bang.troi.sang} o={0.35} />
    <SuongLop y0={600} y1={900} mau={bang.troi.sang} do={0.25} />
    <DoiXa y={900} mau={bang.troi.tren} o={0.85} />
    <DoiXa y={960} mau="#000" o={0.35} seed={11} />
    <SuongLop y0={860} y1={1080} mau={bang.troi.chan} do={0.2} />
    <LayNet mo={16}>{Array.from({ length: 9 }, (_, i) => (
      <circle key={i} cx={(rnd(71, i) * 2000 + t * 0.3) % 2000} cy={150 + rnd(72, i) * 700} r={40 + rnd(73, i) * 70} fill={bang.troi.sang} opacity={0.08} />
    ))}</LayNet>
    <BuiBay t={t} n={30} mau={bang.troi.sang} o={0.25} />
    <rect width={1920} height={1080} fill={bang.troi.sang} opacity={0.03 + 0.02 * Math.sin(t / 30)} />
  </g>
);

/** Bồn chứa lớn (trang trại). nang 0..1 = bị nhấc. */
export const BonChua: React.FC<{ x: number; y: number; s?: number; nang?: number; xoay?: number }> = ({ x, y, s = 1, nang = 0, xoay = 0 }) => (
  <g transform={`translate(${x} ${y - nang * 320}) rotate(${xoay}) scale(${s})`}>
    <rect x={-180} y={-70} width={360} height={140} rx={70} fill="#C9CFCF" stroke="#7A8484" strokeWidth={6} />
    <line x1={-120} y1={-70} x2={-120} y2={70} stroke="#9AA4A6" strokeWidth={4} />
    <line x1={120} y1={-70} x2={120} y2={70} stroke="#9AA4A6" strokeWidth={4} />
  </g>
);

/** Phòng an toàn trên mặt đất (khối bê tông viền teal) giữa đống đổ. */
export const PhongBeTong: React.FC<{ x: number; y: number; s?: number; cua?: number; manh?: boolean; nguoi?: number }> = ({ x, y, s = 1, cua = 0, manh = false, nguoi = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-170} y={-260} width={340} height={260} fill="#8E989A" stroke={P.teal} strokeWidth={7} />
    {Array.from({ length: 6 }, (_, i) => <line key={i} x1={-170} y1={-220 + i * 40} x2={170} y2={-220 + i * 40} stroke="#7A8486" strokeWidth={3} />)}
    <rect x={-70} y={-200} width={120 * (1 - 0.85 * cua)} height={200} fill="#5E6A6E" stroke="#3E4A4E" strokeWidth={5} />
    {cua > 0.2 ? <rect x={-70} y={-200} width={120} height={200} fill="#F2D08A" opacity={0.35 * cua} /> : null}
    {manh ? <g><line x1={90} y1={-150} x2={250} y2={-200} stroke="#B9C2C4" strokeWidth={12} strokeLinecap="round" /><circle cx={90} cy={-150} r={10} fill={P.toi} /></g> : null}
    {Array.from({ length: Math.round(nguoi) }, (_, i) => (
      <g key={i} transform={`translate(${-40 - i * 80} 0)`} fill={P.trang} opacity={0.9}>
        <circle cx={0} cy={-150 + i * 14} r={20 - i * 3} /><rect x={-22 + i * 3} y={-128 + i * 14} width={44 - i * 6} height={128 - i * 14} rx={14} />
      </g>
    ))}
  </g>
);

/** Đống đổ nát (dải mảnh vụn) dưới chân cảnh. */
export const DongDo: React.FC<{ y?: number; n?: number; seed?: number; o?: number }> = ({ y = 860, n = 70, seed = 2, o = 1 }) => (
  <g opacity={o}>
    {Array.from({ length: n }, (_, i) => (
      <rect key={i} x={rnd(seed, i) * 1980 - 30} y={y - rnd(seed + 1, i) * 90} width={30 + rnd(seed + 2, i) * 120} height={10 + rnd(seed + 3, i) * 26}
        fill={['#6A5A48', '#4A5A5C', '#7A6A58', '#3C4448'][i % 4]} transform={`rotate(${rnd(seed + 4, i) * 70 - 35} ${rnd(seed, i) * 1980} ${y})`} />
    ))}
    <rect y={y} width={1920} height={1080 - y} fill="#2A3330" />
  </g>
);

/** Thanh thông tin dưới khung (đặt con số lên cảnh, không cắt sang thẻ trống). */
export const DaiSo: React.FC<{ t: number; lon: string; nho?: string; c?: string; y?: number }> = ({ t, lon, nho, c = P.amber, y = 905 }) => (
  <g>
    <defs><linearGradient id="k2dai" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={P.toi} stopOpacity={0} /><stop offset="0.45" stopColor={P.toi} stopOpacity={0.72} /><stop offset="1" stopColor={P.toi} stopOpacity={0.86} /></linearGradient></defs>
    <rect x={0} y={y - 150} width={1920} height={1080 - (y - 150)} fill="url(#k2dai)" />
    <The t={t} x={960} y={y} lon={lon} nho={nho} s={84} c={c} />
  </g>
);

/** Giờ trong đoạn 20/5 theo giây phim (mốc lấy từ words.json): 2:56 chạm đất, 3:01 Tornado Emergency, ~3:15 trường thứ nhất,
 *  ~3:20 bệnh viện, ~3:35 tan. */
export const gio2013 = (sec: number) => {
  const phut = kf(sec, [[249.2, 56], [266.1, 61], [341.8, 75], [391.4, 80], [411.5, 95]], (x) => x);
  const m = Math.floor(phut); const h = 2 + Math.floor(m / 60);
  return `${h}:${String(m % 60).padStart(2, '0')} PM`;
};

/** Thang F (1999) hoặc EF: cột bậc 0..5, bậc sáng được tô amber. */
export const ThangF: React.FC<{ t: number; tien?: 'F' | 'EF'; sang?: number[] }> = ({ t, tien = 'F', sang = [] }) => (
  <g>
    {[0, 1, 2, 3, 4, 5].map((i) => {
      const h = 80 + i * 70; const x = 420 + i * 220; const on = sang.includes(i);
      return (
        <g key={i} opacity={clamp((t - i * 4) / 8)}>
          <rect x={x - 80} y={820 - h} width={160} height={h} fill={on ? P.amber : P.may} stroke={on ? P.amber : P.teal} strokeWidth={3} opacity={on ? 1 : 0.8} />
          <Chu x={x} y={800 - h} s={44} font="ui" w={700} c={on ? P.amber : P.trang}>{`${tien}${i}`}</Chu>
        </g>
      );
    })}
  </g>
);

/** Bệnh viện thấp (khu nhà một–hai tầng nối nhau, NIST 4.1), không tên. vo 0..1 = vỏ ngoài vỡ dần; khung giữ. */
export const BenhVienThap: React.FC<{ t: number; vo: number; x?: number; y?: number; s?: number }> = ({ t, vo, x = 960, y = 860, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {([[-620, 420, 170], [-180, 520, 300], [360, 380, 170]] as const).map(([x0, w, h], b) => (
      <g key={b}>
        <rect x={x0} y={-h} width={w} height={h} fill="#C9C6BC" stroke="#8A8A80" strokeWidth={4} />
        <rect x={x0} y={-h} width={w} height={14} fill="#6E7472" />
        {Array.from({ length: Math.floor(w / 70) * Math.max(1, Math.round(h / 150)) }, (_, i) => {
          const cot = Math.floor(w / 70); const r = Math.floor(i / cot); const c = i % cot; const vo1 = rnd(31 + b, i) < vo;
          return <rect key={i} x={x0 + 20 + c * 70} y={-h + 40 + r * 120} width={44} height={60} fill={vo1 ? P.toi : P.kinh} opacity={vo1 ? 0.95 : 0.6} />;
        })}
        {vo > 0.5 ? <line x1={x0} y1={-h} x2={x0 + w} y2={-h} stroke={P.teal} strokeWidth={5} opacity={0.8} /> : null}
      </g>
    ))}
    <rect x={-60} y={-90} width={120} height={90} fill="#2E3A3C" />
    {vo > 0 ? Array.from({ length: 30 }, (_, i) => (
      <rect key={i} x={-700 + ((t * 9 + rnd(4, i) * 1400) % 1400)} y={-420 + rnd(6, i) * 380} width={10} height={6} fill={P.mo} opacity={0.7 * vo} transform={`rotate(${t * 3 + i * 20})`} />
    )) : null}
    <rect x={-1200} y={0} width={2400} height={400} fill="#2A3A33" />
  </g>
);
