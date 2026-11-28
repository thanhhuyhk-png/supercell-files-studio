import React from 'react';
import { basePose, poseAt, walkPose, joints, turnWidth, limbSpread, type Limb, type Pose } from './rig';
import { clamp, lerp, easeInOut, easeOut, backOut, rnd } from './anim';
import { NV, legOf, type NvLook, type NvName, type HairStyle } from './goha-cast';

// Goha's 2D cast rig (SVG, for <ShotFrame>). One drawing for everyone, a costume per person (engine/goha-cast.ts).
// The look: a "bánh bao" head (flat-ish top, full cheeks low), big oval eyes with whites, a large brown iris and two
// glints, a heavy upper lid that slides, short thick rice-grain brows in the hair colour, a filled plum mouth with a pink
// tongue, a button nose, warm skin with a soft blush. Every block is outlined in a darker shade of its own colour, never
// black. A soft cel shade on the far side and a rim on the lit side come from the scene's light.
// Limb maths (angles, walk cycle, interpolation) is engine/rig.tsx, imported, never edited.
//
// Units: a look is drawn in cm of its design height. A scene places a person by the feet: x, floor (px) and pxPerCm.
// Everyone in one frame shares one pxPerCm, so the drawn heights keep the story's numbers.

type P = { x: number; y: number };

// ------------------------------------------------------------------ colour
const hexRgb = (c: string): [number, number, number] => {
  const h = c.replace('#', '');
  const f = h.length === 3 ? h.split('').map((x) => x + x).join('') : h;
  const n = parseInt(f, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};
/** Mixes two hex colours (t = 0 a, 1 b). */
export const mix = (a: string, b: string, t: number): string => {
  const A = hexRgb(a);
  const B = hexRgb(b);
  return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * clamp(t)).toString(16).padStart(2, '0')).join('');
};
/** Toward a warm plum dark (outlines are a darker shade of the block's own colour, never black). */
export const darken = (c: string, t: number): string => mix(c, '#2a1424', t);
export const lighten = (c: string, t: number): string => mix(c, '#fff8ec', t);

const INK_PLUM = '#7B2B3D'; // inside of the mouth
const TONGUE = '#F08A97';
const WHITE = '#FFFDF8';
const TEAR = '#8FD3FF';

// ------------------------------------------------------------------ the face
/** Every face is a set of numbers, so expressions blend frame by frame. */
export type FaceP = {
  lid: number; // upper lid 0 open .. 1 shut
  lidSkew: number; // + shuts the screen-right eye more
  low: number; // lower lid 0 .. 1 (smile crescent)
  wide: number; // 0 .. 1 eyes opened wide (shock)
  pupil: number; // iris size, 1 normal, 0.6 pinned
  browL: number; // raise -1 .. 1 (screen-left brow)
  browR: number;
  tiltL: number; // + inner end up (sad, worried), - inner end down (angry)
  tiltR: number;
  squeeze: number; // brows pulled together
  open: number; // mouth 0 .. 1
  curve: number; // -1 frown .. 1 smile
  width: number; // mouth width multiplier
  skew: number; // -1 .. 1 lopsided (+ right corner up)
  wobble: number; // trembling lips
  teeth: number; // 0 .. 1 upper teeth showing
  round: number; // 0 .. 1 round "O"
  press: number; // pressed lips
  blush: number; // extra blush 0 .. 1
  tear: number; // 0 .. 1
  sweat: number; // 0 .. 1
  gx: number; // gaze -1 .. 1 (screen)
  gy: number; // gaze -1 up .. 1 down
};

const F0: FaceP = {
  lid: 0, lidSkew: 0, low: 0, wide: 0, pupil: 1, browL: 0, browR: 0, tiltL: 0, tiltR: 0, squeeze: 0,
  open: 0, curve: 0.15, width: 1, skew: 0, wobble: 0, teeth: 0, round: 0, press: 0, blush: 0, tear: 0, sweat: 0, gx: 0, gy: 0,
};
const fx = (p: Partial<FaceP>): FaceP => ({ ...F0, ...p });
const br = (up: number, tilt: number) => ({ browL: up, browR: up, tiltL: tilt, tiltR: tilt });

export type ExprName =
  | 'neutral' | 'smile' | 'happy' | 'laugh' | 'smirk' | 'fakeSmile' | 'shock' | 'gasp' | 'worried' | 'sad' | 'cry'
  | 'guilty' | 'press' | 'angry' | 'tired' | 'tender' | 'doubt' | 'proud' | 'embarrassed' | 'determined' | 'brave' | 'blank';

/** The expressions (presets of FaceP). Vietnamese names are in EXPR_VI. */
export const EXPR: Record<ExprName, FaceP> = {
  neutral: fx({}),
  smile: fx({ low: 0.38, curve: 0.75, width: 1.05, blush: 0.2, ...br(0.15, 0) }),
  happy: fx({ low: 0.6, lid: 0.08, curve: 0.9, open: 0.45, width: 1.15, teeth: 0.6, blush: 0.35, ...br(0.4, 0.1) }),
  laugh: fx({ lid: 0.62, low: 1, curve: 1, open: 0.9, width: 1.3, teeth: 0.7, blush: 0.6, ...br(0.6, 0.2) }),
  smirk: fx({ lid: 0.28, lidSkew: -0.12, curve: 0.45, skew: 0.95, width: 0.95, browL: -0.25, browR: 0.6, tiltL: -0.35, tiltR: 0, gx: 0.35 }),
  fakeSmile: fx({ curve: 0.85, open: 0.32, width: 1.28, teeth: 1, wide: 0.12, ...br(0.45, 0.8), sweat: 0.7, pupil: 0.85 }),
  shock: fx({ wide: 1, pupil: 0.62, ...br(1, 0.25), open: 0.95, round: 0.6, width: 0.95, curve: -0.2, sweat: 0.4 }),
  gasp: fx({ wide: 0.55, pupil: 0.8, ...br(0.85, 0.45), open: 0.62, round: 1, width: 0.55, curve: 0 }),
  worried: fx({ wide: 0.15, ...br(0.4, 0.9), curve: -0.35, wobble: 0.5, width: 0.8, gx: -0.2 }),
  sad: fx({ lid: 0.4, gy: 0.4, ...br(0.12, 0.85), curve: -0.6, width: 0.85 }),
  cry: fx({ lid: 0.32, low: 0.3, ...br(0.35, 1), curve: -0.95, open: 0.55, wobble: 0.85, width: 1.15, tear: 1, blush: 0.6, teeth: 0.35 }),
  guilty: fx({ lid: 0.5, gx: -0.6, gy: 0.6, ...br(0.05, 0.65), curve: -0.2, width: 0.7, blush: 0.45 }),
  press: fx({ lid: 0.15, ...br(-0.15, 0.25), curve: -0.12, width: 0.72, press: 1 }),
  angry: fx({ lid: 0.18, ...br(-0.5, -0.95), squeeze: 1, curve: -0.55, open: 0.32, teeth: 1, width: 1.05 }),
  tired: fx({ lid: 0.62, ...br(-0.3, 0.3), curve: -0.05, width: 0.8, gy: 0.25 }),
  tender: fx({ lid: 0.3, low: 0.45, ...br(0.22, 0.5), curve: 0.6, width: 0.95, blush: 0.4, gy: 0.1 }),
  doubt: fx({ lid: 0.3, lidSkew: 0.28, browL: -0.5, browR: 0.8, tiltL: -0.55, tiltR: 0.1, curve: -0.15, skew: -0.6, width: 0.8, gx: 0.35 }),
  proud: fx({ lid: 0.62, low: 0.9, ...br(0.55, -0.1), curve: 0.85, width: 1.15, blush: 0.35 }),
  embarrassed: fx({ lid: 0.12, low: 0.3, ...br(0.35, 0.65), curve: 0.5, open: 0.2, teeth: 0.8, width: 1.1, blush: 1, gx: 0.65, gy: 0.3, sweat: 0.6 }),
  determined: fx({ lid: 0.2, ...br(-0.3, -0.5), squeeze: 0.5, curve: -0.05, press: 0.7, width: 0.85 }),
  brave: fx({ lid: 0.24, low: 0.35, ...br(0.25, 0.75), curve: 0.55, width: 0.95, gy: 0.15 }),
  blank: fx({ wide: 0.25, pupil: 0.72, ...br(0, 0), curve: 0, width: 0.7 }),
};

export const EXPR_VI: Record<ExprName, string> = {
  neutral: 'bình thường', smile: 'mỉm cười', happy: 'vui', laugh: 'cười lớn', smirk: 'cười lệch', fakeSmile: 'cười gượng',
  shock: 'sốc', gasp: 'há chữ O', worried: 'lo', sad: 'buồn', cry: 'mếu khóc', guilty: 'có lỗi', press: 'mím môi',
  angry: 'giận', tired: 'mệt', tender: 'dịu dàng', doubt: 'nghi ngờ', proud: 'tự hào', embarrassed: 'ngượng',
  determined: 'quyết tâm', brave: 'gượng cho con yên', blank: 'đơ',
};

export const asFace = (f: ExprName | Partial<FaceP>, base: FaceP = F0): FaceP => (typeof f === 'string' ? EXPR[f] : { ...base, ...f });

/** Blends two faces (t 0..1). */
export const faceMix = (a: ExprName | FaceP, b: ExprName | FaceP, t: number): FaceP => {
  const A = typeof a === 'string' ? EXPR[a] : a;
  const B = typeof b === 'string' ? EXPR[b] : b;
  const out = { ...A };
  (Object.keys(A) as (keyof FaceP)[]).forEach((k) => (out[k] = lerp(A[k], B[k], t)));
  return out;
};

/** A face over time: keys [frame, expression or tweak, blend frames (default 2)]. The change starts at its frame. */
export const faceTrack = (f: number, keys: [number, ExprName | Partial<FaceP>, number?][]): FaceP => {
  let cur = asFace(keys[0][1]);
  for (let i = 1; i < keys.length; i++) {
    const [k, e, len = 2] = keys[i];
    if (f < k) break;
    const next = asFace(e, cur);
    cur = faceMix(cur, next, easeOut(clamp((f - k) / Math.max(1, len))));
  }
  return cur;
};

/** A blink (0..1) for each frame in `at` (5 frames: half, shut, shut, shut, half). */
export const blinkAt = (t: number, at: number[], len = 5): number => {
  let v = 0;
  for (const a of at) {
    const d = t - a;
    if (d >= 0 && d < len) v = Math.max(v, d < 1 || d >= len - 1 ? 0.6 : 1);
  }
  return v;
};

/** The idle blink: one every 70-130 frames at a seeded rhythm. */
export const autoBlink = (t: number, seed = 1): number => {
  const at: number[] = [];
  let k = 12 + Math.floor(rnd(seed, 0) * 40);
  for (let i = 1; k < t + 10 && i < 400; i++) {
    at.push(k);
    k += 70 + Math.floor(rnd(seed, i) * 60);
  }
  return blinkAt(t, at.filter((a) => a > t - 8));
};

/** Mouth open while talking (0..0.6), syllable-like, inside the frame spans [from, to]. */
export const talkAt = (t: number, spans: [number, number][], seed = 3): number => {
  const s = spans.find(([a, b]) => t >= a && t < b);
  if (!s) return 0;
  const env = clamp((t - s[0]) / 3) * clamp((s[1] - t) / 3);
  const syl = Math.floor((t - s[0]) / 4.5);
  const ph = ((t - s[0]) % 4.5) / 4.5;
  return env * (0.22 + 0.38 * rnd(seed, syl)) * Math.sin(Math.PI * ph);
};

// ------------------------------------------------------------------ the body
export type Hand2 = 'open' | 'fist' | 'point';
/** The body in angles (engine/rig.tsx convention) plus a few 2D extras. */
export type Body = {
  tilt: number; // torso lean around the hips, deg (+ screen-right)
  headTilt: number; // head roll, deg
  armL: Limb;
  armR: Limb;
  legL: Limb;
  legR: Limb;
  yaw: number; // 0 front .. 0.5 three-quarter .. 1 profile (toward `facing`)
  squash: number; // + squash, - stretch (about the feet)
  sway: number; // loose things swing (hair, drawstrings), deg-ish
  handL: Hand2;
  handR: Hand2;
  shrug: number; // shoulders up 0..1
  bob: number; // whole body up (cm), jumps and walk bob
  nod: number; // head pitch: + looks down, - looks up
  sit: number; // 0 standing .. 1 seated (thighs forward; front view foreshortens them)
};

export const BODY0: Body = {
  tilt: 0, headTilt: 0, armL: { a: 8, b: -6 }, armR: { a: 8, b: -6 }, legL: { a: 3, b: 0 }, legR: { a: -3, b: 0 },
  yaw: 0, squash: 0, sway: 0, handL: 'open', handR: 'open', shrug: 0, bob: 0, nod: 0, sit: 0,
};

export type PoseName =
  | 'stand' | 'relaxed' | 'point' | 'pointUp' | 'facepalm' | 'coverMouth' | 'armsCrossed' | 'handsHips' | 'shrug' | 'wave'
  | 'handChest' | 'thinking' | 'cheer' | 'slump' | 'hold' | 'clasp' | 'headScratch' | 'reachOut' | 'fistPump' | 'hug'
  | 'sit' | 'sitTable' | 'sitSlump';

/** Postures as tweaks of BODY0 (front view; mirror with facing). */
export const POSE: Record<PoseName, Partial<Body>> = {
  stand: {},
  relaxed: { tilt: -2, headTilt: 3, armL: { a: 6, b: -14 }, armR: { a: 12, b: -2 }, legL: { a: 6, b: 0 }, legR: { a: -2, b: 0 } },
  point: { armR: { a: 98, b: -6 }, handR: 'point', armL: { a: 6, b: -10 }, tilt: 2 },
  pointUp: { armR: { a: 150, b: 12 }, handR: 'point', headTilt: -4, nod: -0.4 },
  facepalm: { armL: { a: 123, b: 114 }, armR: { a: 123, b: 114 }, handL: 'open', handR: 'open', nod: 0.35, shrug: 0.4 },
  coverMouth: { armR: { a: -80, b: 232 }, handR: 'open', shrug: 0.2 },
  armsCrossed: { armL: { a: 12, b: -112 }, armR: { a: 14, b: -116 }, handL: 'fist', handR: 'fist', tilt: -1, headTilt: -3 },
  handsHips: { armL: { a: 44, b: -86 }, armR: { a: 44, b: -86 }, handL: 'fist', handR: 'fist', legL: { a: 8, b: 0 }, legR: { a: -8, b: 0 } },
  shrug: { armL: { a: 20, b: 72 }, armR: { a: 20, b: 72 }, shrug: 1, headTilt: 6 },
  wave: { armR: { a: 145, b: 22 }, handR: 'open', armL: { a: 6, b: -8 }, headTilt: 4 },
  handChest: { armR: { a: 12, b: -122 }, handR: 'open', nod: 0.15 },
  thinking: { armR: { a: -60, b: 224 }, handR: 'fist', armL: { a: 14, b: -112 }, handL: 'fist', headTilt: 6, nod: -0.2 },
  cheer: { armL: { a: 160, b: 10 }, armR: { a: 160, b: 10 }, handL: 'fist', handR: 'fist', squash: -0.04, nod: -0.3 },
  slump: { armL: { a: 3, b: 0 }, armR: { a: 3, b: 0 }, nod: 0.75, shrug: -0.5, headTilt: -5, squash: 0.03 },
  hold: { armL: { a: 14, b: -74 }, armR: { a: 14, b: -74 }, handL: 'open', handR: 'open' },
  clasp: { armL: { a: 8, b: -52 }, armR: { a: 8, b: -56 }, handL: 'open', handR: 'open', headTilt: 4 },
  headScratch: { armR: { a: 150, b: 64 }, handR: 'open', headTilt: -7, shrug: 0.3 },
  reachOut: { armR: { a: 74, b: -4 }, armL: { a: 60, b: -6 }, handL: 'open', handR: 'open', tilt: 3 },
  fistPump: { armR: { a: 130, b: 70 }, handR: 'fist', squash: -0.02 },
  hug: { armL: { a: 70, b: -78 }, armR: { a: 70, b: -78 }, handL: 'open', handR: 'open' },
  sit: { sit: 1, armL: { a: 10, b: -44 }, armR: { a: 10, b: -44 } },
  sitTable: { sit: 1, armL: { a: 28, b: -70 }, armR: { a: 28, b: -70 } },
  sitSlump: { sit: 1, armL: { a: 6, b: -30 }, armR: { a: 6, b: -30 }, nod: 0.7, shrug: -0.4, headTilt: -4 },
};

export const POSE_VI: Record<PoseName, string> = {
  stand: 'đứng', relaxed: 'đứng thả lỏng', point: 'chỉ tay', pointUp: 'chỉ lên', facepalm: 'ôm mặt', coverMouth: 'che miệng',
  armsCrossed: 'khoanh tay', handsHips: 'chống nạnh', shrug: 'nhún vai', wave: 'vẫy tay', handChest: 'tay đặt ngực',
  thinking: 'suy nghĩ', cheer: 'giơ hai tay', slump: 'gục', hold: 'bê đồ', clasp: 'chắp tay', headScratch: 'gãi đầu',
  reachOut: 'với tay', fistPump: 'nắm tay ăn mừng', hug: 'dang tay ôm', sit: 'ngồi', sitTable: 'ngồi tay trên bàn', sitSlump: 'ngồi gục',
};

export const asBody = (b: PoseName | Partial<Body>, base: Body = BODY0): Body => (typeof b === 'string' ? { ...BODY0, ...POSE[b], yaw: base.yaw } : { ...base, ...b });

/** A walk in profile (rig.tsx walkPose): `phase` += about 0.6 a frame. Use with yaw 1 and a moving x. */
export const walkBody = (phase: number, extra: Partial<Body> = {}): Body => {
  const w = walkPose(0, phase, 0, 1, {}, 1);
  return { ...BODY0, tilt: w.tilt * 0.6, headTilt: w.headTilt, armL: w.armL, armR: w.armR, legL: w.legL, legR: w.legR, sway: w.sway, yaw: 1, bob: Math.abs(Math.cos(phase)) * 1.6, ...extra };
};

/** How far (cm) a person moves per frame at walk rate `rate` (phase per frame), so the feet don't slide. */
export const walkCmPerFrame = (who: NvName | NvLook, rate = 0.3): number => (0.94 * legOf(lookOf(who)) * rate) / Math.PI;

const toPose = (b: Body): Pose => ({ ...basePose, tilt: b.tilt, headTilt: b.headTilt, armL: b.armL, armR: b.armR, legL: b.legL, legR: b.legR, yaw: b.yaw, squash: b.squash, sway: b.sway });

/**
 * A body over time: keys [frame, posture or tweak, transition frames (default 8)]. Each change starts at its frame and
 * eases in (rig.tsx poseAt does the limbs). Hands swap halfway.
 */
export const poseTrack = (f: number, keys: [number, PoseName | Partial<Body>, number?][]): Body => {
  const res: { f: number; len: number; b: Body }[] = [];
  let cur = asBody(keys[0][1]);
  res.push({ f: keys[0][0], len: 0, b: cur });
  for (let i = 1; i < keys.length; i++) {
    cur = asBody(keys[i][1], cur);
    res.push({ f: keys[i][0], len: keys[i][2] ?? 8, b: cur });
  }
  const pk: { f: number; p: Partial<Pose> }[] = [{ f: res[0].f, p: toPose(res[0].b) }];
  for (let i = 1; i < res.length; i++) {
    pk.push({ f: res[i].f, p: toPose(res[i - 1].b) });
    pk.push({ f: res[i].f + Math.max(1, res[i].len), p: toPose(res[i].b) });
  }
  const p = poseAt(f, pk);
  let A = res[0].b;
  let B = res[0].b;
  let u = 1;
  for (let i = 1; i < res.length; i++) {
    if (f >= res[i].f) {
      A = res[i - 1].b;
      B = res[i].b;
      u = easeInOut(clamp((f - res[i].f) / Math.max(1, res[i].len)));
    }
  }
  return {
    tilt: p.tilt, headTilt: p.headTilt, armL: p.armL, armR: p.armR, legL: p.legL, legR: p.legR, yaw: p.yaw, squash: p.squash, sway: p.sway,
    handL: u < 0.5 ? A.handL : B.handL, handR: u < 0.5 ? A.handR : B.handR,
    shrug: lerp(A.shrug, B.shrug, u), bob: lerp(A.bob, B.bob, u), nod: lerp(A.nod, B.nod, u), sit: lerp(A.sit, B.sit, u),
  };
};

// ------------------------------------------------------------------ geometry
const rad = (d: number) => (d * Math.PI) / 180;
const rot = (p: P, deg: number): P => ({ x: p.x * Math.cos(rad(deg)) - p.y * Math.sin(rad(deg)), y: p.x * Math.sin(rad(deg)) + p.y * Math.cos(rad(deg)) });
const unit = (a: P, b: P): P => {
  const d = Math.hypot(b.x - a.x, b.y - a.y) || 1;
  return { x: (b.x - a.x) / d, y: (b.y - a.y) / d };
};

/** Limb positions in the hip frame (cm, y down), using rig.tsx joints() for the directions. */
const skeleton = (L: NvLook, body: Body) => {
  const B = L.build;
  const sit = clamp(body.sit);
  const sl = (l: Limb): Limb => ({ a: lerp(l.a, 86 * body.yaw, sit), b: lerp(l.b, -86 * body.yaw, sit) });
  const j = joints({ ...toPose({ ...body, legL: sl(body.legL), legR: sl(body.legR) }), facing: 1 });
  const sp = limbSpread(body.yaw);
  const kw = turnWidth(body.yaw);
  const shY = -B.torso + 6 - body.shrug * 3;
  const arm = (o: { root: P; mid: P; end: P }, s: 1 | -1) => {
    const root = rot({ x: s * (B.shoulder / 2 - B.limb * 0.45) * sp * kw + body.yaw * 3, y: shY }, body.tilt);
    const d1 = unit(o.root, o.mid);
    const d2 = unit(o.mid, o.end);
    const mid = { x: root.x + d1.x * B.arm * 0.5, y: root.y + d1.y * B.arm * 0.5 };
    return { root, mid, end: { x: mid.x + d2.x * B.arm * 0.5, y: mid.y + d2.y * B.arm * 0.5 } };
  };
  const leg = legOf(L) - 3;
  const lg = (o: { root: P; mid: P; end: P }, s: 1 | -1) => {
    const root = { x: s * B.hip * 0.24 * sp, y: 0 };
    const d1 = unit(o.root, o.mid);
    const d2 = unit(o.mid, o.end);
    const th = leg * 0.5 * (1 - 0.8 * sit * (1 - body.yaw));
    const mid = { x: root.x + d1.x * th + s * sit * (1 - body.yaw) * 2, y: root.y + d1.y * th };
    return { root, mid, end: { x: mid.x + d2.x * leg * 0.5, y: mid.y + d2.y * leg * 0.5 } };
  };
  const neck = rot({ x: body.yaw * 2, y: -B.torso - B.neck + body.shrug * 2.5 + Math.max(0, body.nod) * 1.5 }, body.tilt);
  return { armL: arm(j.armL, -1), armR: arm(j.armR, 1), legL: lg(j.legL, -1), legR: lg(j.legR, 1), neck };
};

/** How high the hips sit above the floor (cm): the leg length standing; seated, at `seat` or with the feet grounded. */
const hipAbove = (L: NvLook, body: Body, sk: ReturnType<typeof skeleton>, seat?: number) => {
  const leg = legOf(L);
  if (body.sit <= 0) return leg + body.bob;
  const ground = Math.max(sk.legL.end.y, sk.legR.end.y) + 3;
  return lerp(leg, seat ?? ground, clamp(body.sit)) + body.bob;
};

/** The bánh bao head outline around its centre (hw, hh half sizes). */
const headPath = (hw: number, hh: number, dx = 0, dy = 0) => {
  const q = (u: number, v: number) => `${(u * hw + dx).toFixed(2)} ${(v * hh + dy).toFixed(2)}`;
  return [
    `M ${q(0, -1)}`,
    `C ${q(0.52, -1.0)} ${q(0.88, -0.96)} ${q(0.95, -0.58)}`,
    `C ${q(1.01, -0.2)} ${q(1.07, 0.4)} ${q(0.86, 0.74)}`,
    `C ${q(0.66, 1.02)} ${q(0.3, 1.05)} ${q(0, 1.05)}`,
    `C ${q(-0.3, 1.05)} ${q(-0.66, 1.02)} ${q(-0.86, 0.74)}`,
    `C ${q(-1.07, 0.4)} ${q(-1.01, -0.2)} ${q(-0.95, -0.58)}`,
    `C ${q(-0.88, -0.96)} ${q(-0.52, -1.0)} ${q(0, -1)} Z`,
  ].join(' ');
};

/** A smooth closed (or open) path through points, by midpoint quadratics. */
const smooth = (pts: P[], closed = true) => {
  if (pts.length < 3) return '';
  const m = (a: P, b: P) => ({ x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 });
  const f = (p: P) => `${p.x.toFixed(2)} ${p.y.toFixed(2)}`;
  if (!closed) {
    let d = `M ${f(pts[0])}`;
    for (let i = 1; i < pts.length - 1; i++) d += ` Q ${f(pts[i])} ${f(m(pts[i], pts[i + 1]))}`;
    return d + ` L ${f(pts[pts.length - 1])}`;
  }
  let d = `M ${f(m(pts[pts.length - 1], pts[0]))}`;
  for (let i = 0; i < pts.length; i++) d += ` Q ${f(pts[i])} ${f(m(pts[i], pts[(i + 1) % pts.length]))}`;
  return d + ' Z';
};

// ------------------------------------------------------------------ light
/** The scene's light on a person: key side, cel shade, rim, and a colour tint for the set (night blue, dusk violet). */
export type NvLight = {
  from?: -1 | 1; // screen side the key light comes from (default -1, left)
  shade?: number; // 0..1 cel shade strength (default 0.5)
  shadeTint?: string; // colour the shade leans to (default plum)
  rim?: string | null; // rim colour on the lit side (default warm cream), null = none
  rimO?: number;
  tint?: string; // the whole costume leans to this colour (never the eyes)
  tintO?: number;
  /** a soft glow behind the person to lift them off the set */
  halo?: string | null;
  haloO?: number;
  // ---- 2.5D (optional; all off by default, so the approved 2D look is unchanged unless a scene asks)
  /** rim band round the whole silhouette (hair, limbs, clothes) on the lit side, its width in screen px (e.g. 4–7) */
  edge?: number;
  /** opacity of that band (default 0.85) */
  edgeO?: number;
  /** its colour (default the rim colour, else warm orange) */
  edgeC?: string;
  /** how soft the band's inner edge is, screen px (default 0.45 × edge) */
  edgeSoft?: number;
  /** a faint spill of the rim colour just outside the lit edge, 0..1 (default 0) */
  edgeGlow?: number;
  /** thickness multiplier of the drawn rim on torso and head (default 1) */
  rimW?: number;
  /** the costume turns from lit to dark across the torso, toward the far side of the light, 0..1 */
  turn?: number;
  /** soft floor shadow cast away from the light: its length as a fraction of the person's height (e.g. 0.3 noon .. 1.4 dusk) */
  cast?: number;
  /** cast shadow opacity (default 0.34) */
  castO?: number;
  /** cast shadow colour (default a dark plum; use the set's dark tone) */
  castC?: string;
  /** the light's screen side as a continuous -1..1 for the shadow's direction (default `from`) */
  castX?: number;
};

export const LIGHT = {
  day: { from: -1, shade: 0.45, rim: '#FFF1D6', rimO: 0.7 } as NvLight,
  warm: { from: -1, shade: 0.55, shadeTint: '#7A3B52', rim: '#FFD79A', rimO: 0.85, tint: '#FFB868', tintO: 0.08 } as NvLight,
  night: { from: 1, shade: 0.8, shadeTint: '#2A2F66', rim: '#FFC27A', rimO: 1, tint: '#5A5AA6', tintO: 0.1, halo: '#FFB45E', haloO: 0.22 } as NvLight,
  dusk: { from: 1, shade: 0.55, shadeTint: '#5A2E6E', rim: '#FF9F6E', rimO: 0.9, tint: '#B0608A', tintO: 0.12 } as NvLight,
  cold: { from: -1, shade: 0.5, shadeTint: '#2E3F6A', rim: '#CFE4FF', rimO: 0.7, tint: '#7E9CC8', tintO: 0.16 } as NvLight,
  schematic: { from: -1, shade: 0.35, shadeTint: '#1E2C5A', rim: '#9FE7FF', rimO: 0.9, tint: '#3C6FB0', tintO: 0.08 } as NvLight,
};

// ------------------------------------------------------------------ symbols
/** Loose emotion marks around the head (manga/cartoon grammar, drawn in Goha's hand). */
export type SymKind = 'heart' | 'bang' | 'question' | 'sweat' | 'sparkle' | 'gloom' | 'steam' | 'zzz';

// ------------------------------------------------------------------ the component
export type NvProps = {
  who: NvName | NvLook;
  /** feet centre, px */
  x: number;
  floor: number;
  /** px per cm, shared by everyone in the frame (156 cm at 4 = 624 px) */
  pxPerCm: number;
  /** the current height (cm); default the look's height. Shrinking scales the whole drawing. */
  cm?: number;
  face?: ExprName | Partial<FaceP>;
  body?: PoseName | Partial<Body>;
  /** shorthand for body.yaw: 0 front, 0.5 three-quarter, 1 profile */
  yaw?: number;
  facing?: 1 | -1;
  /** the shot clock: idle breath, blinks, hair sway, tears */
  t?: number;
  /** 0 freezes the idle life (breath, auto blinks, sway) */
  alive?: number;
  blink?: number;
  talk?: number;
  gaze?: [number, number];
  light?: NvLight;
  sym?: SymKind[];
  /** frame the symbols pop in (default 0) */
  symAt?: number;
  /** contact shadow strength (default 0.28) */
  shadow?: number;
  /** a solid colour: the silhouette test */
  sil?: string;
  /** line weight multiplier */
  line?: number;
  /** seated hip height above the floor (cm), e.g. a chair seat; default: feet on the floor */
  seat?: number;
  /** the camera zoom the person is seen at (sets2d Cam.z): keeps outlines a steady px width in close-ups */
  zoom?: number;
};

/** Hair above the skull, as a fraction of the head's half height (for tag placement). */
const HAIR_TOP: Partial<Record<HairStyle, number>> = { tuft: 0.42, sprout: 0.68, cloud: 0.42, spiky: 0.4, twinBuns: 0.5, ponytail: 0.12, cap: 0.14, bunPin: 0.08 };

const lookOf = (w: NvName | NvLook): NvLook => (typeof w === 'string' ? NV[w] : w);

/** The px scale of a person's drawing. */
const kOf = (L: NvLook, pxPerCm: number, cm?: number) => pxPerCm * ((cm ?? L.cm) / L.cm);

/** Where a person's head top and hands are on screen (to place tags and props). */
export const nvPoints = (p: Pick<NvProps, 'who' | 'x' | 'floor' | 'pxPerCm' | 'cm' | 'body' | 'yaw' | 'facing' | 'seat'>) => {
  const L = lookOf(p.who);
  const body = asBody(p.body ?? 'stand');
  if (p.yaw !== undefined) body.yaw = p.yaw;
  const k = kOf(L, p.pxPerCm, p.cm);
  const fc = p.facing ?? 1;
  const sk = skeleton(L, body);
  const hip = hipAbove(L, body, sk, p.seat);
  const w = (q: P): P => {
    const y = q.y - hip;
    return { x: p.x + fc * q.x * k * (1 + 0.5 * body.squash), y: p.floor + y * k * (1 - body.squash) };
  };
  const hh = L.build.head[1] / 2;
  const skull = w({ x: sk.neck.x, y: sk.neck.y - L.build.head[1] });
  const hairTop = w({ x: sk.neck.x, y: sk.neck.y - L.build.head[1] - (HAIR_TOP[L.hairStyle] ?? 0.06) * hh });
  return { k, skull, hairTop, headCentre: w({ x: sk.neck.x, y: sk.neck.y - hh }), handL: w(sk.armL.end), handR: w(sk.armR.end), feet: { x: p.x, y: p.floor } };
};

export const Nv: React.FC<NvProps> = (props) => {
  const { x, floor, pxPerCm, cm, facing = 1, t = 0, alive = 1, light = LIGHT.day, shadow = 0.22, sil, line = 1, sym, symAt = 0, zoom = 1 } = props;
  const L = lookOf(props.who);
  const uid = 'nv' + React.useId().replace(/[^a-zA-Z0-9]/g, '');
  const body = asBody(props.body ?? 'stand');
  if (props.yaw !== undefined) body.yaw = clamp(props.yaw);
  const F = asFace(props.face ?? 'neutral');
  if (props.gaze) {
    F.gx = props.gaze[0];
    F.gy = props.gaze[1];
  }
  const seed = L.key.length * 7 + L.cm;
  const blink = props.blink ?? (alive > 0 ? autoBlink(t, seed) : 0);
  if (props.talk) F.open = Math.max(F.open, props.talk + F.open * 0.5);
  const k = kOf(L, pxPerCm, cm);
  const lw = (clamp(2 + pxPerCm * zoom * 0.5, 2.4, 6.5) * line) / (k * zoom); // outline width in drawing units, steady in screen px
  const B = L.build;
  const leg = legOf(L);
  const breath = Math.sin((t / 96) * Math.PI * 2) * alive;
  const swayAll = body.sway + Math.sin(t * 0.07 + seed) * 2.2 * alive;
  const sk = skeleton(L, body);
  const lf = (light.from ?? -1) * facing; // light side in local space
  // palette: tint (scene colour) and silhouette
  const tc = (c: string) => (sil ? sil : light.tint ? mix(c, light.tint, light.tintO ?? 0.15) : c);
  const ol = (c: string) => (sil ? sil : darken(tc(c), 0.45));
  const skin = tc(L.skin);
  const kw = turnWidth(body.yaw);
  const sleeve = L.topStyle === 'tee' || L.topStyle === 'jersey' || L.topStyle === 'stripeTee' ? 'short' : 'long';
  const shorts = L.topStyle === 'jersey';

  // ---------- limbs
  const noodle = (o: { root: P; mid: P; end: P }, w: number, c: string, c2?: string) => {
    const d = `M ${o.root.x} ${o.root.y} Q ${o.mid.x} ${o.mid.y} ${o.end.x} ${o.end.y}`;
    return (
      <g>
        <path d={d} stroke={ol(c2 ?? c)} strokeWidth={w + lw * 2} fill="none" strokeLinecap="round" />
        <path d={d} stroke={tc(c)} strokeWidth={w} fill="none" strokeLinecap="round" />
        {c2 ? <path d={`M ${o.mid.x} ${o.mid.y} L ${o.end.x} ${o.end.y}`} stroke={tc(c2)} strokeWidth={w * 0.96} fill="none" strokeLinecap="round" /> : null}
        {c2 ? <circle cx={o.mid.x} cy={o.mid.y} r={w * 0.52} fill={tc(c)} /> : null}
      </g>
    );
  };
  const hand = (o: { mid: P; end: P }, s: 1 | -1, kind: Hand2) => {
    const ang = (Math.atan2(o.end.x - o.mid.x, o.end.y - o.mid.y) * 180) / Math.PI;
    const r = B.limb * 0.5;
    const so = ol(L.skin);
    return (
      <g transform={`translate(${o.end.x} ${o.end.y}) rotate(${-ang})`}>
        {kind === 'open' ? (
          <g>
            <ellipse cx={-s * r * 0.95} cy={r * 0.3} rx={r * 0.42} ry={r * 0.7} transform={`rotate(${s * 28} ${-s * r * 0.95} ${r * 0.3})`} fill={skin} stroke={so} strokeWidth={lw} />
            <ellipse cx={0} cy={r * 0.95} rx={r * 0.95} ry={r * 1.2} fill={skin} stroke={so} strokeWidth={lw} />
          </g>
        ) : (
          <g>
            {kind === 'point' ? <rect x={-r * 0.3} y={r * 0.9} width={r * 0.6} height={r * 1.9} rx={r * 0.3} fill={skin} stroke={so} strokeWidth={lw} /> : null}
            <circle cx={0} cy={r * 0.75} r={r * 0.95} fill={skin} stroke={so} strokeWidth={lw} />
            <ellipse cx={-s * r * 0.75} cy={r * 0.55} rx={r * 0.35} ry={r * 0.55} fill={skin} stroke={so} strokeWidth={lw * 0.8} />
          </g>
        )}
      </g>
    );
  };
  const arm = (o: { root: P; mid: P; end: P }, s: 1 | -1, kind: Hand2) => {
    const cuffAt = { x: lerp(o.mid.x, o.end.x, 0.8), y: lerp(o.mid.y, o.end.y, 0.8) };
    return (
      <g>
        {sleeve === 'short' ? noodle(o, B.limb, L.top, L.skin) : noodle(o, B.limb, L.top)}
        {sleeve === 'long' ? (
          <path d={`M ${cuffAt.x} ${cuffAt.y} L ${o.end.x} ${o.end.y}`} stroke={tc(L.topStyle === 'hoodie' || L.topStyle === 'sweater' ? darken(L.top, 0.14) : L.topStyle === 'track' ? L.trim : darken(L.top, 0.1))} strokeWidth={B.limb * 1.02} strokeLinecap="round" />
        ) : null}
        {L.topStyle === 'track' ? <path d={`M ${o.root.x} ${o.root.y} Q ${o.mid.x} ${o.mid.y} ${cuffAt.x} ${cuffAt.y}`} stroke={tc(L.trim)} strokeWidth={B.limb * 0.2} fill="none" transform={`translate(${s * B.limb * 0.28} 0)`} /> : null}
        {hand(o, s, kind)}
      </g>
    );
  };
  const legDraw = (o: { root: P; mid: P; end: P }, s: 1 | -1) => {
    const yaw = body.yaw;
    const sx = o.end.x + yaw * 3.2 + (1 - yaw) * s * 1.2;
    const sy = o.end.y + 1.2;
    return (
      <g>
        {shorts ? noodle(o, B.limb * 1.08, L.bottom, L.skin) : noodle(o, B.limb * 1.1, L.bottom)}
        {shorts ? <path d={`M ${lerp(o.mid.x, o.end.x, 0.62)} ${lerp(o.mid.y, o.end.y, 0.62)} L ${o.end.x} ${o.end.y}`} stroke={tc('#F4F1EA')} strokeWidth={B.limb * 1.04} strokeLinecap="round" /> : null}
        <ellipse cx={sx} cy={sy} rx={6.4 + 2.6 * yaw} ry={3.9} fill={tc(L.shoe)} stroke={ol(L.shoe)} strokeWidth={lw} />
        <path d={`M ${sx - (5.6 + 2.4 * yaw)} ${sy + 1.6} Q ${sx} ${sy + 4} ${sx + 5.6 + 2.4 * yaw} ${sy + 1.6}`} stroke={tc(darken(L.shoe, 0.25))} strokeWidth={lw * 1.1} fill="none" strokeLinecap="round" />
      </g>
    );
  };

  // ---------- torso
  const T = B.torso;
  const ext = L.topStyle === 'coat' ? 18 : L.apron ? 4 : 4;
  const sw = B.shoulder;
  const hp = Math.max(B.hip, sw * 0.86);
  const tdx = body.yaw * 2.5;
  const torsoD = (dx = 0) => {
    const a = sw / 2;
    const h = hp / 2;
    const q = (px: number, py: number) => `${(px + dx).toFixed(2)} ${py.toFixed(2)}`;
    return [
      `M ${q(-a + 7, -T)}`, `Q ${q(0, -T - 2.5)} ${q(a - 7, -T)}`, `Q ${q(a, -T)} ${q(a, -T + 7)}`,
      `C ${q(a + 1, -T * 0.5)} ${q(h + 2, -T * 0.25)} ${q(h, ext - 3)}`, `Q ${q(h, ext)} ${q(h - 5, ext)}`,
      `L ${q(-h + 5, ext)}`, `Q ${q(-h, ext)} ${q(-h, ext - 3)}`,
      `C ${q(-h - 2, -T * 0.25)} ${q(-a - 1, -T * 0.5)} ${q(-a, -T + 7)}`, `Q ${q(-a, -T)} ${q(-a + 7, -T)} Z`,
    ].join(' ');
  };
  const top = tc(L.top);
  const trim = tc(L.trim);
  const cx = body.yaw * sw * 0.22; // front details slide toward the facing side
  const torsoDetail = () => {
    const s = L.topStyle;
    const els: React.ReactNode[] = [];
    if (s === 'hoodie') {
      els.push(<path key="pk" d={`M ${cx - sw * 0.3} ${-T * 0.36} L ${cx + sw * 0.3} ${-T * 0.36} L ${cx + sw * 0.36} ${-1} L ${cx - sw * 0.36} ${-1} Z`} fill={darken(top, 0.08)} stroke={ol(L.top)} strokeWidth={lw * 0.8} strokeLinejoin="round" />);
      els.push(<rect key="hem" x={-hp / 2 + 1} y={ext - 4.5} width={hp - 2} height={4} rx={2} fill={darken(top, 0.16)} />);
      const sw2 = swayAll * 0.12;
      els.push(
        <g key="ds" stroke={trim} strokeWidth={1.3} strokeLinecap="round" fill="none">
          <path d={`M ${cx - 3.5} ${-T + 3} Q ${cx - 4 + sw2 * 0.4} ${-T + 9} ${cx - 4.5 + sw2} ${-T + 15}`} />
          <path d={`M ${cx + 3.5} ${-T + 3} Q ${cx + 4 + sw2 * 0.4} ${-T + 9} ${cx + 4.5 + sw2} ${-T + 15}`} />
          <circle cx={cx - 4.5 + sw2} cy={-T + 15.6} r={1.1} fill={trim} />
          <circle cx={cx + 4.5 + sw2} cy={-T + 15.6} r={1.1} fill={trim} />
        </g>,
      );
    }
    if (s === 'cardigan') {
      els.push(<path key="in" d={`M ${cx - 7} ${-T - 1} L ${cx + 7} ${-T - 1} L ${cx + 9} ${ext - 1} L ${cx - 9} ${ext - 1} Z`} fill={trim} />);
      els.push(<path key="ed" d={`M ${cx - 7} ${-T - 1} L ${cx - 9} ${ext - 1} M ${cx + 7} ${-T - 1} L ${cx + 9} ${ext - 1}`} stroke={darken(top, 0.25)} strokeWidth={lw * 0.9} />);
      [0.3, 0.55, 0.8].forEach((v, i) => els.push(<circle key={'b' + i} cx={cx - 9.6} cy={-T + T * v} r={1.1} fill={lighten(top, 0.5)} />));
    }
    if (s === 'jacket' || s === 'track') {
      els.push(<path key="z" d={`M ${cx} ${-T + 1} L ${cx} ${ext - 1}`} stroke={s === 'track' ? darken(top, 0.3) : trim} strokeWidth={1.2} />);
      els.push(<path key="c" d={`M ${cx - 9} ${-T - 1} L ${cx} ${-T + 7} L ${cx + 9} ${-T - 1} L ${cx + 6} ${-T - 3} L ${cx} ${-T + 2} L ${cx - 6} ${-T - 3} Z`} fill={darken(top, 0.18)} stroke={ol(L.top)} strokeWidth={lw * 0.7} strokeLinejoin="round" />);
      if (s === 'jacket') els.push(<path key="p" d={`M ${cx - sw * 0.34} ${-T * 0.32} L ${cx - sw * 0.14} ${-T * 0.32} M ${cx + sw * 0.14} ${-T * 0.32} L ${cx + sw * 0.34} ${-T * 0.32}`} stroke={darken(top, 0.3)} strokeWidth={lw} strokeLinecap="round" />);
      if (s === 'track') {
        els.push(<path key="st" d={`M ${-sw / 2 + 4} ${-T + 8} L ${-hp / 2 + 3} ${ext - 2} M ${sw / 2 - 4} ${-T + 8} L ${hp / 2 - 3} ${ext - 2}`} stroke={trim} strokeWidth={2.4} />);
        els.push(<rect key="hm" x={-hp / 2 + 1} y={ext - 4} width={hp - 2} height={3.6} rx={1.8} fill={darken(top, 0.2)} />);
      }
    }
    if (s === 'suit') {
      els.push(<path key="sh" d={`M ${cx - 8} ${-T - 1} L ${cx} ${-T * 0.42} L ${cx + 8} ${-T - 1} Z`} fill={tc('#F2EEE6')} />);
      els.push(<path key="ti" d={`M ${cx - 2} ${-T + 1} L ${cx + 2} ${-T + 1} L ${cx + 2.8} ${-T * 0.55} L ${cx} ${-T * 0.46} L ${cx - 2.8} ${-T * 0.55} Z`} fill={trim} />);
      els.push(<path key="la" d={`M ${cx - 9} ${-T - 1} L ${cx} ${-T * 0.42} L ${cx + 9} ${-T - 1}`} stroke={darken(top, 0.4)} strokeWidth={lw * 1.1} fill="none" />);
    }
    if (s === 'coat') {
      els.push(<path key="la" d={`M ${cx - 9} ${-T - 1} L ${cx + 1} ${-T * 0.35} L ${cx + 1} ${ext - 1} M ${cx + 9} ${-T - 1} L ${cx + 1} ${-T * 0.35}`} stroke={darken(top, 0.35)} strokeWidth={lw} fill="none" />);
      els.push(<path key="sc" d={`M ${cx - 7} ${-T - 1} L ${cx} ${-T * 0.62} L ${cx + 7} ${-T - 1} Z`} fill={trim} />);
      [0.5, 0.75, 1.0].forEach((v, i) => els.push(<circle key={'b' + i} cx={cx - 3} cy={-T + (T + ext) * v - 4} r={1.2} fill={darken(top, 0.4)} />));
    }
    if (s === 'tee' || s === 'jersey' || s === 'stripeTee' || s === 'sweater' || s === 'checked') {
      els.push(<path key="nk" d={s === 'jersey' ? `M ${cx - 7} ${-T - 0.5} L ${cx} ${-T + 7} L ${cx + 7} ${-T - 0.5}` : `M ${cx - 7} ${-T - 0.5} Q ${cx} ${-T + 5} ${cx + 7} ${-T - 0.5}`} stroke={s === 'jersey' ? trim : darken(top, 0.28)} strokeWidth={s === 'sweater' ? 2.6 : 1.8} fill="none" strokeLinecap="round" />);
      if (s === 'sweater') els.push(<rect key="hm" x={-hp / 2 + 1} y={ext - 4.5} width={hp - 2} height={4} rx={2} fill={darken(top, 0.16)} />);
      if (s === 'jersey') els.push(<path key="sd" d={`M ${-sw / 2 + 3} ${-T + 9} L ${-hp / 2 + 2} ${ext - 2} M ${sw / 2 - 3} ${-T + 9} L ${hp / 2 - 2} ${ext - 2}`} stroke={trim} strokeWidth={3} />);
    }
    return els;
  };
  const pattern = () => {
    if (L.topStyle === 'stripeTee') return [0.2, 0.42, 0.64, 0.86].map((v, i) => <rect key={i} x={-sw} y={-T + (T + ext) * v - 2} width={sw * 2} height={3.4} fill={trim} />);
    if (L.topStyle === 'checked')
      return (
        <g stroke={trim} strokeWidth={1.4} opacity={0.6}>
          {[-3, -2, -1, 0, 1, 2, 3].map((i) => <path key={'v' + i} d={`M ${i * 8 + cx} ${-T - 3} L ${i * 8 + cx} ${ext + 2}`} />)}
          {[0, 1, 2, 3, 4, 5].map((i) => <path key={'h' + i} d={`M ${-sw} ${-T + i * 8 + 3} L ${sw} ${-T + i * 8 + 3}`} />)}
        </g>
      );
    return null;
  };
  const apron = () => {
    if (!L.apron) return null;
    const ap = tc(L.apron);
    return (
      <g>
        <path d={`M ${cx - 4} ${-T - 1} L ${cx - 7} ${-T * 0.66} M ${cx + 4} ${-T - 1} L ${cx + 7} ${-T * 0.66}`} stroke={darken(ap, 0.15)} strokeWidth={1.4} />
        <path d={`M ${cx - 8} ${-T * 0.66} L ${cx + 8} ${-T * 0.66} L ${cx + 9} ${-T * 0.3} Q ${cx + hp * 0.42} ${-T * 0.26} ${cx + hp * 0.4} ${ext + 6} Q ${cx} ${ext + 9} ${cx - hp * 0.4} ${ext + 6} Q ${cx - hp * 0.42} ${-T * 0.26} ${cx - 9} ${-T * 0.3} Z`} fill={ap} stroke={ol(L.apron)} strokeWidth={lw * 0.9} strokeLinejoin="round" />
        <path d={`M ${cx - 7} ${-T * 0.12} L ${cx + 7} ${-T * 0.12} L ${cx + 6} ${-1} Q ${cx} ${1} ${cx - 6} ${-1} Z`} fill={darken(ap, 0.07)} stroke={ol(L.apron)} strokeWidth={lw * 0.6} />
        <path d={`M ${cx - hp * 0.42} ${-T * 0.3} L ${cx + hp * 0.42} ${-T * 0.3}`} stroke={darken(ap, 0.2)} strokeWidth={1.6} />
      </g>
    );
  };
  const whistle = () =>
    L.whistle ? (
      <g>
        <path d={`M ${cx - 6} ${-T} Q ${cx - 1} ${-T * 0.55} ${cx + 1} ${-T * 0.5} Q ${cx + 3} ${-T * 0.55} ${cx + 6} ${-T}`} stroke={tc('#E8E4DA')} strokeWidth={0.9} fill="none" />
        <rect x={cx - 2.6} y={-T * 0.52} width={6.5} height={3.6} rx={1.8} fill={tc('#C9CED6')} stroke={ol('#C9CED6')} strokeWidth={lw * 0.7} />
        <circle cx={cx + 3} cy={-T * 0.52 + 1.8} r={1.6} fill={tc('#AEB4BE')} stroke={ol('#C9CED6')} strokeWidth={lw * 0.6} />
      </g>
    ) : null;

  const torsoG = (
    <g transform={`rotate(${body.tilt}) scale(1 ${1 + 0.012 * breath})`}>
      <g transform={`translate(${tdx} 0) scale(${kw} 1)`}>
        {/* the pelvis in the bottom colour, under the hem */}
        <ellipse cx={0} cy={1} rx={hp / 2 - 1.5} ry={6} fill={tc(L.bottom)} stroke={ol(L.bottom)} strokeWidth={lw} />
        <clipPath id={`${uid}tc`}>
          <path d={torsoD()} />
        </clipPath>
        <path d={torsoD()} fill={top} />
        {sil ? null : (
          <g clipPath={`url(#${uid}tc)`}>
            {pattern()}
            {torsoDetail()}
            <path d={`${torsoD()} ${torsoD(lf * sw * 0.28)}`} fillRule="evenodd" fill={mix(top, light.shadeTint ?? '#5B2E4A', 0.3 * (light.shade ?? 0.5))} opacity={0.85} />
            {light.turn ? <TurnShade uid={uid} lf={lf} sw={sw} T={T} ext={ext} o={light.turn} tint={light.shadeTint ?? '#5B2E4A'} lit={light.rim ?? '#FFF1D6'} /> : null}
            {light.rim ? <path d={`${torsoD()} ${torsoD(-lf * 1.6 * (light.rimW ?? 1))}`} fillRule="evenodd" fill={light.rim} opacity={light.rimO ?? 0.7} /> : null}
          </g>
        )}
        <path d={torsoD()} fill="none" stroke={ol(L.top)} strokeWidth={lw} strokeLinejoin="round" />
        {sil ? null : (
          <g>
            {L.topStyle === 'hoodie' ? <path d={`M ${cx - sw * 0.36} ${-T + 2} Q ${cx} ${-T + 10} ${cx + sw * 0.36} ${-T + 2} Q ${cx + sw * 0.3} ${-T - 6} ${cx} ${-T - 5} Q ${cx - sw * 0.3} ${-T - 6} ${cx - sw * 0.36} ${-T + 2} Z`} fill={darken(top, 0.14)} stroke={ol(L.top)} strokeWidth={lw * 0.9} /> : null}
            {apron()}
            {whistle()}
          </g>
        )}
      </g>
    </g>
  );

  // ---------- head
  const [HW, HH] = B.head;
  const hw = HW / 2;
  const hh = HH / 2;
  const y = body.yaw;
  const nod = body.nod;
  const hc = { x: sk.neck.x, y: sk.neck.y - hh - 0.012 * T * breath };
  const head = (
    <g transform={`translate(${hc.x} ${hc.y}) rotate(${body.tilt + body.headTilt} 0 ${hh})`}>
      <Head L={L} F={F} blink={blink} hw={hw} hh={hh} yaw={y} nod={nod} t={t} sway={swayAll} uid={uid} lw={lw} light={light} lf={lf} tc={tc} ol={ol} sil={sil} />
    </g>
  );

  // draw order: far limbs, torso, near limbs, head, arms raised in front of the face
  const crossing = (a: Limb) => a.a + a.b < -30;
  const overFace = (o: { end: P }) => o.end.y < -T - 4 && Math.abs(o.end.x) < hw * 1.1;
  const armLd = arm(sk.armL, -1, body.handL);
  const armRd = arm(sk.armR, 1, body.handR);
  const behind: React.ReactNode[] = [];
  const front: React.ReactNode[] = [];
  const top2: React.ReactNode[] = [];
  const place = (node: React.ReactNode, o: { end: P }, l: Limb, near: boolean) => {
    if (overFace(o)) top2.push(node);
    else if (crossing(l) || near) front.push(node);
    else behind.push(node);
  };
  place(<g key="aL">{armLd}</g>, sk.armL, body.armL, y < 0.3);
  place(<g key="aR">{armRd}</g>, sk.armR, body.armR, true);

  const shadowRx = (hp * 0.62 + 5) * k;
  const g = (
    <g transform={`translate(${x} ${floor}) scale(${facing * k} ${k})`}>
      <g transform={`scale(${1 + 0.5 * body.squash} ${1 - body.squash}) translate(0 ${-hipAbove(L, body, sk, props.seat)})`}>
        {legDraw(sk.legL, -1)}
        {legDraw(sk.legR, 1)}
        {behind}
        {torsoG}
        {front}
        {head}
        {top2}
      </g>
    </g>
  );
  const pop = sym && sym.length ? backOut(clamp((t - symAt) / 6)) : 0;
  return (
    <g>
      {light.halo && !sil ? (
        <g>
          <radialGradient id={`${uid}halo`}>
            <stop offset="0" stopColor={light.halo} stopOpacity={light.haloO ?? 0.25} />
            <stop offset="1" stopColor={light.halo} stopOpacity={0} />
          </radialGradient>
          <ellipse cx={x} cy={floor - L.cm * k * 0.62} rx={L.cm * k * 0.62} ry={L.cm * k * 0.66} fill={`url(#${uid}halo)`} />
        </g>
      ) : null}
      {shadow > 0 && !sil && !light.cast ? <ellipse cx={x + body.yaw * facing * 3 * k} cy={floor + 1.5 * k} rx={shadowRx} ry={shadowRx * 0.16} fill="#1a0f22" opacity={shadow} /> : null}
      {shadow > 0 && !sil && light.cast ? <CastShadow uid={uid} light={light} x={x} floor={floor + 1.5 * k} rx={shadowRx} h={L.cm * k} o={shadow / 0.22} /> : null}
      {light.edge && !sil ? <EdgeRim uid={uid} light={light} zoom={zoom}>{g}</EdgeRim> : g}
      {sym && sym.length && !sil ? (
        <Symbols kinds={sym} pop={pop} t={t} at={nvPoints({ ...props, cm })} k={k} hw={hw} hh={hh} facing={facing} />
      ) : null}
    </g>
  );
};

// ------------------------------------------------------------------ 2.5D light (opt-in through NvLight)
/** The costume turning from lit to dark across the torso (inside the torso clip, local torso units). */
const TurnShade: React.FC<{ uid: string; lf: number; sw: number; T: number; ext: number; o: number; tint: string; lit: string }> = ({ uid, lf, sw, T, ext, o, tint, lit }) => (
  <g>
    <linearGradient id={`${uid}turn`} x1={lf < 0 ? 0 : 1} y1={0} x2={lf < 0 ? 1 : 0} y2={0.25}>
      <stop offset="0" stopColor={lit} stopOpacity={0.26 * o} />
      <stop offset="0.42" stopColor={lit} stopOpacity={0} />
      <stop offset="0.6" stopColor={tint} stopOpacity={0} />
      <stop offset="1" stopColor={tint} stopOpacity={0.42 * o} />
    </linearGradient>
    <rect x={-sw * 0.62} y={-T - 4} width={sw * 1.24} height={T + ext + 8} fill={`url(#${uid}turn)`} />
  </g>
);

/** A soft floor shadow: a tight contact core under the feet and a long soft ellipse cast away from the light. */
export const CastShadow: React.FC<{ uid: string; light: NvLight; x: number; floor: number; rx: number; h: number; o: number }> = ({ uid, light, x, floor, rx, h, o }) => {
  const dir = -(light.castX ?? light.from ?? -1);
  const len = (light.cast ?? 0) * h;
  const c = light.castC ?? '#1a0f22';
  const a = (light.castO ?? 0.34) * o;
  return (
    <g>
      <radialGradient id={`${uid}cs`}>
        <stop offset="0" stopColor={c} stopOpacity={a} />
        <stop offset="0.55" stopColor={c} stopOpacity={a * 0.55} />
        <stop offset="1" stopColor={c} stopOpacity={0} />
      </radialGradient>
      <ellipse cx={x + dir * len * 0.5} cy={floor} rx={rx * 1.1 + len * 0.55} ry={rx * 0.2 + len * 0.025} fill={`url(#${uid}cs)`} />
      <ellipse cx={x} cy={floor} rx={rx * 0.8} ry={rx * 0.15} fill={`url(#${uid}cs)`} />
    </g>
  );
};

/**
 * A rim band round the whole silhouette on the lit side: the figure's alpha minus itself shifted toward the dark side,
 * softened, kept inside the figure and painted in the rim colour over it. Widths are steady in screen px.
 */
export const EdgeRim: React.FC<{ uid: string; light: NvLight; zoom: number; children: React.ReactNode }> = ({ uid, light, zoom, children }) => {
  const from = light.castX ?? light.from ?? -1;
  const d = (light.edge ?? 0) / Math.max(0.05, zoom);
  const soft = (light.edgeSoft ?? (light.edge ?? 0) * 0.45) / Math.max(0.05, zoom);
  const c = light.edgeC ?? light.rim ?? '#FFC27A';
  const glow = light.edgeGlow ?? 0;
  return (
    <g>
      <filter id={`${uid}edge`} x="-15%" y="-10%" width="130%" height="120%" colorInterpolationFilters="sRGB">
        <feOffset in="SourceAlpha" dx={-from * d} dy={d * 0.35} result="sh" />
        <feComposite in="SourceAlpha" in2="sh" operator="out" result="band" />
        <feGaussianBlur in="band" stdDeviation={soft} result="bandS" />
        <feComposite in="bandS" in2="SourceAlpha" operator="in" result="bandIn" />
        <feFlood floodColor={c} floodOpacity={light.edgeO ?? 0.85} />
        <feComposite in2="bandIn" operator="in" result="rim" />
        <feGaussianBlur in="band" stdDeviation={d * 1.6} result="spill" />
        <feComposite in="spill" in2="SourceAlpha" operator="out" result="spillOut" />
        <feFlood floodColor={c} floodOpacity={glow * 0.6} />
        <feComposite in2="spillOut" operator="in" result="glow" />
        <feMerge>
          <feMergeNode in="glow" />
          <feMergeNode in="SourceGraphic" />
          <feMergeNode in="rim" />
        </feMerge>
      </filter>
      <g filter={`url(#${uid}edge)`}>{children}</g>
    </g>
  );
};

// ------------------------------------------------------------------ head parts
type HeadProps = {
  L: NvLook; F: FaceP; blink: number; hw: number; hh: number; yaw: number; nod: number; t: number; sway: number; uid: string; lw: number;
  light: NvLight; lf: number; tc: (c: string) => string; ol: (c: string) => string; sil?: string;
};

const Head: React.FC<HeadProps> = (p) => {
  const { L, hw, hh, yaw: y, uid, lw, light, lf, tc, ol, sil } = p;
  const skin = tc(L.skin);
  const hair = Hair(p);
  const ears = Ears(p);
  return (
    <g>
      {ears.behind}
      {hair.back}
      <filter id={`${uid}sb`} x="-20%" y="-20%" width="140%" height="140%">
        <feGaussianBlur stdDeviation={hw * 0.07} />
      </filter>
      <clipPath id={`${uid}hc`}>
        <path d={headPath(hw, hh)} />
      </clipPath>
      <path d={headPath(hw, hh)} fill={skin} />
      {sil ? null : (
        <g clipPath={`url(#${uid}hc)`}>
          {/* a warm rose-brown shade (never grey), soft-edged: a big box minus the lit head, blurred, clipped to the head */}
          <path
            d={`M ${-hw * 2.5} ${-hh * 2.5} H ${hw * 2.5} V ${hh * 2.5} H ${-hw * 2.5} Z ${headPath(hw, hh, lf * hw * 0.34, -hh * 0.1)}`}
            fillRule="evenodd"
            fill={mix(mix(skin, '#A8455A', 0.24 * (light.shade ?? 0.5)), light.shadeTint ?? '#5B2E4A', 0.05 * (light.shade ?? 0.5))}
            filter={`url(#${uid}sb)`}
          />
          {light.rim ? <path d={`${headPath(hw, hh)} ${headPath(hw, hh, -lf * 1.8 * (light.rimW ?? 1), 0.6)}`} fillRule="evenodd" fill={light.rim} opacity={light.rimO ?? 0.7} /> : null}
        </g>
      )}
      <path d={headPath(hw, hh)} fill="none" stroke={ol(L.skin)} strokeWidth={lw} />
      {ears.front}
      {sil ? null : <FaceDraw {...p} />}
      {hair.front}
      {sil ? null : <Brows {...p} />}
      {sil ? null : y > 0.55 ? <Nose {...p} /> : null}
    </g>
  );
};

/** Feature x across the face for a point at u (-1..1): slides and compresses toward the facing side as the head turns. */
const featX = (u: number, hw: number, y: number) => (u * (1 - 0.32 * y) + 0.44 * y) * hw;
const farVis = (u: number, y: number) => (u < 0 ? clamp((0.86 - y) / 0.16) : 1);
const farW = (u: number, y: number) => (u < 0 ? 1 - 0.5 * y : 1 - 0.1 * y);

const eyeGeom = (p: HeadProps, side: -1 | 1) => {
  const { L, F, hw, hh, yaw: y, nod } = p;
  const s = hh / 30;
  const e = L.eye ?? 1;
  const cx = featX(side * 0.37, hw, y);
  const cy = 0.2 * hh + nod * 0.12 * hh;
  const rx = 6.4 * s * e * (1 + 0.1 * F.wide) * farW(side, y);
  const ry = 7.6 * s * e * (1 + 0.2 * F.wide);
  return { cx, cy, rx, ry, s };
};

const FaceDraw: React.FC<HeadProps> = (p) => {
  const { L, F, blink, hw, hh, yaw: y, nod, t, uid, tc } = p;
  const s = hh / 30;
  const skin = tc(L.skin);
  const lidLine = darken(L.hair, 0.25);
  const eye = (side: -1 | 1) => {
    const { cx, cy, rx, ry } = eyeGeom(p, side);
    const vis = farVis(side, y);
    if (vis <= 0.02) return null;
    const tilt = side < 0 ? F.tiltL : F.tiltR;
    const lid = clamp(Math.max(F.lid + F.lidSkew * side, blink));
    const low = Math.max(F.low, clamp((lid - 0.72) / 0.28) * 0.42);
    const outer = cx + side * 1.25 * rx;
    const inner = cx - side * 1.25 * rx;
    const yE = lerp(0.05, 0.55, lid) * ry;
    const outerY = cy + yE + Math.max(0, tilt) * 0.38 * ry * (1 - lid);
    const innerY = cy + yE + Math.max(0, -tilt) * 0.5 * ry * (1 - lid) - Math.max(0, tilt) * 0.12 * ry;
    const yC = cy + lerp(-2.05, 0.75, lid) * ry;
    const upper = `M ${inner} ${innerY} Q ${cx} ${yC} ${outer} ${outerY}`;
    const lowE = cy + lerp(0.2, 0.5, low) * ry;
    const lowC = cy + lerp(2.0, -0.8, low) * ry;
    const lower = `M ${inner} ${lowE} Q ${cx} ${lowC} ${outer} ${lowE}`;
    const ir = 0.74 * rx * (0.85 + 0.15 * F.pupil) * (F.pupil < 1 ? 0.75 + 0.25 * F.pupil : 1);
    const ix = cx + F.gx * 0.36 * rx + y * 0.2 * rx;
    const iy = cy + F.gy * 0.3 * ry + 0.05 * ry;
    const big = ry * 0.98 > ir ? 1 : 0.9;
    const top = cy - ry * 1.4;
    const bot = cy + ry * 1.4;
    const id = `${uid}e${side}`;
    // a point on the lash curve near the outer end, for the flick
    const tq = 0.94;
    const fxp = (1 - tq) ** 2 * inner + 2 * (1 - tq) * tq * cx + tq * tq * outer;
    const fyp = (1 - tq) ** 2 * innerY + 2 * (1 - tq) * tq * yC + tq * tq * outerY;
    return (
      <g key={side} opacity={vis}>
        <clipPath id={id}>
          <ellipse cx={cx} cy={cy} rx={rx} ry={ry} />
        </clipPath>
        <clipPath id={id + 'x'}>
          <ellipse cx={cx} cy={cy} rx={rx * 1.14} ry={ry * 1.1} />
        </clipPath>
        <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={WHITE} stroke={darken(L.skin, 0.5)} strokeWidth={0.9 * s} />
        <g clipPath={`url(#${id})`}>
          <ellipse cx={ix} cy={iy} rx={ir} ry={ir * 1.06 * big} fill={L.iris} />
          <ellipse cx={ix} cy={iy + ir * 0.12} rx={ir * 0.56} ry={ir * 0.6} fill={darken(L.iris, 0.6)} />
          <ellipse cx={ix} cy={iy + ir * 0.55} rx={ir * 0.7} ry={ir * 0.32} fill={lighten(L.iris, 0.22)} opacity={0.55} />
          <circle cx={ix + ir * 0.34} cy={iy - ir * 0.36} r={ir * 0.34} fill={WHITE} />
          <circle cx={ix - ir * 0.36} cy={iy + ir * 0.34} r={ir * 0.15} fill={WHITE} />
        </g>
        <g clipPath={`url(#${id}x)`}>
          <path d={`M ${inner - rx} ${top} L ${outer + side * rx} ${top} L ${outer + side * rx} ${outerY} L ${outer} ${outerY} Q ${cx} ${yC} ${inner} ${innerY} L ${inner - side * rx} ${innerY} Z`} fill={skin} />
          {low > 0.02 ? <path d={`M ${inner - side * rx} ${bot} L ${outer + side * rx} ${bot} L ${outer + side * rx} ${lowE} L ${outer} ${lowE} Q ${cx} ${lowC} ${inner} ${lowE} L ${inner - side * rx} ${lowE} Z`} fill={skin} /> : null}
          <path d={upper} stroke={lidLine} strokeWidth={2.5 * s} fill="none" strokeLinecap="round" />
          {low > 0.12 ? <path d={lower} stroke={darken(L.skin, 0.45)} strokeWidth={1.2 * s} fill="none" strokeLinecap="round" opacity={clamp(low * 1.5)} /> : null}
          {F.tear > 0 ? <path d={`M ${cx - 0.8 * rx} ${cy + ry * 0.62} Q ${cx} ${cy + ry * 1.0} ${cx + 0.8 * rx} ${cy + ry * 0.62}`} stroke={TEAR} strokeWidth={1.8 * s} fill="none" opacity={F.tear * 0.9} /> : null}
        </g>
        {L.lashes && lid < 0.75 ? <path d={`M ${fxp} ${fyp} q ${side * 2.2 * s} ${-1.2 * s} ${side * 3.4 * s} ${-3 * s}`} stroke={lidLine} strokeWidth={1.6 * s} fill="none" strokeLinecap="round" /> : null}
        {F.tear > 0.05 ? <Tear x={cx + side * 0.5 * rx} y={cy + ry + 2 * s + ((t * 0.5) % 14) * s * clamp(F.tear)} s={s * (0.8 + 0.4 * F.tear)} o={F.tear} /> : null}
      </g>
    );
  };
  // mouth
  const mx = (0.5 * y) * hw;
  const my = 0.66 * hh + nod * 0.1 * hh;
  const blushO = 0.3 + 0.62 * clamp(F.blush);
  const cheeks = ([-1, 1] as const).map((side) => {
    const vis = farVis(side, y);
    if (vis <= 0.02) return null;
    const cxk = featX(side * 0.63, hw, y);
    return (
      <g key={'c' + side} opacity={vis}>
        <ellipse cx={cxk} cy={0.5 * hh + nod * 0.08 * hh} rx={7 * s * farW(side, y)} ry={4.6 * s} fill={`url(#${uid}bl)`} opacity={blushO} />
        {L.freckles
          ? [[-2.6, -1], [0.4, -1.8], [2.4, 0.6], [-0.6, 1.2]].map(([a, b], i) => (
              <circle key={i} cx={cxk + a * s * farW(side, y)} cy={0.5 * hh + b * s} r={0.62 * s} fill={darken(L.skin, 0.32)} opacity={0.75} />
            ))
          : null}
      </g>
    );
  });
  return (
    <g>
      <radialGradient id={`${uid}bl`}>
        <stop offset="0" stopColor={L.cheek} stopOpacity={0.95} />
        <stop offset="0.6" stopColor={L.cheek} stopOpacity={0.5} />
        <stop offset="1" stopColor={L.cheek} stopOpacity={0} />
      </radialGradient>
      {cheeks}
      {eye(-1)}
      {eye(1)}
      {y <= 0.55 ? <Nose {...p} /> : null}
      {L.mustache ? <Mustache {...p} /> : null}
      <Mouth F={F} x={mx} y={my} s={s * (1 - 0.3 * y)} t={t} uid={uid} skin={L.skin} />
      {L.mole ? <circle cx={featX(L.mole[0], hw, y)} cy={L.mole[1] * hh} r={0.8 * s} fill={darken(L.skin, 0.55)} opacity={farVis(L.mole[0], y)} /> : null}
      {L.specs ? <Specs {...p} /> : null}
      {F.sweat > 0.05 ? <Drop x={hw * 0.84 - y * hw * 0.2} y={-0.28 * hh + Math.sin(t * 0.2) * 0.6} s={s * (0.9 + 0.5 * F.sweat)} o={clamp(F.sweat * 1.4)} /> : null}
    </g>
  );
};

const Tear: React.FC<{ x: number; y: number; s: number; o: number }> = ({ x, y, s, o }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
    <path d="M 0 -3.4 C 1.8 -0.8 2.6 1 0 3 C -2.6 1 -1.8 -0.8 0 -3.4 Z" fill={TEAR} stroke="#4FA8E0" strokeWidth={0.5} />
    <circle cx={-0.6} cy={0.6} r={0.6} fill="#fff" />
  </g>
);
const Drop: React.FC<{ x: number; y: number; s: number; o: number }> = ({ x, y, s, o }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}>
    <path d="M 0 -4.6 C 2.6 -1 3.4 1.4 0 4 C -3.4 1.4 -2.6 -1 0 -4.6 Z" fill="#BFE8FF" stroke="#5BB2E6" strokeWidth={0.6} />
    <path d="M -1 -0.6 Q -1.4 1.4 0 2.2" stroke="#fff" strokeWidth={0.7} fill="none" strokeLinecap="round" />
  </g>
);

const Brows: React.FC<HeadProps> = (p) => {
  const { L, F, hw, hh, yaw: y } = p;
  const col = darken(L.hair, 0.1);
  return (
    <g>
      {([-1, 1] as const).map((side) => {
        const vis = farVis(side, y);
        if (vis <= 0.02) return null;
        const { cx, cy, ry, s } = eyeGeom(p, side);
        const up = side < 0 ? F.browL : F.browR;
        const tilt = side < 0 ? F.tiltL : F.tiltR;
        const bx = cx - side * F.squeeze * 1.6 * s - side * 0.4 * s;
        const by = cy - ry - 4.6 * s - up * 3.6 * s + F.squeeze * 1.2 * s;
        const len = 5.2 * s * farW(side, y) * (L.key === 'coach' ? 1.15 : 1);
        return (
          <ellipse key={side} cx={bx} cy={by} rx={len} ry={2.15 * s * (L.key === 'coach' || L.key === 'seller' ? 1.25 : 1)} fill={col} opacity={vis} transform={`rotate(${side * tilt * 20} ${bx} ${by})`} />
        );
      })}
    </g>
  );
};

const Nose: React.FC<HeadProps> = (p) => {
  const { L, hw, hh, yaw: y, nod, lw, tc, ol } = p;
  const s = hh / 30;
  const ny = 0.46 * hh + nod * 0.12 * hh;
  if (y > 0.55) {
    const nx = (0.92 + 0.06 * y) * hw;
    const r = 3.1 * s;
    return <path d={`M ${nx - 0.4} ${ny - r} A ${r} ${r} 0 0 1 ${nx - 0.4} ${ny + r}`} fill={tc(L.skin)} stroke={ol(L.skin)} strokeWidth={lw} opacity={clamp((y - 0.55) / 0.15)} />;
  }
  const nx = 0.62 * y * hw;
  return (
    <g>
      <ellipse cx={nx} cy={ny} rx={2.5 * s} ry={2.05 * s} fill={darken(tc(L.skin), 0.13)} />
      <circle cx={nx - 0.7 * s} cy={ny - 0.7 * s} r={0.7 * s} fill={lighten(L.skin, 0.55)} opacity={0.8} />
    </g>
  );
};

const Mustache: React.FC<HeadProps> = (p) => {
  const { L, hw, hh, yaw: y, nod } = p;
  const s = hh / 30;
  const mx = 0.55 * y * hw;
  const my = 0.56 * hh + nod * 0.1 * hh;
  const w = 7.5 * s * (1 - 0.35 * y);
  return <path d={`M ${mx} ${my - 1.2 * s} Q ${mx - w * 0.6} ${my - 2.6 * s} ${mx - w} ${my + 1.4 * s} Q ${mx - w * 0.5} ${my + 0.6 * s} ${mx} ${my + 1 * s} Q ${mx + w * 0.5} ${my + 0.6 * s} ${mx + w} ${my + 1.4 * s} Q ${mx + w * 0.6} ${my - 2.6 * s} ${mx} ${my - 1.2 * s} Z`} fill={darken(L.hair, 0.05)} />;
};

const Specs: React.FC<HeadProps> = (p) => {
  const { yaw: y } = p;
  const col = '#2E2A36';
  const eyes = ([-1, 1] as const).map((side) => ({ side, ...eyeGeom(p, side), vis: farVis(side, y) }));
  return (
    <g fill="none" stroke={col} strokeWidth={1.3 * eyes[0].s}>
      {eyes.map((e) => (e.vis > 0.02 ? <circle key={e.side} cx={e.cx} cy={e.cy} r={Math.max(e.rx, e.ry) * 1.25} opacity={e.vis} /> : null))}
      {eyes[0].vis > 0.3 ? <path d={`M ${eyes[0].cx + eyes[0].rx * 1.2} ${eyes[0].cy - 1} Q ${(eyes[0].cx + eyes[1].cx) / 2} ${eyes[0].cy - 3} ${eyes[1].cx - eyes[1].rx * 1.2} ${eyes[1].cy - 1}`} /> : null}
    </g>
  );
};

/** The filled mouth: plum inside, pink tongue, optional teeth; a coloured line when shut. */
const Mouth: React.FC<{ F: FaceP; x: number; y: number; s: number; t: number; uid: string; skin: string }> = ({ F, x, y, s, t, uid, skin }) => {
  const W = 7.6 * s * F.width;
  const lipLine = mix(darken(skin, 0.55), INK_PLUM, 0.5);
  const cL = -F.curve * 3.6 * s + F.skew * 2.6 * s;
  const cR = -F.curve * 3.6 * s - F.skew * 2.6 * s;
  const wob = (i: number) => (F.wobble > 0 ? Math.sin(i * 2.3 + t * 0.9) * F.wobble * 0.9 * s : 0);
  if (F.open < 0.06) {
    const mid = F.curve * 1.9 * s - F.press * 0.4 * s;
    const pts: P[] = [];
    for (let i = 0; i <= 8; i++) {
      const u = i / 8;
      const xx = lerp(-W, W, u);
      const ctrl = 2 * mid - (cL + cR) / 2;
      const yy = (1 - u) ** 2 * cL + 2 * u * (1 - u) * ctrl + u * u * cR;
      pts.push({ x: x + xx, y: y + yy + (i > 0 && i < 8 ? wob(i) : 0) });
    }
    return (
      <g>
        <path d={smooth(pts, false)} stroke={lipLine} strokeWidth={(1.7 + F.press * 1.1) * s} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        {F.press > 0.3 ? <path d={`M ${x - W * 0.3} ${y + 3.2 * s} Q ${x} ${y + 4.2 * s} ${x + W * 0.3} ${y + 3.2 * s}`} stroke={darken(skin, 0.3)} strokeWidth={0.8 * s} fill="none" opacity={F.press * 0.7} strokeLinecap="round" /> : null}
        {F.curve > 0.4 ? [-1, 1].map((sd) => <path key={sd} d={`M ${x + sd * (W + 0.4 * s)} ${y + (sd < 0 ? cL : cR) - 1.2 * s} q ${sd * 1.2 * s} ${1 * s} ${0} ${2.4 * s}`} stroke={lipLine} strokeWidth={0.9 * s} fill="none" strokeLinecap="round" opacity={0.7} />) : null}
      </g>
    );
  }
  const yu = F.curve * 1.0 * s - F.open * 1.8 * s + (F.curve < 0 ? F.curve * 1.2 * s : 0);
  const yd = yu + F.open * 13 * s + Math.max(F.curve, 0) * 3.4 * s;
  const rr = F.round;
  const cLy = lerp(cL, (yu + yd) / 2, rr);
  const cRy = lerp(cR, (yu + yd) / 2, rr);
  const a = 0.5 + 0.42 * rr;
  const ctl = (mid: number) => (mid - (cLy + cRy) / 8) / 0.75;
  const upper: P[] = [];
  const N = 10;
  const yU = ctl(yu);
  const yD = ctl(yd);
  const bez = (u: number, y0: number, y1: number, y3: number): P => {
    const xx = (1 - u) ** 3 * -W + 3 * (1 - u) ** 2 * u * (-W * a) + 3 * (1 - u) * u * u * (W * a) + u ** 3 * W;
    const yy = (1 - u) ** 3 * y0 + 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u * u * y1 + u ** 3 * y3;
    return { x: x + xx, y: y + yy };
  };
  for (let i = 0; i <= N; i++) {
    const q = bez(i / N, cLy, yU, cRy);
    upper.push({ x: q.x, y: q.y + (i > 0 && i < N ? wob(i) : 0) });
  }
  const lower: P[] = [];
  for (let i = N; i >= 0; i--) lower.push(bez(i / N, cLy, yD, cRy));
  const f2 = (q: P) => `${q.x.toFixed(2)} ${q.y.toFixed(2)}`;
  const d = `M ${f2(upper[0])} ` + upper.slice(1).map((q) => `L ${f2(q)}`).join(' ') + ' ' + lower.slice(1).map((q) => `L ${f2(q)}`).join(' ') + ' Z';
  const id = `${uid}m`;
  return (
    <g>
      <clipPath id={id}>
        <path d={d} />
      </clipPath>
      <path d={d} fill={INK_PLUM} />
      <g clipPath={`url(#${id})`}>
        {F.teeth > 0.05 ? <rect x={x - W} y={y + Math.min(yu, cLy, cRy) - 3 * s} width={W * 2} height={3 * s + F.teeth * 2.8 * s + (yu - Math.min(yu, cLy, cRy))} fill={WHITE} /> : null}
        <ellipse cx={x + F.skew * 1.5 * s} cy={y + yd + 0.6 * s} rx={W * 0.62} ry={Math.max(1.5 * s, F.open * 4 * s)} fill={TONGUE} />
      </g>
      <path d={d} fill="none" stroke={darken(INK_PLUM, 0.35)} strokeWidth={1.05 * s} strokeLinejoin="round" />
    </g>
  );
};

const Ears = (p: HeadProps): { behind: React.ReactNode; front: React.ReactNode } => {
  const { L, hw, hh, yaw: y, lw, tc, ol, sil } = p;
  const s = hh / 30;
  const hidden = L.hairStyle === 'long' || L.hairStyle === 'bob';
  // seen from the side the ear joins the face: outline only on its back half, the hair at the nape tucks over it
  const ear = (cx: number, key: string, o = 1, joined = false) => (
    <g key={key} opacity={o}>
      <ellipse cx={cx} cy={0.16 * hh} rx={4.4 * s} ry={6.4 * s} fill={tc(L.skin)} stroke={joined ? 'none' : ol(L.skin)} strokeWidth={lw} />
      {joined ? <path d={`M ${cx} ${0.16 * hh - 6.4 * s} A ${4.4 * s} ${6.4 * s} 0 0 0 ${cx} ${0.16 * hh + 6.4 * s}`} fill="none" stroke={ol(L.skin)} strokeWidth={lw} strokeLinecap="round" /> : null}
      {sil ? null : <path d={`M ${cx - 1 * s} ${0.16 * hh - 3 * s} q ${2.4 * s} ${2.6 * s} ${0} ${5.4 * s}`} stroke={darken(tc(L.skin), 0.25)} strokeWidth={1 * s} fill="none" strokeLinecap="round" />}
    </g>
  );
  if (hidden) return { behind: null, front: null };
  if (y < 0.35)
    return {
      behind: (
        <g>
          {ear((-0.97 + 0.86 * y ** 2.2) * hw, 'l')}
          {y < 0.3 ? ear((0.97 - 0.9 * y) * hw, 'r') : null}
        </g>
      ),
      front: null,
    };
  return { behind: null, front: ear((-0.97 + 0.86 * y ** 2.2) * hw, 'l', 1, true) };
};

// ------------------------------------------------------------------ hair
const Hair = (p: HeadProps): { back: React.ReactNode; front: React.ReactNode } => {
  const { L, hw, hh, yaw: y, sway, lw, tc, ol, sil, t } = p;
  const H = tc(L.hair);
  const O = ol(L.hair);
  const shine = sil ? H : lighten(H, 0.28);
  const acc = tc(L.acc ?? '#C9A24A');
  const U = (u: number, v: number, dx = 0): P => ({ x: u * hw + dx, y: v * hh });
  const fdx = y * 0.2 * hw; // front hair follows the face
  const bdx = -y * 0.28 * hw; // back hair stays behind
  const capTop = (pad: number, v0: number, dx: number): P[] => [
    U(-1.04 - pad, v0, dx), U(-1.06 - pad, -0.6, dx), U(-0.82 - pad * 0.6, -1.02 - pad, dx), U(-0.35, -1.12 - pad, dx), U(0.35, -1.12 - pad, dx), U(0.82 + pad * 0.6, -1.02 - pad, dx), U(1.06 + pad, -0.6, dx), U(1.04 + pad, v0, dx),
  ];
  const fill = (d: string, key: string, c = H, o = O) => <path key={key} d={d} fill={c} stroke={o} strokeWidth={lw} strokeLinejoin="round" />;
  const spiky = (pts: P[]) => 'M ' + pts.map((q) => `${q.x.toFixed(2)} ${q.y.toFixed(2)}`).join(' L ') + ' Z';
  const shineArc = (dx: number, key: string, v = -0.86) =>
    sil ? null : <path key={key} d={`M ${(-0.5) * hw + dx} ${v * hh} Q ${0.0 * hw + dx} ${(v - 0.14) * hh} ${0.42 * hw + dx} ${(v - 0.02) * hh}`} stroke={shine} strokeWidth={2.2 * (hh / 30)} fill="none" strokeLinecap="round" opacity={0.45} />;
  const st = L.hairStyle;
  const back: React.ReactNode[] = [];
  const front: React.ReactNode[] = [];
  const idle = Math.sin(t * 0.11) * 3;

  if (y > 0.2 && st !== 'balding' && st !== 'long' && st !== 'bob') {
    // the back of the head as it turns: solid hair from the crown down to the nape, hugging the back edge and stopping
    // behind the ear. It grows with the turn (no transparency, so no ghost of a head at mid turns).
    const ex = -0.97 + 0.86 * y ** 2.2;
    const o = 1.0 + 0.1 * clamp((y - 0.2) / 0.3); // how far it bulges past the skull at the back
    const nape = smooth([U(-0.05, -1.12), U(-0.7, -1.04 - 0.02 * o), U(-o, -0.6), U(-o, 0.0), U(-0.98 - 0.02 * o, 0.42), U(ex - 0.03, 0.36), U(ex - 0.09, 0.02), U(ex + 0.02, -0.42), U(ex * 0.5 - 0.05, -0.88)]);
    front.push(<g key="nape">{fill(nape, 'np', st === 'buzz' || st === 'tuft' ? mix(H, tc(L.skin), 0.15) : H)}</g>);
  }
  if (st === 'sprout') {
    const edge = [[1.04, 0.05], [0.9, -0.34], [0.78, -0.18], [0.62, -0.56], [0.42, -0.48], [0.22, -0.66], [0.02, -0.5], [-0.2, -0.68], [-0.42, -0.52], [-0.62, -0.62], [-0.8, -0.26], [-0.93, -0.38], [-1.04, 0.05]].map(([u, v]) => U(u, v, fdx));
    front.push(fill(spiky([...capTop(0.04, 0.05, fdx * 0.6), ...edge]), 'cap'));
    // the sprout: a curled tuft from the crown, swinging a beat behind
    const base = U(0.05, -1.08, -y * 0.1 * hw);
    const sp = `M ${-0.1 * hw} ${-0.98 * hh} C ${-0.16 * hw} ${-1.42 * hh} ${0.18 * hw} ${-1.78 * hh} ${0.52 * hw} ${-1.66 * hh} C ${0.62 * hw} ${-1.62 * hh} ${0.6 * hw} ${-1.46 * hh} ${0.46 * hw} ${-1.44 * hh} C ${0.4 * hw} ${-1.52 * hh} ${0.3 * hw} ${-1.55 * hh} ${0.22 * hw} ${-1.5 * hh} C ${0.12 * hw} ${-1.4 * hh} ${0.12 * hw} ${-1.2 * hh} ${0.16 * hw} ${-0.98 * hh} Z`;
    front.push(
      <g key="sp" transform={`translate(${-y * 0.1 * hw} 0) rotate(${sway * 0.8 + idle} ${base.x} ${base.y})`}>
        <path d={sp} fill={H} stroke={O} strokeWidth={lw} strokeLinejoin="round" />
        {sil ? null : <path d={`M ${0.0 * hw} ${-1.2 * hh} C ${0.0 * hw} ${-1.45 * hh} ${0.2 * hw} ${-1.62 * hh} ${0.42 * hw} ${-1.6 * hh}`} stroke={shine} strokeWidth={1.6 * (hh / 30)} fill="none" strokeLinecap="round" opacity={0.75} />}
      </g>,
    );
    front.push(shineArc(fdx * 0.6, 'sh'));
  } else if (st === 'bunPin') {
    const bx = (-0.98 - 0.2 * y) * hw;
    const by = 0.12 * hh;
    const r = 0.4 * hw;
    const pin = (x1: number, y1: number, x2: number, y2: number) => <path d={`M ${x1} ${y1} L ${x2} ${y2}`} stroke={acc} strokeWidth={2.6 * (hh / 30)} strokeLinecap="round" />;
    back.push(
      <g key="bun">
        {pin(bx + r * 0.2, by + r * 0.2, bx - r * 1.35, by - r * 1.5)}
        <circle cx={bx} cy={by} r={r} fill={H} stroke={O} strokeWidth={lw} />
        {sil ? null : <path d={`M ${bx - r * 0.6} ${by - r * 0.2} Q ${bx} ${by - r * 0.85} ${bx + r * 0.6} ${by - r * 0.1} M ${bx - r * 0.55} ${by + r * 0.35} Q ${bx + r * 0.05} ${by - r * 0.15} ${bx + r * 0.55} ${by + r * 0.4}`} stroke={shine} strokeWidth={1.2 * (hh / 30)} fill="none" opacity={0.6} strokeLinecap="round" />}
        {pin(bx - r * 0.75, by - r * 0.83, bx - r * 1.35, by - r * 1.5)}
        <circle cx={bx - r * 1.42} cy={by - r * 1.58} r={2.1 * (hh / 30)} fill={darken(acc, 0.15)} stroke={ol(L.acc ?? '#C9A24A')} strokeWidth={lw * 0.7} />
        <path d={`M ${bx + r * 0.85} ${by + r * 0.55} L ${bx + r * 1.25} ${by + r * 0.95}`} stroke={acc} strokeWidth={2.6 * (hh / 30)} strokeLinecap="round" />
      </g>,
    );
    back.push(fill(smooth([U(-1.08, 0.1, bdx), U(-1.12, -0.7, bdx), U(-0.6, -1.14, bdx), U(0.4, -1.12, bdx), U(1.02, -0.66, bdx), U(1.04, 0.1, bdx)]), 'mass'));
    const edge = [[1.03, 0.2], [0.97, -0.26], [0.8, -0.54], [0.5, -0.66], [0.32, -0.82], [0.18, -0.52], [-0.1, -0.42], [-0.36, -0.57], [-0.6, -0.64], [-0.82, -0.4], [-0.96, -0.08], [-1.04, 0.22]].map(([u, v]) => U(u, v, fdx));
    front.push(fill(smooth([...capTop(0.04, 0.14, fdx * 0.6), ...edge]), 'fr'));
    if (!sil)
      front.push(
        <g key="ws" stroke={H} strokeWidth={1.4 * (hh / 30)} fill="none" strokeLinecap="round">
          <path d={`M ${-0.98 * hw + fdx} ${0.0} q ${-2 * (hh / 30)} ${6 * (hh / 30)} ${1.4 * (hh / 30)} ${11 * (hh / 30)}`} transform={`rotate(${sway * 0.4} ${-0.98 * hw} 0)`} />
          <path d={`M ${0.98 * hw + fdx} ${0.0} q ${2 * (hh / 30)} ${6 * (hh / 30)} ${-1.4 * (hh / 30)} ${11 * (hh / 30)}`} transform={`rotate(${sway * 0.4} ${0.98 * hw} 0)`} />
        </g>,
      );
    front.push(shineArc(fdx * 0.6, 'sh'));
  } else if (st === 'cloud') {
    const circ: [number, number, number][] = [];
    for (let i = 0; i <= 10; i++) {
      const a = Math.PI * (1.02 + (i / 10) * 0.96);
      circ.push([Math.cos(a) * 1.0, Math.sin(a) * 0.98 - 0.12, 0.34 + 0.06 * Math.sin(i * 1.7)]);
    }
    circ.push([-0.55, -0.62, 0.3], [-0.2, -0.7, 0.3], [0.18, -0.7, 0.3], [0.55, -0.62, 0.3], [0, -1.12, 0.36]);
    const dx = fdx * 0.5;
    front.push(
      <g key="cl" transform={`rotate(${sway * 0.15} 0 ${-hh})`}>
        {circ.map(([u, v, r], i) => <circle key={'o' + i} cx={u * hw + dx} cy={v * hh} r={r * hw + lw} fill={O} />)}
        {circ.map(([u, v, r], i) => <circle key={'f' + i} cx={u * hw + dx} cy={v * hh} r={r * hw} fill={H} />)}
        {sil ? null : circ.slice(2, 9).map(([u, v, r], i) => <path key={'s' + i} d={`M ${(u - r * 0.4) * hw + dx} ${(v - r * 0.2) * hh} q ${r * 0.3 * hw} ${-r * 0.45 * hh} ${r * 0.7 * hw} ${-r * 0.2 * hh}`} stroke={shine} strokeWidth={1.3 * (hh / 30)} fill="none" opacity={0.55} strokeLinecap="round" />)}
      </g>,
    );
  } else if (st === 'cap') {
    const cd = acc;
    const dome = `M ${-1.06 * hw + fdx * 0.5} ${-0.5 * hh} C ${-1.1 * hw + fdx * 0.5} ${-1.2 * hh} ${1.1 * hw + fdx * 0.5} ${-1.2 * hh} ${1.06 * hw + fdx * 0.5} ${-0.5 * hh} Q ${fdx * 0.5} ${-0.44 * hh} ${-1.06 * hw + fdx * 0.5} ${-0.5 * hh} Z`;
    front.push(fill(dome, 'dome', cd, ol(L.acc ?? '#26324D')));
    if (!sil) {
      front.push(<path key="seam" d={`M ${fdx * 0.8} ${-1.02 * hh} L ${fdx * 0.8} ${-0.5 * hh}`} stroke={lighten(cd, 0.25)} strokeWidth={1 * (hh / 30)} />);
      front.push(<circle key="bt" cx={fdx * 0.5} cy={-1.04 * hh} r={1.6 * (hh / 30)} fill={lighten(cd, 0.2)} />);
      front.push(<path key="pnl" d={`M ${-0.5 * hw + fdx} ${-0.56 * hh} Q ${fdx} ${-0.98 * hh} ${0.5 * hw + fdx} ${-0.56 * hh}`} stroke={'#E9C46A'} strokeWidth={1.3 * (hh / 30)} fill="none" opacity={0.85} />);
    }
    const bcx = y * 0.64 * hw;
    const brx = hw * (0.98 - 0.1 * y);
    const bry = hh * (0.14 - 0.07 * y);
    front.push(<ellipse key="brim" cx={bcx} cy={-0.5 * hh} rx={brx} ry={bry} fill={darken(cd, 0.15)} stroke={ol(L.acc ?? '#26324D')} strokeWidth={lw} />);
  } else if (st === 'long') {
    back.push(fill(smooth([U(-1.1, -0.3, bdx), U(-1.2, 1.0, bdx), U(-1.2, 1.9, bdx), U(-0.4, 2.0, bdx), U(0.4, 2.0, bdx), U(1.2, 1.9, bdx), U(1.2, 1.0, bdx), U(1.1, -0.3, bdx), U(0, -1.2, bdx)]), 'b'));
    const ptsR = [U(0, -0.74, fdx), U(0.5, -0.66, fdx), U(0.84, -0.2, fdx), U(0.86, 0.5, fdx), U(0.92, 1.1, fdx), U(1.12, 1.1, fdx), U(1.12, 0.2, fdx), U(1.08, -0.7, fdx), U(0.5, -1.14, fdx), U(0, -1.14, fdx)];
    const ptsL = ptsR.map((q) => ({ x: -(q.x - fdx) + fdx, y: q.y })).reverse();
    front.push(fill(smooth([...ptsR, ...ptsL.slice(1, -1)]), 'f'));
    if (!sil) front.push(<path key="pt" d={`M ${fdx} ${-1.1 * hh} L ${fdx} ${-0.78 * hh}`} stroke={O} strokeWidth={1 * (hh / 30)} />);
    front.push(shineArc(fdx, 'sh', -0.9));
  } else if (st === 'sidePart') {
    const edge = [[1.04, -0.02], [0.98, -0.42], [0.62, -0.62], [0.36, -0.66], [0.1, -0.62], [-0.3, -0.56], [-0.7, -0.52], [-0.96, -0.36], [-1.04, -0.02]].map(([u, v]) => U(u, v, fdx));
    front.push(fill(smooth([...capTop(0.03, -0.02, fdx * 0.6), ...edge]), 'f'));
    if (!sil) front.push(<path key="pt" d={`M ${0.36 * hw + fdx} ${-0.68 * hh} Q ${0.4 * hw + fdx} ${-0.95 * hh} ${0.3 * hw + fdx} ${-1.1 * hh}`} stroke={O} strokeWidth={1.1 * (hh / 30)} fill="none" />);
    front.push(shineArc(fdx * 0.6, 'sh'));
  } else if (st === 'bob') {
    back.push(fill(smooth([U(-1.16, 0.8, bdx), U(-1.2, -0.4, bdx), U(-0.7, -1.14, bdx), U(0.7, -1.14, bdx), U(1.2, -0.4, bdx), U(1.16, 0.8, bdx), U(0.6, 0.86, bdx), U(-0.6, 0.86, bdx)]), 'b'));
    const r = [U(1.14, 0.8, fdx), U(0.88, 0.82, fdx), U(0.86, -0.1, fdx), U(0.78, -0.46, fdx), U(0.3, -0.5, fdx), U(-0.3, -0.5, fdx), U(-0.78, -0.46, fdx), U(-0.86, -0.1, fdx), U(-0.88, 0.82, fdx), U(-1.14, 0.8, fdx), U(-1.12, -0.6, fdx), U(-0.6, -1.14, fdx), U(0.6, -1.14, fdx), U(1.12, -0.6, fdx)];
    front.push(fill(smooth(r), 'f'));
    front.push(shineArc(fdx, 'sh', -0.88));
  } else if (st === 'buzz') {
    const c = mix(H, tc(L.skin), 0.18);
    front.push(fill(smooth([...capTop(0.01, -0.3, fdx * 0.5), U(0.9, -0.5, fdx * 0.5), U(0.4, -0.66, fdx * 0.5), U(-0.4, -0.66, fdx * 0.5), U(-0.9, -0.5, fdx * 0.5)]), 'f', c, ol(L.hair)));
    if (!sil) front.push(<path key="dots" d={`M ${-0.5 * hw} ${-0.9 * hh} L ${-0.48 * hw} ${-0.88 * hh} M ${0.1 * hw} ${-0.98 * hh} L ${0.12 * hw} ${-0.96 * hh} M ${0.6 * hw} ${-0.82 * hh} L ${0.62 * hw} ${-0.8 * hh}`} stroke={lighten(c, 0.3)} strokeWidth={1.4 * (hh / 30)} strokeLinecap="round" />);
  } else if (st === 'tuft') {
    const c = mix(H, tc(L.skin), 0.12);
    front.push(fill(smooth([...capTop(0.01, -0.3, fdx * 0.5), U(0.9, -0.52, fdx * 0.5), U(0.4, -0.66, fdx * 0.5), U(-0.4, -0.66, fdx * 0.5), U(-0.9, -0.52, fdx * 0.5)]), 'f', c, ol(L.hair)));
    front.push(
      <g key="tf" transform={`rotate(${sway * 0.6 + idle} ${0.1 * hw} ${-1.0 * hh})`}>
        {fill(`M ${-0.2 * hw + fdx * 0.5} ${-0.92 * hh} Q ${-0.1 * hw} ${-1.5 * hh} ${0.42 * hw + fdx * 0.5} ${-1.38 * hh} Q ${0.1 * hw} ${-1.28 * hh} ${0.16 * hw + fdx * 0.5} ${-0.95 * hh} Z`, 'tuft', c, ol(L.hair))}
      </g>,
    );
  } else if (st === 'ponytail') {
    const px = 0.7 * hw + bdx * 1.4;
    back.push(
      <g key="pt" transform={`rotate(${sway * 0.9 + idle} ${px} ${-0.8 * hh})`}>
        {fill(smooth([U(0.5, -1.0, bdx * 1.4), U(1.5, -1.0, bdx * 1.4), U(1.6, 0.0, bdx * 1.4), U(1.4, 0.9, bdx * 1.4), U(1.18, 0.1, bdx * 1.4), U(0.9, -0.5, bdx * 1.4)]), 'tail')}
        <circle cx={px + 0.2 * hw} cy={-0.92 * hh} r={2.6 * (hh / 30)} fill={acc} />
      </g>,
    );
    front.push(fill(smooth([...capTop(0.03, -0.05, fdx * 0.6), U(1.0, -0.4, fdx), U(0.6, -0.66, fdx), U(0.05, -0.72, fdx), U(-0.6, -0.66, fdx), U(-1.0, -0.4, fdx)]), 'f'));
    front.push(shineArc(fdx * 0.6, 'sh'));
  } else if (st === 'spiky') {
    const pts: P[] = [U(-1.04, -0.1, fdx * 0.5)];
    for (let i = 0; i <= 8; i++) {
      const a = Math.PI * (1.06 + (i / 8) * 0.88);
      const r1 = 1.0;
      const r2 = 1.38 + 0.08 * Math.sin(i * 2.1);
      pts.push(U(Math.cos(a) * r1 * 1.04, Math.sin(a) * r1 - 0.12, fdx * 0.5));
      if (i < 8) {
        const a2 = Math.PI * (1.06 + ((i + 0.5) / 8) * 0.88);
        pts.push(U(Math.cos(a2) * r2 * 0.9, Math.sin(a2) * r2 - 0.12, fdx * 0.5));
      }
    }
    pts.push(U(1.04, -0.1, fdx * 0.5), U(0.7, -0.56, fdx), U(0.3, -0.48, fdx), U(-0.2, -0.6, fdx), U(-0.7, -0.5, fdx));
    front.push(fill(spiky(pts), 'f'));
  } else if (st === 'twinBuns') {
    [-1, 1].forEach((sd) => {
      const cxB = sd * 0.62 * hw + fdx * 0.4;
      back.push(
        <g key={'b' + sd}>
          <circle cx={cxB} cy={-1.02 * hh} r={0.3 * hw} fill={H} stroke={O} strokeWidth={lw} />
          <path d={`M ${cxB - 0.22 * hw} ${-0.82 * hh} Q ${cxB} ${-0.74 * hh} ${cxB + 0.22 * hw} ${-0.82 * hh}`} stroke={acc} strokeWidth={2.2 * (hh / 30)} fill="none" strokeLinecap="round" />
        </g>,
      );
    });
    front.push(fill(smooth([...capTop(0.03, 0.1, fdx * 0.6), U(1.0, -0.2, fdx), U(0.9, -0.5, fdx), U(0.4, -0.48, fdx), U(0, -0.52, fdx), U(-0.4, -0.48, fdx), U(-0.9, -0.5, fdx), U(-1.0, -0.2, fdx)]), 'f'));
    front.push(shineArc(fdx * 0.6, 'sh'));
  } else if (st === 'balding') {
    [-1, 1].forEach((sd) => front.push(fill(smooth([U(sd * 1.06, 0.18, fdx * 0.3), U(sd * 1.1, -0.42, fdx * 0.3), U(sd * 0.86, -0.62, fdx * 0.3), U(sd * 0.82, -0.3, fdx * 0.3), U(sd * 0.9, 0.1, fdx * 0.3)]), 'side' + sd)));
    if (!sil) {
      front.push(<ellipse key="shine" cx={-0.25 * hw + fdx * 0.5} cy={-0.8 * hh} rx={0.22 * hw} ry={0.08 * hh} fill={lighten(L.skin, 0.6)} opacity={0.8} transform={`rotate(-14 ${-0.25 * hw} ${-0.8 * hh})`} />);
      front.push(<path key="hr" d={`M ${-0.05 * hw + fdx * 0.5} ${-1.0 * hh} q ${0.1 * hw} ${-0.25 * hh} ${0.3 * hw} ${-0.18 * hh} M ${0.1 * hw + fdx * 0.5} ${-1.0 * hh} q ${0.15 * hw} ${-0.2 * hh} ${0.32 * hw} ${-0.06 * hh}`} stroke={H} strokeWidth={1.2 * (hh / 30)} fill="none" strokeLinecap="round" />);
    }
  } else if (st === 'headband') {
    const pts: P[] = [U(-1.06, -0.5, fdx * 0.5)];
    for (let i = 0; i <= 10; i++) {
      const a = Math.PI * (1.04 + (i / 10) * 0.92);
      const r = i % 2 === 0 ? 1.18 : 1.04;
      pts.push(U(Math.cos(a) * r, Math.sin(a) * r - 0.06, fdx * 0.5));
    }
    pts.push(U(1.06, -0.5, fdx * 0.5));
    front.push(fill(spiky(pts), 'f'));
    front.push(<path key="band" d={`M ${-1.05 * hw + fdx * 0.5} ${-0.56 * hh} Q ${fdx * 0.5} ${-0.72 * hh} ${1.05 * hw + fdx * 0.5} ${-0.56 * hh} L ${1.02 * hw + fdx * 0.5} ${-0.4 * hh} Q ${fdx * 0.5} ${-0.56 * hh} ${-1.02 * hw + fdx * 0.5} ${-0.4 * hh} Z`} fill={acc} stroke={ol(L.acc ?? '#F2F2F2')} strokeWidth={lw} />);
  }
  return { back: <g>{back}</g>, front: <g>{front}</g> };
};

// ------------------------------------------------------------------ symbols
export const Symbols: React.FC<{ kinds: SymKind[]; pop: number; t: number; at: ReturnType<typeof nvPoints>; k: number; hw: number; hh: number; facing: 1 | -1 }> = ({ kinds, pop, t, at, k, hw, hh, facing }) => {
  const c = at.headCentre;
  const R = hw * k;
  const S = (hh / 30) * k; // px per face unit
  const out: React.ReactNode[] = [];
  kinds.forEach((kind, i) => {
    const side = (i % 2 === 0 ? 1 : -1) * facing;
    const bobY = Math.sin(t * 0.15 + i) * 2 * S * 0.3;
    if (kind === 'heart') {
      const x = c.x + side * R * 1.25;
      const y = c.y - R * 0.7 + bobY - pop * S * 2;
      out.push(<path key={i} transform={`translate(${x} ${y}) scale(${S * 0.9 * pop})`} d="M 0 4 C -7 -1 -6 -8 -1.6 -7 C 0 -6.6 0 -5 0 -4.2 C 0 -5 0 -6.6 1.6 -7 C 6 -8 7 -1 0 4 Z" fill="#FF6F8A" stroke="#C2385A" strokeWidth={0.7} />);
    }
    if (kind === 'bang' || kind === 'question') {
      const x = c.x + side * R * 1.3;
      const y = c.y - R * 0.85;
      out.push(
        <g key={i} transform={`translate(${x} ${y}) rotate(${side * 10}) scale(${S * pop})`}>
          <text x={0} y={0} textAnchor="middle" fontFamily="Be Vietnam Pro, sans-serif" fontWeight={800} fontSize={30} fill="#FFB347" stroke="#7A3B12" strokeWidth={1.8} paintOrder="stroke">{kind === 'bang' ? '!' : '?'}</text>
        </g>,
      );
    }
    if (kind === 'sweat') out.push(<Drop key={i} x={c.x + side * R * 1.15} y={c.y - R * 0.4 + ((t * 0.4) % 6) * S * 0.3} s={S * 1.3 * pop} o={1} />);
    if (kind === 'sparkle')
      [0, 1, 2].forEach((j) => {
        const a = -0.5 + j * 0.6;
        const x = c.x + Math.cos(a - Math.PI / 2) * R * 1.45 * side;
        const y = c.y + Math.sin(a - Math.PI / 2) * R * 1.2;
        const tw = 0.6 + 0.4 * Math.sin(t * 0.3 + j * 2);
        out.push(<path key={i + '-' + j} transform={`translate(${x} ${y}) scale(${S * 0.55 * pop * tw})`} d="M 0 -6 Q 1 -1 6 0 Q 1 1 0 6 Q -1 1 -6 0 Q -1 -1 0 -6 Z" fill="#FFE7A0" stroke="#E0A040" strokeWidth={0.6} />);
      });
    if (kind === 'gloom')
      [-0.4, -0.1, 0.2].forEach((u, j) =>
        out.push(<path key={i + '-' + j} d={`M ${c.x + u * R} ${c.y - R * 0.95} l 0 ${R * (0.32 + 0.06 * j) * pop}`} stroke="#5E6FB8" strokeWidth={S * 1.4} strokeLinecap="round" opacity={0.75} />),
      );
    if (kind === 'steam')
      [-1, 1].forEach((sd, j) => {
        const r = ((t * 0.08 + j * 0.5) % 1);
        out.push(<circle key={i + '-' + j} cx={c.x + sd * R * (0.9 + r * 0.4)} cy={c.y - R * (0.9 + r * 0.6)} r={S * (2 + r * 3) * pop} fill="#EDEFF5" opacity={(1 - r) * 0.85} />);
      });
    if (kind === 'zzz')
      ['z', 'z', 'Z'].forEach((ch, j) =>
        out.push(<text key={i + '-' + j} x={c.x + side * R * (1.0 + j * 0.3)} y={c.y - R * (1.0 + j * 0.35) + bobY} fontFamily="Be Vietnam Pro, sans-serif" fontWeight={800} fontSize={S * (6 + j * 2) * pop} fill="#C9D6FF" opacity={0.9}>{ch}</text>),
      );
  });
  return <g>{out}</g>;
};

// ------------------------------------------------------------------ the height tag
const PAPER = '#efe2c4';
const INK = '#14101c';
const AMBER = '#FFB347';
const CORAL = '#ff6a55';

/**
 * The tag's state after some lies: start cm, lie frames; each lie drops `step` cm. hot 1→0 over `hold` frames (the
 * coral), roll 0→1 over 5 frames (old number slides up, new comes from below), and the body settles 1 cm with a little
 * overshoot (shown), plus a landing squash.
 */
export const tickAt = (f: number, start: number, lies: number[], o: { step?: number; hold?: number; roll?: number; settle?: number } = {}) => {
  const step = o.step ?? 1;
  const hold = o.hold ?? 14;
  let cm = start;
  let last = -1e9;
  for (const l of lies) {
    if (f >= l) {
      cm -= step;
      last = l;
    }
  }
  const dt = f - last;
  const hot = dt >= 0 && dt < hold ? 1 - dt / hold : 0;
  const roll = clamp(dt / (o.roll ?? 5));
  const sp = clamp(dt / (o.settle ?? 8));
  const shown = last < -1e8 ? cm : cm + step * (1 - backOut(sp));
  const squash = last < -1e8 ? 0 : 0.045 * Math.sin(Math.PI * clamp(dt / 6)) * (dt < 6 ? 1 : 0);
  return { cm, prev: cm + step, hot, roll, shown, squash, last };
};

/** Goha's height tag in SVG: a cut-corner ticket on a notch pointing down at (x, y), ruler ticks along the foot. */
export const HeightTag2: React.FC<{ x: number; y: number; cm: number; prev?: number; hot?: number; roll?: number; scale?: number; decimals?: number; unit?: string; lead?: number }> = ({
  x, y, cm, prev, hot = 0, roll = 1, scale = 1, decimals = 0, unit = 'cm', lead = 0,
}) => {
  const uid = 'tg' + React.useId().replace(/[^a-zA-Z0-9]/g, '');
  const W = 236;
  const H = 92;
  const N = 20;
  const cut = 20;
  const x0 = -W / 2;
  const x1 = W / 2;
  const yB = -N;
  const y0 = yB - H;
  const shape = `M ${x0} ${y0} L ${x1 - cut} ${y0} L ${x1} ${y0 + cut} L ${x1} ${yB} L 18 ${yB} L 0 0 L -18 ${yB} L ${x0} ${yB} Z`;
  const bg = mix(PAPER, CORAL, hot > 0.02 ? Math.min(1, hot * 1.6) : 0);
  const bar = mix(AMBER, INK, hot > 0.02 ? 1 : 0);
  const ink = mix(INK, PAPER, hot > 0.4 ? 1 : 0);
  const num = (v: number) => v.toFixed(decimals);
  const base = yB - 30;
  const rollY = (1 - easeOut(roll)) * 56;
  const showPrev = prev !== undefined && roll < 1;
  const label = (v: number, dy: number, key: string) => (
    <text key={key} x={14} y={base + dy} textAnchor="middle" fill={ink}>
      <tspan fontFamily="Be Vietnam Pro, sans-serif" fontWeight={800} fontSize={52}>{num(v)}</tspan>
      <tspan fontFamily="IBM Plex Mono, monospace" fontSize={24} dx={8}>{unit}</tspan>
    </text>
  );
  return (
    <g>
      {lead > 1 ? (
        // the leader: from the notch down to the exact skull top (hair, buns and caps don't count toward the height)
        <g>
          <line x1={x} y1={y} x2={x} y2={y + lead} stroke={INK} strokeWidth={Math.max(1.5, 2.4 * scale)} strokeDasharray={`${5 * scale + 2} ${4 * scale + 2}`} opacity={0.55} />
          <line x1={x - 9 * scale - 3} y1={y + lead} x2={x + 9 * scale + 3} y2={y + lead} stroke={INK} strokeWidth={Math.max(1.5, 2.4 * scale)} opacity={0.7} strokeLinecap="round" />
        </g>
      ) : null}
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      <filter id={`${uid}sh`} x="-30%" y="-30%" width="160%" height="170%">
        <feDropShadow dx="0" dy="8" stdDeviation="8" floodColor="#08060e" floodOpacity="0.45" />
      </filter>
      <clipPath id={`${uid}c`}>
        <path d={shape} />
      </clipPath>
      <clipPath id={`${uid}w`}>
        <rect x={x0 + 16} y={y0 + 8} width={W - 30} height={H - 26} />
      </clipPath>
      <path d={shape} fill={bg} filter={`url(#${uid}sh)`} />
      <g clipPath={`url(#${uid}c)`}>
        <rect x={x0} y={y0} width={14} height={H} fill={bar} />
        {Array.from({ length: 22 }, (_, i) => {
          const tx = x0 + 26 + i * 9.2;
          if (tx > x1 - 12) return null;
          const long = i % 5 === 0;
          return <rect key={i} x={tx} y={yB - (long ? 15 : 8)} width={2.4} height={long ? 15 : 8} fill={ink} opacity={0.42} />;
        })}
      </g>
      <g clipPath={`url(#${uid}w)`}>
        {showPrev ? label(prev, -easeOut(roll) * 56, 'p') : null}
        {label(cm, showPrev ? rollY : 0, 'c')}
      </g>
    </g>
    </g>
  );
};

/** How far (cm) every tag floats above its skull: one lift for everyone, taller than the highest hair (the sprout). */
export const TAG_LIFT_CM = 24;

/**
 * Where to hang a tag over a person: the notch sits at the skull top + one common lift (TAG_LIFT_CM + `gap` px), so tags in a
 * frame line up in the order of the cm heights (hair, buns, pins and caps never count). `lead` is the leader length down to
 * the skull: spread the result into the tag, `<HeightTag2 {...tagSpot(p)} cm={...} />`.
 */
export const tagSpot = (p: Pick<NvProps, 'who' | 'x' | 'floor' | 'pxPerCm' | 'cm' | 'body' | 'yaw' | 'facing' | 'seat'>, gap = 14) => {
  const pt = nvPoints(p);
  const lead = TAG_LIFT_CM * p.pxPerCm + gap;
  return { x: pt.skull.x, y: pt.skull.y - lead, lead };
};
