/** Demo đợt 2 (13 giây, composition "ThuDot2"): bảng màu theo đoạn phim, chuyển nét, nhà hư hại liền mạch, rung máy,
 *  chuyển cảnh gạt mây và iris. Mạch: chiều yên → bão tới → cú đánh → (gạt mây) cứu hộ trong đêm → (iris) bình minh tưởng niệm.
 *  CanhPho là khuôn cảnh phố có tham số — tập mới gọi lại với thông số khác. */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Bui, Cay, DaiMay, HomThu, Loc, Mua, NenPho, NhaThuocDia, TroiBao, VetMay, Xe } from './pho';
import { ChopToi, ChopTroi, chopManh, DayDien, DiemSang, LaBay, MuaBan, nhapNhay, QuangDen, SuongLop, VanHat, VungSangDat } from './hieu-ung';
import { BANG, BangMau, ChuyenCanh, DenCuuHo, keoNet, LayNet, PhuTong, rungMay, tronBang } from './dung-phim';

const Y = 760;
const NHA = [
  { x: 240, kieu: 2, gara: 'trai' as const, s: 0.95 },
  { x: 960, kieu: 0, gara: 'phai' as const, s: 1 },
  { x: 1650, kieu: 1, gara: 'phai' as const, s: 0.95 },
];

export type ThamSoPho = {
  t: number; bang: BangMau; locO?: number; hu?: number[]; den?: number[]; chop?: number;
  moXa?: number; moGiua?: number; moGan?: number; rung?: number; cuuHo?: boolean; laBay?: number; zoom?: number;
};

export const CanhPho: React.FC<ThamSoPho> = ({
  t, bang, locO = 1, hu = [0, 0, 0], den = [1, 1, 1], chop = 0, moXa = 0, moGiua = 0, moGan = 0, rung = 0, cuuHo = false, laBay = 1, zoom = 0,
}) => {
  const z = (k: number) => `translate(960 ${Y}) scale(${1 + zoom * k}) translate(-960 ${-Y})`;
  const [rx, ry] = rungMay(t, rung);
  const lac = (Math.sin(t / 7) * 2.4 + Math.sin(t / 3.1) * 0.8) * (0.3 + bang.mua);
  const denT = den.map((d) => d * bang.den);
  const cua: DiemSang[] = NHA.flatMap((n, i) => hu[i] > 0.2 ? [] : [
    ...[-100, 100].map((dx) => ({ x: n.x + dx * n.s, y: Y - 168 * n.s, r: 62, o: denT[i] })),
    ...[-100, 100].map((dx) => ({ x: n.x + dx * n.s, y: Y - 62 * n.s, r: 70, o: denT[i] })),
  ]);
  return (
    <g transform={`translate(${rx} ${ry})`}>
      <TroiBao mau={bang.troi} />
      <ChopTroi manh={chop} x={760} y={560} r={1100} />
      <LayNet mo={moXa}>
        <g transform={z(0.3)}>
          <VetMay x={420 + t * 0.4} y={300} w={520} mau={bang.may} />
          <VetMay x={1500 - t * 0.3} y={360} w={420} mau={bang.may} />
          {locO > 0 && <Loc x={700 + t * 0.35} yDinh={170} yChan={705} rDinh={250} rChan={85} t={t} o={locO} />}
          {Array.from({ length: 26 }, (_, i) => <circle key={i} cx={i * 80 + (i % 3) * 18} cy={712} r={34 + (i % 4) * 8} fill="#1F3530" />)}
        </g>
      </LayNet>
      <SuongLop y0={420} y1={760} mau={bang.troi.sang} do={0.34} />
      <g transform={z(0.4)}>
        <DaiMay y={150 - (1 - bang.mua) * 90} buoc={110} mau={bang.mayToi} vien={bang.may} seed={2} lech={-t * 0.3} />
      </g>
      <LayNet mo={moGiua}>
        <g transform={z(0.8)}>
          <NenPho yCo={Y} loiDi={[240, 960, 1650]} duongXe={[1290]} phanChieu={bang.mua > 0.5 ? [140, 340, 860, 1060, 1550, 1750].filter((_, i) => denT[Math.floor(i / 2)] > 0.5) : []} />
          <VungSangDat diem={cua.filter((c) => (c.o ?? 1) > 0.5 && c.y > Y - 100)} y={Y} />
          {NHA.map((n, i) => <NhaThuocDia key={i} x={n.x} y={Y} kieu={n.kieu} gara={n.gara} s={n.s} den={denT[i]} hu={hu[i]} />)}
          {[[120, 60], [360, 70], [850, 80], [1070, 80], [1540, 70], [1770, 70]].map(([x, w], i) => <Bui key={i} x={x} y={Y} w={w} seed={i + 3} />)}
          <QuangDen diem={cua} />
          <DayDien cot={[40, 690, 1890]} y={Y - 250} hCot={360} t={t} gio={4 + 10 * bang.mua} />
          <HomThu x={1130} y={Y + 104} />
          <Xe x={1300} y={Y + 92} s={1.15} den={bang.den > 0.5} />
          {cuuHo && <DenCuuHo t={t} diem={[{ x: 560, y: Y + 150 }, { x: 1480, y: Y + 160 }]} />}
        </g>
      </LayNet>
      <SuongLop y0={300} y1={1080} mau={bang.troi.chan} do={0.1} />
      <LayNet mo={moGan}>
        <g transform={z(1.3)}>
          <Cay x={560} y={Y + 40} s={1.25} seed={4} lac={lac} />
          <Cay x={1450} y={Y + 46} s={1.3} seed={9} lac={lac * 1.2} />
        </g>
      </LayNet>
      {laBay > 0 && bang.mua > 0.5 && <LaBay t={t} n={Math.round(36 * laBay)} tamX={700 + t * 0.35} tamY={430} gio={0.9} />}
      {bang.mua > 0.05 && <Mua t={t} n={Math.round(120 * bang.mua)} o={0.4} />}
      {bang.mua > 0.5 && <MuaBan t={t} yDat={Y + 140} cao={200} n={70} />}
      <PhuTong bang={bang} />
      <VanHat t={t} />
      <ChopToi manh={chop} />
    </g>
  );
};

const ThuDot2: React.FC = () => {
  const t = useCurrentFrame();
  // ---- bảng màu theo mạch
  const bang = t < 90 ? BANG.chieu_yen
    : t < 150 ? tronBang(BANG.chieu_yen, BANG.bao_toi, (t - 90) / 50)
      : tronBang(BANG.bao_toi, BANG.cu_danh, (t - 150) / 25);
  const huGiua = keoNet(t, [[165, 0], [200, 1], [235, 2]]);
  const huBen = keoNet(t, [[175, 0], [228, 1]]);
  const denPho = [1, 2, 3].map((s) => nhapNhay(t, 140, 158, s));
  const pho = (
    <CanhPho t={t} bang={bang} locO={keoNet(t, [[85, 0], [140, 1]])} hu={[huBen, huGiua, huBen]} den={denPho}
      chop={chopManh(t, [128, 172, 206])} rung={t > 160 && t < 240 ? 7 : 0} zoom={keoNet(t, [[0, 0], [240, 0.08]])}
      // chuyển nét: đầu cảnh nét ở cây tiền cảnh (nhà mờ) → kéo nét về dãy nhà (cây mờ)
      moGiua={keoNet(t, [[0, 5], [30, 5], [70, 0]])} moGan={keoNet(t, [[0, 0], [30, 0], [70, 7], [140, 7], [170, 0]])}
      moXa={keoNet(t, [[0, 6], [70, 2]])} />
  );
  const demCuuHo = (
    <CanhPho t={t} bang={BANG.cuu_ho} locO={0} hu={[1, 2, 1]} den={[0, 0, 0]} cuuHo laBay={0} />
  );
  const binhMinh = (
    <CanhPho t={t} bang={BANG.tuong_niem} locO={0} hu={[1, 2, 1]} den={[0, 0, 0]} laBay={0} moGan={3} />
  );
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <svg viewBox="0 0 1920 1080" width={1920} height={1080}>
        {t < 270
          ? <ChuyenCanh p={(t - 240) / 30} kieu="gat_may" A={pho} B={demCuuHo} />
          : <ChuyenCanh p={(t - 320) / 30} kieu="iris" A={demCuuHo} B={binhMinh} cx={960} cy={600} />}
        <defs>
          <radialGradient id="d2-goc" cx="0.5" cy="0.5" r="0.75">
            <stop offset="0.55" stopColor="#000" stopOpacity={0} />
            <stop offset="1" stopColor="#000" stopOpacity={0.5} />
          </radialGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#d2-goc)" />
      </svg>
    </AbsoluteFill>
  );
};

export default ThuDot2;
