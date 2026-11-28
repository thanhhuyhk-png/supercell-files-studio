import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { ChipNghi, PAIRS } from '../goha-ui';
import { ChipSoLieuEn } from './chip-so-lieu-en';
import { DEMO_EN } from '../goha-ui/du-lieu/en';

// Lớp UI tiếng Anh của cuộn demo v11 (từ CuonThuUi10En), sửa theo QC vòng 14 + phê bình Gemini:
// - nhãn thanh "SLEEP BATTERY" (QC 14 #134: "progress" tụt đọc thành ngủ đi lùi);
// - chip đỏ "WHY ARE YOU STILL UP?" xuống dưới tủ cầu dao, không đè lên bản lề cần gạt (Gemini).
// Giữ từ v10:
// - chip "UNREAD MESSAGES" sang trái (không che mặt nhân viên trực s3a, không chạm chip đỏ, tránh cánh tay gạt s3b);
// - chip đếm cừu ở khoảng tường trống bên phải bảng giờ trong s4, về chỗ cũ khi cắt sang s5 (số đếm liền, không nảy lại);
// - bỏ bảng điểm SLEEP/AWAKE (cơ chế mượn của kênh mẫu, người xem không biết nó đếm gì).
// Số trên chip là số MINH HOẠ, không phải dữ kiện.

/** mốc theo khung toàn cuộn: tổng đài từ 102, bến xe 162–263 (s4 162–227, s5 228–263) */
const M = { nghi: 104, nghiHet: 162, dem: 206, demHet: 264, catS5: 228 };
const { tim, ngoc } = PAIRS;

export const CuonThuUi11En: React.FC = () => {
  const f = useCurrentFrame();
  const chip = DEMO_EN.nghi.chip;
  const cuu = (x: number, y: number) => (
    <ChipSoLieuEn f={f} at={M.dem} until={M.demHet} value={1000} label={DEMO_EN.chip.nhan} pair={ngoc} x={x} y={y} size={92} run={44} />
  );
  return (
    <AbsoluteFill>
      {f < M.nghiHet ? (
        <ChipNghi
          f={f}
          at={M.nghi}
          dau={{ x: 960, y: 930 }}
          nhan="SLEEP BATTERY"
          start={82}
          pair={tim}
          thanh={{ x: 1670, y: 190, h: 640 }}
          size={34}
          chips={[
            { text: chip[0], at: 110, delta: -26, dx: -560, dy: -80 },
            { text: chip[1], at: 124, delta: -22, dx: -520, dy: -420 },
            { text: chip[2], at: 138, delta: -17, tone: 'red', dx: -40, dy: -40 },
          ]}
        />
      ) : null}
      {f < M.catS5 ? cuu(1660, 600) : cuu(1640, 890)}
    </AbsoluteFill>
  );
};
