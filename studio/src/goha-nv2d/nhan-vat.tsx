import React, { useId } from 'react';
import { DEN_THEO_CAM, LOOK, type BieuCam, type Gioi, type Huong, type HuongDen, type MauPhe, type TuThe } from './mau';
import { Ao, ChanGiay, CoAo, MuTrum, QuanVay, SO_DO, Tay, type GocTay } from './than';
import { BB, DL, DauBanhBao, DauDenLong, HAT_TUA, Tua } from './dau';
import { DefsVe, Mang, type Ve } from './ve';
import { GO } from './mau';
import { boGoc } from './hinh-hoc';

// Nhân vật 2D vẽ vector của thiết kế A vòng 8 (Đèn Lồng, Bánh Bao), theo chất vẽ nhân vật 2D của awaken.
// Đơn vị nội bộ là cm; nhóm ngoài nhân pxPerCm. Chân chạm (x, floor). Mọi chuyển động là hàm của khung t và nhịp lặp
// `nhip` (thở một vòng mỗi nhịp, chớp mắt một lần mỗi nhịp, vẫy 2 lần mỗi 15 khung) nên dải thẻ lặp liền mạch.

export type NhanVat2DProps = {
  huong: Huong;
  gioi: Gioi;
  bieu_cam?: BieuCam;
  tu_the?: TuThe;
  /** mặc định nam xanh, nữ hồng */
  mau_phe?: MauPhe;
  huong_den?: HuongDen;
  /** khung hiện tại và độ dài vòng lặp (khung) */
  t?: number;
  nhip?: number;
  x?: number;
  floor?: number;
  pxPerCm?: number;
  /** liếc xuống (đơn vị mặt) */
  nhin_xuong?: number;
  /** độ sáng màn hình điện thoại (viền) khi tu_the = cam-dien-thoai, 0..1 */
  sang_dt?: number;
  /** nếu có: chớp mắt đúng khung này và khung sau (tính theo t, thay cho nhịp lặp) */
  chop_tai?: number;
};

const TU_THE_GOC: Record<TuThe, [GocTay, GocTay]> = {
  // [tay bên trái màn hình (tay phải nhân vật), tay bên phải màn hình]
  dung: [{ a: 8, b: 6 }, { a: 8, b: 6 }],
  vay: [{ a: 80, b: 80 }, { a: 8, b: 6 }],
  vui: [{ a: 118, b: 28 }, { a: 118, b: 28 }],
  buon: [{ a: 3, b: 3 }, { a: 3, b: 3 }],
  so: [{ a: 32, b: 158, nam: true }, { a: 32, b: 158, nam: true }],
  gian: [{ a: 24, b: -12, nam: true }, { a: 24, b: -12, nam: true }],
  nguong: [{ a: 158, b: 36 }, { a: 10, b: 8 }],
  // hai khuỷu ngoài, cẳng tay chéo vào giữa ngực: hai bàn tay ôm hai mép điện thoại ở ngực
  'cam-dien-thoai': [{ a: 25, b: -95 }, { a: 25, b: -95 }],
};

/** nghiêng đầu theo cảm xúc (độ, dương = nghiêng về phải màn hình) */
const NGHIENG: Partial<Record<BieuCam, number>> = { buon: 8, nguong: -7, vui: 4, so: -2, 'ngac-nhien': -3 };

/** Mặt lưng điện thoại giữa hai bàn tay (người xem thấy lưng máy, màn hình quay về mặt nhân vật): viền sáng lạnh mảnh, chấm camera. */
const DienThoai: React.FC<{ ve: Ve; nang: number; sang: number; tho: number }> = ({ ve, nang, sang, tho }) => {
  const w = 9.2;
  const h = 17.5;
  const cy = -56 - nang + 0.2 * tho;
  const rim = `rgba(150,230,255,${0.85 * sang})`;
  return (
    <g transform={`translate(0,${cy}) rotate(${-4 * ve.Ls})`}>
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={1.6} fill="#1B1826" />
      <rect x={-w / 2 + 0.45} y={-h / 2 + 0.45} width={w - 0.9} height={h - 0.9} rx={1.25} fill={`rgba(170,232,255,${0.55 + 0.4 * sang})`} />
      <rect x={-w / 2 + 1.2} y={-h / 2 + 2.2} width={w - 2.4} height={1.1} rx={0.5} fill="rgba(20,40,70,0.55)" />
      <rect x={-w / 2 + 1.2} y={-h / 2 + 4.6} width={w * 0.55} height={3.2} rx={0.9} fill="rgba(255,255,255,0.8)" />
      <rect x={w / 2 - 1.2 - w * 0.5} y={-h / 2 + 8.6} width={w * 0.5} height={3} rx={0.9} fill="rgba(40,120,200,0.7)" />
      <rect x={-w / 2 + 1.2} y={-h / 2 + 12.4} width={w * 0.42} height={2.6} rx={0.9} fill="rgba(255,255,255,0.8)" />
      <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={1.6} fill="none" stroke={rim} strokeWidth={0.35} />
    </g>
  );
};

export const NhanVat2D: React.FC<NhanVat2DProps> = ({
  huong, gioi, bieu_cam = 'binh-thuong', tu_the = 'dung', mau_phe, huong_den = 'phai', t = 0, nhip = 30,
  x = 960, floor = 1040, pxPerCm = 5, nhin_xuong = 0, sang_dt = 1, chop_tai,
}) => {
  const uid = 'nv' + useId().replace(/[^a-zA-Z0-9]/g, '');
  const ve: Ve = { uid, Ls: huong_den === 'phai' ? 1 : -1 };
  const L = LOOK[mau_phe ?? (gioi === 'nam' ? 'xanh' : 'hong')];
  const S = SO_DO[huong];
  const den = huong === 'den-long';

  // ---- nhịp: thở, chớp mắt, vẫy
  const f = ((Math.round(t) % nhip) + nhip) % nhip;
  const ph = (2 * Math.PI * f) / nhip;
  const tho = Math.sin(ph);
  const chop = Math.round(nhip * 0.6);
  const nham = chop_tai === undefined ? f === chop || f === chop + 1 : Math.round(t) === chop_tai || Math.round(t) === chop_tai + 1;
  const kTho = 0.012 * tho;
  const nang = (S.ao.z1 - S.ao.z0) * kTho; // phần trên thân nâng lên khi hít vào
  const [gT, gP] = TU_THE_GOC[tu_the];
  const vay = tu_the === 'vay';
  const sin15 = Math.sin((2 * Math.PI * f) / 15);
  const tayTrai: GocTay = vay ? { a: S.vay_tay[0] + 3 * sin15, b: S.vay_tay[1] + 16 * sin15 } : gT;
  const cam = tu_the === 'cam-dien-thoai';
  const nghieng = (NGHIENG[bieu_cam] ?? 0) + (cam ? 3 : 0) + 0.8 * Math.sin(ph + 0.8);
  const chap = 1 + 0.03 * Math.sin(3 * ph); // lửa trong đèn lập loè rất nhẹ
  const toa = den ? 0.55 * Math.min(1.6, DEN_THEO_CAM[bieu_cam].k) : 0;
  const mauToa = den ? DEN_THEO_CAM[bieu_cam].mau : '#FFD9A0';

  const tamDau = den ? DL.tam : BB.tam;
  const coY = -(den ? 84 : 66.4) - nang; // điểm xoay đầu
  const xoayDau = `rotate(${nghieng},0,${coY}) translate(0,${-tamDau - nang - 0.25 * Math.sin(ph - 0.6)})`;
  const tayVe = (
    <g>
      <Tay ve={ve} huong={huong} L={L} s={-1} goc={tayTrai} nang={nang} toa={toa} />
      <Tay ve={ve} huong={huong} L={L} s={1} goc={gP} nang={nang} toa={toa} />
    </g>
  );
  // hạt tua theo đầu đã nghiêng, tua rủ thẳng
  const rad = (nghieng * Math.PI) / 180;
  const tua = den
    ? HAT_TUA.map(([hx, hy], i) => {
      const yDau = -tamDau - nang - 0.25 * Math.sin(ph - 0.6) + hy;
      const dx = hx;
      const dy = yDau - coY;
      return (
        <Tua key={i} ve={ve} gioi={gioi} L={L} x={dx * Math.cos(rad) - dy * Math.sin(rad)} y={coY + dx * Math.sin(rad) + dy * Math.cos(rad)}
          lac={1.5 * Math.sin(ph + i)} />
      );
    })
    : null;

  return (
    <g transform={`translate(${x},${floor}) scale(${pxPerCm})`}>
      <DefsVe ve={ve} mauToa={mauToa} />
      {den ? null : <g transform={`translate(0,${-nang})`}><MuTrum ve={ve} L={L} /></g>}
      <ChanGiay ve={ve} huong={huong} L={L} />
      <QuanVay ve={ve} huong={huong} gioi={gioi} L={L} />
      <g transform={`translate(0,${-S.ao.z0}) scale(1,${1 + kTho}) translate(0,${S.ao.z0})`}>
        <Ao ve={ve} huong={huong} L={L} toa={toa} />
      </g>
      <g transform={`translate(0,${-nang})`}>
        <CoAo ve={ve} huong={huong} L={L} toa={toa} />
        {den ? <Mang ve={ve} d={boGoc([[-3, -76], [3, -76], [3, -85], [-3, -85]], 2.6)} mau={GO} /> : null}
      </g>
      {cam ? <DienThoai ve={ve} nang={nang} sang={sang_dt} tho={tho} /> : null}
      {tayVe}
      <g transform={xoayDau}>
        {den
          ? <DauDenLong ve={ve} gioi={gioi} L={L} bieuCam={bieu_cam} nham={nham} chap={chap} nhinXuong={nhin_xuong} />
          : <DauBanhBao ve={ve} gioi={gioi} L={L} bieuCam={bieu_cam} nham={nham} nhinXuong={nhin_xuong} />}
      </g>
      {tua}
    </g>
  );
};
