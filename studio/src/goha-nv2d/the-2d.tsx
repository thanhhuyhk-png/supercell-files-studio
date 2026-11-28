import React from 'react';
import { useCurrentFrame, useVideoConfig, type CalculateMetadataFunction } from 'remotion';
import { NhanVat2D } from './nhan-vat';
import { TEN_BIEU_CAM, type BieuCam, type Gioi, type Huong, type HuongDen, type MauPhe, type TuThe } from './mau';

// Thẻ nhân vật 2D cho cảnh lai 3D: theo đúng quy ước của tools/blender/canh-thu-lai-3d.py (khung 1920 × 1080 nền
// trong suốt, 5 px mỗi cm, chân ở x 960, y 1040; dải PNG element-000.png…). Một nhịp lặp = so_khung khung.
//   npx remotion render src/index.ts TheNv2D <ra>/ --sequence --image-format png --concurrency 2 \
//     --props '{"huong":"den-long","gioi":"nam","tu_the":"vay"}'
// Tờ xem (4 nhân vật + 6 biểu cảm mỗi hướng):
//   npx remotion still src/index.ts XemNv2D <ra>.png

export type TheNv2DProps = {
  huong: Huong;
  gioi: Gioi;
  bieu_cam?: BieuCam;
  tu_the?: TuThe;
  mau_phe?: MauPhe;
  huong_den?: HuongDen;
  /** độ dài vòng lặp, mặc định 30 khung (1 s ở 30 fps) */
  so_khung?: number;
};

export const tinhKhungThe: CalculateMetadataFunction<TheNv2DProps> = ({ props }) => ({
  durationInFrames: Math.max(15, Math.round(props.so_khung ?? 30)),
});

export const TheNv2D: React.FC<TheNv2DProps> = ({ so_khung: _bo, ...p }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <NhanVat2D {...p} t={f} nhip={durationInFrames} x={960} floor={1040} pxPerCm={5} />
    </svg>
  );
};

// ------------------------------------------------------------------ tờ xem
const FONT = 'Be Vietnam Pro, sans-serif';
export const XEM_W = 1920;
export const XEM_H = 2200;
const BC6: BieuCam[] = ['vui', 'buon', 'so', 'ngac-nhien', 'gian', 'nguong'];
const TU_THE_CUA: Record<BieuCam, TuThe> = {
  vui: 'vui', buon: 'buon', so: 'so', 'ngac-nhien': 'dung', gian: 'gian', nguong: 'nguong', 'binh-thuong': 'dung', noi: 'dung',
};

const Chu: React.FC<{ x: number; y: number; co: number; dam?: number; op?: number; neo?: 'start' | 'middle' | 'end'; children: string }> = ({
  x, y, co, dam = 700, op = 1, neo = 'start', children,
}) => (
  <text x={x} y={y} fontFamily={FONT} fontWeight={dam} fontSize={co} fill="#F1E4D6" opacity={op} textAnchor={neo}>{children}</text>
);

const O: React.FC<{ x: number; y: number; huong: Huong; gioi: Gioi; bc: BieuCam; t: number; i: number }> = ({ x, y, huong, gioi, bc, t, i }) => {
  const W = 296;
  // cận nửa người: khung từ hông tới đỉnh đầu
  const k = huong === 'den-long' ? 2.5 : 2.75;
  const day = huong === 'den-long' ? 40 : 26;
  const id = `o-${huong}-${gioi}-${i}`;
  return (
    <g transform={`translate(${x},${y})`}>
      <defs>
        <clipPath id={id}><rect width={W} height={W} rx={10} /></clipPath>
      </defs>
      <rect width={W} height={W} rx={10} fill="url(#nenO)" />
      <g clipPath={`url(#${id})`}>
        <NhanVat2D huong={huong} gioi={gioi} bieu_cam={bc} tu_the={TU_THE_CUA[bc]} t={t} x={W / 2} floor={W + day * k} pxPerCm={k} />
      </g>
      <rect y={W - 40} width={W} height={40} fill="#0E0A10" opacity={0.72} clipPath={`url(#${id})`} />
      <Chu x={12} y={W - 12} co={22}>{TEN_BIEU_CAM[bc]}</Chu>
    </g>
  );
};

export const XemNv2D: React.FC = () => {
  const t = useCurrentFrame();
  const san = 760;
  const k = 3.6;
  const dan: { huong: Huong; gioi: Gioi; tu_the: TuThe; x: number; ten: string }[] = [
    { huong: 'den-long', gioi: 'nam', tu_the: 'vay', x: 270, ten: 'Đèn Lồng · nam (xanh)' },
    { huong: 'den-long', gioi: 'nu', tu_the: 'dung', x: 730, ten: 'Đèn Lồng · nữ (hồng)' },
    { huong: 'banh-bao', gioi: 'nam', tu_the: 'dung', x: 1190, ten: 'Bánh Bao · nam (xanh)' },
    { huong: 'banh-bao', gioi: 'nu', tu_the: 'vay', x: 1650, ten: 'Bánh Bao · nữ (hồng)' },
  ];
  const hang: { huong: Huong; gioi: Gioi; ten: string }[] = [
    { huong: 'den-long', gioi: 'nam', ten: 'Đèn Lồng nam: đèn đổi sáng và màu theo cảm xúc' },
    { huong: 'den-long', gioi: 'nu', ten: 'Đèn Lồng nữ' },
    { huong: 'banh-bao', gioi: 'nam', ten: 'Bánh Bao nam' },
    { huong: 'banh-bao', gioi: 'nu', ten: 'Bánh Bao nữ' },
  ];
  return (
    <svg width={XEM_W} height={XEM_H} viewBox={`0 0 ${XEM_W} ${XEM_H}`}>
      <defs>
        <linearGradient id="nenXem" x1={0} y1={0} x2={0} y2={1}>
          <stop offset={0} stopColor="#1A1320" />
          <stop offset={1} stopColor="#0F0B12" />
        </linearGradient>
        <radialGradient id="nenO" cx={0.5} cy={0.45} r={0.75}>
          <stop offset={0} stopColor="#2C2033" />
          <stop offset={1} stopColor="#140F17" />
        </radialGradient>
        <radialGradient id="vungSang" cx={0.5} cy={0.5} r={0.5}>
          <stop offset={0} stopColor="#3A2A3E" stopOpacity={0.9} />
          <stop offset={1} stopColor="#3A2A3E" stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect width={XEM_W} height={XEM_H} fill="url(#nenXem)" />
      <Chu x={40} y={64} co={40} dam={800}>Goha · nhân vật 2D vẽ vector (thẻ dán vào phòng 3D)</Chu>
      <Chu x={40} y={104} co={24} dam={600} op={0.7}>Cùng thiết kế phần A vòng 8 · chất vẽ: mảng phẳng, dải bóng mềm, viền sáng ấm phía đèn, nét may mảnh</Chu>
      {dan.map((d) => (
        <g key={d.ten}>
          <ellipse cx={d.x} cy={san - 250} rx={230} ry={330} fill="url(#vungSang)" />
          <ellipse cx={d.x} cy={san + 2} rx={70} ry={9} fill="#000" opacity={0.45} />
          <NhanVat2D huong={d.huong} gioi={d.gioi} tu_the={d.tu_the} t={t} x={d.x} floor={san} pxPerCm={k} />
          <Chu x={d.x} y={san + 52} co={26} neo="middle">{d.ten}</Chu>
        </g>
      ))}
      <Chu x={40} y={san + 120} co={26} dam={800}>6 biểu cảm mỗi hướng (đổi qua một cái chớp mắt; tay theo cảm xúc)</Chu>
      {hang.map((h, r) => {
        const y = san + 150 + r * 322;
        return (
          <g key={h.ten}>
            {BC6.map((bc, i) => <O key={bc} x={40 + i * 310} y={y} huong={h.huong} gioi={h.gioi} bc={bc} t={t} i={i} />)}
            <Chu x={52} y={y + 30} co={20} dam={600} op={0.85}>{h.ten}</Chu>
          </g>
        );
      })}
    </svg>
  );
};
