import React from 'react';
import { clamp, lerp, kf, rnd } from './anim';
import { Cam, WIDE, Layer, mixCam, clampCam } from './sets2d/cam';
import { mixHex } from './sets2d/atmo';

// Máy quay 2.5D cho các bối cảnh vẽ phẳng (dựng trên sets2d/cam.tsx, không thay nó). Chuẩn rút từ kênh awaken
// (plans/reports/awaken-bam-1s-6oZ-261106.md): máy GIỮ YÊN TUYỆT ĐỐI, chạy MỘT CÚ dứt khoát (phóng 1,5–2,3 lần trong
// 1,7–2,2 s, ease vào–ra) rồi lại giữ; một bối cảnh sống lâu, máy chạy liền qua nhiều nhát cắt. Mọi hàm ở đây là hàm
// thuần của khung hình (cùng khung luôn ra cùng hình), máy đọc theo ĐỒNG HỒ CẢ PHIM (frame toàn cục, `shotStart + t`).
// Gồm: camTrack (giữ–chạy–giữ), Depth (lớp theo độ sâu + nhoè + kéo nét), EdgeFg (tiền cảnh che mép), Smear/WhipPan
// (quét nhoè), PushThrough/Portal (chui qua ô), Dip (dip màu đổi chương), Flight/FlightFx (bay nhiều cấp).
// Hướng dẫn cho người vẽ cảnh: studio/out/lie-shrink/25d/may/ghi-chu.md. Bảng xem thử: composition XemMay25D.

// ------------------------------------------------------------------ ease
export type Ease = (u: number) => number;

/** Ease vào–ra luỹ thừa k: đỉnh tốc độ bằng k lần tốc độ trung bình (awaken đo được khoảng 2,1). */
export const inOutPow = (k: number): Ease => (u) => {
  const x = clamp(u);
  return x < 0.5 ? Math.pow(2 * x, k) / 2 : 1 - Math.pow(2 - 2 * x, k) / 2;
};

/** Vào–ra có lấy đà: lùi nhẹ ~4 % quãng chạy trước khi đi, vượt ~4 % rồi về (c = 1). */
export const backInOut = (c = 1): Ease => (u) => {
  const x = clamp(u);
  const c2 = c * 1.525;
  return x < 0.5 ? (Math.pow(2 * x, 2) * ((c2 + 1) * 2 * x - c2)) / 2 : (Math.pow(2 * x - 2, 2) * ((c2 + 1) * (2 * x - 2) + c2) + 2) / 2;
};

export const EASE = {
  /** mặc định cho cú máy: vào–ra mạnh, đỉnh tốc 2,4 lần trung bình */
  cam: inOutPow(2.4),
  /** dứt khoát hơn (đỉnh 3,2): cú lia nhanh, quét */
  snap: inOutPow(3.2),
  /** êm (đỉnh 1,8): trôi chậm 5–15 s */
  soft: inOutPow(1.8),
  /** lấy đà nhẹ rồi vượt nhẹ */
  antic: backInOut(1),
  /** tăng tốc tới cuối: lao vào một ô */
  in: (u: number) => Math.pow(clamp(u), 2.2),
  /** hãm dần: kéo lùi mở thế giới sau một cú cắt */
  out: (u: number) => 1 - Math.pow(1 - clamp(u), 2.2),
  linear: (u: number) => clamp(u),
};
export type EaseName = keyof typeof EASE;
const easeOf = (e?: EaseName | Ease): Ease => (typeof e === 'function' ? e : EASE[e ?? 'cam']);

// ------------------------------------------------------------------ 1. máy giữ–chạy–giữ
export type Bounds = { x0: number; x1: number; y0: number; y1: number };

/** Một khoá máy: [khung bắt đầu chạy (đồng hồ cả phim), máy đích, độ dài chạy (mặc định RUN), ease]. */
export type CamKey = [at: number, cam: Cam, len?: number, ease?: EaseName | Ease];

/** Độ dài mặc định của một cú máy: 60 khung = 2 s (awaken 1,7–2,2 s). */
export const RUN = 60;

type Seg = { a: Cam; b: Cam; at: number; len: number; e: Ease };
const segAt = (s: Seg, f: number): Cam => mixCam(s.a, s.b, s.e(clamp((f - s.at) / Math.max(1, s.len))));

/**
 * Máy giữ–chạy–giữ. Khoá đầu là máy lúc mở (khung của nó chỉ để xếp thứ tự). Khoá i bắt đầu chạy từ chỗ máy đang
 * đứng ở khung `at` (kể cả khi cú trước chưa xong) tới máy đích trong `len` khung; ngoài các cú chạy máy đứng yên
 * tuyệt đối (không thở). z nội suy theo log. `bounds` kẹp máy sau nội suy để không lộ mép giữa cú chạy.
 */
export const camTrack = (f: number, keys: CamKey[], bounds?: Bounds): Cam => {
  if (!keys.length) return WIDE;
  let seg: Seg | null = null;
  for (let i = 1; i < keys.length; i++) {
    const [at, cam, len = RUN, e] = keys[i];
    if (at > f) break;
    seg = { a: seg ? segAt(seg, at) : keys[0][1], b: cam, at, len, e: easeOf(e) };
  }
  const c = seg ? segAt(seg, f) : keys[0][1];
  return bounds ? clampCam(c, bounds) : c;
};

/** Vận tốc máy ở khung f (so với f − 1), tính trên màn hình: vx, vy px/khung (dương = máy sang phải/xuống), vz log-zoom/khung. */
export type CamVel = { vx: number; vy: number; vz: number; speed: number };
export const camVel = (f: number, keys: CamKey[], bounds?: Bounds): CamVel => {
  const a = camTrack(f - 1, keys, bounds);
  const b = camTrack(f, keys, bounds);
  const vx = (b.x - a.x) * b.z;
  const vy = (b.y - a.y) * b.z;
  return { vx, vy, vz: Math.log(b.z / a.z), speed: Math.hypot(vx, vy) };
};

/**
 * Độ «yên» 0..1 cho chip/chữ phủ: 1 khi máy giữ, mờ về 0 trong `lead` khung trước mỗi cú chạy, hiện lại `tail` khung
 * sau khi dừng (awaken: chip mờ ngay trước khi máy chạy, cái mới hiện ngay khi máy dừng).
 */
export const camCalm = (f: number, keys: CamKey[], lead = 6, tail = 4): number => {
  let o = 1;
  for (let i = 1; i < keys.length; i++) {
    const [at, , len = RUN] = keys[i];
    const fadeOut = 1 - clamp((f - (at - lead)) / Math.max(1, lead));
    const fadeIn = clamp((f - (at + len)) / Math.max(1, tail));
    o = Math.min(o, f < at ? fadeOut : f < at + len ? 0 : fadeIn);
  }
  return o;
};

/**
 * Đồng hồ máy khi có cảnh chèn: trừ đi các đoạn chèn [a, b) đã qua, để máy đang chạy dở thì dừng lại trong lúc chèn và
 * quay về ĐÚNG khung cũ. Viết khoá theo đồng hồ này: camTrack(trackClock(f, chen), keys). Chèn lúc máy đang giữ thì
 * không cần: máy giữ tuyệt đối nên tự về đúng khung.
 */
export const trackClock = (f: number, inserts: [number, number][]): number => {
  let g = f;
  for (const [a, b] of inserts) g -= clamp(f, a, b) - a;
  return g;
};

/** Khoá quay về đúng máy của khoá i (sau một cú đẩy vào chi tiết). */
export const backTo = (at: number, keys: CamKey[], i: number, len?: number, ease?: EaseName | Ease): CamKey => [at, keys[i][1], len, ease];

// ------------------------------------------------------------------ 2. lớp theo độ sâu, nhoè, kéo nét
export type DepthOpt = {
  /** px nhoè cho mỗi đơn vị |p − focus| ở zoom 1 (mặc định 7) */
  aperture?: number;
  /** hệ số thêm cho lớp ĐỨNG TRƯỚC mặt phẳng nét (mặc định 2,2: tiền cảnh nhoè mạnh hơn hậu cảnh) */
  front?: number;
  /** trần nhoè, px (mặc định 14; đừng quá 20 kẻo render chậm) */
  max?: number;
};
export const DEPTH = { aperture: 7, front: 2.2, max: 14 };

/**
 * Độ nhoè (px màn hình) của lớp độ sâu p khi nét đặt ở `focus`. Hệ số thị sai p tỉ lệ 1/khoảng cách nên nhoè thật
 * tỉ lệ |p − focus|; máy phóng (tiêu cự dài) thì trường ảnh mỏng hơn, nhân √z.
 */
export const blurOf = (p: number, focus = 1, z = 1, o: DepthOpt = {}): number => {
  const { aperture = DEPTH.aperture, front = DEPTH.front, max = DEPTH.max } = o;
  const d = p - focus;
  return Math.min(max, aperture * Math.abs(d) * (d > 0 ? front : 1) * Math.sqrt(Math.max(0.5, z)));
};

/** CSS blur cho một nhóm bất kỳ (vd cả lớp hậu của một bối cảnh có sẵn): <g style={depthCss(0.6, focus, cam.z)}>. */
export const depthCss = (p: number, focus = 1, z = 1, o?: DepthOpt): React.CSSProperties | undefined => {
  const b = blurOf(p, focus, z, o);
  return b < 0.4 ? undefined : { filter: `blur(${b.toFixed(1)}px)` };
};

/** Lớp độ sâu p (= Layer của cam.tsx) có nhoè theo khoảng cách tới mặt phẳng nét `focus` (mặc định 1 = nhân vật). */
export const Depth: React.FC<{ cam: Cam; p?: number; focus?: number; opt?: DepthOpt; opacity?: number; children?: React.ReactNode }> = ({ cam, p = 1, focus = 1, opt, opacity, children }) => (
  <g style={depthCss(p, focus, cam.z, opt)}>
    <Layer cam={cam} p={p} opacity={opacity}>
      {children}
    </Layer>
  </g>
);

/** Kéo nét: mặt phẳng nét theo thời gian từ các khoá [khung, focus]; mặc định ease cam. */
export const focusTrack = (f: number, keys: [number, number][], ease: Ease = EASE.cam): number => kf(f, keys, ease);

// ------------------------------------------------------------------ 3. tiền cảnh che mép
export type FgKind = 'tu' | 'la' | 'cot' | 'cua';
export type EdgeFgProps = {
  cam: Cam;
  /** máy mà ở đó vật nằm đúng mép khung (thường là máy của khoá giữ đầu); mặc định WIDE */
  at?: Cam;
  /** tu: mép tủ, la: chùm lá, cot: cột tròn, cua: khung cửa bao quanh khung hình */
  kind: FgKind;
  side?: 'left' | 'right';
  /** lá mọc từ trên xuống (top) hay từ dưới lên (bottom) */
  v?: 'top' | 'bottom';
  /** màu chính; sáng/tối tự trộn. Nên tối hơn cảnh, cùng tông */
  c: string;
  /** độ sâu, 1,4–1,8 (mặc định 1,6) */
  p?: number;
  /** CSS blur px (mặc định 12, lá 10) */
  blur?: number;
  /** dời dọc (px màn hình ở máy `at`) */
  y?: number;
  /** phóng hình vẽ */
  size?: number;
  o?: number;
  seed?: number;
};

const Tu: React.FC<{ c: string }> = ({ c }) => {
  const hi = mixHex(c, '#FFFFFF', 0.22);
  const lo = mixHex(c, '#000000', 0.3);
  return (
    <g>
      <rect x={-600} y={-900} width={770} height={1800} fill={c} />
      <rect x={110} y={-900} width={34} height={1800} fill={lo} />
      <rect x={144} y={-900} width={26} height={1800} fill={hi} />
      <rect x={80} y={-90} width={16} height={180} rx={8} fill={hi} />
      <rect x={-600} y={-310} width={710} height={18} fill={lo} />
      <rect x={-600} y={330} width={710} height={18} fill={lo} />
    </g>
  );
};

const Cot: React.FC<{ c: string }> = ({ c }) => (
  <g>
    <rect x={-120} y={-900} width={330} height={1800} fill={c} />
    <rect x={10} y={-900} width={70} height={1800} fill={mixHex(c, '#FFFFFF', 0.2)} />
    <rect x={150} y={-900} width={60} height={1800} fill={mixHex(c, '#000000', 0.28)} />
    <rect x={-140} y={430} width={370} height={60} rx={12} fill={mixHex(c, '#000000', 0.15)} />
  </g>
);

/** Khung cửa: neo ở tâm khung hình, hai thanh đứng và lanh tô ôm lấy khung. */
const Cua: React.FC<{ c: string }> = ({ c }) => {
  const hi = mixHex(c, '#FFFFFF', 0.2);
  const lo = mixHex(c, '#000000', 0.3);
  return (
    <g>
      <path d="M -1500 -1000 L 1500 -1000 L 1500 1000 L 820 1000 L 820 -420 L -820 -420 L -820 1000 L -1500 1000 Z" fill={c} />
      <rect x={-830} y={-430} width={22} height={1430} fill={hi} />
      <rect x={808} y={-430} width={22} height={1430} fill={lo} />
      <rect x={-830} y={-430} width={1660} height={20} fill={lo} />
    </g>
  );
};

const La: React.FC<{ c: string; seed: number }> = ({ c, seed }) => (
  <g>
    {Array.from({ length: 11 }).map((_, i) => {
      const L = 240 + rnd(seed, i) * 200;
      const a = -10 + (i / 10) * 95 + (rnd(seed + 3, i) - 0.5) * 14;
      const bx = -40 + rnd(seed + 5, i) * 180;
      const by = -60 + rnd(seed + 7, i) * 90;
      const fill = mixHex(c, i % 3 ? '#000000' : '#FFFFFF', 0.08 + rnd(seed + 9, i) * 0.18);
      return (
        <g key={i} transform={`translate(${bx.toFixed(1)} ${by.toFixed(1)}) rotate(${a.toFixed(1)})`}>
          <path d={`M 0 0 Q ${L * 0.5} ${-L * 0.24} ${L} 0 Q ${L * 0.5} ${L * 0.24} 0 0 Z`} fill={fill} />
          <path d={`M 10 0 L ${L * 0.85} 0`} stroke={mixHex(c, '#FFFFFF', 0.25)} strokeWidth={5} opacity={0.6} />
        </g>
      );
    })}
  </g>
);

/** Điểm thế giới ở lớp p rơi đúng toạ độ màn hình (sx, sy) dưới máy `at`, và độ phóng của lớp đó. */
const anchorAt = (at: Cam, p: number, sx: number, sy: number) => {
  const s = Math.pow(at.z, p);
  return { x: 960 + (at.x - 960) * p + (sx - 960) / s, y: 540 + (at.y - 540) * p + (sy - 540) / s, s };
};

/**
 * Tiền cảnh che mép: vật mờ sát máy (p 1,4–1,8) ở mép khung, vẽ sẵn bốn kiểu nhận màu. Đặt trên cùng (sau lớp tiền
 * của bối cảnh, hoặc thay nó: truyền noFg cho bối cảnh). Máy chạy thì vật trôi nhanh hơn cảnh (thị sai), phóng thì
 * vật to nhanh và đi ra khỏi khung.
 */
export const EdgeFg: React.FC<EdgeFgProps> = ({ cam, at = WIDE, kind, side = 'left', v = 'top', c, p = 1.6, blur, y = 0, size = 1, o = 1, seed = 1 }) => {
  const right = side === 'right';
  const sx = kind === 'cua' ? 960 : right ? 1920 : 0;
  const sy = kind === 'cua' ? 540 : kind === 'la' ? (v === 'top' ? 0 : 1080) : 540;
  const A = anchorAt(at, p, sx, sy + y);
  const flip = `${right && kind !== 'cua' ? ' scale(-1 1)' : ''}${kind === 'la' && v === 'bottom' ? ' scale(1 -1)' : ''}`;
  const b = blur ?? (kind === 'la' ? 10 : 12);
  return (
    <g style={b > 0.4 ? { filter: `blur(${Math.min(20, b)}px)` } : undefined} opacity={o}>
      <Layer cam={cam} p={p}>
        <g transform={`translate(${A.x.toFixed(2)} ${A.y.toFixed(2)}) scale(${(size / A.s).toFixed(5)})${flip}`}>
          {kind === 'tu' ? <Tu c={c} /> : kind === 'cot' ? <Cot c={c} /> : kind === 'cua' ? <Cua c={c} /> : <La c={c} seed={seed} />}
        </g>
      </Layer>
    </g>
  );
};

// ------------------------------------------------------------------ 4. quét nhoè (smear, whip-pan)
const useSafeId = (pre: string) => `${pre}${React.useId().replace(/[^a-zA-Z0-9]/g, '')}`;

/**
 * Nhoè có hướng (vx, vy px/khung trên màn hình) bằng feGaussianBlur. Mặc định nhoè theo hai trục (σx = σ·|cos|,
 * σy = σ·|sin|): rẻ, đúng cho lia ngang/dọc, gần đúng cho chéo. `exact` xoay hệ toạ độ theo hướng chạy để nhoè đúng một
 * hướng (đẹp hơn ở cú chéo nhưng chậm gấp ~4 lần: chỉ dùng cho khoảnh khắc ngắn). Bọc ở cấp màn hình (ngoài mọi phép
 * phóng của máy) nên không vỡ lưới. σ = k·(tốc độ − min), trần `max`: cú đẩy thường (tâm khung trôi < ~25 px/khung)
 * gần như nét, chỉ lia nhanh và whip mới nhoè rõ.
 */
export const DirBlur: React.FC<{ vx: number; vy: number; k?: number; max?: number; min?: number; exact?: boolean; children?: React.ReactNode }> = ({ vx, vy, k = 0.35, max = 40, min = 14, exact = false, children }) => {
  const id = useSafeId('dirb');
  const sp = Math.hypot(vx, vy);
  const sd = Math.min(max, k * (sp - min));
  if (sd < 0.6) return <g>{children}</g>;
  const rot = exact && Math.abs(vy) > 0.02 * sp && Math.abs(vx) > 0.02 * sp;
  const ang = (Math.atan2(vy, vx) * 180) / Math.PI;
  const sx = rot ? sd : (sd * Math.abs(vx)) / sp;
  const sy = rot ? 0 : (sd * Math.abs(vy)) / sp;
  const R = 1150 + 3 * sd;
  const region = rot ? { x: 960 - R, y: 540 - R, width: 2 * R, height: 2 * R } : { x: -3 * sx - 40, y: -3 * sy - 40, width: 2000 + 6 * sx, height: 1160 + 6 * sy };
  const body = (
    <g filter={`url(#${id})`}>
      <g transform={rot ? `rotate(${(-ang).toFixed(2)} 960 540)` : undefined}>{children}</g>
    </g>
  );
  return (
    <g>
      <defs>
        <filter id={id} filterUnits="userSpaceOnUse" {...region} colorInterpolationFilters="sRGB">
          <feGaussianBlur stdDeviation={`${sx.toFixed(2)} ${sy.toFixed(2)}`} />
        </filter>
      </defs>
      {rot ? <g transform={`rotate(${ang.toFixed(2)} 960 540)`}>{body}</g> : body}
    </g>
  );
};

/** Quét nhoè 2 khung: nhoè theo hướng máy chạy, tỉ lệ vận tốc máy lấy từ camVel. Máy giữ hoặc chạy chậm thì nét nguyên. */
export const Smear: React.FC<{ v: CamVel; k?: number; max?: number; min?: number; exact?: boolean; children?: React.ReactNode }> = ({ v, k, max, min, exact, children }) => (
  <DirBlur vx={v.vx} vy={v.vy} k={k} max={max} min={min} exact={exact}>
    {children}
  </DirBlur>
);

const DIRS = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] } as const;
export type WhipDir = keyof typeof DIRS;

/** Một cảnh dời (dx, dy) và cắt gọn trong khung màn hình. */
const Panel: React.FC<{ dx: number; dy: number; children?: React.ReactNode }> = ({ dx, dy, children }) => {
  const id = useSafeId('wp');
  return (
    <g transform={`translate(${dx.toFixed(1)} ${dy.toFixed(1)})`}>
      <defs>
        <clipPath id={id}>
          <rect x={0} y={0} width={1920} height={1080} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>{children}</g>
    </g>
  );
};

/**
 * Chuyển cảnh whip-pan: máy quét nhanh theo `dir` từ cảnh `a` sang cảnh `b` (hai cảnh đặt cạnh nhau), nhoè theo tốc độ,
 * nét ở hai đầu. t, at theo cùng một đồng hồ; len 10–14 khung. Trước at chỉ vẽ a, sau at + len chỉ vẽ b.
 */
export const WhipPan: React.FC<{ t: number; at: number; len?: number; dir?: WhipDir; a: React.ReactNode; b: React.ReactNode; k?: number; max?: number }> = ({ t, at, len = 12, dir = 'right', a, b, k = 0.32, max = 60 }) => {
  if (t < at) return <g>{a}</g>;
  if (t >= at + len) return <g>{b}</g>;
  const [ux, uy] = DIRS[dir];
  const dist = ux ? 1920 : 1080;
  const e = EASE.snap;
  const off = e((t - at) / len) * dist;
  const sp = (off - e((t - 1 - at) / len) * dist) * 1;
  return (
    <DirBlur vx={sp * ux} vy={sp * uy} k={k} max={max} min={2}>
      {off < dist ? <Panel dx={-off * ux} dy={-off * uy}>{a}</Panel> : null}
      {off > 0 ? <Panel dx={(dist - off) * ux} dy={(dist - off) * uy}>{b}</Panel> : null}
    </DirBlur>
  );
};

// ------------------------------------------------------------------ 5. chui qua ô (cửa, màn hình, cửa sổ)
/** Một ô trong bối cảnh: tâm (x, y) và rộng w ở lớp độ sâu p (mặc định 1), cao = w·9/16; bo góc r (px thế giới). */
export type Hole = { x: number; y: number; w: number; p?: number; r?: number };
export type ScreenRect = { x: number; y: number; w: number; h: number; r: number };

/**
 * Máy của bối cảnh khi ô `h` hiện trên màn hình rộng `zh` lần khung (1 = lấp kín khung) với tâm ở (sx, sy). Giải ngược
 * phép biến đổi lớp của cam.tsx nên đúng cho mọi độ sâu p của ô.
 */
export const holeCam = (h: Hole, zh: number, sx: number, sy: number): Cam => {
  const p = h.p ?? 1;
  const s = (zh * 1920) / h.w;
  const cxp = h.x - (sx - 960) / s;
  const cyp = h.y - (sy - 540) / s;
  return { x: 960 + (cxp - 960) / p, y: 540 + (cyp - 540) / p, z: Math.pow(s, 1 / p) };
};

/** Ô `h` nằm đâu trên màn hình dưới máy `cam`. */
export const holeOnScreen = (cam: Cam, h: Hole): ScreenRect => {
  const p = h.p ?? 1;
  const s = Math.pow(cam.z, p);
  const sx = 960 + (h.x - (960 + (cam.x - 960) * p)) * s;
  const sy = 540 + (h.y - (540 + (cam.y - 540) * p)) * s;
  const w = h.w * s;
  return { x: sx - w / 2, y: sy - (w * 9) / 32, w, h: (w * 9) / 16, r: (h.r ?? 0) * s };
};

/** Cảnh `children` (vẽ theo khung màn hình 1920 × 1080) thu vào đúng ô trên màn hình, cắt theo ô, có thể mờ dần. */
export const InHole: React.FC<{ rect: ScreenRect; opacity?: number; children?: React.ReactNode }> = ({ rect, opacity = 1, children }) => {
  const id = useSafeId('hole');
  const k = rect.w / 1920;
  return (
    <g opacity={opacity}>
      <defs>
        <clipPath id={id}>
          <rect x={rect.x} y={rect.y} width={rect.w} height={rect.h} rx={rect.r} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        <g transform={`translate(${rect.x.toFixed(2)} ${rect.y.toFixed(2)}) scale(${k.toFixed(6)})`}>{children}</g>
      </g>
    </g>
  );
};

/**
 * Máy đẩy xuyên một ô: từ máy `cam0` của cảnh `a`, ô `hole` phóng tới lấp kín khung (ease tăng tốc), cảnh sau `b` hiện
 * trong ô rồi chiếm cả khung ở at + len. `q` là độ sâu của cảnh sau: 1 = dán trên mặt ô (màn hình, bảng), 0,3–0,5 = xa
 * sau cửa (thị sai, cảnh sau phóng chậm hơn khung cửa). `flash` là loá kính ngay trước khi qua (0 = tắt).
 * `a(cam)` vẽ cảnh trước với máy đã tính; `b(u)` vẽ cảnh sau theo khung màn hình, u 0..1 là tiến độ chui.
 */
export const PushThrough: React.FC<{
  t: number; at: number; len?: number; cam0: Cam; hole: Hole; q?: number; flash?: number; flashC?: string; fadeIn?: number; ease?: EaseName | Ease;
  a: (cam: Cam) => React.ReactNode; b: (u: number) => React.ReactNode;
}> = ({ t, at, len = 36, cam0, hole, q = 1, flash = 0, flashC = '#FFF6E2', fadeIn = 0.25, ease = 'in', a, b }) => {
  const u = clamp((t - at) / Math.max(1, len));
  if (u >= 1) return <g>{b(1)}</g>;
  const r0 = holeOnScreen(cam0, hole);
  const e = easeOf(ease)(u);
  const zh = Math.exp(lerp(Math.log(r0.w / 1920), 0, e));
  const sx = lerp(r0.x + r0.w / 2, 960, e);
  const sy = lerp(r0.y + r0.h / 2, 540, e);
  const cam = u <= 0 ? cam0 : holeCam(hole, zh, sx, sy);
  const rect = holeOnScreen(cam, hole);
  const kb = Math.pow(zh, q - 1); // cảnh sau phóng thêm quanh tâm ô: zh^q thay vì zh
  const fo = flash * clamp(1 - Math.abs(u - 0.9) / 0.1);
  return (
    <g>
      {a(cam)}
      <InHole rect={rect} opacity={clamp(u / Math.max(1e-3, fadeIn))}>
        <g transform={`translate(960 540) scale(${kb.toFixed(5)}) translate(-960 -540)`}>{b(u)}</g>
        {fo > 0 ? <rect x={0} y={0} width={1920} height={1080} fill={flashC} opacity={fo} style={{ mixBlendMode: 'screen' }} /> : null}
      </InHole>
    </g>
  );
};

// ------------------------------------------------------------------ 6. dip màu đổi chương
/** Màu kem của dip đổi chương (awaken #fde3c0, kéo về tông Goha). */
export const DIP_KEM = '#FCE6C6';

/** Độ phủ của dip quanh nhát cắt `at` (đồng hồ cả phim): lên trong `inLen` khung, giữ `hold`, mờ ra trong `out`. */
export const dipO = (f: number, at: number, o: { inLen?: number; hold?: number; out?: number } = {}): number => {
  const { inLen = 2, hold = 1, out = 9 } = o;
  if (f < at - inLen || f >= at + hold + out) return 0;
  if (f < at) return (f - (at - inLen) + 1) / (inLen + 1);
  if (f < at + hold) return 1;
  return Math.pow(1 - (f - at - hold + 1) / (out + 1), 1.6);
};

/** Dip kem đổi chương ~12 khung: đặt ở cả cảnh trước và cảnh sau nhát cắt (mỗi bên vẽ phần của mình). */
export const Dip: React.FC<{ f: number; at: number; c?: string; inLen?: number; hold?: number; out?: number }> = ({ f, at, c = DIP_KEM, inLen, hold, out }) => {
  const o = dipO(f, at, { inLen, hold, out });
  return o <= 0 ? null : <rect x={-10} y={-10} width={1940} height={1100} fill={c} opacity={o} />;
};

// ------------------------------------------------------------------ 7. bay nhiều cấp
/**
 * Một tấm (plate) của cú bay: một bối cảnh ở tỉ lệ riêng, vẽ theo khung thế giới 1920 × 1080 của chính nó (dư mép như
 * mọi bối cảnh). `hole` là ô của tấm này chứa tấm sau: khung 1920 × 1080 của tấm sau khớp đúng ô (16:9). `fade` là
 * khoảng bề rộng ô (tỉ lệ khung, mặc định [0,2, 0,45]) trong đó tấm sau mờ dần hiện ra; trước đó ô hiện hình vẽ của
 * chính tấm này (mái, cửa sổ, cổng). Tấm cuối không có hole, có thể có `end` = máy dừng của cú bay.
 */
export type Plate = { draw: (cam: Cam, t: number) => React.ReactNode; hole?: Hole; fade?: [number, number]; end?: Cam };

/** Quãng log-zoom mỗi cấp và tổng (phần đuôi tới `end` tính theo |ln z| + 0,3). */
export const flightSpans = (plates: Plate[]): number[] =>
  plates.map((pl) => (pl.hole ? Math.log(1920 / pl.hole.w) : pl.end ? Math.abs(Math.log(pl.end.z)) + 0.3 : 0));
export const flightTotal = (plates: Plate[]): number => flightSpans(plates).reduce((s, v) => s + v, 0);

/** Tiến độ log-zoom L (0 .. flightTotal) theo khung: bay từ `at` trong `len` khung, ease mặc định soft (êm đầu, hãm cuối). */
export const flightL = (f: number, plates: Plate[], at: number, len: number, ease: Ease = EASE.soft): number =>
  flightTotal(plates) * ease(clamp((f - at) / Math.max(1, len)));

export type FlightState = { i: number; cam: Cam; next?: { rect: ScreenRect; o: number } };

/** Trạng thái cú bay ở log-zoom L: tấm đang ở, máy của nó, ô chứa tấm sau trên màn hình và độ hiện của tấm sau. */
export const flightAt = (plates: Plate[], L: number): FlightState => {
  const spans = flightSpans(plates);
  let L0 = 0;
  for (let i = 0; i < plates.length; i++) {
    const pl = plates[i];
    const last = i === plates.length - 1;
    if (!last && L >= L0 + spans[i]) {
      L0 += spans[i];
      continue;
    }
    if (!pl.hole) {
      const x = spans[i] > 0 ? clamp((L - L0) / spans[i]) : 0;
      return { i, cam: pl.end ? mixCam(WIDE, pl.end, EASE.soft(x)) : WIDE };
    }
    const x = clamp((L - L0) / spans[i]);
    const zh = (pl.hole.w / 1920) * Math.exp(x * spans[i]);
    const ex = EASE.soft(x);
    const sx = lerp(pl.hole.x, 960, ex);
    const sy = lerp(pl.hole.y, 540, ex);
    const [f0, f1] = plates[i + 1]?.fade ?? [0.2, 0.45];
    const o = clamp((Math.log(zh) - Math.log(f0)) / (Math.log(f1) - Math.log(f0)));
    const cam = holeCam(pl.hole, zh, sx, sy);
    return { i, cam, next: { rect: holeOnScreen(cam, pl.hole), o } };
  }
  return { i: plates.length - 1, cam: WIDE };
};

/**
 * Bay nhiều cấp liền không cắt: vẽ tấm đang ở với máy của nó, tấm sau vẽ ở khung WIDE của nó, thu vào ô và mờ dần
 * hiện ra. Khi ô lấp kín khung thì tấm sau đứng đúng WIDE: cấp sau bắt đầu liền mạch. Kèm FlightFx để có tốc độ.
 */
export const Flight: React.FC<{ plates: Plate[]; L: number; t: number }> = ({ plates, L, t }) => {
  const st = flightAt(plates, L);
  const nx = st.next;
  return (
    <g>
      {plates[st.i].draw(st.cam, t)}
      {nx && nx.o > 0.002 ? (
        <InHole rect={nx.rect} opacity={nx.o}>
          {plates[st.i + 1].draw(WIDE, t)}
        </InHole>
      ) : null}
    </g>
  );
};

/** Một đám mây mềm cỡ r (px màn hình) ở (x, y). */
const Puff: React.FC<{ x: number; y: number; r: number; c: string; o: number }> = ({ x, y, r, c, o }) => (
  <g opacity={o} style={{ filter: `blur(${Math.min(26, 4 + r * 0.03).toFixed(1)}px)` }}>
    <ellipse cx={x} cy={y} rx={r} ry={r * 0.52} fill={c} />
    <ellipse cx={x - r * 0.55} cy={y + r * 0.1} rx={r * 0.6} ry={r * 0.36} fill={c} />
    <ellipse cx={x + r * 0.5} cy={y - r * 0.16} rx={r * 0.62} ry={r * 0.4} fill={c} />
    <ellipse cx={x + r * 0.05} cy={y - r * 0.32} rx={r * 0.45} ry={r * 0.3} fill={mixHex(c, '#FFFFFF', 0.35)} />
  </g>
);

/** Mây trong đường hầm phóng: mây i lướt qua máy ở log-zoom Lc, to theo exp(g·(L − Lc)) và bay ra mép khung. */
const tunnelCloud = (i: number, L: number, seed: number, span: [number, number], c: string) => {
  const Lc = lerp(span[0], span[1], rnd(seed, i));
  const d = Math.exp(1.6 * (L - Lc));
  if (d < 0.12 || d > 7) return null;
  const a = rnd(seed + 1, i) * Math.PI * 2;
  const dist = 420 * d;
  const r = (150 + rnd(seed + 2, i) * 120) * d;
  const o = 0.85 * clamp((d - 0.12) / 0.3) * (1 - clamp((d - 4.5) / 2.5));
  return <Puff key={`c${i}`} x={960 + Math.cos(a) * dist} y={540 + Math.sin(a) * dist * 0.7} r={r} c={c} o={o} />;
};

/** Màn mây che chỗ đổi cấp: mây dày lên quanh L = at, phủ kín khung trong [at, until] rồi tan. */
const coverCloud = (j: number, L: number, at: number, until: number, c: string) => {
  if (L < at - 0.7 || L > until + 0.25) return null;
  const grow = Math.exp(3 * (L - at));
  const gone = 1 - clamp((L - until) / 0.25);
  const wash = clamp((L - (at - 0.12)) / 0.12) * gone;
  return (
    <g key={`k${j}`}>
      {[[-0.3, 0.1], [0.32, -0.12], [0.05, 0.25], [-0.1, -0.3]].map(([ox, oy], k) => (
        <Puff key={k} x={960 + ox * 900 * grow} y={540 + oy * 700 * grow} r={Math.min(2600, 900 * grow)} c={c} o={0.95 * gone} />
      ))}
      {wash > 0 ? <rect x={-10} y={-10} width={1940} height={1100} fill={c} opacity={wash} /> : null}
    </g>
  );
};

/** Một con chim nhìn xa: chữ V vỗ cánh. */
const Bird: React.FC<{ x: number; y: number; s: number; t: number; ph: number; c: string }> = ({ x, y, s, t, ph, c }) => {
  const fl = Math.sin(t * 0.55 + ph) * 0.6;
  return <path d={`M ${x - s} ${y - s * fl} Q ${x - s * 0.45} ${y - s * 0.25} ${x} ${y} Q ${x + s * 0.45} ${y - s * 0.25} ${x + s} ${y - s * fl}`} stroke={c} strokeWidth={Math.max(2, s * 0.16)} fill="none" strokeLinecap="round" />;
};

/**
 * Mây và chim tiền cảnh cho cú bay (vẽ sau Flight): mây lướt qua máy theo log-zoom để có tốc độ; `cover` là các màn mây
 * [L bắt đầu phủ kín, L tan] che chỗ đổi cấp (vd đổi từ nhìn trên xuống sang nhìn ngang); chim bay ngang ở `birdsAt`.
 */
export const FlightFx: React.FC<{ L: number; t: number; span: [number, number]; clouds?: number; cover?: [number, number][]; birdsAt?: number; seed?: number; c?: string; birdC?: string }> = ({ L, t, span, clouds = 9, cover = [], birdsAt, seed = 11, c = '#FFF2E6', birdC = '#3A2850' }) => (
  <g>
    {Array.from({ length: clouds }).map((_, i) => tunnelCloud(i, L, seed, span, c))}
    {birdsAt !== undefined && Math.abs(L - birdsAt) < 0.9
      ? Array.from({ length: 6 }).map((_, i) => {
          const u = (L - birdsAt + 0.9) / 1.8;
          const s = (14 + rnd(seed + 4, i) * 10) * Math.exp(1.2 * (L - birdsAt));
          return <Bird key={`b${i}`} x={lerp(-160, 2080, u) + i * 70 - rnd(seed + 5, i) * 120} y={300 + rnd(seed + 6, i) * 260 + i * 18} s={s} t={t} ph={i * 1.7} c={birdC} />;
        })
      : null}
    {cover.map(([a, b], j) => coverCloud(j, L, a, b, c))}
  </g>
);
