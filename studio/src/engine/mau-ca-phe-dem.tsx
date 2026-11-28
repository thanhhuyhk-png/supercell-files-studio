import React from 'react';
import type { NvLook, NvName } from './goha-cast';
import type { NvLight } from './goha-nv';

// Bảng màu "Cà phê đêm" (anh chọn 06/11/2026; tông đen · nâu · tím là xu hướng chủ đạo năm nay): nâu espresso, mocha,
// tím bụi, latte. Dùng cho nhân vật 2D mới (goha-nv2.tsx) và bối cảnh.
//   - AO_CPD: màu áo của cả dàn; Nv2 tự áp khi gọi bằng tên (who="you"). goha-cast.ts giữ nguyên cho Nv cũ.
//   - LIGHT_CPD: ánh sáng nhân vật hợp tông (viền ấm phía đèn + viền 2.5D để tách khỏi nền tối).
//   - <GradCPD id />: bộ lọc gradient map cho bối cảnh vẽ sẵn (hành lang…): bọc <g filter={`url(#${id})`}> quanh phần nền.
// Mỗi vai chính giữ một màu nhận diện: "you" caramel (ấm, sáng nhất khung), bạn thân cà tím, HLV đỏ nâu, mẹ oải hương xám.

export const CPD = {
  /** dải gradient map tối → sáng */
  dai: ['#140D0B', '#2E1E18', '#6B4A3A', '#8E6E8E', '#EAD4BA'],
  /** nén độ sáng trước khi ánh xạ (bối cảnh gốc vẽ rất sáng) */
  gamma: 2.0,
  /** giữ lại bao nhiêu màu gốc */
  goc: 0.14,
  /** nền trơn cho bảng xem: trên, dưới, sàn */
  nen: ['#4A3630', '#2E201C', '#1E1512'] as [string, string, string],
  chu: '#EAD4BA',
};

export const LIGHT_CPD: NvLight = { from: -1, shade: 0.55, shadeTint: '#2A1A20', rim: '#FFD9A8', rimO: 0.9, tint: '#6B4A3A', tintO: 0.07, edge: 3, edgeC: '#FFCF98' };

export const AO_CPD: Partial<Record<NvName, Partial<NvLook>>> = {
  you: { top: '#D29A4A', trim: '#FFF0D2', bottom: '#2E2420', shoe: '#F0E6D8' },
  friend: { top: '#5A3450', trim: '#D8B0C8', bottom: '#221A1E', shoe: '#C47A5A' },
  coach: { top: '#6E2228', trim: '#EFE2D4', bottom: '#1C1716', shoe: '#E8E0D6', acc: '#3A2620' },
  mom: { top: '#9A88A2', trim: '#F0E4D4', bottom: '#33282E', shoe: '#5E4234', apron: '#EADCC8', acc: '#B08A5A' },
  classmate: { top: '#8E4A4A', trim: '#EAD4BA', bottom: '#2E2428', shoe: '#E8DED2' },
  teacher: { top: '#3A3040', trim: '#B08A5A', bottom: '#3A3040', shoe: '#18121A' },
  stranger: { top: '#7A6A66', trim: '#D8CCC2', bottom: '#332A2C', shoe: '#221A1C' },
  copier: { top: '#9A5A34', trim: '#EACBA6', bottom: '#2E2A34', shoe: '#E6DCD0' },
  player: { top: '#5A5A8A', trim: '#EDE4DA', bottom: '#EDE4DA', shoe: '#221C24', acc: '#EDE4DA' },
  lunchA: { top: '#9A8A3A', trim: '#F0E6D4', bottom: '#2E2A32', shoe: '#EDE4DA', acc: '#B07A8A' },
  lunchB: { top: '#6A4A80', trim: '#E2D6DE', bottom: '#241E26', shoe: '#E2D6DE' },
  lunchC: { top: '#B07A8A', trim: '#F4E0E6', bottom: '#33283A', shoe: '#EDE4DA', acc: '#E0B060' },
  seller: { top: '#6A6A8A', trim: '#D0CCDC', bottom: '#40342C', shoe: '#2E241E' },
  kid: { top: '#E2D6C4', trim: '#4A3440', bottom: '#2A2228', shoe: '#EDE4DA' },
};

/** Bộ lọc gradient map: độ sáng (nén gamma) → dải màu, trộn lại `goc` phần màu gốc. */
export const GradMap: React.FC<{ id: string; dai: string[]; gamma: number; goc: number }> = ({ id, dai, gamma, goc }) => {
  const kenh = (i: 0 | 1 | 2) => dai.map((c) => (parseInt(c.slice(1 + i * 2, 3 + i * 2), 16) / 255).toFixed(3)).join(' ');
  return (
    <filter id={id} x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
      <feColorMatrix in="SourceGraphic" type="matrix" values="0.3 0.59 0.11 0 0  0.3 0.59 0.11 0 0  0.3 0.59 0.11 0 0  0 0 0 1 0" result="xam" />
      <feComponentTransfer in="xam" result="toi">
        <feFuncR type="gamma" exponent={gamma} />
        <feFuncG type="gamma" exponent={gamma} />
        <feFuncB type="gamma" exponent={gamma} />
      </feComponentTransfer>
      <feComponentTransfer in="toi" result="map">
        <feFuncR type="table" tableValues={kenh(0)} />
        <feFuncG type="table" tableValues={kenh(1)} />
        <feFuncB type="table" tableValues={kenh(2)} />
      </feComponentTransfer>
      <feComposite in="map" in2="SourceGraphic" operator="arithmetic" k1={0} k2={1 - goc} k3={goc} k4={0} />
    </filter>
  );
};

/** Gradient map Cà phê đêm, đặt trong <defs>. */
export const GradCPD: React.FC<{ id: string }> = ({ id }) => <GradMap id={id} dai={CPD.dai} gamma={CPD.gamma} goc={CPD.goc} />;
