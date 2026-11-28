import React from 'react';
import { AbsoluteFill } from 'remotion';
import { KitDefs, SetDefs, Rooftop, TitleCard, HudChip, Dial, Tag, Toast, FONT } from './engine';

// The Vietnamese text check: every face and every on-screen text block, set in Vietnamese with the hardest marks
// (stacked capitals like Ẩ Ỗ Ặ, Đ, ư/ơ). Render it after any font change and look at it at full size:
//   npx remotion still src/index.ts KiemChu out/kiem-chu.png
// The title is drawn at t = 40, mid-pulse, so the accent word ("TẮT") shows both its colour and its size bump.

const SAMPLE = 'ẮẰẲẴẶ ẤẦẨẪẬ ĐÊ ỐỒỔỖỘ ỚỜỞỠỢ ỨỪỬỮỰ Ỳ Ỷ Ỹ Ỵ — đặc biệt: ưởng, ngoẵng, khuỷu';

export const KiemChu: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: '#14101C' }}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <KitDefs />
      <SetDefs />
      <Rooftop t={0} />
      <TitleCard t={40} lines={['ĐIỀU GÌ XẢY RA NẾU', 'MẶT TRỜI TẮT?']} accent="TẮT" accentT={34} size={128} y={175} />
      <HudChip f={0} label="CÒN 8 PHÚT" />
      <Dial p={0.62} readout="08:19" />
      <Tag x={960} y={560} t={20} text="ĐÚNG RỒI" mark="check" w={300} />
      <Toast x={960} y={660} t={10} text="ĐÃ GỌI CHO MẸ" />
      <text x={960} y={800} textAnchor="middle" fontFamily={FONT.hand} fontSize={56} fill="#F6EFE3">Con nhớ ăn cơm nhé, mẹ để phần trong nồi.</text>
      <text x={960} y={900} textAnchor="middle" fontFamily={FONT.ui} fontSize={30} fill="#F6EFE3">{SAMPLE}</text>
      <text x={960} y={980} textAnchor="middle" fontFamily={FONT.title} fontWeight={800} fontSize={44} fill="#FFE27A">{SAMPLE}</text>
    </svg>
  </AbsoluteFill>
);
