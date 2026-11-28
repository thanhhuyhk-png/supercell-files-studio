import React from 'react';
import { useCurrentFrame } from 'remotion';
import { ShotFrame } from './episode';
import { Layer, clampCam, type Cam } from './sets2d/cam';
import { HanhLangBack, HanhLangFront, HANH_LANG, hallMark } from './sets2d/hanh-lang';
import { mixHex } from './sets2d/atmo';

// Vẽ thử ba hướng tạo hình nhân vật mới cho lie-shrink (để anh chọn; chưa thay goha-nv.tsx).
// Cả ba dùng chung một bộ xương theo tám luật học từ awaken (plans/reports/tao-hinh-awaken-soi-ky-261106.md):
// đầu ≈ 20 % chiều cao, mặt 3–4 ký hiệu, không nét viền, bàn tay chấm tròn, bàn chân khối giày, áo phẳng có sáng tối,
// nhận diện bằng hình bóng phụ kiện và màu áo. Ba hướng khác nhau ở "da":
//   A  đầu màu da một khối, tóc là khối hình học, mắt hạt đậu, viền sáng ấm phía đèn
//   B  con rối giấy cắt: đầu đĩa giấy, mép cắt kéo hơi run, vân giấy, mỗi mảnh đổ bóng lên mảnh dưới, đinh ghim ở khớp
//   C  một họ màu cho cả người: đầu là màu áo đậm, mỗi người một dáng đầu riêng, mặt ký hiệu sáng
//   D  (anh chọn) A + tóc giấy cắt của B: mép răng cưa, vân giấy, bóng chồng lớp chỉ ở tóc và mũ
// Bảng xem: composition XemTaoHinh3Huong, khung = hướng × 5 + trang (0 dàn, 1 biểu cảm, 2 tư thế, 3 bóng đen, 4 hành lang).
//   npx remotion render src/index.ts XemTaoHinh3Huong out/lie-shrink/tao-hinh/khung --sequence --image-format=jpeg

export type Huong = 'A' | 'B' | 'C' | 'D'; // D = A + tóc giấy cắt của B (anh chọn 06/11/2026)
export type Ai = 'you' | 'friend' | 'coach' | 'mom';
export type BieuCam = 'thuong' | 'vui' | 'lo' | 'buon' | 'ngac' | 'nghi' | 'noiDoi';
export type TuThe = 'dung' | 'buoc' | 'chi' | 'ngoi' | 'vui' | 'lo' | 'buon' | 'ngac' | 'nghi' | 'noiDoi';

const FONT = 'Be Vietnam Pro, sans-serif';

// ------------------------------------------------------------------ dàn nhân vật (đơn vị cm)
type Vai = {
  ten: string;
  cm: number;
  dau: number; // đường kính đầu
  vai: number; // bề ngang vai
  gau: number; // bề ngang gấu áo
  chan: number; // hông → mắt cá
  tay: number; // vai → cổ tay
  day: number; // hệ số độ dày tay chân
  dai?: number; // áo dài quá hông bao nhiêu (mẹ: áo khoác dài chữ A)
  ao: string;
  vien: string; // màu chi tiết áo (dây mũ, khoá, sọc, áo trong)
  quan: string;
  giay: string;
  kieuAo: 'hoodie' | 'jacket' | 'track' | 'cardigan';
  da: string; // A
  toc: string; // A
  giayDa: string; // B: màu giấy của đầu
  giayToc: string; // B
  mu?: string; // mũ (HLV)
  dauC: string; // C: đầu, bàn tay (màu nhạt của họ màu áo)
  kyC: string; // C: ký hiệu mặt (màu đậm của họ)
  tocC: string; // C: tóc, mũ (màu áo)
  quanC: string; // C
  dangC: 'tron' | 'nang' | 'vuong' | 'trung';
};

const DAN: Record<Ai, Vai> = {
  you: {
    ten: '"you" · 156 cm', cm: 156, dau: 32, vai: 30, gau: 28, chan: 70, tay: 58, day: 1,
    ao: '#E7A532', vien: '#FFF1D2', quan: '#2F3550', giay: '#F1ECE2', kieuAo: 'hoodie',
    da: '#F2C29A', toc: '#3A2620', giayDa: '#F6D7B2', giayToc: '#4A3328',
    dauC: '#F9DFA0', kyC: '#5A3A0A', tocC: '#D6921E', quanC: '#5A3E12', dangC: 'tron',
  },
  friend: {
    ten: 'Bạn thân · 172 cm', cm: 172, dau: 33, vai: 34, gau: 31, chan: 80, tay: 65, day: 1.05,
    ao: '#5E9A4E', vien: '#F2D27A', quan: '#2B2D3A', giay: '#D9534F', kieuAo: 'jacket',
    da: '#A86E4A', toc: '#23170F', giayDa: '#C49A6C', giayToc: '#2A1D14',
    dauC: '#D2EBC4', kyC: '#1F4A1C', tocC: '#4E8A40', quanC: '#244020', dangC: 'nang',
  },
  coach: {
    ten: 'HLV · 183 cm', cm: 183, dau: 34, vai: 42, gau: 36, chan: 84, tay: 71, day: 1.14,
    ao: '#C23A32', vien: '#F6F2EA', quan: '#262A36', giay: '#EDEDED', kieuAo: 'track',
    da: '#D49B72', toc: '#4A3C36', giayDa: '#E8B98E', giayToc: '#3E3330', mu: '#24345A',
    dauC: '#F7CFC6', kyC: '#6A1612', tocC: '#A82C26', quanC: '#4A1512', dangC: 'vuong',
  },
  mom: {
    ten: 'Mẹ · 151 cm', cm: 151, dau: 31, vai: 28, gau: 40, chan: 66, tay: 56, day: 0.95, dai: 30,
    ao: '#3E8C8A', vien: '#F4E6CC', quan: '#3B3446', giay: '#7A5A4A', kieuAo: 'cardigan',
    da: '#EDB88E', toc: '#3B2721', giayDa: '#F3D3B6', giayToc: '#3A2A24',
    dauC: '#CBEAE5', kyC: '#174A47', tocC: '#2E7A76', quanC: '#1E4644', dangC: 'trung',
  },
};

const HUONG_TEN: Record<Huong, string> = {
  A: 'Hướng A · Đầu màu da một khối',
  B: 'Hướng B · Con rối giấy cắt',
  C: 'Hướng C · Một họ màu cho cả người',
  D: 'Hướng A·B · Da A + tóc giấy cắt B',
};

// ------------------------------------------------------------------ tư thế
type P2 = [number, number];
/** Góc đo từ phương thẳng xuống, dương = vung về phía trước (phía nhân vật nhìn). */
const seg = (a: number, L: number): P2 => [Math.sin((a * Math.PI) / 180) * L, Math.cos((a * Math.PI) / 180) * L];
const add = (a: P2, b: P2): P2 => [a[0] + b[0], a[1] + b[1]];
const deg = (r: number) => (r * 180) / Math.PI;

/** Hai xương: từ gốc S với tới đích T; b = +1 khuỷu/gối nhô về phía trước. */
const ik = (S: P2, T: P2, L1: number, L2: number, b: 1 | -1): [number, number] => {
  const dx = T[0] - S[0];
  const dy = T[1] - S[1];
  const d = Math.min(Math.hypot(dx, dy), L1 + L2 - 0.01);
  const th = deg(Math.atan2(dx, dy));
  const al = deg(Math.acos(Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)))));
  const up = th + b * al;
  const E = add(S, seg(up, L1));
  return [up, deg(Math.atan2(T[0] - E[0], T[1] - E[1]))];
};

type Tay = P2 | { dich: (k: Khop) => P2; b: 1 | -1 };
type Dang = {
  lean: number; // nghiêng thân quanh hông (độ, dương = cúi về trước)
  tilt: number; // nghiêng đầu (dương = cúi)
  nhun?: number; // nhún vai (cm, dương = nhô lên)
  aF: Tay; // tay phía trước (xa máy, vẽ sau thân)
  aB: Tay; // tay phía sau (gần máy, vẽ trước thân)
  lF: P2; // chân xa: [đùi, cẳng]
  lB: P2;
  rotF?: number; // xoay bàn chân
  rotB?: number;
  ngoi?: boolean;
  truoc?: boolean; // tay xa vẽ trước thân (ôm ngực, đỡ khuỷu)
};
type Khop = { hip: number; sh: number; gF: P2; gB: P2; sF: P2; sB: P2 };

const DANG: Record<TuThe, Dang> = {
  dung: { lean: 0, tilt: 0, aF: [7, 3], aB: [-7, -3], lF: [3, 0], lB: [-3, 0] },
  buoc: { lean: 5, tilt: 2, aF: [-24, -8], aB: [26, 52], lF: [22, 12], lB: [-14, -50], rotB: 38, rotF: -6 },
  chi: { lean: -3, tilt: -4, aF: [88, 90], aB: [-4, 12], lF: [7, 0], lB: [-7, 0] },
  ngoi: {
    lean: 3, tilt: 0, ngoi: true,
    aF: { dich: (k) => add(k.gF, [-2, -5]), b: -1 },
    aB: { dich: (k) => add(k.gB, [-6, -5]), b: -1 },
    lF: [86, 2], lB: [82, -4],
  },
  vui: { lean: -5, tilt: -6, nhun: 2, aF: [150, 168], aB: [-150, -168], lF: [6, 0], lB: [-8, -4], rotB: -6 },
  lo: {
    lean: -2, tilt: 4, nhun: 3, truoc: true,
    aF: { dich: (k) => [3, k.sh + 6], b: 1 },
    aB: { dich: (k) => [-1, k.sh + 7], b: -1 },
    lF: [-2, 1], lB: [3, -1],
  },
  buon: { lean: 4, tilt: 12, nhun: -3, aF: [3, 0], aB: [-3, 0], lF: [1, 0], lB: [-2, 0] },
  ngac: { lean: -11, tilt: -8, nhun: 3, aF: [42, 150], aB: [-42, -150], lF: [10, 0], lB: [-14, -2] },
  nghi: {
    lean: -3, tilt: -6, truoc: true,
    aF: { dich: (k) => [-2, k.sh + 26], b: 1 },
    aB: { dich: (k) => [3, k.sh - 3], b: -1 },
    lF: [5, 0], lB: [-6, 0],
  },
  noiDoi: {
    lean: -7, tilt: -7, nhun: 1,
    aF: { dich: (k) => [k.sF[0] - 1, k.hip - 3], b: 1 },
    aB: { dich: (k) => [k.sB[0] + 1, k.hip - 3], b: -1 },
    lF: [8, 0], lB: [-8, 0],
  },
};

// ------------------------------------------------------------------ biểu cảm
type Mat = 'mo' | 'cuoi' | 'to';
type BC = {
  may: [P2, P2]; // [góc (dương = đầu trong nhếch lên), dịch dọc theo đầu] cho mày trái, phải (trên màn hình)
  mat: Mat;
  mi: P2; // mí che (0..1) mắt trái, phải
  nhin: P2; // hướng nhìn (-1..1)
  mieng: 'thang' | 'cuoiNhe' | 'cuoiTo' | 'meo' | 'o' | 'nhech' | 'song';
};
const BIEU: Record<BieuCam, BC> = {
  thuong: { may: [[0, 0], [0, 0]], mat: 'mo', mi: [0, 0], nhin: [0.4, 0], mieng: 'cuoiNhe' },
  vui: { may: [[-6, -0.05], [-6, -0.05]], mat: 'cuoi', mi: [0, 0], nhin: [0, 0], mieng: 'cuoiTo' },
  lo: { may: [[24, -0.03], [24, -0.03]], mat: 'mo', mi: [0, 0], nhin: [0.5, -0.4], mieng: 'song' },
  buon: { may: [[26, 0.02], [26, 0.02]], mat: 'mo', mi: [0.45, 0.45], nhin: [0, 0.7], mieng: 'meo' },
  ngac: { may: [[4, -0.1], [4, -0.1]], mat: 'to', mi: [0, 0], nhin: [0, 0], mieng: 'o' },
  nghi: { may: [[-24, 0.03], [10, -0.07]], mat: 'mo', mi: [0.5, 0.12], nhin: [0.9, 0], mieng: 'thang' },
  noiDoi: { may: [[-6, -0.02], [-16, -0.08]], mat: 'mo', mi: [0.42, 0.42], nhin: [-0.8, -0.3], mieng: 'nhech' },
};

// ------------------------------------------------------------------ hình học nhỏ
const f2 = (n: number) => n.toFixed(2);
/** Phần elip nằm dưới dây cung (mí trên che `lid` phần chiều cao). */
const eyePath = (cx: number, cy: number, rx: number, ry: number, lid: number) => {
  if (lid <= 0.001) return `M ${f2(cx - rx)} ${f2(cy)} A ${f2(rx)} ${f2(ry)} 0 1 0 ${f2(cx + rx)} ${f2(cy)} A ${f2(rx)} ${f2(ry)} 0 1 0 ${f2(cx - rx)} ${f2(cy)} Z`;
  const y0 = cy - ry + 2 * ry * Math.min(lid, 0.9);
  const x0 = rx * Math.sqrt(Math.max(0, 1 - ((y0 - cy) / ry) ** 2));
  return `M ${f2(cx - x0)} ${f2(y0)} L ${f2(cx + x0)} ${f2(y0)} A ${f2(rx)} ${f2(ry)} 0 ${y0 < cy ? 1 : 0} 1 ${f2(cx - x0)} ${f2(y0)} Z`;
};
const torsoPath = (top: number, hem: number, w1: number, w2: number, r = 9) =>
  `M ${-w1 / 2} ${top + r} Q ${-w1 / 2} ${top} ${-w1 / 2 + r} ${top} L ${w1 / 2 - r} ${top} Q ${w1 / 2} ${top} ${w1 / 2} ${top + r} ` +
  `L ${w2 / 2} ${hem - 2} Q ${w2 / 2} ${hem} ${w2 / 2 - 2} ${hem} L ${-w2 / 2 + 2} ${hem} Q ${-w2 / 2} ${hem} ${-w2 / 2} ${hem - 2} Z`;
/** Mép răng cưa (kéo cắt giấy) hoặc gợn tròn trên một cung: từ góc a0 tới a1 (độ, 0 = phải, 90 = xuống). */
const cungGon = (R: number, a0: number, a1: number, n: number, sau: number, rang: boolean) => {
  let d = '';
  for (let i = 0; i <= n; i++) {
    const a = ((a0 + ((a1 - a0) * i) / n) * Math.PI) / 180;
    const r = i % 2 === 0 ? R : R + sau;
    const x = Math.cos(a) * r;
    const y = Math.sin(a) * r;
    if (i === 0) d += `M ${f2(x)} ${f2(y)} `;
    else if (rang) d += `L ${f2(x)} ${f2(y)} `;
    else {
      const am = ((a0 + ((a1 - a0) * (i - 0.5)) / n) * Math.PI) / 180;
      d += `Q ${f2(Math.cos(am) * (R + sau * 1.6))} ${f2(Math.sin(am) * (R + sau * 1.6))} ${f2(x)} ${f2(y)} `;
    }
  }
  return d;
};

// ------------------------------------------------------------------ defs dùng chung
const VUNG = { x: -160, y: -280, width: 320, height: 330 };
export const DefsTaoHinh: React.FC = () => (
  <defs>
    {(['T', 'P'] as const).map((s) => {
      const lit = s === 'T' ? -1 : 1; // đèn từ trái / phải (toạ độ trong của nhân vật)
      return (
        <React.Fragment key={s}>
          <linearGradient id={`nvSang${s}`} x1={lit < 0 ? 0 : 1} y1={0} x2={lit < 0 ? 1 : 0} y2={0}>
            <stop offset={0} stopColor="#FFF6E0" stopOpacity={0.26} />
            <stop offset={0.45} stopColor="#FFF6E0" stopOpacity={0} />
            <stop offset={0.62} stopColor="#1A0E20" stopOpacity={0} />
            <stop offset={1} stopColor="#1A0E20" stopOpacity={0.3} />
          </linearGradient>
          <linearGradient id={`nvGap${s}`} x1={lit < 0 ? 0 : 1} y1={0} x2={lit < 0 ? 1 : 0} y2={0}>
            <stop offset={0} stopColor="#FFFFFF" stopOpacity={0.12} />
            <stop offset={0.56} stopColor="#FFFFFF" stopOpacity={0.04} />
            <stop offset={0.56} stopColor="#2A1408" stopOpacity={0.16} />
            <stop offset={1} stopColor="#2A1408" stopOpacity={0.2} />
          </linearGradient>
          {/* viền sáng ấm phía đèn: một bản sao màu kem lệch về phía đèn, nằm sau mảnh */}
          <filter id={`nvVien${s}`} filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB" {...VUNG}>
            <feFlood floodColor="#FFE0AA" result="c" />
            <feComposite in="c" in2="SourceAlpha" operator="in" result="r" />
            <feOffset in="r" dx={lit * 0.9} dy={-0.35} result="ro" />
            <feMerge>
              <feMergeNode in="ro" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          {/* giấy chồng lớp: mỗi mảnh đổ bóng ngắn, gắt, ngược phía đèn */}
          <filter id={`nvLop${s}`} filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB" {...VUNG}>
            <feDropShadow dx={-lit * 0.9} dy={1.1} stdDeviation={0.35} floodColor="#2A1606" floodOpacity={0.42} />
          </filter>
        </React.Fragment>
      );
    })}
    <filter id="nvCatGiay" filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB" {...VUNG}>
      <feTurbulence type="fractalNoise" baseFrequency={0.3} numOctaves={2} seed={4} result="n1" />
      <feDisplacementMap in="SourceGraphic" in2="n1" scale={0.75} xChannelSelector="R" yChannelSelector="G" result="d" />
      <feTurbulence type="fractalNoise" baseFrequency={1.3} numOctaves={2} seed={9} result="n2" />
      <feColorMatrix in="n2" type="saturate" values="0" result="g" />
      <feComponentTransfer in="g" result="g2">
        <feFuncR type="linear" slope={0.22} intercept={0.84} />
        <feFuncG type="linear" slope={0.22} intercept={0.84} />
        <feFuncB type="linear" slope={0.22} intercept={0.84} />
      </feComponentTransfer>
      <feBlend in="d" in2="g2" mode="multiply" result="m" />
      <feComposite in="m" in2="d" operator="in" />
    </filter>
    <filter id="nvDen" filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB" {...VUNG}>
      <feColorMatrix type="matrix" values="0 0 0 0 0.07  0 0 0 0 0.06  0 0 0 0 0.08  0 0 0 1 0" />
    </filter>
    <radialGradient id="nvBongSan">
      <stop offset={0} stopColor="#2A1630" stopOpacity={0.38} />
      <stop offset={1} stopColor="#2A1630" stopOpacity={0} />
    </radialGradient>
  </defs>
);

// ------------------------------------------------------------------ nhân vật
export type NvThuProps = {
  h: Huong;
  ai: Ai;
  x: number;
  y: number; // mặt sàn
  k: number; // px mỗi cm
  bc?: BieuCam;
  tt?: TuThe;
  f?: 1 | -1; // hướng nhìn (1 = sang phải)
  yaw?: number; // 0 nhìn thẳng .. 1 nghiêng ba phần tư
  sang?: -1 | 1; // đèn từ trái (-1) / phải (1) trên màn hình
  bong?: boolean; // thử bóng đen
  ghe?: string; // màu ghế khi ngồi
};

export const NvThu: React.FC<NvThuProps> = ({ h: hIn, ai, x, y, k, bc = 'thuong', tt = 'dung', f = 1, yaw = 0.35, sang = -1, bong, ghe = '#9A6F55' }) => {
  // D vẽ như A, chỉ tóc (và mũ) là giấy cắt: mép răng cưa, vân giấy, đổ bóng ngắn lên trán
  const h: Exclude<Huong, 'D'> = hIn === 'D' ? 'A' : hIn;
  const tocGiay = hIn === 'B' || hIn === 'D';
  const V = DAN[ai];
  const D = DANG[tt];
  const E = BIEU[bc];
  const lit = (sang * f) as -1 | 1; // đèn trong toạ độ đã lật
  const s = lit < 0 ? 'T' : 'P';
  const R = V.dau / 2;
  const giay = h === 'B';
  const mau = {
    da: h === 'A' ? V.da : h === 'B' ? V.giayDa : V.dauC,
    toc: h === 'A' ? V.toc : h === 'B' ? V.giayToc : V.tocC,
    quan: h === 'C' ? V.quanC : V.quan,
    giay: h === 'C' ? mixHex(V.quanC, '#000000', 0.3) : V.giay,
    ky: h === 'A' ? '#2A1A16' : h === 'B' ? '#1B1612' : V.kyC,
    mieng: h === 'A' ? '#6A2A22' : h === 'B' ? '#1B1612' : V.kyC,
    may: h === 'A' ? V.toc : h === 'B' ? '#1B1612' : V.kyC,
    mu: h === 'C' ? V.tocC : V.mu ?? '#24345A',
  };
  const aoXa = mixHex(V.ao, '#20101A', 0.2);
  const quanXa = mixHex(mau.quan, '#000000', 0.25);

  // độ dày (cm)
  const dc = 5.4 * V.day; // chân
  const dtT = 7 * V.day; // bắp tay (ống tay áo)
  const dtD = 5 * V.day; // cẳng tay
  const rTay = 3.7 * V.day; // bàn tay chấm tròn
  const gH = 6.2 * V.day; // giày cao
  const gL = 18 * V.day; // giày dài

  // chân → hông
  const Lt = V.chan / 2;
  const ext = (l: P2) => seg(l[0], Lt)[1] + seg(l[1], Lt)[1];
  const hip = D.ngoi ? -(seg(D.lF[1], Lt)[1] + gH * 0.8) : -(Math.max(ext(D.lF), ext(D.lB)) + gH * 0.8);
  const hF: P2 = [V.gau * 0.12 + 2, hip];
  const hB: P2 = [-(V.gau * 0.12 + 2), hip];
  const kF = add(hF, seg(D.lF[0], Lt));
  const kB = add(hB, seg(D.lB[0], Lt));
  const aFt = add(kF, seg(D.lF[1], Lt));
  const aBt = add(kB, seg(D.lB[1], Lt));
  const than = V.cm - V.dau - V.chan - gH * 0.8; // vai → hông
  const sh = hip - than - (D.nhun ?? 0) * 0.4;
  const sF: P2 = [V.vai / 2 - dtT * 0.5, sh + 3 - (D.nhun ?? 0)];
  const sB: P2 = [-(V.vai / 2 - dtT * 0.5), sh + 3 - (D.nhun ?? 0)];
  const kh: Khop = { hip, sh, gF: kF, gB: kB, sF, sB };
  const goc = (t: Tay, S: P2): P2 => (Array.isArray(t) ? (t as P2) : ik(S, t.dich(kh), V.tay * 0.5, V.tay * 0.5, t.b));
  const tayF = goc(D.aF, sF);
  const tayB = goc(D.aB, sB);
  const eF = add(sF, seg(tayF[0], V.tay * 0.5));
  const wF = add(eF, seg(tayF[1], V.tay * 0.5));
  const eB = add(sB, seg(tayB[0], V.tay * 0.5));
  const wB = add(eB, seg(tayB[1], V.tay * 0.5));
  const hem = hip + 7 + (D.ngoi ? 4 : V.dai ?? 0);
  const hc = sh - R + 2; // tâm đầu

  // bọc từng mảnh: A, C có viền sáng phía đèn; B đổ bóng giấy
  const M: React.FC<{ children: React.ReactNode }> = ({ children }) =>
    bong ? <g>{children}</g> : <g filter={`url(#${giay ? 'nvLop' : 'nvVien'}${s})`}>{children}</g>;
  // tóc: D bọc lớp giấy riêng (vân + bóng chồng lớp); A, B, C như mảnh thường
  const TocM: React.FC<{ children: React.ReactNode }> = ({ children }) =>
    hIn === 'D' && !bong ? (
      <g filter="url(#nvCatGiay)">
        <g filter={`url(#nvLop${s})`}>{children}</g>
      </g>
    ) : (
      <M>{children}</M>
    );
  const ghim = (p: P2, key: string) =>
    giay && !bong ? (
      <g key={key}>
        <circle cx={p[0]} cy={p[1]} r={1.35 * V.day} fill="#B8913E" />
        <circle cx={p[0] - 0.35} cy={p[1] - 0.4} r={0.55 * V.day} fill="#F4DE9A" />
      </g>
    ) : null;

  const chan = (hp: P2, kn: P2, an: P2, rot: number, xa: boolean, key: string) => (
    <M key={key}>
      <polyline points={`${f2(hp[0])},${f2(hp[1])} ${f2(kn[0])},${f2(kn[1])} ${f2(an[0])},${f2(an[1])}`} fill="none" stroke={xa ? quanXa : mau.quan} strokeWidth={dc} strokeLinecap="round" strokeLinejoin="round" />
      <g transform={`rotate(${rot} ${f2(an[0])} ${f2(an[1])})`}>
        <path d={`M ${f2(an[0] - 4.5)} ${f2(an[1] + gH * 0.8)} L ${f2(an[0] - 4.5)} ${f2(an[1] - gH * 0.15)} Q ${f2(an[0] - 4.5)} ${f2(an[1] - gH * 0.3)} ${f2(an[0] + 2)} ${f2(an[1] - gH * 0.25)} Q ${f2(an[0] + gL - 4.5)} ${f2(an[1] - gH * 0.05)} ${f2(an[0] + gL - 4.5)} ${f2(an[1] + gH * 0.5)} L ${f2(an[0] + gL - 4.5)} ${f2(an[1] + gH * 0.8)} Z`} fill={xa ? mixHex(mau.giay, '#000000', 0.15) : mau.giay} />
        {h !== 'C' ? <rect x={an[0] - 4.5} y={an[1] + gH * 0.62} width={gL} height={gH * 0.18} fill={mixHex(mau.giay, '#000000', 0.35)} opacity={0.6} /> : null}
      </g>
      {ghim(kn, key + 'g')}
    </M>
  );
  const tay = (sp: P2, el: P2, wr: P2, xa: boolean, key: string) => (
    <M key={key}>
      <line x1={sp[0]} y1={sp[1]} x2={el[0]} y2={el[1]} stroke={xa ? aoXa : V.ao} strokeWidth={dtT} strokeLinecap="round" />
      <line x1={el[0]} y1={el[1]} x2={wr[0]} y2={wr[1]} stroke={xa ? aoXa : mixHex(V.ao, '#20101A', 0.08)} strokeWidth={dtD} strokeLinecap="round" />
      {ai === 'coach' && !bong ? <line x1={sp[0]} y1={sp[1]} x2={el[0]} y2={el[1]} stroke={V.vien} strokeWidth={1.1} transform={`translate(${-1.6} 0)`} opacity={0.9} /> : null}
      <circle cx={wr[0]} cy={wr[1]} r={rTay} fill={xa ? mixHex(mau.da, '#000000', 0.12) : mau.da} />
      {ghim(sp, key + 'a')}
      {ghim(el, key + 'b')}
    </M>
  );

  // ---- áo
  const ao = (
    <M>
      {V.kieuAo === 'hoodie' ? <ellipse cx={-2} cy={sh + 1.5} rx={V.vai * 0.36} ry={5} fill={mixHex(V.ao, '#20101A', 0.25)} /> : null}
      <path d={torsoPath(sh, hem, V.vai, V.gau)} fill={V.ao} />
      <path d={torsoPath(sh, hem, V.vai, V.gau)} fill={`url(#${giay ? 'nvGap' : 'nvSang'}${s})`} />
      {V.kieuAo === 'hoodie' ? (
        <g>
          <line x1={-4} y1={sh + 3} x2={-4.6} y2={sh + 13} stroke={V.vien} strokeWidth={1.2} strokeLinecap="round" />
          <line x1={3} y1={sh + 3} x2={3.4} y2={sh + 12} stroke={V.vien} strokeWidth={1.2} strokeLinecap="round" />
          <path d={`M ${-V.gau * 0.3} ${hem - 4} L ${-V.gau * 0.26} ${hem - 15} L ${V.gau * 0.26} ${hem - 15} L ${V.gau * 0.3} ${hem - 4} Z`} fill={mixHex(V.ao, '#20101A', 0.14)} />
        </g>
      ) : null}
      {V.kieuAo === 'jacket' ? (
        <g>
          <line x1={1} y1={sh + 2} x2={1} y2={hem} stroke={V.vien} strokeWidth={1.1} />
          <path d={`M -7 ${sh} L 1 ${sh + 7} L 9 ${sh} Z`} fill={mixHex(V.ao, '#FFFFFF', 0.25)} />
          <rect x={-V.gau / 2} y={hem - 5} width={V.gau} height={5} rx={2} fill={mixHex(V.ao, '#20101A', 0.22)} />
        </g>
      ) : null}
      {V.kieuAo === 'track' ? (
        <g>
          <line x1={0.5} y1={sh} x2={0.5} y2={hem} stroke={V.vien} strokeWidth={1.2} />
          <line x1={-V.vai / 2 + 2.5} y1={sh + 9} x2={-V.gau / 2 + 2} y2={hem - 1} stroke={V.vien} strokeWidth={1.4} />
          <line x1={V.vai / 2 - 2.5} y1={sh + 9} x2={V.gau / 2 - 2} y2={hem - 1} stroke={V.vien} strokeWidth={1.4} />
          <rect x={-8} y={sh - 1} width={17} height={4.5} rx={2} fill={mixHex(V.ao, '#20101A', 0.28)} />
          {!bong ? (
            <g>
              <path d={`M -6 ${sh + 1} L 1 ${sh + 17} L 7 ${sh + 1}`} fill="none" stroke="#E8E6E0" strokeWidth={0.7} />
              <rect x={-1.5} y={sh + 16} width={5} height={3.4} rx={1.4} fill="#D4D8DE" />
            </g>
          ) : null}
        </g>
      ) : null}
      {V.kieuAo === 'cardigan' ? (
        <g>
          <path d={`M -5 ${sh} L 6 ${sh} L 3 ${hip + 2} L -2 ${hip + 2} Z`} fill={V.vien} />
          {[0, 1, 2].map((i) => (
            <circle key={i} cx={-4.2 + i * 0.25} cy={sh + 9 + i * 9} r={1} fill={mixHex(V.ao, '#FFFFFF', 0.45)} />
          ))}
          <path d={`M ${-V.gau * 0.36} ${hip - 4} L ${-V.gau * 0.12} ${hip - 4} L ${-V.gau * 0.13} ${hip + 6} L ${-V.gau * 0.35} ${hip + 6} Z`} fill={mixHex(V.ao, '#20101A', 0.16)} />
        </g>
      ) : null}
    </M>
  );

  // ---- đầu
  const nx = yaw * 0.2 * R; // mặt dịch về phía nhìn
  const dauHinh = (() => {
    if (h === 'A') return <ellipse cx={0} cy={hc} rx={R * 0.97} ry={R * 1.03} fill={mau.da} />;
    if (h === 'B') return <circle cx={0} cy={hc} r={R} fill={mau.da} />;
    if (V.dangC === 'nang') return <rect x={-R * 0.9} y={hc - R * 1.12} width={R * 1.8} height={R * 2.2} rx={R * 0.9} fill={mau.da} />;
    if (V.dangC === 'vuong') return <rect x={-R * 1.0} y={hc - R * 0.98} width={R * 2} height={R * 1.98} rx={R * 0.42} fill={mau.da} />;
    if (V.dangC === 'trung') return <path d={`M 0 ${hc - R * 1.06} C ${R * 0.72} ${hc - R * 1.06} ${R * 1.02} ${hc - R * 0.2} ${R * 0.98} ${hc + R * 0.2} C ${R * 0.94} ${hc + R * 0.82} ${R * 0.5} ${hc + R} 0 ${hc + R} C ${-R * 0.5} ${hc + R} ${-R * 0.94} ${hc + R * 0.82} ${-R * 0.98} ${hc + R * 0.2} C ${-R * 1.02} ${hc - R * 0.2} ${-R * 0.72} ${hc - R * 1.06} 0 ${hc - R * 1.06} Z`} fill={mau.da} />;
    return <circle cx={0} cy={hc} r={R} fill={mau.da} />;
  })();

  // tóc / mũ: (sau đầu, trước đầu), toạ độ đơn vị R quanh tâm đầu
  const U = (d: string, fill: string, key: string, extra?: React.SVGProps<SVGPathElement>) => (
    <path key={key} d={d} fill={fill} transform={`translate(0 ${f2(hc)}) scale(${f2(R)})`} {...extra} />
  );
  const rang = tocGiay; // B, D: mép cắt răng cưa
  const tocSau: React.ReactNode[] = [];
  const tocTruoc: React.ReactNode[] = [];
  const tocMau = mau.toc;
  if (ai === 'you') {
    const fringe = rang
      ? 'M -1.06 0.0 C -1.12 -0.62 -0.62 -1.1 0 -1.1 C 0.62 -1.1 1.12 -0.62 1.06 0.0 L 0.92 -0.44 L 0.76 -0.36 L 0.6 -0.64 L 0.38 -0.46 L 0.2 -0.7 L 0 -0.5 L -0.2 -0.72 L -0.4 -0.5 L -0.58 -0.66 L -0.78 -0.4 L -0.94 -0.52 Z'
      : 'M -1.06 0.02 C -1.12 -0.62 -0.62 -1.1 0 -1.1 C 0.62 -1.1 1.12 -0.62 1.06 0.02 L 0.98 -0.34 Q 0.84 -0.5 0.66 -0.66 Q 0.52 -0.48 0.3 -0.54 Q 0.12 -0.74 -0.08 -0.58 Q -0.3 -0.42 -0.5 -0.62 Q -0.7 -0.44 -0.92 -0.32 Z';
    if (h === 'C') {
      tocTruoc.push(U(fringe, mau.toc, 'f'));
    } else tocTruoc.push(U(fringe, tocMau, 'f'));
    // chỏm tóc xoăn: dấu riêng của "you"
    const cx = -R * 0.12;
    const cy = hc - R * 1.04;
    tocTruoc.push(
      <path key="sp" d={`M ${f2(cx)} ${f2(cy + 1)} C ${f2(cx + 1)} ${f2(cy - 6)} ${f2(cx + 8)} ${f2(cy - 9)} ${f2(cx + 7)} ${f2(cy - 13.5)} C ${f2(cx + 6)} ${f2(cy - 17)} ${f2(cx + 1.2)} ${f2(cy - 16)} ${f2(cx + 2)} ${f2(cy - 12.8)}`} fill="none" stroke={tocMau} strokeWidth={2.6} strokeLinecap="round" />,
    );
  }
  if (ai === 'friend') {
    const c = tocMau;
    if (h === 'C') {
      // đầu viên nang: phần trên gợn xoăn cùng họ màu
      tocTruoc.push(U(cungGon(0.92, 180, 360, 10, 0.16, false) + 'L 0.92 -0.2 Q 0 -0.62 -0.92 -0.2 Z', c, 'cl', { transform: `translate(0 ${f2(hc - R * 0.32)}) scale(${f2(R)})` }));
    } else {
      const pts: React.ReactNode[] = [];
      for (let i = 0; i <= 8; i++) {
        const a = Math.PI * (1 + i / 8);
        pts.push(<circle key={i} cx={Math.cos(a) * R * 1.02} cy={hc - R * 0.18 + Math.sin(a) * R * 1.02} r={R * 0.4} fill={c} />);
      }
      if (rang) tocSau.push(U(cungGon(1.18, 170, 370, 22, 0.14, true) + 'Z', c, 'cs', { transform: `translate(0 ${f2(hc - R * 0.12)}) scale(${f2(R)})` }));
      else tocSau.push(<g key="cs">{pts}</g>);
      tocTruoc.push(U('M -0.98 -0.1 C -1.0 -0.9 -0.5 -1.18 0 -1.18 C 0.5 -1.18 1.0 -0.9 0.98 -0.1 Q 0.8 -0.5 0.5 -0.46 Q 0.25 -0.66 0 -0.48 Q -0.25 -0.66 -0.5 -0.46 Q -0.8 -0.5 -0.98 -0.1 Z', c, 'cf'));
    }
  }
  if (ai === 'coach') {
    const cMu = mau.mu;
    if (h !== 'C') {
      tocSau.push(<rect key="ts1" x={-R * 1.02} y={hc - R * 0.5} width={R * 0.2} height={R * 0.7} rx={R * 0.08} fill={tocMau} />);
      tocSau.push(<rect key="ts2" x={R * 0.82} y={hc - R * 0.5} width={R * 0.2} height={R * 0.7} rx={R * 0.08} fill={tocMau} />);
    }
    tocTruoc.push(U(rang ? 'M -1.06 -0.44 C -1.08 -1.0 -0.58 -1.2 0 -1.2 C 0.58 -1.2 1.08 -1.0 1.06 -0.44 Z' : 'M -1.05 -0.42 C -1.06 -0.98 -0.58 -1.19 0 -1.19 C 0.58 -1.19 1.06 -0.98 1.05 -0.42 Z', cMu, 'mu'));
    tocTruoc.push(U('M 0.2 -0.5 L 1.5 -0.46 Q 1.62 -0.42 1.5 -0.32 L 0.2 -0.32 Z', mixHex(cMu, '#000000', 0.2), 'luoi'));
    tocTruoc.push(<circle key="nut" cx={R * 0.3} cy={hc - R * 0.8} r={R * 0.13} fill={h === 'C' ? V.dauC : '#F2B632'} />);
  }
  if (ai === 'mom') {
    const c = tocMau;
    if (h !== 'C') tocSau.push(U('M -1.08 -0.3 C -1.2 0.3 -1.0 0.62 -0.7 0.66 L 0.74 0.66 C 1.0 0.62 1.2 0.3 1.08 -0.3 Z', c, 'ms'));
    tocSau.push(<circle key="bun" cx={-R * 0.42} cy={hc - R * 1.18} r={R * 0.42} fill={c} />);
    tocSau.push(<line key="pin" x1={-R * 1.0} y1={hc - R * 1.42} x2={R * 0.1} y2={hc - R * 0.95} stroke={h === 'C' ? V.dauC : '#C08A4A'} strokeWidth={1.1} strokeLinecap="round" />);
    tocTruoc.push(U(rang ? 'M -1.04 0.1 C -1.1 -0.66 -0.6 -1.08 0 -1.08 C 0.62 -1.08 1.1 -0.64 1.04 0.04 L 0.86 -0.34 L 0.6 -0.54 L 0.3 -0.64 L 0 -0.7 L -0.3 -0.64 L -0.6 -0.5 L -0.84 -0.26 Z' : 'M -1.04 0.1 C -1.1 -0.66 -0.6 -1.08 0 -1.08 C 0.62 -1.08 1.1 -0.64 1.04 0.04 C 0.7 -0.62 0.1 -0.76 -0.3 -0.64 C -0.7 -0.54 -0.94 -0.22 -1.04 0.1 Z', c, 'mf'));
  }

  // ---- mặt (đơn vị R, tâm đầu)
  const ey = h === 'A' ? 0.06 : h === 'B' ? 0.02 : -0.04; // độ cao mắt
  const ex = h === 'A' ? 0.34 : h === 'B' ? 0.36 : 0.3; // nửa khoảng cách hai mắt
  const mat = (side: -1 | 1, i: 0 | 1) => {
    const cx = nx / R + side * ex * (side === 1 ? 1 - yaw * 0.12 : 1) + E.nhin[0] * 0.05;
    const cy = ey + E.nhin[1] * 0.05;
    const [rx, ry] = h === 'A' ? [0.11, 0.155] : h === 'B' ? [0.085, 0.13] : [0.115, 0.115];
    const big = E.mat === 'to' ? 1.3 : 1;
    if (E.mat === 'cuoi') {
      return <path key={`m${i}`} d={`M ${f2(cx - rx * 1.3)} ${f2(cy + ry * 0.35)} Q ${f2(cx)} ${f2(cy - ry * 1.4)} ${f2(cx + rx * 1.3)} ${f2(cy + ry * 0.35)}`} fill="none" stroke={mau.ky} strokeWidth={h === 'B' ? 0.075 : 0.085} strokeLinecap="round" />;
    }
    return <path key={`m${i}`} d={eyePath(cx, cy, rx * big, ry * big, E.mi[i])} fill={mau.ky} />;
  };
  const may = (side: -1 | 1, i: 0 | 1) => {
    const [ang, dy] = E.may[i];
    const cx = nx / R + side * ex * (side === 1 ? 1 - yaw * 0.12 : 1);
    const cy = ey - (h === 'A' ? 0.36 : 0.32) + dy * 2;
    const w = h === 'A' ? 0.3 : 0.26;
    const rot = side === -1 ? -ang : ang;
    if (h === 'B') {
      // nét cọ mực: đầu trong đậm, đuôi ngoài thon
      const inner = -side;
      return (
        <path key={`b${i}`} transform={`translate(${f2(cx)} ${f2(cy)}) rotate(${rot})`} d={`M ${f2(inner * w * 0.5)} -0.035 Q 0 -0.06 ${f2(-inner * w * 0.55)} 0.01 Q 0 0.0 ${f2(inner * w * 0.5)} 0.04 Z`} fill={mau.may} />
      );
    }
    return <line key={`b${i}`} transform={`translate(${f2(cx)} ${f2(cy)}) rotate(${rot})`} x1={-w / 2} y1={0} x2={w / 2} y2={0} stroke={mau.may} strokeWidth={h === 'A' ? 0.085 : 0.07} strokeLinecap="round" />;
  };
  const mieng = (() => {
    const mx = nx / R + 0.04 + (E.mieng === 'thang' ? 0.08 : 0);
    const my = h === 'A' ? 0.5 : h === 'B' ? 0.46 : 0.38;
    const w = 0.24;
    const sw = h === 'C' ? 0.065 : 0.07;
    const st = { fill: 'none', stroke: mau.mieng, strokeWidth: sw, strokeLinecap: 'round' as const };
    const t = `translate(${f2(mx)} ${f2(my)})`;
    switch (E.mieng) {
      case 'thang':
        return <path transform={t} d={`M ${-w * 0.4} 0.01 L ${w * 0.4} -0.02`} {...st} />;
      case 'cuoiNhe':
        return <path transform={t} d={`M ${-w / 2} 0 Q 0 ${w * 0.38} ${w / 2} 0`} {...st} />;
      case 'cuoiTo':
        return <path transform={t} d={`M ${-w * 0.72} -0.02 L ${w * 0.72} -0.02 Q ${w * 0.7} ${w * 0.95} 0 ${w * 0.95} Q ${-w * 0.7} ${w * 0.95} ${-w * 0.72} -0.02 Z`} fill={mau.mieng} />;
      case 'meo':
        return <path transform={t} d={`M ${-w / 2} ${w * 0.22} Q 0 ${-w * 0.25} ${w / 2} ${w * 0.22}`} {...st} />;
      case 'o':
        return <ellipse transform={t} cx={0} cy={0.05} rx={w * 0.3} ry={w * 0.42} fill={mau.mieng} />;
      case 'nhech':
        return <path transform={t} d={`M ${-w * 0.55} 0.02 Q ${w * 0.05} ${w * 0.3} ${w * 0.62} ${-w * 0.22}`} {...st} />;
      case 'song':
        return <path transform={t} d={`M ${-w / 2} 0 q ${w / 8} ${-w * 0.16} ${w / 4} 0 t ${w / 4} 0 t ${w / 4} 0 t ${w / 4} 0`} {...st} />;
    }
  })();
  const ria = ai === 'coach' ? <path d={`M ${f2(nx / R - 0.17)} 0.4 Q ${f2(nx / R + 0.04)} 0.26 ${f2(nx / R + 0.25)} 0.4 Q ${f2(nx / R + 0.04)} 0.36 ${f2(nx / R - 0.17)} 0.4 Z`} fill={h === 'C' ? V.kyC : mau.toc} stroke={h === 'C' ? V.kyC : mau.toc} strokeWidth={0.06} strokeLinejoin="round" /> : null;
  const mat0 = bong ? null : (
    <g transform={`translate(0 ${f2(hc)}) scale(${f2(R)})`}>
      {may(-1, 0)}
      {may(1, 1)}
      {mat(-1, 0)}
      {mat(1, 1)}
      {ria}
      {mieng}
    </g>
  );

  const dau = (
    <g transform={`rotate(${D.tilt} 0 ${f2(sh)})`}>
      {tocSau.length ? <TocM>{tocSau}</TocM> : null}
      <M>
        {dauHinh}
        {h !== 'B' && !bong ? <g opacity={h === 'A' ? 0.45 : 0.6}>{React.cloneElement(dauHinh, { fill: `url(#nvSang${s})` })}</g> : null}
      </M>
      {tocTruoc.length ? hIn === 'D' ? <TocM>{tocTruoc}</TocM> : giay && !bong ? <M>{tocTruoc}</M> : <g>{tocTruoc}</g> : null}
      {mat0}
    </g>
  );

  const ngoiGhe = D.ngoi ? (
    <g>
      <rect x={-16} y={hip + dc * 0.5} width={30} height={-hip - dc * 0.5} fill={mixHex(ghe, '#000000', 0.25)} />
      <rect x={-18} y={hip + dc * 0.5} width={34} height={5} rx={1.5} fill={ghe} />
    </g>
  ) : null;

  const vatAo = D.ngoi && V.dai ? (
    <M>
      <path d={`M ${f2(-V.gau / 2)} ${f2(hip - 8)} Q ${f2(kF[0] * 0.5)} ${f2(hip - 5)} ${f2(kF[0] + 2)} ${f2(kF[1] - dc * 0.8)} Q ${f2(kF[0] + 5)} ${f2(kF[1] + dc)} ${f2(kF[0] - 1)} ${f2(kF[1] + dc * 2.2)} L ${f2(-V.gau / 2)} ${f2(hip + 8)} Z`} fill={V.ao} />
      <path d={`M ${f2(-V.gau / 2)} ${f2(hip - 8)} Q ${f2(kF[0] * 0.5)} ${f2(hip - 5)} ${f2(kF[0] + 2)} ${f2(kF[1] - dc * 0.8)} Q ${f2(kF[0] + 5)} ${f2(kF[1] + dc)} ${f2(kF[0] - 1)} ${f2(kF[1] + dc * 2.2)} L ${f2(-V.gau / 2)} ${f2(hip + 8)} Z`} fill={`url(#${giay ? 'nvGap' : 'nvSang'}${s})`} />
    </M>
  ) : null;
  const tong = (
    <g>
      {ngoiGhe}
      {chan(hF, kF, aFt, D.rotF ?? 0, true, 'lf')}
      {chan(hB, kB, aBt, D.rotB ?? 0, false, 'lb')}
      <g transform={`rotate(${D.lean} 0 ${f2(hip)})`}>
        {!D.truoc ? tay(sF, eF, wF, true, 'af') : null}
        {ao}
        {vatAo}
        {dau}
        {D.truoc ? tay(sF, eF, wF, true, 'af') : null}
        {tay(sB, eB, wB, false, 'ab')}
      </g>
    </g>
  );

  return (
    <g transform={`translate(${f2(x)} ${f2(y)}) scale(${f2(k * f)} ${f2(k)})`}>
      {!bong ? <ellipse cx={4} cy={0.5} rx={30 * V.day} ry={4.5} fill="url(#nvBongSan)" /> : null}
      <g filter={bong ? 'url(#nvDen)' : giay ? 'url(#nvCatGiay)' : undefined}>{tong}</g>
    </g>
  );
};

// ------------------------------------------------------------------ các trang xem
const Tieude: React.FC<{ h: Huong; trang: string; nen?: string }> = ({ h, trang, nen = '#2A1E2E' }) => (
  <g>
    <text x={48} y={66} fontFamily={FONT} fontWeight={800} fontSize={40} fill={nen}>{HUONG_TEN[h]}</text>
    <text x={1872} y={66} textAnchor="end" fontFamily={FONT} fontWeight={600} fontSize={30} fill={nen} opacity={0.7}>{trang}</text>
  </g>
);

const NEN = { A: ['#F6EEDF', '#E9D8BE'], B: ['#EFE6D2', '#DCCBAA'], C: ['#F2EEE8', '#DED6CC'], D: ['#F6EEDF', '#E9D8BE'] } as const;
const Nen: React.FC<{ h: Huong; san?: number }> = ({ h, san = 1000 }) => (
  <g>
    <defs>
      <linearGradient id={`nen${h}`} x1={0} y1={0} x2={0} y2={1}>
        <stop offset={0} stopColor={NEN[h][0]} />
        <stop offset={1} stopColor={NEN[h][1]} />
      </linearGradient>
    </defs>
    <rect width={1920} height={1080} fill={`url(#nen${h})`} />
    <rect y={san} width={1920} height={1080 - san} fill={mixHex(NEN[h][1], '#7A5A40', 0.25)} />
  </g>
);

const AI4: Ai[] = ['you', 'friend', 'coach', 'mom'];

const TrangDan: React.FC<{ h: Huong; bong?: boolean }> = ({ h, bong }) => {
  const san = 960;
  const k = 4.0;
  const xs = [440, 800, 1170, 1530];
  const bcs: BieuCam[] = ['thuong', 'vui', 'nghi', 'thuong'];
  return (
    <g>
      <Nen h={h} san={san} />
      {[50, 100, 150].map((cm) => (
        <g key={cm} opacity={0.35}>
          <line x1={150} x2={1800} y1={san - cm * k} y2={san - cm * k} stroke="#6A5040" strokeWidth={1.5} strokeDasharray="6 10" />
          <text x={140} y={san - cm * k + 8} textAnchor="end" fontFamily={FONT} fontSize={22} fill="#6A5040">{cm} cm</text>
        </g>
      ))}
      {AI4.map((ai, i) => (
        <NvThu key={ai} h={h} ai={ai} x={xs[i]} y={san} k={k} bc={bcs[i]} f={i < 2 ? 1 : -1} yaw={0.35} bong={bong} />
      ))}
      {AI4.map((ai, i) => (
        <text key={ai} x={xs[i]} y={san + 62} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={28} fill="#2A1E2E">{DAN[ai].ten}</text>
      ))}
      <Tieude h={h} trang={bong ? 'Thử bóng đen: nhận ra ai là ai?' : 'Dàn nhân vật (đầu ≈ 20 % chiều cao)'} />
    </g>
  );
};

const BC6: [BieuCam, string][] = [['vui', 'Vui'], ['lo', 'Lo'], ['buon', 'Buồn'], ['ngac', 'Ngạc nhiên'], ['nghi', 'Nghi ngờ'], ['noiDoi', 'Nói dối tự tin']];
const TrangBieuCam: React.FC<{ h: Huong }> = ({ h }) => {
  const cw = 600;
  const ch = 450;
  return (
    <g>
      <Nen h={h} san={1080} />
      {BC6.map(([bc, ten], i) => {
        const c = i % 3;
        const r = Math.floor(i / 3);
        const x0 = 30 + c * (cw + 30);
        const y0 = 110 + r * (ch + 20);
        const k = 4.6;
        const id = `o${h}${i}`;
        return (
          <g key={bc}>
            <clipPath id={id}>
              <rect x={x0} y={y0} width={cw} height={ch} rx={18} />
            </clipPath>
            <rect x={x0} y={y0} width={cw} height={ch} rx={18} fill={mixHex(NEN[h][0], '#FFFFFF', 0.4)} />
            <g clipPath={`url(#${id})`}>
              <NvThu h={h} ai="you" x={x0 + cw / 2 - 10} y={y0 + 105 + 156 * k} k={k} bc={bc} tt={bc as TuThe} f={1} yaw={0.3} />
            </g>
            <rect x={x0 + 16} y={y0 + ch - 58} width={ten.length * 17 + 40} height={44} rx={10} fill="#2A1E2E" opacity={0.82} />
            <text x={x0 + 36} y={y0 + ch - 27} fontFamily={FONT} fontWeight={700} fontSize={26} fill="#FFF3DE">{ten}</text>
          </g>
        );
      })}
      <Tieude h={h} trang='6 biểu cảm của "you" (mặt + dáng)' />
    </g>
  );
};

const TT4: [TuThe, string][] = [['dung', 'Đứng'], ['buoc', 'Bước'], ['chi', 'Chỉ tay'], ['ngoi', 'Ngồi']];
const HANG2: [Ai, TuThe, BieuCam][] = [['coach', 'dung', 'nghi'], ['friend', 'buoc', 'vui'], ['coach', 'chi', 'thuong'], ['mom', 'ngoi', 'thuong']];
const TrangTuThe: React.FC<{ h: Huong }> = ({ h }) => {
  const cw = 450;
  return (
    <g>
      <Nen h={h} san={1080} />
      {[0, 1].map((r) => {
        const san = r === 0 ? 560 : 1040;
        return (
          <g key={r}>
            <rect x={0} y={san} width={1920} height={8} fill={mixHex(NEN[h][1], '#7A5A40', 0.35)} opacity={0.6} />
            {TT4.map(([tt, ten], c) => {
              const x = 60 + c * (cw + 20) + cw / 2 - 20;
              const [ai, tt2, bc] = r === 0 ? (['you', tt, tt === 'chi' ? 'nghi' : tt === 'buoc' ? 'vui' : 'thuong'] as [Ai, TuThe, BieuCam]) : HANG2[c];
              const k = r === 0 ? 2.6 : 2.25;
              return (
                <g key={c}>
                  <NvThu h={h} ai={ai} x={x} y={san} k={k} bc={bc} tt={tt2} f={1} yaw={0.4} />
                  {r === 0 ? <text x={x + 10} y={san + 44} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={28} fill="#2A1E2E">{ten}</text> : null}
                </g>
              );
            })}
          </g>
        );
      })}
      <Tieude h={h} trang="4 tư thế: đứng · bước · chỉ tay · ngồi" />
    </g>
  );
};

const TrangHanhLang: React.FC<{ h: Huong; t: number }> = ({ h, t }) => {
  const mY = hallMark(0.4, 0.76);
  const mF = hallMark(0.6, 0.76);
  const mC = hallMark(0.8, 0.6);
  const mM = hallMark(0.18, 0.56);
  const z = 4.0 / mY.k; // "you" cao ≈ 620 px, bằng người toàn thân trong khung awaken (6oZ 06:27 ≈ 650 px)
  const cam: Cam = clampCam({ x: (mY.x + mF.x) / 2 + 10, y: mY.y - 455 / z, z }, HANH_LANG.bounds);
  return (
    <g>
      <HanhLangBack cam={cam} t={t} />
      <Layer cam={cam}>
        <NvThu h={h} ai="mom" x={mM.x} y={mM.y} k={mM.k} bc="thuong" f={1} yaw={0.3} sang={1} />
        <NvThu h={h} ai="coach" x={mC.x} y={mC.y} k={mC.k} bc="nghi" tt="noiDoi" f={-1} yaw={0.4} sang={1} />
        <NvThu h={h} ai="you" x={mY.x} y={mY.y} k={mY.k} bc="lo" tt="lo" f={1} yaw={0.4} sang={1} />
        <NvThu h={h} ai="friend" x={mF.x} y={mF.y} k={mF.k} bc="vui" tt="dung" f={-1} yaw={0.4} sang={1} />
      </Layer>
      <HanhLangFront cam={cam} t={t} noFg />
      <rect x={30} y={24} width={(HUONG_TEN[h].length + 18) * 15.6 + 44} height={58} rx={12} fill="#1A1430" opacity={0.6} />
      <text x={52} y={64} fontFamily={FONT} fontWeight={700} fontSize={30} fill="#FFF3DE">{HUONG_TEN[h]} · trong hành lang</text>
    </g>
  );
};

const HUONG3: Huong[] = ['A', 'B', 'C', 'D'];
const XemTaoHinh3Huong: React.FC = () => {
  const fr = useCurrentFrame();
  const h = HUONG3[Math.min(HUONG3.length - 1, Math.floor(fr / 5))];
  const p = fr % 5;
  return (
    <ShotFrame>
      <DefsTaoHinh />
      {p === 0 ? <TrangDan h={h} /> : p === 1 ? <TrangBieuCam h={h} /> : p === 2 ? <TrangTuThe h={h} /> : p === 3 ? <TrangDan h={h} bong /> : <TrangHanhLang h={h} t={60} />}
    </ShotFrame>
  );
};
export default XemTaoHinh3Huong;
