import React from 'react';
import { Dust } from '../light';
import { WIDE, Layer, Through, Mark, SetProps, dofCss, cmY } from './cam';
import { Bloom, Pool, Beam, Mist, Vignette, LinGrad, LampLight, SoftShadow } from './atmo';

// Phòng y tế trường, nhìn chính diện. Tường xanh bạc hà, cửa sổ nắng, giường bệnh có rèm hồng, tủ thuốc kính, bảng
// thị lực, bàn có đèn bàn ấm (S11), và THƯỚC ĐO CHIỀU CAO gắn tường có vạch cm thật: vạch ở đúng cmY(MEASURE, cm),
// nên người đứng ở marks.measure có đỉnh đầu chạm đúng số trên thước. `headCm` đặt con trượt đo trên đầu.
// k = 2,6 px/cm ở zoom 1 (sàn y 960). Cận vào thước: frameOn(marks.measure, cm, 'close').

const K = 2.6;
const MEASURE: Mark = { x: 1060, y: 960, k: K };
export const PHONG_Y_TE = {
  k: K,
  bounds: { x0: -320, x1: 2240, y0: -200, y1: 1280 },
  floorY: 960,
  marks: {
    /** đứng sát thước đo, lưng vào tường */
    measure: MEASURE,
    /** cạnh bàn y tá */
    desk: { x: 1560, y: 980, k: K } as Mark,
    /** cạnh giường */
    bed: { x: 520, y: 980, k: K } as Mark,
  },
  /** cột thước: x mép trái, rộng; vạch đọc theo cmY(marks.measure, cm) */
  ruler: { x: 1150, w: 84, from: 100, to: 200 },
};

export type PhongYTeProps = SetProps & { headCm?: number; lamp?: number };

export const PhongYTeBack: React.FC<PhongYTeProps> = ({ cam = WIDE, t, id = 'yt', dofK = 0, headCm, lamp = 1 }) => {
  const F = PHONG_Y_TE.floorY;
  const R = PHONG_Y_TE.ruler;
  const ticks: React.ReactNode[] = [];
  for (let cm = R.from; cm <= R.to; cm++) {
    const y = cmY(MEASURE, cm);
    const big = cm % 10 === 0;
    const mid = cm % 5 === 0;
    ticks.push(<rect key={cm} x={R.x + 4} y={y - (big ? 1.5 : 0.8)} width={big ? 26 : mid ? 18 : 11} height={big ? 3 : 1.6} fill="#2E4A6A" />);
    if (big) {
      ticks.push(
        <text key={`n${cm}`} x={R.x + R.w - 6} y={y + 6} textAnchor="end" fontFamily="IBM Plex Mono" fontSize={17} fill="#2E4A6A">
          {cm}
        </text>,
      );
    }
  }
  const slider = headCm !== undefined ? cmY(MEASURE, headCm) : cmY(MEASURE, 190);
  return (
    <g style={dofCss(cam, dofK)}>
      <Layer cam={cam}>
        <defs>
          <LinGrad id={`${id}w`} stops={[[0, '#D2F0E6'], [1, '#A8DDD0']]} />
          <LinGrad id={`${id}f`} stops={[[0, '#9ACBD6'], [1, '#B8DDE6']]} />
          <LinGrad id={`${id}sky`} stops={[[0, '#8ED0F2'], [1, '#E8F8FF']]} />
          <clipPath id={`${id}win`}>
            <rect x={260} y={210} width={420} height={330} rx={6} />
          </clipPath>
        </defs>
        <rect x={-320} y={-200} width={2560} height={F + 200} fill={`url(#${id}w)`} />
        <rect x={-320} y={F} width={2560} height={400} fill={`url(#${id}f)`} />
        {Array.from({ length: 10 }).map((_, i) => (
          <rect key={i} x={-320} y={F + 10 + Math.pow(i / 9, 1.5) * 300} width={2560} height={2} fill="#7AB4C4" opacity={0.5} />
        ))}
        {/* ốp chân tường trắng, viền xanh */}
        <rect x={-320} y={F - 120} width={2560} height={120} fill="#F4FBF8" />
        <rect x={-320} y={F - 124} width={2560} height={8} fill="#5EC0B0" />
        {/* cửa sổ có rèm lá sách */}
        <g clipPath={`url(#${id}win)`}>
          <Through cam={cam} p={0.35}>
            <rect x={200} y={180} width={540} height={400} fill={`url(#${id}sky)`} />
            <circle cx={360} cy={460} r={110} fill="#7CC07A" />
            <circle cx={560} cy={480} r={130} fill="#5FAE7A" />
          </Through>
          {Array.from({ length: 7 }).map((_, i) => (
            <rect key={i} x={260} y={214 + i * 30} width={420} height={12} fill="#FFFFFF" opacity={0.85} />
          ))}
        </g>
        <rect x={250} y={200} width={440} height={350} rx={10} fill="none" stroke="#FFFFFF" strokeWidth={14} />
        <rect x={236} y={544} width={468} height={18} rx={6} fill="#FFFFFF" />
        {/* giường bệnh và rèm hồng */}
        <path d="M 60 -200 L 60 120" stroke="#9AB0C0" strokeWidth={6} />
        <path d={`M 40 120 Q 80 ${300} 50 ${F - 80} L 200 ${F - 80} Q 170 300 200 120 Z`} fill="#FFB8C0" />
        <path d="M 60 130 L 80 820 M 130 130 L 140 820" stroke="#FF9AA8" strokeWidth={6} opacity={0.7} />
        <rect x={210} y={760} width={520} height={60} rx={20} fill="#FFFFFF" />
        <rect x={230} y={724} width={160} height={50} rx={22} fill="#E8F4FF" />
        <rect x={400} y={760} width={330} height={40} rx={14} fill="#9AD7FF" />
        <rect x={210} y={820} width={520} height={20} rx={6} fill="#C9D6E0" />
        {[230, 700].map((x) => (
          <rect key={x} x={x} y={840} width={12} height={F - 840} fill="#9AB0C0" />
        ))}
        {/* bảng thị lực */}
        <rect x={800} y={230} width={170} height={250} rx={8} fill="#FFFFFF" />
        {['E', 'F P', 'T O Z', 'L P E D', 'P E C F D'].map((r, i) => (
          <text key={i} x={885} y={290 + i * 40} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={44 - i * 7} fill={i === 0 ? '#E8443A' : '#2E4A6A'}>
            {r}
          </text>
        ))}
        {/* thước đo chiều cao gắn tường */}
        <rect x={R.x} y={cmY(MEASURE, R.to) - 20} width={R.w} height={cmY(MEASURE, R.from) - cmY(MEASURE, R.to) + 40} rx={8} fill="#FFF6E0" />
        <rect x={R.x} y={cmY(MEASURE, R.to) - 20} width={8} height={cmY(MEASURE, R.from) - cmY(MEASURE, R.to) + 40} fill="#F2B632" />
        {ticks}
        <rect x={R.x - 4} y={cmY(MEASURE, R.from) + 20} width={R.w + 8} height={F - cmY(MEASURE, R.from) - 20} rx={4} fill="#E8DCC0" />
        {/* con trượt đo trên đầu */}
        <rect x={R.x - 150} y={slider - 6} width={R.w + 150} height={12} rx={6} fill="#3E8EE0" />
        <rect x={R.x - 6} y={slider - 18} width={R.w + 12} height={36} rx={8} fill="#2E6EB8" />
        {/* áp phích rửa tay, móc áo có ba lô, thảm xanh ngọc trước thước */}
        <rect x={560} y={600} width={150} height={120} rx={8} fill="#FFE07A" />
        <circle cx={610} cy={652} r={26} fill="#5EC0E8" />
        <path d="M 640 640 q 20 -20 40 0 q -20 20 -40 0" fill="#FF8A8A" />
        <rect x={580} y={692} width={110} height={10} rx={5} fill="#E5884C" />
        <path d="M 860 500 l 0 20 q 0 10 10 10" stroke="#3A4A6A" strokeWidth={6} fill="none" strokeLinecap="round" />
        <rect x={830} y={528} width={70} height={100} rx={20} fill="#E8443A" />
        <rect x={842} y={570} width={46} height={30} rx={8} fill="#FF6A5A" />
        <ellipse cx={1080} cy={F + 26} rx={180} ry={26} fill="#3EA6A0" opacity={0.85} />
        {/* tủ thuốc kính */}
        <rect x={1300} y={240} width={260} height={360} rx={10} fill="#FFFFFF" />
        <rect x={1316} y={256} width={228} height={328} rx={6} fill="#CFEFF6" />
        {[340, 430, 520].map((y) => (
          <rect key={y} x={1316} y={y} width={228} height={8} fill="#FFFFFF" />
        ))}
        {[[1340, 340, '#E8443A'], [1390, 340, '#F2B632'], [1450, 340, '#3EA6A0'], [1350, 430, '#9AD7FF'], [1420, 430, '#FF9AA8'], [1490, 430, '#F2B632'], [1360, 520, '#3E8EE0'], [1460, 520, '#E8443A']].map(([x, y, c], i) => (
          <rect key={i} x={x as number} y={(y as number) - 50} width={34} height={50} rx={8} fill={c as string} />
        ))}
        <path d="M 1430 210 l 0 -50 M 1405 185 l 50 0" stroke="#E8443A" strokeWidth={18} strokeLinecap="round" />
        {/* bàn y tá: đèn bàn, sổ, cây */}
        <rect x={1420} y={760} width={500} height={24} rx={8} fill="#F4C58A" />
        <rect x={1440} y={784} width={460} height={F - 784} fill="#E8A866" />
        <rect x={1460} y={800} width={200} height={70} rx={6} fill="#F4C58A" />
        <rect x={1680} y={800} width={200} height={70} rx={6} fill="#F4C58A" />
        <path d="M 1820 760 L 1800 640 L 1740 600" stroke="#3A4A6A" strokeWidth={8} fill="none" strokeLinecap="round" />
        <path d="M 1700 570 L 1790 590 L 1760 640 L 1690 620 Z" fill="#E8443A" />
        <rect x={1500} y={740} width={110} height={20} rx={4} fill="#3E8EE0" />
        <rect x={1640} y={720} width={40} height={40} rx={8} fill="#FFFFFF" />
        <rect x={1860} y={700} width={40} height={60} rx={8} fill="#E5884C" />
        {[-1, 0, 1].map((k) => (
          <ellipse key={k} cx={1880 + k * 14} cy={680} rx={11} ry={26} transform={`rotate(${k * 22} ${1880} 700)`} fill="#4CA86A" />
        ))}
        <SoftShadow x={1660} y={F + 4} rx={300} c="#4A7A8A" o={0.35} />
        <SoftShadow x={470} y={F + 4} rx={300} c="#4A7A8A" o={0.3} />
        {/* ánh sáng: nắng cửa sổ, đèn bàn ấm */}
        <Beam id={`${id}sb`} points="260,220 680,220 1100,1280 300,1280" c="#FFFBEA" o={0.35} />
        <g style={{ mixBlendMode: 'screen' }}>
          <LampLight id={`${id}win`} x={470} y={380} rx={520} ry={420} hue="sun" o={0.5} />
          <LampLight id={`${id}lamp`} x={1730} y={680} rx={420 * lamp} ry={300 * lamp} hue="warm" o={0.75 * lamp} />
        </g>
        <Bloom id={`${id}lb`} x={1735} y={630} r={90} c="#FFE0A0" o={0.8 * lamp} />
        <Pool id={`${id}fp`} x={900} y={1060} rx={700} ry={140} c="#FFFBEA" o={0.35} />
      </Layer>
    </g>
  );
};

export const PhongYTeFront: React.FC<PhongYTeProps> = ({ cam = WIDE, t, id = 'yt', noFg, vig = 0.22 }) => (
  <g>
    {!noFg ? (
      <Layer cam={cam} p={1.45}>
        <g filter="url(#blur10)">
          {/* xe đẩy y tế và bình nước sát máy */}
          <rect x={-340} y={880} width={400} height={30} rx={10} fill="#C9D6E0" />
          <rect x={-300} y={760} width={120} height={120} rx={16} fill="#FFFFFF" />
          <rect x={-150} y={800} width={80} height={80} rx={12} fill="#FFB8C0" />
          <rect x={2060} y={-200} width={240} height={1500} fill="#BFE8DC" />
        </g>
      </Layer>
    ) : null}
    <Layer cam={cam}>
      <Dust t={t} seed={23} x0={260} y0={240} w={700} h={700} n={30} o={0.6} />
      <Mist id={`${id}m`} y={860} h={260} c="#E8FFF8" o={0.2} />
    </Layer>
    <Vignette id={`${id}vig`} o={vig} c="#2A5A6A" />
  </g>
);

export const PhongYTe: React.FC<PhongYTeProps> = (p) => {
  const cam = p.cam ?? WIDE;
  return (
    <g>
      <PhongYTeBack {...p} cam={cam} />
      <Layer cam={cam}>{p.children}</Layer>
      <Layer cam={cam}>{p.front}</Layer>
      <PhongYTeFront {...p} cam={cam} />
    </g>
  );
};
