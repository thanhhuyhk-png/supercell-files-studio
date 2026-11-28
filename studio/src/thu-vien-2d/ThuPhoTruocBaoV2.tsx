/** Cảnh thử v2: "phố trước bão" + bộ hiệu ứng đợt 1 (sương lớp, vân hạt, chớp ngược sáng, quầng đèn, dây điện lắc,
 *  lá bay, mưa bắn, đèn chập chờn rồi mất điện). Composition "ThuPhoTruocBaoV2" (5 giây). So với v1: ThuPhoTruocBao. */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Bui, Cay, DaiMay, HomThu, Loc, M, Mua, NenPho, NhaThuocDia, TroiBao, VetMay, Xe } from './pho';
import { ChopToi, ChopTroi, chopManh, DayDien, DiemSang, LaBay, MuaBan, nhapNhay, QuangDen, SuongLop, VanHat, VungSangDat } from './hieu-ung';

const Y = 760;
const NHA = [
  { x: 240, kieu: 2, gara: 'trai' as const, s: 0.95, seed: 1 },
  { x: 960, kieu: 0, gara: 'phai' as const, s: 1, seed: 2 },
  { x: 1650, kieu: 1, gara: 'phai' as const, s: 0.95, seed: 3 },
];

const ThuPhoTruocBaoV2: React.FC = () => {
  const t = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = t / durationInFrames;
  const zoom = (k: number) => `translate(960 ${Y}) scale(${1 + 0.045 * p * k}) translate(-960 ${-Y})`;
  const chop = chopManh(t, [58, 126]);
  const lac = Math.sin(t / 7) * 2.4 + Math.sin(t / 3.1) * 0.8;
  const den = NHA.map((n) => nhapNhay(t, 112, 134, n.seed));
  // điểm sáng cửa sổ (tọa độ theo hình học NhaThuocDia: tầng trên y-168, tầng dưới y-62)
  const cua: DiemSang[] = NHA.flatMap((n, i) => [
    ...[-100, 100].map((dx) => ({ x: n.x + dx * n.s, y: Y - 168 * n.s, r: 62, o: den[i] })),
    ...[-100, 100].map((dx) => ({ x: n.x + dx * n.s, y: Y - 62 * n.s, r: 70, o: den[i] })),
  ]);
  const denXe = { x: 1300 + 86 * 1.15, y: Y + 92 - 46 * 1.15, r: 55 };
  return (
    <AbsoluteFill style={{ background: M.troiTren }}>
      <svg viewBox="0 0 1920 1080" width={1920} height={1080}>
        <TroiBao />
        <ChopTroi manh={chop} x={760} y={560} r={1100} />
        {/* lớp xa */}
        <g transform={zoom(0.3)}>
          <VetMay x={420 + t * 0.4} y={300} w={520} />
          <VetMay x={1500 - t * 0.3} y={360} w={420} mau="#25434A" />
          <VetMay x={1100 + t * 0.2} y={250} w={300} o={0.6} />
          <Loc x={700 + t * 0.35} yDinh={170} yChan={705} rDinh={250} rChan={85} t={t} />
          {Array.from({ length: 26 }, (_, i) => <circle key={i} cx={i * 80 + (i % 3) * 18} cy={712} r={34 + (i % 4) * 8} fill="#1F3530" />)}
        </g>
        <SuongLop y0={420} y1={760} mau="#7E968E" do={0.38} />
        <g transform={zoom(0.4)}>
          <DaiMay y={150} buoc={110} mau={M.mayToi} vien={M.may} seed={2} lech={-t * 0.3} />
          <DaiMay y={105} buoc={140} mau="#08151A" vien={M.mayToi} seed={5} lech={t * 0.2} />
        </g>
        {/* lớp giữa */}
        <g transform={zoom(0.8)}>
          <NenPho yCo={Y} loiDi={[240, 960, 1650]} duongXe={[1290]} phanChieu={[140, 340, 860, 1060, 1550, 1750].filter((_, i) => den[Math.floor(i / 2)] > 0.5)} />
          <VungSangDat diem={cua.filter((c) => (c.o ?? 1) > 0.5 && c.y > Y - 100)} y={Y} />
          {NHA.map((n, i) => <NhaThuocDia key={i} x={n.x} y={Y} kieu={n.kieu} gara={n.gara} s={n.s} den={den[i]} />)}
          {[[120, 60], [360, 70], [850, 80], [1070, 80], [1540, 70], [1770, 70]].map(([x, w], i) => <Bui key={i} x={x} y={Y} w={w} seed={i + 3} />)}
          <QuangDen diem={[...cua, denXe]} />
          <DayDien cot={[40, 690, 1890]} y={Y - 250} hCot={360} t={t} gio={12} />
          <HomThu x={1130} y={Y + 104} />
          <Xe x={1300} y={Y + 92} s={1.15} />
        </g>
        <SuongLop y0={300} y1={1080} mau="#5E7A78" do={0.12} />
        {/* lớp gần */}
        <g transform={zoom(1.3)}>
          <Cay x={560} y={Y + 40} s={1.25} seed={4} lac={lac} />
          <Cay x={1450} y={Y + 46} s={1.3} seed={9} lac={lac * 1.2} />
        </g>
        <LaBay t={t} n={36} tamX={700 + t * 0.35} tamY={430} gio={0.9} />
        <Mua t={t} n={120} o={0.4} />
        <MuaBan t={t} yDat={Y + 140} cao={200} n={70} />
        <MuaBan t={t} yDat={Y + 10} cao={90} n={25} o={0.3} />
        <VanHat t={t} />
        <ChopToi manh={chop} />
        <rect width={1920} height={1080} fill="#0E2A30" opacity={0.14} />
        <defs>
          <radialGradient id="tpb2-goc" cx="0.5" cy="0.5" r="0.75">
            <stop offset="0.55" stopColor="#000" stopOpacity={0} />
            <stop offset="1" stopColor="#000" stopOpacity={0.55} />
          </radialGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#tpb2-goc)" />
      </svg>
    </AbsoluteFill>
  );
};

export default ThuPhoTruocBaoV2;
