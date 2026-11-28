import React from 'react';
import {
  Hero, LOOKS, Look, Pose, basePose, joints, toWorld, walkPose, camT, ngoiTai, stand, Foreground,
  GianGiua, MamCo, CHO_NGOI, GG_NEO, CuaBep, CB_NEO, San, SAN_ROOM, SAN_NEO, NhaQueTruoc, ChauHung, MaiTonGiot,
} from '../engine';
import { KhungKiem, KiemComp } from './khung';

// Ảnh kiểm của nha-que: gian giữa ngày giỗ, bậc cửa bếp, sân chiều / đêm / cảnh chốt, cận chậu hứng, sân bà Sáu.
//   npx remotion still src/index.ts KiemNhaQueGianGiua out/kiem/nha-que-gian-giua.png

/** Chai cầm tay đơn giản cho ảnh kiểm (shot thật dùng đạo cụ của vat-dung). (x, y) đáy chai, góc a độ. */
const ChaiTay: React.FC<{ x: number; y: number; s: number; a?: number }> = ({ x, y, s, a = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${a}) scale(${s})`}>
    <path d="M -10 0 L -10 -29 Q -10 -37 -4 -40 L -4 -46 L 4 -46 L 4 -40 Q 10 -37 10 -29 L 10 0 Z" fill="#D8B060" stroke="#2A1A10" strokeWidth={2} />
    <path d="M -10 -25 L 10 -25 L 10 0 L -10 0 Z" fill="#B07A2A" />
    <rect x={-5.5} y={-53} width={11} height={8} rx={1.5} fill="#A83A2C" />
    <path d="M -6 -33 L -6 -4" stroke="#FFF0C8" strokeWidth={2.4} opacity={0.7} />
  </g>
);

const P0 = (o: Partial<Pose>): Pose => ({ ...basePose, ...o });
const KHACH: Look[] = [LOOKS.chu, LOOKS.co, LOOKS.ong, LOOKS.mom, LOOKS.chu, LOOKS.co, LOOKS.ong, LOOKS.co, LOOKS.chu, LOOKS.mom, LOOKS.ong, LOOKS.co, LOOKS.chu, LOOKS.co, LOOKS.ong];

/** Mẹ đứng giơ chai dưới bóng đèn (giơ armL vì yaw < 0) và chai trong tay. */
const MeGioChai: React.FC = () => {
  const m = GG_NEO.meDung;
  const pose = P0({ x: m.x, y: m.y, scale: m.scale, yaw: -0.35, look: -0.4, expr: 'happy', armL: { a: 158, b: 12 }, armR: { a: 18, b: -20 }, headTilt: -4 });
  const h = toWorld(pose, joints(pose).armL.end);
  return (
    <g>
      <Hero look={LOOKS.me} pose={pose} rimId="rimL" shadow={0.8} />
      <ChaiTay x={h.x + 2} y={h.y + 6} s={m.scale * 1.05} a={-8} />
    </g>
  );
};

/** Gian giữa đầy người: mẹ đứng xa → layer sau → mâm → layer trước; bà Sáu + cháu trên phản. */
const GianDayNguoi: React.FC<{ t: number; id: string; veil?: number }> = ({ t, id, veil }) => {
  const sau = CHO_NGOI.filter((c) => c.layer === 'sau');
  const truoc = CHO_NGOI.filter((c) => c.layer === 'truoc');
  const ve = (c: (typeof CHO_NGOI)[number], i: number) => (
    <Hero
      key={`${c.u}-${c.w}`}
      look={c.ten === 'ban' ? LOOKS.ban : KHACH[i % KHACH.length]}
      pose={ngoiTai(c.y, c.x, c.scale, 'xepBang', { facing: c.facing, yaw: c.yaw, expr: c.ten === 'ban' ? 'worried' : i % 3 ? 'happy' : 'neutral', look: c.u < 0.6 ? 0.6 : -0.6 })}
      rimId={c.u < 0.6 ? 'rimR' : 'rimL'}
      shadow={0}
    />
  );
  const bs = GG_NEO.baSau;
  const ch = GG_NEO.chau;
  return (
    <g>
      <GianGiua t={t} id={id} mam={false} veil={veil} />
      <MeGioChai />
      {sau.map((c, i) => ve(c, i))}
      <MamCo />
      {truoc.map((c, i) => ve(c, i + 7))}
      <Hero look={LOOKS.baSau} pose={ngoiTai(bs.y, bs.x, bs.scale, 'xepBang', { facing: bs.facing, yaw: bs.yaw, expr: 'smug' })} rimId="rimR" shadow={0} />
      <Hero look={LOOKS.chau} pose={ngoiTai(ch.y, ch.x, ch.scale, 'xepBang', { facing: ch.facing, yaw: ch.yaw, expr: 'happy' })} rimId="rimL" shadow={0} />
    </g>
  );
};

const GianRong: React.FC = () => (
  <KhungKiem>
    <g transform={camT(960, 600, 1.0)}>
      <GianDayNguoi t={120} id="kgg1" veil={0.32} />
    </g>
    <Foreground blur={10}>
      <NhaQueTruoc kind="gian" />
    </Foreground>
  </KhungKiem>
);

const GianMeGioChai: React.FC = () => (
  <KhungKiem>
    <g transform={camT(1050, 430, 2.0)}>
      <GianDayNguoi t={140} id="kgg2" />
    </g>
  </KhungKiem>
);

const GianBan: React.FC = () => (
  <KhungKiem>
    <g transform={camT(1400, 700, 1.9)}>
      <GianDayNguoi t={160} id="kgg3" />
    </g>
  </KhungKiem>
);

const GianBaSau: React.FC = () => (
  <KhungKiem>
    <g transform={camT(310, 830, 2.8)}>
      <GianDayNguoi t={180} id="kgg4" />
    </g>
  </KhungKiem>
);

/** Mẹ ngồi bậc cửa bếp, điện thoại trong tay (áp tai khi `tai`). */
const MeNgoiBep: React.FC<{ tai?: boolean }> = ({ tai = false }) => {
  const n = CB_NEO.meNgoi;
  const pose = ngoiTai(n.y, n.x, n.scale, 'them', {
    facing: 1,
    yaw: 0.6,
    expr: tai ? 'worried' : 'neutral',
    look: 0.5,
    headTilt: tai ? 8 : 12,
    armR: tai ? { a: 20, b: -40 } : { a: 40, b: -100 },
    armL: tai ? { a: 120, b: 84 } : { a: 20, b: -40 },
  });
  const h = toWorld(pose, tai ? joints(pose).armL.end : joints(pose).armR.end);
  return (
    <g>
      <Hero look={LOOKS.me} pose={pose} rimId="rimR" shadow={0} />
      <rect x={h.x - 7 * n.scale} y={h.y - 16 * n.scale} width={14 * n.scale} height={26 * n.scale} rx={3} fill="#1A1C24" stroke="#000" strokeWidth={1.5} transform={`rotate(${tai ? -20 : 20} ${h.x} ${h.y})`} />
      {!tai ? <rect x={h.x - 5 * n.scale} y={h.y - 13 * n.scale} width={10 * n.scale} height={18 * n.scale} rx={2} fill="#8AB4E8" opacity={0.85} transform={`rotate(20 ${h.x} ${h.y})`} /> : null}
    </g>
  );
};

const BepRong: React.FC = () => (
  <KhungKiem>
    <g transform={camT(960, 520, 1.05)}>
      <CuaBep t={90} id="kcb1" />
      <MeNgoiBep />
    </g>
    <Foreground blur={10}>
      <NhaQueTruoc kind="bep" t={90} />
    </Foreground>
  </KhungKiem>
);

const BepTrung: React.FC = () => (
  <KhungKiem>
    <g transform={camT(1075, 470, 1.8)}>
      <CuaBep t={110} id="kcb2" />
      <MeNgoiBep />
    </g>
  </KhungKiem>
);

const BepCanTai: React.FC = () => (
  <KhungKiem>
    <g transform={camT(1070, 395, 3.6)}>
      <CuaBep t={130} id="kcb3" />
      <MeNgoiBep tai />
    </g>
  </KhungKiem>
);

/** Một điểm trên đường mẹ đi từ cổng: f 0..1 nội suy các điểm SAN_NEO.duongMe. */
const diSan = (f: number) => {
  const d = SAN_NEO.duongMe;
  const k = Math.min(d.length - 2, Math.floor(f * (d.length - 1)));
  const g = f * (d.length - 1) - k;
  return { u: d[k].u + (d[k + 1].u - d[k].u) * g, w: d[k].w + (d[k + 1].w - d[k].w) * g };
};

const SanChieu: React.FC = () => {
  const p = diSan(0.55);
  const s = stand(SAN_ROOM, p.u, p.w);
  const me = walkPose(s.x, 3.2, s.y + 140 * s.scale, s.scale, { expr: 'happy', look: -0.4 }, -1);
  const don = [
    { u: 0.42, w: 0.24, look: LOOKS.chu, ph: 1.1 },
    { u: 0.33, w: 0.2, look: LOOKS.co, ph: 2.6 },
  ];
  return (
    <KhungKiem>
      <g transform={camT(960, 540, 1.0)}>
        <San t={60} id="ksc" time="chieu" chai={0} />
        {don.map((d, i) => {
          const q = stand(SAN_ROOM, d.u, d.w);
          return <Hero key={i} look={d.look} pose={walkPose(q.x, d.ph, q.y + 140 * q.scale, q.scale, { expr: 'happy', look: 0.6 }, 1)} rimId="rimR" shadow={0.8} />;
        })}
        <Hero look={LOOKS.me} pose={me} rimId="rimR" shadow={0.8} />
        <g>
          <rect x={me.x - 70 * s.scale} y={me.y - 120 * s.scale} width={96 * s.scale} height={70 * s.scale} fill="#B89A6A" stroke="#4A3420" strokeWidth={3} />
          <path d={`M ${me.x - 70 * s.scale} ${me.y - 100 * s.scale} L ${me.x + 26 * s.scale} ${me.y - 100 * s.scale}`} stroke="#8A6A3A" strokeWidth={3} />
          {[0, 1, 2, 3].map((i) => (
            <rect key={i} x={me.x - 62 * s.scale + i * 22 * s.scale} y={me.y - 136 * s.scale} width={12 * s.scale} height={18 * s.scale} fill="#C8A35A" />
          ))}
        </g>
      </g>
      <Foreground blur={10}>
        <NhaQueTruoc kind="san" t={60} />
      </Foreground>
    </KhungKiem>
  );
};

const SanDem: React.FC = () => {
  const nguoi = [
    { u: 0.62, w: 0.3, look: LOOKS.chu, f: -1 as const },
    { u: 0.72, w: 0.4, look: LOOKS.co, f: -1 as const },
    { u: 0.12, w: 0.48, look: LOOKS.ong, f: 1 as const },
  ];
  return (
    <KhungKiem>
      <g transform={camT(900, 470, 1.15)}>
        <San t={80} id="ksd" time="dem" chai={24} />
        {nguoi.map((n, i) => {
          const q = stand(SAN_ROOM, n.u, n.w);
          const pose = P0({ x: q.x, y: q.y, scale: q.scale, yaw: 0.55 * n.f, facing: n.f, expr: 'worried', look: 0.5 * n.f, armL: n.f < 0 ? { a: 60, b: -30 } : { a: 10, b: -10 }, armR: n.f > 0 ? { a: 60, b: -30 } : { a: 10, b: -10 } });
          const h = toWorld(pose, n.f < 0 ? joints(pose).armL.end : joints(pose).armR.end);
          return (
            <g key={i}>
              <Hero look={n.look} pose={pose} rimId={n.f < 0 ? 'rimL' : 'rimR'} shadow={0.8} />
              <ChaiTay x={h.x} y={h.y + 10 * q.scale} s={q.scale} />
            </g>
          );
        })}
      </g>
    </KhungKiem>
  );
};

const MeChapTay: React.FC = () => {
  const m = SAN_NEO.meDung;
  return <Hero look={LOOKS.me} pose={P0({ x: m.x, y: m.y, scale: m.scale, yaw: -0.25, look: -0.5, headTilt: 10, expr: 'neutral', armL: { a: -10, b: -70 }, armR: { a: -10, b: -70 } })} rimId="rimL" shadow={0.8} />;
};

const SanChot: React.FC = () => (
  <KhungKiem>
    <g transform={camT(840, 520, 1.75)}>
      <San t={117} id="kch" time="dem" chai={36} />
      <MeChapTay />
    </g>
  </KhungKiem>
);

const SanDemRong: React.FC = () => (
  <KhungKiem>
    <g transform={camT(960, 540, 1.0)}>
      <San t={100} id="kcr" time="dem" chai={36} />
      <MeChapTay />
    </g>
  </KhungKiem>
);

const CanChau: React.FC = () => {
  // cận chỗ dột: nền là sân đêm phóng to và làm mờ, mép tôn trên cùng, giọt rơi đúng vào chậu ở giữa khung
  const t = 55;
  return (
    <KhungKiem bg="#0C0A10">
      <g filter="url(#blur16)">
        <g transform={camT(SAN_NEO.chau.x, SAN_NEO.chau.y - 220, 2.6)}>
          <San t={t} id="kchb" time="dem" chai={36} />
        </g>
      </g>
      <rect width={1920} height={1080} fill="#06040A" opacity={0.35} />
      <MaiTonGiot t={t} x={960} y={170} w={2300} s={1.5} cao={640} giotX={[1000]} dem />
      <ChauHung t={t} x={1000} y={980} size={3.4} cao={0} />
    </KhungKiem>
  );
};

const SanBaSau: React.FC = () => {
  const g = SAN_NEO.baSauGhe;
  const c = SAN_NEO.chauDung;
  const chau = P0({ x: c.x, y: c.y, scale: c.scale, yaw: -0.5, facing: -1, expr: 'smug', look: -0.6, armL: { a: 50, b: -70 }, armR: { a: 30, b: -80 } });
  const h = toWorld(chau, joints(chau).armL.end);
  return (
    <KhungKiem>
      <g transform={camT(960, 540, 1.0)}>
        <San t={40} id="kbs" time="chieu" nha="baSau" />
        <Hero look={LOOKS.baSau} pose={ngoiTai(g.y, g.x, g.scale, 'ghe', { facing: g.facing, yaw: g.yaw, expr: 'happy', look: 0.5 })} rimId="rimR" shadow={0} />
        <Hero look={LOOKS.chau} pose={chau} rimId="rimR" shadow={0.8} />
        <ChaiTay x={h.x} y={h.y + 6} s={c.scale * 1.3} a={10} />
      </g>
    </KhungKiem>
  );
};

export const kiemNhaQue: KiemComp[] = [
  { id: 'KiemNhaQueGianGiua', Component: GianRong },
  { id: 'KiemNhaQueMeGioChai', Component: GianMeGioChai },
  { id: 'KiemNhaQueBanCuoiMam', Component: GianBan },
  { id: 'KiemNhaQueMamBaSau', Component: GianBaSau },
  { id: 'KiemNhaQueCuaBep', Component: BepRong },
  { id: 'KiemNhaQueCuaBepTrung', Component: BepTrung },
  { id: 'KiemNhaQueCuaBepTai', Component: BepCanTai },
  { id: 'KiemNhaQueSanChieu', Component: SanChieu },
  { id: 'KiemNhaQueSanDem', Component: SanDem },
  { id: 'KiemNhaQueSanDemRong', Component: SanDemRong },
  { id: 'KiemNhaQueSanChot', Component: SanChot },
  { id: 'KiemNhaQueChauHung', Component: CanChau },
  { id: 'KiemNhaQueBaSau', Component: SanBaSau },
];
