/** Cảnh thử kiểu minh họa 2D chi tiết: phố Mỹ trước bão, lốc sau dãy nhà (5 giây). Composition "ThuPhoTruocBao". */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Bui, Cay, DaiMay, HomThu, Loc, M, Mua, NenPho, NhaThuocDia, TroiBao, VetMay, Xe } from './pho';

const Y = 760; // mặt đất (chân nhà)

const ThuPhoTruocBao: React.FC = () => {
  const t = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = t / durationInFrames;
  const zoom = (k: number) => `translate(960 ${Y}) scale(${1 + 0.045 * p * k}) translate(-960 ${-Y})`; // đẩy máy, lớp gần đổi nhiều hơn
  const chop = t > 92 && t < 98 ? (t < 95 ? 0.22 : 0.1) : 0;
  const lac = Math.sin(t / 7) * 2.2;
  return (
    <AbsoluteFill style={{ background: M.troiTren }}>
      <svg viewBox="0 0 1920 1080" width={1920} height={1080}>
        <TroiBao />
        {/* lớp xa: vệt mây trôi chậm, lốc, hàng cây chân trời */}
        <g transform={zoom(0.3)}>
          <VetMay x={420 + t * 0.4} y={300} w={520} />
          <VetMay x={1500 - t * 0.3} y={360} w={420} mau="#25434A" />
          <VetMay x={1100 + t * 0.2} y={250} w={300} o={0.6} />
          <Loc x={700 + t * 0.35} yDinh={170} yChan={705} rDinh={250} rChan={85} t={t} />
          {Array.from({ length: 26 }, (_, i) => (
            <circle key={i} cx={i * 80 + (i % 3) * 18} cy={712} r={34 + (i % 4) * 8} fill="#1F3530" />
          ))}
        </g>
        {/* dải mây chân mây phủ trên lốc */}
        <g transform={zoom(0.4)}>
          <DaiMay y={150} buoc={110} mau={M.mayToi} vien={M.may} seed={2} lech={-t * 0.3} />
          <DaiMay y={105} buoc={140} mau="#08151A" vien={M.mayToi} seed={5} lech={t * 0.2} />
        </g>
        {/* lớp giữa: nền phố, nhà */}
        <g transform={zoom(0.8)}>
          <NenPho yCo={Y} loiDi={[240, 960, 1650]} duongXe={[1290]} phanChieu={[140, 340, 860, 1060, 1550, 1750]} />
          <NhaThuocDia x={240} y={Y} kieu={2} gara="trai" s={0.95} />
          <NhaThuocDia x={960} y={Y} kieu={0} gara="phai" />
          <NhaThuocDia x={1650} y={Y} kieu={1} gara="phai" s={0.95} />
          {[[120, 60], [360, 70], [850, 80], [1070, 80], [1540, 70], [1770, 70]].map(([x, w], i) => (
            <Bui key={i} x={x} y={Y} w={w} seed={i + 3} />
          ))}
          <HomThu x={1130} y={Y + 104} />
          <Xe x={1300} y={Y + 92} s={1.15} />
        </g>
        {/* lớp gần: cây tiền cảnh che một phần nhà */}
        <g transform={zoom(1.3)}>
          <Cay x={560} y={Y + 40} s={1.25} seed={4} lac={lac} />
          <Cay x={1450} y={Y + 46} s={1.3} seed={9} lac={lac * 1.2} />
        </g>
        <Mua t={t} />
        {/* phủ tông bão + tối góc + chớp */}
        <rect width={1920} height={1080} fill="#0E2A30" opacity={0.16} />
        <defs>
          <radialGradient id="tpb-goc" cx="0.5" cy="0.5" r="0.75">
            <stop offset="0.55" stopColor="#000" stopOpacity={0} />
            <stop offset="1" stopColor="#000" stopOpacity={0.55} />
          </radialGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#tpb-goc)" />
        {chop > 0 && <rect width={1920} height={1080} fill="#DDE8F0" opacity={chop} />}
      </svg>
    </AbsoluteFill>
  );
};

export default ThuPhoTruocBao;
