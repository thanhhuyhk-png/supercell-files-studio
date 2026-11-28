import React from 'react';
import { clamp, easeInOut, lerp } from '../anim';

// Máy quay 2D cho các bối cảnh vẽ phẳng của lie-shrink. Thế giới mỗi bối cảnh là khung 1920 x 1080 ở khung xa
// (zoom 1), vẽ dư ra ngoài để máy lia và đẩy. Máy là một điểm thế giới đặt ở tâm màn hình cộng độ phóng z.
// Mỗi lớp có hệ số chiều sâu p: p = 1 là mặt phẳng nhân vật đứng, p < 1 là xa (trời, ngoài cửa sổ) nên trôi và
// phóng ít hơn, p > 1 là tiền cảnh gần máy nên trôi và phóng nhiều hơn. Đó là parallax.

export type Cam = { x: number; y: number; z: number };
export const WIDE: Cam = { x: 960, y: 540, z: 1 };

/** Phép biến đổi SVG của một lớp có độ sâu p dưới máy `c`. */
export const layerT = (c: Cam, p = 1) => {
  const s = Math.pow(c.z, p);
  const cx = 960 + (c.x - 960) * p;
  const cy = 540 + (c.y - 540) * p;
  return `translate(960 540) scale(${s.toFixed(5)}) translate(${(-cx).toFixed(2)} ${(-cy).toFixed(2)})`;
};

/** Một lớp: mọi thứ bên trong vẽ theo toạ độ thế giới, máy lo phần dời và phóng. */
export const Layer: React.FC<{ cam: Cam; p?: number; children?: React.ReactNode; opacity?: number; filter?: string }> = ({ cam, p = 1, children, opacity, filter }) => (
  <g transform={layerT(cam, p)} opacity={opacity} filter={filter}>
    {children}
  </g>
);

/**
 * Nhìn xuyên: đặt bên trong một Layer p = 1 (thường trong một clipPath ô cửa sổ), nội dung vẽ theo toạ độ thế giới
 * nhưng trôi như lớp độ sâu p. Dùng cho trời và phố ngoài cửa sổ.
 */
export const Through: React.FC<{ cam: Cam; p: number; children?: React.ReactNode }> = ({ cam, p, children }) => {
  const k = Math.pow(cam.z, p) / cam.z;
  const cx = 960 + (cam.x - 960) * p;
  const cy = 540 + (cam.y - 540) * p;
  return <g transform={`translate(${cam.x} ${cam.y}) scale(${k.toFixed(5)}) translate(${-cx} ${-cy})`}>{children}</g>;
};

/** Điểm thế giới (ở lớp p = 1) rơi vào đâu trên màn hình: để đặt đồ hoạ phẳng đè lên một vật trong cảnh. */
export const toScreen = (c: Cam, x: number, y: number) => ({ x: 960 + (x - c.x) * c.z, y: 540 + (y - c.y) * c.z });

/** Nội suy giữa hai máy, z nội suy theo log để tốc độ đẩy đều mắt. */
export const mixCam = (a: Cam, b: Cam, u: number): Cam => ({
  x: lerp(a.x, b.x, u),
  y: lerp(a.y, b.y, u),
  z: Math.exp(lerp(Math.log(a.z), Math.log(b.z), u)),
});

/**
 * Máy đẩy chậm: từ `a` tới `b` trong suốt cảnh (t chạy 0 → len), có êm đầu cuối. `from`, `to` (0..1) cắt đoạn
 * chạy trong cảnh, vd 0.2 → 1 để đứng yên 20% đầu rồi mới đẩy. Cộng thêm một nhịp thở rất nhẹ để không cảnh nào
 * đứng chết (tắt bằng breathe = 0).
 */
export const push = (t: number, len: number, a: Cam, b: Cam, opt: { from?: number; to?: number; breathe?: number; ease?: (u: number) => number } = {}): Cam => {
  const { from = 0, to = 1, breathe: br = 1, ease = easeInOut } = opt;
  const u = ease(clamp((t / Math.max(1, len) - from) / Math.max(1e-6, to - from)));
  return breathe(mixCam(a, b, u), t, br);
};

/** Nhịp thở của máy cầm tay đặt trên chân: lệch vài px, chậm. amp 1 ≈ 3 px ở zoom 1. */
export const breathe = (c: Cam, t: number, amp = 1): Cam =>
  amp === 0 ? c : { x: c.x + Math.sin(t / 47) * 3 * amp / c.z, y: c.y + Math.cos(t / 61) * 2 * amp / c.z, z: c.z * (1 + 0.002 * amp * Math.sin(t / 83)) };

/** Một chỗ đứng trong bối cảnh: x, y là chân (đường sàn) ở lớp p = 1, k là số px cho 1 cm chiều cao ở zoom 1. */
export type Mark = { x: number; y: number; k: number };

/** Đỉnh đầu của người cao `cm` đứng ở mark (toạ độ thế giới). */
export const headY = (m: Mark, cm: number) => m.y - cm * m.k;
/** Toạ độ y của mốc cao `cm` (tính từ sàn) ở chỗ đứng `m`: để kẻ thước, đặt kệ, vạch bút chì. */
export const cmY = (m: Mark, cm: number) => m.y - cm * m.k;

/**
 * Cỡ cảnh theo người: phần thân cao bao nhiêu (theo tỉ lệ chiều cao người) lấp đầy chiều cao khung. Người
 * Goha đầu to (đầu : thân ≈ 1 : 1,6, đầu chiếm ~38% chiều cao) nên cận mặt là ~0,5 chiều cao.
 */
export const FRAMING = {
  full: 1.35, // toàn: cả người, có sàn và đầu thoáng
  medium: 0.85, // trung: từ hông lên
  mcu: 0.66, // trung cận: từ ngực lên
  close: 0.5, // cận: đầu và vai
  xcu: 0.3, // cực cận: mắt, mũi, miệng
} as const;
export type Framing = keyof typeof FRAMING;

/**
 * Máy đặt khung theo một người: người cao `cm` đứng ở `m`, cỡ `size`. `side` -1 đặt người ở 1/3 trái khung, 1 ở
 * 1/3 phải, 0 ở giữa. `dy` dịch tâm theo tỉ lệ chiều cao khung (âm là nâng máy lên).
 */
export const frameOn = (m: Mark, cm: number, size: Framing | number, opt: { side?: number; dy?: number } = {}): Cam => {
  const { side = 0, dy = 0 } = opt;
  const frac = typeof size === 'number' ? size : FRAMING[size];
  const H = cm * m.k; // chiều cao người, px thế giới
  const vis = frac * H; // chiều cao thế giới thấy trong khung
  const z = 1080 / vis;
  const top = m.y - H - vis * 0.1; // chừa đầu 10% khung (tóc, búi)
  const y = (frac >= 1 ? m.y - H / 2 - vis * 0.04 : top + vis / 2) + dy * vis;
  const x = m.x - side * (1920 / z) / 6;
  return { x, y, z };
};

/** Giữ máy trong vùng đã vẽ của bối cảnh (không lộ mép). */
export const clampCam = (c: Cam, b: { x0: number; x1: number; y0: number; y1: number }): Cam => {
  const hw = 960 / c.z;
  const hh = 540 / c.z;
  const x = b.x1 - b.x0 < 2 * hw ? (b.x0 + b.x1) / 2 : clamp(c.x, b.x0 + hw, b.x1 - hw);
  const y = b.y1 - b.y0 < 2 * hh ? (b.y0 + b.y1) / 2 : clamp(c.y, b.y0 + hh, b.y1 - hh);
  return { x, y, z: c.z };
};

/** Các ô của bối cảnh: hậu (sau người), người, che (đồ đè lên người: mép bàn), tiền (sát máy), khí (sương, bụi, tối góc). */
export type SetProps = {
  cam?: Cam;
  t: number;
  id?: string;
  /** người đứng sau đồ che (ngồi sau bàn, đứng sau quầy) */
  children?: React.ReactNode;
  /** người đứng trước đồ che, vẽ sau đồ che nhưng trước lớp tiền cảnh */
  front?: React.ReactNode;
  /** tắt lớp tiền cảnh (cảnh chèn cận cần khung sạch) */
  noFg?: boolean;
  /** độ tối góc của chính bối cảnh, 0..1 (tập còn có lớp tối góc riêng) */
  vig?: number;
  /** hệ số nhoè hậu cảnh khi máy đẩy gần: 1 mặc định, 0 giữ nét (cảnh chèn mà chủ thể là đồ của bối cảnh) */
  dofK?: number;
};

/** Độ sâu trường ảnh bằng filter SVG (bản cũ; các bối cảnh dùng dofCss): <g filter={dof(cam)}>. */
export const dof = (c: Cam, k = 1): string | undefined => {
  const z = c.z * k;
  return z < 1.7 ? undefined : z < 2.6 ? 'url(#blur3)' : z < 3.6 ? 'url(#blur6)' : 'url(#blur10)';
};
/** Như dof nhưng là CSS filter (mượt hơn filter SVG ở bán kính lớn): <g style={dofCss(cam, k)}>. */
export const dofCss = (c: Cam, k = 1): React.CSSProperties | undefined => {
  const z = c.z * k;
  if (z < 1.6) return undefined;
  return { filter: `blur(${Math.min(12, (z - 1.2) * 2.6).toFixed(1)}px)` };
};
