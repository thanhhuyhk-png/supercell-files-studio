import React from 'react';
import type { HairStyle } from './goha-cast';

// Tóc giấy cắt của nhân vật 2D mới (goha-nv2.tsx, hướng A·B anh chọn 06/11/2026): mỗi kiểu tóc là vài mảnh giấy
// mép răng cưa, toạ độ theo bán kính đầu R (tâm đầu 0,0, y xuống; đỉnh sọ -1, cằm +1, mắt ≈ 0.06, mày ≈ -0.3).
// Mái tóc không được che mày (mày gánh cảm xúc): mép mái ở giữa trán không thấp hơn -0.45.
// Gốc hình dáng: you, friend, coach, mom lấy từ bản thử nv-thu-3-huong.tsx (hướng D); các kiểu còn lại vẽ mới cùng ngôn ngữ.

export type TocMau = {
  toc: string; // màu tóc
  acc: string; // phụ kiện (mũ, ghim, dây buộc, băng đô)
  da: string; // màu da (đỉnh hói)
  nut: string; // nút mũ
};

export type TocVe = { sau: React.ReactNode[]; truoc: React.ReactNode[] };

const f2 = (n: number) => n.toFixed(3);

/** Mép răng cưa (kéo cắt giấy) trên một cung bán kính R: từ góc a0 tới a1 (độ, 0 = phải, 90 = xuống). */
export const cungRang = (R: number, a0: number, a1: number, n: number, sau: number) => {
  let d = '';
  for (let i = 0; i <= n; i++) {
    const a = ((a0 + ((a1 - a0) * i) / n) * Math.PI) / 180;
    const r = i % 2 === 0 ? R : R + sau;
    d += `${i === 0 ? 'M' : 'L'} ${f2(Math.cos(a) * r)} ${f2(Math.sin(a) * r)} `;
  }
  return d;
};

/** Một mảnh tóc trong đơn vị R quanh tâm đầu. */
const manh = (key: string, d: string, fill: string, R: number, dx = 0, dy = 0) => (
  <path key={key} d={d} fill={fill} transform={`translate(${f2(dx * R)} ${f2(dy * R)}) scale(${f2(R)})`} />
);

// vỏ sọ chung: nửa trên đầu, phần dưới là đường mái do từng kiểu tự nối
const SO = 'M -1.06 0.0 C -1.12 -0.62 -0.62 -1.1 0 -1.1 C 0.62 -1.1 1.12 -0.62 1.06 0.0';

/**
 * Tóc theo kiểu. `sway` (độ) làm phần lủng lẳng (chỏm, đuôi ngựa) đung đưa; `f` là hướng nhìn đã lật về toạ độ trong
 * (+1 = mặt nhìn về +x), để đuôi tóc luôn ở sau gáy.
 */
export const veToc = (kieu: HairStyle, R: number, m: TocMau, sway: number): TocVe => {
  const sau: React.ReactNode[] = [];
  const truoc: React.ReactNode[] = [];
  const c = m.toc;
  switch (kieu) {
    case 'sprout': {
      truoc.push(manh('f', `${SO} L 0.92 -0.44 L 0.76 -0.36 L 0.6 -0.64 L 0.38 -0.46 L 0.2 -0.7 L 0 -0.5 L -0.2 -0.72 L -0.4 -0.5 L -0.58 -0.66 L -0.78 -0.4 L -0.94 -0.52 Z`, c, R));
      // chỏm xoăn dấu hỏi: dấu riêng của "you" (anh chốt giữ)
      const s = R / 16;
      const cx = -R * 0.12;
      const cy = -R * 1.04;
      truoc.push(
        <g key="sp" transform={`rotate(${f2(sway * 1.6)} ${f2(cx)} ${f2(cy)})`}>
          <path d={`M ${f2(cx)} ${f2(cy + s)} C ${f2(cx + s)} ${f2(cy - 6 * s)} ${f2(cx + 8 * s)} ${f2(cy - 9 * s)} ${f2(cx + 7 * s)} ${f2(cy - 13.5 * s)} C ${f2(cx + 6 * s)} ${f2(cy - 17 * s)} ${f2(cx + 1.2 * s)} ${f2(cy - 16 * s)} ${f2(cx + 2 * s)} ${f2(cy - 12.8 * s)}`} fill="none" stroke={c} strokeWidth={2.6 * s} strokeLinecap="round" />
        </g>,
      );
      break;
    }
    case 'cloud': {
      sau.push(manh('cs', cungRang(1.18, 170, 370, 22, 0.14) + 'Z', c, R, 0, -0.12));
      truoc.push(manh('cf', 'M -0.98 -0.1 C -1.0 -0.9 -0.5 -1.18 0 -1.18 C 0.5 -1.18 1.0 -0.9 0.98 -0.1 L 0.86 -0.4 L 0.66 -0.36 L 0.5 -0.54 L 0.28 -0.48 L 0.12 -0.64 L -0.08 -0.5 L -0.26 -0.64 L -0.46 -0.48 L -0.64 -0.56 L -0.8 -0.36 Z', c, R));
      break;
    }
    case 'cap': {
      sau.push(<rect key="ts1" x={-R * 1.02} y={-R * 0.5} width={R * 0.2} height={R * 0.7} rx={R * 0.08} fill={c} />);
      sau.push(<rect key="ts2" x={R * 0.82} y={-R * 0.5} width={R * 0.2} height={R * 0.7} rx={R * 0.08} fill={c} />);
      truoc.push(manh('mu', 'M -1.06 -0.44 C -1.08 -1.0 -0.58 -1.2 0 -1.2 C 0.58 -1.2 1.08 -1.0 1.06 -0.44 Z', m.acc, R));
      truoc.push(manh('luoi', 'M 0.2 -0.5 L 1.5 -0.46 Q 1.62 -0.42 1.5 -0.32 L 0.2 -0.32 Z', mixDen(m.acc), R));
      truoc.push(<circle key="nut" cx={R * 0.3} cy={-R * 0.8} r={R * 0.13} fill={m.nut} />);
      break;
    }
    case 'bunPin': {
      sau.push(manh('ms', 'M -1.08 -0.3 C -1.2 0.3 -1.0 0.62 -0.7 0.66 L 0.74 0.66 C 1.0 0.62 1.2 0.3 1.08 -0.3 Z', c, R));
      sau.push(<circle key="bun" cx={-R * 0.42} cy={-R * 1.18} r={R * 0.42} fill={c} />);
      sau.push(<line key="pin" x1={-R * 1.0} y1={-R * 1.42} x2={R * 0.1} y2={-R * 0.95} stroke={m.acc} strokeWidth={R * 0.07} strokeLinecap="round" />);
      truoc.push(manh('mf', 'M -1.04 0.1 C -1.1 -0.66 -0.6 -1.08 0 -1.08 C 0.62 -1.08 1.1 -0.64 1.04 0.04 L 0.86 -0.34 L 0.6 -0.54 L 0.3 -0.64 L 0 -0.7 L -0.3 -0.64 L -0.6 -0.5 L -0.84 -0.26 Z', c, R));
      break;
    }
    case 'long': {
      sau.push(manh('ls', 'M -1.12 -0.4 C -1.2 0.4 -1.2 1.1 -1.12 1.6 L -0.92 1.48 L -0.74 1.62 L -0.52 1.46 L 0.52 1.46 L 0.74 1.62 L 0.92 1.48 L 1.12 1.6 C 1.2 1.1 1.2 0.4 1.12 -0.4 Z', c, R));
      truoc.push(manh('lf', 'M 0.02 -1.1 C -0.62 -1.1 -1.12 -0.64 -1.08 0.3 L -0.94 0.06 L -0.86 -0.22 L -0.7 -0.4 L -0.58 -0.56 L -0.36 -0.66 L -0.16 -0.8 L 0.02 -0.92 L 0.2 -0.8 L 0.4 -0.66 L 0.6 -0.56 L 0.72 -0.4 L 0.88 -0.22 L 0.96 0.06 L 1.08 0.3 C 1.12 -0.64 0.62 -1.1 0.02 -1.1 Z', c, R));
      break;
    }
    case 'sidePart': {
      truoc.push(manh('sp', 'M -1.06 -0.06 C -1.12 -0.7 -0.62 -1.14 0 -1.14 C 0.62 -1.14 1.1 -0.72 1.06 -0.12 L 0.94 -0.46 L 0.7 -0.52 L 0.44 -0.6 L 0.16 -0.62 L -0.12 -0.66 L -0.34 -0.7 L -0.3 -0.86 L -0.52 -0.66 L -0.74 -0.56 L -0.92 -0.36 Z', c, R));
      break;
    }
    case 'bob': {
      sau.push(manh('bs', 'M -1.16 -0.4 L -1.18 0.62 L -1.0 0.54 L -0.86 0.66 L -0.72 0.52 L 0.72 0.52 L 0.86 0.66 L 1.0 0.54 L 1.18 0.62 L 1.16 -0.4 Z', c, R));
      truoc.push(manh('bf', `${SO} L 1.0 -0.36 L 0.8 -0.46 L 0.6 -0.4 L 0.4 -0.5 L 0.2 -0.42 L 0 -0.52 L -0.2 -0.42 L -0.4 -0.5 L -0.6 -0.4 L -0.8 -0.46 L -1.0 -0.36 Z`, c, R));
      break;
    }
    case 'buzz': {
      truoc.push(manh('bz', 'M -1.02 -0.3 C -1.04 -0.86 -0.56 -1.08 0 -1.08 C 0.56 -1.08 1.04 -0.86 1.02 -0.3 L 0.9 -0.5 L 0.76 -0.5 L 0.62 -0.62 L 0.44 -0.62 L 0.28 -0.7 L 0.1 -0.68 L -0.1 -0.72 L -0.28 -0.68 L -0.46 -0.64 L -0.62 -0.62 L -0.78 -0.52 L -0.9 -0.5 Z', c, R));
      break;
    }
    case 'ponytail': {
      // đuôi ngựa sau gáy (phía -x), đung đưa theo sway
      sau.push(
        <g key="pt" transform={`rotate(${f2(-sway * 2)} ${f2(-R * 0.86)} ${f2(-R * 0.62)})`}>
          {manh('pt', 'M -0.78 -0.86 C -1.3 -0.9 -1.62 -0.4 -1.58 0.36 L -1.46 0.2 L -1.36 0.44 L -1.26 0.18 L -1.12 0.34 C -1.16 -0.2 -1.04 -0.5 -0.86 -0.52 Z', c, R)}
        </g>,
      );
      sau.push(<circle key="tie" cx={-R * 0.9} cy={-R * 0.7} r={R * 0.13} fill={m.acc} />);
      truoc.push(manh('pf', `${SO} L 0.94 -0.4 L 0.72 -0.5 L 0.5 -0.56 L 0.26 -0.62 L 0 -0.64 L -0.26 -0.62 L -0.5 -0.56 L -0.72 -0.5 L -0.94 -0.4 Z`, c, R));
      break;
    }
    case 'spiky': {
      truoc.push(manh('sk', 'M -1.04 -0.2 C -1.1 -0.6 -1.0 -0.86 -0.86 -1.0 L -1.0 -1.32 L -0.62 -1.14 L -0.56 -1.5 L -0.28 -1.2 L -0.08 -1.58 L 0.12 -1.2 L 0.4 -1.5 L 0.5 -1.12 L 0.86 -1.3 L 0.82 -0.98 C 1.0 -0.84 1.1 -0.6 1.04 -0.2 L 0.88 -0.46 L 0.66 -0.5 L 0.44 -0.62 L 0.2 -0.56 L 0 -0.66 L -0.22 -0.56 L -0.44 -0.62 L -0.66 -0.5 L -0.88 -0.46 Z', c, R));
      break;
    }
    case 'twinBuns': {
      for (const s of [-1, 1] as const) {
        sau.push(manh(`b${s}`, cungRang(0.32, 0, 360, 20, 0.07) + 'Z', c, R, s * 0.56, -1.04));
        sau.push(<rect key={`t${s}`} x={R * (s * 0.56 - 0.16)} y={-R * 0.78} width={R * 0.32} height={R * 0.12} rx={R * 0.05} fill={m.acc} />);
      }
      truoc.push(manh('tf', `${SO} L 0.92 -0.42 L 0.7 -0.5 L 0.5 -0.44 L 0.3 -0.56 L 0.1 -0.48 L -0.1 -0.58 L -0.3 -0.48 L -0.5 -0.56 L -0.7 -0.46 L -0.92 -0.42 Z`, c, R));
      break;
    }
    case 'balding': {
      // vòng tóc hình móng ngựa quanh gáy, đỉnh hói bóng
      sau.push(manh('hs', 'M -1.08 0.12 C -1.14 -0.3 -1.06 -0.6 -0.84 -0.74 L -0.7 -0.56 L -0.82 -0.4 L -0.76 -0.2 L -0.86 0.0 Z', c, R));
      sau.push(manh('hs2', 'M 1.08 0.12 C 1.14 -0.3 1.06 -0.6 0.84 -0.74 L 0.7 -0.56 L 0.82 -0.4 L 0.76 -0.2 L 0.86 0.0 Z', c, R));
      truoc.push(manh('h1', 'M -1.1 0.1 C -1.16 -0.3 -1.1 -0.58 -0.9 -0.72 L -0.86 -0.5 L -0.94 -0.32 L -0.88 -0.12 L -0.98 0.06 Z', c, R));
      truoc.push(manh('h2', 'M 1.1 0.1 C 1.16 -0.3 1.1 -0.58 0.9 -0.72 L 0.86 -0.5 L 0.94 -0.32 L 0.88 -0.12 L 0.98 0.06 Z', c, R));
      truoc.push(<ellipse key="bong" cx={-R * 0.28} cy={-R * 0.78} rx={R * 0.22} ry={R * 0.1} fill="#FFFFFF" opacity={0.35} transform={`rotate(-18 ${f2(-R * 0.28)} ${f2(-R * 0.78)})`} />);
      break;
    }
    case 'headband': {
      truoc.push(manh('hb', 'M -1.04 -0.3 C -1.08 -0.9 -0.58 -1.14 0 -1.14 C 0.58 -1.14 1.08 -0.9 1.04 -0.3 Z', c, R));
      truoc.push(manh('hbu', 'M -0.9 -0.92 L -0.74 -1.22 L -0.6 -1.0 L -0.4 -1.26 L -0.22 -1.06 L 0 -1.3 L 0.2 -1.06 L 0.4 -1.24 L 0.56 -1.0 L 0.76 -1.18 L 0.88 -0.92 Z', c, R));
      truoc.push(manh('band', 'M -1.07 -0.56 C -0.6 -0.74 0.6 -0.74 1.07 -0.56 L 1.06 -0.36 C 0.6 -0.52 -0.6 -0.52 -1.06 -0.36 Z', m.acc, R));
      break;
    }
    case 'tuft': {
      truoc.push(manh('tb', 'M -1.02 -0.34 C -1.04 -0.88 -0.56 -1.08 0 -1.08 C 0.56 -1.08 1.04 -0.88 1.02 -0.34 L 0.86 -0.54 L 0.62 -0.6 L 0.4 -0.7 L 0.14 -0.66 L -0.12 -0.72 L -0.36 -0.66 L -0.6 -0.62 L -0.86 -0.54 Z', c, R));
      truoc.push(
        <g key="tl" transform={`rotate(${f2(sway)} ${f2(R * 0.3)} ${f2(-R * 0.98)})`}>
          {manh('tl', 'M 0.06 -0.96 C 0.1 -1.3 0.4 -1.52 0.74 -1.42 L 0.58 -1.34 L 0.66 -1.26 L 0.5 -1.18 L 0.56 -1.08 L 0.42 -0.98 Z', c, R)}
        </g>,
      );
      break;
    }
  }
  return { sau, truoc };
};

/** Lưỡi trai: tối hơn màu mũ một chút. */
const mixDen = (hex: string) => {
  const n = parseInt(hex.replace('#', ''), 16);
  const k = 0.8;
  const r = Math.round(((n >> 16) & 255) * k);
  const g = Math.round(((n >> 8) & 255) * k);
  const b = Math.round((n & 255) * k);
  return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, '0')}`;
};

/** Phần tóc nhô trên đỉnh sọ, theo R (để treo nhãn chiều cao). */
export const TOC_CAO: Partial<Record<HairStyle, number>> = { sprout: 1.1, cloud: 0.32, cap: 0.2, bunPin: 0.6, spiky: 0.6, twinBuns: 0.42, headband: 0.3, tuft: 0.52, sidePart: 0.04, long: 0.0, bob: 0.0 };
