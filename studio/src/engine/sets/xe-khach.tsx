import React from 'react';
import { rnd } from '../anim';
import { DuskSky, Sun, Foreground } from '../kit';
import { S3 } from '../room';
import { Glow, LightVeil, Dust } from '../light';
import { Hero, Look, LOOKS, Pose } from '../rig';
import { ngoiGhe } from '../tu-the';

// Xe khách đường dài tỉnh – phố lúc chiều tà (Goha). Nhìn NGANG từ lối đi / ghế bên cạnh vào dãy ghế cạnh cửa kính:
// hướng xe chạy là bên TRÁI màn hình, nên hành khách ngồi nghiêng nhìn sang trái (yaw âm, facing -1) và cảnh ngoài cửa
// lướt sang PHẢI theo `t` (thị sai: trời đứng yên, đồi xa 0,35 px/khung, tre + nhà ống 2,2, ruộng 5, bụi ven đường 14,
// cột điện 26). Mặt trời thấp ở cửa kính phía trước bạn (700, 612), nên nắng chiếu xiên từ trái: viền ấm `rimL`.
//
// API
//   <XeKhach t id veil? />        bối cảnh: cảnh lướt, cửa kính, rèm kéo nửa, giá đồ, dãy ghế, khách ngủ gật, đồ đạc,
//                                  vệt nắng, LightVeil (mặc định 0.42; khung rộng thấy sàn dùng 0.3), Glow, bụi trong nắng.
//   <XeKhachTruoc t />            lớp vẽ SAU nhân vật: tay vịn giữa hai ghế và đệm ghế phía lối đi (che bàn chân).
//   <XeKhachMo t ben? />          tiền cảnh mờ tối theo TOẠ ĐỘ MÀN HÌNH (vẽ ngoài camT, như PhongTroTruoc):
//                                  'trai' tựa ghế lối đi hàng trước, 'phai' tay vịn + đệm ghế gần máy, 'ca' cả hai.
//   xkRung(t)                     xe rung rất nhẹ (px, trục y): set và lớp trước đã tự cộng; shot cộng vào y của Hero.
//   XK_NGOI = { x, seatY, scale } chỗ bạn ngồi cạnh cửa kính:
//       ngoiGhe(XK_NGOI.seatY, XK_NGOI.x, XK_NGOI.scale, { yaw: -0.7, facing: -1, look: -0.6 })  + rimId="rimL"
//   XE_KHACH                      hằng số: san (sàn y 910), seatY 860, pitch 250, ghe (x các ghế), canh (khung kính),
//                                  cot (tâm cột), mat (mặt trời), chanTroi (y chân trời 640), khach (ghế có khách).
//
// Toạ độ (thế giới 1920 x 1080)
//   Trần y < 266; giá để đồ 266..346 (đồ thò lên trên mép); ray rèm 396; khung kính 400..760; bậu 760..772;
//   vách dưới 772..910; sàn từ 910. Cột kính tâm x 80, 600, 1120, 1640 (rộng 44). Kính của bạn 622..1098.
//   Ghế (nhìn nghiêng, quay trái) đặt theo x hông người ngồi: 40 + 250k (k = -2..8). Bạn ở ghế 1040.
//   Khách: 40 (ngủ), 540 (ngủ, khoanh tay), 1290 (ngủ ngửa), 1790 (ngồi nhìn trước). Ghế trống 790 có ba lô
//   (ngay trước bạn), 290 túi nilon, 1540 áo khoác vắt; chai nước ở túi lưới sau ghế 790 và 1540, túi đen treo móc ghế 790.
//   Mặt bạn ở khoảng (1040, 698) với scale 0.85.
//
// Khung camera gợi ý (camT(cx, cy, zoom))
//   Rộng (toàn xe, thấy sàn):     camT(960, 610, 1.05), veil 0.3, <XeKhachMo ben="phai" />.
//   TRUNG như S57 (bạn + cửa kính có mặt trời bên trái): camT(930, 650, 1.8), veil 0.42, <XeKhachMo ben="trai" />.
//   Cận mặt: camT(1010, 690, 3.4). Chèn cảnh lướt (POV qua kính): camT(760, 600, 2.2), veil 0.3.

export const XE_KHACH = {
  san: 910,
  seatY: 860,
  pitch: 250,
  ghe: Array.from({ length: 11 }).map((_, k) => 40 + 250 * (k - 2)),
  canh: [[-418, 58], [102, 578], [622, 1098], [1142, 1618], [1662, 2138]] as [number, number][],
  cot: [-460, 80, 600, 1120, 1640, 2160],
  kinhY: [400, 760] as [number, number],
  mat: { x: 700, y: 612 },
  chanTroi: 640,
  khach: [40, 540, 1290, 1790],
};
export const XK_NGOI = { x: 1040, seatY: XE_KHACH.seatY, scale: 0.85 };

/** Xe rung rất nhẹ: vài phần px, hai nhịp chồng nhau (đường xấu nhẹ). */
export const xkRung = (t: number) => Math.sin(t * 2.1) * 0.9 + Math.sin(t * 5.3 + 1) * 0.5;

const XK = {
  ceil: '#1E1925',
  wall: '#3A3242',
  panel: '#352D3D',
  pillar: '#29232F',
  rack: '#383241',
  rackUnder: '#28222F',
  floor: '#241E27',
  seat: '#5A3940',
  seatTop: '#6E4A50',
  seatSide: '#472C33',
  cover: '#7E7468',
  curtain: '#3E3A5E',
  curtainDark: '#2C2946',
  metal: '#1C1820',
};

/** Các vật lướt qua cửa: trả về vị trí đã trượt theo t, giữ đúng danh tính (k) khi vòng lại. */
const truot = (t: number, v: number, sp: number, x0 = -500, x1 = 2400) => {
  const shift = t * v;
  const out: { k: number; x: number }[] = [];
  for (let k = Math.floor((x0 - shift) / sp); k <= Math.ceil((x1 - shift) / sp); k++) out.push({ k, x: k * sp + shift });
  return out;
};

/** Cụm tre: thân cong và tán lá thành chùm, tối vì ngược nắng. */
const LuyTre: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) => {
  const h = 120 + rnd(41, k) * 70;
  const out: React.ReactNode[] = [];
  for (let j = 0; j < 9; j++) {
    const bx = x + (j - 4) * 6;
    const lean = (j - 4) * 14 + (rnd(42, k * 9 + j) - 0.5) * 24;
    const hh = h * (0.68 + rnd(43, k * 9 + j) * 0.32);
    const p1 = { x: bx + lean * 0.15, y: y - hh * 0.7 };
    const p2 = { x: bx + lean, y: y - hh };
    out.push(<path key={`s${j}`} d={`M ${bx} ${y} Q ${p1.x} ${p1.y} ${p2.x} ${p2.y}`} stroke="#2C2236" strokeWidth={3} fill="none" />);
    for (let q = 0; q < 9; q++) {
      const u = 0.4 + q * 0.075;
      const lx = (1 - u) * (1 - u) * bx + 2 * (1 - u) * u * p1.x + u * u * p2.x;
      const ly = (1 - u) * (1 - u) * y + 2 * (1 - u) * u * p1.y + u * u * p2.y;
      const side = q % 2 ? 1 : -1;
      out.push(<ellipse key={`l${j}-${q}`} cx={lx + side * 8} cy={ly + 3} rx={10} ry={3.2} fill="#2A2034" transform={`rotate(${side * 28 + lean * 0.4} ${lx + side * 8} ${ly + 3})`} />);
    }
  }
  out.push(<path key="rim" d={`M ${x - 40} ${y - h * 0.7} Q ${x - 30} ${y - h * 0.98} ${x - 4} ${y - h}`} stroke={S3.warm} strokeWidth={2.5} fill="none" opacity={0.3} />);
  return <g>{out}</g>;
};

/** Nhà ống: cao, hẹp, mái bằng hoặc mái tôn nhỏ, vài cửa sổ sáng đèn; mép trái bắt nắng. */
const NhaOng: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) => {
  const n = 1 + Math.floor(rnd(51, k) * 2.4);
  const out: React.ReactNode[] = [];
  let cx = x;
  for (let i = 0; i < n; i++) {
    const w = 40 + rnd(52, k * 3 + i) * 30;
    const h = 64 + rnd(53, k * 3 + i) * 70;
    const top = y - h;
    const c = ['#3A2C46', '#40304A', '#352A40'][(k + i) % 3];
    out.push(<rect key={`b${i}`} x={cx} y={top} width={w} height={h} fill={c} />);
    out.push(<rect key={`e${i}`} x={cx} y={top} width={3} height={h} fill={S3.warm} opacity={0.3} />);
    if (rnd(54, k * 3 + i) > 0.5) out.push(<path key={`r${i}`} d={`M ${cx - 4} ${top} L ${cx + w / 2} ${top - 14} L ${cx + w + 4} ${top} Z`} fill="#4A2E36" />);
    else out.push(<rect key={`r${i}`} x={cx - 2} y={top - 7} width={w + 4} height={7} fill="#2E2438" />);
    for (let r = 0; r < Math.floor((h - 18) / 26); r++) {
      out.push(<rect key={`bal${i}-${r}`} x={cx + 4} y={top + 24 + r * 26} width={w - 8} height={2} fill="#2A2034" />);
      if (rnd(55, k * 31 + i * 7 + r) > 0.55) out.push(<rect key={`w${i}-${r}`} x={cx + w * 0.3} y={top + 8 + r * 26} width={w * 0.4} height={11} fill="#FFC27A" opacity={0.55 + rnd(56, k + r) * 0.4} />);
    }
    if (rnd(57, k + i) > 0.6) out.push(<path key={`ant${i}`} d={`M ${cx + w * 0.7} ${top - 6} L ${cx + w * 0.7} ${top - 30} M ${cx + w * 0.55} ${top - 24} L ${cx + w * 0.85} ${top - 24}`} stroke="#2A2034" strokeWidth={2.5} />);
    cx += w + 1;
  }
  return <g>{out}</g>;
};

/** Cảnh ngoài cửa kính lúc chiều tà: trời tím sang cam, mặt trời thấp, đồi xa, tre, nhà ống, ruộng, cột điện. */
const CanhNgoai: React.FC<{ t: number; id: string }> = ({ t, id }) => {
  const H = XE_KHACH.chanTroi;
  const { x: sx, y: sy } = XE_KHACH.mat;
  // đồi và hàng cây xa: một đường gợn, trượt chậm
  const far = truot(t, 0.35, 70);
  let dFar = `M ${far[0].x} ${H + 20}`;
  far.forEach(({ k, x }) => {
    dFar += ` L ${x} ${H - 6 - rnd(11, k) * 22 - (rnd(12, k) > 0.8 ? 18 : 0)}`;
  });
  dFar += ` L ${far[far.length - 1].x} ${H + 20} Z`;
  const trees = truot(t, 0.9, 46);
  return (
    <g>
      <DuskSky id={`${id}sky`} x0={-500} y0={380} w={2900} h={400} horizonY={H} />
      {/* mây dài mỏng, bụng mây bắt nắng */}
      <g filter="url(#blur6)">
        {[
          [260, 450, 300, 14],
          [1180, 430, 380, 16],
          [1720, 480, 260, 12],
          [560, 520, 220, 9],
        ].map(([cx, cy, rx, ry], i) => {
          const x = ((((cx + 800 + t * 0.15) % 3800) + 3800) % 3800) - 800; // vòng lại ngoài mọi ô kính, không giật
          return (
            <g key={i}>
              <ellipse cx={x} cy={cy} rx={rx} ry={ry} fill="#6A3E6E" opacity={0.75} />
              <ellipse cx={x + 8} cy={cy + ry * 0.55} rx={rx * 0.85} ry={ry * 0.45} fill="#F29A6A" opacity={0.5} />
            </g>
          );
        })}
      </g>
      <Sun x={sx} y={sy} r={44} t={t} />
      <path d={dFar} fill="#5A3C66" opacity={0.92} />
      {trees.map(({ k, x }) => (rnd(13, k) > 0.35 ? <circle key={`tr${k}`} cx={x} cy={H - 2} r={10 + rnd(14, k) * 16} fill="#45304F" /> : null))}
      <rect x={-500} y={H - 4} width={2900} height={10} fill="#F2985A" opacity={0.25} />
      {/* tre và nhà ống ven làng */}
      {truot(t, 2.2, 170).map(({ k, x }) => {
        const q = rnd(21, k);
        if (q < 0.45) return <LuyTre key={`v${k}`} x={x} y={H + 10} k={k} />;
        if (q < 0.78) return <NhaOng key={`v${k}`} x={x - 40} y={H + 10} k={k} />;
        return <ellipse key={`v${k}`} cx={x} cy={H + 6} rx={46} ry={20} fill="#2E2438" />;
      })}
      {/* ruộng lúa: mạ chín vàng úa trong nắng chiều, ô nước soi trời, bờ ruộng, đống rơm */}
      <rect x={-500} y={H + 8} width={2900} height={130} fill="#3E4628" />
      {Array.from({ length: 12 }).map((_, i) => (
        <rect key={`st${i}`} x={-500} y={H + 10 + i * 9} width={2900} height={3 + i * 0.4} fill={i % 2 ? '#5A5C34' : '#363E24'} opacity={0.7} />
      ))}
      {truot(t, 5, 260).map(({ k, x }) => (
        <g key={`ru${k}`}>
          {rnd(31, k) > 0.4 ? <ellipse cx={x + 90} cy={H + 30 + rnd(32, k) * 50} rx={70 + rnd(33, k) * 70} ry={3 + rnd(34, k) * 4} fill="#C98A7A" opacity={0.4} /> : null}
          <path d={`M ${x + 200} ${H + 14} L ${x + 150} ${H + 140}`} stroke="#3A4020" strokeWidth={5} />
          {rnd(35, k) > 0.7 ? (
            <g>
              <path d={`M ${x + 60} ${H + 62} Q ${x + 92} ${H + 14} ${x + 124} ${H + 62} Z`} fill="#7A5C34" />
              <path d={`M ${x + 66} ${H + 46} Q ${x + 80} ${H + 24} ${x + 96} ${H + 22}`} stroke={S3.warm} strokeWidth={3} fill="none" opacity={0.5} />
              <path d={`M ${x + 92} ${H + 20} L ${x + 92} ${H + 6}`} stroke="#4A3A24" strokeWidth={3} />
            </g>
          ) : null}
          {rnd(36, k) > 0.82 ? (
            // người làm đồng đội nón lá, rất nhỏ
            <g>
              <path d={`M ${x + 158} ${H + 52} L ${x + 160} ${H + 36} Q ${x + 158} ${H + 26} ${x + 146} ${H + 24} M ${x + 150} ${H + 26} L ${x + 142} ${H + 44}`} stroke="#241E2A" strokeWidth={5} fill="none" strokeLinecap="round" />
              <path d={`M ${x + 128} ${H + 26} L ${x + 143} ${H + 13} L ${x + 158} ${H + 26} Z`} fill="#9A8058" />
            </g>
          ) : null}
        </g>
      ))}
      {/* bụi cỏ ven đường, gần nên lướt nhanh và nhoè */}
      <g filter="url(#blur3)">
        {truot(t, 14, 90).map(({ k, x }) => (
          <ellipse key={`co${k}`} cx={x} cy={772} rx={40 + rnd(37, k) * 50} ry={18 + rnd(38, k) * 18} fill="#22261A" />
        ))}
      </g>
      {/* cột điện bê tông và dây võng: gần nhất, lướt nhanh nhất */}
      {(() => {
        const poles = truot(t, 26, 1100, -1600, 3300);
        return (
          <g filter="url(#blur3)">
            {poles.map(({ k, x }, i) => {
              const nx = poles[i + 1]?.x;
              return (
                <g key={`cd${k}`}>
                  {nx !== undefined ? (
                    <path d={`M ${x} 432 Q ${(x + nx) / 2} 512 ${nx} 432 M ${x - 30} 446 Q ${(x + nx) / 2} 530 ${nx - 30} 446`} stroke="#1E1824" strokeWidth={2.5} fill="none" />
                  ) : null}
                  <path d={`M ${x - 11} 800 L ${x - 7} 380 L ${x + 7} 380 L ${x + 11} 800 Z`} fill="#3A3442" />
                  <rect x={x - 11} y={380} width={3} height={420} fill={S3.warm} opacity={0.35} />
                  <rect x={x - 42} y={426} width={84} height={8} fill="#2E2836" />
                  {[-36, -12, 12, 36].map((dx) => (
                    <rect key={dx} x={x + dx - 3} y={416} width={6} height={10} fill="#8A8494" />
                  ))}
                </g>
              );
            })}
          </g>
        );
      })()}
    </g>
  );
};

/** Rèm cửa: buộc gọn (đồng hồ cát) hoặc buông (che một phần kính), nếp vải dọc, mép trái bắt nắng. */
const Rem: React.FC<{ x: number; w: number; buoc: boolean; t: number; k: number }> = ({ x, w, buoc, t, k }) => {
  const y0 = 398;
  const y1 = 778;
  const sway = Math.sin(t / 14 + k) * 2;
  const tie = 600;
  const d = buoc
    ? `M ${x} ${y0} L ${x + w} ${y0} Q ${x + w * 0.72} ${tie - 60} ${x + w * 0.72} ${tie} Q ${x + w * 0.85 + sway} ${y1 - 80} ${x + w * 0.92 + sway} ${y1} L ${x + w * 0.08 + sway} ${y1} Q ${x + w * 0.15 + sway} ${y1 - 80} ${x + w * 0.28} ${tie} Q ${x + w * 0.28} ${tie - 60} ${x} ${y0} Z`
    : `M ${x} ${y0} L ${x + w} ${y0} L ${x + w + sway} ${y1} Q ${x + w * 0.75 + sway} ${y1 + 8} ${x + w * 0.5 + sway} ${y1} Q ${x + w * 0.25 + sway} ${y1 + 8} ${x + sway} ${y1} Z`;
  const pleats = Math.max(2, Math.floor(w / 16));
  return (
    <g>
      <path d={d} fill={XK.curtain} />
      {Array.from({ length: pleats }).map((_, i) => {
        const fx = (i + 0.5) / pleats;
        const top = x + w * fx;
        const mid = buoc ? x + w * (0.28 + 0.44 * fx) : top + sway * 0.5;
        const bot = buoc ? x + w * (0.08 + 0.84 * fx) + sway : top + sway;
        return <path key={i} d={`M ${top} ${y0 + 4} Q ${mid} ${tie} ${bot} ${y1 - 4}`} stroke={XK.curtainDark} strokeWidth={buoc ? 3 : 5} fill="none" opacity={0.85} />;
      })}
      <path d={`M ${x + 2} ${y0} L ${x + 2 + (buoc ? w * 0.26 : sway)} ${buoc ? tie : y1}`} stroke={S3.warm} strokeWidth={2.5} opacity={0.4} />
      {buoc ? <rect x={x + w * 0.24} y={tie - 7} width={w * 0.52} height={14} rx={5} fill="#22203A" /> : null}
    </g>
  );
};

/** Một ghế nhìn nghiêng quay trái, đặt theo x hông người ngồi: chân đế, đệm, tựa lưng ngả nhẹ, tựa đầu bọc vải, túi lưới. */
const Ghe: React.FC<{ sx: number; chai?: boolean; tui?: boolean }> = ({ sx, chai, tui }) => {
  const Y = XE_KHACH.seatY;
  const F = XE_KHACH.san;
  return (
    <g>
      <ellipse cx={sx - 20} cy={F + 3} rx={86} ry={9} fill="#000" opacity={0.4} />
      <rect x={sx - 34} y={Y + 20} width={12} height={F - Y - 20} fill={XK.metal} />
      <path d={`M ${sx - 66} ${F - 2} L ${sx + 20} ${F - 2} M ${sx - 22} ${Y + 30} L ${sx + 60} ${Y + 44}`} stroke={XK.metal} strokeWidth={7} strokeLinecap="round" />
      {/* tựa lưng ngả nhẹ ra sau (phải) */}
      <path d={`M ${sx + 6} ${Y + 20} L ${sx + 46} ${Y + 20} L ${sx + 66} ${Y - 146} Q ${sx + 60} ${Y - 158} ${sx + 44} ${Y - 158} L ${sx + 30} ${Y - 156} Q ${sx + 22} ${Y - 150} ${sx + 22} ${Y - 140} Z`} fill={XK.seat} />
      <path d={`M ${sx + 40} ${Y + 18} L ${sx + 46} ${Y + 20} L ${sx + 66} ${Y - 146} L ${sx + 58} ${Y - 150} Z`} fill={XK.seatSide} />
      <path d={`M ${sx + 22} ${Y - 140} L ${sx + 6} ${Y + 20}`} stroke={S3.warm} strokeWidth={3} opacity={0.45} />
      <path d={`M ${sx + 26} ${Y - 70} L ${sx + 54} ${Y - 70}`} stroke={XK.seatSide} strokeWidth={3} />
      {/* tựa đầu bọc khăn vải */}
      <rect x={sx + 26} y={Y - 222} width={48} height={70} rx={16} fill={XK.seat} transform={`rotate(7 ${sx + 50} ${Y - 187})`} />
      <path d={`M ${sx + 24} ${Y - 214} Q ${sx + 50} ${Y - 226} ${sx + 74} ${Y - 212} L ${sx + 76} ${Y - 176} L ${sx + 26} ${Y - 172} Z`} fill={XK.cover} transform={`rotate(7 ${sx + 50} ${Y - 187})`} />
      <path d={`M ${sx + 26} ${Y - 172} L ${sx + 76} ${Y - 176}`} stroke="#5E564C" strokeWidth={2} strokeDasharray="5 4" transform={`rotate(7 ${sx + 50} ${Y - 187})`} />
      <path d={`M ${sx + 27} ${Y - 210} L ${sx + 24} ${Y - 180}`} stroke={S3.warm} strokeWidth={3} opacity={0.4} />
      {/* túi lưới sau lưng ghế (phía người ngồi sau), có chai nước */}
      {chai ? (
        <g>
          <rect x={sx + 54} y={Y - 128} width={16} height={46} rx={5} fill="#7FA4B4" opacity={0.75} />
          <rect x={sx + 56} y={Y - 136} width={12} height={9} rx={2} fill="#2F5E8A" />
        </g>
      ) : null}
      <path d={`M ${sx + 52} ${Y - 96} Q ${sx + 76} ${Y - 70} ${sx + 64} ${Y - 30} L ${sx + 52} ${Y - 30}`} fill="#3A2229" stroke="#2A161C" strokeWidth={2} />
      {tui ? (
        // túi nilon đen buộc ở móc (cho người say xe)
        <g>
          <path d={`M ${sx + 60} ${Y - 26} L ${sx + 64} ${Y - 10}`} stroke="#1A161E" strokeWidth={3} />
          <path d={`M ${sx + 52} ${Y - 10} Q ${sx + 64} ${Y - 18} ${sx + 76} ${Y - 10} Q ${sx + 82} ${Y + 26} ${sx + 64} ${Y + 30} Q ${sx + 46} ${Y + 26} ${sx + 52} ${Y - 10} Z`} fill="#18141C" />
          <path d={`M ${sx + 56} ${Y} Q ${sx + 58} ${Y + 16} ${sx + 64} ${Y + 24}`} stroke="#3A3440" strokeWidth={2} fill="none" />
        </g>
      ) : null}
      {/* đệm ngồi */}
      <rect x={sx - 82} y={Y - 4} width={130} height={30} rx={13} fill={XK.seat} />
      <rect x={sx - 78} y={Y - 4} width={118} height={7} rx={3} fill={XK.seatTop} />
      <path d={`M ${sx - 80} ${Y + 4} Q ${sx - 84} ${Y + 14} ${sx - 76} ${Y + 24}`} stroke={S3.warm} strokeWidth={3} fill="none" opacity={0.45} />
    </g>
  );
};

/** Hành khách khác: cùng rig, màu trầm (vẽ trước LightVeil nên tối đi), hơi nhoè. */
const TOI = { limb: '#6E665E', skin: '#7E756B', skinShade: '#6E665E', hand: '#7E756B', line: '#100E14', face: '#1A1820' };
const KHACH_LOOK: Record<string, Look> = {
  a: { ...LOOKS.chu, ...TOI, jacket: '#3A4558', jacketShade: '#2E384A' },
  b: { ...LOOKS.co, ...TOI, jacket: '#573946', jacketShade: '#472E3A' },
  c: { ...LOOKS.ong, ...TOI, jacket: '#4A4436', jacketShade: '#3C3830', hair: '#6A6660' },
  d: { ...LOOKS.baSau, ...TOI, jacket: '#3E4C47', jacketShade: '#323E3A', hair: '#6E6A64' },
};
const khachPose = (sx: number, extra: Partial<Pose>) =>
  ngoiGhe(XE_KHACH.seatY, sx, XK_NGOI.scale, { yaw: -0.7, facing: -1, expr: 'neutral', ...extra });

export const XeKhach: React.FC<{ t: number; id: string; veil?: number }> = ({ t, id, veil = 0.42 }) => {
  const [ky0, ky1] = XE_KHACH.kinhY;
  const rung = xkRung(t);
  const rems: [number, boolean, number, boolean][] = [
    [60, true, 60, true],
    [70, true, 90, true],
    [46, true, 150, false], // kính của bạn: rèm trái buộc gọn, rèm phải buông nửa sau đầu
    [240, false, 90, true], // khách ngủ: kéo rèm gần kín
    [70, true, 200, false],
  ];
  const sun = XE_KHACH.mat;
  return (
    <g>
      <defs>
        <filter id={`${id}vienMo`} x="-40%" y="-40%" width="180%" height="180%">
          <feDropShadow dx={-3} dy={-1} stdDeviation={1.5} floodColor="#FFB15A" floodOpacity={0.35} />
        </filter>
        <clipPath id={`${id}kinh`}>
          {XE_KHACH.canh.map(([a, b], i) => (
            <rect key={i} x={a} y={ky0} width={b - a} height={ky1 - ky0} rx={18} />
          ))}
        </clipPath>
      </defs>
      {/* ngoài cửa kính */}
      <g clipPath={`url(#${id}kinh)`}>
        <CanhNgoai t={t} id={id} />
        <rect x={-500} y={ky0} width={2900} height={ky1 - ky0} fill="#2A1E3A" opacity={0.12} />
        {XE_KHACH.canh.map(([a], i) => (
          <path key={`ph${i}`} d={`M ${a + 60} ${ky0} L ${a + 120} ${ky0} L ${a + 20} ${ky1} L ${a - 40} ${ky1} Z M ${a + 150} ${ky0} L ${a + 168} ${ky0} L ${a + 68} ${ky1} L ${a + 50} ${ky1} Z`} fill="#FFFFFF" opacity={0.05} />
        ))}
      </g>
      <g transform={`translate(0 ${rung})`}>
        {/* trần, đèn LED dọc trần, khe gió */}
        <rect x={-600} y={-300} width={3100} height={570} fill={XK.ceil} />
        <path d="M -600 196 L 2500 196" stroke="#15111A" strokeWidth={6} />
        <rect x={-600} y={232} width={3100} height={4} fill="#7A6A9A" opacity={0.4} />
        <rect x={-600} y={150} width={3100} height={28} fill="#26202D" />
        {Array.from({ length: 260 }).map((_, i) => (
          <rect key={`kg${i}`} x={-600 + i * 12} y={154} width={5} height={20} fill="#15111A" />
        ))}
        {XE_KHACH.cot.map((x) => (
          <path key={`mt${x}`} d={`M ${x} -300 L ${x} 266`} stroke="#15111A" strokeWidth={4} />
        ))}
        {XE_KHACH.ghe.map((sx) => (
          <g key={`den${sx}`}>
            <ellipse cx={sx + 10} cy={112} rx={22} ry={7} fill="#3E3650" />
            <ellipse cx={sx + 10} cy={110} rx={14} ry={4} fill="#5A5070" opacity={0.6} />
          </g>
        ))}
        {/* đồ trên giá: túi bạt sọc, thùng carton buộc dây, ba lô, túi trống */}
        <g>
          <rect x={170} y={226} width={160} height={52} rx={8} fill="#B8B0A0" />
          {[0, 1, 2, 3, 4, 5, 6].map((i) => (
            <rect key={`soc${i}`} x={174 + i * 22} y={226} width={11} height={52} fill={i % 2 ? '#3A4A7A' : '#8A3A3A'} opacity={0.85} />
          ))}
          <rect x={700} y={214} width={124} height={64} fill="#7A5A3E" />
          <path d="M 700 246 L 824 246 M 762 214 L 762 278" stroke="#C9B48A" strokeWidth={3} />
          <path d="M 1396 278 L 1396 240 Q 1396 220 1440 220 Q 1484 220 1484 240 L 1484 278 Z" fill="#4A4A5A" />
          <path d="M 1410 236 L 1470 236" stroke="#2E2E3A" strokeWidth={4} />
          <rect x={1820} y={234} width={170} height={44} rx={20} fill="#3A4A40" />
        </g>
        {/* giá để đồ: mép trước, mặt dưới có khe gió và đèn đọc sách (tắt) */}
        <rect x={-600} y={266} width={3100} height={46} fill={XK.rack} />
        <rect x={-600} y={266} width={3100} height={3} fill={S3.warm} opacity={0.3} />
        <rect x={-600} y={296} width={3100} height={6} fill="#2E2836" />
        <rect x={-600} y={312} width={3100} height={34} fill={XK.rackUnder} />
        {XE_KHACH.ghe.map((sx) => (
          <g key={`psu${sx}`}>
            <circle cx={sx + 10} cy={329} r={9} fill="#18141C" stroke="#4A4452" strokeWidth={3} />
            <rect x={sx - 34} y={323} width={22} height={12} rx={3} fill="#4E4858" />
          </g>
        ))}
        {/* vách trên kính, ray rèm */}
        <rect x={-600} y={346} width={3100} height={54} fill={XK.wall} />
        <path d="M -600 396 L 2500 396" stroke="#18131E" strokeWidth={5} />
        {/* vách dưới bậu kính, ống sưởi dọc sàn */}
        <rect x={-600} y={772} width={3100} height={140} fill={XK.panel} />
        <path d="M -600 838 L 2500 838" stroke="#2C2534" strokeWidth={3} />
        <rect x={-600} y={880} width={3100} height={30} fill="#2A2430" />
        {Array.from({ length: 70 }).map((_, i) => (
          <rect key={`gr${i}`} x={-560 + i * 44} y={888} width={26} height={3} fill="#1C1822" />
        ))}
        {/* khung kính cao su, bậu kính */}
        {XE_KHACH.canh.map(([a, b], i) => (
          <rect key={`kh${i}`} x={a} y={ky0} width={b - a} height={ky1 - ky0} rx={18} fill="none" stroke="#141018" strokeWidth={10} />
        ))}
        <rect x={-600} y={760} width={3100} height={12} fill="#3E3646" />
        <rect x={-600} y={760} width={3100} height={2} fill={S3.warm} opacity={0.35} />
        {/* cột giữa các ô kính, búa thoát hiểm đỏ */}
        {XE_KHACH.cot.map((x) => (
          <g key={`cot${x}`}>
            <rect x={x - 22} y={346} width={44} height={426} fill={XK.pillar} />
            <rect x={x - 22} y={346} width={3} height={426} fill={S3.warm} opacity={0.35} />
          </g>
        ))}
        {[600, 1120].map((x) => (
          <g key={`bua${x}`}>
            <rect x={x - 9} y={452} width={18} height={30} rx={3} fill="#1A161E" />
            <path d={`M ${x} 458 L ${x} 506`} stroke="#B23A3A" strokeWidth={6} strokeLinecap="round" />
            <path d={`M ${x - 12} 456 L ${x + 12} 456`} stroke="#8A2C2C" strokeWidth={9} strokeLinecap="round" />
          </g>
        ))}
        {/* rèm kéo một nửa ở mỗi ô kính */}
        {XE_KHACH.canh.map(([a, b], i) => {
          const [wl, bl, wr, br] = rems[i];
          return (
            <g key={`rem${i}`}>
              <Rem x={a - 6} w={wl} buoc={bl} t={t} k={i * 2} />
              <Rem x={b + 6 - wr} w={wr} buoc={br} t={t} k={i * 2 + 1} />
            </g>
          );
        })}
        <path d="M -600 398 L 2500 398" stroke="#0F0C14" strokeWidth={3} />
        {/* sàn: thảm cao su có gân, vệt nắng xiên */}
        <rect x={-600} y={910} width={3100} height={500} fill={XK.floor} />
        {Array.from({ length: 14 }).map((_, i) => (
          <path key={`san${i}`} d={`M -600 ${914 + Math.pow(i, 1.5) * 5} L 2500 ${914 + Math.pow(i, 1.5) * 5}`} stroke="#1A151D" strokeWidth={2 + i * 0.2} />
        ))}
        {/* ghế dãy cạnh cửa kính */}
        {XE_KHACH.ghe.map((sx) => (
          <Ghe key={`g${sx}`} sx={sx} chai={sx === 790 || sx === 1540} tui={sx === 790} />
        ))}
        {/* dép dưới ghế, thùng carton dưới ghế cuối */}
        <path d="M 470 908 Q 488 896 512 904 L 512 910 L 470 910 Z M 506 912 Q 524 900 548 908 L 548 914 L 506 914 Z" fill="#6A4A3A" />
        <ellipse cx={1750} cy={912} rx={58} ry={6} fill="#000" opacity={0.45} />
        <rect x={1700} y={866} width={92} height={46} fill="#6E5236" />
        <path d="M 1700 878 L 1792 878" stroke="#A88E62" strokeWidth={3} />
        {/* đồ trên ghế trống: ba lô (ghế trước bạn), túi nilon, áo khoác vắt lưng ghế */}
        <g>
          <path d="M 742 860 L 744 784 Q 746 760 776 760 Q 806 760 808 784 L 812 860 Z" fill="#3E5470" />
          <path d="M 750 820 L 804 820 L 806 856 L 750 856 Z" fill="#344660" />
          <path d="M 752 820 L 804 820" stroke="#C9B48A" strokeWidth={2} />
          <path d="M 800 770 Q 822 800 812 846" stroke="#26344A" strokeWidth={6} fill="none" />
          <path d="M 744 790 L 748 770" stroke={S3.warm} strokeWidth={3} opacity={0.5} />
          <path d="M 236 860 Q 226 816 250 800 L 258 784 L 264 800 L 272 784 L 278 800 Q 304 816 296 860 Z" fill="#9A8288" />
          <path d="M 244 830 Q 266 822 292 832" stroke="#7A646A" strokeWidth={2} fill="none" />
          <path d="M 1574 712 Q 1590 700 1606 716 L 1612 820 Q 1596 840 1580 822 Z" fill="#5A5E3A" />
          <path d="M 1606 716 L 1630 790" stroke="#4A4E30" strokeWidth={10} strokeLinecap="round" />
        </g>
        {/* hành khách khác, ngủ gật */}
        <g filter="url(#blur3)">
          <Hero look={KHACH_LOOK.a} pose={khachPose(40, { blink: 1, headTilt: -12, armL: { a: 22, b: -40 } })} rimId={`${id}vienMo`} shadow={0} />
          <Hero look={KHACH_LOOK.b} pose={khachPose(540, { blink: 1, headTilt: -16, armL: { a: -10, b: -70 }, armR: { a: -10, b: -70 } })} rimId={`${id}vienMo`} shadow={0} />
          <Hero look={KHACH_LOOK.c} pose={khachPose(1290, { blink: 1, headTilt: 10, expr: 'neutral', armL: { a: 14, b: -24 } })} rimId={`${id}vienMo`} shadow={0} />
          <Hero look={KHACH_LOOK.d} pose={khachPose(1790, { look: -0.6, armL: { a: 18, b: -50 } })} rimId={`${id}vienMo`} shadow={0} />
        </g>
        {/* nắng xiên vào xe qua từng ô kính, mạnh nhất ở ô có mặt trời */}
        <g style={{ mixBlendMode: 'screen' }}>
          {XE_KHACH.canh.map(([a, b], i) => {
            const [wl, , wr] = rems[i];
            const x0 = a + wl;
            const x1 = b - wr;
            const o = i === 2 ? 0.75 : i === 1 ? 0.45 : 0.22;
            return <path key={`nang${i}`} d={`M ${x0} ${ky0 + 10} L ${x1} ${ky0 + 10} L ${x1 + 330} 1060 L ${x0 + 330} 1060 Z`} fill="url(#kitShaft)" opacity={o} />;
          })}
          <path d="M 980 914 L 1210 914 L 1380 1040 L 1120 1040 Z" fill={S3.warm} opacity={0.12} />
          <path d="M 440 914 L 620 914 L 780 1040 L 560 1040 Z" fill={S3.warm} opacity={0.07} />
        </g>
      </g>
      <LightVeil
        id={`${id}veil`}
        lights={[
          [sun.x, sun.y, 400],
          [1040, 700, 230],
          [380, 560, 230],
          [1180, 960, 220],
        ]}
        o={veil}
      />
      <Glow x={sun.x} y={sun.y} r={330} o={0.5} />
      <Glow x={sun.x + 60} y={sun.y + 40} r={520} o={0.18} />
      <Dust t={t} seed={57} x0={640} y0={420} w={520} h={460} n={32} />
    </g>
  );
};

/** Lớp vẽ SAU nhân vật: tay vịn giữa hai ghế và đệm ghế phía lối đi (gần máy hơn nên thấp và to hơn, che bàn chân). */
export const XeKhachTruoc: React.FC<{ t: number }> = ({ t }) => {
  const Y = XE_KHACH.seatY;
  return (
    <g transform={`translate(0 ${xkRung(t)})`}>
      {XE_KHACH.ghe.map((sx) => (
        <g key={sx}>
          {/* đệm ghế lối đi: gần máy hơn nên thấp và to hơn, khung ghế tối xuống sàn */}
          <ellipse cx={sx - 30} cy={Y + 206} rx={110} ry={12} fill="#000" opacity={0.45} />
          <path d={`M ${sx - 80} ${Y + 86} L ${sx - 86} ${Y + 202} M ${sx + 20} ${Y + 86} L ${sx + 26} ${Y + 202} M ${sx - 84} ${Y + 170} L ${sx + 24} ${Y + 170}`} stroke="#141016" strokeWidth={10} strokeLinecap="round" />
          <rect x={sx - 108} y={Y + 32} width={156} height={20} rx={8} fill="#5A3940" />
          <rect x={sx - 112} y={Y + 46} width={164} height={44} rx={14} fill="#3E262C" />
          <path d={`M ${sx - 108} ${Y + 34} L ${sx + 40} ${Y + 34}`} stroke={S3.warm} strokeWidth={2.5} opacity={0.3} />
          {/* tay vịn giữa hai ghế: đầu tròn phía trước, chân nối vào khung đệm */}
          <path d={`M ${sx + 16} ${Y - 22} L ${sx + 22} ${Y + 34}`} stroke="#2A1C22" strokeWidth={11} strokeLinecap="round" />
          <rect x={sx - 84} y={Y - 38} width={116} height={17} rx={8.5} fill="#3E2A30" />
          <rect x={sx - 80} y={Y - 38} width={106} height={4} rx={2} fill={S3.warm} opacity={0.35} />
        </g>
      ))}
    </g>
  );
};

/** Tiền cảnh mờ tối theo toạ độ màn hình (vẽ ngoài camT): tựa ghế lối đi hàng trước, tay vịn + đệm ghế gần máy. */
export const XeKhachMo: React.FC<{ t: number; ben?: 'trai' | 'phai' | 'ca' }> = ({ t, ben = 'trai' }) => {
  const r = xkRung(t) * 1.6;
  return (
    <Foreground blur={10}>
      <g transform={`translate(0 ${r})`}>
        {ben !== 'phai' ? (
          <g>
            <path d="M -80 1120 L -80 470 Q -60 400 60 396 Q 170 394 200 450 L 250 1120 Z" fill="#150F18" />
            <rect x={-40} y={300} width={190} height={130} rx={50} fill="#1B141E" />
            <path d="M 196 452 L 246 1120" stroke={S3.warm} strokeWidth={8} opacity={0.4} />
            <path d="M 150 330 Q 170 360 160 420" stroke={S3.warm} strokeWidth={6} fill="none" opacity={0.35} />
          </g>
        ) : null}
        {ben !== 'trai' ? (
          <g>
            <path d="M 1360 1120 L 1500 960 Q 1530 930 1600 930 L 2000 930 L 2000 1120 Z" fill="#140F17" />
            <path d="M 1500 960 Q 1530 930 1600 930 L 2000 930" stroke={S3.warm} strokeWidth={6} fill="none" opacity={0.3} />
          </g>
        ) : null}
      </g>
    </Foreground>
  );
};
