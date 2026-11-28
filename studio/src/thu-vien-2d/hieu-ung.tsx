/**
 * Bộ hiệu ứng không khí dùng chung (đợt 1) cho cảnh 2D vector — mọi tập dùng lại, chỉ chỉnh thông số.
 *
 *   <SuongLop y0 y1 mau do />        sương giữa các lớp cảnh (lớp xa nhạt dần, ngả màu trời) → chiều sâu
 *   <VanHat t manh />                 vân hạt phim + vân giấy phủ toàn khung (feTurbulence, đổi hạt theo khung)
 *   chopManh(t, khung[])              cường độ chớp 0..1 tại khung t (nháy đôi, tắt dần)
 *   <ChopTroi manh x y />             đặt NGAY SAU lớp trời: chân trời bừng sáng sau phễu/nhà → bóng đen ngược sáng
 *   <ChopToi manh />                  đặt CUỐI CÙNG: tối nhẹ tiền cảnh khi chớp (giữ hiệu ứng ngược sáng)
 *   <QuangDen diem[] />               quầng sáng ấm quanh cửa sổ/đèn xe (screen)
 *   <VungSangDat diem[] y />          vệt sáng cửa sổ hắt xuống cỏ/đường
 *   nhapNhay(t, tu, den, seed)        độ sáng đèn 0..1: chập chờn từ khung `tu`, tắt hẳn ở khung `den` (mất điện)
 *   <DayDien cot[] y t gio />         dây điện võng giữa các cột, đung đưa theo gió
 *   <LaBay t n gio tamX tamY />       lá/mảnh nhỏ bị cuốn bay về phía tâm lốc theo đường xoắn
 *   <MuaBan t yDat />                 hạt mưa bắn tung trên mặt đường/vỉa hè
 *   <RemMua t x0 rong o />            rèm mưa trắng đục cuốn ngang qua cảnh (lốc tới gần)
 *
 * Thứ tự lớp gợi ý: Trời → ChopTroi → [lớp xa] → SuongLop → [lớp giữa] → VungSangDat/QuangDen → SuongLop nhẹ
 *                    → [lớp gần] → Mua/MuaBan/LaBay/RemMua → VanHat → ChopToi → tối góc.
 */
import React from 'react';
import { rnd } from './pho';

let _id = 0;
const useId = (ten: string) => React.useMemo(() => `${ten}-${++_id}`, [ten]);

export const SuongLop: React.FC<{ y0: number; y1: number; mau?: string; do?: number; nguoc?: boolean }> = ({
  y0, y1, mau = '#7E968E', do: d = 0.35, nguoc = false,
}) => {
  const id = useId('suong');
  return (
    <g>
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={mau} stopOpacity={nguoc ? d : 0} />
          <stop offset="1" stopColor={mau} stopOpacity={nguoc ? 0 : d} />
        </linearGradient>
      </defs>
      <rect x={-100} y={y0} width={2120} height={y1 - y0} fill={`url(#${id})`} />
    </g>
  );
};

export const VanHat: React.FC<{ t: number; manh?: number; giay?: number }> = ({ t, manh = 0.09, giay = 0.05 }) => {
  const id = useId('hat');
  const seed = Math.floor(t / 2) % 50; // đổi hạt mỗi 2 khung như phim nhựa
  return (
    <g style={{ mixBlendMode: 'overlay' }} pointerEvents="none">
      <defs>
        <filter id={`${id}-h`} x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} result="n" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <filter id={`${id}-g`} x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves={3} seed={3} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
      </defs>
      <rect width={1920} height={1080} filter={`url(#${id}-h)`} opacity={manh} />
      <rect width={1920} height={1080} filter={`url(#${id}-g)`} opacity={giay} />
    </g>
  );
};

/** Cường độ chớp: mỗi tia nháy đôi (sáng – tối – sáng) rồi tắt dần trong ~8 khung. */
export const chopManh = (t: number, khung: number[]) => {
  let m = 0;
  for (const k of khung) {
    const d = t - k;
    if (d < 0 || d > 10) continue;
    const v = d < 2 ? 1 : d < 3 ? 0.25 : d < 5 ? 0.8 : Math.max(0, 0.8 * (1 - (d - 5) / 5));
    m = Math.max(m, v);
  }
  return m;
};

export const ChopTroi: React.FC<{ manh: number; x?: number; y?: number; r?: number }> = ({ manh, x = 760, y = 560, r = 900 }) => {
  const id = useId('chop');
  if (manh <= 0) return null;
  return (
    <g>
      <defs>
        <radialGradient id={id} cx={x} cy={y} r={r} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#F4F8FF" stopOpacity={1} />
          <stop offset="0.4" stopColor="#C8D8EA" stopOpacity={0.9} />
          <stop offset="1" stopColor="#6A8AA8" stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect width={1920} height={1080} fill={`url(#${id})`} opacity={manh} />
    </g>
  );
};

export const ChopToi: React.FC<{ manh: number }> = ({ manh }) =>
  manh > 0 ? <rect width={1920} height={1080} fill="#050B10" opacity={0.5 * manh} style={{ mixBlendMode: 'multiply' }} /> : null;

export type DiemSang = { x: number; y: number; r?: number; mau?: string; o?: number };

export const QuangDen: React.FC<{ diem: DiemSang[]; o?: number }> = ({ diem, o = 1 }) => {
  const id = useId('quang');
  return (
    <g style={{ mixBlendMode: 'screen' }} opacity={o}>
      <defs>
        <radialGradient id={id}>
          <stop offset="0" stopColor="#FFC870" stopOpacity={0.8} />
          <stop offset="0.4" stopColor="#F2A93B" stopOpacity={0.35} />
          <stop offset="1" stopColor="#F2A93B" stopOpacity={0} />
        </radialGradient>
      </defs>
      {diem.map((d, i) => <circle key={i} cx={d.x} cy={d.y} r={d.r ?? 70} fill={`url(#${id})`} opacity={d.o ?? 1} />)}
    </g>
  );
};

export const VungSangDat: React.FC<{ diem: DiemSang[]; y: number; o?: number }> = ({ diem, y, o = 1 }) => {
  const id = useId('vsd');
  return (
    <g style={{ mixBlendMode: 'screen' }} opacity={o}>
      <defs>
        <radialGradient id={id}>
          <stop offset="0" stopColor="#F5B34E" stopOpacity={0.35} />
          <stop offset="1" stopColor="#F5B34E" stopOpacity={0} />
        </radialGradient>
      </defs>
      {diem.map((d, i) => <ellipse key={i} cx={d.x} cy={y + 22} rx={(d.r ?? 60) * 1.4} ry={(d.r ?? 60) * 0.35} fill={`url(#${id})`} />)}
    </g>
  );
};

/** Đèn chập chờn từ khung `tu`, tắt hẳn ở khung `den` (mất điện). Trước `tu` sáng 1. */
export const nhapNhay = (t: number, tu = 1e9, den = 1e9, seed = 1) => {
  if (t < tu) return 1;
  if (t >= den) return 0;
  return rnd(seed, Math.floor(t / 2)) > 0.45 ? 1 : 0.15;
};

/** Dây điện võng giữa các cột (cot = danh sách x), đỉnh cột ở y; gio = biên độ đung đưa (px). */
export const DayDien: React.FC<{ cot: number[]; y: number; t: number; gio?: number; hCot?: number; mau?: string }> = ({
  cot, y, t, gio = 10, hCot = 330, mau = '#141B1F',
}) => (
  <g>
    {cot.map((x, i) => (
      <g key={`c${i}`}>
        <rect x={x - 6} y={y} width={12} height={hCot} fill="#3B3029" stroke="#1A2226" strokeWidth={2} />
        <rect x={x - 44} y={y + 14} width={88} height={8} fill="#3B3029" stroke="#1A2226" strokeWidth={2} />
      </g>
    ))}
    {cot.slice(0, -1).map((x, i) => {
      const x2 = cot[i + 1];
      return [-30, 30].map((dx, k) => {
        const vong = 38 + Math.sin(t / 11 + i * 1.7 + k) * gio;
        return <path key={`${i}${k}`} d={`M ${x + dx} ${y + 16} Q ${(x + x2) / 2} ${y + 16 + vong * 2} ${x2 + dx} ${y + 16}`}
          fill="none" stroke={mau} strokeWidth={3} />;
      });
    })}
  </g>
);

/** Lá và mảnh nhỏ bị gió cuốn: bay ngang theo hướng gió, xoắn dần về tâm lốc (tamX, tamY). */
export const LaBay: React.FC<{ t: number; n?: number; gio?: number; tamX?: number; tamY?: number; mau?: string[] }> = ({
  t, n = 40, gio = 1, tamX = 760, tamY = 420, mau = ['#4E7A50', '#6A9663', '#B98B5E', '#35583A'],
}) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const chu = 70 + rnd(21, i) * 60; // chu kỳ một lá (khung)
      const p = ((t + rnd(22, i) * chu) % chu) / chu;
      const x0 = 1900 * rnd(23, i) + 200;
      const y0 = 650 + rnd(24, i) * 300;
      const x = x0 + (tamX - x0) * p * gio + Math.sin(p * 9 + i) * 40;
      const y = y0 + (tamY - y0) * p * p * gio + Math.cos(p * 7 + i) * 30;
      const s = (1 - p * 0.6) * (0.7 + rnd(25, i) * 0.6);
      return (
        <ellipse key={i} cx={x} cy={y} rx={12 * s} ry={5 * s} fill={mau[i % mau.length]}
          transform={`rotate(${t * (6 + i % 5) + i * 40} ${x} ${y})`} opacity={Math.sin(p * Math.PI)} />
      );
    })}
  </g>
);

/** Hạt mưa bắn: vòng tròn dẹt nở rộng rồi tan trên mặt đất trong dải y yDat..yDat+cao. */
export const MuaBan: React.FC<{ t: number; yDat: number; cao?: number; n?: number; o?: number }> = ({ t, yDat, cao = 180, n = 60, o = 0.5 }) => (
  <g stroke="#B8CCD0" fill="none" opacity={o}>
    {Array.from({ length: n }, (_, i) => {
      const chu = 12 + Math.floor(rnd(31, i) * 10);
      const p = ((t + i * 3) % chu) / chu;
      const x = rnd(32, i + Math.floor((t + i * 3) / chu) * 7) * 1920;
      const y = yDat + rnd(33, i + Math.floor((t + i * 3) / chu) * 5) * cao;
      return <ellipse key={i} cx={x} cy={y} rx={4 + p * 16} ry={1.5 + p * 4} strokeWidth={2 * (1 - p)} opacity={1 - p} />;
    })}
  </g>
);

/** Rèm mưa: dải trắng đục dọc, mép mềm, trôi ngang (x0 + tốc độ * t). */
export const RemMua: React.FC<{ t: number; x0?: number; tocDo?: number; rong?: number; o?: number }> = ({
  t, x0 = -600, tocDo = 6, rong = 700, o = 0.35,
}) => {
  const id = useId('rem');
  const x = x0 + t * tocDo;
  return (
    <g>
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#A8BCC0" stopOpacity={0} />
          <stop offset="0.5" stopColor="#A8BCC0" stopOpacity={o} />
          <stop offset="1" stopColor="#A8BCC0" stopOpacity={0} />
        </linearGradient>
      </defs>
      <rect x={x} y={0} width={rong} height={1080} fill={`url(#${id})`} transform={`skewX(-12)`} />
    </g>
  );
};
