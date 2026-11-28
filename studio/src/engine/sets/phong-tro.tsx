import React from 'react';
import { makeRoom, Box, Pt, pts } from '../room';
import { RoomShell, FloorShadow, stand } from '../furnish';
import { Glow, LightVeil, Dust } from '../light';
import { DuskSky } from '../kit';
import { rnd, lerp, clamp } from '../anim';

/*
 PHÒNG TRỌ (địa điểm A): phòng trọ gác lửng ở phố, dựng bằng room kit (một điểm tụ), sàn gạch men.

 HÌNH HỌC
   PHONG_TRO = makeRoom({ x: 960, y: 470 }, back { x0: 470, x1: 1450, y0: 270, y1: 750 }, 3.3)
   Tường sau 980 x 480 (trần thấp), điểm tụ (960, 470) = v 0.417. Điểm trong phòng: PHONG_TRO.P(u, v, w).
   Người đứng ở stand(PHONG_TRO, u, w) cao 0.62 chiều cao tường (k mặc định). Ở w 0.36: scale 1.05, cao ~397 px
   (tường ở độ sâu đó cao 641 px); ngồi bó gối trên chiếu (w 0.5): scale 1.21.

 NEO (toạ độ màn hình ở camera gốc, làm tròn; hàm pt* trả số chính xác)
   chỗ ngồi chiếu   PT_NEO.ngoi u 0.2 w 0.5       sàn (509, 900)   ptNgoi() -> { floorY, x, scale }
                    dùng: ngoiTai(n.floorY, n.x, n.scale, 'boGoi', { yaw: 0.6, facing: 1 })  (quay mặt về bàn bên phải)
   chỗ đứng live    PT_NEO.dungLive u 0.56 w 0.36  sàn (1038, 844)  ptDung() = stand(...) -> hông (1038, 697) scale 1.05
                    bạn nhìn sang phải về đèn vòng: yaw 0.35..0.6, rimId 'rimR'
   đèn vòng         PT_NEO.denVong u 0.68 w 0.45: cu tâm (1217, 500) r 58; moi tâm (1217, 486) r 80  -> ptVong(variant)
   bàn gấp thấp     PT_NEO.ban[variant]: cu u 0.33..0.45 w 0.44..0.56 mặt v 0.885 (x 720..900, y 794..840);
                    moi u 0.29..0.44 w 0.44..0.58 v 0.87 (x 663..880, y 784..835)
                    ptBan(a, d, variant): a 0..1 trái→phải, d 0..1 sau→trước. Bát phở ('moi'): ptBan(PT_NEO.batPho.a,
                    PT_NEO.batPho.d, 'moi') = (721, 810), mặt bàn để trống chỗ đó; bàn 'cu' có laptop, ấm, ly, điện thoại sạc
   tủ nhựa ngăn kéo PT_NEO.tu u 0.015..0.13 w 0..0.11 v 0.6..1 (x 445..567, y 565..773); ngăn hé = ngăn thứ 2 từ trên
                    nóc tủ: ptNocTu(a) (nồi cơm ở a 0.25, chai nước 0.55, ấm 0.8). 'moi' = tủ gỗ cùng chỗ.
   cửa sổ           ptCuaSo(variant): cu x 637..803 y 366..500 (song sắt, nhà đối diện, dây điện); moi x 529..862 y 318..625
   quạt trần        u 0.42 w 0.5, bầu quạt ~ (840, 218); đèn tuýp trần u 0.27..0.51 w 0.12 (x 714..971, y 252)
   chiếu            u 0.08..0.49 w 0.25..0.74; nệm sát tường u 0.15..0.42 w 0..0.27 ('moi': giường gỗ + thảm cùng chỗ)
   ghế nhựa đỏ      u 0.47 w 0.27 với 3 chai mật ong (sau lưng người đứng live)
   gác lửng (cu)    u 0.76..1 v 0.30 w 0..0.42, thang u 0.8..0.86; dưới gác 3 thùng carton trơn (chữ do shot vẽ: ptThung(i)
                    trả tâm + rộng/cao mặt trước), két chai mật ong, túi nilon; giá giày sát tường phải w 0.5..0.6
   dây phơi (cu)    w 0.2 v 0.1 từ tường trái sang tường phải; đồ phơi ở u 0.05..0.4

 KHUNG CAMERA GỢI Ý  (<g transform={camT(cx, cy, zoom)}>)
   toàn phòng                camT(960, 560, 1.0)        (veil 0.32; 0.28 khi cần thấy sàn rõ)
   trung góc live            camT(1100, 560, 1.8)
   cận mặt bạn ở góc live    camT(1060, 520, 3.6)       (bạn yaw 0.45 ở ptDung(); bọc PhongTro trong filter blur6)
   trung bạn ngồi chiếu      camT(620, 740, 1.7)
   phòng tối (ngồi chiếu)    camT(800, 600, 1.25)
   cận đèn vòng (trong phòng) camT(1200, 500, 3.2); cận hẳn: <DenVong /> full khung

 THỨ TỰ VẼ TRONG SHOT
   <PhongTro .../> → nhân vật → <PhongTroPhu .../> (ánh đèn vòng hắt lên người, màn đêm khi dark) →
   ngoài nhóm camera: <Foreground blur={10}><PhongTroTruoc .../></Foreground> (toạ độ màn hình 1920x1080).
   Cảnh tối cuối phim: dark 1, ringOn 0, cùng một screenGlow {x,y} (toạ độ thế giới, chỗ màn hình điện thoại) cho cả
   PhongTro và PhongTroPhu: màn đêm phủ cả nhân vật, chỉ chừa vùng ~140 quanh màn hình và cửa sổ. Quạt chậm lại theo dark;
   nếu dark đổi trong shot, truyền quat={góc} để cánh quạt không giật. Đèn chờ nồi cơm / ổ điện vẫn sáng.

 EXPORT
   PHONG_TRO, PT_NEO, ptSan(u,w), ptBan(a,d,variant), ptNgoi(u?,w?), ptDung(u?,w?), ptVong(variant), ptCuaSo(variant),
   ptNocTu(a), ptThung(i)
   PhongTro      { t, id?, variant?: 'cu'|'moi', dark?: 0..1, ringOn?: 0..1, veil?: number (0.45), screenGlow?: {x,y,o?},
                   troi?: 'dem'|'chieu', quat?: number (góc cánh quạt, rad; mặc định theo t) }
   PhongTroPhu   { t, id?, variant?, dark?, ringOn?, screenGlow? }   lớp phủ vẽ SAU nhân vật
   PhongTroTruoc { t, variant?, dark?, ben?: 'trai'|'phai'|'ca' }   tiền cảnh toạ độ màn hình, bọc <Foreground blur>
   DenVong       { x?, y?, r?, on?, t?, batLuc?, dienThoai?, id? }   đèn vòng nhìn chính diện; denVongKhe(x,y,r) = ô điện thoại
   NganKeo       { mo?: 0..1, t?, id?, tone?, dark? }    ngăn kéo nhìn xiên từ trên; nganKeoDiem(a, d, mo) = điểm trong lòng ngăn
   ChieuTop      { id?, goc?, lights?, tone?: 'lanh'|'am', dark? }   chiếu cói hoa nhìn từ trên, phủ kín khung
   BanTop        { id?, edge?, goc?, lights?, tone?, dark? }  mặt bàn laminate vân gỗ nhìn từ trên; edge 1300 = thẳng đứng
*/

export const PHONG_TRO = makeRoom({ x: 960, y: 470 }, { x0: 470, x1: 1450, y0: 270, y1: 750 }, 3.3);
export type BienTheTro = 'cu' | 'moi';
type Den = [number, number, number];
const R = PHONG_TRO;
const P = R.P;
const Q = R.Q;
const ks = (w: number) => R.s(w);
const F = (u: number, w: number) => P(u, 1, w);

export const PT_NEO = {
  ngoi: { u: 0.2, w: 0.5 },
  dungLive: { u: 0.56, w: 0.36 },
  denVong: { u: 0.68, w: 0.45, v: 0.46 },
  tu: { u: [0.015, 0.13] as [number, number], v: [0.6, 1] as [number, number], w: [0, 0.11] as [number, number] },
  ban: {
    cu: { u: [0.33, 0.45] as [number, number], w: [0.44, 0.56] as [number, number], v: 0.885 },
    moi: { u: [0.29, 0.44] as [number, number], w: [0.44, 0.58] as [number, number], v: 0.87 },
  },
  batPho: { a: 0.36, d: 0.55 },
  quat: { u: 0.42, w: 0.5 },
};

export const ptSan = (u: number, w: number) => F(u, w);
export const ptBan = (a: number, d: number, variant: BienTheTro = 'cu') => {
  const b = PT_NEO.ban[variant];
  return P(lerp(b.u[0], b.u[1], a), b.v, lerp(b.w[0], b.w[1], d));
};
export const ptNgoi = (u = PT_NEO.ngoi.u, w = PT_NEO.ngoi.w) => {
  const p = F(u, w);
  return { floorY: p.y, x: p.x, scale: stand(R, u, w).scale };
};
export const ptDung = (u = PT_NEO.dungLive.u, w = PT_NEO.dungLive.w) => stand(R, u, w);
export const ptVong = (variant: BienTheTro = 'cu') => {
  const n = PT_NEO.denVong;
  const c = P(n.u, variant === 'moi' ? 0.44 : n.v, n.w);
  return { x: c.x, y: c.y, r: (variant === 'moi' ? 55 : 40) * ks(n.w) };
};
export const ptCuaSo = (variant: BienTheTro = 'cu') => {
  const a = variant === 'moi' ? P(0.06, 0.1, 0) : P(0.17, 0.2, 0);
  const b = variant === 'moi' ? P(0.4, 0.74, 0) : P(0.34, 0.48, 0);
  return { x0: a.x, y0: a.y, x1: b.x, y1: b.y };
};
export const ptNocTu = (a: number) => P(lerp(0.025, 0.12, a), 0.6, 0.055);
type Khoi = { u: [number, number]; v: [number, number]; w: [number, number] };
const THUNG: Khoi[] = [
  { u: [0.8, 0.95], v: [0.78, 1], w: [0.03, 0.17] },
  { u: [0.815, 0.93], v: [0.6, 0.78], w: [0.05, 0.15] },
  { u: [0.885, 0.99], v: [0.82, 1], w: [0.2, 0.31] },
];
/** Mặt trước thùng carton thứ i dưới gác (cu): tâm và bề rộng màn hình, để shot viết chữ lên thùng. */
export const ptThung = (i: number) => {
  const b = THUNG[i % THUNG.length];
  const a = P(b.u[0], b.v[0], b.w[1]);
  const c = P(b.u[1], b.v[1], b.w[1]);
  return { x: (a.x + c.x) / 2, y: (a.y + c.y) / 2, w: c.x - a.x, h: c.y - a.y };
};

const PAL = {
  cu: { wall: '#4B5752', side: '#3D4743', floor: '#4A474D', lines: '#2E2B31', ceiling: '#25262C' },
  moi: { wall: '#5A4C47', side: '#493D3A', floor: '#4E3B33', lines: '#33251F', ceiling: '#2A2327' },
};

// ---------- small things, drawn at a screen point with a scale ----------
const Chai: React.FC<{ x: number; y: number; k: number; c?: string; nhan?: string; h?: number }> = ({ x, y, k, c = '#B9782A', nhan = '#D9CCB0', h = 44 }) => (
  <g>
    <ellipse cx={x + 3 * k} cy={y + 1} rx={11 * k} ry={3 * k} fill="#000" opacity={0.35} />
    <rect x={x - 8 * k} y={y - h * k} width={16 * k} height={h * k} rx={4 * k} fill={c} />
    <rect x={x - 4 * k} y={y - (h + 9) * k} width={8 * k} height={10 * k} fill={c} />
    <rect x={x - 5 * k} y={y - (h + 15) * k} width={10 * k} height={7 * k} rx={1.5 * k} fill="#3A2A22" />
    <rect x={x - 8 * k} y={y - h * 0.62 * k} width={16 * k} height={h * 0.28 * k} fill={nhan} opacity={0.85} />
    <rect x={x - 6 * k} y={y - (h - 4) * k} width={3 * k} height={(h - 8) * k} rx={1.5 * k} fill="#fff" opacity={0.2} />
  </g>
);

/** Electric rice cooker: white body with a pink flower band, a dark lid, a tiny standby light. */
const NoiCom: React.FC<{ x: number; y: number; k: number; led: number }> = ({ x, y, k, led }) => (
  <g>
    <ellipse cx={x + 4 * k} cy={y} rx={30 * k} ry={6 * k} fill="#000" opacity={0.4} />
    <path d={`M ${x - 26 * k} ${y - 4 * k} L ${x - 28 * k} ${y - 40 * k} Q ${x} ${y - 46 * k} ${x + 28 * k} ${y - 40 * k} L ${x + 26 * k} ${y - 4 * k} Q ${x} ${y + 2 * k} ${x - 26 * k} ${y - 4 * k} Z`} fill="#A9A49B" />
    <path d={`M ${x - 27 * k} ${y - 26 * k} Q ${x} ${y - 21 * k} ${x + 27 * k} ${y - 26 * k} L ${x + 27.5 * k} ${y - 19 * k} Q ${x} ${y - 14 * k} ${x - 27.5 * k} ${y - 19 * k} Z`} fill="#B07A84" />
    {[-14, 0, 14].map((d) => <circle key={d} cx={x + d * k} cy={y - 20.5 * k} r={2.2 * k} fill="#E0C8C8" />)}
    <path d={`M ${x - 28 * k} ${y - 40 * k} Q ${x} ${y - 62 * k} ${x + 28 * k} ${y - 40 * k} Q ${x} ${y - 46 * k} ${x - 28 * k} ${y - 40 * k} Z`} fill="#8E8A84" />
    <rect x={x - 8 * k} y={y - 58 * k} width={16 * k} height={6 * k} rx={3 * k} fill="#3A3436" />
    <rect x={x + 10 * k} y={y - 14 * k} width={9 * k} height={6 * k} rx={1 * k} fill="#3A3436" />
    <circle cx={x + 14.5 * k} cy={y - 11 * k} r={1.8 * k} fill="#FFA640" opacity={0.4 + 0.6 * led} />
    <path d={`M ${x - 26 * k} ${y - 36 * k} L ${x - 24 * k} ${y - 8 * k}`} stroke="#fff" strokeWidth={3 * k} opacity={0.18} strokeLinecap="round" />
  </g>
);

/** Electric kettle (ấm siêu tốc): steel jug on a black base, black handle. */
const AmSieuToc: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) => (
  <g>
    <ellipse cx={x + 3 * k} cy={y} rx={20 * k} ry={4.5 * k} fill="#000" opacity={0.4} />
    <rect x={x - 17 * k} y={y - 7 * k} width={34 * k} height={7 * k} rx={2 * k} fill="#1E1C22" />
    <path d={`M ${x - 15 * k} ${y - 7 * k} L ${x - 13 * k} ${y - 44 * k} L ${x + 11 * k} ${y - 44 * k} L ${x + 15 * k} ${y - 7 * k} Z`} fill="#7F8A92" />
    <path d={`M ${x - 13 * k} ${y - 44 * k} L ${x - 22 * k} ${y - 48 * k} L ${x - 12 * k} ${y - 38 * k} Z`} fill="#6A747C" />
    <path d={`M ${x + 13 * k} ${y - 40 * k} Q ${x + 28 * k} ${y - 38 * k} ${x + 26 * k} ${y - 24 * k} Q ${x + 24 * k} ${y - 12 * k} ${x + 14 * k} ${y - 12 * k}`} stroke="#1E1C22" strokeWidth={6 * k} fill="none" />
    <rect x={x - 13 * k} y={y - 47 * k} width={24 * k} height={4 * k} rx={2 * k} fill="#1E1C22" />
    <rect x={x - 10 * k} y={y - 40 * k} width={3.5 * k} height={28 * k} rx={1.5 * k} fill="#fff" opacity={0.25} />
  </g>
);

/** A plastic cup of iced tea (ly trà đá). */
const LyTra: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) => (
  <g>
    <ellipse cx={x + 2 * k} cy={y} rx={11 * k} ry={3 * k} fill="#000" opacity={0.35} />
    <path d={`M ${x - 10 * k} ${y - 30 * k} L ${x + 10 * k} ${y - 30 * k} L ${x + 7.5 * k} ${y} L ${x - 7.5 * k} ${y} Z`} fill="#C9A060" opacity={0.75} />
    <path d={`M ${x - 9 * k} ${y - 24 * k} L ${x + 9 * k} ${y - 24 * k}`} stroke="#E8DCC0" strokeWidth={2 * k} opacity={0.6} />
    <ellipse cx={x} cy={y - 30 * k} rx={10 * k} ry={2.6 * k} fill="none" stroke="#D8D0C0" strokeWidth={1.5 * k} opacity={0.7} />
    <path d={`M ${x + 3 * k} ${y - 30 * k} L ${x + 8 * k} ${y - 44 * k}`} stroke="#C0484A" strokeWidth={2.2 * k} strokeLinecap="round" />
  </g>
);

// ---------- the window ----------
const CuaSo: React.FC<{ id: string; t: number; variant: BienTheTro; dark: number; troi: 'dem' | 'chieu' }> = ({ id, t, variant, dark, troi }) => {
  const { x0, y0, x1, y1 } = ptCuaSo(variant);
  const w = x1 - x0;
  const h = y1 - y0;
  const moi = variant === 'moi';
  const litP = 0.42 + 0.33 * dark;
  const far: React.ReactNode[] = [];
  let x = x0 - 8;
  let i = 0;
  while (x < x1) {
    const bw = (moi ? 22 : 18) + rnd(61, i) * (moi ? 46 : 30);
    const bh = h * ((moi ? 0.3 : 0.22) + rnd(62, i) * (moi ? 0.55 : 0.35));
    const by = y1 - bh;
    far.push(<rect key={`fb${i}`} x={x} y={by} width={bw + 1} height={bh} fill={i % 2 ? '#1A1A33' : '#20203B'} />);
    for (let r = 0; r < 12; r++) {
      for (let c = 0; c < 3; c++) {
        const wy = by + 6 + r * 9;
        if (wy > y1 - 4) break;
        if (rnd(63 + c, i * 13 + r) > litP)
          far.push(<rect key={`fw${i}-${r}-${c}`} x={x + 4 + c * (bw / 3.2)} y={wy} width={3} height={4} fill={rnd(64, i + r + c) > 0.7 ? '#BFD6FF' : '#FFC27A'} opacity={0.55 + 0.4 * rnd(65, r + c * 7 + i)} />);
      }
    }
    if (moi && rnd(66, i) > 0.82) far.push(<circle key={`ra${i}`} cx={x + bw / 2} cy={by - 3} r={2.6} fill="#FF4A3A" opacity={0.3 + 0.7 * (0.5 + 0.5 * Math.sin(t / 8 + i))} />);
    x += bw;
    i++;
  }
  // the building across the alley (cu): close facade, lit windows, AC units, a balcony with washing
  const near: React.ReactNode[] = [];
  if (!moi) {
    const fx = x0 + w * 0.36;
    near.push(<rect key="nf" x={fx} y={y0 + h * 0.18} width={w} height={h} fill="#2A2734" />);
    near.push(<rect key="nfe" x={fx} y={y0 + h * 0.18} width={6} height={h} fill="#3A3644" />);
    for (let r = 0; r < 3; r++) {
      for (let c = 0; c < 2; c++) {
        const wx = fx + 16 + c * 50;
        const wy = y0 + h * 0.26 + r * 40;
        const on = rnd(71, r * 3 + c) > litP - 0.08;
        near.push(<rect key={`nw${r}${c}`} x={wx} y={wy} width={28} height={22} fill={on ? ((c + r) % 2 ? '#F2C27A' : '#CFE0F2') : '#17151F'} opacity={on ? 0.85 : 1} />);
        near.push(<rect key={`ng${r}${c}`} x={wx - 2} y={wy + 22} width={32} height={3} fill="#1A1822" />);
        if ((r + c) % 2 === 0)
          near.push(
            <g key={`ac${r}${c}`}>
              <rect x={wx + 32} y={wy + 4} width={14} height={12} fill="#6A6874" />
              <circle cx={wx + 39} cy={wy + 10} r={4} fill="#4A4854" />
            </g>,
          );
      }
    }
    near.push(<path key="rail" d={`M ${fx} ${y0 + h * 0.62} L ${x1} ${y0 + h * 0.62}`} stroke="#14121A" strokeWidth={3} />);
    [0, 1, 2].forEach((k) => near.push(<rect key={`cl${k}`} x={fx + 14 + k * 20} y={y0 + h * 0.62} width={12} height={16 + k * 3} fill={['#8A4A4A', '#4A6A8A', '#B8A880'][k]} opacity={0.75} />));
  }
  // tangled street wires across the view: very much the city
  const wires = [0.16, 0.24, 0.33].map((k, j) => (
    <path key={`dd${j}`} d={`M ${x0 - 4} ${y0 + h * k} Q ${x0 + w * 0.5} ${y0 + h * (k + 0.12 + j * 0.03)} ${x1 + 4} ${y0 + h * (k + 0.03)}`} stroke="#0A0910" strokeWidth={1.6} fill="none" />
  ));
  return (
    <g>
      <defs>
        <clipPath id={`${id}cs`}>
          <rect x={x0} y={y0} width={w} height={h} />
        </clipPath>
        <linearGradient id={`${id}tr`} x1="0" y1={y0} x2="0" y2={y1} gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#0A0D24" />
          <stop offset="62%" stopColor="#1C2046" />
          <stop offset="100%" stopColor="#4A3050" />
        </linearGradient>
      </defs>
      <g clipPath={`url(#${id}cs)`}>
        {troi === 'chieu' ? <DuskSky id={`${id}dsk`} x0={x0} y0={y0} w={w} h={h} horizonY={y0 + h * 0.86} /> : <rect x={x0} y={y0} width={w} height={h} fill={`url(#${id}tr)`} />}
        {moi ? <Glow x={x0 + w * 0.5} y={y1} r={w * 0.6} o={0.35 * (1 - 0.6 * dark)} /> : null}
        {far}
        {near}
        {moi
          ? Array.from({ length: 14 }).map((_, k) => (
              <circle key={`bk${k}`} cx={x0 + rnd(81, k) * w} cy={y1 - rnd(82, k) * h * 0.18} r={3 + rnd(83, k) * 6} fill={k % 3 ? '#FFC27A' : '#FF9A7A'} opacity={(0.25 + 0.3 * rnd(84, k)) * (1 - 0.5 * dark)} filter="url(#blur3)" />
            ))
          : null}
        {wires}
        <path d={`M ${x0 + w * 0.1} ${y1} L ${x0 + w * 0.45} ${y0} L ${x0 + w * 0.55} ${y0} L ${x0 + w * 0.2} ${y1} Z`} fill="#fff" opacity={0.05} />
        <rect x={x0} y={y0} width={w} height={h} fill="#000" opacity={0.45 * dark} />
      </g>
      {/* aluminium sliding frame */}
      <g fill="#34383E">
        <rect x={x0 - 9} y={y0 - 9} width={w + 18} height={10} />
        <rect x={x0 - 9} y={y1 - 1} width={w + 18} height={9} />
        <rect x={x0 - 9} y={y0 - 9} width={10} height={h + 17} />
        <rect x={x1 - 1} y={y0 - 9} width={10} height={h + 17} />
        {moi ? [1, 2].map((k) => <rect key={k} x={x0 + (w * k) / 3 - 3} y={y0} width={6} height={h} />) : <rect x={x0 + w / 2 - 4} y={y0} width={8} height={h} />}
      </g>
      {/* iron bars (song sắt) with a simple arch pattern, painted dark green */}
      {!moi ? (
        <g stroke="#1E2B28" strokeWidth={4.5} fill="none">
          {Array.from({ length: Math.floor(w / 24) }).map((_, k) => (
            <path key={k} d={`M ${x0 + 12 + k * 24} ${y0 - 4} L ${x0 + 12 + k * 24} ${y1 + 4}`} />
          ))}
          <path d={`M ${x0 - 4} ${y0 + h * 0.3} L ${x1 + 4} ${y0 + h * 0.3} M ${x0 - 4} ${y0 + h * 0.72} L ${x1 + 4} ${y0 + h * 0.72}`} />
          {Array.from({ length: Math.floor(w / 48) }).map((_, k) => (
            <path key={`a${k}`} d={`M ${x0 + 12 + k * 48} ${y0 + h * 0.3} Q ${x0 + 36 + k * 48} ${y0 + h * 0.1} ${x0 + 60 + k * 48} ${y0 + h * 0.3}`} strokeWidth={3} />
          ))}
        </g>
      ) : null}
      <rect x={x0 - 16} y={y1 + 6} width={w + 32} height={9} fill="#5A5658" />
      <rect x={x0 - 16} y={y1 + 6} width={w + 32} height={2} fill="#9FB4D0" opacity={0.35} />
    </g>
  );
};

/** Sheer voile curtains (rèm voan) for the new room's big window, with a rod. */
const RemVoan: React.FC<{ t: number }> = ({ t }) => {
  const { x0, y0, x1, y1 } = ptCuaSo('moi');
  const panel = (xa: number, xb: number, side: number) => {
    const sw = Math.sin(t / 40 + side) * 4;
    return (
      <g>
        <path d={`M ${xa} ${y0 - 22} L ${xb} ${y0 - 22} L ${xb + sw} ${y1 + 70} L ${xa + sw * 0.5} ${y1 + 74} Z`} fill="#D8D0C8" opacity={0.28} />
        {Array.from({ length: 6 }).map((_, k) => {
          const fx = xa + ((xb - xa) * (k + 0.5)) / 6;
          return <path key={k} d={`M ${fx} ${y0 - 20} Q ${fx + 6 + sw} ${(y0 + y1) / 2} ${fx + sw} ${y1 + 72}`} stroke="#EEE6DC" strokeWidth={5} opacity={0.18} fill="none" />;
        })}
      </g>
    );
  };
  return (
    <g>
      {panel(x0 - 60, x0 + 80, 0)}
      {panel(x1 - 90, x1 + 56, 2)}
      <rect x={x0 - 70} y={y0 - 30} width={x1 - x0 + 140} height={7} rx={3} fill="#1A1418" />
    </g>
  );
};

// ---------- ceiling fan and tube light ----------
const QuatTran: React.FC<{ goc: number; bong: number }> = ({ goc, bong }) => {
  const { u, w } = PT_NEO.quat;
  const hv = 0.075;
  const top = P(u, 0, w);
  const hub = P(u, hv, w);
  const k = ks(w);
  const blade = (a: number, v: number, dw = 0) => {
    const at = (da: number, rr: number) => P(u + Math.cos(a + da) * 0.12 * rr, v, w + dw + Math.sin(a + da) * 0.11 * rr);
    return pts([at(-0.32, 0.17), at(0.32, 0.17), at(0.09, 1), at(0.03, 1.02), at(-0.09, 1)]);
  };
  const ang = [0, 1, 2].map((i) => goc + (i * 2 * Math.PI) / 3);
  const rimX = P(u + 0.12, hv, w).x - hub.x;
  const rimY = Math.abs(P(u, hv, w + 0.11).y - hub.y);
  return (
    <g>
      {/* a soft shadow of the blades on the ceiling from the tube */}
      <g filter="url(#blur6)" opacity={0.22 * bong}>
        {ang.map((a, i) => (
          <polygon key={`s${i}`} points={blade(a + 0.12, 0.005, 0.05)} fill="#000" />
        ))}
      </g>
      <path d={`M ${top.x} ${top.y} L ${hub.x} ${hub.y - 8 * k}`} stroke="#4A464C" strokeWidth={5 * k} />
      <ellipse cx={top.x} cy={top.y + 3 * k} rx={14 * k} ry={4 * k} fill="#5A565C" />
      <ellipse cx={hub.x} cy={hub.y} rx={rimX} ry={rimY} fill="#C8D0D8" opacity={0.05} />
      {ang.map((a, i) => (
        <polygon key={i} points={blade(a, hv + 0.004)} fill={i === 0 ? '#8C8580' : '#7E7873'} stroke="#2E2A2E" strokeWidth={1.5} />
      ))}
      <ellipse cx={hub.x} cy={hub.y + 3 * k} rx={24 * k} ry={9 * k} fill="#6E6A6C" />
      <path d={`M ${hub.x - 22 * k} ${hub.y + 2 * k} Q ${hub.x - 20 * k} ${hub.y - 14 * k} ${hub.x} ${hub.y - 14 * k} Q ${hub.x + 20 * k} ${hub.y - 14 * k} ${hub.x + 22 * k} ${hub.y + 2 * k} Z`} fill="#8E8A88" />
      <ellipse cx={hub.x} cy={hub.y + 9 * k} rx={8 * k} ry={3 * k} fill="#3A363A" />
    </g>
  );
};

const DenTuyp: React.FC<{ on: number }> = ({ on }) => {
  const a = P(0.27, 0, TUYP_W);
  const b = P(0.51, 0, TUYP_W);
  const k = ks(TUYP_W);
  return (
    <g>
      <rect x={a.x} y={a.y} width={b.x - a.x} height={7 * k} fill="#9A9EA4" />
      <rect x={a.x - 4} y={a.y + 3 * k} width={8} height={10 * k} fill="#6A6E74" />
      <rect x={b.x - 4} y={a.y + 3 * k} width={8} height={10 * k} fill="#6A6E74" />
      <rect x={a.x + 4} y={a.y + 7 * k} width={b.x - a.x - 8} height={6 * k} rx={3 * k} fill={on > 0.05 ? '#EAF6FF' : '#6E7278'} opacity={0.35 + 0.65 * Math.max(on, 0.1)} />
    </g>
  );
};

// ---------- the live corner: backdrop, fairy lights, stool, ring light on a tripod ----------
const PhongNen: React.FC<{ variant: BienTheTro; t: number; ledOn: number; chiDen?: boolean }> = ({ variant, t, ledOn, chiDen }) => {
  const moi = variant === 'moi';
  const a = P(0.43, 0.08, 0);
  const b = P(0.69, 0.86, 0);
  const x0 = a.x;
  const x1 = b.x;
  const y0 = a.y;
  const y1 = b.y;
  const n = 9;
  const base = moi ? '#6E6058' : '#7C6474';
  const fold = moi ? '#5E5048' : '#6A5262';
  const dot = moi ? '#8A7A6A' : '#A88294';
  const bottom = Array.from({ length: n + 1 })
    .map((_, i) => `L ${x0 + ((x1 - x0) * (n - i)) / n} ${y1 + (i % 2 ? 8 : -2)}`)
    .join(' ');
  const sag = (s: number) => y0 + 22 + Math.sin(s * Math.PI) * 26;
  const bulbs = Array.from({ length: 15 }).map((_, i) => {
    const s = (i + 0.5) / 15;
    const tw = 0.75 + 0.25 * Math.sin(t / 7 + i * 1.9);
    const c = moi ? '#FFD9A0' : ['#FFD9A0', '#FFB0A0', '#A0D8FF'][i % 3];
    return (
      <g key={i}>
        <circle cx={x0 + (x1 - x0) * s} cy={sag(s) + 4} r={3.2} fill={ledOn > 0.05 ? c : '#4A4450'} opacity={0.4 + 0.6 * ledOn * tw} />
        {ledOn > 0.05 && chiDen ? <Glow x={x0 + (x1 - x0) * s} y={sag(s) + 4} r={20} o={0.5 * ledOn * tw} /> : null}
      </g>
    );
  });
  if (chiDen) return <g>{bulbs}</g>;
  const d = Array.from({ length: 21 })
    .map((_, i) => `${i ? 'L' : 'M'} ${x0 + ((x1 - x0) * i) / 20} ${sag(i / 20)}`)
    .join(' ');
  return (
    <g>
      <path d={`M ${x0} ${y0} L ${x1} ${y0} ${bottom} Z`} fill={base} />
      {Array.from({ length: n }).map((_, i) => (
        <path key={`f${i}`} d={`M ${x0 + ((x1 - x0) * (i + 0.5)) / n} ${y0 + 6} Q ${x0 + ((x1 - x0) * (i + 0.62)) / n} ${(y0 + y1) / 2} ${x0 + ((x1 - x0) * (i + 0.45)) / n} ${y1}`} stroke={fold} strokeWidth={14} opacity={0.6} fill="none" />
      ))}
      {Array.from({ length: 70 }).map((_, i) => {
        const px = x0 + 10 + rnd(21, i) * (x1 - x0 - 20);
        const py = y0 + 14 + rnd(22, i) * (y1 - y0 - 24);
        return moi ? (
          <rect key={`d${i}`} x={px} y={py} width={3} height={3} fill={dot} opacity={0.5} />
        ) : (
          <g key={`d${i}`} fill={dot} opacity={0.75}>
            {[0, 1.26, 2.51, 3.77, 5.03].map((r) => (
              <circle key={r} cx={px + Math.cos(r) * 3} cy={py + Math.sin(r) * 3} r={1.8} />
            ))}
          </g>
        );
      })}
      {/* the rod and the clips */}
      <rect x={x0 - 10} y={y0 - 6} width={x1 - x0 + 20} height={5} rx={2} fill="#1C181E" />
      {[0, 0.25, 0.5, 0.75, 1].map((k) => (
        <rect key={k} x={x0 + (x1 - x0) * k - 4} y={y0 - 8} width={8} height={14} rx={2} fill="#3A3640" />
      ))}
      {/* fairy lights across the top */}
      <path d={d} stroke="#16131A" strokeWidth={1.6} fill="none" />
      {bulbs}
    </g>
  );
};

/** The red plastic stool (ghế nhựa đỏ) with a few honey bottles for the live. */
const GheNhua: React.FC<{ u: number; w: number; chai?: number }> = ({ u, w, chai = 3 }) => {
  const k = ks(w);
  const s = P(u, 0.835, w);
  const f = F(u, w);
  const hw = 0.022;
  const L = (du: number) => {
    const a = P(u + du * 0.7, 0.85, w);
    const c = F(u + du, w);
    return <path key={du} d={`M ${a.x} ${a.y} L ${c.x} ${c.y}`} stroke="#86302C" strokeWidth={7 * k} strokeLinecap="round" />;
  };
  const m0 = P(u - hw * 0.85, 0.93, w);
  const m1 = P(u + hw * 0.85, 0.93, w);
  return (
    <g>
      <ellipse cx={f.x + 6} cy={f.y + 2} rx={34 * k} ry={6 * k} fill="#000" opacity={0.4} />
      {L(-hw)}
      {L(hw)}
      <path d={`M ${m0.x} ${m0.y} L ${m1.x} ${m1.y}`} stroke="#86302C" strokeWidth={4 * k} />
      <ellipse cx={s.x} cy={s.y + 6 * k} rx={22 * k} ry={5 * k} fill="#86302C" />
      <rect x={s.x - 22 * k} y={s.y} width={44 * k} height={6 * k} fill="#9E3A34" />
      <ellipse cx={s.x} cy={s.y} rx={22 * k} ry={5 * k} fill="#A8443C" />
      {Array.from({ length: chai }).map((_, i) => (
        <Chai key={i} x={s.x - 12 * k + i * 12 * k} y={s.y + 1} k={k * 0.5} />
      ))}
    </g>
  );
};

const VongDenPhong: React.FC<{ variant: BienTheTro; on: number; chiVong?: boolean }> = ({ variant, on, chiVong }) => {
  const n = PT_NEO.denVong;
  const c = ptVong(variant);
  const r = c.r;
  const k = ks(n.w);
  const hub = P(n.u, 0.8, n.w);
  const legs = [
    [-0.035, 0.03],
    [0.04, 0.02],
    [0.004, -0.04],
  ].map(([du, dw]) => F(n.u + du, n.w + dw));
  const lit = on > 0.02;
  const ring = (
    <g transform={`rotate(-6 ${c.x} ${c.y})`}>
      <ellipse cx={c.x - r * 0.07} cy={c.y} rx={r * 0.42} ry={r} fill="none" stroke={lit ? '#FFF5E4' : '#6A6872'} strokeWidth={r * 0.17} opacity={lit ? 0.55 + 0.45 * on : 1} />
      <ellipse cx={c.x} cy={c.y} rx={r * 0.42} ry={r} fill="none" stroke="#28262E" strokeWidth={r * 0.15} />
      <ellipse cx={c.x + r * 0.02} cy={c.y} rx={r * 0.42} ry={r} fill="none" stroke="#3A3842" strokeWidth={r * 0.05} />
    </g>
  );
  if (chiVong) return ring;
  const fl = F(n.u, n.w);
  const c1 = F(n.u, n.w + 0.02);
  const c2 = F(n.u, n.w + 0.06);
  const plug = F(0.5, 0.55);
  return (
    <g>
      <ellipse cx={fl.x + 6} cy={fl.y + 2} rx={48 * k} ry={9 * k} fill="#000" opacity={0.35} />
      {legs.map((l, i) => (
        <path key={i} d={`M ${hub.x} ${hub.y} L ${l.x} ${l.y}`} stroke="#18161C" strokeWidth={4 * k} strokeLinecap="round" />
      ))}
      <path d={`M ${hub.x} ${hub.y} L ${c.x} ${c.y + r * 0.95}`} stroke="#222026" strokeWidth={5 * k} />
      <rect x={hub.x - 4 * k} y={hub.y - 64 * k} width={8 * k} height={16 * k} rx={2} fill="#2E2C34" />
      {/* control box with a tiny light and the cable down to the floor */}
      <rect x={c.x - 9 * k} y={c.y + r * 1.25} width={18 * k} height={11 * k} rx={2} fill="#2A2830" />
      <circle cx={c.x + 4 * k} cy={c.y + r * 1.25 + 5 * k} r={1.6 * k} fill={lit ? '#7FE0A0' : '#E05A4A'} />
      <path d={`M ${c.x + 6 * k} ${c.y + r * 1.25 + 11 * k} Q ${c.x + 14 * k} ${hub.y} ${hub.x + 10 * k} ${c1.y} Q ${hub.x - 60 * k} ${c2.y} ${plug.x} ${plug.y}`} stroke="#141216" strokeWidth={2.2} fill="none" />
      {ring}
      {/* the clamp and the phone, its screen turned toward the seller */}
      <path d={`M ${c.x} ${c.y + r * 0.95} L ${c.x} ${c.y + r * 0.25}`} stroke="#222026" strokeWidth={4 * k} />
      <rect x={c.x - 5 * k} y={c.y - r * 0.32} width={10 * k} height={r * 0.62} rx={2 * k} fill="#121016" />
      <rect x={c.x - 5 * k} y={c.y - r * 0.32} width={2.5 * k} height={r * 0.62} fill="#9FC0FF" opacity={0.25 + 0.5 * on} />
      <rect x={c.x - 2 * k} y={c.y - r * 0.4} width={10 * k} height={6 * k} rx={1} fill="#2E2C34" />
      <rect x={c.x - 2 * k} y={c.y + r * 0.26} width={10 * k} height={6 * k} rx={1} fill="#2E2C34" />
    </g>
  );
};

// ---------- the loft (gác lửng) with its ladder, and the cartons under it ----------
const GacLung: React.FC<{ t: number }> = ({ t }) => {
  const k = ks(0.42);
  const rail: React.ReactNode[] = [];
  for (let i = 0; i <= 8; i++) {
    const u = 0.76 + i * 0.03;
    const a = P(u, 0.3, 0.42);
    const b = P(u, 0.21, 0.42);
    rail.push(<path key={`r${i}`} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke="#1A1820" strokeWidth={3 * k} />);
  }
  for (let i = 0; i <= 5; i++) {
    const w = i * 0.084;
    const a = P(0.76, 0.3, w);
    const b = P(0.76, 0.21, w);
    rail.push(<path key={`s${i}`} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke="#1A1820" strokeWidth={2.4} />);
  }
  const joists = Array.from({ length: 6 }).map((_, i) => {
    const w = 0.04 + i * 0.075;
    const a = P(0.76, 0.305, w);
    const b = P(1, 0.305, w);
    return <path key={`j${i}`} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke="#25222A" strokeWidth={5} />;
  });
  const a0 = P(0.84, 0.21, 0.42);
  const b0 = P(0.92, 0.21, 0.42);
  const sw = Math.sin(t / 34) * 2;
  const l0 = F(0.8, 0.56);
  const l1 = F(0.86, 0.56);
  const t0 = P(0.8, 0.3, 0.42);
  const t1 = P(0.86, 0.3, 0.42);
  const pa = P(0.76, 0.3, 0.42);
  const pb = F(0.76, 0.42);
  const box = P(0.93, 0.3, 0.38);
  const ra = P(0.76, 0.21, 0.42);
  const rb = P(1, 0.21, 0.42);
  const rc = P(0.76, 0.21, 0);
  return (
    <g>
      {/* the dark under the loft */}
      <polygon points={Q([[0.76, 0.3, 0], [1, 0.3, 0], [1, 1, 0], [0.76, 1, 0]])} fill="#000" opacity={0.28} />
      <polygon points={Q([[1, 0.3, 0], [1, 0.3, 0.42], [1, 1, 0.42], [1, 1, 0]])} fill="#000" opacity={0.25} />
      {/* things up on the loft, peeking over the edge */}
      <rect x={box.x - 40} y={box.y - 70} width={70} height={52} fill="#7A5E44" />
      <rect x={box.x - 120} y={box.y - 40} width={90} height={26} rx={12} fill="#6A6A86" />
      <Box r={R} u={[0.76, 1]} v={[0.285, 0.305]} w={[0, 0.42]} front="#3E3842" side="#2C2830" />
      {joists}
      {rail}
      <path d={`M ${rc.x} ${rc.y} L ${ra.x} ${ra.y} L ${rb.x} ${rb.y}`} stroke="#1A1820" strokeWidth={4.5} fill="none" />
      {/* a blanket hanging over the edge of the loft, swaying a hair */}
      <path d={`M ${a0.x} ${a0.y + 4} L ${b0.x} ${b0.y + 4} L ${b0.x + sw} ${b0.y + 70} Q ${(a0.x + b0.x) / 2} ${a0.y + 82} ${a0.x + sw} ${a0.y + 66} Z`} fill="#5A6E8A" />
      {/* the post */}
      <ellipse cx={pb.x + 4} cy={pb.y + 2} rx={16} ry={4} fill="#000" opacity={0.4} />
      <rect x={pa.x - 6} y={pa.y} width={12} height={pb.y - pa.y} fill="#2E2C34" />
      <rect x={pa.x + 3} y={pa.y} width={3} height={pb.y - pa.y} fill="#9FB4D0" opacity={0.18} />
      {/* the ladder */}
      <ellipse cx={(l0.x + l1.x) / 2 + 6} cy={l0.y + 3} rx={(l1.x - l0.x) * 0.75} ry={8} fill="#000" opacity={0.35} />
      {Array.from({ length: 7 }).map((_, i) => {
        const s = (i + 1) / 8;
        return <path key={i} d={`M ${lerp(l0.x, t0.x, s)} ${lerp(l0.y, t0.y, s)} L ${lerp(l1.x, t1.x, s)} ${lerp(l1.y, t1.y, s)}`} stroke="#5A5A62" strokeWidth={5} />;
      })}
      <path d={`M ${l0.x} ${l0.y} L ${t0.x} ${t0.y - 30} M ${l1.x} ${l1.y} L ${t1.x} ${t1.y - 30}`} stroke="#6A6A72" strokeWidth={7} strokeLinecap="round" />
      <path d={`M ${l0.x} ${l0.y} L ${t0.x} ${t0.y - 30}`} stroke="#C8D0DC" strokeWidth={1.5} opacity={0.3} />
    </g>
  );
};

const ThungCarton: React.FC<{ b: Khoi; tone?: number }> = ({ b, tone = 0 }) => {
  const front = ['#7E6046', '#86684C', '#745840'][tone % 3];
  const um = (b.u[0] + b.u[1]) / 2;
  const t0 = P(um, b.v[0], b.w[0]);
  const t1 = P(um, b.v[0], b.w[1]);
  const t2 = P(um, b.v[0] + 0.04, b.w[1]);
  return (
    <g>
      {b.v[1] >= 1 ? <FloorShadow r={R} u={b.u} w={b.w} o={0.4} /> : null}
      <Box r={R} u={b.u} v={b.v} w={b.w} front={front} top="#9A7A58" side="#5E4632" />
      <path d={`M ${t0.x} ${t0.y} L ${t1.x} ${t1.y} L ${t2.x} ${t2.y}`} stroke="#B89A6A" strokeWidth={6} fill="none" opacity={0.8} />
    </g>
  );
};

// ---------- clothes on the line ----------
const DoPhoi: React.FC<{ kind: number; c: string; c2?: string; kep?: string }> = ({ kind, c, c2 = '#000', kep = '#C8B070' }) => {
  if (kind === 0)
    // a T-shirt on a hanger
    return (
      <g>
        <path d="M 0 -10 q 0 -8 6 -8" stroke="#2A2A30" strokeWidth={2.5} fill="none" />
        <path d="M -40 8 L 0 -6 L 40 8" stroke="#2A2A30" strokeWidth={3} fill="none" />
        <path d="M -44 6 L -18 0 Q 0 10 18 0 L 44 6 L 60 34 L 44 44 L 38 30 L 38 118 L -38 118 L -38 30 L -44 44 L -60 34 Z" fill={c} />
        <path d="M 14 4 L 38 30 L 38 118 L 18 118 Z" fill="#000" opacity={0.18} />
      </g>
    );
  if (kind === 1)
    // shorts pegged by the waist
    return (
      <g>
        <path d="M -34 0 L 34 0 L 40 78 L 6 82 L 0 30 L -6 82 L -40 78 Z" fill={c} />
        <rect x={-34} y={0} width={68} height={8} fill={c2} opacity={0.4} />
        <rect x={-22} y={-8} width={6} height={14} fill={kep} />
        <rect x={16} y={-8} width={6} height={14} fill={kep} />
      </g>
    );
  if (kind === 2)
    // a towel folded over the line
    return (
      <g>
        <path d="M -28 -2 L 28 -2 L 30 96 L -26 100 Z" fill={c} />
        {[20, 30, 82].map((y) => (
          <rect key={y} x={-27} y={y} width={56} height={5} fill={c2} opacity={0.6} />
        ))}
        <path d="M -28 -2 L 28 -2 L 28 14 L -28 14 Z" fill="#000" opacity={0.15} />
      </g>
    );
  // a pair of socks
  return (
    <g>
      {[-12, 10].map((dx, i) => (
        <g key={i}>
          <path d={`M ${dx - 6} 0 L ${dx + 6} 0 L ${dx + 6} 40 Q ${dx + 6} 50 ${dx + 16} 50 L ${dx + 16} 58 L ${dx - 2} 58 Q ${dx - 6} 56 ${dx - 6} 46 Z`} fill={i ? c : c2} />
          <rect x={dx - 2} y={-7} width={4} height={10} fill={kep} />
        </g>
      ))}
    </g>
  );
};

const DayPhoi: React.FC<{ t: number }> = ({ t }) => {
  const w = 0.2;
  const v = 0.1;
  const k = ks(w) * 0.92;
  const at = (u: number) => {
    const p = P(u, v, w);
    return { x: p.x, y: p.y + 4 * u * (1 - u) * 26 };
  };
  const line = Array.from({ length: 21 })
    .map((_, i) => `${i ? 'L' : 'M'} ${at(i / 20).x} ${at(i / 20).y}`)
    .join(' ');
  const items: { u: number; kind: number; c: string; c2?: string }[] = [
    { u: 0.08, kind: 2, c: '#B8A878', c2: '#6A8A9A' },
    { u: 0.16, kind: 0, c: '#9A4A48' },
    { u: 0.25, kind: 1, c: '#3E5A7A', c2: '#2A3A50' },
    { u: 0.32, kind: 3, c: '#7A7A84', c2: '#5A5A64' },
    { u: 0.39, kind: 0, c: '#5E7A5A' },
  ];
  const a = P(0, v, w);
  const b = P(1, v, w);
  return (
    <g>
      <path d={line} stroke="#121016" strokeWidth={2} fill="none" />
      <circle cx={a.x} cy={a.y} r={4} fill="#3A3640" />
      <circle cx={b.x} cy={b.y} r={4} fill="#3A3640" />
      {items.map((it, i) => {
        const p = at(it.u);
        const sw = Math.sin(t / 26 + i * 1.3) * 2.4;
        return (
          <g key={i} transform={`translate(${p.x} ${p.y}) rotate(${sw}) scale(${k})`}>
            <DoPhoi kind={it.kind} c={it.c} c2={it.c2} />
          </g>
        );
      })}
    </g>
  );
};

// ---------- the mat, the mattress, the low table ----------
const CHIEU = { u: [0.08, 0.49] as [number, number], w: [0.25, 0.74] as [number, number] };
const ChieuSan: React.FC<{ variant: BienTheTro }> = ({ variant }) => {
  const [u0, u1] = CHIEU.u;
  const [w0, w1] = CHIEU.w;
  const moi = variant === 'moi';
  const base = moi ? '#8A6A5A' : '#A58A5C';
  const bands: [number, number, string][] = moi
    ? [
        [0.04, 0.07, '#C8B8A0'],
        [0.1, 0.12, '#6A4A40'],
        [0.88, 0.9, '#6A4A40'],
        [0.93, 0.96, '#C8B8A0'],
      ]
    : [
        [0.03, 0.06, '#9A3A36'],
        [0.07, 0.085, '#D8C8A0'],
        [0.095, 0.12, '#3A6E54'],
        [0.88, 0.905, '#3A6E54'],
        [0.915, 0.93, '#D8C8A0'],
        [0.94, 0.97, '#9A3A36'],
      ];
  const W = (s: number) => lerp(w0, w1, s);
  const U = (s: number) => lerp(u0, u1, s);
  const motifs: React.ReactNode[] = [];
  if (!moi) {
    for (let i = 0; i < 5; i++) {
      for (let j = 0; j < 6; j++) {
        const cu = U(0.16 + i * 0.17);
        const cw = W(0.2 + j * 0.12);
        const du = 0.022;
        const dw = 0.026;
        const red = (i + j) % 2 === 0;
        motifs.push(<polygon key={`m${i}-${j}`} points={Q([[cu, 1, cw - dw], [cu + du, 1, cw], [cu, 1, cw + dw], [cu - du, 1, cw]])} fill={red ? '#9A3A36' : '#3A6E54'} opacity={0.9} />);
        motifs.push(<polygon key={`n${i}-${j}`} points={Q([[cu, 1, cw - dw * 0.45], [cu + du * 0.45, 1, cw], [cu, 1, cw + dw * 0.45], [cu - du * 0.45, 1, cw]])} fill="#D8C8A0" opacity={0.85} />);
      }
    }
  }
  return (
    <g>
      <polygon points={Q([[u0 + 0.004, 1, w0 + 0.01], [u1 + 0.01, 1, w0 + 0.01], [u1 + 0.012, 1, w1 + 0.012], [u0 + 0.004, 1, w1 + 0.012]])} fill="#000" opacity={0.3} />
      <polygon points={Q([[u0, 1, w0], [u1, 1, w0], [u1, 1, w1], [u0, 1, w1]])} fill={base} />
      {/* the weave: fine lines across */}
      {Array.from({ length: 70 }).map((_, i) => {
        const w = W(i / 70);
        const a = P(u0, 1, w);
        const b = P(u1, 1, w);
        return <path key={`wv${i}`} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke="#5A4630" strokeWidth={0.9} opacity={0.35} />;
      })}
      {bands.map(([s0, s1, c], i) => (
        <polygon key={`b${i}`} points={Q([[u0, 1, W(s0)], [u1, 1, W(s0)], [u1, 1, W(s1)], [u0, 1, W(s1)]])} fill={c} opacity={0.9} />
      ))}
      {bands.map(([s0, s1, c], i) => (
        <polygon key={`c${i}`} points={Q([[U(s0), 1, w0], [U(s1), 1, w0], [U(s1), 1, w1], [U(s0), 1, w1]])} fill={c} opacity={0.75} />
      ))}
      {motifs}
      {/* the bound edge */}
      <polygon points={Q([[u0, 1, w0], [u1, 1, w0], [u1, 1, w1], [u0, 1, w1]])} fill="none" stroke={moi ? '#5A3E34' : '#6A2E2A'} strokeWidth={3} />
    </g>
  );
};

const Nem: React.FC<{ variant: BienTheTro }> = ({ variant }) => {
  const moi = variant === 'moi';
  const v0 = moi ? 0.86 : 0.958;
  const pil = (u: number, i: number) => {
    const p = P(u, v0, 0.07);
    const kk = ks(0.07);
    return (
      <g key={i}>
        <ellipse cx={p.x + 4} cy={p.y + 2} rx={44 * kk} ry={8 * kk} fill="#000" opacity={0.3} />
        <path d={`M ${p.x - 44 * kk} ${p.y} Q ${p.x - 48 * kk} ${p.y - 26 * kk} ${p.x - 30 * kk} ${p.y - 26 * kk} L ${p.x + 30 * kk} ${p.y - 28 * kk} Q ${p.x + 48 * kk} ${p.y - 24 * kk} ${p.x + 44 * kk} ${p.y} Z`} fill={moi ? '#B8AC9C' : i ? '#A8A0B8' : '#B4A898'} />
        {!moi ? [-20, 0, 20].map((d) => <circle key={d} cx={p.x + d * kk} cy={p.y - 13 * kk} r={3 * kk} fill="#8A6A8A" opacity={0.6} />) : null}
      </g>
    );
  };
  return (
    <g>
      <FloorShadow r={R} u={[0.15, 0.42]} w={[0, 0.27]} o={0.4} />
      {moi ? (
        <g>
          <Box r={R} u={[0.14, 0.43]} v={[0.9, 1]} w={[0, 0.3]} front="#5A3E30" top="#6A4A3A" side="#4A3226" />
          <Box r={R} u={[0.15, 0.42]} v={[0.86, 0.9]} w={[0, 0.29]} front="#8A8A94" top="#9A9AA6" side="#6E6E78" />
          <Box r={R} u={[0.14, 0.43]} v={[0.76, 0.9]} w={[0, 0.02]} front="#4E3428" side="#3E2A20" />
        </g>
      ) : (
        <Box r={R} u={[0.15, 0.42]} v={[v0, 1]} w={[0, 0.27]} front="#6E7896" top="#7E88A4" side="#5A6280" />
      )}
      {!moi
        ? Array.from({ length: 10 }).map((_, i) => {
            const a = P(0.15, v0, 0.02 + i * 0.025);
            const b = P(0.42, v0, 0.02 + i * 0.025);
            return <path key={i} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke="#5E6886" strokeWidth={1.2} opacity={0.6} />;
          })
        : null}
      {pil(0.22, 0)}
      {pil(0.34, 1)}
      {/* the folded blanket at the foot */}
      <Box r={R} u={[0.31, 0.41]} v={[v0 - 0.045, v0]} w={[0.17, 0.25]} front={moi ? '#8A6A58' : '#9A5A6A'} top={moi ? '#9A7A66' : '#AA6A7A'} side={moi ? '#6A4E40' : '#7A4454'} />
      <Box r={R} u={[0.315, 0.405]} v={[v0 - 0.075, v0 - 0.045]} w={[0.175, 0.245]} front={moi ? '#7A8A7A' : '#B8946A'} top={moi ? '#8A9A8A' : '#C8A47A'} side={moi ? '#5E6E5E' : '#94704E'} />
    </g>
  );
};

const BanThap: React.FC<{ variant: BienTheTro; dark: number }> = ({ variant, dark }) => {
  const b = PT_NEO.ban[variant];
  const moi = variant === 'moi';
  const top = b.v;
  const thick = 0.016;
  const legs = [
    [b.u[0] + 0.01, b.w[0] + 0.012],
    [b.u[1] - 0.01, b.w[0] + 0.012],
    [b.u[0] + 0.01, b.w[1] - 0.012],
    [b.u[1] - 0.01, b.w[1] - 0.012],
  ];
  const k = ks((b.w[0] + b.w[1]) / 2);
  const lap = ptBan(0.3, 0.35, variant);
  const phone = ptBan(0.62, 0.7, variant);
  const kettle = ptBan(0.82, 0.25, variant);
  const cup = ptBan(0.75, 0.82, variant);
  const ring = ptBan(0.55, 0.45, variant);
  const edge = ptBan(1, 0.7, variant);
  const plug = F(0.47, 0.5);
  return (
    <g>
      <FloorShadow r={R} u={b.u} w={b.w} o={0.45} />
      {legs.map(([u, w], i) => {
        const a = P(u, top + thick, w);
        const c = F(u, w);
        return <path key={i} d={`M ${a.x} ${a.y} L ${c.x} ${c.y}`} stroke={moi ? '#3E2A22' : '#2A262C'} strokeWidth={5 * k} strokeLinecap="round" />;
      })}
      <Box r={R} u={b.u} v={[top, top + thick]} w={b.w} front={moi ? '#6A4A38' : '#7A5C46'} top={moi ? '#7E5A44' : '#8E6C52'} side={moi ? '#553A2C' : '#634A38'} rim />
      {/* a water ring on the laminate */}
      {!moi ? <ellipse cx={ring.x} cy={ring.y} rx={11 * k} ry={3 * k} fill="none" stroke="#A88A6A" strokeWidth={1.2} opacity={0.6} /> : null}
      {/* laptop, its screen turned toward the mat, the lid back toward us */}
      {!moi ? (
        <g>
          <polygon points={pts([{ x: lap.x - 30 * k, y: lap.y }, { x: lap.x + 26 * k, y: lap.y - 2 * k }, { x: lap.x + 34 * k, y: lap.y + 8 * k }, { x: lap.x - 24 * k, y: lap.y + 10 * k }])} fill="#4A4A54" />
          <polygon points={pts([{ x: lap.x - 30 * k, y: lap.y }, { x: lap.x - 20 * k, y: lap.y - 38 * k }, { x: lap.x + 30 * k, y: lap.y - 40 * k }, { x: lap.x + 26 * k, y: lap.y - 2 * k }])} fill="#3A3A44" />
          <circle cx={lap.x + 4 * k} cy={lap.y - 20 * k} r={4 * k} fill="#5A5A66" />
          <path d={`M ${lap.x - 30 * k} ${lap.y} L ${lap.x - 20 * k} ${lap.y - 38 * k}`} stroke="#9FC0FF" strokeWidth={2} opacity={0.3 * (1 - dark)} />
        </g>
      ) : null}
      {/* the phone charging, face down, its cable to the power strip */}
      <polygon points={pts([{ x: phone.x - 12 * k, y: phone.y - 2 * k }, { x: phone.x + 10 * k, y: phone.y - 3 * k }, { x: phone.x + 14 * k, y: phone.y + 4 * k }, { x: phone.x - 8 * k, y: phone.y + 5 * k }])} fill="#1A1820" />
      <path d={`M ${phone.x + 13 * k} ${phone.y + 2 * k} Q ${phone.x + 34 * k} ${phone.y + 6 * k} ${edge.x + 4} ${edge.y + 4} Q ${plug.x + 10} ${plug.y - 40} ${plug.x - 10} ${plug.y - 4}`} stroke="#D8D4CC" strokeWidth={1.6} fill="none" opacity={0.75} />
      {moi ? null : <AmSieuToc x={kettle.x} y={kettle.y} k={k * 0.62} />}
      <LyTra x={cup.x} y={cup.y} k={k * 0.62} />
    </g>
  );
};

/** The power strip on the floor (ổ điện đa năng): sockets, a red switch that glows, cables. */
const OCam: React.FC<{ u: number; w: number }> = ({ u, w }) => {
  const k = ks(w);
  const a = P(u - 0.03, 1, w);
  const b = P(u + 0.03, 1, w + 0.015);
  const e = P(0.41, 0.97, 0);
  return (
    <g>
      <polygon points={pts([{ x: a.x, y: a.y - 4 * k }, { x: b.x, y: b.y - 4 * k }, { x: b.x + 2, y: b.y + 4 * k }, { x: a.x - 2, y: a.y + 4 * k }])} fill="#000" opacity={0.35} />
      <polygon points={pts([{ x: a.x, y: a.y - 7 * k }, { x: b.x, y: b.y - 7 * k }, { x: b.x, y: b.y - 1 * k }, { x: a.x, y: a.y - 1 * k }])} fill="#C8C2B8" opacity={0.85} />
      {[0.2, 0.4, 0.6].map((s) => (
        <rect key={s} x={lerp(a.x, b.x, s) - 3 * k} y={lerp(a.y, b.y, s) - 6 * k} width={6 * k} height={3 * k} rx={1} fill="#3A3640" />
      ))}
      <rect x={lerp(a.x, b.x, 0.85) - 3 * k} y={lerp(a.y, b.y, 0.85) - 6.5 * k} width={6 * k} height={4 * k} rx={1} fill="#C83A30" />
      <path d={`M ${a.x} ${a.y - 4 * k} Q ${a.x - 40 * k} ${a.y + 10 * k} ${e.x} ${e.y}`} stroke="#1A1820" strokeWidth={2} fill="none" />
    </g>
  );
};
const ledOCam = () => {
  const a = P(0.47, 1, 0.55);
  const b = P(0.53, 1, 0.565);
  return { x: lerp(a.x, b.x, 0.85), y: lerp(a.y, b.y, 0.85) - 4.5 * ks(0.55) };
};

const Dep: React.FC<{ u: number; w: number; c?: string }> = ({ u, w, c = '#3A6A8A' }) => {
  const k = ks(w);
  const one = (du: number, dw: number, rot: number) => {
    const p = P(u + du, 1, w + dw);
    return (
      <g key={`${du}`} transform={`rotate(${rot} ${p.x} ${p.y})`}>
        <ellipse cx={p.x + 3} cy={p.y + 2} rx={22 * k} ry={6 * k} fill="#000" opacity={0.35} />
        <ellipse cx={p.x} cy={p.y} rx={22 * k} ry={6 * k} fill="#2A2830" />
        <path d={`M ${p.x - 6 * k} ${p.y - 3 * k} Q ${p.x + 4 * k} ${p.y - 12 * k} ${p.x + 12 * k} ${p.y - 2 * k}`} stroke={c} strokeWidth={6 * k} fill="none" />
      </g>
    );
  };
  return <g>{[one(0, 0, -6), one(0.035, 0.012, 9)]}</g>;
};

/** Plastic bag of shopping (túi nilon), slumped on the floor. */
const TuiNilon: React.FC<{ u: number; w: number }> = ({ u, w }) => {
  const k = ks(w);
  const p = F(u, w);
  return (
    <g>
      <ellipse cx={p.x + 4} cy={p.y + 2} rx={30 * k} ry={6 * k} fill="#000" opacity={0.35} />
      <path d={`M ${p.x - 26 * k} ${p.y} Q ${p.x - 32 * k} ${p.y - 30 * k} ${p.x - 14 * k} ${p.y - 38 * k} L ${p.x - 18 * k} ${p.y - 52 * k} L ${p.x - 8 * k} ${p.y - 52 * k} L ${p.x - 4 * k} ${p.y - 40 * k} L ${p.x + 6 * k} ${p.y - 40 * k} L ${p.x + 12 * k} ${p.y - 54 * k} L ${p.x + 20 * k} ${p.y - 52 * k} L ${p.x + 16 * k} ${p.y - 36 * k} Q ${p.x + 32 * k} ${p.y - 26 * k} ${p.x + 26 * k} ${p.y} Z`} fill="#B8B8B0" opacity={0.75} />
      <path d={`M ${p.x - 10 * k} ${p.y - 30 * k} Q ${p.x} ${p.y - 16 * k} ${p.x + 12 * k} ${p.y - 28 * k}`} stroke="#8A8A84" strokeWidth={2} fill="none" />
      <rect x={p.x - 6 * k} y={p.y - 26 * k} width={14 * k} height={14 * k} fill="#C86A3A" opacity={0.5} />
    </g>
  );
};

const ThungRac: React.FC<{ u: number; w: number }> = ({ u, w }) => {
  const k = ks(w);
  const p = F(u, w);
  return (
    <g>
      <ellipse cx={p.x + 4} cy={p.y + 2} rx={24 * k} ry={6 * k} fill="#000" opacity={0.4} />
      <path d={`M ${p.x - 18 * k} ${p.y} L ${p.x - 21 * k} ${p.y - 44 * k} L ${p.x + 21 * k} ${p.y - 44 * k} L ${p.x + 18 * k} ${p.y} Z`} fill="#3E6A5A" />
      <ellipse cx={p.x} cy={p.y - 44 * k} rx={21 * k} ry={5 * k} fill="#2E5A4A" />
      <path d={`M ${p.x - 12 * k} ${p.y - 46 * k} Q ${p.x - 4 * k} ${p.y - 58 * k} ${p.x + 8 * k} ${p.y - 48 * k}`} fill="#C8C8C0" opacity={0.6} />
    </g>
  );
};

/** Shoe rack against the right wall, past the ladder: three shelves on four posts, shoes on them. */
const GiaGiay: React.FC = () => {
  const u: [number, number] = [0.915, 0.995];
  const w: [number, number] = [0.5, 0.6];
  const k = ks(0.55);
  const shelves = [0.86, 0.93, 0.985];
  const shoes: React.ReactNode[] = [];
  shelves.slice(0, 2).forEach((v, r) => {
    for (let i = 0; i < 2; i++) {
      const p = P(lerp(u[0], u[1], 0.5), v, lerp(w[0] + 0.02, w[1] - 0.02, (i + 0.5) / 2));
      shoes.push(
        <g key={`${r}${i}`}>
          {[-7, 7].map((dx) => (
            <g key={dx} transform={`translate(${p.x + dx * k} ${p.y}) scale(${k})`}>
              <path d="M -6 0 L -6 -10 Q -6 -14 -2 -15 L 2 -15 L 3 -9 Q 6 -6 6 -2 L 6 0 Z" fill={['#5A5A66', '#8A6A4A', '#9A948A', '#3A4A6A'][(i + r * 2) % 4]} stroke="#1E1C22" strokeWidth={1} />
              <rect x={-6} y={-2} width={12} height={2.5} fill="#B8B4AC" opacity={0.7} />
            </g>
          ))}
        </g>,
      );
    }
  });
  const post = (uu: number, ww: number, key: string) => {
    const a = P(uu, shelves[0] - 0.01, ww);
    const b = F(uu, ww);
    return <path key={key} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke="#2A2830" strokeWidth={4 * k} />;
  };
  return (
    <g>
      <FloorShadow r={R} u={u} w={w} o={0.45} />
      {post(u[1], w[0], 'p1')}
      {post(u[0], w[0], 'p2')}
      {/* lowest shelf first: each shelf above hides the back of the one below */}
      {[2, 1, 0].map((i) => [shelves[i], i] as const).map(([v, i]) => (
        <g key={v}>
          <Box r={R} u={u} v={[v, v + 0.01]} w={w} front="#4E4E56" top="#5E5E66" side="#3E3E46" />
          {i < 2 ? shoes.slice(i * 2, i * 2 + 2) : null}
        </g>
      ))}
      {post(u[0], w[1], 'p3')}
      {post(u[1], w[1], 'p4')}
    </g>
  );
};

/** A small crate of honey bottles by the cartons (the business). */
const KetChai: React.FC<{ u: number; w: number }> = ({ u, w }) => {
  const k = ks(w);
  const out: React.ReactNode[] = [];
  for (let r = 0; r < 2; r++)
    for (let i = 0; i < 4; i++) {
      const p = P(u - 0.025 + i * 0.017, 0.94, w - 0.02 + r * 0.03);
      out.push(<Chai key={`${r}${i}`} x={p.x} y={p.y} k={k * 0.5} />);
    }
  return (
    <g>
      <FloorShadow r={R} u={[u - 0.035, u + 0.035]} w={[w - 0.03, w + 0.03]} o={0.4} />
      {out}
      <Box r={R} u={[u - 0.035, u + 0.035]} v={[0.935, 1]} w={[w - 0.03, w + 0.03]} front="#2E5A7A" top="#3A6A8A" side="#244A66" />
    </g>
  );
};

// ---------- walls: plastic drawer cabinet, poster, calendar, notes, mirror, hooks ----------
const TuNhua: React.FC<{ led: number; variant: BienTheTro }> = ({ led, variant }) => {
  const { u, v, w } = PT_NEO.tu;
  const moi = variant === 'moi';
  const n = 5;
  const dv = (v[1] - v[0]) / n;
  const front = moi ? '#6A4C3C' : '#5E7C8E';
  const drawer = moi ? '#7A5A48' : '#6E8C9C';
  const items: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    const v0 = v[0] + i * dv + 0.008;
    const v1 = v[0] + (i + 1) * dv - 0.006;
    const out = i === 1 ? 0.022 : 0;
    if (out > 0) {
      items.push(<Box key={`o${i}`} r={R} u={[u[0] + 0.006, u[1] - 0.006]} v={[v0, v1]} w={[w[1], w[1] + out]} front={drawer} top={moi ? '#8A6A56' : '#86A2B0'} side={moi ? '#5E4234' : '#4E6878'} />);
      // a paper edge sticking up from the open drawer
      const pe = P(u[0] + 0.04, v0, w[1] + out * 0.5);
      items.push(<rect key={`pp${i}`} x={pe.x} y={pe.y - 6} width={26} height={6} fill="#D8CCB0" opacity={0.8} />);
    }
    items.push(<polygon key={`d${i}`} points={Q([[u[0] + 0.006, v0, w[1] + out], [u[1] - 0.006, v0, w[1] + out], [u[1] - 0.006, v1, w[1] + out], [u[0] + 0.006, v1, w[1] + out]])} fill={drawer} />);
    const hc = P((u[0] + u[1]) / 2, v0 + dv * 0.25, w[1] + out);
    items.push(<rect key={`h${i}`} x={hc.x - 14} y={hc.y - 3} width={28} height={7} rx={3.5} fill={moi ? '#C8A86A' : '#3A4E5C'} />);
  }
  const s = P(u[0] + 0.03, v[0] + dv * 3.5, w[1]);
  const pot = ptNocTu(0.25);
  const ket = ptNocTu(0.8);
  const kk = ks(0.055);
  const bot = ptNocTu(0.55);
  const hop = P(0.105, 0.6, 0.02);
  return (
    <g>
      <FloorShadow r={R} u={u} w={w} o={0.45} />
      <Box r={R} u={u} v={v} w={w} front={front} top={moi ? '#7A5A48' : '#6E8C9C'} side={moi ? '#553C30' : '#4A6474'} />
      {items}
      {!moi ? <circle cx={s.x} cy={s.y} r={6} fill="#D8A84A" opacity={0.8} /> : null}
      {/* on top: a box of noodles, the rice cooker, a water bottle, the kettle */}
      <rect x={hop.x - 22} y={hop.y - 30} width={44} height={30} fill="#8E5A3A" />
      <rect x={hop.x - 22} y={hop.y - 30} width={44} height={8} fill="#B8783A" />
      <NoiCom x={pot.x} y={pot.y} k={kk * 0.95} led={led} />
      <g>
        <rect x={bot.x - 7 * kk} y={bot.y - 48 * kk} width={14 * kk} height={48 * kk} rx={4 * kk} fill="#6E9AB8" opacity={0.65} />
        <rect x={bot.x - 4 * kk} y={bot.y - 56 * kk} width={8 * kk} height={9 * kk} fill="#2E5A8A" />
        <rect x={bot.x - 7 * kk} y={bot.y - 32 * kk} width={14 * kk} height={10 * kk} fill="#C8D8E8" opacity={0.6} />
      </g>
      {moi ? null : <AmSieuToc x={ket.x} y={ket.y} k={kk * 0.95} />}
    </g>
  );
};

const GiayNote: React.FC<{ x: number; y: number; s?: number; rot?: number; c?: string; seed?: number }> = ({ x, y, s = 1, rot = 0, c = '#B8A860', seed = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-17} y={-17} width={34} height={34} fill={c} />
    <rect x={-5} y={-20} width={10} height={6} fill="#C8C0B0" opacity={0.6} />
    {[0, 1, 2, 3].map((i) => (
      <path key={i} d={`M -12 ${-8 + i * 7} q 4 ${-2 + rnd(seed, i) * 3} 8 0 t 8 0 t ${4 + rnd(seed + 1, i) * 6} 0`} stroke="#3A3440" strokeWidth={1.4} fill="none" opacity={0.75} />
    ))}
  </g>
);

const TuongSau: React.FC<{ variant: BienTheTro; t: number }> = ({ variant, t }) => {
  const moi = variant === 'moi';
  const B = R.back;
  const out: React.ReactNode[] = [];
  // tiled skirting (ốp chân tường), the old room only
  if (!moi) {
    const y0 = P(0, 0.9, 0).y;
    const y1 = B.y1 - 14;
    out.push(<rect key="sk" x={B.x0} y={y0} width={B.x1 - B.x0} height={y1 - y0} fill="#56605C" />);
    for (let x = B.x0 + 32; x < B.x1; x += 32) out.push(<path key={`sk${x}`} d={`M ${x} ${y0} L ${x} ${y1}`} stroke="#3E4844" strokeWidth={1.5} />);
    out.push(<path key="skt" d={`M ${B.x0} ${y0} L ${B.x1} ${y0}`} stroke="#8A9A94" strokeWidth={2} opacity={0.5} />);
    out.push(<polygon key="skl" points={Q([[0, 0.9, 0], [0, 0.9, 1], [0, 0.965, 1], [0, 0.965, 0]])} fill="#4A5450" />);
    out.push(<polygon key="skr" points={Q([[1, 0.9, 0], [1, 0.9, 1], [1, 0.965, 1], [1, 0.965, 0]])} fill="#4A5450" />);
    // stains and patches of old paint
    [
      [0.6, 0.62, 60],
      [0.1, 0.5, 46],
      [0.72, 0.2, 40],
    ].forEach(([u, v, r], i) => {
      const p = P(u, v, 0);
      out.push(<ellipse key={`st${i}`} cx={p.x} cy={p.y} rx={r} ry={r * 0.6} fill="#2E3632" opacity={0.18} />);
    });
  }
  // the old room only: a lotus poster above the cabinet, a calendar and notes by the window (the new room's big window takes that wall)
  if (!moi) {
    const a = P(0.02, 0.12, 0);
    const b = P(0.125, 0.4, 0);
    const w = b.x - a.x;
    const h = b.y - a.y;
    out.push(
      <g key="poster" transform={`rotate(${moi ? 0 : -1.5} ${a.x + w / 2} ${a.y})`}>
        <rect x={a.x} y={a.y} width={w} height={h} fill={moi ? '#1E1824' : '#B8A888'} />
        <rect x={a.x + 6} y={a.y + 6} width={w - 12} height={h - 12} fill={moi ? '#B87A50' : '#5A7A7A'} />
        <ellipse cx={a.x + w * 0.5} cy={a.y + h * 0.78} rx={w * 0.38} ry={h * 0.07} fill={moi ? '#7A4A3A' : '#3E6A5A'} />
        <path d={`M ${a.x + w * 0.5} ${a.y + h * 0.75} L ${a.x + w * 0.5} ${a.y + h * 0.5}`} stroke={moi ? '#5A3A2A' : '#3E6A5A'} strokeWidth={2.5} />
        {[-1, 0, 1].map((s) => (
          <path key={s} d={`M ${a.x + w * 0.5} ${a.y + h * 0.5} q ${s * w * 0.16} ${-h * 0.12} ${s * w * 0.04} ${-h * 0.24} q ${-s * w * 0.12} ${h * 0.12} ${-s * w * 0.04} ${h * 0.24} Z`} fill={moi ? '#E0B890' : '#C87A8A'} />
        ))}
        {!moi ? <rect x={a.x + w * 0.3} y={a.y - 4} width={w * 0.4} height={8} fill="#C8C0A8" opacity={0.7} /> : null}
      </g>,
    );
  }
  if (!moi) {
    const c = P(0.375, moi ? 0.12 : 0.22, 0);
    const d = P(0.415, moi ? 0.3 : 0.4, 0);
    out.push(
      <g key="lich">
        <path d={`M ${(c.x + d.x) / 2} ${c.y - 12} L ${c.x + 4} ${c.y} M ${(c.x + d.x) / 2} ${c.y - 12} L ${d.x - 4} ${c.y}`} stroke="#1A1820" strokeWidth={1.2} />
        <circle cx={(c.x + d.x) / 2} cy={c.y - 12} r={2} fill="#1A1820" />
        <rect x={c.x} y={c.y} width={d.x - c.x} height={d.y - c.y} fill="#B8B0A0" />
        <rect x={c.x} y={c.y} width={d.x - c.x} height={(d.y - c.y) * 0.2} fill="#A8403A" />
        <rect x={c.x + 8} y={c.y + (d.y - c.y) * 0.3} width={d.x - c.x - 16} height={(d.y - c.y) * 0.4} fill="#3A3440" opacity={0.75} />
        <rect x={c.x + 6} y={c.y + (d.y - c.y) * 0.8} width={d.x - c.x - 12} height={3} fill="#3A3440" opacity={0.4} />
      </g>,
    );
    const n1 = P(0.385, 0.5, 0);
    const n2 = P(0.405, 0.58, 0);
    out.push(<GiayNote key="n1" x={n1.x} y={n1.y} rot={-6} seed={3} />);
    out.push(<GiayNote key="n2" x={n2.x} y={n2.y} rot={5} c="#A8B888" seed={7} s={0.9} />);
  }
  // a wall clock (moi); a switch plate (both)
  if (moi) {
    const p = P(0.73, 0.2, 0);
    out.push(
      <g key="clk">
        <circle cx={p.x} cy={p.y} r={22} fill="#C8BCA4" />
        <circle cx={p.x} cy={p.y} r={22} fill="none" stroke="#1E1824" strokeWidth={4} />
        <path d={`M ${p.x} ${p.y} L ${p.x} ${p.y - 14} M ${p.x} ${p.y} L ${p.x + 10} ${p.y + 4}`} stroke="#1E1824" strokeWidth={3} strokeLinecap="round" transform={`rotate(${t * 0.2} ${p.x} ${p.y})`} />
      </g>,
    );
  }
  {
    const s = P(0.41, 0.68, 0);
    out.push(
      <g key="sw">
        <rect x={s.x - 9} y={s.y - 13} width={18} height={26} rx={2} fill="#A8A49C" opacity={0.8} />
        <rect x={s.x - 4} y={s.y - 8} width={8} height={7} fill="#7A766E" />
        <rect x={s.x - 4} y={s.y + 2} width={8} height={7} fill="#7A766E" />
      </g>,
    );
  }
  // the exposed conduit running up to the tube (cu)
  if (!moi) {
    const a = P(0.41, 0.66, 0);
    const b = P(0.41, 0, 0);
    const c = P(0.41, 0, TUYP_W);
    out.push(<path key="cd" d={`M ${a.x} ${a.y - 14} L ${b.x} ${b.y + 2} L ${c.x} ${c.y}`} stroke="#9A9A94" strokeWidth={4} fill="none" opacity={0.55} />);
  }
  return <g>{out}</g>;
};

/** The left wall: a mirror, a hook with a helmet and a backpack, a socket. */
const TuongTrai: React.FC<{ variant: BienTheTro }> = ({ variant }) => {
  const moi = variant === 'moi';
  const hm = P(0, 0.33, 0.55);
  const k = ks(0.55);
  const bp = P(0, 0.31, 0.61);
  const kb = ks(0.61);
  const h0 = P(0, 0.3, 0.52);
  const h1 = P(0, 0.3, 0.64);
  return (
    <g>
      <polygon points={Q([[0, 0.28, 0.3], [0, 0.28, 0.4], [0, 0.52, 0.4], [0, 0.52, 0.3]])} fill={moi ? '#A88050' : '#8A5638'} />
      <polygon points={Q([[0, 0.3, 0.31], [0, 0.3, 0.39], [0, 0.5, 0.39], [0, 0.5, 0.31]])} fill="#4E5E6E" />
      <polygon points={Q([[0, 0.32, 0.33], [0, 0.32, 0.345], [0, 0.48, 0.37], [0, 0.48, 0.355]])} fill="#C8D8E8" opacity={0.25} />
      <path d={`M ${h0.x} ${h0.y} L ${h1.x} ${h1.y}`} stroke="#2A2630" strokeWidth={6} />
      {/* the helmet */}
      <path d={`M ${hm.x + 4 * k} ${hm.y + 26 * k} Q ${hm.x + 2 * k} ${hm.y - 16 * k} ${hm.x + 34 * k} ${hm.y - 16 * k} Q ${hm.x + 62 * k} ${hm.y - 14 * k} ${hm.x + 60 * k} ${hm.y + 26 * k} Z`} fill={moi ? '#A89880' : '#5E7A5A'} />
      <path d={`M ${hm.x + 6 * k} ${hm.y + 24 * k} L ${hm.x + 62 * k} ${hm.y + 24 * k}`} stroke="#1E1C22" strokeWidth={4 * k} />
      <path d={`M ${hm.x + 18 * k} ${hm.y + 26 * k} Q ${hm.x + 30 * k} ${hm.y + 50 * k} ${hm.x + 46 * k} ${hm.y + 26 * k}`} stroke="#1E1C22" strokeWidth={2.5 * k} fill="none" />
      <path d={`M ${hm.x + 16 * k} ${hm.y - 4 * k} Q ${hm.x + 30 * k} ${hm.y - 12 * k} ${hm.x + 44 * k} ${hm.y - 8 * k}`} stroke="#fff" strokeWidth={3 * k} opacity={0.18} fill="none" />
      {/* the backpack */}
      <rect x={bp.x + 6 * kb} y={bp.y + 6 * kb} width={50 * kb} height={70 * kb} rx={12 * kb} fill={moi ? '#3A4A5A' : '#3A3644'} />
      <rect x={bp.x + 12 * kb} y={bp.y + 42 * kb} width={38 * kb} height={28 * kb} rx={6 * kb} fill="#2A2834" />
      <path d={`M ${bp.x + 22 * kb} ${bp.y + 8 * kb} Q ${bp.x + 30 * kb} ${bp.y - 6 * kb} ${bp.x + 40 * kb} ${bp.y + 8 * kb}`} stroke="#2A2834" strokeWidth={4 * kb} fill="none" />
      {/* a socket low on the wall */}
      <polygon points={Q([[0, 0.8, 0.22], [0, 0.8, 0.25], [0, 0.86, 0.25], [0, 0.86, 0.22]])} fill="#A8A49C" opacity={0.7} />
    </g>
  );
};

// ---------- the new room's extras ----------
const MayLanh: React.FC<{ on: number }> = ({ on }) => {
  const a = P(0.7, 0.02, 0);
  const b = P(0.83, 0.11, 0);
  return (
    <g>
      <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} rx={10} fill="#9A9894" />
      <rect x={a.x} y={b.y - 14} width={b.x - a.x} height={14} rx={6} fill="#7E7C78" />
      <path d={`M ${a.x + 10} ${b.y - 7} L ${b.x - 10} ${b.y - 7}`} stroke="#5A5854" strokeWidth={2} />
      <circle cx={b.x - 20} cy={a.y + 14} r={2.5} fill="#7FD0FF" opacity={0.4 + 0.6 * on} />
      <rect x={a.x + 4} y={a.y + 4} width={b.x - a.x - 8} height={3} fill="#fff" opacity={0.15} />
    </g>
  );
};

const TuQuanAo: React.FC = () => {
  const f = (u: number, v: number) => P(u, v, 0.2);
  const m = f(0.885, 0.14);
  const n = f(0.885, 1);
  const h1 = f(0.87, 0.52);
  const h2 = f(0.9, 0.52);
  const e0 = f(0.78, 0.14);
  const e1 = f(0.78, 1);
  return (
    <g>
      <FloorShadow r={R} u={[0.78, 0.99]} w={[0.02, 0.2]} o={0.45} />
      <Box r={R} u={[0.78, 0.99]} v={[0.14, 1]} w={[0.02, 0.2]} front="#6A4A3A" side="#4E3428" top="#7A5A48" />
      <path d={`M ${m.x} ${m.y} L ${n.x} ${n.y}`} stroke="#3A261E" strokeWidth={3} />
      <rect x={h1.x - 3} y={h1.y} width={6} height={50} rx={3} fill="#C8A86A" />
      <rect x={h2.x - 3} y={h2.y} width={6} height={50} rx={3} fill="#C8A86A" />
      <path d={`M ${e0.x} ${e0.y} L ${e1.x} ${e1.y}`} stroke="#FFB46A" strokeWidth={2} opacity={0.35} />
    </g>
  );
};

const DenCay: React.FC<{ on: number }> = ({ on }) => {
  const b = F(0.94, 0.5);
  const top = P(0.94, 0.42, 0.5);
  const k = ks(0.5);
  return (
    <g>
      <ellipse cx={b.x + 4} cy={b.y + 2} rx={26 * k} ry={6 * k} fill="#000" opacity={0.4} />
      <ellipse cx={b.x} cy={b.y} rx={20 * k} ry={5 * k} fill="#2A2228" />
      <path d={`M ${b.x} ${b.y} L ${top.x} ${top.y}`} stroke="#2A2228" strokeWidth={4 * k} />
      <path d={`M ${top.x - 24 * k} ${top.y + 8 * k} L ${top.x - 16 * k} ${top.y - 30 * k} L ${top.x + 16 * k} ${top.y - 30 * k} L ${top.x + 24 * k} ${top.y + 8 * k} Z`} fill={on > 0.05 ? '#F2C88A' : '#6A5A50'} />
      <ellipse cx={top.x} cy={top.y + 8 * k} rx={24 * k} ry={5 * k} fill={on > 0.05 ? '#FFE2B0' : '#4A3E38'} opacity={0.6 + 0.4 * on} />
    </g>
  );
};

const CayCanh: React.FC<{ u: number; w: number; s?: number }> = ({ u, w, s = 1 }) => {
  const b = F(u, w);
  const k = ks(w) * s;
  const o = { x: b.x, y: b.y - 40 * k };
  return (
    <g>
      <ellipse cx={b.x + 5} cy={b.y + 2} rx={30 * k} ry={7 * k} fill="#000" opacity={0.4} />
      {[
        [-46, -120],
        [-14, -150],
        [24, -136],
        [50, -96],
        [-60, -70],
        [30, -70],
      ].map(([dx, dy], i) => (
        <path key={i} d={`M ${o.x} ${o.y} Q ${o.x + dx * 0.2 * k} ${o.y + dy * 0.5 * k} ${o.x + dx * k} ${o.y + dy * k} Q ${o.x + dx * 0.8 * k} ${o.y + dy * 0.4 * k} ${o.x} ${o.y} Z`} fill={i % 2 ? '#3F5E44' : '#4E7350'} />
      ))}
      <path d={`M ${b.x - 20 * k} ${b.y - 40 * k} L ${b.x + 20 * k} ${b.y - 40 * k} L ${b.x + 15 * k} ${b.y} L ${b.x - 15 * k} ${b.y} Z`} fill="#A8A090" />
    </g>
  );
};

/** A floating shelf above the backdrop with neat honey jars, an LED strip under it. */
const KeTrungBay: React.FC<{ ledOn: number }> = ({ ledOn }) => {
  const a = P(0.45, 0.07, 0);
  const b = P(0.67, 0.07, 0);
  return (
    <g>
      {Array.from({ length: 7 }).map((_, i) => (
        <Chai key={i} x={a.x + 18 + i * ((b.x - a.x - 36) / 6)} y={a.y - 2} k={0.62} c={i % 2 ? '#B9782A' : '#C88A34'} />
      ))}
      <rect x={a.x - 6} y={a.y - 2} width={b.x - a.x + 12} height={8} fill="#5A3E30" />
      <rect x={a.x - 6} y={a.y + 6} width={b.x - a.x + 12} height={2} fill="#FFD9A0" opacity={0.3 + 0.7 * ledOn} />
    </g>
  );
};

const DenOpTran: React.FC<{ on: number }> = ({ on }) => {
  const c = P(0.3, 0, 0.14);
  const k = ks(0.14);
  return (
    <g>
      <ellipse cx={c.x} cy={c.y + 4 * k} rx={48 * k} ry={9 * k} fill="#6A5A50" />
      <ellipse cx={c.x} cy={c.y + 8 * k} rx={44 * k} ry={8 * k} fill={on > 0.05 ? '#FFE8C4' : '#7A6E66'} opacity={0.5 + 0.5 * on} />
    </g>
  );
};

// ---------- the set ----------
export type PhongTroProps = {
  t: number;
  id?: string;
  variant?: BienTheTro;
  dark?: number;
  ringOn?: number;
  veil?: number;
  screenGlow?: { x: number; y: number; o?: number };
  troi?: 'dem' | 'chieu';
  quat?: number;
};

/** How bright the tube is at t: a whisper of hum and, rarely, a two-frame dip. */
const TUYP_W = 0.12;
const tuyp = (t: number) => (rnd(91, Math.floor(t / 2)) > 0.965 ? 0.82 : 1) * (0.985 + 0.015 * Math.sin(t * 2.3));

export const PhongTro: React.FC<PhongTroProps> = ({ t, id = 'pt', variant = 'cu', dark = 0, ringOn = 0, veil = 0.45, screenGlow, troi = 'dem', quat }) => {
  const moi = variant === 'moi';
  const pal = PAL[variant];
  const dk = clamp(dark);
  const day = 1 - dk;
  const tube = moi ? 0 : day * tuyp(t);
  const warm = moi ? day : 0;
  const ring = clamp(ringOn) * day;
  const led = moi ? day : 0.75 * day;
  const vong = ptVong(variant);
  const win = ptCuaSo(variant);
  const winC = { x: (win.x0 + win.x1) / 2, y: (win.y0 + win.y1) / 2 };
  const goc = quat ?? t * lerp(0.16, 0.035, dk);
  const tubeC = P(0.39, 0, TUYP_W);
  const lamp = P(0.3, 0, 0.14);
  const floorLamp = P(0.94, 0.42, 0.5);
  const fairy = P(0.56, 0.12, 0);
  const sg = screenGlow ? { ...screenGlow, o: screenGlow.o ?? 1 } : null;
  const lights: Den[] = [
    [winC.x, winC.y + (moi ? 40 : 20), (moi ? 360 : 200) * (0.55 + 0.45 * day)],
    [tubeC.x, tubeC.y + 380, 560 * tube],
    [lamp.x, lamp.y + 380, 520 * warm],
    [vong.x - vong.r * 2.6, vong.y + vong.r * 0.6, (moi ? 420 : 360) * ring],
    [fairy.x, fairy.y + 30, 260 * led],
    [floorLamp.x, floorLamp.y + 40, 300 * warm],
  ];
  if (sg) lights.push([sg.x, sg.y, 300 * sg.o]);
  const sb = [ptNocTu(0.25), ledOCam()];
  return (
    <g>
      <defs>
        <linearGradient id={`${id}cone`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#CFE4FF" stopOpacity={0.35} />
          <stop offset="100%" stopColor="#CFE4FF" stopOpacity={0} />
        </linearGradient>
        <linearGradient id={`${id}warm`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#FFD7A0" stopOpacity={0.35} />
          <stop offset="100%" stopColor="#FFD7A0" stopOpacity={0} />
        </linearGradient>
      </defs>
      <RoomShell r={R} id={id} floor={moi ? 'boards' : 'tiles'} wall={pal.wall} side={pal.side} floorC={pal.floor} ceiling={pal.ceiling} lines={pal.lines} />
      <TuongSau variant={variant} t={t} />
      <CuaSo id={`${id}w`} t={t} variant={variant} dark={dk} troi={troi} />
      {moi ? <RemVoan t={t} /> : null}
      {moi ? <MayLanh on={day} /> : null}
      <PhongNen variant={variant} t={t} ledOn={led} />
      {moi ? <KeTrungBay ledOn={led} /> : null}
      <TuongTrai variant={variant} />
      {moi ? <TuQuanAo /> : <GacLung t={t} />}
      {(moi ? [THUNG[2]] : THUNG).map((b, i) => (
        <ThungCarton key={i} b={b} tone={i} />
      ))}
      {!moi ? (
        <g>
          {/* a roll of packing tape on the top carton */}
          {(() => {
            const p = P(0.87, 0.6, 0.1);
            return (
              <g>
                <ellipse cx={p.x} cy={p.y - 7} rx={16} ry={6} fill="#8A7A5A" />
                <ellipse cx={p.x} cy={p.y - 7} rx={7} ry={3} fill="#2A2228" />
              </g>
            );
          })()}
          <KetChai u={0.84} w={0.3} />
          <GiaGiay />
          <TuiNilon u={0.74} w={0.24} />
        </g>
      ) : (
        <CayCanh u={0.74} w={0.16} s={1.2} />
      )}
      <TuNhua led={led} variant={variant} />
      <ThungRac u={0.05} w={0.2} />
      <Nem variant={variant} />
      <ChieuSan variant={variant} />
      <GheNhua u={0.47} w={0.27} />
      {moi ? null : <DayPhoi t={t} />}
      {moi ? <DenOpTran on={warm} /> : <DenTuyp on={tube} />}
      <QuatTran goc={goc} bong={Math.max(tube, warm)} />
      <BanThap variant={variant} dark={dk} />
      <OCam u={0.5} w={0.55} />
      <VongDenPhong variant={variant} on={ring} />
      {moi ? <DenCay on={warm} /> : null}
      <Dep u={0.58} w={0.62} c={moi ? '#8A6A4A' : '#3A6A8A'} />
      {/* light: cones from the tube or the ceiling lamp, then the veil, then the sources again on top */}
      {tube > 0.02 ? (
        <path d={`M ${P(0.27, 0, TUYP_W).x} ${tubeC.y + 10} L ${P(0.51, 0, TUYP_W).x} ${tubeC.y + 10} L ${P(0.66, 1, 0.5).x} ${P(0.66, 1, 0.5).y} L ${P(0.1, 1, 0.5).x} ${P(0.1, 1, 0.5).y} Z`} fill={`url(#${id}cone)`} opacity={0.5 * tube} style={{ mixBlendMode: 'screen' }} />
      ) : null}
      {warm > 0.02 ? (
        <path d={`M ${P(0.25, 0, 0.14).x} ${lamp.y + 10} L ${P(0.35, 0, 0.14).x} ${lamp.y + 10} L ${P(0.5, 1, 0.55).x} ${P(0.5, 1, 0.55).y} L ${P(0.1, 1, 0.55).x} ${P(0.1, 1, 0.55).y} Z`} fill={`url(#${id}warm)`} opacity={0.5 * warm} style={{ mixBlendMode: 'screen' }} />
      ) : null}
      <LightVeil id={`${id}veil`} lights={lights} o={lerp(veil, 0.62, dk)} />
      {dk > 0 ? <rect x={-1500} y={-1500} width={5000} height={4500} fill="#0A1230" opacity={0.25 * dk} style={{ mixBlendMode: 'multiply' }} /> : null}
      {tube > 0.02 ? (
        <g>
          <DenTuyp on={tube} />
          <Glow x={tubeC.x} y={tubeC.y + 12} r={300} kind="cool" o={0.55 * tube} />
          <Glow x={tubeC.x} y={tubeC.y + 260} r={420} kind="cool" o={0.12 * tube} />
        </g>
      ) : null}
      {warm > 0.02 ? (
        <g>
          <DenOpTran on={warm} />
          <Glow x={lamp.x} y={lamp.y + 10} r={260} o={0.5 * warm} />
          <DenCay on={warm} />
          <Glow x={floorLamp.x} y={floorLamp.y} r={240} o={0.5 * warm} />
        </g>
      ) : null}
      <Glow x={winC.x} y={winC.y} r={(win.x1 - win.x0) * 0.9} kind="cool" o={(moi ? 0.22 : 0.16) * (0.4 + 0.6 * day)} />
      {ring > 0.02 ? (
        <g>
          <VongDenPhong variant={variant} on={ring} chiVong />
          <Glow x={vong.x} y={vong.y} r={vong.r * 3} o={0.6 * ring} />
          <Glow x={vong.x - vong.r * 3.2} y={vong.y + vong.r * 0.4} r={vong.r * 6} o={0.2 * ring} />
        </g>
      ) : null}
      {led > 0.02 ? <PhongNen variant={variant} t={t} ledOn={led} chiDen /> : null}
      {sg ? (
        <g>
          <Glow x={sg.x} y={sg.y} r={260} kind="cool" o={0.6 * sg.o} />
          <Glow x={sg.x} y={sg.y + 60} r={520} kind="cool" o={0.18 * sg.o} />
        </g>
      ) : null}
      {/* standby lights that stay on in the dark: the rice cooker, the power strip */}
      {sb.map((p, i) => (
        <g key={`sb${i}`}>
          <circle cx={i ? p.x : p.x + 14.5 * ks(0.055) * 0.95} cy={i ? p.y : p.y - 11 * ks(0.055) * 0.95} r={i ? 2.6 : 2.2} fill={i ? '#FF5A40' : '#FFA640'} opacity={0.6 + 0.4 * dk} />
          <Glow x={i ? p.x : p.x + 14.5 * ks(0.055) * 0.95} y={i ? p.y : p.y - 11 * ks(0.055) * 0.95} r={16} kind="red" o={0.3 + 0.5 * dk} />
        </g>
      ))}
      {tube > 0.02 || warm > 0.02 ? <Dust t={t} seed={57} x0={560} y0={260} w={520} h={460} n={30} o={0.45 * Math.max(tube, warm)} /> : null}
      {ring > 0.02 ? <Dust t={t + 30} seed={58} x0={vong.x - 300} y0={vong.y - 160} w={300} h={300} n={16} o={0.5 * ring} /> : null}
    </g>
  );
};

/**
 * The overlay drawn AFTER the characters: the ring light's warm wash on whoever stands at the live corner, and at night
 * the dark that swallows everyone except the phone's cold glow. Same props as the set.
 */
export const PhongTroPhu: React.FC<{ t?: number; id?: string; variant?: BienTheTro; dark?: number; ringOn?: number; screenGlow?: { x: number; y: number; o?: number } }> = ({
  id = 'ptp', variant = 'cu', dark = 0, ringOn = 0, screenGlow,
}) => {
  const d = clamp(dark);
  const ring = clamp(ringOn) * (1 - d);
  const v = ptVong(variant);
  const sg = screenGlow ? { ...screenGlow, o: screenGlow.o ?? 1 } : null;
  const win = ptCuaSo(variant);
  const holes: Den[] = [[(win.x0 + win.x1) / 2, (win.y0 + win.y1) / 2, 160]];
  if (sg) holes.push([sg.x - 30, sg.y - 30, 140 * sg.o]);
  return (
    <g>
      {ring > 0.02 ? <Glow x={v.x - v.r * 3.4} y={v.y} r={v.r * 4.2} o={0.28 * ring} /> : null}
      {d > 0.02 ? (
        <g>
          <LightVeil id={`${id}dem`} lights={holes} o={0.72 * d} />
          {sg ? <Glow x={sg.x} y={sg.y} r={220} kind="cool" o={0.45 * sg.o * d} /> : null}
        </g>
      ) : null}
    </g>
  );
};

/**
 * Near-camera dressing for depth, in SCREEN coordinates (draw it outside the camera group, wrapped in
 * <Foreground blur={10}>): washing hanging into the top of frame, the edge of a shelf or a curtain at the side.
 */
export const PhongTroTruoc: React.FC<{ t: number; variant?: BienTheTro; dark?: number; ben?: 'trai' | 'phai' | 'ca' }> = ({ t, variant = 'cu', dark = 0, ben = 'ca' }) => {
  const moi = variant === 'moi';
  const d = clamp(dark);
  const c = (a: string, b: string) => (d > 0.5 ? b : a);
  const sw = (i: number) => Math.sin(t / 30 + i) * 3;
  const trai = ben !== 'phai';
  const phai = ben !== 'trai';
  return (
    <g opacity={1 - 0.3 * d}>
      {trai && !moi ? (
        <g>
          <path d="M -40 40 Q 300 90 640 30" stroke="#0A080C" strokeWidth={5} fill="none" />
          <g transform={`translate(120 66) rotate(${sw(0)}) scale(2.6)`}>
            <DoPhoi kind={0} c={c('#2E1C22', '#120A0E')} />
          </g>
          <g transform={`translate(430 70) rotate(${sw(1)}) scale(2.4)`}>
            <DoPhoi kind={1} c={c('#222A36', '#0C0E12')} c2="#14161C" kep="#2A2620" />
          </g>
        </g>
      ) : null}
      {trai && moi ? (
        <g>
          {[
            [-60, 1080, -40, 640],
            [40, 1080, 140, 700],
            [120, 1080, 300, 760],
            [-20, 1080, 260, 860],
          ].map(([x0, y0, x1, y1], i) => (
            <path key={i} d={`M ${x0} ${y0} Q ${x1 - 60} ${(y0 + y1) / 2} ${x1} ${y1 + sw(i)} Q ${x1 + 40} ${(y0 + y1) / 2 + 40} ${x0 + 40} ${y0} Z`} fill={i % 2 ? c('#16241A', '#080C0A') : c('#1C2E20', '#0A100C')} />
          ))}
        </g>
      ) : null}
      {phai ? (
        moi ? (
          <g>
            <path d={`M 1720 -40 L 1960 -40 L 1960 1120 L 1760 1120 Q ${1700 + sw(2)} 600 1720 -40 Z`} fill={c('#2A2228', '#0E0A0C')} opacity={0.9} />
            {[1760, 1820, 1880].map((x, i) => (
              <path key={i} d={`M ${x} -40 Q ${x + 20 + sw(i)} 500 ${x + 6} 1120`} stroke="#1A1418" strokeWidth={14} fill="none" />
            ))}
          </g>
        ) : (
          <g>
            <rect x={1640} y={760} width={360} height={360} fill={c('#2A2016', '#0E0A08')} />
            <rect x={1640} y={760} width={360} height={18} fill={c('#3A2C1E', '#120E0A')} />
            <path d="M 1700 780 L 1700 1100" stroke="#1A140E" strokeWidth={6} />
            <path d={`M 1600 -40 L 1660 -40 L ${1640 + sw(3)} 420 L 1580 400 Z`} fill={c('#1E2430', '#0A0C10')} />
          </g>
        )
      ) : null}
    </g>
  );
};

// ---------- the ring light, face on (close-ups) ----------
/** Where the phone sits in a face-on DenVong: the holder's slot, for placing the phone component. */
export const denVongKhe = (x = 960, y = 540, r = 360) => ({ x: x - r * 0.2, y: y - r * 0.4, w: r * 0.4, h: r * 0.8 });

export const DenVong: React.FC<{ x?: number; y?: number; r?: number; on?: number; t?: number; batLuc?: number; dienThoai?: boolean; id?: string }> = ({
  x = 960, y = 540, r = 360, on = 1, t = 0, batLuc, dienThoai = true, id = 'dv',
}) => {
  // switching on: off before batLuc, a few uneven flickers, then steady
  let b = clamp(on);
  if (batLuc !== undefined) {
    const s = t - batLuc;
    const seq = [0.6, 0.1, 0.9, 0.3, 1, 0.7, 1];
    b = s < 0 ? 0 : s < seq.length ? b * seq[Math.floor(s)] : b;
  }
  const lit = b > 0.02;
  const k = r / 360;
  const slot = denVongKhe(x, y, r);
  return (
    <g>
      <defs>
        <radialGradient id={`${id}led`} gradientUnits="userSpaceOnUse" cx={x} cy={y} r={r}>
          <stop offset="74%" stopColor="#FFE8C8" />
          <stop offset="87%" stopColor="#FFFDF8" />
          <stop offset="100%" stopColor="#FFE0B8" />
        </radialGradient>
      </defs>
      {lit ? <Glow x={x} y={y} r={r * 2.6} o={0.55 * b} /> : null}
      {/* the stand behind: pole, control box, the holder arm */}
      <rect x={x - 12 * k} y={y + r * 0.9} width={24 * k} height={900} fill="#16141A" />
      <rect x={x - 26 * k} y={y + r * 1.06} width={52 * k} height={40 * k} rx={6 * k} fill="#23212A" />
      <circle cx={x + 10 * k} cy={y + r * 1.06 + 20 * k} r={5 * k} fill={lit ? '#7FE0A0' : '#E05A4A'} />
      <rect x={x - 10 * k} y={y - r * 0.05} width={20 * k} height={r * 0.95} fill="#1E1C24" />
      {/* the ring: a shell, the diffuser glowing inside it, the LEDs behind the diffuser */}
      <circle cx={x} cy={y} r={r * 0.87} fill="none" stroke={lit ? '#E8E2D8' : '#7E7C82'} strokeWidth={r * 0.27} />
      <circle cx={x} cy={y} r={r * 0.87} fill="none" stroke={lit ? `url(#${id}led)` : '#56545C'} strokeWidth={r * 0.2} opacity={lit ? 0.45 + 0.55 * b : 1} />
      {Array.from({ length: 72 }).map((_, i) => {
        const a = (i / 72) * Math.PI * 2;
        return <circle key={i} cx={x + Math.cos(a) * r * 0.87} cy={y + Math.sin(a) * r * 0.87} r={r * 0.012} fill={lit ? '#FFFFFF' : '#6E6C74'} opacity={lit ? 0.5 * b : 0.6} />;
      })}
      <circle cx={x} cy={y} r={r} fill="none" stroke="#2A2830" strokeWidth={r * 0.03} />
      <circle cx={x} cy={y} r={r * 0.735} fill="none" stroke="#2A2830" strokeWidth={r * 0.025} />
      {lit ? <circle cx={x} cy={y} r={r * 0.87} fill="none" stroke="#FFFFFF" strokeWidth={r * 0.05} opacity={0.65 * b} /> : null}
      {/* the phone holder: a clamp top and bottom of the slot */}
      <rect x={slot.x - 18 * k} y={slot.y - 22 * k} width={slot.w + 36 * k} height={26 * k} rx={8 * k} fill="#23212A" />
      <rect x={slot.x - 18 * k} y={slot.y + slot.h - 4 * k} width={slot.w + 36 * k} height={26 * k} rx={8 * k} fill="#23212A" />
      {dienThoai ? (
        <g>
          <rect x={slot.x} y={slot.y} width={slot.w} height={slot.h} rx={18 * k} fill="#0E0D12" />
          <rect x={slot.x + 7 * k} y={slot.y + 7 * k} width={slot.w - 14 * k} height={slot.h - 14 * k} rx={13 * k} fill="#1C2236" />
          <circle cx={slot.x + slot.w / 2} cy={slot.y + 18 * k} r={5 * k} fill="#05050A" />
          {lit ? <rect x={slot.x + 7 * k} y={slot.y + 7 * k} width={slot.w - 14 * k} height={slot.h - 14 * k} rx={13 * k} fill="#FFF0D8" opacity={0.1 * b} /> : null}
        </g>
      ) : null}
      <rect x={slot.x - 18 * k} y={slot.y - 22 * k} width={slot.w + 36 * k} height={14 * k} rx={6 * k} fill="#2E2C36" />
      <rect x={slot.x - 18 * k} y={slot.y + slot.h + 8 * k} width={slot.w + 36 * k} height={14 * k} rx={6 * k} fill="#2E2C36" />
      {lit ? <Glow x={x} y={y - r * 0.87} r={r * 0.5} o={0.35 * b} /> : null}
      {lit ? <Glow x={x} y={y} r={r * 1.3} o={0.25 * b} /> : null}
    </g>
  );
};

// ---------- the drawer, close (NganKeo) ----------
// An oblique view from above and in front: X across, H up, D toward camera (0 at the cabinet's face).
const NK = { cx: 960, y0: 500, a: 0.55, b: 0.64, L: 640, H: 210, X0: 330, X1: 1590 };
const nk = (X: number, H: number, D: number): Pt => {
  const s = 1 + D * 0.00042;
  return { x: NK.cx + (X - NK.cx) * s, y: NK.y0 + D * NK.a * s - H * NK.b * s };
};
const nkP = (a: [number, number, number][]) => pts(a.map(([X, H, D]) => nk(X, H, D)));
/** A point on the floor inside the open drawer: a 0..1 left to right, d 0..1 back to front; and the scale there. */
export const nganKeoDiem = (a: number, d: number, mo = 1) => {
  const out = clamp(mo) * NK.L * 0.82;
  const D = lerp(-NK.L + out + 30, out - 30, d);
  const p = nk(lerp(NK.X0 + 30, NK.X1 - 30, a), 14, D);
  return { x: p.x, y: p.y, s: 1 + D * 0.00042 };
};

export const NganKeo: React.FC<{ mo?: number; t?: number; id?: string; tone?: 'lanh' | 'am'; dark?: number }> = ({ mo = 1, t = 0, id = 'nk', tone = 'lanh', dark = 0 }) => {
  const out = clamp(mo) * NK.L * 0.82;
  const { X0, X1, H, L } = NK;
  const front = out;
  const back = -L + out;
  const body = '#5E7C8E';
  const dr = '#6E8C9C';
  const inner = '#8EA6B2';
  const d = clamp(dark);
  const p1 = nganKeoDiem(0.08, 0.3, mo);
  const p2 = nganKeoDiem(0.9, 0.25, mo);
  const p3 = nganKeoDiem(0.84, 0.4, mo);
  const hp = nk(960, H * 0.62, front + 18);
  const hs = 1 + (front + 18) * 0.00042;
  const bot = nk(X1 - 260, 3 * H, -120);
  const in0 = nk(0, 0, 0).y;
  return (
    <g>
      <defs>
        <linearGradient id={`${id}in`} gradientUnits="userSpaceOnUse" x1={0} y1={in0 - 60} x2={0} y2={in0 + 120}>
          <stop offset="0%" stopColor="#000" stopOpacity={0.8} />
          <stop offset="100%" stopColor="#000" stopOpacity={0} />
        </linearGradient>
      </defs>
      {/* the wall and floor of the room behind, out of focus */}
      <rect x={-200} y={-200} width={2320} height={1500} fill={tone === 'am' ? '#3A3036' : '#323A3A'} />
      <g filter="url(#blur10)">
        <rect x={-200} y={-200} width={2320} height={nk(0, 4 * H, -L).y + 200} fill="#4B5752" />
        <rect x={1700} y={-200} width={420} height={1500} fill="#3D4743" />
      </g>
      {/* the cabinet: its top with a bottle (the rice cooker stays out of frame: only its foot fitted, a grey block), the drawers above, the slot */}
      <polygon points={nkP([[X0 - 20, 3 * H, -L - 40], [X1 + 20, 3 * H, -L - 40], [X1 + 20, 3 * H, 0], [X0 - 20, 3 * H, 0]])} fill="#6E8C9C" />
      <Chai x={bot.x} y={bot.y} k={3.2} c="#6E9AB8" nhan="#C8D8E8" />
      <polygon points={nkP([[X0 - 20, 3 * H, 0], [X1 + 20, 3 * H, 0], [X1 + 20, -H * 5, 0], [X0 - 20, -H * 5, 0]])} fill={body} />
      {[-0.15, -1.1, -2.05].map((h) => (
        <polygon key={h} points={nkP([[X0, h * H, 0], [X1, h * H, 0], [X1, (h - 0.9) * H, 0], [X0, (h - 0.9) * H, 0]])} fill={dr} />
      ))}
      <polygon points={nkP([[X0, 3 * H - 14, 0], [X1, 3 * H - 14, 0], [X1, 2 * H + 10, 0], [X0, 2 * H + 10, 0]])} fill={dr} />
      <polygon points={nkP([[X0, 2 * H - 6, 0], [X1, 2 * H - 6, 0], [X1, H + 10, 0], [X0, H + 10, 0]])} fill={dr} />
      {[2.6, 1.6].map((h) => {
        const p = nk(960, h * H, 0);
        return <rect key={h} x={p.x - 70} y={p.y - 12} width={140} height={24} rx={12} fill="#3A4E5C" />;
      })}
      {/* the slot the drawer comes out of */}
      <polygon points={nkP([[X0 - 6, H + 4, 0], [X1 + 6, H + 4, 0], [X1 + 6, -6, 0], [X0 - 6, -6, 0]])} fill="#141A20" />
      {/* the drawer: floor, side walls, the part still in the slot in shadow */}
      <polygon points={nkP([[X0 + 14, 14, back + 14], [X1 - 14, 14, back + 14], [X1 - 14, 14, front - 14], [X0 + 14, 14, front - 14]])} fill={inner} />
      <polygon points={nkP([[X0 + 40, 15, back + 40], [X1 - 60, 15, back + 30], [X1 - 40, 15, front - 40], [X0 + 50, 15, front - 34]])} fill="#B8B0A0" opacity={0.55} />
      {Array.from({ length: 24 }).map((_, i) => {
        const q = nk(lerp(X0 + 90, X1 - 90, rnd(91, i)), 15, lerp(back + 80, front - 70, rnd(92, i)));
        return <circle key={`lf${i}`} cx={q.x} cy={q.y} r={7} fill={i % 2 ? '#B88A8A' : '#8AA08A'} opacity={0.45} />;
      })}
      {Array.from({ length: 9 }).map((_, i) => {
        const X = lerp(X0 + 40, X1 - 40, i / 8);
        const a = nk(X, 14, back + 14);
        const b = nk(X, 14, front - 14);
        return <path key={i} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke="#7E96A2" strokeWidth={2} opacity={0.5} />;
      })}
      <polygon points={nkP([[X0 + 14, 14, back + 14], [X0 + 14, H - 10, back + 14], [X0 + 14, H - 10, front - 14], [X0 + 14, 14, front - 14]])} fill="#6A8494" />
      <polygon points={nkP([[X1 - 14, 14, back + 14], [X1 - 14, H - 10, back + 14], [X1 - 14, H - 10, front - 14], [X1 - 14, 14, front - 14]])} fill="#7890A0" />
      <polygon points={nkP([[X0, H, back], [X0 + 14, H - 10, back + 14], [X0 + 14, H - 10, front - 14], [X0, H, front]])} fill="#86A0AE" />
      <polygon points={nkP([[X1, H, back], [X1 - 14, H - 10, back + 14], [X1 - 14, H - 10, front - 14], [X1, H, front]])} fill="#86A0AE" />
      <polygon points={nkP([[X0, 0, back], [X1, 0, back], [X1, 0, 40], [X0, 0, 40]])} fill={`url(#${id}in)`} />
      <polygon points={nkP([[X0 - 6, H + 4, 0], [X1 + 6, H + 4, 0], [X1 + 6, H + 40, 0], [X0 - 6, H + 40, 0]])} fill={body} />
      {/* a few things pushed to the edges, the middle left empty for the envelope */}
      <g transform={`translate(${p1.x} ${p1.y}) rotate(-8) scale(${p1.s})`}>
        <rect x={-52} y={-82} width={120} height={170} fill="#000" opacity={0.25} />
        <rect x={-60} y={-90} width={120} height={170} fill="#C8BCA0" />
        {[0, 1, 2, 3, 4].map((i) => (
          <path key={i} d={`M -44 ${-60 + i * 26} L 40 ${-60 + i * 26}`} stroke="#8A8070" strokeWidth={3} />
        ))}
      </g>
      <g transform={`translate(${p2.x} ${p2.y}) scale(${p2.s})`}>
        {[0, 1, 2].map((i) => (
          <rect key={i} x={-50 + i * 34} y={-40} width={28} height={80} rx={6} fill={i === 1 ? '#3A3A44' : '#B8743A'} />
        ))}
      </g>
      <g transform={`translate(${p3.x} ${p3.y}) scale(${p3.s})`}>
        <ellipse cx={0} cy={0} rx={70} ry={40} fill="none" stroke="#D8D4CC" strokeWidth={8} opacity={0.85} />
        <ellipse cx={4} cy={-4} rx={52} ry={28} fill="none" stroke="#D8D4CC" strokeWidth={8} opacity={0.85} />
        <rect x={56} y={-12} width={40} height={24} rx={4} fill="#D8D4CC" />
      </g>
      {/* the front panel with its handle and a blank label slot */}
      <polygon points={nkP([[X0, H, front], [X1, H, front], [X1, H, front + 18], [X0, H, front + 18]])} fill="#8AA4B2" />
      <polygon points={nkP([[X0, H, front + 18], [X1, H, front + 18], [X1, 0, front + 18], [X0, 0, front + 18]])} fill={dr} />
      <rect x={hp.x - 110 * hs} y={hp.y - 18 * hs} width={220 * hs} height={36 * hs} rx={18 * hs} fill="#3A4E5C" />
      <rect x={hp.x - 300 * hs} y={hp.y - 14 * hs} width={110 * hs} height={52 * hs} fill="#C8C0B0" opacity={0.7} />
      <path d={`M ${nk(X0, H, front + 18).x} ${nk(X0, H, front + 18).y} L ${nk(X1, H, front + 18).x} ${nk(X1, H, front + 18).y}`} stroke={tone === 'am' ? '#FFD9A0' : '#CFE4FF'} strokeWidth={3} opacity={0.6} />
      <LightVeil id={`${id}veil`} lights={[[960, nk(0, 0, front * 0.4).y, 620 * (1 - 0.5 * d)]]} o={lerp(0.45, 0.8, d)} />
      <Glow x={960} y={nk(0, 0, front * 0.3).y} r={560} kind={tone === 'am' ? 'warm' : 'cool'} o={0.22 * (1 - d)} />
      <Dust t={t} seed={77} x0={400} y0={160} w={1100} h={600} n={20} o={0.3 * (1 - d)} />
    </g>
  );
};

// ---------- top-down surfaces for inserts ----------
const ToneFx: React.FC<{ id: string; tone: 'lanh' | 'am'; dark: number; lights: Den[] }> = ({ id, tone, dark, lights }) => {
  const d = clamp(dark);
  return (
    <g>
      <LightVeil id={`${id}veil`} lights={lights.map(([x, y, r]) => [x, y, r * (1 - 0.35 * d)] as Den)} o={lerp(0.42, 0.82, d)} />
      <rect x={-200} y={-200} width={2320} height={1480} fill={tone === 'am' ? '#FFB46A' : '#9FC0FF'} opacity={0.08 * (1 - d)} style={{ mixBlendMode: 'overlay' }} />
      {d > 0 ? <rect x={-200} y={-200} width={2320} height={1480} fill="#0A1230" opacity={0.3 * d} style={{ mixBlendMode: 'multiply' }} /> : null}
      {lights.map(([x, y, r], i) => (
        <Glow key={i} x={x} y={y} r={r * 0.7} kind={tone === 'am' && d < 0.5 ? 'warm' : 'cool'} o={0.22 * (d > 0.5 ? 1 : 1 - d)} />
      ))}
    </g>
  );
};

/** The flowered rush mat (chiếu cói hoa) seen from straight above, filling the frame; `goc` turns it. */
export const ChieuTop: React.FC<{ id?: string; goc?: number; lights?: [number, number, number][]; tone?: 'lanh' | 'am'; dark?: number }> = ({
  id = 'ct', goc = -8, lights, tone = 'lanh', dark = 0,
}) => {
  const S = 2600;
  const x0 = 960 - S / 2;
  const y0 = 540 - S / 2;
  const bands: React.ReactNode[] = [];
  // stripes repeat every 520 px: red, cream, green, cream, red; a straw field with motifs between
  for (let r = -3; r < 4; r++) {
    const y = 540 + r * 520;
    [
      [-60, 30, '#9A3A36'],
      [-24, 10, '#D8C8A0'],
      [-8, 22, '#3A6E54'],
      [20, 10, '#D8C8A0'],
      [36, 14, '#9A3A36'],
    ].forEach(([dy, h, c], j) => bands.push(<rect key={`${r}-${j}`} x={x0} y={y + (dy as number)} width={S} height={h as number} fill={c as string} />));
  }
  const motifs: React.ReactNode[] = [];
  for (let r = -3; r < 4; r++) {
    for (let c = -6; c < 7; c++) {
      const cx = 960 + c * 200 + (r % 2 ? 100 : 0);
      const cy = 540 + r * 520 + 260;
      const red = (c + r) % 2 === 0;
      motifs.push(
        <g key={`m${r}${c}`} transform={`translate(${cx} ${cy})`}>
          <path d="M 0 -80 L 60 0 L 0 80 L -60 0 Z" fill={red ? '#9A3A36' : '#3A6E54'} opacity={0.88} />
          <path d="M 0 -50 L 36 0 L 0 50 L -36 0 Z" fill="#D8C8A0" />
          {[0, 90, 180, 270].map((a) => (
            <ellipse key={a} cx={0} cy={-18} rx={8} ry={16} fill={red ? '#3A6E54' : '#9A3A36'} transform={`rotate(${a})`} />
          ))}
          <circle r={7} fill="#C8A04A" />
        </g>,
      );
    }
  }
  return (
    <g>
      <g transform={`rotate(${goc} 960 540)`}>
        <rect x={x0} y={y0} width={S} height={S} fill="#A58A5C" />
        {/* weave: the rush runs across, the warp threads run down */}
        {Array.from({ length: Math.ceil(S / 7) }).map((_, i) => (
          <path key={`w${i}`} d={`M ${x0} ${y0 + i * 7} L ${x0 + S} ${y0 + i * 7}`} stroke={i % 2 ? '#8A7048' : '#B89A68'} strokeWidth={2.4} opacity={0.55} />
        ))}
        {bands}
        {motifs}
        {Array.from({ length: Math.ceil(S / 34) }).map((_, i) => (
          <path key={`v${i}`} d={`M ${x0 + i * 34} ${y0} L ${x0 + i * 34} ${y0 + S}`} stroke="#5A4630" strokeWidth={1.6} opacity={0.4} />
        ))}
        {Array.from({ length: 40 }).map((_, i) => (
          <path key={`f${i}`} d={`M ${x0 + rnd(5, i) * S} ${y0 + rnd(6, i) * S} l ${30 + rnd(7, i) * 60} ${-6 + rnd(8, i) * 12}`} stroke="#E8D8B0" strokeWidth={1.4} opacity={0.35} />
        ))}
      </g>
      <ToneFx id={id} tone={tone} dark={dark} lights={lights ?? [[960, 500, 760]]} />
    </g>
  );
};

/** An old laminate table top (wood-grain plastic) seen from above; its lit front edge at `edge` (1300 = straight down). */
export const BanTop: React.FC<{ id?: string; edge?: number; goc?: number; lights?: [number, number, number][]; tone?: 'lanh' | 'am'; dark?: number }> = ({
  id = 'bt', edge = 1300, goc = 0, lights, tone = 'lanh', dark = 0,
}) => {
  const gx = (x0: number, y: number) => x0 + (960 - x0) * ((edge - y) / (edge + 2600));
  return (
    <g>
      {edge < 1080 ? (
        <g filter="url(#blur6)">
          <ChieuTop id={`${id}ch`} goc={-4} lights={[[960, edge + 200, 600]]} tone={tone} dark={dark} />
        </g>
      ) : null}
      <g transform={`rotate(${goc} 960 540)`}>
        <rect x={-500} y={-600} width={2920} height={edge + 600} fill="#86664E" />
        {/* the printed grain: broad tonal strips, fine wavy lines, a few cathedral arches */}
        {Array.from({ length: 16 }).map((_, i) => {
          const xa = -900 + i * 240;
          const xb = xa + 120 + rnd(30, i) * 100;
          return <polygon key={`b${i}`} points={pts([{ x: xa, y: edge }, { x: xb, y: edge }, { x: gx(xb, -600), y: -600 }, { x: gx(xa, -600), y: -600 }])} fill={i % 2 ? '#6E523E' : '#9A7A5C'} opacity={0.22} />;
        })}
        {Array.from({ length: 150 }).map((_, i) => {
          const x0 = -900 + i * 26 + rnd(31, i) * 10;
          const ph = rnd(32, i) * 6;
          const d = Array.from({ length: 13 })
            .map((_, j) => {
              const y = edge - ((edge + 600) * j) / 12;
              return `${j ? 'L' : 'M'} ${(gx(x0, y) + Math.sin(y / 170 + ph) * 7 + Math.sin(y / 53 + i) * 2).toFixed(1)} ${y.toFixed(1)}`;
            })
            .join(' ');
          return <path key={i} d={d} stroke={i % 5 ? '#6E523E' : '#5A4232'} strokeWidth={i % 7 ? 1.2 : 2.6} fill="none" opacity={0.35 + 0.3 * rnd(33, i)} />;
        })}
        {[
          [380, 0.42],
          [1180, 0.18],
          [1640, 0.62],
          [760, 0.8],
        ].map(([cx, fy], i) => {
          const cy = -400 + fy * (edge + 400);
          return (
            <g key={`ca${i}`} opacity={0.35}>
              {Array.from({ length: 7 }).map((_, j) => {
                const hw = 22 + j * 16;
                return <path key={j} d={`M ${cx - hw} ${cy + 160 + j * 10} Q ${cx - hw * 0.9} ${cy - 40 - j * 26} ${cx} ${cy - 50 - j * 28} Q ${cx + hw * 0.9} ${cy - 40 - j * 26} ${cx + hw} ${cy + 160 + j * 10}`} stroke="#5A4232" strokeWidth={j % 2 ? 1.4 : 2.4} fill="none" />;
              })}
            </g>
          );
        })}
        {/* cup rings and a water mark, faint */}
        {[
          [420, 300, 70],
          [1460, 640, 60],
          [1500, 690, 56],
          [700, 820, 80],
        ].map(([x, y, r], i) => (
          <g key={`r${i}`} opacity={0.35}>
            <circle cx={x} cy={y} r={r} fill="none" stroke="#A88A6A" strokeWidth={4} />
            <circle cx={x + 6} cy={y + 4} r={r - 6} fill="none" stroke="#6A4E3A" strokeWidth={2} />
          </g>
        ))}
        <path d="M 1100 220 q 80 30 140 10 q 40 -10 60 20 q -60 40 -150 20 q -60 -10 -50 -50 Z" fill="#9AA8B0" opacity={0.12} />
        {/* scratches */}
        {Array.from({ length: 18 }).map((_, i) => (
          <path key={`s${i}`} d={`M ${rnd(37, i) * 1920} ${rnd(38, i) * Math.min(edge, 1080)} l ${40 + rnd(39, i) * 120} ${-10 + rnd(40, i) * 20}`} stroke="#B89A7A" strokeWidth={1.2} opacity={0.35} />
        ))}
        {edge < 1300 ? (
          <g>
            <rect x={-500} y={edge} width={2920} height={26} fill="#6A4E3A" />
            <rect x={-500} y={edge} width={2920} height={3} fill={tone === 'am' ? '#FFB46A' : '#CFE4FF'} opacity={0.7} />
            <rect x={-500} y={edge + 26} width={2920} height={30} fill="#000" opacity={0.45} />
          </g>
        ) : null}
      </g>
      <ToneFx id={id} tone={tone} dark={dark} lights={lights ?? [[900, 480, 720]]} />
    </g>
  );
};
