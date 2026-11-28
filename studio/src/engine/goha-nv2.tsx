import React from 'react';
import { basePose, joints, turnWidth, limbSpread, type Limb } from './rig';
import { clamp, lerp, backOut } from './anim';
import { NV, type NvLook, type NvName } from './goha-cast';
import {
  mix, darken, lighten, autoBlink, asBody, asFace, CastShadow, EdgeRim, Symbols, TAG_LIFT_CM,
  type Body, type FaceP, type NvProps, type nvPoints,
} from './goha-nv';
import { veToc, TOC_CAO } from './goha-nv2-toc';
import { AO_CPD, LIGHT_CPD } from './mau-ca-phe-dem';

// Nhân vật 2D mới của Goha (hướng A·B anh chọn 06/11/2026): đầu màu da một khối, mặt 3–4 ký hiệu (mắt hạt đậu, mày nét,
// miệng nhỏ), không nét viền, tay chân que, bàn tay chấm tròn, giày khối, áo phẳng có sáng tối, viền sáng ấm phía đèn;
// tóc và mũ là giấy cắt (mép răng cưa, vân giấy, đổ bóng ngắn lên trán). Đầu ≈ 20 % chiều cao (luật học từ
// plans/reports/tao-hinh-awaken-soi-ky-261106.md). Bản thử ba hướng: nv-thu-3-huong.tsx.
//
// Cùng API với Nv (goha-nv.tsx) để cảnh cũ đổi sang chỉ bằng cách đổi tên component: who, x, floor, pxPerCm, cm, face,
// body, yaw, facing, t, alive, blink, talk, gaze, light, sym, symAt, shadow, sil, seat, zoom. Biểu cảm (FaceP, EXPR,
// faceTrack), tư thế (Body, POSE, poseTrack, walkBody) và ánh sáng (LIGHT) dùng chung với Nv; chỉ phần vẽ khác.
// Đơn vị: cm của chiều cao thiết kế; khung hông y hướng xuống, hông ở 0,0.

type P = { x: number; y: number };
const f2 = (n: number) => n.toFixed(2);

// ------------------------------------------------------------------ tỉ lệ thân (cm)
export type Dang2 = { dau: number; vai: number; gau: number; chan: number; tay: number; day: number; dai: number };

/** Bốn vai chính lấy đúng số đo bản thử anh duyệt; chân và tay tính theo tỉ lệ chiều cao (mẹ cao 160 cm ở đầu phim). */
const CHINH: Record<string, { dau: number; vai: number; gau: number; chanR: number; tayR: number; day: number; dai?: number }> = {
  you: { dau: 32, vai: 30, gau: 28, chanR: 70 / 156, tayR: 58 / 156, day: 1 },
  friend: { dau: 33, vai: 34, gau: 31, chanR: 80 / 172, tayR: 65 / 172, day: 1.05 },
  coach: { dau: 34, vai: 42, gau: 36, chanR: 84 / 183, tayR: 71 / 183, day: 1.14 },
  mom: { dau: 31, vai: 28, gau: 40, chanR: 66 / 151, tayR: 56 / 151, day: 0.95, dai: 30 },
};

export const dangOf = (L: NvLook): Dang2 => {
  const o = CHINH[L.key];
  if (o) return { dau: o.dau, vai: o.vai, gau: o.gau, chan: L.cm * o.chanR, tay: L.cm * o.tayR, day: o.day, dai: o.dai ?? 0 };
  return {
    dau: Math.round(0.1 * L.cm + 16),
    vai: L.build.shoulder * 0.72,
    gau: L.build.hip * 0.68,
    chan: L.cm * 0.455,
    tay: L.cm * 0.375,
    day: L.build.limb / 9,
    dai: L.topStyle === 'coat' ? 26 : 0,
  };
};

/** Gọi bằng tên thì mặc áo bảng Cà phê đêm (anh chọn 06/11/2026); truyền NvLook thì vẽ đúng màu được truyền. */
const lookOf = (w: NvName | NvLook): NvLook => (typeof w === 'string' ? { ...NV[w], ...(AO_CPD[w] ?? {}) } : w);
const kOf = (L: NvLook, pxPerCm: number, cm?: number) => pxPerCm * ((cm ?? L.cm) / L.cm);

// ------------------------------------------------------------------ dồn trọng tâm
/**
 * Đứng thẳng hai chân đều nhau trông như cọc: khi đứng (không ngồi, chân gần thẳng) dồn trọng tâm sang chân gần máy,
 * chân xa chùng gối, hông và vai nghiêng ngược nhau, đầu nghiêng nhẹ; còn sống thì đung đưa rất chậm.
 */
const donTrongTam = (b: Body, t: number, alive: number, seed: number): Body => {
  const dung = b.sit < 0.2 && Math.abs(b.legL.a) < 12 && Math.abs(b.legR.a) < 12 && Math.abs(b.legL.b) < 10 && Math.abs(b.legR.b) < 10;
  if (!dung) return b;
  const w = Math.sin(t / 130 + seed) * alive;
  return {
    ...b,
    // rig.BODY0 cho hai chân chụm vào nhau (hợp hông rộng của bản cũ); thân mới hông hẹp nên tách bàn chân ra:
    // chân gần (R) chịu lực, thẳng; chân xa (L) nghỉ, gối chùng
    // độ dạng chân lấy theo tư thế (đứng 3°, chống nạnh 8°), luôn mở ra ngoài
    legL: { a: -(Math.abs(b.legL.a) + Math.abs(b.legR.a)) * 0.3 - 2, b: 7 },
    legR: { a: (Math.abs(b.legL.a) + Math.abs(b.legR.a)) * 0.3 + 2, b: 0 },
    tilt: b.tilt - 1.6 + w * 0.7,
    headTilt: b.headTilt + 2.4 - w * 0.6,
  };
};

// ------------------------------------------------------------------ bộ xương
const rad = (d: number) => (d * Math.PI) / 180;
const rot = (p: P, deg: number): P => ({ x: p.x * Math.cos(rad(deg)) - p.y * Math.sin(rad(deg)), y: p.x * Math.sin(rad(deg)) + p.y * Math.cos(rad(deg)) });
const unit = (a: P, b: P): P => {
  const d = Math.hypot(b.x - a.x, b.y - a.y) || 1;
  return { x: (b.x - a.x) / d, y: (b.y - a.y) / d };
};
type Chi = { root: P; mid: P; end: P };

/** Khớp tay chân trong khung hông (cm, y xuống), hướng lấy từ rig.joints() như Nv cũ, độ dài theo tỉ lệ mới. */
const xuong = (G: Dang2, cm: number, body: Body) => {
  const sit = clamp(body.sit);
  const sl = (l: Limb): Limb => ({ a: lerp(l.a, 86 * body.yaw, sit), b: lerp(l.b, -86 * body.yaw, sit) });
  const j = joints({ ...basePose, tilt: body.tilt, headTilt: body.headTilt, armL: body.armL, armR: body.armR, legL: sl(body.legL), legR: sl(body.legR), yaw: body.yaw, squash: body.squash, sway: body.sway, facing: 1 });
  const sp = limbSpread(body.yaw);
  const kw = turnWidth(body.yaw);
  const gH = 6.2 * G.day;
  const than = cm - G.dau - G.chan - gH * 0.8; // vai → hông
  const dtT = 7 * G.day;
  const shY = -than + 3 - body.shrug * 3;
  const tay = (o: Chi, s: 1 | -1): Chi => {
    const root = rot({ x: s * (G.vai / 2 - dtT * 0.5) * sp * kw + body.yaw * 3, y: shY }, body.tilt);
    const d1 = unit(o.root, o.mid);
    const d2 = unit(o.mid, o.end);
    const mid = { x: root.x + d1.x * G.tay * 0.5, y: root.y + d1.y * G.tay * 0.5 };
    return { root, mid, end: { x: mid.x + d2.x * G.tay * 0.5, y: mid.y + d2.y * G.tay * 0.5 } };
  };
  const chan = (o: Chi, s: 1 | -1): Chi => {
    const root = { x: s * (G.gau * 0.12 + 2) * sp, y: 0 };
    const d1 = unit(o.root, o.mid);
    const d2 = unit(o.mid, o.end);
    const th = G.chan * 0.5 * (1 - 0.8 * sit * (1 - body.yaw));
    const mid = { x: root.x + d1.x * th + s * sit * (1 - body.yaw) * 2, y: root.y + d1.y * th };
    return { root, mid, end: { x: mid.x + d2.x * G.chan * 0.5, y: mid.y + d2.y * G.chan * 0.5 } };
  };
  const R = G.dau / 2;
  const dau = rot({ x: body.yaw * 2, y: -than - R + 2 + body.shrug * 2.5 + Math.max(0, body.nod) * 1.5 }, body.tilt);
  return { armL: tay(j.armL, -1), armR: tay(j.armR, 1), legL: chan(j.legL, -1), legR: chan(j.legR, 1), dau, than, gH, shY };
};
type Xuong = ReturnType<typeof xuong>;

/** Hông cao bao nhiêu trên sàn: đứng thì bằng chân + đế giày; ngồi thì ở mặt ghế `seat` hoặc để bàn chân chạm sàn. */
const hongCao = (G: Dang2, body: Body, sk: Xuong, seat?: number) => {
  const dung = G.chan + sk.gH * 0.8;
  if (body.sit <= 0) return dung + body.bob;
  const san = Math.max(sk.legL.end.y, sk.legR.end.y) + sk.gH * 0.8;
  return lerp(dung, seat ?? san, clamp(body.sit)) + body.bob;
};

const bodyOf = (p: Pick<NvProps, 'body' | 'yaw'>): Body => {
  const b = asBody(p.body ?? 'stand');
  return p.yaw !== undefined ? { ...b, yaw: clamp(p.yaw) } : b;
};

/** Chỗ đỉnh sọ, đỉnh tóc, tâm đầu, hai bàn tay trên màn hình (treo nhãn, gắn đạo cụ). Cùng dạng với nvPoints. */
export const nv2Points = (p: Pick<NvProps, 'who' | 'x' | 'floor' | 'pxPerCm' | 'cm' | 'body' | 'yaw' | 'facing' | 'seat'>): ReturnType<typeof nvPoints> => {
  const L = lookOf(p.who);
  const G = dangOf(L);
  const body = bodyOf(p);
  const k = kOf(L, p.pxPerCm, p.cm);
  const fc = p.facing ?? 1;
  const sk = xuong(G, L.cm, body);
  const hip = hongCao(G, body, sk, p.seat);
  const w = (q: P): P => ({ x: p.x + fc * q.x * k * (1 + 0.5 * body.squash), y: p.floor + (q.y - hip) * k * (1 - body.squash) });
  const R = G.dau / 2;
  return {
    k,
    skull: w({ x: sk.dau.x, y: sk.dau.y - R }),
    hairTop: w({ x: sk.dau.x, y: sk.dau.y - R * (1 + (TOC_CAO[L.hairStyle] ?? 0.05)) }),
    headCentre: w(sk.dau),
    handL: w(sk.armL.end),
    handR: w(sk.armR.end),
    feet: { x: p.x, y: p.floor },
  };
};

/** Mỗi khung người đi được bao nhiêu cm ở nhịp `rate` (pha mỗi khung, như walkBody), để bàn chân không trượt.
 * Như walkCmPerFrame của Nv nhưng theo chiều dài chân của thân mới. */
export const walkCmPerFrame2 = (who: NvName | NvLook, rate = 0.3): number => (0.94 * dangOf(lookOf(who)).chan * rate) / Math.PI;

/** Chỗ treo nhãn chiều cao, như tagSpot của Nv: mọi nhãn trong khung thẳng hàng theo đỉnh sọ. */
export const tagSpot2 = (p: Pick<NvProps, 'who' | 'x' | 'floor' | 'pxPerCm' | 'cm' | 'body' | 'yaw' | 'facing' | 'seat'>, gap = 14) => {
  const pt = nv2Points(p);
  const lead = TAG_LIFT_CM * p.pxPerCm + gap;
  return { x: pt.skull.x, y: pt.skull.y - lead, lead };
};

// ------------------------------------------------------------------ mặt
const KY = '#2A1A16'; // mắt
const MIENG = '#6A2A22';

const eyePath = (cx: number, cy: number, rx: number, ry: number, lid: number) => {
  if (lid <= 0.001) return `M ${f2(cx - rx)} ${f2(cy)} A ${f2(rx)} ${f2(ry)} 0 1 0 ${f2(cx + rx)} ${f2(cy)} A ${f2(rx)} ${f2(ry)} 0 1 0 ${f2(cx - rx)} ${f2(cy)} Z`;
  const y0 = cy - ry + 2 * ry * Math.min(lid, 0.9);
  const x0 = rx * Math.sqrt(Math.max(0, 1 - ((y0 - cy) / ry) ** 2));
  return `M ${f2(cx - x0)} ${f2(y0)} L ${f2(cx + x0)} ${f2(y0)} A ${f2(rx)} ${f2(ry)} 0 ${y0 < cy ? 1 : 0} 1 ${f2(cx - x0)} ${f2(y0)} Z`;
};

type MatProps = { L: NvLook; F: FaceP; blink: number; yaw: number; nod: number; t: number; tc: (c: string) => string };

/** Mặt theo các số của FaceP, vẽ trong đơn vị bán kính đầu (tâm 0,0): mắt hạt đậu, mày nét, miệng nhỏ. */
export const Mat: React.FC<MatProps> = ({ L, F, blink, yaw, nod, t, tc }) => {
  const nx = yaw * 0.2;
  const ey = 0.06 + nod * 0.08;
  const ex = 0.34;
  const ky = tc(KY);
  const may = tc(L.hairStyle === 'balding' ? darken(L.hair, 0.2) : L.hair);
  const eyeK = L.eye ?? 1;
  const out: React.ReactNode[] = [];
  ([-1, 1] as const).forEach((side, i) => {
    const vis = side === -1 ? clamp((0.92 - yaw) / 0.16) : 1;
    if (vis <= 0) return;
    const cx = nx + side * ex * (side === 1 ? 1 - yaw * 0.12 : 1 - yaw * 0.3) + F.gx * 0.05;
    const cy = ey + F.gy * 0.05;
    const big = (1 + 0.3 * F.wide) * (0.86 + 0.14 * F.pupil) * eyeK;
    const rx = 0.11 * big * (side === -1 ? 1 - yaw * 0.25 : 1);
    const ry = 0.155 * big;
    const lid = clamp(Math.max(F.lid + side * F.lidSkew, blink));
    // mày: nâng, nghiêng (đầu trong nhếch lên khi tilt > 0), chau vào giữa
    const up = side === -1 ? F.browL : F.browR;
    const ti = side === -1 ? F.tiltL : F.tiltR;
    const bx = cx - side * F.squeeze * 0.05;
    const by = ey - 0.36 - up * 0.08 + F.squeeze * 0.02;
    const ang = side * ti * 22 - side * F.squeeze * 8; // đầu trong của mày nhếch lên khi tilt > 0
    out.push(<line key={`b${i}`} transform={`translate(${f2(bx)} ${f2(by)}) rotate(${f2(ang)})`} x1={-0.15} y1={0} x2={0.15} y2={0} stroke={may} strokeWidth={0.085} strokeLinecap="round" opacity={vis} />);
    if (lid > 0.88) {
      out.push(<path key={`m${i}`} d={`M ${f2(cx - rx * 1.2)} ${f2(cy + ry * 0.2)} Q ${f2(cx)} ${f2(cy + ry * 0.55)} ${f2(cx + rx * 1.2)} ${f2(cy + ry * 0.2)}`} fill="none" stroke={ky} strokeWidth={0.07} strokeLinecap="round" opacity={vis} />);
    } else if (F.low > 0.5) {
      out.push(<path key={`m${i}`} d={`M ${f2(cx - rx * 1.3)} ${f2(cy + ry * 0.35)} Q ${f2(cx)} ${f2(cy - ry * 1.4)} ${f2(cx + rx * 1.3)} ${f2(cy + ry * 0.35)}`} fill="none" stroke={ky} strokeWidth={0.085} strokeLinecap="round" opacity={vis} />);
    } else {
      out.push(<path key={`m${i}`} d={eyePath(cx, cy, rx, ry, lid)} fill={ky} opacity={vis} />);
      if (L.lashes && lid < 0.6) out.push(<line key={`l${i}`} x1={cx + side * rx * 0.8} y1={cy - ry * 0.6} x2={cx + side * rx * 1.55} y2={cy - ry * 1.05} stroke={ky} strokeWidth={0.05} strokeLinecap="round" opacity={vis} />);
    }
    if (F.tear > 0.05) out.push(<path key={`n${i}`} d={`M ${f2(cx)} ${f2(cy + ry + 0.02)} q 0.07 ${f2(0.18 * F.tear)} 0 ${f2(0.26 * F.tear)} q -0.07 ${f2(-0.08 * F.tear)} 0 ${f2(-0.26 * F.tear)} Z`} fill="#8FD3FF" opacity={0.9 * vis} />);
    if (F.blush > 0.05) out.push(<ellipse key={`h${i}`} cx={cx + side * 0.06} cy={0.36} rx={0.15} ry={0.07} fill={tc(L.cheek)} opacity={0.42 * F.blush * vis} />);
  });
  if (L.freckles) [[-0.5, 0.3], [-0.42, 0.36], [-0.56, 0.38], [0.48, 0.3], [0.56, 0.36], [0.42, 0.37]].forEach(([u, v], i) => out.push(<circle key={`fr${i}`} cx={nx + u} cy={v} r={0.022} fill={darken(tc(L.skin), 0.3)} opacity={u < 0 ? clamp((0.92 - yaw) / 0.16) * 0.8 : 0.8} />));
  if (L.mole) out.push(<circle key="mole" cx={nx + L.mole[0] * 0.7} cy={L.mole[1] * 0.6} r={0.03} fill={darken(tc(L.skin), 0.5)} />);
  if (L.specs) {
    const g = darken(tc(L.top), 0.5);
    out.push(
      <g key="sp" fill="none" stroke={g} strokeWidth={0.045} opacity={0.9}>
        <circle cx={nx - ex * (1 - yaw * 0.3)} cy={ey} r={0.17} opacity={clamp((0.92 - yaw) / 0.16)} />
        <circle cx={nx + ex * (1 - yaw * 0.12)} cy={ey} r={0.17} />
        <line x1={nx - 0.17} y1={ey - 0.02} x2={nx + 0.17} y2={ey - 0.02} />
      </g>,
    );
  }
  // miệng
  const mx = nx + 0.04;
  const my = 0.5 + nod * 0.06;
  const w = 0.24 * F.width * (1 - F.press * 0.25);
  const sk = F.skew * 0.06;
  const mc = tc(MIENG);
  if (F.round > 0.5 && F.open > 0.2) {
    out.push(<ellipse key="mo" cx={mx} cy={my + 0.05} rx={w * 0.32} ry={0.05 + F.open * 0.08} fill={mc} />);
  } else if (F.open > 0.12) {
    const d = 0.04 + F.open * 0.16; // độ mở
    const cv = F.curve * 0.05;
    const top = `M ${f2(mx - w * 0.7)} ${f2(my - cv + sk)} Q ${f2(mx)} ${f2(my + cv * 0.5)} ${f2(mx + w * 0.7)} ${f2(my - cv - sk)}`;
    const bot = ` Q ${f2(mx + w * 0.6)} ${f2(my + d + cv)} ${f2(mx)} ${f2(my + d + Math.max(0, cv))} Q ${f2(mx - w * 0.6)} ${f2(my + d + cv)} ${f2(mx - w * 0.7)} ${f2(my - cv + sk)} Z`;
    out.push(<path key="mo" d={top + bot} fill={mc} />);
    if (F.teeth > 0.3) out.push(<path key="rang" d={`${top} L ${f2(mx + w * 0.62)} ${f2(my - cv - sk + 0.035)} Q ${f2(mx)} ${f2(my + cv * 0.5 + 0.04)} ${f2(mx - w * 0.62)} ${f2(my - cv + sk + 0.035)} Z`} fill="#FFFDF8" />);
  } else {
    const sw = 0.07 * (1 + F.press * 0.4);
    if (F.wobble > 0.3) {
      const ph = Math.sin(t * 0.9) * 0.012 * F.wobble;
      out.push(<path key="mo" d={`M ${f2(mx - w / 2)} ${f2(my + sk)} q ${f2(w / 8)} ${f2(-0.04 - ph)} ${f2(w / 4)} 0 t ${f2(w / 4)} 0 t ${f2(w / 4)} 0 t ${f2(w / 4)} 0`} fill="none" stroke={mc} strokeWidth={sw} strokeLinecap="round" />);
    } else {
      const cv = F.curve * w * 0.4;
      out.push(<path key="mo" d={`M ${f2(mx - w / 2)} ${f2(my + sk - cv * 0.3)} Q ${f2(mx)} ${f2(my + cv)} ${f2(mx + w / 2)} ${f2(my - sk - cv * 0.3)}`} fill="none" stroke={mc} strokeWidth={sw} strokeLinecap="round" />);
    }
  }
  if (L.mustache) out.push(<path key="ria" d={`M ${f2(nx - 0.17)} 0.4 Q ${f2(nx + 0.04)} 0.26 ${f2(nx + 0.25)} 0.4 Q ${f2(nx + 0.04)} 0.36 ${f2(nx - 0.17)} 0.4 Z`} fill={tc(L.hair)} stroke={tc(L.hair)} strokeWidth={0.06} strokeLinejoin="round" />);
  if (F.sweat > 0.1) out.push(<path key="mh" d={`M 0.86 -0.5 q 0.09 ${f2(0.16 * F.sweat)} 0 ${f2(0.22 * F.sweat)} q -0.09 -0.06 0 ${f2(-0.22 * F.sweat)} Z`} fill="#BFE6FF" opacity={0.95} />);
  return <g>{out}</g>;
};

// ------------------------------------------------------------------ thân áo
const torsoPath = (top: number, hem: number, w1: number, w2: number, r = 9) =>
  `M ${f2(-w1 / 2)} ${f2(top + r)} Q ${f2(-w1 / 2)} ${f2(top)} ${f2(-w1 / 2 + r)} ${f2(top)} L ${f2(w1 / 2 - r)} ${f2(top)} Q ${f2(w1 / 2)} ${f2(top)} ${f2(w1 / 2)} ${f2(top + r)} ` +
  `L ${f2(w2 / 2)} ${f2(hem - 2)} Q ${f2(w2 / 2)} ${f2(hem)} ${f2(w2 / 2 - 2)} ${f2(hem)} L ${f2(-w2 / 2 + 2)} ${f2(hem)} Q ${f2(-w2 / 2)} ${f2(hem)} ${f2(-w2 / 2)} ${f2(hem - 2)} Z`;

type AoProps = { L: NvLook; G: Dang2; sh: number; hem: number; kw: number; tc: (c: string) => string; sil?: string; shade: string; sit: number };

/** Áo theo kiểu (topStyle) với chi tiết riêng: dây mũ, khoá, sọc, hàng cúc, ve áo, tạp dề, còi. */
const Ao: React.FC<AoProps> = ({ L, G, sh, hem, kw, tc, sil, shade, sit }) => {
  const ao = tc(L.top);
  const vien = tc(L.trim);
  const vai = G.vai * kw;
  const gau = G.gau * kw;
  const p = torsoPath(sh, hem, vai, gau);
  const toi = (t: number) => mix(ao, '#20101A', t);
  const ct: React.ReactNode[] = [];
  if (!sil) {
    switch (L.topStyle) {
      case 'hoodie':
        ct.push(<line key="d1" x1={-4 * kw} y1={sh + 3} x2={-4.6 * kw} y2={sh + 13} stroke={vien} strokeWidth={1.2} strokeLinecap="round" />);
        ct.push(<line key="d2" x1={3 * kw} y1={sh + 3} x2={3.4 * kw} y2={sh + 12} stroke={vien} strokeWidth={1.2} strokeLinecap="round" />);
        ct.push(<path key="tui" d={`M ${f2(-gau * 0.3)} ${f2(hem - 4)} L ${f2(-gau * 0.26)} ${f2(hem - 15)} L ${f2(gau * 0.26)} ${f2(hem - 15)} L ${f2(gau * 0.3)} ${f2(hem - 4)} Z`} fill={toi(0.14)} />);
        break;
      case 'jacket':
        ct.push(<line key="k" x1={kw} y1={sh + 2} x2={kw} y2={hem} stroke={vien} strokeWidth={1.1} />);
        ct.push(<path key="c" d={`M ${f2(-7 * kw)} ${f2(sh)} L ${f2(kw)} ${f2(sh + 7)} L ${f2(9 * kw)} ${f2(sh)} Z`} fill={mix(ao, '#FFFFFF', 0.25)} />);
        ct.push(<rect key="g" x={-gau / 2} y={hem - 5} width={gau} height={5} rx={2} fill={toi(0.22)} />);
        break;
      case 'track':
        ct.push(<line key="k" x1={0.5 * kw} y1={sh} x2={0.5 * kw} y2={hem} stroke={vien} strokeWidth={1.2} />);
        ct.push(<line key="s1" x1={-vai / 2 + 2.5} y1={sh + 9} x2={-gau / 2 + 2} y2={hem - 1} stroke={vien} strokeWidth={1.4} />);
        ct.push(<line key="s2" x1={vai / 2 - 2.5} y1={sh + 9} x2={gau / 2 - 2} y2={hem - 1} stroke={vien} strokeWidth={1.4} />);
        ct.push(<rect key="co" x={-8 * kw} y={sh - 1} width={17 * kw} height={4.5} rx={2} fill={toi(0.28)} />);
        break;
      case 'cardigan':
        ct.push(<path key="t" d={`M ${f2(-5 * kw)} ${f2(sh)} L ${f2(6 * kw)} ${f2(sh)} L ${f2(3 * kw)} ${f2(Math.min(hem - 4, sh + 44))} L ${f2(-2 * kw)} ${f2(Math.min(hem - 4, sh + 44))} Z`} fill={vien} />);
        [0, 1, 2].forEach((i) => ct.push(<circle key={`n${i}`} cx={-4.2 * kw + i * 0.25} cy={sh + 9 + i * 9} r={1} fill={mix(ao, '#FFFFFF', 0.45)} />));
        break;
      case 'tee':
      case 'jersey':
        ct.push(<path key="co" d={`M ${f2(-6 * kw)} ${f2(sh)} Q ${f2(0)} ${f2(sh + 6)} ${f2(6 * kw)} ${f2(sh)}`} fill="none" stroke={vien} strokeWidth={1.4} />);
        if (L.topStyle === 'jersey') ct.push(<text key="so" x={0} y={sh + 24} textAnchor="middle" fontFamily="Be Vietnam Pro, sans-serif" fontWeight={800} fontSize={13 * kw} fill={vien}>7</text>);
        break;
      case 'stripeTee':
        for (let i = 0; i < 5; i++) ct.push(<rect key={`s${i}`} x={-gau / 2 - 2} y={sh + 8 + i * 8} width={vai + 4} height={3} fill={vien} opacity={0.9} />);
        break;
      case 'checked':
        for (let i = 0; i < 4; i++) ct.push(<rect key={`h${i}`} x={-gau / 2 - 2} y={sh + 6 + i * 11} width={vai + 4} height={2.4} fill={vien} opacity={0.55} />);
        for (let i = -2; i <= 2; i++) ct.push(<rect key={`v${i}`} x={i * 7 * kw - 1.2} y={sh} width={2.4} height={hem - sh} fill={vien} opacity={0.45} />);
        break;
      case 'suit':
        ct.push(<path key="so" d={`M ${f2(-5 * kw)} ${f2(sh)} L ${f2(5 * kw)} ${f2(sh)} L ${f2(0)} ${f2(sh + 24)} Z`} fill="#F4F1EA" />);
        ct.push(<path key="ca" d={`M ${f2(-1.2)} ${f2(sh + 3)} L ${f2(1.2)} ${f2(sh + 3)} L ${f2(1.8)} ${f2(sh + 20)} L ${f2(0)} ${f2(sh + 23)} L ${f2(-1.8)} ${f2(sh + 20)} Z`} fill={vien} />);
        ct.push(<path key="ve1" d={`M ${f2(-5 * kw)} ${f2(sh)} L ${f2(-9 * kw)} ${f2(sh + 10)} L ${f2(-1)} ${f2(sh + 26)} Z`} fill={toi(0.2)} />);
        ct.push(<path key="ve2" d={`M ${f2(5 * kw)} ${f2(sh)} L ${f2(9 * kw)} ${f2(sh + 10)} L ${f2(1)} ${f2(sh + 26)} Z`} fill={toi(0.2)} />);
        break;
      case 'coat':
        ct.push(<line key="k" x1={kw} y1={sh + 4} x2={kw} y2={hem} stroke={toi(0.25)} strokeWidth={1} />);
        ct.push(<path key="c" d={`M ${f2(-6 * kw)} ${f2(sh)} L ${f2(kw)} ${f2(sh + 9)} L ${f2(8 * kw)} ${f2(sh)} Z`} fill={vien} />);
        [0, 1, 2].forEach((i) => ct.push(<circle key={`n${i}`} cx={3 * kw} cy={sh + 14 + i * 12} r={1.1} fill={toi(0.35)} />));
        break;
      case 'sweater':
        ct.push(<rect key="g" x={-gau / 2} y={hem - 5} width={gau} height={5} rx={2} fill={toi(0.18)} />);
        for (let i = -3; i <= 3; i++) ct.push(<line key={`r${i}`} x1={i * gau * 0.14} y1={hem - 5} x2={i * gau * 0.14} y2={hem} stroke={toi(0.3)} strokeWidth={0.6} />);
        ct.push(<path key="co" d={`M ${f2(-6 * kw)} ${f2(sh)} Q 0 ${f2(sh + 5)} ${f2(6 * kw)} ${f2(sh)}`} fill="none" stroke={toi(0.25)} strokeWidth={2} />);
        break;
    }
    if (L.apron) {
      const day = Math.min(hem - 2, sh + 58);
      ct.push(<path key="tapde" d={`M ${f2(-vai * 0.26)} ${f2(sh + 16)} L ${f2(vai * 0.26)} ${f2(sh + 16)} L ${f2(vai * 0.3)} ${f2(day)} Q 0 ${f2(day + 2)} ${f2(-vai * 0.3)} ${f2(day)} Z`} fill={tc(L.apron)} />);
      ct.push(<line key="dai" x1={-vai * 0.42} y1={sh + 30} x2={vai * 0.42} y2={sh + 30} stroke={mix(tc(L.apron), '#000000', 0.18)} strokeWidth={1.2} />);
    }
    if (L.whistle) {
      ct.push(<path key="day" d={`M ${f2(-6 * kw)} ${f2(sh + 1)} L ${f2(kw)} ${f2(sh + 17)} L ${f2(7 * kw)} ${f2(sh + 1)}`} fill="none" stroke="#E8E6E0" strokeWidth={0.7} />);
      ct.push(<rect key="coi" x={-1.5 * kw} y={sh + 16} width={5 * kw} height={3.4} rx={1.4} fill="#D4D8DE" />);
    }
  }
  return (
    <g>
      {L.topStyle === 'hoodie' && !sil ? <ellipse cx={-2} cy={sh + 1.5} rx={vai * 0.36} ry={5} fill={toi(0.25)} /> : null}
      <path d={p} fill={sil ?? ao} />
      {!sil ? <path d={p} fill={`url(#${shade})`} /> : null}
      {ct}
    </g>
  );
};

// ------------------------------------------------------------------ component
export const Nv2: React.FC<NvProps> = (props) => {
  const { x, floor, pxPerCm, cm, facing = 1, t = 0, alive = 1, light = LIGHT_CPD, shadow = 0.22, sil, sym, symAt = 0, zoom = 1 } = props;
  const L = lookOf(props.who);
  const G = dangOf(L);
  const uid = 'n2' + React.useId().replace(/[^a-zA-Z0-9]/g, '');
  const seed = L.key.length * 7 + L.cm;
  const body = donTrongTam(bodyOf(props), t, alive, seed);
  const F = { ...asFace(props.face ?? 'neutral') };
  if (props.gaze) {
    F.gx = props.gaze[0];
    F.gy = props.gaze[1];
  }
  if (props.talk) F.open = Math.max(F.open, props.talk + F.open * 0.5);
  const blink = props.blink ?? (alive > 0 ? autoBlink(t, seed) : 0);
  const k = kOf(L, pxPerCm, cm);
  const R = G.dau / 2;
  const sk = xuong(G, L.cm, body);
  const kw = turnWidth(body.yaw);
  const y = body.yaw;
  const breath = Math.sin((t / 96) * Math.PI * 2) * alive;
  const swayAll = body.sway + Math.sin(t * 0.07 + seed) * 2.2 * alive;
  const lf = (light.from ?? -1) * facing; // phía đèn trong toạ độ trong
  const tc = (c: string) => (sil ? sil : light.tint ? mix(c, light.tint, light.tintO ?? 0.15) : c);
  const skin = tc(L.skin);
  const ngan = L.topStyle === 'tee' || L.topStyle === 'jersey' || L.topStyle === 'stripeTee';
  const dc = 5.4 * G.day;
  const dtT = 7 * G.day;
  const dtD = 5 * G.day;
  const rTay = 3.7 * G.day;
  const gH = sk.gH;
  const gL = 18 * G.day;
  const quan = tc(L.bottom);
  const xaT = (c: string) => mix(c, '#20101A', 0.2);

  // ---- bọc mảnh: viền sáng phía đèn (A); tóc: giấy cắt (B)
  const vien = light.rim !== null && !sil;
  const M: React.FC<{ children: React.ReactNode }> = ({ children }) => (vien ? <g filter={`url(#${uid}v)`}>{children}</g> : <g>{children}</g>);
  const TocM: React.FC<{ children: React.ReactNode }> = ({ children }) =>
    sil ? <g>{children}</g> : (
      <g filter={`url(#${uid}cg)`}>
        <g filter={`url(#${uid}lop)`}>{children}</g>
      </g>
    );

  // ---- chân
  const chan = (o: Chi, xa: boolean, key: string) => {
    const a2 = Math.atan2(o.end.x - o.mid.x, o.end.y - o.mid.y) * (180 / Math.PI);
    const r = a2 < -15 ? -(a2 + 15) * 0.75 : a2 > 20 ? -(a2 - 20) * 0.3 : 0;
    const len = gL * (0.55 + 0.45 * y);
    const x0 = o.end.x - 4.5 - (1 - y) * len * 0.22;
    const an = o.end;
    const giay = xa ? mix(tc(L.shoe), '#000000', 0.15) : tc(L.shoe);
    const shorts = L.topStyle === 'jersey';
    const ong = shorts ? `${f2(o.root.x)},${f2(o.root.y)} ${f2(lerp(o.root.x, o.mid.x, 0.55))},${f2(lerp(o.root.y, o.mid.y, 0.55))}` : '';
    return (
      <M key={key}>
        <polyline points={`${f2(o.root.x)},${f2(o.root.y)} ${f2(o.mid.x)},${f2(o.mid.y)} ${f2(an.x)},${f2(an.y)}`} fill="none" stroke={shorts ? (xa ? mix(skin, '#000000', 0.12) : skin) : xa ? xaT(quan) : quan} strokeWidth={shorts ? dc * 0.8 : dc} strokeLinecap="round" strokeLinejoin="round" />
        {shorts ? <polyline points={ong} fill="none" stroke={xa ? xaT(quan) : quan} strokeWidth={dc * 1.5} strokeLinecap="butt" /> : null}
        <g transform={`rotate(${f2(r)} ${f2(an.x)} ${f2(an.y)})`}>
          <path d={`M ${f2(x0)} ${f2(an.y + gH * 0.8)} L ${f2(x0)} ${f2(an.y - gH * 0.15)} Q ${f2(x0)} ${f2(an.y - gH * 0.3)} ${f2(x0 + 6.5)} ${f2(an.y - gH * 0.25)} Q ${f2(x0 + len)} ${f2(an.y - gH * 0.05)} ${f2(x0 + len)} ${f2(an.y + gH * 0.5)} L ${f2(x0 + len)} ${f2(an.y + gH * 0.8)} Z`} fill={giay} />
          {!sil ? <rect x={x0} y={an.y + gH * 0.62} width={len} height={gH * 0.18} fill={mix(giay, '#000000', 0.35)} opacity={0.6} /> : null}
        </g>
      </M>
    );
  };

  // ---- tay
  const tay = (o: Chi, xa: boolean, hand: Body['handL'], key: string) => {
    const ao = xa ? xaT(tc(L.top)) : tc(L.top);
    const da = xa ? mix(skin, '#000000', 0.12) : skin;
    const d2 = unit(o.mid, o.end);
    return (
      <M key={key}>
        <line x1={o.root.x} y1={o.root.y} x2={o.mid.x} y2={o.mid.y} stroke={ao} strokeWidth={dtT} strokeLinecap="round" />
        <line x1={o.mid.x} y1={o.mid.y} x2={o.end.x} y2={o.end.y} stroke={ngan ? da : xa ? ao : mix(ao, '#20101A', 0.08)} strokeWidth={ngan ? dtD * 0.85 : dtD} strokeLinecap="round" />
        {L.topStyle === 'track' && !sil ? <line x1={o.root.x - 1.6} y1={o.root.y} x2={o.mid.x - 1.6} y2={o.mid.y} stroke={tc(L.trim)} strokeWidth={1.1} opacity={0.9} /> : null}
        <circle cx={o.end.x} cy={o.end.y} r={hand === 'fist' ? rTay * 0.92 : rTay} fill={da} />
        {hand === 'point' ? <line x1={o.end.x} y1={o.end.y} x2={o.end.x + d2.x * rTay * 2} y2={o.end.y + d2.y * rTay * 2} stroke={da} strokeWidth={rTay * 0.9} strokeLinecap="round" /> : null}
      </M>
    );
  };

  // ---- đầu
  const toc = veToc(L.hairStyle, R, { toc: tc(L.hair), acc: tc(L.acc ?? '#24345A'), da: skin, nut: tc('#F2B632') }, swayAll * 0.5);
  const dauHinh = <ellipse cx={0} cy={0} rx={R * 0.97} ry={R * 1.03} fill={skin} />;
  const nod = body.nod;
  const dau = (
    <g transform={`translate(${f2(sk.dau.x)} ${f2(sk.dau.y + breath * 0.25)}) rotate(${f2(body.tilt + body.headTilt)} 0 ${f2(R)})`}>
      {toc.sau.length ? <TocM>{toc.sau}</TocM> : null}
      <M>
        {dauHinh}
        {!sil ? <g opacity={0.45}>{React.cloneElement(dauHinh, { fill: `url(#${uid}s)` })}</g> : null}
      </M>
      {toc.truoc.length ? <TocM>{toc.truoc}</TocM> : null}
      {!sil ? (
        <g transform={`scale(${f2(R)})`}>
          <Mat L={L} F={F} blink={blink} yaw={y} nod={nod} t={t} tc={tc} />
        </g>
      ) : null}
    </g>
  );

  // ---- thân
  const sh = -sk.than;
  const hem = 7 + (body.sit > 0.5 ? 4 : G.dai);
  const than = (
    <g transform={`rotate(${f2(body.tilt)} 0 0) translate(0 ${f2(-breath * 0.3)})`}>
      <M>
        <Ao L={L} G={G} sh={sh} hem={hem} kw={kw} tc={tc} sil={sil} shade={`${uid}s`} sit={body.sit} />
      </M>
    </g>
  );
  // áo dài phủ đùi khi ngồi (mẹ, áo khoác dài)
  const kneeF = sk.legR.mid;
  const vatAo = body.sit > 0.5 && G.dai ? (
    <M>
      <path d={`M ${f2(-G.gau * kw / 2)} -8 Q ${f2(kneeF.x * 0.5)} -5 ${f2(kneeF.x + 2)} ${f2(kneeF.y - dc * 0.8)} Q ${f2(kneeF.x + 5)} ${f2(kneeF.y + dc)} ${f2(kneeF.x - 1)} ${f2(kneeF.y + dc * 2.2)} L ${f2(-G.gau * kw / 2)} 8 Z`} fill={sil ?? tc(L.top)} />
    </M>
  ) : null;

  // ---- thứ tự vẽ: chân xa, tay xa, thân, tay gần, đầu, tay giơ trước mặt
  const xaL = y >= 0.3;
  const quaMat = (o: Chi) => o.end.y < sk.dau.y + R * 0.6 && Math.abs(o.end.x - sk.dau.x) < R * 1.1;
  const cheo = (l: Limb) => l.a + l.b < -30;
  const sau: React.ReactNode[] = [];
  const truoc: React.ReactNode[] = [];
  const tren: React.ReactNode[] = [];
  const dat = (node: React.ReactNode, o: Chi, l: Limb, gan: boolean) => {
    if (quaMat(o)) tren.push(node);
    else if (cheo(l) || gan) truoc.push(node);
    else sau.push(node);
  };
  dat(tay(sk.armL, xaL, body.handL, 'aL'), sk.armL, body.armL, !xaL);
  dat(tay(sk.armR, false, body.handR, 'aR'), sk.armR, body.armR, true);

  const shadowRx = (G.gau * 0.62 + 8) * k;
  const g = (
    <g transform={`translate(${f2(x)} ${f2(floor)}) scale(${f2(facing * k)} ${f2(k)})`}>
      <g transform={`scale(${f2(1 + 0.5 * body.squash)} ${f2(1 - body.squash)}) translate(0 ${f2(-hongCao(G, body, sk, props.seat))})`}>
        {chan(sk.legL, xaL, 'lL')}
        {chan(sk.legR, false, 'lR')}
        {sau}
        {than}
        {vatAo}
        {truoc}
        {dau}
        {tren}
      </g>
    </g>
  );

  const shade = light.shade ?? 0.5;
  const toiC = light.shadeTint ?? '#1A0E20';
  const pop = sym && sym.length ? backOut(clamp((t - symAt) / 6)) : 0;
  return (
    <g>
      <defs>
        <linearGradient id={`${uid}s`} x1={lf < 0 ? 0 : 1} y1={0} x2={lf < 0 ? 1 : 0} y2={0}>
          <stop offset={0} stopColor={lighten(light.rim ?? '#FFF6E0', 0.3)} stopOpacity={0.26} />
          <stop offset={0.45} stopColor="#FFF6E0" stopOpacity={0} />
          <stop offset={0.62} stopColor={toiC} stopOpacity={0} />
          <stop offset={1} stopColor={toiC} stopOpacity={0.6 * shade} />
        </linearGradient>
        <filter id={`${uid}v`} x="-20%" y="-10%" width="140%" height="120%" colorInterpolationFilters="sRGB">
          <feFlood floodColor={light.rim ?? '#FFE0AA'} floodOpacity={light.rimO ?? 0.8} result="c" />
          <feComposite in="c" in2="SourceAlpha" operator="in" result="r" />
          <feOffset in="r" dx={lf * 0.9 * (light.rimW ?? 1)} dy={-0.35} result="ro" />
          <feMerge>
            <feMergeNode in="ro" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
        <filter id={`${uid}lop`} x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
          <feDropShadow dx={-lf * 0.9} dy={1.1} stdDeviation={0.35} floodColor="#2A1606" floodOpacity={0.42} />
        </filter>
        <filter id={`${uid}cg`} x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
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
      </defs>
      {light.halo && !sil ? (
        <g>
          <radialGradient id={`${uid}halo`}>
            <stop offset="0" stopColor={light.halo} stopOpacity={light.haloO ?? 0.25} />
            <stop offset="1" stopColor={light.halo} stopOpacity={0} />
          </radialGradient>
          <ellipse cx={x} cy={floor - L.cm * k * 0.62} rx={L.cm * k * 0.62} ry={L.cm * k * 0.66} fill={`url(#${uid}halo)`} />
        </g>
      ) : null}
      {shadow > 0 && !sil && !light.cast ? <ellipse cx={x + y * facing * 3 * k} cy={floor + 1.5 * k} rx={shadowRx} ry={shadowRx * 0.16} fill="#1a0f22" opacity={shadow} /> : null}
      {shadow > 0 && !sil && light.cast ? <CastShadow uid={uid} light={light} x={x} floor={floor + 1.5 * k} rx={shadowRx} h={L.cm * k} o={shadow / 0.22} /> : null}
      {light.edge && !sil ? <EdgeRim uid={uid} light={light} zoom={zoom}>{g}</EdgeRim> : g}
      {sym && sym.length && !sil ? <Symbols kinds={sym} pop={pop} t={t} at={nv2Points({ ...props, cm })} k={k} hw={R * 1.6} hh={R * 1.6} facing={facing} /> : null}
    </g>
  );
};
