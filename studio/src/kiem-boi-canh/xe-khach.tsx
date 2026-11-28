import React from 'react';
import { Hero, LOOKS, camT, ngoiGhe, Pose, XeKhach, XeKhachTruoc, XeKhachMo, XK_NGOI, xkRung } from '../engine';
import { KhungKiem, KiemComp } from './khung';

// Ảnh kiểm bối cảnh xe khách chiều tà: toàn khung xe có bạn ngồi, và khung trung như S57 (bạn nhìn nghiêng ra cửa kính).
//   npx remotion still src/index.ts KiemXeKhachTrung out/kiem/KiemXeKhachTrung.png

const T = 35; // cột điện gần đúng lúc lướt qua kính của bạn (x ~ 910)
const ban = (extra: Partial<Pose> = {}): Pose => {
  const p = ngoiGhe(XK_NGOI.seatY, XK_NGOI.x, XK_NGOI.scale, { yaw: -0.72, facing: -1, look: -0.6, expr: 'neutral', blink: 0.3, armL: { a: 30, b: -62 }, ...extra });
  return { ...p, y: p.y + xkRung(T) };
};

const Rong: React.FC = () => (
  <KhungKiem>
    <g transform={camT(960, 610, 1.05)}>
      <XeKhach t={T} id="kxr" veil={0.3} />
      <Hero look={LOOKS.ban} pose={ban()} rimId="rimL" shadow={0} />
      <XeKhachTruoc t={T} />
    </g>
    <XeKhachMo t={T} ben="phai" />
  </KhungKiem>
);

const Trung: React.FC = () => (
  <KhungKiem>
    <g transform={camT(930, 650, 1.8)}>
      <XeKhach t={T} id="kxt" />
      <Hero look={LOOKS.ban} pose={ban()} rimId="rimL" shadow={0} />
      <XeKhachTruoc t={T} />
    </g>
    <XeKhachMo t={T} ben="trai" />
  </KhungKiem>
);

export const kiemXeKhach: KiemComp[] = [
  { id: 'KiemXeKhachRong', Component: Rong },
  { id: 'KiemXeKhachTrung', Component: Trung },
];
