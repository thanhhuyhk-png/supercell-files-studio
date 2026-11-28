import React from 'react';
import { rnd } from '../anim';
import { Glow, LightVeil, Dust } from '../light';
import { Cam, WIDE, Layer, Through, Mark, SetProps, dofCss } from './cam';
import { Bloom, Pool, Beam, Mist, Vignette, SoftShadow, Specks, mixHex, LinGrad, LampLight } from './atmo';

// Bếp nhà của mẹ, nhìn chính diện (trái tim của tập: 17 cảnh đêm, 2 cảnh sáng). `night` 0 = sáng thứ Hai (kem ấm,
// nắng xiên qua cửa sổ), 1 = đêm (xanh than, đèn treo vàng ấm một vùng trên bàn, đèn hút mùi ấm trên bếp).
// Trục: bạn ở TRÁI khung (ghế trái bàn), mẹ ở PHẢI khung (bếp), kệ cao + ghế đẩu vàng góc phải, cửa ra hành lang
// (khung cửa có vạch) mép trái. Tỉ lệ cố định k = 2,4 px/cm ở zoom 1 cho mọi chỗ đứng (chiều cao so được với nhau).

const K = 2.4;
export const BEP = {
  k: K,
  /** vùng đã vẽ (máy không được ra ngoài) */
  bounds: { x0: -380, x1: 2300, y0: -180, y1: 1260 },
  /** đường chân tường sau (chân tủ bếp) */
  wallBase: 850,
  marks: {
    /** mẹ đứng nấu trước bếp */
    stove: { x: 1360, y: 905, k: K } as Mark,
    /** bạn ngồi ghế trái bàn (chân ghế ở đây; người ngồi: hông ở cmY 46) */
    youSeat: { x: 590, y: 965, k: K } as Mark,
    /** bạn đứng cạnh ghế trái */
    youStand: { x: 520, y: 965, k: K } as Mark,
    /** chỗ của mẹ ở đầu bàn phải */
    momSeat: { x: 1225, y: 965, k: K } as Mark,
    /** mẹ đứng cạnh bàn phía phải */
    momStand: { x: 1290, y: 965, k: K } as Mark,
    /** ghế đẩu dưới kệ cao (mặt ghế cao 45 cm) */
    stool: { x: 1690, y: 905, k: K } as Mark,
    /** khung cửa ra hành lang, mép trái */
    door: { x: 110, y: 905, k: K } as Mark,
  },
  /** mặt bàn: mép sau, mép trước (y thế giới), tâm x; đĩa đặt trên y ≈ 772 */
  table: { x0: 690, x1: 1130, back: 756, front: 786, cx: 910 },
  /** đèn treo: bóng đèn */
  lamp: { x: 910, y: 492 },
  /** ghế đẩu: mặt ghế cao 45 cm */
  stoolTopCm: 45,
};

const DAY = {
  wallTop: '#FCEBD0', wallBot: '#F4CC98', floorTop: '#EFB878', floorBot: '#F6CF98', tileLine: '#D9B57E',
  cab: '#7DB3A6', cabEdge: '#9CCBBE', cabShade: '#5E9488', top: '#F6F1E6', topEdge: '#D8CDB8', hood: '#E9E2D4',
  frame: '#FFF8EA', skyTop: '#9ED6F0', skyBot: '#FFF0CF', shade: '#7A5A3C', trim: '#E6C9A0', shelf: '#C98F5A', ink: '#5B4636',
};
const NIGHT = {
  wallTop: '#34427E', wallBot: '#57579C', floorTop: '#4C4A8E', floorBot: '#3A3A7C', tileLine: '#6460A8',
  cab: '#2F7590', cabEdge: '#4E9AB2', cabShade: '#255A72', top: '#9894CC', topEdge: '#6E6CAE', hood: '#6068A8',
  frame: '#8494D0', skyTop: '#1B2C6E', skyBot: '#4E68B8', shade: '#1C1A50', trim: '#5058A0', shelf: '#A0647E', ink: '#E2E6F8',
};
type Pal = typeof DAY;
const pal = (n: number): Pal => Object.fromEntries(Object.keys(DAY).map((k) => [k, mixHex(DAY[k as keyof Pal], NIGHT[k as keyof Pal], n)])) as Pal;

export type BepProps = SetProps & {
  /** 0 sáng, 1 đêm */
  night?: number;
  /** độ sáng đèn treo 0..1 (đêm) */
  lamp?: number;
  /** chiều cao mép kệ cao nhất, cm từ sàn (gieo G7: ngang cằm mẹ khi mẹ cao 160) */
  shelfCm?: number;
  /** vạch bút chì nhỏ trên tường cạnh kệ, cm (S40: nơi cằm mẹ từng chạm); bỏ trống để không vẽ */
  wallMarkCm?: number;
  /** có ghế đẩu vàng dưới kệ không */
  stool?: boolean;
  /** có nồi trên bếp không, và nồi có bốc hơi không */
  pot?: boolean;
  steam?: boolean;
};

/** Tủ bếp dưới, mặt đá, chậu rửa, bếp, máy hút mùi, tủ trên, kệ cao. */
const Counter: React.FC<{ P: Pal; n: number; t: number; shelfCm: number; wallMarkCm?: number; pot: boolean; steam: boolean }> = ({ P, n, t, shelfCm, wallMarkCm, pot, steam }) => {
  const base = BEP.wallBase;
  const topY = base - 92 * K; // mặt đá cao 92 cm
  const doors = [];
  for (let x = 380; x < 1760; x += 172) {
    doors.push(
      <g key={x}>
        <rect x={x + 8} y={topY + 34} width={156} height={base - topY - 52} rx={10} fill={P.cab} />
        <rect x={x + 8} y={topY + 34} width={156} height={10} rx={5} fill={P.cabEdge} opacity={0.8} />
        <rect x={x + 136} y={topY + 70} width={8} height={46} rx={4} fill={P.topEdge} />
      </g>,
    );
  }
  const shelfY = base - shelfCm * K;
  return (
    <g>
      {/* chân tủ, thân tủ */}
      <rect x={372} y={topY} width={1396} height={base - topY} fill={P.cabShade} />
      {doors}
      <rect x={372} y={base - 18} width={1396} height={18} fill={P.shade} opacity={0.35} />
      {/* mặt đá */}
      <rect x={360} y={topY - 16} width={1420} height={22} rx={6} fill={P.top} />
      <rect x={360} y={topY + 4} width={1420} height={8} fill={P.topEdge} />
      {/* chậu rửa và vòi dưới cửa sổ */}
      <rect x={600} y={topY - 14} width={220} height={8} rx={4} fill={P.topEdge} />
      <path d={`M 700 ${topY - 14} L 700 ${topY - 96} Q 700 ${topY - 120} 730 ${topY - 116} L 738 ${topY - 100}`} stroke={mixHex('#C9D3DA', '#56627E', n)} strokeWidth={10} fill="none" strokeLinecap="round" />
      {/* nồi cơm điện và ấm nước */}
      <g transform={`translate(470 ${topY - 16})`}>
        <rect x={-54} y={-86} width={108} height={86} rx={30} fill={mixHex('#FFFDF7', '#B8C0E8', n)} />
        <rect x={-54} y={-86} width={108} height={26} rx={13} fill={mixHex('#F0E3CF', '#8E98CC', n)} />
        <rect x={-14} y={-50} width={28} height={12} rx={6} fill={mixHex('#E97A5B', '#7A4A55', n)} />
      </g>
      <g transform={`translate(1060 ${topY - 16})`}>
        <path d="M -40 0 L -34 -62 Q 0 -84 34 -62 L 40 0 Z" fill={mixHex('#E9644A', '#E0607A', n)} />
        <path d="M -20 -76 Q 0 -104 20 -76" stroke={P.ink} strokeWidth={7} fill="none" />
        <path d="M 36 -40 L 64 -58" stroke={mixHex('#E9644A', '#E0607A', n)} strokeWidth={11} strokeLinecap="round" />
        <rect x={-30} y={-58} width={8} height={48} rx={4} fill="#fff" opacity={0.22} />
      </g>
      {/* bếp, nồi */}
      <rect x={1260} y={topY - 20} width={210} height={10} rx={4} fill={mixHex('#3B3F4A', '#0E1426', n)} />
      {pot ? (
        <g transform={`translate(1365 ${topY - 20})`}>
          <rect x={-74} y={-70} width={148} height={70} rx={14} fill={mixHex('#B7C2CC', '#4A5672', n)} />
          <rect x={-82} y={-80} width={164} height={14} rx={7} fill={mixHex('#D3DBE2', '#5C6886', n)} />
          <rect x={-14} y={-94} width={28} height={14} rx={7} fill={P.ink} opacity={0.8} />
          <path d="M -96 -52 L -74 -52 M 74 -52 L 96 -52" stroke={P.ink} strokeWidth={10} strokeLinecap="round" />
          <rect x={-64} y={-62} width={10} height={50} rx={5} fill="#fff" opacity={0.25} />
          {steam
            ? [0, 1, 2].map((i) => {
                const ph = ((t * 0.6 + i * 40) % 120) / 120;
                return <path key={i} d={`M ${-24 + i * 24} ${-100 - ph * 120} q ${12 * Math.sin(t / 9 + i)} -30 0 -60`} stroke="#FFF4E0" strokeWidth={9} fill="none" strokeLinecap="round" opacity={0.35 * Math.sin(ph * Math.PI)} />;
              })
            : null}
        </g>
      ) : null}
      {/* thanh treo muôi bên bếp */}
      <path d={`M 1150 ${topY - 210} L 1250 ${topY - 210}`} stroke={P.ink} strokeWidth={6} strokeLinecap="round" opacity={0.7} />
      {[1170, 1200, 1230].map((x, i) => (
        <g key={x}>
          <path d={`M ${x} ${topY - 210} L ${x} ${topY - 140 + i * 6}`} stroke={P.ink} strokeWidth={5} opacity={0.7} />
          <ellipse cx={x} cy={topY - 132 + i * 6} rx={i === 1 ? 16 : 10} ry={i === 1 ? 12 : 16} fill={P.ink} opacity={0.6} />
        </g>
      ))}
      {/* máy hút mùi trên bếp, đèn ấm dưới máy */}
      <path d={`M 1300 120 L 1430 120 L 1490 ${topY - 250} L 1240 ${topY - 250} Z`} fill={P.hood} />
      <rect x={1232} y={topY - 252} width={266} height={22} rx={8} fill={mixHex('#D5CCBC', '#202A44', n)} />
      <rect x={1290} y={topY - 232} width={150} height={6} rx={3} fill="#FFE6A8" opacity={0.6 + 0.4 * n} />
      {/* tủ trên bên trái máy hút mùi */}
      <rect x={950} y={110} width={270} height={250} rx={10} fill={P.cab} />
      <rect x={958} y={118} width={124} height={234} rx={8} fill={P.cabEdge} opacity={0.35} />
      <rect x={1088} y={118} width={124} height={234} rx={8} fill={P.cabEdge} opacity={0.35} />
      <rect x={1066} y={290} width={8} height={40} rx={4} fill={P.topEdge} />
      <rect x={1096} y={290} width={8} height={40} rx={4} fill={P.topEdge} />
      {/* kệ mở bên phải: hai tầng thấp và tầng cao nhất ở shelfCm */}
      {[shelfY, shelfY + 120, shelfY + 240].map((y, i) => (
        <g key={i}>
          <rect x={1560} y={y} width={260} height={16} rx={4} fill={P.shelf} />
          <rect x={1560} y={y + 16} width={260} height={10} fill={P.shade} opacity={0.25} />
          {Array.from({ length: 5 }).map((_, j) => {
            const h = 36 + rnd(i + 4, j) * 34;
            const c = ['#F2B632', '#E9644A', '#7DB3A6', '#F6E7C8', '#8FA9DA'][(i + j * 2) % 5];
            return (
              <g key={j}>
                <rect x={1578 + j * 48} y={y - h} width={36} height={h} rx={8} fill={mixHex(c, '#4A5090', n * 0.35)} />
                <rect x={1576 + j * 48} y={y - h - 8} width={40} height={10} rx={4} fill={P.ink} opacity={0.5} />
              </g>
            );
          })}
        </g>
      ))}
      {wallMarkCm !== undefined ? (
        <g>
          <path d={`M 1532 ${base - wallMarkCm * K} L 1556 ${base - wallMarkCm * K}`} stroke={P.ink} strokeWidth={3.5} strokeLinecap="round" opacity={0.85} />
          <text x={1528} y={base - wallMarkCm * K + 6} textAnchor="end" fontFamily="Patrick Hand" fontSize={20} fill={P.ink} opacity={0.85}>
            {Math.round(wallMarkCm)}
          </text>
        </g>
      ) : null}
    </g>
  );
};

/** Bàn ăn và hai ghế (ghế vẽ ở lớp hậu, bàn ở lớp che). */
const Chairs: React.FC<{ P: Pal; n: number }> = ({ P, n }) => {
  const c = mixHex('#E58B5A', '#C8607E', n);
  const cd = mixHex('#C26E45', '#94466A', n);
  return (
    <g>
      {[
        [585, -1],
        [1235, 1],
      ].map(([x, s]) => (
        <g key={x}>
          <SoftShadow x={x} y={968} rx={80} c={P.shade} o={0.4} />
          {/* chân sau, chân trước, mặt ghế, lưng ghế phía ngoài bàn */}
          <rect x={x - 46} y={860} width={12} height={108} rx={6} fill={cd} />
          <rect x={x + 34} y={860} width={12} height={108} rx={6} fill={cd} />
          <rect x={x - 56} y={846} width={112} height={20} rx={9} fill={c} />
          <rect x={x - 50} y={848} width={70} height={5} rx={2} fill="#FFE2B0" opacity={0.25} />
          <rect x={x + s * 46 - 8} y={690} width={16} height={170} rx={8} fill={cd} />
          <rect x={x + s * 46 - 14} y={676} width={28} height={92} rx={12} fill={c} />
          <rect x={x + s * 46 - 2 - s * 6} y={684} width={6} height={70} rx={3} fill="#FFE2B0" opacity={0.25} />
        </g>
      ))}
    </g>
  );
};

export const BepTable: React.FC<{ n: number; lamp: number }> = ({ n, lamp }) => {
  const T = BEP.table;
  const wood = mixHex('#E9A866', '#B0607A', n);
  const top = mixHex('#F4C58A', '#D08A8E', n);
  const lit = mixHex('#FFE3B0', '#FFD08A', n);
  return (
    <g>
      <SoftShadow x={T.cx} y={980} rx={300} ry={26} c={mixHex('#B07A50', '#1A1648', n)} o={0.45} />
      {[T.x0 + 26, T.x1 - 40].map((x) => (
        <rect key={x} x={x} y={T.front} width={16} height={190} rx={8} fill={mixHex('#C7834A', '#8A4466', n)} />
      ))}
      <path d={`M ${T.x0 + 18} ${T.back} L ${T.x1 - 18} ${T.back} L ${T.x1} ${T.front} L ${T.x0} ${T.front} Z`} fill={top} />
      {/* vũng sáng đèn treo trên mặt bàn */}
      <ellipse cx={T.cx} cy={(T.back + T.front) / 2} rx={190} ry={14} fill={lit} opacity={0.55 * lamp * n + 0.15 * (1 - n)} style={{ mixBlendMode: 'screen' }} />
      <rect x={T.x0} y={T.front} width={T.x1 - T.x0} height={20} rx={4} fill={wood} />
      <rect x={T.x0 + 30} y={T.front + 20} width={T.x1 - T.x0 - 60} height={14} fill={mixHex('#C7834A', '#8A4466', n)} />
    </g>
  );
};

/** Một đĩa (có nắp úp hay không) đặt trên mặt bàn, tâm đáy ở (x, y). s là cỡ (1 ≈ đĩa 24 cm). */
export const Plate: React.FC<{ x: number; y: number; lid?: boolean; s?: number; night?: number; food?: number }> = ({ x, y, lid = true, s = 1, night = 1, food = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse cx={0} cy={4} rx={66} ry={12} fill="#1A1648" opacity={0.35} />
    <ellipse cx={0} cy={0} rx={60} ry={12} fill={mixHex('#FFFDF8', '#D9DCE8', night)} />
    <ellipse cx={0} cy={-2} rx={44} ry={8} fill={mixHex('#EFE9DD', '#B9BDCC', night)} />
    {!lid && food > 0 ? <ellipse cx={0} cy={-6} rx={36 * food} ry={9 * food} fill="#F2C76A" /> : null}
    {lid ? (
      <g>
        <path d="M -52 -4 Q -50 -58 0 -60 Q 50 -58 52 -4 Z" fill={mixHex('#E9EEF2', '#AEB8CC', night)} />
        <path d="M -40 -14 Q -36 -48 -8 -52" stroke="#fff" strokeWidth={6} fill="none" opacity={0.5} strokeLinecap="round" />
        <rect x={-10} y={-72} width={20} height={14} rx={7} fill={mixHex('#C9D3DA', '#7D88A6', night)} />
      </g>
    ) : null}
  </g>
);

/** Ghế đẩu vàng (lớp hậu hoặc lớp che tuỳ cảnh): mặt ghế ở cm 45 tại mark stool. */
export const Stool: React.FC<{ x?: number; y?: number; n: number }> = ({ x = BEP.marks.stool.x, y = BEP.marks.stool.y, n }) => {
  const topY = y - BEP.stoolTopCm * K;
  const c = mixHex('#F7C23E', '#C9952E', n * 0.5);
  const cd = mixHex('#D9A21E', '#8A6620', n * 0.5);
  return (
    <g>
      <SoftShadow x={x} y={y + 2} rx={70} c="#1A1648" o={0.4} />
      <path d={`M ${x - 40} ${topY + 10} L ${x - 54} ${y} M ${x + 40} ${topY + 10} L ${x + 54} ${y}`} stroke={cd} strokeWidth={14} strokeLinecap="round" />
      <rect x={x - 50} y={topY + 50} width={100} height={10} rx={5} fill={cd} />
      <rect x={x - 62} y={topY - 4} width={124} height={22} rx={10} fill={c} />
      <rect x={x - 54} y={topY - 2} width={70} height={6} rx={3} fill="#fff" opacity={0.35} />
    </g>
  );
};

const Room: React.FC<{ P: Pal; n: number; t: number; cam: Cam; id: string; lamp: number }> = ({ P, n, t, cam, id, lamp }) => {
  const wb = BEP.wallBase;
  const tiles = [];
  for (let i = 0; i < 9; i++) {
    const y = wb + 12 + Math.pow(i / 8, 1.6) * 430;
    tiles.push(<path key={`h${i}`} d={`M -400 ${y} L 2320 ${y}`} stroke={P.tileLine} strokeWidth={2} opacity={0.6} />);
  }
  for (let i = -12; i <= 12; i++) {
    const x0 = 960 + i * 150;
    tiles.push(<path key={`v${i}`} d={`M ${x0} ${wb} L ${960 + i * 330} 1280`} stroke={P.tileLine} strokeWidth={2} opacity={0.5} />);
  }
  return (
    <g>
      <defs>
        <LinGrad id={`${id}wall`} stops={[[0, P.wallTop], [1, P.wallBot]]} />
        <LinGrad id={`${id}floor`} stops={[[0, P.floorTop], [1, P.floorBot]]} />
        <LinGrad id={`${id}sky`} stops={[[0, P.skyTop], [1, P.skyBot]]} />
        <clipPath id={`${id}win`}>
          <rect x={530} y={240} width={330} height={300} rx={6} />
        </clipPath>
      </defs>
      <rect x={-400} y={-200} width={2720} height={wb + 200} fill={`url(#${id}wall)`} />
      <rect x={-400} y={wb} width={2720} height={1280 - wb} fill={`url(#${id}floor)`} />
      {tiles}
      {/* gạch ốp sau bếp: hàng gạch thẳng mảnh */}
      <rect x={372} y={wb - 92 * K - 240} width={1396} height={240} fill={mixHex('#FFFFFF', '#22355A', n)} opacity={0.35} />
      {Array.from({ length: 9 }).map((_, i) => (
        <path key={i} d={`M 372 ${wb - 92 * K - 240 + i * 30} L 1768 ${wb - 92 * K - 240 + i * 30}`} stroke={P.tileLine} strokeWidth={1.5} opacity={0.35} />
      ))}
      {/* cửa sổ: trời xa trôi chậm (p 0.4) */}
      <g clipPath={`url(#${id}win)`}>
        <Through cam={cam} p={0.4}>
          <rect x={400} y={150} width={600} height={500} fill={`url(#${id}sky)`} />
          {n > 0.4 ? (
            <g opacity={(n - 0.4) / 0.6}>
              <circle cx={780} cy={300} r={26} fill="#FFF3D6" />
              <circle cx={780} cy={300} r={70} fill="#FFF3D6" opacity={0.12} />
              <Specks seed={5} n={14} x0={520} y0={240} w={340} h={150} c="#E6EEFF" t={t} r={1.6} />
            </g>
          ) : (
            <circle cx={800} cy={300} r={120} fill="#FFFBEA" opacity={0.6 * (1 - n)} />
          )}
          {/* mái nhà hàng xóm, cửa sổ sáng */}
          <path d="M 470 560 L 470 470 L 560 430 L 650 470 L 650 560 Z M 680 560 L 680 450 L 860 450 L 860 560 Z" fill={mixHex('#C9DDE6', '#1E2A60', n)} />
          {[[500, 490], [600, 495], [710, 480], [790, 480], [740, 520]].map(([x, y], i) => (
            <rect key={i} x={x} y={y} width={22} height={26} rx={3} fill="#FFC870" opacity={0.25 + 0.6 * n} />
          ))}
        </Through>
      </g>
      <rect x={520} y={230} width={350} height={320} rx={10} fill="none" stroke={P.frame} strokeWidth={18} />
      <path d="M 695 236 L 695 544 M 526 390 L 864 390" stroke={P.frame} strokeWidth={10} />
      <rect x={504} y={540} width={382} height={20} rx={6} fill={P.frame} />
      {/* cây nhỏ trên bậu cửa */}
      {[560, 830].map((x, i) => (
        <g key={x}>
          <rect x={x - 18} y={500} width={36} height={40} rx={8} fill={mixHex('#E97A5B', '#6A3E50', n)} />
          {[-1, 0, 1].map((k) => (
            <ellipse key={k} cx={x + k * 14} cy={488 - (k === 0 ? 14 : 0)} rx={12} ry={22} transform={`rotate(${k * 24} ${x + k * 14} ${488})`} fill={mixHex(i ? '#7FBF6A' : '#5FAE7A', '#2C5A4E', n)} />
          ))}
        </g>
      ))}
      {/* khung cửa ra hành lang, mép trái; hành lang tối hơn */}
      <rect x={-240} y={120} width={300} height={wb - 120} fill={mixHex('#E7CFA4', '#30387A', n)} />
      <Bloom id={`${id}hall`} x={-90} y={560} r={220} ry={380} c={mixHex('#FFFFFF', '#4A6AB0', n)} o={0.35} />
      <rect x={-260} y={104} width={340} height={22} fill={P.trim} />
      <rect x={-260} y={104} width={22} height={wb - 104} fill={P.trim} />
      <rect x={58} y={104} width={22} height={wb - 104} fill={P.trim} />
      {/* lịch và tranh con vẽ trên tường */}
      <g transform="translate(250 300)">
        <rect x={-60} y={-80} width={120} height={150} rx={6} fill={mixHex('#FFFFFF', '#AEB8E6', n)} />
        <rect x={-60} y={-80} width={120} height={34} rx={6} fill={mixHex('#E9644A', '#E0607A', n)} />
        {Array.from({ length: 12 }).map((_, i) => (
          <rect key={i} x={-46 + (i % 4) * 24} y={-34 + Math.floor(i / 4) * 30} width={16} height={16} rx={3} fill={P.ink} opacity={0.25} />
        ))}
      </g>
      <g transform="translate(250 520) rotate(-3)">
        <rect x={-56} y={-44} width={112} height={88} fill={mixHex('#FFF8EA', '#B8C2EC', n)} />
        <circle cx={-18} cy={-10} r={16} fill={mixHex('#F2B632', '#7A6A3E', n)} />
        <path d="M 8 30 l 18 -40 l 18 40 Z" fill={mixHex('#7DB3A6', '#2E566A', n)} />
      </g>
      {/* đồng hồ treo tường */}
      <g transform="translate(1660 250)">
        <circle r={44} fill={mixHex('#FFFDF7', '#3A4A6E', n)} />
        <circle r={44} fill="none" stroke={P.trim} strokeWidth={8} />
        <path d={`M 0 0 L ${Math.sin(n * 5.5) * 22} ${-Math.cos(n * 5.5) * 22} M 0 0 L ${Math.sin(t / 900 + 2) * 32} ${-Math.cos(t / 900 + 2) * 32}`} stroke={P.ink} strokeWidth={5} strokeLinecap="round" />
      </g>
      {/* đèn treo: dây, chao, bóng */}
      <path d={`M ${BEP.lamp.x} -200 L ${BEP.lamp.x} 430`} stroke={P.ink} strokeWidth={3} opacity={0.7} />
      <path d={`M ${BEP.lamp.x - 34} 430 L ${BEP.lamp.x + 34} 430 L ${BEP.lamp.x + 86} 488 L ${BEP.lamp.x - 86} 488 Z`} fill={mixHex('#2E6E66', '#21474A', n)} />
      <path d={`M ${BEP.lamp.x - 86} 488 L ${BEP.lamp.x + 86} 488`} stroke="#FFE6A8" strokeWidth={4} opacity={0.4 + 0.6 * lamp * n} />
      <ellipse cx={BEP.lamp.x} cy={492} rx={26} ry={12} fill={mixHex('#FFF4D6', '#FFE9B0', n)} opacity={0.6 + 0.4 * lamp} />
    </g>
  );
};

/** Lớp sau: phòng, cửa sổ, tủ, ghế, ánh sáng phủ phòng (nhân vật vẽ sau lớp này giữ nguyên độ sáng). */
export const BepBack: React.FC<BepProps> = ({ cam = WIDE, t, id = 'bep', dofK = 1, night = 1, lamp = 1, shelfCm = 135, wallMarkCm, stool = true, pot = true, steam = false }) => {
  const P = pal(night);
  const L = BEP.lamp;
  return (
    <g style={dofCss(cam, dofK)}>
    <Layer cam={cam}>
      <Room P={P} n={night} t={t} cam={cam} id={id} lamp={lamp} />
      <Counter P={P} n={night} t={t} shelfCm={shelfCm} wallMarkCm={wallMarkCm} pot={pot} steam={steam} />
      <Chairs P={P} n={night} />
      {stool ? <Stool n={night} /> : null}
      {/* sáng: nắng xiên qua cửa sổ xuống sàn và tường */}
      {night < 1 ? (
        <g opacity={1 - night}>
          <Beam id={`${id}sun`} points="530,240 860,240 1500,1260 700,1260" c="#FFF2C8" o={0.45} />
          <Pool id={`${id}sunp`} x={1000} y={1010} rx={520} ry={120} c="#FFF0C0" o={0.5} />
          <Bloom id={`${id}winb`} x={695} y={390} r={380} c="#FFF6DC" o={0.3} />
        </g>
      ) : null}
      {/* đêm: tối phủ phòng, chừa vũng đèn treo và đèn bếp */}
      {night > 0 ? (
        <g>
          {/* màn tối có lỗ sáng: chỉ ở cảnh xa (mặt nạ khổng lồ của nó vỡ lưới khi phóng to), tắt dần từ z 1,2 tới 1,6 */}
          {cam.z < 1.6 ? <LightVeil id={`${id}veil`} lights={[[L.x, 720, 680 * (0.6 + 0.4 * lamp)], [1365, 560, 340], [700, 390, 280]]} o={0.16 * night * Math.min(1, (1.6 - cam.z) / 0.4)} /> : null}
          <g style={{ mixBlendMode: 'screen' }}>
            <LampLight id={`${id}warm`} x={L.x} y={620} rx={820} ry={600} o={0.8 * lamp * night} />
            <LampLight id={`${id}hoodl`} x={1365} y={480} rx={300} ry={260} o={0.5 * night} />
            <LampLight id={`${id}moonl`} x={700} y={390} rx={320} ry={300} hue="cool" o={0.32 * night} />
          </g>
          <Beam id={`${id}cone`} points={`${L.x - 80},492 ${L.x + 80},492 ${L.x + 330},${BEP.table.front + 6} ${L.x - 330},${BEP.table.front + 6}`} c="#FFC468" o={0.26 * lamp * night} />
          <Pool id={`${id}fp`} x={L.x} y={1000} rx={620} ry={140} c="#FFB45E" o={0.5 * lamp * night} />
          <Bloom id={`${id}lb`} x={L.x} y={L.y} r={360} c="#FFC46A" o={0.75 * lamp * night} />
          <Glow x={L.x} y={L.y} r={150} o={0.55 * lamp * night} />
          <Beam id={`${id}hood`} points="1290,412 1440,412 1500,640 1230,640" c="#FFD98A" o={0.35 * night} />
        </g>
      ) : null}
    </Layer>
    </g>
  );
};

/** Lớp che: bàn ăn (vẽ sau người ngồi). */
export const BepOver: React.FC<{ cam?: Cam; night?: number; lamp?: number }> = ({ cam = WIDE, night = 1, lamp = 1 }) => (
  <Layer cam={cam}>
    <BepTable n={night} lamp={lamp} />
  </Layer>
);

/** Lớp tiền và khí: mép quầy mờ sát máy, bụi trong vệt đèn, hơi sương, tối góc. */
export const BepFront: React.FC<BepProps> = ({ cam = WIDE, t, id = 'bep', night = 1, lamp = 1, noFg, vig = 0.3 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.45}>
        <g filter="url(#blur10)">
          {/* chậu cây treo góc trên trái và mép tủ lạnh mép phải, rất gần máy */}
          <path d="M -260 -200 L -260 120 Q -200 180 -120 150 Q -60 120 -90 40 L -90 -200 Z" fill={mixHex('#3E7D5A', '#3A6A8A', night)} />
          <ellipse cx={-120} cy={170} rx={80} ry={60} fill={mixHex('#4F9A6A', '#4A7A9A', night)} />
          <rect x={2060} y={-200} width={300} height={1500} rx={30} fill={mixHex('#E8EEF0', '#5A64A8', night)} />
          <rect x={2070} y={380} width={16} height={180} rx={8} fill={mixHex('#B9C3C8', '#1A2438', night)} />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={41} x0={BEP.lamp.x - 280} y0={500} w={560} h={300} n={26} o={0.5 * Math.max(night * lamp, 1 - night)} />
      <Mist id={`${id}mist`} y={860} h={260} c={mixHex('#FFE9C0', '#3A5A9A', night)} o={0.12} />
    </Layer>
    <Vignette id={`${id}vig`} o={vig} c={mixHex('#8A5A30', '#141040', night)} />
  </g>
);

/** Cả bếp trong một thẻ: hậu → children (người sau bàn) → bàn → front (người trước bàn) → tiền và khí. */
export const Bep: React.FC<BepProps & { table?: boolean }> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <BepBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      {p.table !== false ? <BepOver cam={cam} night={p.night} lamp={p.lamp} /> : null}
      <Layer cam={cam}>{p.front}</Layer>
      <BepFront {...p} cam={cam} />
    </g>
  );
};
