/**
 * Bộ ánh sáng & chiều sâu (công thức hình đợt 1–2) cho cảnh KHÔNG dùng khuôn phố: nội thất, đồ vật cận, bản đồ, tưởng niệm.
 *   <Quang x y r mau o />          quầng sáng màu tuỳ chọn (screen) — đèn, màn hình, cửa sổ
 *   <TiaSang tu den mau o />       tia sáng hình thang từ cửa sổ xuống sàn
 *   <BuiBay t n mau />             hạt bụi lơ lửng trôi chậm trong tia sáng
 *   <TienCanhMo mo>                lớp tiền cảnh làm mờ (độ sâu trường ảnh)
 *   <Phong ... />                  khuôn phòng nội thất: tường có vân, cửa sổ bão + mưa, đèn trần, sàn phản chiếu, đèn khẩn cấp
 *   <Vet t />                      vân bề mặt (vết loang) phủ nhẹ lên mảng phẳng
 */
import React from 'react';
import { clamp, rnd } from '../../engine';
import { LayNet } from '../../thu-vien-2d/dung-phim';
import { P } from '../EP001-joplin-2011/kit';

let _n = 0;
const useMa = (ten: string) => React.useMemo(() => `${ten}-${++_n}`, [ten]);

export const Quang: React.FC<{ x: number; y: number; r: number; mau?: string; o?: number }> = ({ x, y, r, mau = '#FFC870', o = 1 }) => {
  const id = useMa('q');
  return (
    <g style={{ mixBlendMode: 'screen' }} opacity={o}>
      <defs><radialGradient id={id}><stop offset="0" stopColor={mau} stopOpacity={0.75} /><stop offset="0.35" stopColor={mau} stopOpacity={0.3} /><stop offset="1" stopColor={mau} stopOpacity={0} /></radialGradient></defs>
      <circle cx={x} cy={y} r={r} fill={`url(#${id})`} />
    </g>
  );
};

export const TiaSang: React.FC<{ tu: [number, number, number]; den: [number, number, number]; mau?: string; o?: number }> = ({ tu, den, mau = '#C9D8DC', o = 0.18 }) => {
  const id = useMa('tia');
  const [x0, y0, w0] = tu; const [x1, y1, w1] = den;
  return (
    <g style={{ mixBlendMode: 'screen' }}>
      <defs><linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={mau} stopOpacity={o} /><stop offset="1" stopColor={mau} stopOpacity={0} /></linearGradient></defs>
      <path d={`M ${x0} ${y0} L ${x0 + w0} ${y0} L ${x1 + w1} ${y1} L ${x1} ${y1} Z`} fill={`url(#${id})`} />
    </g>
  );
};

export const BuiBay: React.FC<{ t: number; n?: number; mau?: string; x0?: number; x1?: number; y0?: number; y1?: number; o?: number }> =
  ({ t, n = 40, mau = '#E8E2D4', x0 = 0, x1 = 1920, y0 = 0, y1 = 1080, o = 0.5 }) => (
    <g>
      {Array.from({ length: n }, (_, i) => {
        const x = x0 + ((rnd(41, i) * (x1 - x0) + t * (0.3 + rnd(42, i) * 0.5)) % (x1 - x0));
        const y = y0 + ((rnd(43, i) * (y1 - y0) - t * (0.15 + rnd(44, i) * 0.3) + 4 * (y1 - y0)) % (y1 - y0));
        return <circle key={i} cx={x} cy={y} r={1.5 + rnd(45, i) * 2.5} fill={mau} opacity={o * (0.4 + 0.6 * Math.abs(Math.sin(t / 30 + i)))} />;
      })}
    </g>
  );

export const TienCanhMo: React.FC<{ mo?: number; children: React.ReactNode }> = ({ mo = 9, children }) => <LayNet mo={mo}>{children}</LayNet>;

export const Vet: React.FC<{ seed?: number; o?: number; x?: number; y?: number; w?: number; h?: number }> = ({ seed = 1, o = 0.12, x = 0, y = 0, w = 1920, h = 1080 }) => (
  <g opacity={o * 0.45}><LayNet mo={28}>
    {Array.from({ length: 26 }, (_, i) => (
      <ellipse key={i} cx={x + rnd(seed, i) * w} cy={y + rnd(seed + 1, i) * h} rx={40 + rnd(seed + 2, i) * 180} ry={20 + rnd(seed + 3, i) * 90}
        fill={i % 2 ? '#000' : '#FFF'} opacity={0.25 + rnd(seed + 4, i) * 0.4} />
    ))}
  </LayNet></g>
);

type CuaSoNT = { x: number; y: number; w: number; h: number };
/** Khuôn phòng nội thất 2.5D: tường sau, sàn phối cảnh, cửa sổ nhìn ra bão, đèn trần, đèn khẩn cấp đỏ. */
export const Phong: React.FC<{
  t: number; tuong?: string; san?: string; cuaSo?: CuaSoNT[]; denTran?: number[]; denO?: number; khanCap?: number; troi?: string; mua?: boolean; yTuong?: number; chop?: number;
}> = ({ t, tuong = '#3E4A4C', san = '#4A4038', cuaSo = [], denTran = [], denO = 0.8, khanCap = 0, troi = '#5E7478', mua = true, yTuong = 760, chop = 0 }) => {
  const idS = useMa('san'); const idT = useMa('tuong');
  const nhay = khanCap > 0 ? 0.55 + 0.45 * Math.max(0, Math.sin(t / 6)) : 0;
  return (
    <g>
      <defs>
        <linearGradient id={idT} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={tuong} /><stop offset="1" stopColor="#000" stopOpacity={0.35} /></linearGradient>
        <linearGradient id={idS} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={san} /><stop offset="1" stopColor="#000" stopOpacity={0.6} /></linearGradient>
      </defs>
      <rect width={1920} height={yTuong} fill={tuong} /><rect width={1920} height={yTuong} fill={`url(#${idT})`} opacity={0.5} />
      <Vet seed={3} o={0.06} h={yTuong} />
      <rect y={yTuong - 18} width={1920} height={18} fill="#000" opacity={0.3} />
      <rect y={yTuong} width={1920} height={1080 - yTuong} fill={san} /><rect y={yTuong} width={1920} height={1080 - yTuong} fill={`url(#${idS})`} />
      {Array.from({ length: 9 }, (_, i) => <line key={i} x1={960 + (i - 4) * 260} y1={yTuong} x2={960 + (i - 4) * 700} y2={1080} stroke="#000" strokeWidth={2} opacity={0.15} />)}
      {cuaSo.map((c, i) => (
        <g key={i}>
          <rect x={c.x} y={c.y} width={c.w} height={c.h} fill={troi} />
          <rect x={c.x} y={c.y} width={c.w} height={c.h} fill="#FFF" opacity={0.08 + chop * 0.5} />
          {mua ? Array.from({ length: 14 }, (_, k) => {
            const yy = c.y + ((t * 22 + rnd(50 + i, k) * c.h) % c.h);
            return <line key={k} x1={c.x + rnd(51 + i, k) * c.w} y1={yy} x2={c.x + rnd(51 + i, k) * c.w - 6} y2={Math.min(c.y + c.h, yy + 30)} stroke="#D8E4E6" strokeWidth={2} opacity={0.35} />;
          }) : null}
          <rect x={c.x - 10} y={c.y - 10} width={c.w + 20} height={c.h + 20} fill="none" stroke="#1E2426" strokeWidth={18} />
          <line x1={c.x + c.w / 2} y1={c.y} x2={c.x + c.w / 2} y2={c.y + c.h} stroke="#1E2426" strokeWidth={10} />
          <TiaSang tu={[c.x, c.y + c.h, c.w]} den={[c.x + 200, 1080, c.w * 1.6]} mau={troi} o={0.22 + chop * 0.3} />
          <rect x={c.x + 120} y={yTuong + 40} width={c.w * 1.2} height={60} fill={troi} opacity={0.12} />
        </g>
      ))}
      {denTran.map((x, i) => (
        <g key={i}>
          <rect x={x - 110} y={20} width={220} height={18} rx={4} fill="#EDEFE6" opacity={denO} />
          <Quang x={x} y={40} r={320} mau="#E8EEDC" o={0.55 * denO} />
        </g>
      ))}
      {khanCap > 0 ? <g><rect x={1700} y={110} width={120} height={46} rx={6} fill="#C8553D" opacity={nhay} /><Quang x={1760} y={133} r={260} mau="#E0553D" o={0.6 * nhay * khanCap} /></g> : null}
    </g>
  );
};

/** Viền khung cửa / cột tiền cảnh mờ (độ sâu). */
export const KhungTienCanh: React.FC<{ trai?: boolean; phai?: boolean; mau?: string }> = ({ trai = true, phai = false, mau = '#0C1012' }) => (
  <TienCanhMo mo={10}>
    {trai ? <rect x={-40} y={-40} width={190} height={1160} fill={mau} /> : null}
    {phai ? <rect x={1770} y={-40} width={190} height={1160} fill={mau} /> : null}
  </TienCanhMo>
);

/** Đồi thấp chân trời (bóng) cho cảnh trời trơn — tạo mặt phẳng đất, không ghim địa điểm. */
export const DoiXa: React.FC<{ y?: number; mau?: string; o?: number; seed?: number }> = ({ y = 860, mau = '#1A2436', o = 1, seed = 7 }) => (
  <g opacity={o}>
    <path d={`M -40 ${y} ${Array.from({ length: 5 }, (_, i) => `Q ${i * 400 + 200} ${y - 40 - rnd(seed, i) * 60} ${(i + 1) * 400} ${y - rnd(seed + 1, i) * 24}`).join(' ')} L 2000 1100 L -40 1100 Z`} fill={mau} />
  </g>
);

export { clamp, P };
