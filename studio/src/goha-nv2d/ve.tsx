import React from 'react';
import { BONG, VIEN_SANG } from './mau';

// Chất vẽ học từ nhân vật 2D của awaken (khung s001, s221, s222, s225): mảng màu phẳng, một dải bóng mềm ngả tím vẽ sẵn ở
// phía khuất đèn, viền sáng ấm mảnh ở mép phía có đèn, ánh nguồn sáng vẽ thẳng lên áo. Không có nét viền đen.
// Mọi lớp phủ là chính hình đó tô lại bằng gradient theo hộp bao (objectBoundingBox), nên dùng lại được cho mọi bộ phận.

export type Ve = {
  uid: string;
  /** phía đèn chính trên màn hình: 1 = phải, -1 = trái */
  Ls: 1 | -1;
};

export const DefsVe: React.FC<{ ve: Ve; mauToa: string }> = ({ ve, mauToa }) => {
  const u = ve.uid;
  const dai = (id: string, ngoc: boolean) => {
    // ngoc = bóng ở bên phải hộp; phía sáng có ánh ấm rất nhẹ
    const s = (o: number) => (ngoc ? 1 - o : o);
    const stops: [number, string, number][] = [
      [0, BONG, 0.46], [0.2, BONG, 0.36], [0.4, BONG, 0], [0.72, VIEN_SANG, 0], [1, VIEN_SANG, 0.12],
    ];
    const ds = stops.map(([o, c, a]) => [s(o), c, a] as [number, string, number]).sort((a, b) => a[0] - b[0]);
    return (
      <linearGradient id={id} x1={0} y1={0} x2={1} y2={0}>
        {ds.map(([o, c, a], i) => <stop key={i} offset={o} stopColor={c} stopOpacity={a} />)}
      </linearGradient>
    );
  };
  const mask = (id: string, phai: boolean) => (
    <React.Fragment key={id}>
      <linearGradient id={`${id}-g`} x1={phai ? 0 : 1} y1={0} x2={phai ? 1 : 0} y2={0}>
        <stop offset={0} stopColor="#000" />
        <stop offset={0.62} stopColor="#000" />
        <stop offset={0.88} stopColor="#FFF" />
        <stop offset={1} stopColor="#FFF" />
      </linearGradient>
      <mask id={id} maskContentUnits="objectBoundingBox" x="-0.2" y="-0.2" width="1.4" height="1.4">
        <rect x={0} y={0} width={1} height={1} fill={`url(#${id}-g)`} />
      </mask>
    </React.Fragment>
  );
  return (
    <defs>
      {dai(`${u}-bL`, false)}
      {dai(`${u}-bR`, true)}
      <linearGradient id={`${u}-bD`} x1={0} y1={0} x2={0} y2={1}>
        <stop offset={0.45} stopColor={BONG} stopOpacity={0} />
        <stop offset={1} stopColor={BONG} stopOpacity={0.24} />
      </linearGradient>
      <linearGradient id={`${u}-gT`} x1={0} y1={0} x2={0} y2={1}>
        <stop offset={0} stopColor={mauToa} stopOpacity={0.75} />
        <stop offset={0.22} stopColor={mauToa} stopOpacity={0.32} />
        <stop offset={0.5} stopColor={mauToa} stopOpacity={0} />
      </linearGradient>
      {mask(`${u}-mL`, false)}
      {mask(`${u}-mR`, true)}
    </defs>
  );
};

export type MangProps = {
  ve: Ve;
  d: string;
  mau: string;
  /** hình nằm trong khung đã xoay quá 90°: trục x cục bộ ngược chiều màn hình */
  lat?: boolean;
  vien?: boolean;
  /** độ mạnh ánh đèn lồng hắt từ trên xuống (0 = không) */
  toa?: number;
  /** tối dần về đáy */
  day?: boolean;
  /** độ đậm dải bóng (1 = chuẩn) */
  bong?: number;
};

/** Một mảng màu phẳng kèm dải bóng mềm, ánh hắt và viền sáng ấm phía có đèn. */
export const Mang: React.FC<MangProps> = ({ ve, d, mau, lat = false, vien = true, toa = 0, day = false, bong = 1 }) => {
  const benBong = (ve.Ls > 0) !== lat ? 'L' : 'R';
  const benVien = benBong === 'L' ? 'R' : 'L';
  return (
    <g>
      <path d={d} fill={mau} />
      <path d={d} fill={`url(#${ve.uid}-b${benBong})`} opacity={bong} />
      {day ? <path d={d} fill={`url(#${ve.uid}-bD)`} /> : null}
      {toa > 0 ? <path d={d} fill={`url(#${ve.uid}-gT)`} opacity={Math.min(1, toa)} /> : null}
      {vien ? <path d={d} fill="none" stroke={VIEN_SANG} strokeWidth={0.45} opacity={0.9} mask={`url(#${ve.uid}-m${benVien})`} /> : null}
    </g>
  );
};

/** Nét mảnh (đường may, gân bo, nan): tối hơn nền 15–25 %. */
export const Net: React.FC<{ d: string; mau: string; w?: number; op?: number; dash?: string }> = ({ d, mau, w = 0.22, op = 1, dash }) => (
  <path d={d} fill="none" stroke={mau} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" opacity={op} strokeDasharray={dash} />
);
