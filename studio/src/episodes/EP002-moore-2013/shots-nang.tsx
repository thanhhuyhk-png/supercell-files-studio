import React from 'react';
import { ShotProps, camT } from '../../engine';
import { P, Chu, BANG, ManHinh, NapHam, PhongBeTong, DongDo, DongBang, DaiSo, Truong, BenhVienThap, NhaThuocDia, Xe, BongNguoi, Mua, clamp, kf, p01 } from './k';
import { Quang, TiaSang, BuiBay, TienCanhMo, Phong, KhungTienCanh, Vet, DoiXa } from './k2';
import { SuongLop } from '../../thu-vien-2d/hieu-ung';
import { LayNet } from '../../thu-vien-2d/dung-phim';
import { Cay } from '../../thu-vien-2d/pho';

// Bản nâng (2026-11-28): vẽ lại các cảnh phẳng theo công thức hình — nguồn sáng thật, tiền cảnh mờ, vân bề mặt, bụi/mưa.
type F = React.FC<ShotProps>;
const TROI_BAO = '#5E7478';

/** Phòng điều hành NWS: màn hình phát sáng, cửa sổ bão phía sau, bàn tiền cảnh mờ. */
const PhongNWS: React.FC<{ t: number; dong: string[]; crt?: boolean; c?: string; troi?: string }> = ({ t, dong, crt = false, c = P.amber, troi = TROI_BAO }) => (
  <g>
    <Phong t={t} tuong="#26302F" san="#2C2A26" cuaSo={[{ x: 120, y: 120, w: 360, h: 420 }, { x: 1440, y: 120, w: 360, h: 420 }]} denTran={[960]} denO={0.35} troi={troi} yTuong={780} />
    <ManHinh t={t} x={960} y={460} s={0.72} dong={dong} crt={crt} c={c} />
    <Quang x={960} y={470} r={620} mau={c} o={0.45} />
    <rect x={500} y={760} width={920} height={40} fill="#3A3028" /><rect x={500} y={800} width={920} height={300} fill="#1A1612" />
    <Quang x={960} y={790} r={420} mau={c} o={0.25} />
    <BuiBay t={t} n={26} x0={500} x1={1420} y0={200} y1={760} mau={c} o={0.35} />
    <TienCanhMo mo={12}><rect x={1500} y={700} width={420} height={420} rx={30} fill="#0E1214" /><circle cx={260} cy={930} r={120} fill="#0E1214" /></TienCanhMo>
  </g>
);

export const NANG: Record<string, F> = {
  M1: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#02060A" />
      <Quang x={960} y={560} r={700} mau={P.teal} o={0.35 + 0.08 * Math.sin(t / 7)} />
      {/* kính có mưa: đồng hồ nhìn qua ô kính ướt */}
      {Array.from({ length: 40 }, (_, i) => { const y = (t * 9 + i * 97) % 1200 - 100; const x = (i * 211) % 1920; return <line key={i} x1={x} y1={y} x2={x - 4} y2={y + 40 + (i % 3) * 20} stroke="#9FD8D2" strokeWidth={2} opacity={0.18} />; })}
      <Chu x={960} y={430} s={44} font="ui" w={400} c={P.mo} o={clamp(t / 10)}>MONDAY · MAY 20, 2013</Chu>
      <Chu x={960} y={640} s={220} font="ui" w={300} c={P.teal} o={clamp((t - 20) / 8)}>3:01</Chu>
      <Chu x={960} y={720} s={40} font="ui" w={400} c={P.mo} o={clamp((t - 30) / 10)}>PM · CDT</Chu>
      <rect y={760} width={1920} height={6} fill={P.teal} opacity={0.15} />
      <rect width={1920} height={1080} fill={P.teal} opacity={0.02 * p01(t, len)} />
    </g>
  ),
  H3: ({ t }) => <PhongNWS t={t} crt c="#7CF2A8" troi="#4A5A50" dong={['TORNADO EMERGENCY', 'MAY 3, 1999', 'NWS NORMAN']} />,
  T3: ({ t }) => <PhongNWS t={t} dong={['TORNADO EMERGENCY', 'MAY 8, 2003 · 5:17 PM', 'NWS NORMAN']} />,
  D3: ({ t }) => (
    <g><Phong t={t} tuong="#5A4A3A" san="#3E342A" cuaSo={[{ x: 1300, y: 130, w: 480, h: 420 }]} denTran={[500]} denO={0.6} troi="#9AB4C4" mua={false} yTuong={760} />
      <TiaSang tu={[1300, 130, 480]} den={[700, 1080, 900]} mau="#F2D9A8" o={0.25} />
      <ManHinh t={t} x={760} y={470} s={0.62} c={P.trang} toc={2.2} dong={['To: ~400 leaders', 'emergency managers · school officials', 'tornadic storms possible', 'around school dismissal time']} />
      <Quang x={760} y={480} r={480} mau="#BFD8E8" o={0.35} />
      <rect x={300} y={720} width={920} height={36} fill="#6A5038" /><rect x={300} y={756} width={920} height={330} fill="#2A2018" />
      <g transform="translate(1100 700)"><rect x={-30} y={-60} width={60} height={60} rx={8} fill="#D8D0C0" /><Quang x={0} y={-80} r={60} mau="#FFFFFF" o={0.3} /></g>
      <BuiBay t={t} n={30} x0={700} x1={1800} y0={150} y1={1000} mau="#F2D9A8" o={0.45} />
      <Chu x={960} y={1030} s={28} font="ui" w={400} c={P.mo}>8:00 AM · NWS Norman</Chu>
      <KhungTienCanh trai mau="#120E0A" />
    </g>
  ),
  D7: ({ t }) => (
    <g><Phong t={t} tuong="#4A4036" san="#5E5246" cuaSo={[{ x: 140, y: 150, w: 420, h: 380 }]} denTran={[1300]} denO={0.5} troi={TROI_BAO} yTuong={700} />
      <rect x={0} y={640} width={1920} height={60} fill="#7A6A58" />
      <g transform="translate(1100 560)"><rect x={-300} y={-160} width={600} height={260} rx={30} fill="#262A2C" /><rect x={-240} y={-110} width={300} height={110} rx={10} fill="#0E1A14" />
        <Chu x={-90} y={-40} s={46} font="ui" w={700} c={P.do}>{Math.floor(t / 10) % 2 ? 'TORNADO WARNING' : ''}</Chu>
        <circle cx={180} cy={-40} r={60} fill="#3A3E40" />{Array.from({ length: 4 }, (_, i) => <circle key={i} cx={180} cy={-40} r={70 + i * 30 + (t % 30)} fill="none" stroke={P.do} strokeWidth={3} opacity={0.4 - i * 0.1} />)}
      </g>
      <Quang x={1010} y={520} r={380} mau={P.do} o={0.35 + 0.2 * (Math.floor(t / 10) % 2)} />
      <TienCanhMo mo={11}><path d="M 1500 1080 Q 1560 760 1720 720 Q 1880 760 1920 1080 Z" fill="#1A1410" /><rect x={1600} y={600} width={80} height={140} rx={20} fill="#2A2018" /></TienCanhMo>
      <Chu x={960} y={200} s={60} font="ui" w={500} c={P.teal}>2:40 PM</Chu><Chu x={960} y={980} s={30} font="ui" w={400} c={P.trang}>tornado warning · includes Moore</Chu>
    </g>
  ),
  T2: ({ t, len }) => (
    <g><Phong t={t} tuong="#3A3A34" san="#2E2C28" cuaSo={[{ x: 1320, y: 140, w: 460, h: 460 }]} denTran={[500]} denO={0.45} troi="#6A7A78" yTuong={720} chop={Math.max(0, Math.sin(t / 11)) ** 8} />
      {Array.from({ length: 3 }, (_, r) => <g key={r}><rect x={80} y={300 + r * 140} width={700} height={14} fill="#5A4E40" />{Array.from({ length: 9 }, (_, i) => <rect key={i} x={100 + i * 74} y={240 + r * 140} width={50} height={60} fill={['#8A5A48', '#4A6A78', '#A08A5A'][(i + r) % 3]} opacity={0.75} />)}</g>)}
      <g transform="translate(980 360)">
        <circle r={210} fill="#E8E2D4" stroke="#5A5A52" strokeWidth={14} />{Array.from({ length: 12 }, (_, i) => <line key={i} x1={Math.sin((i * Math.PI) / 6) * 180} y1={-Math.cos((i * Math.PI) / 6) * 180} x2={Math.sin((i * Math.PI) / 6) * 195} y2={-Math.cos((i * Math.PI) / 6) * 195} stroke="#5A5A52" strokeWidth={5} />)}
        {[0, 1].map((k) => { const a = k ? 60 + p01(t, len) * 20 : (5 + 10 / 60) * 30; const L = k ? 170 : 115; return <line key={k} x1={0} y1={0} x2={Math.sin((a * Math.PI) / 180) * L} y2={-Math.cos((a * Math.PI) / 180) * L} stroke="#2A2A2A" strokeWidth={k ? 8 : 13} strokeLinecap="round" />; })}
      </g>
      <Quang x={980} y={360} r={300} mau="#FFF4DC" o={0.25} />
      <BuiBay t={t} n={24} x0={900} x1={1800} y0={150} y1={900} o={0.35} />
      <DaiSo t={t - 20} lon="21 MIN" nho="of warning in Moore · 2003" c={P.teal} />
      <KhungTienCanh trai />
    </g>
  ),
  K2: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#2E3A30" /><Vet seed={21} o={0.18} />
      {Array.from({ length: 5 }, (_, r) => <rect key={r} x={0} y={60 + r * 210} width={1920} height={36} fill="#4A4C48" />)}
      {Array.from({ length: 5 }, (_, r) => Array.from({ length: 9 }, (_, c) => {
        const x = 130 + c * 210 + (r % 2) * 40; const y = 170 + r * 210; const co = (r * 9 + c) % 3 === 0;
        return (
          <g key={`${r}-${c}`}>
            <rect x={x - 66} y={y - 40} width={132} height={86} fill="#000" opacity={0.25} transform="translate(10 12)" />
            <rect x={x - 66} y={y - 40} width={132} height={86} fill={['#6A5A4C', '#5A5048', '#7A6A58'][c % 3]} />
            <path d={`M ${x - 72} ${y - 40} L ${x} ${y - 74} L ${x + 72} ${y - 40} Z`} fill="#3E4648" />
            <circle cx={x + 90} cy={y - 50} r={26} fill="#3A6A3A" /><circle cx={x + 82} cy={y - 60} r={18} fill="#4A7A44" />
            {co ? <g opacity={clamp((t - (r * 9 + c)) / 6)}><rect x={x + 30} y={y + 52} width={34} height={22} fill="#6E7C80" stroke={P.teal} strokeWidth={4} /><circle cx={x + 47} cy={y + 63} r={26} fill={P.teal} opacity={0.18} /></g> : null}
          </g>
        );
      }))}
      <g opacity={0.45}>{Array.from({ length: 4 }, (_, i) => <ellipse key={i} cx={((i * 600 + t * 1.2) % 2600) - 300} cy={200 + i * 230} rx={380} ry={140} fill="#000" opacity={0.35} />)}</g>
      <DaiSo t={t - 20} lon="3,000+" nho="home storm shelters registered with the city · 2013" c={P.teal} />
      <rect width={1920} height={1080} fill="#F2A93B" opacity={0.05} />
      <rect width={1920} height={1080} fill={P.toi} opacity={0.1 * p01(t, len)} />
    </g>
  ),
  S2: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#141A1C" />
      <path d="M 0 1080 L 760 600 L 1160 600 L 1920 1080 Z" fill="#3A4446" /><path d="M 0 0 L 760 360 L 760 600 L 0 1080 Z" fill="#2A3436" /><path d="M 1920 0 L 1160 360 L 1160 600 L 1920 1080 Z" fill="#26302F" />
      <path d="M 0 0 L 760 360 L 1160 360 L 1920 0 Z" fill="#10161A" />
      {Array.from({ length: 6 }, (_, i) => { const u = i / 6; return <rect key={i} x={20 + u * 700} y={300 + u * 120} width={70 - u * 40} height={480 - u * 260} fill="#4E5A5E" stroke="#2A3234" strokeWidth={3} />; })}
      {Array.from({ length: 4 }, (_, i) => { const u = i / 4; const x = 960 - 700 * (1 - u); return <g key={i}><rect x={960 - (400 - u * 300)} y={60 + u * 260} width={(400 - u * 300) * 2} height={14} fill="#E8EEDC" opacity={0.3 + 0.2 * Math.sin(t / 3 + i)} /></g>; })}
      <rect x={760} y={360} width={400} height={240} fill="#06090A" />
      <g><rect x={900} y={392} width={120} height={36} rx={4} fill="#C8553D" opacity={0.6 + 0.4 * Math.max(0, Math.sin(t / 6))} /><Quang x={960} y={410} r={400} mau="#E0553D" o={0.45 * Math.max(0.2, Math.sin(t / 6))} /></g>
      <Quang x={960} y={850} r={600} mau="#C9D8DC" o={0.15} />
      <BuiBay t={t} n={40} x0={500} x1={1420} y0={300} y1={900} mau="#C9D8DC" o={0.4} />
      <Chu x={960} y={990} s={34} font="ui" w={500} c={P.trang} o={clamp(t / 12)}>no room built as a storm shelter</Chu>
      <rect width={1920} height={1080} fill="#000" opacity={0.1 * p01(t, len)} />
    </g>
  ),
  S3: ({ t }) => (
    <g><Phong t={t} tuong="#3E4A44" san="#4A3E34" cuaSo={[{ x: 1380, y: 120, w: 420, h: 430 }]} denTran={[420, 900]} denO={0.55} troi={TROI_BAO} yTuong={600} />
      <rect x={120} y={120} width={1100} height={330} fill="#2A3A30" stroke="#6A5A44" strokeWidth={14} /><Vet seed={9} o={0.08} x={120} y={120} w={1100} h={330} />
      <Chu x={670} y={300} s={36} font="ui" w={400} c="#C9D2C4" o={clamp(t / 15)}>many students already picked up</Chu>
      {Array.from({ length: 3 }, (_, r) => Array.from({ length: 5 }, (_, c) => <g key={`${r}${c}`} transform={`translate(${320 + c * 300 + r * 40} ${700 + r * 120}) scale(${1 + r * 0.15})`}><rect x={-80} y={-20} width={160} height={16} fill="#8A6A48" /><rect x={-60} y={-4} width={8} height={70} fill="#555" /><rect x={52} y={-4} width={8} height={70} fill="#555" /><rect x={-50} y={10} width={100} height={8} fill="#000" opacity={0.25} /></g>))}
      <BuiBay t={t} n={30} x0={1200} x1={1900} y0={150} y1={1000} mau="#C9D8DC" o={0.4} />
      <TienCanhMo mo={12}><g transform="translate(1560 980) scale(1.8)"><rect x={-80} y={-20} width={160} height={16} fill="#5A4430" /><rect x={-60} y={-4} width={8} height={70} fill="#333" /></g></TienCanhMo>
    </g>
  ),
  S4: ({ t }) => (
    <g><Phong t={t} tuong="#2E3A3C" san="#3E4648" cuaSo={[]} denTran={[500, 1400]} denO={0.4 + 0.15 * Math.sin(t / 2.3)} khanCap={1} yTuong={640} />
      {Array.from({ length: 9 }, (_, i) => <rect key={i} x={60 + i * 210} y={280} width={150} height={340} fill="#4E5A5E" stroke="#2A3234" strokeWidth={3} />)}
      {Array.from({ length: 9 }, (_, i) => <BongNguoi key={i} x={200 + i * 190} y={830 + (i % 2) * 30} s={0.75} tu="cui" c="#D8DEDC" />)}
      <Quang x={960} y={900} r={700} mau="#C9D8DC" o={0.12} />
      <TienCanhMo mo={12}><rect x={-60} y={-60} width={240} height={1200} fill="#0C1012" /><rect x={1740} y={-60} width={240} height={1200} fill="#0C1012" /></TienCanhMo>
    </g>
  ),
  S5: ({ t, len }) => (
    <g><Phong t={t} tuong="#26302F" san="#34393A" cuaSo={[]} denTran={[600]} denO={0.35} khanCap={1} yTuong={840} />
      <rect x={1060} y={200} width={340} height={640} fill="#3A4446" /><rect x={1080} y={220} width={300} height={620} fill="#F2D08A" opacity={0.35} />
      <TiaSang tu={[1080, 840, 300]} den={[700, 1080, 900]} mau="#F2D08A" o={0.3} /><Quang x={1230} y={520} r={420} mau="#F2D08A" o={0.4} />
      <BongNguoi x={900 + p01(t, len) * 200} y={860} s={1.1} c="#1A1E20" />{[0, 1, 2].map((i) => <BongNguoi key={i} x={700 + i * 90 + p01(t, len) * 260} y={860} s={0.6} c="#1A1E20" />)}
      <BuiBay t={t} n={30} x0={900} x1={1500} y0={200} y1={900} mau="#F2D08A" o={0.5} />
    </g>
  ),
  F2: ({ t }) => (
    <g><DongBang t={t} bang={BANG.cuu_ho} yDat={760} mua={false} /><DoiXa y={760} mau="#0E1A2A" o={0.8} />
      <DongDo y={1000} n={60} seed={12} o={0.8} />
      {[['SCHOOL', 420, 0], ['SCHOOL', 960, 1], ['HOSPITAL', 1500, 2]].map(([n, x, i]) => (
        <g key={i as number} opacity={clamp((t - (i as number) * 20) / 10)}>
          {i === 2 ? <BenhVienThap t={t} vo={1} x={x as number} y={760} s={0.32} /> : <Truong t={t} x={x as number} y={760} s={0.32} hu={0.9} />}
          <Quang x={x as number} y={640} r={220} mau={P.do} o={0.25} />
          <g transform={`translate(${x} 520)`}><rect x={-170} y={-60} width={340} height={120} rx={10} fill={P.toi} opacity={0.8} stroke={P.do} strokeWidth={3} />
            <Chu x={0} y={-12} s={28} font="ui" w={700}>{n as string}</Chu><Chu x={0} y={30} s={24} font="ui" w={500} c={P.do}>no safe room · no basement</Chu></g>
        </g>
      ))}
      <Chu x={960} y={180} s={30} font="ui" w={400} c={P.mo}>NIST preliminary reconnaissance · SP 1164</Chu>
    </g>
  ),
  F3: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#1A2224" />
      <path d="M 0 1080 L 760 560 L 1160 560 L 1920 1080 Z" fill="#3A4446" /><path d="M 0 0 L 760 380 L 760 560 L 0 1080 Z" fill="#2A3234" /><path d="M 1920 0 L 1160 380 L 1160 560 L 1920 1080 Z" fill="#26302F" />
      {/* mái mất: trời sau bão lộ ra */}
      <path d="M 300 0 L 820 300 L 1100 300 L 1600 0 Z" fill="#8AA2B4" opacity={0.55} /><TiaSang tu={[820, 300, 280]} den={[500, 1080, 900]} mau="#C9D8E8" o={0.3} />
      <Quang x={960} y={200} r={600} mau="#C9D8E8" o={0.3} />
      <DongDo y={1000} n={90} seed={7} o={0.5 + 0.5 * p01(t, len)} />
      <BuiBay t={t} n={50} x0={500} x1={1400} y0={250} y1={1000} mau="#E8E2D4" o={0.55} />
      <Chu x={960} y={120} s={34} font="ui" w={500} c={P.trang} o={clamp(t / 12)}>designated hallway areas · badly damaged</Chu>
    </g>
  ),
  F4: ({ t }) => (
    <g><DongBang t={t} bang={BANG.cuu_ho} yDat={900} mua={false} /><DoiXa y={900} mau="#0E1A2A" o={0.7} />
      <DongDo y={990} n={80} seed={9} />
      <PhongBeTong x={960} y={970} s={1.4} /><Quang x={960} y={760} r={520} mau={P.teal} o={0.22} />
      <Quang x={1500} y={300} r={700} mau="#C9D8E8" o={0.2} />
      <BuiBay t={t} n={40} o={0.4} />
      <TienCanhMo mo={12}><DongDo y={1080} n={30} seed={13} /></TienCanhMo>
      <Chu x={960} y={200} s={36} font="ui" w={500} c={P.teal} o={clamp(t / 12)}>reinforced concrete-block walls · more likely to stand</Chu>
    </g>
  ),
  F5: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#26302A" /><Vet seed={31} o={0.2} />
      {Array.from({ length: 5 }, (_, r) => <rect key={r} x={0} y={60 + r * 210} width={1920} height={30} fill="#3E403C" />)}
      <DongDo y={1080} n={160} seed={4} o={0.9} />
      {Array.from({ length: 20 }, (_, i) => <rect key={`d${i}`} x={60 + (i * 97) % 1800} y={110 + Math.floor(i / 5) * 210} width={120} height={70} fill="#5A4E44" opacity={0.6} transform={`rotate(${(i * 23) % 40 - 20} ${120 + (i * 97) % 1800} ${145 + Math.floor(i / 5) * 210})`} />)}
      {Array.from({ length: 12 }, (_, i) => <g key={i} transform={`translate(${160 + i * 150} ${400 + (i % 4) * 130})`} opacity={clamp((t - i * 4) / 8)}><Quang x={0} y={0} r={90} mau={P.teal} o={0.5} /><rect x={-24} y={-24} width={48} height={48} fill="#8E989A" stroke={P.teal} strokeWidth={6} /></g>)}
      <g opacity={0.4}>{Array.from({ length: 3 }, (_, i) => <ellipse key={i} cx={((i * 700 + t * 1.2) % 2600) - 300} cy={250 + i * 300} rx={420} ry={140} fill="#000" opacity={0.35} />)}</g>
      <DaiSo t={t - 10} lon="100+" nho="FEMA-funded safe rooms in or near the path" c={P.teal} />
      <rect width={1920} height={1080} fill="#000" opacity={0.05 * p01(t, len)} />
    </g>
  ),
  F9: ({ t }) => (
    <g><Phong t={t} tuong="#2A302E" san="#1E2220" cuaSo={[]} denTran={[]} yTuong={1080} />
      <rect x={560} y={200} width={800} height={700} fill="#5E6A6E" stroke="#3E4A4E" strokeWidth={10} /><Vet seed={17} o={0.18} x={560} y={200} w={800} h={700} />
      {Array.from({ length: 8 }, (_, i) => <circle key={i} cx={600 + (i * 113) % 720} cy={240 + (i * 71) % 620} r={14 + (i % 3) * 8} fill="#7A4A30" opacity={0.35} />)}
      <rect x={1180} y={500} width={80} height={120} rx={10} fill="#8A8A80" /><line x1={1220} y1={560} x2={1300 + Math.sin(t / 6) * 8} y2={560} stroke="#AAA" strokeWidth={10} />
      <Quang x={1220} y={560} r={180} mau="#F2D08A" o={0.35} /><TiaSang tu={[400, 0, 300]} den={[700, 1080, 700]} mau="#F2D08A" o={0.15} />
      <BuiBay t={t} n={30} x0={400} x1={1400} o={0.4} mau="#F2D08A" />
      <Chu x={960} y={980} s={34} font="ui" w={500} c={P.amber} o={clamp(t / 12)}>older doors and latches · not strong enough</Chu>
    </g>
  ),
  F10: ({ t, len }) => (
    <g><Phong t={t} tuong="#3A3E3C" san="#4A4E4A" cuaSo={[]} denTran={[960]} denO={0.7} yTuong={0} />
      <Vet seed={27} o={0.2} />
      <rect x={560} y={420} width={800} height={300} fill="#5A6264" stroke={P.teal} strokeWidth={6} /><Quang x={960} y={570} r={460} mau={P.teal} o={0.15} />
      <rect x={560} y={420} width={800} height={300} fill="#3A6A80" opacity={0.3 * p01(t, len)} />
      <ellipse cx={960} cy={760} rx={500 * p01(t, len)} ry={60} fill="#3A6A80" opacity={0.35} />
      <g transform={`translate(${960 - 300 + p01(t, len) * 200} 560) rotate(90)`}><Xe x={0} y={0} s={2.2} den={false} /></g>
      <TienCanhMo mo={12}><rect x={-60} y={-60} width={2040} height={160} fill="#0E1210" /></TienCanhMo>
      <Chu x={960} y={980} s={34} font="ui" w={500} c={P.amber}>garage-floor shelters · flooding · blocked by a car</Chu>
    </g>
  ),
  F12: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.cuu_ho} yDat={560} mua={false} />
      <Vet seed={33} o={0.15} y={560} h={520} />
      <g transform={camT(960, 760, 2.2)}><NapHam x={960} y={780} mo={p01(t, len)} /></g>
      <Quang x={960} y={700} r={500 * (0.3 + p01(t, len))} mau="#F2D08A" o={0.55} />
      <BuiBay t={t} n={40} x0={600} x1={1320} y0={300} y1={900} mau="#F2D08A" o={0.5} />
      <TienCanhMo mo={12}><DongDo y={1080} n={30} seed={19} /></TienCanhMo>
    </g>
  ),
  F14: ({ t }) => (
    <g><Phong t={t} tuong="#1E2224" san="#1A1816" cuaSo={[{ x: 120, y: 160, w: 280, h: 380 }]} troi="#2E3E48" denTran={[]} yTuong={880} />
      <rect x={720} y={160} width={480} height={720} fill="#2A2622" stroke="#3A342E" strokeWidth={12} /><Vet seed={41} o={0.12} x={720} y={160} w={480} h={720} />
      <line x1={960} y1={160} x2={960} y2={880} stroke="#1A1612" strokeWidth={6} /><circle cx={930} cy={540} r={10} fill="#6A5A48" /><circle cx={990} cy={540} r={10} fill="#6A5A48" />
      <rect x={724} y={876} width={472} height={4} fill="#F2D08A" opacity={0.25} />
      <Quang x={260} y={350} r={500} mau="#8AA2B4" o={0.25} />
      <BuiBay t={t} n={20} x0={200} x1={1200} o={0.3} mau="#8AA2B4" />
      <rect width={1920} height={1080} fill={P.toi} opacity={0.18 + 0.05 * Math.sin(t / 15)} />
    </g>
  ),
  A2: ({ t, len }) => (
    <g><Phong t={t} tuong="#4A4038" san="#5A4C40" cuaSo={[]} denTran={[960]} denO={0.8} yTuong={800} />
      <rect x={560} y={160} width={800} height={640} fill="#5E5248" /><Vet seed={45} o={0.1} x={560} y={160} w={800} h={640} />
      <rect x={560} y={160} width={30} height={640} fill="#3A3028" /><rect x={1330} y={160} width={30} height={640} fill="#3A3028" />
      <Quang x={960} y={300} r={520} mau="#FFE2B0" o={0.45} />
      <BongNguoi x={960} y={880} s={1.1} tu="cui" c="#2A221C" />
      <Chu x={960} y={120} s={34} font="ui" w={500} c={P.trang}>small interior room · lowest floor · no windows</Chu>
      <KhungTienCanh trai phai mau="#1A140E" />
      <rect width={1920} height={1080} fill={P.amber} opacity={0.04 * p01(t, len)} />
    </g>
  ),
  A4: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.tuong_niem} yDat={520} mua={false} />
      <Vet seed={51} o={0.15} y={520} h={560} />
      <Cay x={260} y={560} s={1.1} seed={5} /><Cay x={1700} y={580} s={1.2} seed={8} />
      <g transform={camT(960, 760, 1.8)}><NapHam x={960} y={780} /></g>
      <Quang x={960} y={760} r={420} mau={P.teal} o={0.2} />
      <g transform="translate(1500 400)" opacity={clamp(t / 12)}><rect x={-180} y={-120} width={360} height={240} fill="#E8E2D4" /><Chu x={0} y={-50} s={30} font="ui" w={700} c="#2A2A2A">SHELTER</Chu><Chu x={0} y={0} s={30} font="ui" w={700} c="#2A2A2A">REGISTERED</Chu><rect x={-40} y={40} width={80} height={50} fill={P.teal} opacity={clamp((t - 30) / 10)} /></g>
      <BuiBay t={t} n={30} mau="#F2C6A6" o={0.35} />
      <TienCanhMo mo={12}><ellipse cx={200} cy={1050} rx={360} ry={120} fill="#2A3A2A" /></TienCanhMo>
      <rect width={1920} height={1080} fill="#000" opacity={0.06 * p01(t, len)} />
    </g>
  ),
  S9: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.bao_toi} yDat={700} /><DoiXa y={700} mau="#0A141A" o={0.8} />
      {Array.from({ length: 10 }, (_, i) => <g key={i} transform={`translate(${180 + i * 170} ${640 + (i % 3) * 50})`}><path d="M -70 0 L 0 -50 L 70 0 L 70 60 L -70 60 Z" fill="#14202A" /></g>)}
      <SuongLop y0={500} y1={800} mau="#8A9C8A" do={0.25} />
      <g transform="translate(0 -60)"><ChamSangLite t={t} mo={0.4 * p01(t, len)} /></g>
      <Mua t={t} n={60} o={0.2} />
    </g>
  ),
};

/** 9 chấm sáng trên mái nhà (S9). */
const ChamSangLite: React.FC<{ t: number; mo: number }> = ({ t, mo }) => (
  <g>{Array.from({ length: 9 }, (_, i) => { const x = 260 + i * 175; const y = 600 + (i % 3) * 40; const o = (1 - mo) * (0.85 + 0.15 * Math.sin(t / 18 + i)); return <g key={i}><Quang x={x} y={y} r={70} mau="#F6D9A8" o={o * 0.6} /><circle cx={x} cy={y} r={8} fill="#F6D9A8" opacity={o} /></g>; })}</g>
);
void kf; void Xe; void NhaThuocDia; void LayNet;
