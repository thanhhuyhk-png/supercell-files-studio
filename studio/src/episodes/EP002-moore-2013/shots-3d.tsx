import React from 'react';
import { Img, staticFile } from 'remotion';
import { ShotProps } from '../../engine';
import { P, Chu, The, DaiSo, clamp, p01 } from './k';

// Cảnh 3D Blender (tap/EP002-moore-2013/3d/canh3d.py): chuỗi ảnh theo đồng hồ riêng của cảnh, chữ/số đặt lên trên.
// Ảnh: studio/public/EP002-moore-2013/3d/<id>/0001.jpg… (không đưa lên git; dựng lại bằng script).
type F = React.FC<ShotProps>;
export const KHUNG_3D: Record<string, number> = {
  C1: 102, C2: 75, C3: 86, C4: 96, D9: 145, D10: 106, D11: 106, H4: 102, H6: 126, T1: 113, S6: 147, B1: 133, B2: 126, B3: 70,
  C7: 100, C8: 105, C9: 145, F4: 141, F6: 176, F7: 119, F8: 128,
};

const Anh3D: React.FC<{ id: string; t: number }> = ({ id, t }) => {
  const k = Math.min(KHUNG_3D[id], Math.max(1, Math.round(t) + 1));
  return (
    <foreignObject x={0} y={0} width={1920} height={1080}>
      <Img src={staticFile(`EP002-moore-2013/3d/${id}/${String(k).padStart(4, '0')}.jpg`)} style={{ width: 1920, height: 1080, display: 'block' }} />
    </foreignObject>
  );
};

/** Chữ trên cảnh 3D: có dải nền tối mờ phía sau để đọc được cả trên trời sáng sau bão. */
const ChuNen: React.FC<{ x: number; y: number; s: number; c?: string; w?: number; o?: number; children: string }> = ({ x, y, s, c = P.trang, w = 500, o = 1, children }) => {
  const rong = children.length * s * 0.62 + s * 1.4;
  return (
    <g opacity={o}>
      <rect x={x - rong / 2} y={y - s * 1.05} width={rong} height={s * 1.55} rx={s * 0.3} fill={P.toi} opacity={0.62} />
      <Chu x={x} y={y} s={s} font="ui" w={w} c={c}>{children}</Chu>
    </g>
  );
};

const PHU: Record<string, F> = {
  C1: () => null,
  C2: () => <ChuNen x={960} y={1000} s={40} w={700} c={P.amber}>more than 1 mile | 1.6 km wide · over 20 mph | 32 km/h</ChuNen>,
  C3: ({ t }) => <DaiSo t={t - 10} lon="EF5 · 200+ mph" nho="320+ km/h · estimated winds · survey teams" c={P.do} />,
  C4: ({ t }) => <DaiSo t={t - 20} lon="~10 TONS" nho="storage tanks lifted · dropped ~½ mile | 800 m away" />,
  D9: () => <ChuNen x={960} y={1010} s={34} w={500} c={P.trang}>2:56 PM · west of Newcastle</ChuNen>,
  D10: ({ t, len }) => (
    <g transform="translate(960 960)"><rect x={-500} y={-10} width={1000} height={20} fill={P.may} /><rect x={-500} y={-10} width={1000 * clamp(0.44 + 0.56 * p01(t, len))} height={20} fill={P.teal} />
      <Chu x={-500} y={60} s={28} font="ui" a="start" w={400}>2:40 warning</Chu><ChuNen x={-60} y={60} s={28} w={400} c={P.amber}>16 min</ChuNen><Chu x={500} y={60} s={28} font="ui" a="end" w={400} c={P.teal}>36 min · into Moore</Chu></g>
  ),
  D11: ({ f }) => <g><rect x={560} y={60} width={800} height={110} fill={P.toi} opacity={0.75} stroke={P.do} strokeWidth={4} /><Chu x={960} y={135} s={56} font="ui" w={800} c={P.do}>{f / 30 >= 266.1 ? 'TORNADO EMERGENCY · 3:01' : 'becoming violent'}</Chu></g>,
  H4: ({ t }) => <DaiSo t={t - 30} lon="300+ mph" nho="480+ km/h · mobile Doppler radar · inside the tornado" />,
  H6: () => null,
  T1: () => <ChuNen x={960} y={180} s={44} w={500} c={P.trang}>May 8, 2003</ChuNen>,
  S6: ({ t }) => <DaiSo t={t - 20} lon="EF5 DAMAGE" nho="most of the school destroyed · everyone inside survived" c={P.teal} />,
  B1: () => <ChuNen x={960} y={1010} s={30} w={500} c={P.trang}>about 3:20 · the city's only hospital</ChuNen>,
  B2: () => null,
  B3: () => <ChuNen x={960} y={160} s={40} w={500} c={P.trang}>the frame held · no one there lost their life</ChuNen>,
  C7: () => <ChuNen x={960} y={1030} s={34} w={700} c={P.trang}>I-35</ChuNen>,
  C8: () => <ChuNen x={960} y={1010} s={32} w={500} c={P.trang}>3:35 · ~40 minutes · ~14 miles | 23 km</ChuNen>,
  C9: ({ t }) => (
    <g>{[['1,100+', 'buildings destroyed', 0], ['24', 'lives lost', 50], ['~$2 BILLION', 'costliest in Oklahoma at the time', 100]].map(([a, b, d]) => (
      <g key={a as string} opacity={clamp((t - (d as number)) / 10)}><rect x={560} y={130 + (d as number) * 2.8} width={800} height={120} rx={10} fill={P.toi} opacity={0.6} /><The t={t - (d as number)} x={960} y={200 + (d as number) * 2.8} lon={a as string} nho={b as string} s={60} c={P.amber} /></g>
    ))}</g>
  ),
  F4: ({ t }) => <ChuNen x={960} y={120} s={36} w={500} c={P.teal} o={clamp(t / 12)}>reinforced concrete-block walls · more likely to stand</ChuNen>,
  F6: () => <ChuNen x={960} y={120} s={36} w={500} c={P.teal}>properly built · even above ground</ChuNen>,
  F7: () => null,
  F8: () => <ChuNen x={960} y={120} s={34} w={500} c={P.trang}>Newcastle · hollow gaps in the walls</ChuNen>,
};

export const S3D: Record<string, F> = Object.fromEntries(Object.keys(KHUNG_3D).map((id) => {
  const Phu = PHU[id];
  const C: F = (p) => <g><Anh3D id={id} t={p.t} />{React.createElement(Phu, p)}</g>;
  return [id, C];
}));
