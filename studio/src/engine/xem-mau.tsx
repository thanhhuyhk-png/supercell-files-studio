import React from 'react';
import { useCurrentFrame } from 'remotion';
import { ShotFrame } from './episode';
import { Layer, clampCam, type Cam } from './sets2d/cam';
import { HanhLangBack, HanhLangFront, HANH_LANG, hallMark } from './sets2d/hanh-lang';
import { NV, NV_MAIN, type NvLook, type NvName } from './goha-cast';
import { LIGHT, type ExprName, type NvLight } from './goha-nv';
import { Nv2 } from './goha-nv2';
import { AO_CPD, CPD, GradMap, LIGHT_CPD } from './mau-ca-phe-dem';

// Thử tông màu đen · nâu · tím (anh chốt 06/11/2026 là xu hướng chủ đạo năm nay) cho dàn nhân vật A·B và hành lang.
// Không sửa bối cảnh và dàn đã duyệt: hành lang được "gradient map" (độ sáng → dải màu của bảng) qua bộ lọc SVG;
// áo nhân vật đổi bằng bản sao NvLook. Bảng 2 (Cà phê đêm, anh chọn) nay là mau-ca-phe-dem.tsx. Mỗi vai chính giữ một màu nhận diện riêng để nhìn bóng màu vẫn biết ai.
// Composition XemMau: khung = bảng × 2 + trang (0 hành lang, 1 dàn); bảng 0 là bản đang duyệt.
//   npx remotion render src/index.ts XemMau out/lie-shrink/mau/khung --sequence --image-format=jpeg

type Bang = {
  ten: string;
  /** dải gradient map từ tối tới sáng (5 nấc) cho bối cảnh; null = giữ màu gốc */
  dai: string[] | null;
  /** giữ lại bao nhiêu màu gốc của bối cảnh (0..1) */
  goc: number;
  /** nén độ sáng trước khi ánh xạ (> 1 = tối hơn): hành lang gốc rất sáng, không nén thì ra hồng phấn */
  gamma: number;
  nen: [string, string, string]; // trang dàn: trên, dưới, sàn
  den: NvLight;
  ao: Partial<Record<NvName, Partial<NvLook>>>;
};

const BANG: Bang[] = [
  {
    ten: 'Đang duyệt (kem · mù tạt · cam)',
    dai: null,
    goc: 1,
    gamma: 1,
    nen: ['#F6EEDF', '#E9D8BE', '#D4C0A2'],
    den: { ...LIGHT.day, from: 1 },
    ao: {},
  },
  {
    ten: '1 · Mận chín: đen nâu, tím mận, kem',
    dai: ['#120C14', '#3A2420', '#5E3A62', '#A47C9C', '#F2E2CC'],
    goc: 0.12,
    gamma: 1.9,
    nen: ['#3A2A3A', '#24171F', '#1A1016'],
    den: { from: 1, shade: 0.6, shadeTint: '#2A1430', rim: '#FFD3A0', rimO: 0.95, tint: '#7A4A7A', tintO: 0.06, edge: 3, edgeC: '#FFC890' },
    ao: {
      you: { top: '#C98A3A', trim: '#F4DDB0', bottom: '#2A2230', shoe: '#EDE2D2' },
      friend: { top: '#6E3E6A', trim: '#E2B6D2', bottom: '#241C24', shoe: '#B8705A' },
      coach: { top: '#7A2430', trim: '#EAD6C8', bottom: '#1E1A20', shoe: '#E6DED6', acc: '#2A1E2A' },
      mom: { top: '#8C6A7E', trim: '#EADCCB', bottom: '#2E2430', shoe: '#5A3E32', apron: '#E8D8C4' },
    },
  },
  {
    ten: '2 · Cà phê đêm: nâu espresso, mocha, tím bụi (anh chọn)',
    dai: CPD.dai,
    goc: CPD.goc,
    gamma: CPD.gamma,
    nen: CPD.nen,
    den: { ...LIGHT_CPD, from: 1 },
    ao: AO_CPD,
  },
  {
    ten: '3 · Đêm tím: đen tím, cà tím, hổ phách',
    dai: ['#0C0A12', '#24182E', '#4A2E52', '#8A5A6E', '#F0C89A'],
    goc: 0.1,
    gamma: 2.4,
    nen: ['#2E2238', '#1A1222', '#110C16'],
    den: { from: 1, shade: 0.65, shadeTint: '#1E1030', rim: '#FFC27A', rimO: 1, tint: '#5A3A7A', tintO: 0.08, edge: 4, edgeC: '#FFB86A', halo: '#FFB45E', haloO: 0.12 },
    ao: {
      you: { top: '#E0A040', trim: '#FFF0CC', bottom: '#241C2E', shoe: '#EEE6F0' },
      friend: { top: '#6A4488', trim: '#D8BCEC', bottom: '#18121E', shoe: '#B86A6A' },
      coach: { top: '#8A2E2E', trim: '#F0DCD0', bottom: '#1A1420', shoe: '#E4DEE8', acc: '#24182E' },
      mom: { top: '#6E5468', trim: '#E8D6DC', bottom: '#2A2030', shoe: '#4E3638', apron: '#E2D2D8' },
    },
  },
];

const FONT = 'Be Vietnam Pro, sans-serif';
const lookOf = (b: Bang, ai: NvName): NvLook => ({ ...NV[ai], ...(b.ao[ai] ?? {}) });

const GradMapBang: React.FC<{ id: string; b: Bang }> = ({ id, b }) => (b.dai ? <GradMap id={id} dai={b.dai} gamma={b.gamma} goc={b.goc} /> : null);

const Nhan: React.FC<{ chu: string; sang: boolean }> = ({ chu, sang }) => (
  <g>
    <rect x={30} y={24} width={chu.length * 17 + 50} height={58} rx={12} fill={sang ? '#1A1430' : '#000000'} opacity={0.6} />
    <text x={52} y={64} fontFamily={FONT} fontWeight={700} fontSize={30} fill="#FFF3DE">{chu}</text>
  </g>
);

const TrangHanhLang: React.FC<{ b: Bang; id: string }> = ({ b, id }) => {
  const mY = hallMark(0.4, 0.76);
  const mF = hallMark(0.6, 0.76);
  const mC = hallMark(0.8, 0.6);
  const mM = hallMark(0.18, 0.56);
  const z = 4.0 / mY.k;
  const cam: Cam = clampCam({ x: (mY.x + mF.x) / 2 + 10, y: mY.y - 455 / z, z }, HANH_LANG.bounds);
  const loc = b.dai ? `url(#${id})` : undefined;
  const t = 60;
  const l = b.den;
  return (
    <g>
      <defs>
        <GradMapBang id={id} b={b} />
      </defs>
      <g filter={loc}>
        <HanhLangBack cam={cam} t={t} />
      </g>
      <Layer cam={cam}>
        <Nv2 who={lookOf(b, 'mom')} x={mM.x} floor={mM.y} pxPerCm={mM.k} face="tender" yaw={0.3} light={l} t={t} zoom={z} />
        <Nv2 who={lookOf(b, 'coach')} x={mC.x} floor={mC.y} pxPerCm={mC.k} face="doubt" body="handsHips" yaw={0.4} facing={-1} light={l} t={t} zoom={z} />
        <Nv2 who={lookOf(b, 'you')} x={mY.x} floor={mY.y} pxPerCm={mY.k} face="worried" body="clasp" yaw={0.4} light={l} t={t} zoom={z} />
        <Nv2 who={lookOf(b, 'friend')} x={mF.x} floor={mF.y} pxPerCm={mF.k} face="happy" yaw={0.4} facing={-1} light={l} t={t} zoom={z} talk={0.3} />
      </Layer>
      <g filter={loc}>
        <HanhLangFront cam={cam} t={t} noFg />
      </g>
      <Nhan chu={`${b.ten} · hành lang`} sang={!b.dai} />
    </g>
  );
};

const TrangDan: React.FC<{ b: Bang; id: string }> = ({ b, id }) => {
  const san = 950;
  const k = 4.0;
  const xs = [380, 780, 1180, 1580];
  const mat: ExprName[] = ['smile', 'tender', 'happy', 'doubt'];
  return (
    <g>
      <defs>
        <linearGradient id={`${id}n`} x1={0} y1={0} x2={0} y2={1}>
          <stop offset={0} stopColor={b.nen[0]} />
          <stop offset={1} stopColor={b.nen[1]} />
        </linearGradient>
      </defs>
      <rect width={1920} height={1080} fill={`url(#${id}n)`} />
      <rect y={san} width={1920} height={130} fill={b.nen[2]} />
      {NV_MAIN.map((ai, i) => (
        <Nv2 key={ai} who={lookOf(b, ai)} x={xs[i]} floor={san} pxPerCm={k} face={mat[i]} yaw={0.35} facing={i < 2 ? 1 : -1} light={b.den} t={40 + i * 17} />
      ))}
      {NV_MAIN.map((ai, i) => (
        <g key={ai}>
          <rect x={xs[i] - 70} y={san + 70} width={140} height={22} rx={6} fill={lookOf(b, ai).top} />
          <text x={xs[i]} y={san + 54} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={24} fill={b.dai ? '#F2E2CC' : '#2A1E2E'}>{NV[ai].label}</text>
        </g>
      ))}
      <Nhan chu={`${b.ten} · dàn chính`} sang={!b.dai} />
    </g>
  );
};

export const XemMau: React.FC = () => {
  const f = useCurrentFrame();
  const b = BANG[Math.min(BANG.length - 1, Math.floor(f / 2))];
  const id = `gm${Math.floor(f / 2)}`;
  return <ShotFrame>{f % 2 === 0 ? <TrangHanhLang b={b} id={id} /> : <TrangDan b={b} id={id} />}</ShotFrame>;
};
