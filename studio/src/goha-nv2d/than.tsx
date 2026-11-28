import React from 'react';
import { DA, GO, type Gioi, type Huong, type Look, sangHon, toiHon, tron } from './mau';
import { boGoc, duong, elip, type Diem } from './hinh-hoc';
import { Mang, Net, type Ve } from './ve';

// Thân, chân, tay của nhân vật 2D. Đơn vị cm, chân chạm y = 0, y âm là lên (SVG). Số đo lấy từ hinh.py của phần A
// (Blender, mét) sau khi hạ đế giày chạm đất: Đèn Lồng cao ~1,44 m tới núm nắp, Bánh Bao ~1,25 m (không kể chỏm «?»).

export type SoDo = {
  giay: { x: number; w: number; h: number };
  chan: { x: number; r: number; z0: number; z1: number };
  quan: { w: number; z0: number; z1: number };
  vay: { wTren: number; wDuoi: number; z0: number; z1: number };
  ao: { wDuoi: number; wTren: number; z0: number; z1: number; bo: number };
  vai: { x: number; z: number; L1: number; r1: number; L2: number; r2: number; rh: number };
  /** tư thế vẫy: góc vai, góc khuỷu (độ) */
  vay_tay: [number, number];
};

export const SO_DO: Record<Huong, SoDo> = {
  'den-long': {
    giay: { x: 7.8, w: 15.2, h: 9.7 },
    chan: { x: 7.8, r: 5.2, z0: 6, z1: 40 },
    quan: { w: 13.5, z0: 31.5, z1: 48.5 },
    vay: { wTren: 15, wDuoi: 22.5, z0: 30, z1: 50 },
    ao: { wDuoi: 15.1, wTren: 18.5, z0: 42.5, z1: 77.5, bo: 3.4 },
    vai: { x: 17, z: 73, L1: 15, r1: 5.2, L2: 14, r2: 4.8, rh: 5.6 },
    vay_tay: [78, 82],
  },
  'banh-bao': {
    giay: { x: 8.5, w: 14.4, h: 8.8 },
    chan: { x: 8.5, r: 5.8, z0: 6, z1: 27 },
    quan: { w: 16.5, z0: 16.9, z1: 35.9 },
    vay: { wTren: 17.3, wDuoi: 24.5, z0: 19.4, z1: 34.4 },
    ao: { wDuoi: 22, wTren: 18, z0: 28.4, z1: 66.4, bo: 3.4 },
    vai: { x: 19, z: 60.4, L1: 13, r1: 5.4, L2: 12, r2: 4.9, rh: 5.8 },
    vay_tay: [82, 72],
  },
};

const hang = (x0: number, x1: number, z0: number, z1: number): Diem[] => [[x0, -z0], [x1, -z0], [x1, -z1], [x0, -z1]];

/** gân bo: dải vạch dọc mảnh đều nhau */
const Gan: React.FC<{ x0: number; x1: number; y0: number; y1: number; mau: string; buoc?: number }> = ({ x0, x1, y0, y1, mau, buoc = 1.3 }) => {
  const n = Math.max(1, Math.floor((x1 - x0) / buoc));
  return (
    <g>
      {Array.from({ length: n - 1 }, (_, i) => {
        const x = x0 + ((i + 1) * (x1 - x0)) / n;
        return <Net key={i} d={`M${x},${y0}L${x},${y1}`} mau={mau} w={0.2} op={0.8} />;
      })}
    </g>
  );
};

export const ChanGiay: React.FC<{ ve: Ve; huong: Huong; L: Look }> = ({ ve, huong, L }) => {
  const { giay: g, chan: c } = SO_DO[huong];
  return (
    <g>
      {[-1, 1].map((s) => (
        <Mang key={`c${s}`} ve={ve} d={boGoc(hang(s * c.x - c.r, s * c.x + c.r, c.z0, c.z1), 1.2)} mau={L.quan} vien={false} />
      ))}
      {[-1, 1].map((s) => {
        const x = s * g.x;
        const than = boGoc(hang(x - g.w / 2, x + g.w / 2, 0, g.h), [1.5, 1.5, g.h * 0.55, g.h * 0.55]);
        const de = boGoc(hang(x - g.w / 2, x + g.w / 2, 0, 2.3), [1.5, 1.5, 0.2, 0.2]);
        return (
          <g key={`g${s}`}>
            <Mang ve={ve} d={than} mau={L.giay} />
            <Mang ve={ve} d={de} mau={L.ao2} vien={false} />
            <Net d={`M${x - g.w / 2 + 1},-3.1L${x + g.w / 2 - 1},-3.1`} mau={toiHon(L.giay, 0.2)} dash="0.7 0.5" />
            <ellipse cx={x + ve.Ls * g.w * 0.12} cy={-g.h * 0.62} rx={g.w * 0.22} ry={g.h * 0.16} fill="#FFFFFF" opacity={0.28} />
          </g>
        );
      })}
    </g>
  );
};

export const QuanVay: React.FC<{ ve: Ve; huong: Huong; gioi: Gioi; L: Look }> = ({ ve, huong, gioi, L }) => {
  const S = SO_DO[huong];
  if (gioi === 'nu') {
    const v = S.vay;
    const pts: Diem[] = [[-v.wDuoi, -v.z0], [v.wDuoi, -v.z0], [v.wTren, -v.z1], [-v.wTren, -v.z1]];
    const gau = 2.4;
    const k = gau / (v.z1 - v.z0);
    const wg = v.wDuoi + (v.wTren - v.wDuoi) * k;
    return (
      <g>
        <Mang ve={ve} d={boGoc(pts, [2.5, 2.5, 4, 4])} mau={L.ao2} day />
        <path d={boGoc([[-v.wDuoi, -v.z0], [v.wDuoi, -v.z0], [wg, -v.z0 - gau], [-wg, -v.z0 - gau]], [2.5, 2.5, 0, 0])} fill={toiHon(L.ao2, 0.12)} />
        {[-0.62, -0.25, 0.25, 0.62].map((f) => (
          <Net key={f} d={`M${f * v.wTren * 0.95},${-v.z1 + 2}Q${f * (v.wTren + v.wDuoi) * 0.5},${-(v.z0 + v.z1) / 2} ${f * v.wDuoi * 0.95},${-v.z0 - gau}`} mau={toiHon(L.ao2, 0.2)} w={0.24} op={0.7} />
        ))}
      </g>
    );
  }
  const q = S.quan;
  return (
    <g>
      <Mang ve={ve} d={boGoc(hang(-q.w, q.w, q.z0, q.z1), [3, 3, 5, 5])} mau={L.quan} vien={false} />
      <Net d={`M0,${-q.z0}L0,${-q.z0 - (q.z1 - q.z0) * 0.45}`} mau={toiHon(L.quan, 0.3)} w={0.3} />
    </g>
  );
};

/** Thân áo: Đèn Lồng áo dày cổ tròn có nẹp và cúc; Bánh Bao hoodie có túi kangaroo, dây rút, cổ mũ cuộn. */
export const Ao: React.FC<{ ve: Ve; huong: Huong; L: Look; toa: number }> = ({ ve, huong, L, toa }) => {
  const a = SO_DO[huong].ao;
  const h = a.z1 - a.z0;
  const wAt = (z: number) => a.wDuoi + (a.wTren - a.wDuoi) * ((z - a.z0) / h);
  const pts: Diem[] = [[-a.wDuoi, -a.z0], [a.wDuoi, -a.z0], [a.wTren, -a.z1], [-a.wTren, -a.z1]];
  const than = boGoc(pts, huong === 'banh-bao' ? [4, 4, 9, 9] : [3, 3, 7, 7]);
  const zb = a.z0 + a.bo;
  const bo = boGoc([[-a.wDuoi, -a.z0], [a.wDuoi, -a.z0], [wAt(zb), -zb], [-wAt(zb), -zb]], [huong === 'banh-bao' ? 4 : 3, huong === 'banh-bao' ? 4 : 3, 0, 0]);
  const net = toiHon(L.ao, 0.2);
  // nếp vải mảnh ở nách và hông
  const nep = [-1, 1].map((s) => (
    <g key={s} opacity={0.55}>
      <Net d={`M${s * (wAt(a.z1 - 9) - 1.5)},${-(a.z1 - 9)}q${-s * 3},2 ${-s * 4.5},5.5`} mau={net} w={0.25} />
      <Net d={`M${s * (wAt(zb + 4) - 1)},${-(zb + 4)}q${-s * 2.5},-1.2 ${-s * 5},-0.6`} mau={net} w={0.25} />
    </g>
  ));
  return (
    <g>
      <Mang ve={ve} d={than} mau={L.ao} toa={toa} day />
      <path d={bo} fill={toiHon(L.ao, 0.06)} />
      <Gan x0={-a.wDuoi + 1} x1={a.wDuoi - 1} y0={-a.z0 - 0.4} y1={-zb + 0.2} mau={net} />
      <Net d={`M${-wAt(zb)},${-zb}L${wAt(zb)},${-zb}`} mau={net} w={0.26} />
      {nep}
      {huong === 'den-long' ? <NepCuc L={L} zb={zb} z1={a.z1} /> : <TuiDay L={L} />}
    </g>
  );
};

const NepCuc: React.FC<{ L: Look; zb: number; z1: number }> = ({ L, zb, z1 }) => {
  const net = toiHon(L.ao2, 0.22);
  return (
    <g>
      <path d={boGoc(hang(-2.6, 2.6, zb, z1 - 2.5), 0.6)} fill={L.ao2} />
      <Net d={`M-2.6,${-zb}L-2.6,${-(z1 - 2.5)}`} mau={net} />
      <Net d={`M2.6,${-zb}L2.6,${-(z1 - 2.5)}`} mau={net} />
      {[z1 - 7, z1 - 17, z1 - 27].map((z) => (
        <g key={z}>
          <circle cx={0} cy={-z} r={1} fill={toiHon(L.ao2, 0.35)} />
          <circle cx={-0.3} cy={-z - 0.3} r={0.32} fill={sangHon(L.ao2, 0.5)} opacity={0.7} />
        </g>
      ))}
    </g>
  );
};

const TuiDay: React.FC<{ L: Look }> = ({ L }) => {
  const tui: Diem[] = [[-11, -34.4], [11, -34.4], [9.5, -44.4], [-9.5, -44.4]];
  const mau = tron(L.ao, L.ao2, 0.55);
  const chi = toiHon(L.ao, 0.28);
  return (
    <g>
      <path d={boGoc(tui, [2.5, 2.5, 1.2, 1.2])} fill={mau} />
      <path d={boGoc([[-10.1, -35.2], [10.1, -35.2], [8.7, -43.6], [-8.7, -43.6]], [2, 2, 1, 1])} fill="none" stroke={chi} strokeWidth={0.2} strokeDasharray="0.7 0.5" />
      <Net d="M-9.5,-44.4L-11,-36" mau={toiHon(mau, 0.3)} w={0.35} />
      <Net d="M9.5,-44.4L11,-36" mau={toiHon(mau, 0.3)} w={0.35} />
      {[-1, 1].map((s) => (
        <g key={s}>
          <path d={`M${s * 4.4},-64Q${s * 4.9},-57 ${s * 4.7},-51`} fill="none" stroke={L.day} strokeWidth={1.3} strokeLinecap="round" />
          <path d={`M${s * 4.7},-51L${s * 4.68},-49.2`} fill="none" stroke={toiHon(L.day, 0.4)} strokeWidth={1.3} strokeLinecap="round" />
        </g>
      ))}
    </g>
  );
};

/** Cổ áo phía trước: Đèn Lồng cổ tròn quanh cổ gỗ; Bánh Bao cổ mũ cuộn dày (mũ trùm nằm sau). */
export const CoAo: React.FC<{ ve: Ve; huong: Huong; L: Look; toa: number }> = ({ ve, huong, L, toa }) => {
  const net = toiHon(L.ao2, 0.22);
  if (huong === 'den-long') {
    return (
      <g>
        <Mang ve={ve} d={boGoc(hang(-9.6, 9.6, 74.6, 79.2), 2.3)} mau={L.ao2} toa={toa} />
        <ellipse cx={0} cy={-78.2} rx={5.4} ry={1.4} fill={toiHon(L.ao2, 0.45)} />
        <Gan x0={-8.6} x1={8.6} y0={-75} y1={-77.2} mau={net} buoc={1.1} />
      </g>
    );
  }
  return (
    <g>
      <Mang ve={ve} d={boGoc(hang(-12.8, 12.8, 61.4, 69.6), 4.1)} mau={L.ao2} />
      <Gan x0={-11.5} x1={11.5} y0={-61.9} y1={-65.6} mau={net} buoc={1.2} />
    </g>
  );
};

export const MuTrum: React.FC<{ ve: Ve; L: Look }> = ({ ve, L }) => (
  <Mang ve={ve} d={boGoc(hang(-15.2, 15.2, 58, 71.5), 6.5)} mau={toiHon(L.ao2, 0.1)} vien={false} />
);

// ------------------------------------------------------------------ tay
export type GocTay = { a: number; b: number; nam?: boolean };

/** Một cánh tay hai đốt: a = góc vai tính từ thẳng xuống, dương là giang ra ngoài; b = gập khuỷu thêm (độ). */
export const Tay: React.FC<{ ve: Ve; huong: Huong; L: Look; s: 1 | -1; goc: GocTay; nang: number; toa: number }> = ({
  ve, huong, L, s, goc, nang, toa,
}) => {
  const v = SO_DO[huong].vai;
  const rad = Math.PI / 180;
  const t1 = goc.a;
  const t2 = goc.a + goc.b;
  const x0 = s * v.x;
  const y0 = -v.z - nang;
  const kx = x0 + v.L1 * s * Math.sin(t1 * rad);
  const ky = y0 + v.L1 * Math.cos(t1 * rad);
  const lat1 = Math.cos(t1 * rad) < 0;
  const lat2 = Math.cos(t2 * rad) < 0;
  const mauTay = huong === 'den-long' ? GO : DA;
  const net = toiHon(L.ao, 0.2);
  const doan = (L1: number, r: number) => boGoc(hang(-r, r, 0.4 * r, -(L1 + 0.4 * r)), r * 0.98);
  // ngón cái về phía thân: phía màn hình −s; trong khung cẳng tay đã xoay, trục x cục bộ đổi chiều khi tay giơ lên
  const ngonX = -s * (lat2 ? -1 : 1);
  const rh = v.rh * (goc.nam ? 0.9 : 1);
  const ry = rh * (goc.nam ? 0.85 : 1.02);
  return (
    <g>
      <g transform={`translate(${x0},${y0}) rotate(${-s * t1})`}>
        <Mang ve={ve} d={doan(v.L1, v.r1)} mau={L.ao} lat={lat1} toa={toa} />
      </g>
      <g transform={`translate(${kx},${ky}) rotate(${-s * t2})`}>
        <Mang ve={ve} d={doan(v.L2, v.r2)} mau={L.ao} lat={lat2} />
        <path d={boGoc(hang(-v.r2 - 0.25, v.r2 + 0.25, -(v.L2 - 2.8), -(v.L2 + 0.2)), 0.9)} fill={toiHon(L.ao, 0.07)} />
        <Gan x0={-v.r2} x1={v.r2} y0={v.L2 - 2.6} y1={v.L2} mau={net} buoc={1.1} />
        <g transform={`translate(0,${v.L2 + rh * 0.55})`}>
          <Mang ve={ve} d={duong(elip(0, 0, rh * 0.86, ry))} mau={mauTay} lat={lat2} vien={false} />
          <Mang ve={ve} d={duong(elip(ngonX * rh * 0.66, -rh * 0.05, rh * 0.3, rh * 0.42, 24))} mau={toiHon(mauTay, 0.03)} lat={lat2} vien={false} bong={0.5} />
          {goc.nam ? <Net d={`M${-rh * 0.5},${rh * 0.15}Q0,${rh * 0.35} ${rh * 0.5},${rh * 0.15}`} mau={toiHon(mauTay, 0.25)} w={0.25} /> : null}
          {/* nét viền sáng mảnh quanh bàn tay (chỉ ở tay, như găng tay awaken) */}
          <ellipse cx={0} cy={0} rx={rh * 0.86} ry={ry} fill="none" stroke={sangHon(mauTay, 0.55)} strokeWidth={0.32} opacity={0.85} />
        </g>
      </g>
    </g>
  );
};
