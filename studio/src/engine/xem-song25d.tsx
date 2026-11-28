import React from 'react';
import { useCurrentFrame } from 'remotion';
import { ShotFrame } from './episode';
import { kf } from './anim';
import { Nv } from './goha-nv';
import { Layer, Through, push, clampCam, type Cam } from './sets2d/cam';
import { HanhLangBack, HanhLangFront, HANH_LANG, hallMark } from './sets2d/hanh-lang';
import { SanTruongBack, SanTruongFront, SAN_TRUONG } from './sets2d/san-truong';
import { BepBack, BepOver, BepFront, BEP } from './sets2d/bep';
import {
  GIO, gioAt, gioNv, gioGoc, GioPhu, TiaSang, QuangDen, VetNangSan, SuongLop, GiayBay, DanChim, XeXa, NguoiNen, GagNen, type Gio,
} from './song25d';

// Bảng xem thử của engine/song25d.tsx (360 khung, 30 fps): ba đoạn 120 khung.
//   A 0–119   hành lang chiều: tia sáng có bụi từ cửa sổ cuối, vũng nắng, giấy bay, người nền lệch pha, gag vấp, chim qua cửa sổ
//   B 120–239 sân trường hoàng hôn: tia sáng quanh mặt trời, máy bay, đàn chim, lá bay, người nền, gag chim đậu đầu tượng
//   C 240–359 bếp: ánh sáng kể giờ chiều → hoàng hôn → đêm (tia nắng xiên dần, vệt nắng trượt, đèn treo bật, quầng thở)
// Nhân vật dùng ánh sáng 2.5D mới (viền sáng quanh hình bóng, bóng đổ mềm theo hướng nắng, áo đổi sáng tối).
//   npx remotion still src/index.ts XemSong25D out/lie-shrink/25d/song/a-hanh-lang.png --frame=80

const FONT = 'Be Vietnam Pro, sans-serif';

const Nhan: React.FC<{ text: string }> = ({ text }) => (
  <g>
    <rect x={30} y={26} width={text.length * 13.2 + 36} height={46} rx={10} fill="#1A1430" opacity={0.55} />
    <text x={48} y={57} fontFamily={FONT} fontWeight={700} fontSize={24} fill="#FFF3DE">{text}</text>
  </g>
);

// ------------------------------------------------------------------ A: hành lang chiều
const HL_GIO: Gio = { ...GIO.chieu, sunX: 0.2, sunY: 0.5 };

const HanhLangNen: React.FC<{ t: number }> = ({ t }) => {
  const far = hallMark(0.5, 0.1);
  const pair = [hallMark(0.36, 0.2), hallMark(0.45, 0.2)];
  const pick = hallMark(0.66, 0.24);
  const wave = hallMark(0.58, 0.06);
  const gag = hallMark(0.52, 0.26);
  const h = (k: number) => 160 * k;
  return (
    <g filter="url(#blur3)" opacity={0.85}>
      <NguoiNen t={t} viec="diQua" x={far.x} y={far.y} h={h(far.k)} x0={hallMark(0.08, 0.1).x} x1={hallMark(0.92, 0.1).x} v={0.6} ao="#6AA87A" pha={40} />
      <NguoiNen t={t} viec="noiChuyen" x={pair[0].x} y={pair[0].y} h={h(pair[0].k)} huong={1} ao="#8A6AB0" pha={0} />
      <NguoiNen t={t} viec="noiChuyen" x={pair[1].x} y={pair[1].y} h={h(pair[1].k)} huong={-1} ao="#D9A040" toc="#7A4A2A" pha={57} />
      <NguoiNen t={t} viec="cuiNhat" x={pick.x} y={pick.y} h={h(pick.k)} huong={-1} ao="#4AA0A8" pha={20} />
      <NguoiNen t={t} viec="vayTay" x={wave.x} y={wave.y} h={h(wave.k)} huong={-1} ao="#C87A50" pha={70} />
      <GagNen t={t} loai="vap" at={66} x={gag.x} y={gag.y} h={h(gag.k)} v={-1} ao="#C05A6A" />
    </g>
  );
};

const HanhLangAnh: React.FC<{ t: number; g: Gio }> = ({ t, g }) => (
  <g>
    {[-30, 4, 34].map((goc, i) => (
      <TiaSang key={i} id={`hlTia${i}`} t={t} x={900 + i * 60} y={420} w={70} len={760} goc={goc} loe={260} c="#FFC870" o={g.beamO * 1.1} bui={18} seed={i + 2} />
    ))}
    <VetNangSan x={850} y={640} w={220} h={130} xien={-90} c="#FFC870" o={0.6} />
  </g>
);

const SceneA: React.FC<{ t: number }> = ({ t }) => {
  const cam = clampCam(push(t, 119, { x: 960, y: 540, z: 1 }, { x: 960, y: 570, z: 1.2 }, { breathe: 0 }), HANH_LANG.bounds);
  const g = HL_GIO;
  const you = HANH_LANG.marks.lockers;
  const fr = HANH_LANG.marks.door;
  return (
    <g>
      <HanhLangBack cam={cam} t={t} />
      <Layer cam={cam}>
        <clipPath id="xsHlWin">
          <rect x={820} y={360} width={280} height={190} rx={4} />
        </clipPath>
        <g clipPath="url(#xsHlWin)">
          <Through cam={cam} p={0.3}>
            <DanChim t={t} seed={7} n={5} x0={760} x1={1180} y={400} dai={110} batDau={5} s={7} c="#5A4A6A" song={10} />
          </Through>
        </g>
        <HanhLangNen t={t} />
        <HanhLangAnh t={t} g={g} />
        <Nv who="you" x={you.x + 60} floor={you.y} pxPerCm={you.k} zoom={cam.z} t={t} yaw={0.45} face="smile" light={gioNv(g, { from: 1 })} />
        <Nv who="friend" x={fr.x - 60} floor={fr.y} pxPerCm={fr.k} zoom={cam.z} t={t} yaw={0.45} facing={-1} face="laugh" body="relaxed" light={gioNv(g, { from: -1 })} />
        <GiayBay t={t} seed={3} n={7} vung={{ x0: 300, y0: 260, w: 1400, h: 600 }} loai="giay" gio={1.8} roi={0.6} s={26} />
      </Layer>
      <HanhLangFront cam={cam} t={t} />
      <GioPhu g={g} />
      <Nhan text="A · Hành lang chiều: tia sáng + bụi, vệt nắng, giấy bay, người nền, gag vấp" />
    </g>
  );
};

// ------------------------------------------------------------------ B: sân trường hoàng hôn
const SanTruongTroi: React.FC<{ t: number; cam: Cam; g: Gio }> = ({ t, cam, g }) => (
  <g>
    <Layer cam={cam} p={0.05}>
      {[150, 172, 194, 214].map((goc, i) => (
        <TiaSang key={i} id={`stTia${i}`} t={t} x={1180} y={560} w={40} len={620} goc={goc} loe={300} c="#FFD9A0" o={g.beamO * 0.28} bui={0} seed={i + 9} />
      ))}
      <QuangDen id="stSun" t={t} x={1180} y={560} r={300} c="#FFC88A" o={g.bloomO * 0.5} nhip={0.07} />
      <XeXa t={t} loai="mayBay" x0={1900} x1={300} y={150} dai={120} s={70} />
    </Layer>
    <Layer cam={cam} p={0.15}>
      <DanChim t={t} seed={4} n={7} x0={-200} x1={2100} y={300} dai={120} s={11} c="#3A2050" />
    </Layer>
  </g>
);

const SanTruongNen: React.FC<{ t: number }> = ({ t }) => {
  const y = SAN_TRUONG.marks.path.y;
  const h = 110; // nhỏ hơn tỉ lệ thật một chút để không cướp mắt khỏi nhân vật chính
  const nen = '#B0608A';
  return (
    <g>
      <g filter="url(#blur3)">
      <NguoiNen t={t} viec="diQua" x={500} y={y} h={h} x0={240} x1={1700} v={1} ao="#4AA0A8" pha={0} mo={0.45} nen={nen} />
      <NguoiNen t={t} viec="diQua" x={1300} y={y + 8} h={h} x0={240} x1={1700} v={-0.8} ao="#D9A040" pha={90} mo={0.45} nen={nen} />
      <NguoiNen t={t} viec="noiChuyen" x={960} y={y} h={h} huong={1} ao="#6AA87A" pha={10} mo={0.45} nen={nen} />
      <NguoiNen t={t} viec="noiChuyen" x={1010} y={y} h={h * 0.95} huong={-1} ao="#8A6AB0" pha={45} mo={0.45} nen={nen} />
      <NguoiNen t={t} viec="vayTay" x={1620} y={y + 4} h={h} huong={-1} ao="#C87A50" pha={30} mo={0.45} nen={nen} />
      <NguoiNen t={t} viec="cuiNhat" x={380} y={y + 6} h={h} huong={1} ao="#5A8AC0" pha={100} mo={0.45} nen={nen} />
      </g>
      <GagNen t={t} loai="chimDau" at={44} x={1230} y={y + 6} h={150} dau={56} />
    </g>
  );
};

const SceneB: React.FC<{ t: number }> = ({ t }) => {
  const cam = clampCam(push(t, 119, { x: 960, y: 560, z: 1.02 }, { x: 820, y: 790, z: 1.5 }, { breathe: 0 }), SAN_TRUONG.bounds);
  const g = GIO.hoangHon;
  const m = SAN_TRUONG.marks.near;
  return (
    <g>
      <SanTruongBack cam={cam} t={t} />
      <SanTruongTroi t={t} cam={cam} g={g} />
      <Layer cam={cam}>
        <SanTruongNen t={t} />
        <Nv who="you" x={m.x} floor={m.y} pxPerCm={m.k} zoom={cam.z} t={t} yaw={0.4} face="happy" body="relaxed" light={gioNv(g)} />
        <GiayBay t={t} seed={11} n={12} vung={{ x0: -100, y0: 520, w: 2100, h: 560 }} loai="la" gio={2.2} roi={0.7} s={20} />
      </Layer>
      <SanTruongFront cam={cam} t={t} />
      <GioPhu g={g} k={0.6} />
      <Nhan text="B · Sân trường hoàng hôn: tia quanh mặt trời, máy bay, đàn chim, lá bay, gag chim đậu tượng" />
    </g>
  );
};

// ------------------------------------------------------------------ C: bếp, ánh sáng kể giờ
const BEP_GIO: [number, Gio][] = [
  [8, { ...GIO.chieu, sunX: -0.75, sunY: 0.5 }],
  [62, { ...GIO.hoangHon, sunX: -0.95 }],
  [108, GIO.dem],
];

const BepCuaSo: React.FC<{ t: number; cam: Cam; night: number }> = ({ t, cam, night }) => (
  <g>
    <clipPath id="xsBepWin">
      <rect x={530} y={240} width={330} height={190} rx={6} />
    </clipPath>
    <g clipPath="url(#xsBepWin)" opacity={1 - 0.6 * night}>
      <Through cam={cam} p={0.4}>
        <XeXa t={t} loai="mayBay" x0={900} x1={480} y={280} dai={110} s={34} den={night} />
        <DanChim t={t} seed={2} n={4} x0={470} x1={920} y={330} dai={80} batDau={20} s={6} c="#3A2A4A" song={8} />
      </Through>
    </g>
  </g>
);

const BepNang: React.FC<{ t: number; g: Gio; night: number }> = ({ t, g, night }) => (
  <g opacity={1 - night}>
    <TiaSang id="bepTia" t={t} x={695} y={400} w={300} len={620} goc={gioGoc(g)} loe={160} c={g.key} o={g.beamO} bui={20} seed={5} />
    <VetNangSan x={640 + g.sunY * 260} y={985} w={300} h={110} xien={-g.sunX * 110 * (0.4 + g.sunY)} c={g.key} o={0.8} cot={2} hang={2} />
  </g>
);

const SceneC: React.FC<{ t: number }> = ({ t }) => {
  const cam = clampCam(push(t, 119, { x: 960, y: 560, z: 1 }, { x: 930, y: 610, z: 1.14 }, { breathe: 0 }), BEP.bounds);
  const g = gioAt(t, BEP_GIO);
  const night = kf(t, [[8, 0], [62, 0.22], [108, 1]]);
  const lamp = kf(t, [[80, 0], [96, 1]]);
  const lit = night > 0.8;
  const mom = BEP.marks.stove;
  const you = BEP.marks.youStand;
  return (
    <g>
      <BepBack cam={cam} t={t} night={night} lamp={lamp} steam />
      <Layer cam={cam}>
        <BepCuaSo t={t} cam={cam} night={night} />
        <BepNang t={t} g={g} night={night} />
      </Layer>
      <BepOver cam={cam} night={night} lamp={lamp} />
      <Layer cam={cam}>
        <Nv who="mom" x={mom.x} floor={mom.y} pxPerCm={mom.k} zoom={cam.z} t={t} yaw={0.5} facing={-1} face="tender" light={gioNv(g, { from: -1 })} />
        <Nv who="you" x={you.x} floor={you.y} pxPerCm={you.k} zoom={cam.z} t={t} yaw={0.5} face="smile" light={gioNv(g, { from: lit ? 1 : -1 })} />
        <QuangDen id="bepDen" t={t} x={BEP.lamp.x} y={BEP.lamp.y} r={320} o={0.4 * lamp} nhip={0.1} chop={0.4} />
        <SuongLop id="bepSuong" t={t} y={880} h={180} c={g.mist} o={0.1} toc={0.4} />
      </Layer>
      <BepFront cam={cam} t={t} night={night} lamp={lamp} />
      <GioPhu g={g} k={0.7} />
      <Nhan text={`C · Bếp: ánh sáng kể giờ — ${t < 35 ? 'chiều' : t < 88 ? 'hoàng hôn' : 'đêm'}`} />
    </g>
  );
};

const Xem: React.FC = () => {
  const f = useCurrentFrame();
  return <ShotFrame>{f < 120 ? <SceneA t={f} /> : f < 240 ? <SceneB t={f - 120} /> : <SceneC t={f - 240} />}</ShotFrame>;
};
export default Xem;
