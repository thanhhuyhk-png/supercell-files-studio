import React from 'react';
import { Hero, LOOKS, ngoiTai, KieuNgoi } from '../engine';
import { KhungKiem, KiemComp } from './khung';

// Ảnh kiểm tư thế ngồi. Hàng trên: bó gối phóng to (scale 1.2) nhìn nghiêng hai phía, để soi gối, tay ôm, mông chạm chiếu.
// Hàng dưới: cả bốn kiểu nhìn nghiêng hai phía trên một vạch sàn.
const KIEU: KieuNgoi[] = ['boGoi', 'xepBang', 'ghe', 'them'];
const SAN_TREN = 470;
const SAN_DUOI = 930;
const Tong: React.FC = () => (
  <KhungKiem>
    <rect width={1920} height={1080} fill="#2B2230" />
    <path d={`M 0 ${SAN_TREN} L 1920 ${SAN_TREN}`} stroke="#7A5A4A" strokeWidth={3} />
    <Hero look={LOOKS.ban} pose={ngoiTai(SAN_TREN, 700, 1.2, 'boGoi', { yaw: 0.65, expr: 'worried', facing: 1 })} shadow={0} />
    <Hero look={LOOKS.me} pose={ngoiTai(SAN_TREN, 1220, 1.2, 'boGoi', { yaw: -0.65, expr: 'neutral', facing: -1 })} shadow={0} />
    <text x={960} y={SAN_TREN + 50} textAnchor="middle" fill="#F6EFE3" fontSize={28}>boGoi x1.2 (facing 1 | facing -1)</text>
    <path d={`M 0 ${SAN_DUOI} L 1920 ${SAN_DUOI}`} stroke="#7A5A4A" strokeWidth={3} />
    {KIEU.map((k, i) => (
      <g key={k}>
        <Hero look={LOOKS.ban} pose={ngoiTai(SAN_DUOI, 150 + i * 470, 0.9, k, { yaw: 0.65, expr: 'worried', facing: 1 })} shadow={0} />
        <Hero look={LOOKS.me} pose={ngoiTai(SAN_DUOI, 400 + i * 470, 0.9, k, { yaw: -0.65, expr: 'neutral', facing: -1 })} shadow={0} />
        <text x={275 + i * 470} y={1060} textAnchor="middle" fill="#F6EFE3" fontSize={28}>{k}</text>
      </g>
    ))}
  </KhungKiem>
);
export const kiemTuThe: KiemComp[] = [{ id: 'KiemTuThe', Component: Tong }];
