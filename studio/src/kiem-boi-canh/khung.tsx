import React from 'react';
import { AbsoluteFill } from 'remotion';
import { KitDefs, SetDefs } from '../engine';

// Khung dùng chung để dựng ảnh tĩnh kiểm bối cảnh và đạo cụ: cùng bộ defs với tập thật (filter, gradient).
// Mỗi file trong thư mục này khai báo danh sách KiemComp của nó; Root đăng ký tất cả. Render:
//   npx remotion still src/index.ts <id> out/kiem/<id>.png [--frame=N]
export type KiemComp = { id: string; Component: React.FC; frames?: number };

export const KhungKiem: React.FC<{ children: React.ReactNode; bg?: string }> = ({ children, bg = '#0E0C1E' }) => (
  <AbsoluteFill style={{ backgroundColor: bg }}>
    <svg width={1920} height={1080} viewBox="0 0 1920 1080">
      <KitDefs />
      <SetDefs />
      {children}
    </svg>
  </AbsoluteFill>
);
