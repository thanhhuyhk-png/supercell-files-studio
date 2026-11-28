import React from 'react';
import {
  Hero, LOOKS, basePose, camT, ngoiTai, Foreground, HEAD,
  PhongTro, PhongTroPhu, PhongTroTruoc, DenVong, NganKeo, ChieuTop, BanTop, ptNgoi, ptDung, Pose,
} from '../engine';
import { KhungKiem, KiemComp } from './khung';

// Ảnh kiểm bối cảnh phòng trọ: toàn phòng (cũ, mới, tối), trung góc live, cận mặt, ngăn kéo, đèn vòng, chiếu, mặt bàn.
//   npx remotion still src/index.ts KiemPhongTroCu out/kiem/KiemPhongTroCu.png

const BAN = LOOKS.ban;
const ngoi = (extra: Partial<Pose> = {}) => {
  const n = ptNgoi();
  return ngoiTai(n.floorY, n.x, n.scale, 'boGoi', { yaw: 0.6, facing: 1, expr: 'worried', look: 0.4, ...extra });
};
const dung = (extra: Partial<Pose> = {}): Pose => {
  const s = ptDung();
  return { ...basePose, x: s.x, y: s.y, scale: s.scale, yaw: 0.45, look: 0.6, expr: 'happy', armR: { a: 70, b: -30 }, armL: { a: 12, b: -10 }, ...extra };
};

const RongCu: React.FC = () => (
  <KhungKiem>
    <g transform={camT(960, 560, 1)}>
      <PhongTro t={40} id="kpc" veil={0.32} ringOn={1} />
      <Hero look={BAN} pose={ngoi()} rimId="rimR" shadow={0.6} />
      <Hero look={BAN} pose={dung()} rimId="rimR" />
      <PhongTroPhu id="kpcp" ringOn={1} />
    </g>
    <Foreground blur={10}>
      <PhongTroTruoc t={40} ben="trai" />
    </Foreground>
  </KhungKiem>
);

const RongMoi: React.FC = () => (
  <KhungKiem>
    <g transform={camT(960, 560, 1)}>
      <PhongTro t={40} id="kpm" variant="moi" veil={0.32} ringOn={1} />
      <Hero look={BAN} pose={dung({ expr: 'smug' })} rimId="rimR" />
      <PhongTroPhu id="kpmp" variant="moi" ringOn={1} />
    </g>
    <Foreground blur={10}>
      <PhongTroTruoc t={40} variant="moi" ben="ca" />
    </Foreground>
  </KhungKiem>
);

// the dark: the phone in his hands lights his face from below
const pToi = ngoi({ expr: 'worried', look: 0.6, headTilt: 8, armR: { a: 70, b: -60 } });
const mat = { x: pToi.x + (HEAD.x + 95) * pToi.scale, y: pToi.y + (HEAD.y + 40) * pToi.scale };
const Toi: React.FC = () => (
  <KhungKiem>
    <g transform={camT(800, 600, 1.25)}>
      <PhongTro t={40} id="kpt" dark={1} screenGlow={mat} />
      <Hero look={BAN} pose={pToi} rimId="rimR" shadow={0} />
      <rect x={mat.x - 6} y={mat.y - 22} width={12} height={40} rx={3} fill="#121016" transform={`rotate(-14 ${mat.x} ${mat.y})`} />
      <rect x={mat.x - 7} y={mat.y - 21} width={3} height={38} fill="#BFD6FF" transform={`rotate(-14 ${mat.x} ${mat.y})`} />
      <PhongTroPhu id="kptp" dark={1} screenGlow={mat} />
    </g>
  </KhungKiem>
);

const Live: React.FC = () => (
  <KhungKiem>
    <g transform={camT(1100, 560, 1.8)}>
      <PhongTro t={60} id="kpl" ringOn={1} />
      <Hero look={BAN} pose={dung()} rimId="rimR" />
      <PhongTroPhu id="kplp" ringOn={1} />
    </g>
    <Foreground blur={16}>
      <PhongTroTruoc t={60} ben="phai" />
    </Foreground>
  </KhungKiem>
);

const CanMat: React.FC = () => (
  <KhungKiem>
    <g transform={camT(1060, 520, 3.6)}>
      <g filter="url(#blur6)">
        <PhongTro t={60} id="kpcm" ringOn={1} />
      </g>
      <Hero look={BAN} pose={dung({ expr: 'smug', armR: { a: 20, b: -10 } })} rimId="rimR" />
      <PhongTroPhu id="kpcmp" ringOn={1} />
    </g>
  </KhungKiem>
);

const NgoiChieu: React.FC = () => (
  <KhungKiem>
    <g transform={camT(620, 740, 1.7)}>
      <PhongTro t={80} id="kpnc" />
      <Hero look={BAN} pose={ngoi({ expr: 'neutral', look: 0.7 })} rimId="rimR" shadow={0.6} />
      <PhongTroPhu id="kpncp" />
    </g>
    <Foreground blur={16}>
      <PhongTroTruoc t={80} ben="trai" />
    </Foreground>
  </KhungKiem>
);

const Ngan: React.FC = () => (
  <KhungKiem>
    <NganKeo mo={1} t={20} id="kpn" />
  </KhungKiem>
);

const Vong: React.FC = () => (
  <KhungKiem>
    <g transform={camT(1180, 480, 4)} filter="url(#blur16)">
      <PhongTro t={20} id="kpv" ringOn={1} />
    </g>
    <rect width={1920} height={1080} fill="#07040C" opacity={0.35} />
    <DenVong x={960} y={520} r={400} on={1} t={30} id="kpvd" />
  </KhungKiem>
);

const Chieu: React.FC = () => (
  <KhungKiem>
    <ChieuTop id="kpch" lights={[[980, 520, 700]]} tone="lanh" />
  </KhungKiem>
);

const Ban: React.FC = () => (
  <KhungKiem>
    <BanTop id="kpbt" edge={880} tone="am" lights={[[900, 420, 760]]} />
  </KhungKiem>
);

export const kiemPhongTro: KiemComp[] = [
  { id: 'KiemPhongTroCu', Component: RongCu },
  { id: 'KiemPhongTroMoi', Component: RongMoi },
  { id: 'KiemPhongTroToi', Component: Toi },
  { id: 'KiemPhongTroLive', Component: Live },
  { id: 'KiemPhongTroCanMat', Component: CanMat },
  { id: 'KiemPhongTroNgoiChieu', Component: NgoiChieu },
  { id: 'KiemPhongTroNganKeo', Component: Ngan },
  { id: 'KiemPhongTroDenVong', Component: Vong },
  { id: 'KiemPhongTroChieuTop', Component: Chieu },
  { id: 'KiemPhongTroBanTop', Component: Ban },
];
