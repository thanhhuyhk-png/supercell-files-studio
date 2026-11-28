import React from 'react';
import { rnd } from '../anim';
import { Dust } from '../light';
import { WIDE, Layer, Through, Mark, SetProps, dofCss, Cam } from './cam';
import { Bloom, Pool, Mist, Vignette, LinGrad, LampLight, Specks, SoftShadow } from './atmo';

// Phòng khách ban đêm (S36–S37): tối mà không đen. Tường chàm tím, cửa sổ đêm xanh có phố xa lấm tấm đèn, ghế sofa
// xanh ngọc đậm với gối san hô, đèn sàn ấm bên trái tạo một vũng sáng lớn, TV tắt trên kệ bên phải (mặt kính phản
// chiếu đèn), kệ sách, khung ảnh, cây, thảm. Người ngủ trên sofa: mặt nệm ở cm 45 của marks.sofa; tay vịn che
// chân (lớp che SofaArm). k = 2,4 px/cm, sàn y 940.

const K = 2.4;
export const PHONG_KHACH = {
  k: K,
  bounds: { x0: -320, x1: 2240, y0: -200, y1: 1280 },
  floorY: 940,
  marks: {
    /** giữa sofa: chân sofa; mặt nệm ở cmY(sofa, 45), lưng tựa tới cm 90 */
    sofa: { x: 900, y: 940, k: K } as Mark,
    /** mẹ đứng cạnh sofa, phía đèn sàn */
    mom: { x: 470, y: 960, k: K } as Mark,
  },
  sofa: { x0: 560, x1: 1240, seatCm: 45, backCm: 90 },
};

export const PhongKhachBack: React.FC<SetProps & { lamp?: number }> = ({ cam = WIDE, t, id = 'pk', dofK = 1, lamp = 1 }) => {
  const F = PHONG_KHACH.floorY;
  const S = PHONG_KHACH.sofa;
  const seat = F - S.seatCm * K;
  const back = F - S.backCm * K;
  return (
    <g style={dofCss(cam, dofK)}>
      <Layer cam={cam}>
        <defs>
          <LinGrad id={`${id}w`} stops={[[0, '#3A3C86'], [1, '#5A4E9E']]} />
          <LinGrad id={`${id}f`} stops={[[0, '#4A3E86'], [1, '#382E70']]} />
          <LinGrad id={`${id}sky`} stops={[[0, '#14205E'], [1, '#3E56A8']]} />
          <clipPath id={`${id}win`}>
            <rect x={1340} y={170} width={420} height={420} rx={6} />
          </clipPath>
        </defs>
        <rect x={-320} y={-200} width={2560} height={F + 200} fill={`url(#${id}w)`} />
        <rect x={-320} y={F} width={2560} height={400} fill={`url(#${id}f)`} />
        {/* giấy dán tường sọc mảnh */}
        {Array.from({ length: 36 }).map((_, i) => (
          <rect key={i} x={-320 + i * 72} y={-200} width={3} height={F + 200 - 140} fill="#6A60B0" opacity={0.35} />
        ))}
        <rect x={-320} y={F - 140} width={2560} height={10} fill="#7A70C0" />
        <rect x={-320} y={F - 130} width={2560} height={130} fill="#4A428E" />
        {/* cửa sổ đêm: trăng non, phố xa */}
        <g clipPath={`url(#${id}win)`}>
          <Through cam={cam} p={0.3}>
            <rect x={1280} y={120} width={540} height={520} fill={`url(#${id}sky)`} />
            <Specks seed={9} n={30} x0={1340} y0={180} w={420} h={220} c="#E6EEFF" t={t} r={1.6} />
            <circle cx={1680} cy={250} r={24} fill="#FFF3D6" />
            <circle cx={1692} cy={242} r={22} fill="#26387E" />
            {Array.from({ length: 9 }).map((_, i) => (
              <rect key={i} x={1320 + i * 52} y={460 - rnd(11, i) * 120} width={48} height={200 + rnd(11, i) * 120} fill="#1E2A66" />
            ))}
            {Array.from({ length: 26 }).map((_, i) => (
              <rect key={`w${i}`} x={1330 + rnd(12, i) * 430} y={400 + rnd(13, i) * 160} width={8} height={10} fill="#FFC870" opacity={0.8} />
            ))}
          </Through>
        </g>
        <rect x={1330} y={160} width={440} height={440} rx={10} fill="none" stroke="#8A86D0" strokeWidth={14} />
        <path d="M 1550 166 L 1550 594 M 1336 380 L 1764 380" stroke="#8A86D0" strokeWidth={8} />
        <path d="M 1300 140 Q 1320 400 1290 650 L 1350 650 Q 1360 400 1340 140 Z M 1800 140 Q 1780 400 1810 650 L 1750 650 Q 1740 400 1760 140 Z" fill="#C0607E" />
        {/* kệ sách bên trái */}
        <rect x={-220} y={220} width={320} height={F - 220} rx={8} fill="#6A4E8E" />
        {[300, 440, 580, 720].map((y, i) => (
          <g key={y}>
            <rect x={-210} y={y} width={300} height={12} fill="#8A6AAE" />
            {Array.from({ length: 8 }).map((_, j) => {
              const h = 70 + rnd(i + 20, j) * 40;
              return <rect key={j} x={-200 + j * 34 + (j > 5 ? 8 : 0)} y={y - h} width={28} height={h} rx={3} fill={['#F2B632', '#E0607A', '#3EA6A0', '#9AD7FF', '#FF9A6A', '#B8A0E8'][(i + j) % 6]} opacity={0.9} />;
            })}
          </g>
        ))}
        {/* khung ảnh trên sofa */}
        {[[700, 300, 150, 110], [880, 270, 110, 150], [1030, 310, 140, 100]].map(([x, y, w, h], i) => (
          <g key={i}>
            <rect x={x} y={y} width={w} height={h} rx={6} fill="#C9A0D8" />
            <rect x={x + 10} y={y + 10} width={w - 20} height={h - 20} fill={['#FFC8A0', '#9AD7FF', '#FFE07A'][i]} opacity={0.85} />
          </g>
        ))}
        {/* đèn sàn bên trái sofa */}
        <rect x={398} y={420} width={8} height={F - 420} fill="#2A2460" />
        <ellipse cx={402} cy={F} rx={50} ry={10} fill="#2A2460" />
        <path d="M 340 430 L 464 430 L 440 340 L 364 340 Z" fill="#FFD58A" />
        <g style={{ mixBlendMode: 'screen' }}>
          <LampLight id={`${id}lamp`} x={402} y={460} rx={760 * (0.6 + 0.4 * lamp)} ry={620 * (0.6 + 0.4 * lamp)} hue="warm" o={0.85 * lamp} />
          <LampLight id={`${id}tv`} x={1560} y={720} rx={380} ry={240} hue="cool" o={0.35} />
          <LampLight id={`${id}moon`} x={1550} y={380} rx={420} ry={380} hue="cool" o={0.35} />
        </g>
        <Bloom id={`${id}lb`} x={402} y={420} r={160} c="#FFE0A0" o={0.85 * lamp} />
        {/* thảm tròn */}
        <ellipse cx={900} cy={F + 120} rx={720} ry={110} fill="#C0607E" opacity={0.85} />
        <ellipse cx={900} cy={F + 120} rx={600} ry={86} fill="none" stroke="#F2B632" strokeWidth={6} opacity={0.6} />
        {/* sofa: lưng, nệm, gối */}
        <SoftShadow x={(S.x0 + S.x1) / 2} y={F + 4} rx={(S.x1 - S.x0) * 0.55} c="#1E1650" o={0.5} />
        <rect x={S.x0} y={back} width={S.x1 - S.x0} height={seat - back + 30} rx={36} fill="#2F7590" />
        <rect x={S.x0 + 10} y={back + 8} width={S.x1 - S.x0 - 20} height={14} rx={7} fill="#5EAAC0" opacity={0.6} />
        {[0, 1, 2].map((i) => (
          <rect key={i} x={S.x0 + 60 + i * ((S.x1 - S.x0 - 120) / 3)} y={seat - 18} width={(S.x1 - S.x0 - 120) / 3 - 6} height={46} rx={16} fill="#3A86A2" />
        ))}
        <rect x={S.x0 + 40} y={seat + 26} width={S.x1 - S.x0 - 80} height={F - seat - 46} rx={10} fill="#255E76" />
        {[S.x0 + 70, S.x1 - 80].map((x) => (
          <rect key={x} x={x} y={F - 22} width={14} height={22} fill="#1E1650" />
        ))}
        <rect x={S.x0 + 70} y={back + 30} width={110} height={90} rx={24} fill="#FF8A6A" transform={`rotate(-8 ${S.x0 + 125} ${back + 75})`} />
        <rect x={S.x1 - 190} y={back + 34} width={110} height={88} rx={24} fill="#F2B632" transform={`rotate(7 ${S.x1 - 135} ${back + 78})`} />
        {/* bàn nhỏ cạnh sofa có cốc */}
        <rect x={1280} y={F - 130} width={120} height={14} rx={6} fill="#8A6AAE" />
        <rect x={1334} y={F - 116} width={12} height={116} fill="#6A4E8E" />
        <rect x={1300} y={F - 168} width={30} height={38} rx={6} fill="#E0607A" />
        {/* kệ TV và TV tắt */}
        <rect x={1420} y={F - 150} width={460} height={150} rx={10} fill="#6A4E8E" />
        <rect x={1440} y={F - 130} width={200} height={110} rx={6} fill="#7A5E9E" />
        <rect x={1660} y={F - 130} width={200} height={110} rx={6} fill="#7A5E9E" />
        <rect x={1460} y={F - 420} width={400} height={250} rx={12} fill="#1E1C4E" />
        <rect x={1472} y={F - 408} width={376} height={226} rx={6} fill="#262A66" />
        <path d={`M 1490 ${F - 400} L 1580 ${F - 400} L 1500 ${F - 196} L 1480 ${F - 196} Z`} fill="#8A86D8" opacity={0.25} />
        <rect x={1640} y={F - 170} width={40} height={20} fill="#1E1C4E" />
        {/* cây lớn góc phải */}
        <rect x={1930} y={F - 110} width={110} height={110} rx={16} fill="#E0607A" />
        {[-2, -1, 0, 1, 2].map((k) => (
          <ellipse key={k} cx={1985 + k * 34} cy={F - 260 + Math.abs(k) * 30} rx={30} ry={100} transform={`rotate(${k * 18} 1985 ${F - 110})`} fill="#3E8A7A" />
        ))}
        <Pool id={`${id}fp`} x={520} y={F + 70} rx={620} ry={120} c="#FFC870" o={0.5 * lamp} />
      </Layer>
    </g>
  );
};

/** Lớp che: tay vịn sofa hai đầu (vẽ sau người nằm để che chân và đầu gối). */
export const SofaArm: React.FC<{ cam?: Cam }> = ({ cam = WIDE }) => {
  const F = PHONG_KHACH.floorY;
  const S = PHONG_KHACH.sofa;
  const top = F - 62 * K;
  return (
    <Layer cam={cam}>
      {[S.x0 - 30, S.x1 - 50].map((x) => (
        <g key={x}>
          <rect x={x} y={top} width={80} height={F - top - 16} rx={30} fill="#2F7590" />
          <rect x={x + 8} y={top + 6} width={64} height={12} rx={6} fill="#5EAAC0" opacity={0.6} />
        </g>
      ))}
    </Layer>
  );
};

export const PhongKhachFront: React.FC<SetProps & { lamp?: number }> = ({ cam = WIDE, t, id = 'pk', noFg, vig = 0.28, lamp = 1 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.45}>
        <g filter="url(#blur10)">
          {/* bàn trà sát máy có bát kẹo và điều khiển TV */}
          <rect x={300} y={1080} width={1300} height={60} rx={24} fill="#8A6AAE" />
          <rect x={360} y={1140} width={1180} height={200} fill="#6A4E8E" />
          <ellipse cx={800} cy={1060} rx={120} ry={34} fill="#F2B632" />
          <rect x={1100} y={1050} width={160} height={30} rx={10} fill="#2A2460" />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={43} x0={150} y0={300} w={600} h={600} n={28} o={0.6 * lamp} />
      <Mist id={`${id}m`} y={860} h={280} c="#8A80D8" o={0.2} />
    </Layer>
    <Vignette id={`${id}vig`} o={vig} c="#1A1248" />
  </g>
);

/** Cả phòng khách: hậu → children (người nằm/ngồi trên sofa) → tay vịn → front → tiền và khí. */
export const PhongKhach: React.FC<SetProps & { lamp?: number; arms?: boolean }> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <PhongKhachBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      {p.arms !== false ? <SofaArm cam={cam} /> : null}
      <Layer cam={cam}>{p.front}</Layer>
      <PhongKhachFront {...p} cam={cam} />
    </g>
  );
};
