import React from 'react';
import { ShotProps, camT } from '../../engine';
import timeline from './timeline.json';
import {
  P, Chu, The, BANG, tronBang, Pho, DongBang, BanDoOK, ChuGiai, TP, Truong, XeBuyt, NapHam, ManHinh, ChamSang, TroiTron, BonChua,
  PhongBeTong, DongDo, DaiSo, gio2013, ThangF, BenhVienThap, BongNguoi, Pheu, BenhVien, Coi, ThangEF, XeX, DongHo, NhaThuocDia, Xe, Loc, Mua, VanHat,
  clamp, kf, p01,
} from './k';
import { NANG } from './shots-nang';
import { S3D } from './shots-3d';

// EP002 Moore 2013 — 82 cảnh gốc + cảnh chèn "<id>i". Mỗi cảnh là hàm thuần của đồng hồ riêng t (khung), f = khung của phim.
// Luật tập: không tên trường/bệnh viện/nạn nhân; cảnh trẻ em và người mất dùng hình trung tính (không dựng sụp, không mặt).
type F = React.FC<ShotProps>;
const CamDay: React.FC<{ t: number; len: number; tu?: number; den?: number; cx?: number; cy?: number; children: React.ReactNode }> =
  ({ t, len, tu = 1, den = 1.1, cx = 960, cy = 540, children }) => <g transform={camT(cx, cy, kf(t, [[0, tu], [len, den]]))}>{children}</g>;
const sec = (f: number) => f / 30;
const moore: [number, number] = TP.Moore;

const S: Record<string, F> = {
  // ================= Đoạn 1 — mở lạnh
  M1: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#000" />
      <Chu x={960} y={430} s={44} font="ui" w={400} c={P.mo} o={clamp(t / 10)}>MONDAY · MAY 20, 2013</Chu>
      <Chu x={960} y={640} s={220} font="ui" w={300} c={P.teal} o={clamp((t - 20) / 8)}>3:01</Chu>
      <Chu x={960} y={720} s={40} font="ui" w={400} c={P.mo} o={clamp((t - 30) / 10)}>PM · CDT</Chu>
      <rect width={1920} height={1080} fill={P.teal} opacity={0.03 * Math.sin(t / 5) + 0.02 * p01(t, len)} />
    </g>
  ),
  M2: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.bao_toi} yDat={900} mua={false} />
      <CamDay t={t} len={len} cy={560}><ManHinh t={t} y={520} s={0.95} dong={['TORNADO EMERGENCY', 'National Weather Service · Norman, OK', 'most urgent warning · exceedingly rare situations']} /></CamDay>
    </g>
  ),
  M3: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.bao_toi} />
      <Chu x={620 - t * 0.6} y={330} s={70} font="ui" w={300} c={P.trang} o={clamp((t - 10) / 20) * 0.55}>MAY 3, 1999</Chu>
      <Chu x={1300 + t * 0.4} y={420} s={70} font="ui" w={300} c={P.trang} o={clamp((t - 60) / 20) * 0.55}>MAY 8, 2003</Chu>
      <Chu x={960} y={180} s={30} font="ui" w={400} c={P.mo} o={clamp((t - 120) / 30)}>used only twice before — NIST SP 1164</Chu>
      <rect width={1920} height={1080} fill={P.toi} opacity={0.2 * p01(t, len)} />
    </g>
  ),
  M4: ({ t }) => <g><Pho t={t} bang={tronBang(BANG.chieu_yen, BANG.bao_toi, clamp(t / 90))} zoom={0.02 + t * 0.0004} /></g>,
  M5: ({ t, len }) => (
    <g><Pho t={t} bang={BANG.chieu_yen} zoom={0.05} />
      {Array.from({ length: 9 }, (_, i) => <NapHam key={i} x={180 + i * 200} y={1000 - (i % 2) * 40} s={0.55} o={clamp((t - i * 6) / 10)} />)}
      <DaiSo t={t - 20} lon="3,000+" nho="registered home storm shelters in Moore" c={P.teal} />
    </g>
  ),
  M6: ({ t }) => <g><DongBang t={t} bang={BANG.bao_toi} /><g transform="translate(-200 40) scale(1.15)"><Coi t={t} keu /></g><Chu x={1500} y={320} s={46} font="ui" w={500} c={P.amber}>the warning came early</Chu></g>,
  M7: ({ t }) => <g><TroiTron t={t} /><ChamSang t={t} n={24} cy={520} rong={1000} /></g>,
  M8: ({ t }) => (
    <g><DongBang t={t} bang={BANG.bao_toi} />
      <g transform="translate(-460 0)"><NhaThuocDia x={960} y={780} s={0.75} kieu={1} den={0.4} /></g>
      <Truong t={t} x={980} y={800} s={0.38} den={0.3} />
      <g transform="translate(1520 800)"><rect x={-170} y={-150} width={340} height={150} fill="#4A5A5C" /><rect x={-150} y={-120} width={300} height={70} fill="#F2D08A" opacity={0.4} /></g>
      <Chu x={500} y={940} s={30} font="ui" w={500} c={P.trang} o={clamp((t - 6) / 8)}>13 · at home</Chu>
      <Chu x={980} y={940} s={30} font="ui" w={500} c={P.trang} o={clamp((t - 40) / 8)}>7 · school</Chu>
      <Chu x={1520} y={940} s={30} font="ui" w={500} c={P.trang} o={clamp((t - 60) / 8)}>4 · store, business</Chu>
    </g>
  ),
  M9: ({ t, len }) => (
    <g><Pho t={t} bang={BANG.bao_toi} locO={0.6} zoom={0.04 + 0.04 * p01(t, len)} />
      <NapHam x={420} y={980} s={0.8} /><NapHam x={1500} y={980} s={0.8} />
      <rect x={760} y={940} width={400} height={6} fill={P.amber} opacity={0.7} />
      <Chu x={960} y={330} s={110} c={P.trang} o={clamp((t - 30) / 20)}>THE SHELTER GAP</Chu>
      <Chu x={960} y={400} s={34} font="ui" w={400} c={P.mo} o={clamp((t - 60) / 20)}>Moore, Oklahoma · 2013</Chu>
    </g>
  ),
  // ================= Đoạn 2 — 1999, 2003, 2010
  H1: ({ t, len }) => (
    <BanDoOK t={t} zoom={0.55} cLat={35.15} cLon={-98.0} tp={['Oklahoma City', 'Chickasha', 'Norman', 'Shawnee']}
      cham={Array.from({ length: 58 }, (_, i) => ({ ll: [34.7 + ((i * 37) % 100) / 100 * 1.0, -99.0 + ((i * 53) % 100) / 100 * 1.6] as [number, number], c: P.amber, r: 7, o: clamp((t - i * (len / 70)) / 6) }))}>
      <Chu x={960} y={120} s={60} font="ui" w={700} c={P.amber}>{`${Math.min(58, Math.floor(t / (len / 70)))}`}</Chu>
      <Chu x={960} y={170} s={28} font="ui" w={400} c={P.trang}>tornadoes · May 3, 1999 · central & southwest Oklahoma</Chu>
    </BanDoOK>
  ),
  H2: ({ t, len }) => <g><BanDoOK t={t} zoom={1.1} cLat={35.30} cLon={-97.60} duong={{ y1999: p01(t, len) * 1.05 }} sang="y1999" /><ChuGiai nam={['y1999']} t={t} /><Chu x={960} y={1000} s={34} font="ui" w={500} c={P.amber}>38 miles | 61 km · 6:23 PM</Chu></g>,
  H3: ({ t }) => <g><rect width={1920} height={1080} fill="#101818" /><ManHinh t={t} crt dong={['TORNADO EMERGENCY', 'MAY 3, 1999', 'NWS NORMAN']} c="#7CF2A8" /></g>,
  H4: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.bao_toi} />
      <Pheu x={1300} y={760} s={0.7} t={t} mua={0.4} />
      <g transform={`translate(${520 + t * 0.5} 830)`}><Xe x={0} y={0} s={1.4} mau="#E8E8E8" /><rect x={-20} y={-150} width={14} height={70} fill="#9AA4A6" /><ellipse cx={-14} cy={-160} rx={60} ry={30} fill="#C9CFCF" /></g>
      <DaiSo t={t - 30} lon="300+ mph" nho="480+ km/h · mobile Doppler radar · inside the tornado" />
    </g>
  ),
  H5: ({ t }) => <g><DongBang t={t} bang={BANG.bao_toi} mua={false} /><rect width={1920} height={1080} fill={P.toi} opacity={0.55} /><g transform="translate(0 -40)"><ThangF t={t} sang={t > 20 ? [5] : []} /></g><Chu x={960} y={180} s={40} font="ui" w={500} c={P.trang}>F5 · the highest rating · rated by damage</Chu><Chu x={960} y={980} s={30} font="ui" w={400} c={P.mo} o={clamp((t - 90) / 15)}>F5 damage: less than 1% of the damaged area</Chu></g>,
  H6: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.bao_toi} yDat={700} />
      {Array.from({ length: 12 }, (_, i) => {
        const mat = clamp(p01(t, len) * 14 - i * 0.8);
        return <rect key={i} x={140 + i * 140} y={780 - (i % 2) * 40 - mat * 160} width={110} height={44} fill="#C9C2B4" opacity={1 - mat} transform={`rotate(${mat * 40 * (i % 2 ? 1 : -1)} ${195 + i * 140} 800)`} />;
      })}
      <DongDo y={900} n={40} o={p01(t, len)} />
    </g>
  ),
  H7: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.bao_toi} />
      <rect x={300} y={820} width={520} height={30} fill="#8E8A80" /><Chu x={560} y={900} s={26} font="ui" w={400} c={P.mo}>slab, house gone</Chu>
      {Array.from({ length: 5 }, (_, i) => <g key={i} transform={`translate(${1100 + i * 120 + p01(t, len) * 200} ${820 - i * 20}) rotate(${120 + i * 40})`}><Xe x={0} y={0} s={0.6} mau="#5E6E78" den={false} /></g>)}
    </g>
  ),
  H8: ({ t, len }) => <g><BanDoOK t={t} zoom={1.4} cLat={35.38} cLon={-97.52} duong={{ y1999: 1 }} sang="y1999" tp={['Oklahoma City', 'Moore', 'Del City', 'Midwest City', 'Newcastle']} /><rect x={0} y={0} width={1920} height={1080} fill={P.amber} opacity={0.04 + 0.03 * Math.sin(t / 6)} /><DaiSo t={t - 10} lon="FIRST F5" nho="recorded in the Oklahoma City metro area" /></g>,
  H9: ({ t, len }) => <g><TroiTron t={t} /><ChamSang t={t} n={36} cy={480} rong={1200} mo={0.3 * p01(t, len)} /><Chu x={960} y={920} s={34} font="ui" w={400} c={P.mo} o={clamp((t - 60) / 15)}>36 lives lost · an estimated 583 injured</Chu></g>,
  T1: ({ t, len }) => <g><Pho t={t} bang={BANG.bao_toi} locO={clamp(t / 60)} zoom={0.03 * p01(t, len)} /><Chu x={960} y={180} s={44} font="ui" w={500} c={P.trang}>May 8, 2003</Chu></g>,
  T2: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#2A2C2A" /><rect x={0} y={700} width={1920} height={380} fill="#3A3A36" />
      <circle cx={960} cy={420} r={260} fill="#E8E2D4" stroke="#5A5A52" strokeWidth={16} />
      {[0, 1].map((k) => { const a = k ? (10 / 60) * 360 + p01(t, len) * 30 : (5 + 10 / 60) * 30; const L = k ? 210 : 140; return <line key={k} x1={960} y1={420} x2={960 + Math.sin((a * Math.PI) / 180) * L} y2={420 - Math.cos((a * Math.PI) / 180) * L} stroke="#2A2A2A" strokeWidth={k ? 10 : 16} strokeLinecap="round" />; })}
      <DaiSo t={t - 20} lon="21 MIN" nho="of warning in Moore · 2003" c={P.teal} />
    </g>
  ),
  T3: ({ t }) => <g><rect width={1920} height={1080} fill="#121A1C" /><ManHinh t={t} dong={['TORNADO EMERGENCY', 'MAY 8, 2003 · 5:17 PM', 'NWS NORMAN']} /></g>,
  T4: ({ t, len }) => <g><BanDoOK t={t} zoom={1.6} cLat={35.41} cLon={-97.42} duong={{ y1999: 1, y2003: p01(t, len) * 1.05 }} sang="y2003" tp={['Moore', 'Oklahoma City', 'Midwest City', 'Del City', 'Choctaw']} /><ChuGiai nam={['y1999', 'y2003']} t={t} /></g>,
  T5: ({ t }) => <g><Pho t={t} bang={BANG.cuu_ho} hu={[0.6, 0.3, 0.5]} den={[0, 0, 0]} /><Chu x={960} y={200} s={44} font="ui" w={500} c={P.trang}>dozens injured · no lives lost</Chu></g>,
  T6: ({ t, len }) => <g><BanDoOK t={t} zoom={1.3} cLat={35.37} cLon={-97.35} duong={{ y1999: 1, y2003: 1, y2010: p01(t, len) * 1.05 }} sang="y2010" tp={['Moore', 'Norman', 'Oklahoma City', 'Harrah']} /><ChuGiai nam={['y1999', 'y2003', 'y2010']} t={t} /><Chu x={960} y={1000} s={30} font="ui" w={500} c={P.mo}>EF4 · Enhanced Fujita scale (replaced the F scale in 2007)</Chu></g>,
  K1: ({ t, len }) => (
    <BanDoOK t={t} zoom={0.45} cLat={35.4} cLon={-98.2} tp={['Oklahoma City', 'Moore']}
      cham={Array.from({ length: 220 }, (_, i) => ({ ll: [34.2 + ((i * 41) % 97) / 97 * 2.6, -100 + ((i * 67) % 101) / 101 * 5.4] as [number, number], c: P.teal, r: 5, o: clamp((t - i * (len / 260)) / 4) }))}>
      <Chu x={960} y={130} s={70} font="ui" w={700} c={P.teal}>{`≈ ${(Math.round(clamp(t / (len * 0.85)) * 100) * 100).toLocaleString('en-US')}`}</Chu>
      <Chu x={960} y={180} s={28} font="ui" w={400} c={P.trang}>safe rooms funded across Oklahoma · after 1999 and 2003</Chu>
    </BanDoOK>
  ),
  K2: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#2E3A30" />
      {Array.from({ length: 6 }, (_, r) => Array.from({ length: 9 }, (_, c) => (
        <g key={`${r}-${c}`} transform={`translate(${130 + c * 210} ${120 + r * 170})`}>
          <rect x={-80} y={-55} width={160} height={110} fill="#5A5048" /><path d="M -90 -55 L 0 -95 L 90 -55 Z" fill="#3E4648" />
          {(r * 9 + c) % 3 === 0 ? <rect x={60} y={40} width={34} height={22} fill="#6E7C80" stroke={P.teal} strokeWidth={4} opacity={clamp((t - (r * 9 + c)) / 6)} /> : null}
        </g>
      )))}
      <DaiSo t={t - 20} lon="3,000+" nho="home storm shelters registered with the city · 2013" c={P.teal} />
      <rect width={1920} height={1080} fill={P.toi} opacity={0.1 * p01(t, len)} />
    </g>
  ),
  // ================= Đoạn 3 — 20/5 trước cú đánh
  D1: ({ t }) => (
    <BanDoOK t={t} zoom={0.75} cLat={35.3} cLon={-97.3} tp={['Oklahoma City', 'Moore', 'Shawnee', 'Norman', 'Chickasha']}
      cham={[{ ll: TP.Shawnee, c: P.do, r: 16, o: 0.6 + 0.4 * Math.sin(t / 6) }]}>
      <ellipse cx={960} cy={560} rx={760} ry={300} fill={P.amber} opacity={0.08} stroke={P.amber} strokeWidth={3} strokeDasharray="12 10" />
      <Chu x={960} y={130} s={36} font="ui" w={500} c={P.amber}>Sunday, May 19 · EF4 near Shawnee</Chu>
    </BanDoOK>
  ),
  D2: ({ t, len }) => <g><Pho t={t} bang={BANG.chieu_yen} den={[0, 0, 0]} zoom={0.04 * p01(t, len)} /><Chu x={960} y={180} s={40} font="ui" w={500} c={P.trang}>Moore · about 58,000 people</Chu></g>,
  D3: ({ t }) => (
    <g><rect width={1920} height={1080} fill="#3A3028" /><rect y={760} width={1920} height={320} fill="#5A4636" />
      <ManHinh t={t} y={470} s={0.85} c={P.trang} toc={2.2} dong={['To: ~400 emergency & school leaders', 'tornadic storms possible', 'around school dismissal time']} />
      <Chu x={960} y={1010} s={28} font="ui" w={400} c={P.mo}>8:00 AM · NWS Norman</Chu>
    </g>
  ),
  D4: ({ t }) => <g><DongBang t={t} bang={BANG.chieu_yen} yDat={820} /><Truong t={t} y={760} s={0.9} /><XeBuyt x={520} y={920} /><XeBuyt x={900} y={930} /><XeBuyt x={1280} y={940} /><Chu x={960} y={160} s={40} font="ui" w={500} c={P.trang}>1:00–1:30 PM · buses held · students sheltered at school</Chu></g>,
  D5: ({ t, len }) => (
    <g><DongBang t={t} bang={tronBang(BANG.chieu_yen, BANG.bao_toi, 0.3)} yDat={820} /><Truong t={t} y={780} s={0.8} />
      {Array.from({ length: 4 }, (_, i) => <Xe key={i} x={((300 + i * 420 + t * 3) % 2200) - 140} y={930} s={1} mau={['#6A3A34', '#2F4E78', '#5E6E5A', '#7A7A72'][i]} />)}
      {[0, 1, 2].map((i) => <BongNguoi key={i} x={700 + i * 220 + p01(t, len) * 60} y={900} s={0.6 - i * 0.08} />)}
    </g>
  ),
  D6: ({ t, len }) => (
    <g><DongBang t={t} bang={tronBang(BANG.chieu_yen, BANG.bao_toi, p01(t, len))} />
      <rect x={0} y={0} width={960} height={760} fill="#D9BC8E" opacity={0.12} /><rect x={960} y={0} width={960} height={760} fill="#3FD1C7" opacity={0.08} />
      <line x1={960} y1={120} x2={960} y2={760} stroke={P.amber} strokeWidth={4} strokeDasharray="16 12" />
      <Chu x={480} y={200} s={36} font="ui" w={500} c={P.trang}>dry air</Chu><Chu x={1440} y={200} s={36} font="ui" w={500} c={P.trang}>moist air</Chu>
      {[0, 1, 2].map((i) => <ellipse key={i} cx={960} cy={700 - i * 110 - p01(t, len) * 120} rx={150 + i * 40} ry={70} fill="#C9D2D2" opacity={0.6 * clamp(p01(t, len) * 3 - i * 0.5)} />)}
      <Chu x={960} y={1000} s={30} font="ui" w={400} c={P.mo} o={clamp((t - len * 0.5) / 15)}>around 2:00 PM · the dryline</Chu>
    </g>
  ),
  D7: ({ t }) => (
    <g><rect width={1920} height={1080} fill="#3A332C" /><rect y={700} width={1920} height={380} fill="#5E5246" />
      <g transform="translate(960 600)"><rect x={-300} y={-160} width={600} height={260} rx={30} fill="#262A2C" /><rect x={-240} y={-110} width={300} height={110} rx={10} fill="#0E1A14" />
        <Chu x={-90} y={-40} s={46} font="ui" w={700} c={P.do}>{Math.floor(t / 10) % 2 ? 'TORNADO WARNING' : ''}</Chu>
        <circle cx={180} cy={-40} r={60} fill="#3A3E40" />{Array.from({ length: 4 }, (_, i) => <circle key={i} cx={180} cy={-40} r={70 + i * 30 + (t % 30)} fill="none" stroke={P.do} strokeWidth={3} opacity={0.4 - i * 0.1} />)}
      </g>
      <Chu x={960} y={220} s={60} font="ui" w={500} c={P.teal}>2:40 PM</Chu><Chu x={960} y={980} s={30} font="ui" w={400} c={P.trang}>tornado warning · includes Moore</Chu>
    </g>
  ),
  D8: ({ t }) => (
    <g><Pho t={t} bang={BANG.bao_toi} zoom={0.02} /><rect width={1920} height={1080} fill={P.toi} opacity={0.35} />
      {[0, 1, 2, 3].map((i) => <g key={i} transform={`translate(${360 + i * 400} 420)`}><circle r={90} fill={i === 3 ? P.mo : P.teal} opacity={0.85} /><Chu x={0} y={14} s={34} font="ui" w={700} c={P.toi}>{i === 3 ? 'FALSE' : 'REAL'}</Chu></g>)}
      <Chu x={960} y={640} s={56} font="ui" w={800} c={P.teal}>MOORE: 1 IN 4 FALSE ALARMS</Chu>
      <Chu x={960} y={720} s={36} font="ui" w={500} c={P.mo} o={clamp((t - 60) / 15)}>nationally, 2010: about 3 in 4</Chu>
    </g>
  ),
  D9: ({ t, len }) => <g><DongBang t={t} bang={BANG.cu_danh} /><g opacity={clamp(t / 20)}><Pheu x={1100} y={760} s={0.55 + 0.15 * p01(t, len)} t={t} mua={0.2} /></g><Chu x={960} y={980} s={34} font="ui" w={500} c={P.trang}>2:56 PM · west of Newcastle</Chu></g>,
  D10: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.cu_danh} /><Pheu x={900 + t * 0.6} y={760} s={0.75} t={t} mua={0.3} />
      <g transform="translate(960 900)"><rect x={-500} y={-10} width={1000} height={20} fill={P.may} /><rect x={-500} y={-10} width={1000 * clamp(0.44 + 0.56 * p01(t, len))} height={20} fill={P.teal} />
        <Chu x={-500} y={60} s={28} font="ui" a="start" w={400}>2:40 warning</Chu><Chu x={-60} y={60} s={28} font="ui" w={400} c={P.amber}>16 min</Chu><Chu x={500} y={60} s={28} font="ui" a="end" w={400} c={P.teal}>36 min · into Moore</Chu></g>
    </g>
  ),
  D11: ({ t, f }) => <g><DongBang t={t} bang={BANG.cu_danh} /><Pheu x={960} y={800} s={1.1} t={t} mua={0.5} /><rect x={560} y={60} width={800} height={110} fill={P.toi} opacity={0.75} stroke={P.do} strokeWidth={4} /><Chu x={960} y={135} s={56} font="ui" w={800} c={P.do}>{sec(f) >= 266.1 ? 'TORNADO EMERGENCY · 3:01' : 'becoming violent'}</Chu></g>,
  D12: ({ t }) => <g><DongBang t={t} bang={BANG.bao_toi} /><Coi t={t} keu /><Chu x={1500} y={300} s={90} font="ui" w={800} c={P.amber}>{`${Math.min(6, 1 + Math.floor(t / 22))}×`}</Chu><Chu x={1500} y={360} s={30} font="ui" w={400} c={P.trang}>sirens · 2:40 to about 3:20</Chu></g>,
  D13: ({ t, len }) => <g><Pho t={t} bang={BANG.bao_toi} zoom={0.02 + 0.05 * p01(t, len)} /><Chu x={960} y={180} s={38} font="ui" w={500} c={P.trang} o={clamp(t / 15)}>no public storm shelter · advice: shelter in place</Chu></g>,
  // ================= Đoạn 4 — cú đánh
  C1: ({ t }) => <g><Pho t={t} bang={BANG.cu_danh} locO={1} chop={Math.max(0, Math.sin(t / 9)) * 0.4} rung={4} /></g>,
  C2: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.cu_danh} /><Pheu x={960} y={820} s={1.6} t={t} mua={0.8} />
      <line x1={580} y1={880} x2={1340} y2={880} stroke={P.amber} strokeWidth={6} /><line x1={580} y1={860} x2={580} y2={900} stroke={P.amber} strokeWidth={6} /><line x1={1340} y1={860} x2={1340} y2={900} stroke={P.amber} strokeWidth={6} />
      <Chu x={960} y={950} s={40} font="ui" w={700} c={P.amber}>more than 1 mile | 1.6 km wide · over 20 mph | 32 km/h</Chu>
      <rect width={1920} height={1080} fill="#000" opacity={0.1 * p01(t, len)} />
    </g>
  ),
  C3: ({ t }) => <g><DongBang t={t} bang={BANG.cu_danh} yDat={900} /><Pheu x={960} y={900} s={1.5} t={t} mua={0.6} /><DaiSo t={t - 10} lon="EF5 · 200+ mph" nho="320+ km/h · estimated winds · survey teams" c={P.do} /></g>,
  C4: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.cu_danh} /><Pheu x={1500} y={760} s={0.7} t={t} mua={0.4} />
      <BonChua x={700} y={760} nang={clamp(p01(t, len) * 1.4 - 0.2)} xoay={p01(t, len) * 40} /><BonChua x={980} y={770} nang={clamp(p01(t, len) * 1.4 - 0.35)} xoay={-p01(t, len) * 30} />
      <DaiSo t={t - 20} lon="~10 TONS" nho="storage tanks lifted · dropped ~½ mile | 800 m away" />
    </g>
  ),
  C5: ({ t, len }) => <g><BanDoOK t={t} zoom={2.4} cLat={35.32} cLon={-97.55} duong={{ y1999: 1, y2003: 1, y2013: 0.45 + 0.25 * p01(t, len) }} sang="y2013" tp={['Moore', 'Newcastle', 'Oklahoma City']} /><ChuGiai nam={['y1999', 'y2003', 'y2013']} t={t} /></g>,
  C6: ({ t, len }) => (
    <g><TroiTron t={t} bang={BANG.bao_toi} />
      {(['#F2A93B', '#8FA7AE', '#3FD1C7'] as const).map((c, i) => <path key={i} d={`M ${-100 + i * 40} ${700 - i * 120} C 500 ${640 - i * 120} 1300 ${560 - i * 100} 2000 ${500 - i * 110}`} stroke={c} strokeWidth={10} fill="none" opacity={0.25 + 0.15 * Math.sin(t / 20 + i)} />)}
      <Chu x={960} y={500} s={70} c={P.trang} o={clamp(t / 15) * (1 - clamp((t - len * 0.55) / 15))}>Why Moore?</Chu>
      <Chu x={960} y={560} s={34} font="ui" w={400} c={P.mo} o={clamp((t - len * 0.55) / 15)}>the official reports record how often — not why</Chu>
    </g>
  ),
  S1: ({ t, len }) => (
    <BanDoOK t={t} zoom={6} cLat={35.332} cLon={-97.52} duong={{ y2013: 0.5 + 0.2 * p01(t, len) }} sang="y2013" tp={['Moore']}>
      {[[0.2, 'outside the city line'], [0.62, 'inside Moore']].map(([u, n], i) => (
        <g key={i} transform={`translate(${520 + (u as number) * 1100} ${520 + i * 30})`} opacity={clamp((t - i * 40) / 10)}>
          <rect x={-80} y={-50} width={160} height={100} fill="#7A4E3A" stroke={P.trang} strokeWidth={3} />
          <Chu x={0} y={10} s={26} font="ui" w={700}>SCHOOL</Chu><Chu x={0} y={90} s={24} font="ui" w={400} c={P.mo}>{n as string}</Chu>
        </g>
      ))}
    </BanDoOK>
  ),
  S2: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#1A2224" />
      <path d="M 0 1080 L 760 560 L 1160 560 L 1920 1080 Z" fill="#3A4446" /><path d="M 0 0 L 760 380 L 1160 380 L 1920 0 Z" fill="#242C2E" />
      <rect x={760} y={380} width={400} height={180} fill="#0E1416" />
      {Array.from({ length: 4 }, (_, i) => <rect key={i} x={150 + i * 160 - i * 40} y={300 + i * 40} width={60} height={260 - i * 50} fill="#4A3A2E" />)}
      <rect width={1920} height={1080} fill={P.do} opacity={0.06 + 0.04 * Math.sin(t / 7)} />
      <Chu x={960} y={980} s={34} font="ui" w={500} c={P.trang} o={clamp(t / 12)}>no room built as a storm shelter</Chu>
      <rect width={1920} height={1080} fill="#000" opacity={0.1 * p01(t, len)} />
    </g>
  ),
  S3: ({ t }) => (
    <g><rect width={1920} height={1080} fill="#2A2E2E" /><rect y={760} width={1920} height={320} fill="#3A3430" />
      {Array.from({ length: 3 }, (_, r) => Array.from({ length: 5 }, (_, c) => <g key={`${r}${c}`} transform={`translate(${360 + c * 300 + r * 40} ${640 + r * 120})`}><rect x={-80} y={-20} width={160} height={16} fill="#8A6A48" /><rect x={-60} y={-4} width={8} height={70} fill="#555" /><rect x={52} y={-4} width={8} height={70} fill="#555" /></g>))}
      <rect x={200} y={120} width={1520} height={360} fill="#3E4A44" /><Chu x={960} y={330} s={36} font="ui" w={400} c={P.mo} o={clamp(t / 15)}>many students already picked up</Chu>
    </g>
  ),
  S4: ({ t }) => (
    <g><rect width={1920} height={1080} fill="#20282A" /><rect y={620} width={1920} height={460} fill="#3A4446" /><rect x={0} y={200} width={1920} height={420} fill="#2A3436" />
      {Array.from({ length: 9 }, (_, i) => <BongNguoi key={i} x={200 + i * 190} y={820 + (i % 2) * 30} s={0.75} tu="cui" />)}
      <rect width={1920} height={1080} fill={P.toi} opacity={0.15 + 0.05 * Math.sin(t / 9)} />
    </g>
  ),
  S5: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#1E2628" /><rect x={1060} y={200} width={340} height={640} fill="#5A6468" /><rect x={1080} y={220} width={300} height={620} fill="#F2D08A" opacity={0.25} />
      <BongNguoi x={900 + p01(t, len) * 200} y={860} s={1.1} />{[0, 1, 2].map((i) => <BongNguoi key={i} x={700 + i * 90 + p01(t, len) * 260} y={860} s={0.6} />)}
    </g>
  ),
  S6: ({ t, len }) => <g><DongBang t={t} bang={tronBang(BANG.cuu_ho, BANG.tuong_niem, p01(t, len))} mua={false} /><Truong t={t} y={800} hu={0.95} /><DaiSo t={t - 20} lon="EF5 DAMAGE" nho="most of the school destroyed · everyone inside survived" c={P.teal} /></g>,
  S7: ({ t }) => <g><DongBang t={t} bang={BANG.bao_toi} /><g opacity={0.5}><Truong t={t} y={780} s={0.5} /></g><rect width={1920} height={1080} fill={P.toi} opacity={0.35 + 0.05 * Math.sin(t / 12)} /></g>,
  S8: ({ t, len }) => <g><TroiTron t={t} /><ChamSang t={t} n={7} r={11} cy={540} rong={700} mo={0.9 * p01(t, len)} /></g>,
  S9: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#101A1E" />
      {Array.from({ length: 10 }, (_, i) => <g key={i} transform={`translate(${180 + i * 170} ${560 + (i % 3) * 60})`}><path d="M -70 0 L 0 -50 L 70 0 L 70 60 L -70 60 Z" fill="#1E2A2E" /></g>)}
      <ChamSang t={t} n={9} r={9} cy={520} rong={1300} mo={0.4 * p01(t, len)} /><Mua t={t} n={60} o={0.2} />
    </g>
  ),
  B1: ({ t, len }) => <g><DongBang t={t} bang={BANG.cu_danh} yDat={880} /><BenhVienThap t={t} vo={0} s={0.9} y={880} /><g opacity={clamp(t / 20)}><Pheu x={1620 + t * 0.4} y={880} s={0.6} t={t} mua={0.5} /></g><Chu x={960} y={980} s={30} font="ui" w={500} c={P.trang}>about 3:20 · the city's only hospital</Chu></g>,
  B2: ({ t, len }) => <g><DongBang t={t} bang={BANG.cu_danh} yDat={900} /><g transform={camT(860, 700, 1.7)}><BenhVienThap t={t} vo={0.3 + 0.7 * p01(t, len)} s={0.9} y={880} /></g><rect y={960} width={1920} height={120} fill="#3A5A66" opacity={0.6} /></g>,
  B3: ({ t }) => <g><DongBang t={t} bang={BANG.cuu_ho} yDat={880} mua={false} /><BenhVienThap t={t} vo={1} s={0.9} y={880} /><Chu x={960} y={160} s={40} font="ui" w={500} c={P.trang}>the frame held · no one there lost their life</Chu></g>,
  C7: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.cu_danh} yDat={640} />
      <path d="M 860 640 L 1060 640 L 1300 1080 L 620 1080 Z" fill="#3A3E40" /><line x1={960} y1={640} x2={960} y2={1080} stroke={P.amber} strokeWidth={6} strokeDasharray="30 30" />
      <Chu x={960} y={1040} s={34} font="ui" w={700} c={P.trang}>I-35</Chu>
      {Array.from({ length: 5 }, (_, i) => <NhaThuocDia key={i} x={1350 + i * 140} y={700 + i * 60} s={0.3 + i * 0.04} kieu={i % 3} hu={clamp(p01(t, len) * 2 - i * 0.2) * 2} den={0} />)}
      <Pheu x={1000 + t * 1.2} y={660} s={0.6} t={t} mua={0.5} />
    </g>
  ),
  C8: ({ t, len }) => <g><DongBang t={t} bang={tronBang(BANG.cu_danh, BANG.cuu_ho, p01(t, len))} /><g opacity={1 - p01(t, len) * 0.8} transform={`translate(0 ${-420 * p01(t, len)})`}><Pheu x={1300} y={760} s={0.6} t={t} mua={0.3} /></g><Chu x={960} y={980} s={32} font="ui" w={500} c={P.trang}>3:35 · ~40 minutes · ~14 miles | 23 km</Chu></g>,
  C9: ({ t }) => (
    <g><Pho t={t} bang={BANG.cuu_ho} hu={[1.6, 2, 1.8]} den={[0, 0, 0]} cuuHo />
      <g transform="translate(0 0)">{[['1,100+', 'buildings destroyed', 0], ['24', 'lives lost', 50], ['~$2 BILLION', 'costliest in Oklahoma at the time', 100]].map(([a, b, d]) => (
        <g key={a as string} opacity={clamp((t - (d as number)) / 10)}><rect x={560} y={130 + (d as number) * 2.8} width={800} height={120} rx={10} fill={P.toi} opacity={0.6} /><The t={t - (d as number)} x={960} y={200 + (d as number) * 2.8} lon={a as string} nho={b as string} s={60} c={P.amber} /></g>
      ))}</g>
    </g>
  ),
  // ================= Đoạn 5 — chỗ trú nói gì
  F1: ({ t }) => <g><Pho t={t} bang={BANG.cuu_ho} hu={[1.5, 2, 1.5]} den={[0, 0, 0]} />{[0, 1, 2].map((i) => <BongNguoi key={i} x={600 + i * 300 + t * 0.4} y={940} s={0.8} c="#E8D9A0" />)}</g>,
  F2: ({ t }) => (
    <g><rect width={1920} height={1080} fill={P.toi} />
      {[['SCHOOL', 420], ['SCHOOL', 960], ['HOSPITAL', 1500]].map(([n, x], i) => (
        <g key={i} transform={`translate(${x} 540)`} opacity={clamp((t - i * 20) / 10)}>
          <rect x={-200} y={-150} width={400} height={300} fill={P.may} stroke={P.mo} strokeWidth={4} /><Chu x={0} y={-170} s={34} font="ui" w={700}>{n as string}</Chu>
          <Chu x={0} y={-30} s={28} font="ui" w={500} c={P.do}>no safe room</Chu><Chu x={0} y={30} s={28} font="ui" w={500} c={P.do}>no basement</Chu>
        </g>
      ))}
      <Chu x={960} y={900} s={30} font="ui" w={400} c={P.mo}>NIST preliminary reconnaissance · SP 1164</Chu>
    </g>
  ),
  F3: ({ t, len }) => <g><rect width={1920} height={1080} fill="#1E2628" /><path d="M 0 1080 L 760 560 L 1160 560 L 1920 1080 Z" fill="#3A4446" /><path d="M 0 0 L 760 380 L 760 560 L 0 1080 Z" fill="#2A3234" /><path d="M 1920 0 L 1160 380 L 1160 560 L 1920 1080 Z" fill="#2A3234" /><Chu x={960} y={200} s={34} font="ui" w={500} c={P.trang} o={clamp(t / 12)}>designated hallway areas · badly damaged</Chu><DongDo y={1000} n={80} seed={7} o={0.4 + 0.6 * p01(t, len)} /></g>,
  F4: ({ t }) => <g><rect width={1920} height={1080} fill="#26302E" /><DongDo y={980} n={70} seed={9} /><PhongBeTong x={960} y={960} s={1.4} /><Chu x={960} y={200} s={36} font="ui" w={500} c={P.teal} o={clamp(t / 12)}>reinforced concrete-block walls · more likely to stand</Chu></g>,
  F5: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#2A332E" /><DongDo y={1080} n={140} seed={4} />
      {Array.from({ length: 12 }, (_, i) => <g key={i} transform={`translate(${160 + i * 150} ${400 + (i % 4) * 130})`} opacity={clamp((t - i * 4) / 8)}><rect x={-24} y={-24} width={48} height={48} fill="#8E989A" stroke={P.teal} strokeWidth={6} /></g>)}
      <DaiSo t={t - 10} lon="100+" nho="FEMA-funded safe rooms in or near the path" c={P.teal} />
    </g>
  ),
  F6: ({ t }) => <g><DongBang t={t} bang={BANG.cuu_ho} yDat={900} mua={false} /><DongDo y={1000} n={90} seed={5} /><PhongBeTong x={960} y={960} s={1.2} /><Chu x={960} y={200} s={36} font="ui" w={500} c={P.teal}>properly built · even above ground</Chu></g>,
  F7: ({ t, len }) => <g><DongBang t={t} bang={tronBang(BANG.cuu_ho, BANG.tuong_niem, p01(t, len))} yDat={900} mua={false} /><DongDo y={1000} n={60} seed={6} /><PhongBeTong x={960} y={960} s={1.2} cua={p01(t, len)} nguoi={3 * clamp(p01(t, len) * 2 - 0.4)} /></g>,
  F8: ({ t }) => <g><DongBang t={t} bang={BANG.cuu_ho} yDat={900} mua={false} /><g transform="translate(0 40)"><PhongBeTong x={900} y={940} s={1.6} manh /></g><Chu x={960} y={180} s={34} font="ui" w={500} c={P.trang}>Newcastle · hollow gaps in the walls</Chu></g>,
  F9: ({ t }) => (
    <g><rect width={1920} height={1080} fill="#2E3434" /><rect x={560} y={200} width={800} height={700} fill="#5E6A6E" stroke="#3E4A4E" strokeWidth={10} />
      <rect x={1180} y={500} width={80} height={120} rx={10} fill="#8A8A80" /><line x1={1220} y1={560} x2={1300 + Math.sin(t / 6) * 8} y2={560} stroke="#AAA" strokeWidth={10} />
      <Chu x={960} y={980} s={34} font="ui" w={500} c={P.amber} o={clamp(t / 12)}>older doors and latches · not strong enough</Chu>
    </g>
  ),
  F10: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#3A3E3C" /><rect x={560} y={420} width={800} height={300} fill="#5A6264" stroke={P.teal} strokeWidth={6} />
      <rect x={560} y={420} width={800} height={300} fill="#3A6A80" opacity={0.3 * p01(t, len)} />
      <g transform={`translate(${960 - 300 + p01(t, len) * 200} 560) rotate(90)`}><Xe x={0} y={0} s={2.2} den={false} /></g>
      <Chu x={960} y={980} s={34} font="ui" w={500} c={P.amber}>garage-floor shelters · flooding · blocked by a car</Chu>
    </g>
  ),
  F11: ({ t, len }) => (
    <g><Pho t={t} bang={BANG.cuu_ho} hu={[1.4, 1.8, 1.4]} den={[0, 0, 0]} cuuHo />
      <g transform="translate(1300 700)"><rect x={-160} y={-200} width={320} height={260} rx={10} fill="#E8E2D4" />{Array.from({ length: 6 }, (_, i) => <g key={i}><line x1={-120} y1={-150 + i * 36} x2={80} y2={-150 + i * 36} stroke="#5A5A52" strokeWidth={6} /><rect x={96} y={-164 + i * 36} width={24} height={24} fill={i < Math.floor(p01(t, len) * 7) ? P.teal : 'none'} stroke="#5A5A52" strokeWidth={3} /></g>)}</g>
      <BongNguoi x={1100} y={960} s={1} c="#E8D9A0" />
    </g>
  ),
  F12: ({ t, len }) => <g><rect width={1920} height={1080} fill="#2A332E" /><g transform={camT(960, 700, 2.4)}><NapHam x={960} y={760} mo={p01(t, len)} /></g></g>,
  F13: ({ t }) => <g><DongBang t={t} bang={BANG.bao_toi} yDat={860} /><NhaThuocDia x={960} y={860} s={1.2} kieu={0} gara="phai" den={0.5} /><Chu x={960} y={180} s={34} font="ui" w={500} c={P.trang}>ordinary homes · designed for winds in the EF1 range</Chu></g>,
  F14: ({ t }) => (
    <g><rect width={1920} height={1080} fill="#14181A" /><rect x={720} y={160} width={480} height={760} fill="#2A2622" stroke="#3A342E" strokeWidth={12} />
      <line x1={960} y1={160} x2={960} y2={920} stroke="#1A1612" strokeWidth={6} /><circle cx={930} cy={560} r={10} fill="#6A5A48" /><circle cx={990} cy={560} r={10} fill="#6A5A48" />
      <rect width={1920} height={1080} fill={P.toi} opacity={0.25 + 0.05 * Math.sin(t / 15)} />
    </g>
  ),
  F15: ({ t }) => (
    <g><DongBang t={t} bang={BANG.bao_toi} yDat={820} mua={false} />
      <Truong t={t} x={420} y={820} s={0.32} /><g transform="translate(960 820)"><rect x={-150} y={-140} width={300} height={140} fill="#4A5A5C" /></g><NhaThuocDia x={1500} y={820} s={0.55} kieu={2} />
      {[420, 960, 1500].map((x, i) => <g key={i} transform={`translate(${x} 960)`} opacity={clamp((t - i * 15) / 10)}><rect x={-90} y={-36} width={180} height={72} fill="none" stroke={P.teal} strokeWidth={4} strokeDasharray="10 8" /><Chu x={0} y={10} s={24} font="ui" w={500} c={P.teal}>safe room?</Chu></g>)}
      <Chu x={960} y={180} s={40} font="ui" w={600} c={P.amber} o={clamp((t - 50) / 15)}>strictly voluntary</Chu>
    </g>
  ),
  // ================= Đoạn 6 — bài học + tưởng niệm
  A1: ({ t, len }) => <g><Pho t={t} bang={BANG.tuong_niem} /><NapHam x={1400} y={980} s={0.9} mo={p01(t, len)} /><BongNguoi x={1250 + p01(t, len) * 120} y={980} s={0.7} /></g>,
  A2: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#3A3430" /><rect x={560} y={200} width={800} height={700} fill="#4E4640" stroke="#2A2420" strokeWidth={8} />
      <BongNguoi x={960} y={880} s={1.1} tu="cui" /><Chu x={960} y={160} s={34} font="ui" w={500} c={P.trang}>small interior room · lowest floor · no windows</Chu>
      <rect width={1920} height={1080} fill={P.amber} opacity={0.04 * p01(t, len)} />
    </g>
  ),
  A3: ({ t }) => <g><DongBang t={t} bang={BANG.bao_toi} /><Xe x={960 - t * 0.6} y={900} s={2} den /><XeX t={t} /></g>,
  A4: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill="#3A4436" /><g transform={camT(960, 700, 2)}><NapHam x={960} y={760} /></g>
      <g transform="translate(1500 400)" opacity={clamp(t / 12)}><rect x={-180} y={-120} width={360} height={240} fill="#E8E2D4" /><Chu x={0} y={-50} s={30} font="ui" w={700} c="#2A2A2A">SHELTER</Chu><Chu x={0} y={0} s={30} font="ui" w={700} c="#2A2A2A">REGISTERED</Chu><rect x={-40} y={40} width={80} height={50} fill={P.teal} opacity={clamp((t - 30) / 10)} /></g>
      <rect width={1920} height={1080} fill="#000" opacity={0.08 * p01(t, len)} />
    </g>
  ),
  A5: ({ t, len }) => (
    <g><DongBang t={t} bang={BANG.tuong_niem} yDat={860} mua={false} /><Truong t={t} x={700} y={860} s={0.6} />
      <g transform="translate(1450 860)"><rect x={-220} y={-420} width={440} height={420} fill="#5A6470" />{Array.from({ length: 12 }, (_, i) => <rect key={i} x={-180 + (i % 4) * 100} y={-380 + Math.floor(i / 4) * 120} width={60} height={70} fill="#9AB8C8" opacity={0.6} />)}</g>
      <BongNguoi x={1080 + p01(t, len) * 40} y={1000} s={1} tu="nhin" />
    </g>
  ),
  N1: ({ t, len }) => <g><Pho t={t} bang={BANG.tuong_niem} zoom={0.05 * p01(t, len)} moGan={3} /></g>,
  N2: ({ t, len }) => (
    <g><TroiTron t={t} bang={BANG.tuong_niem} />
      <ChamSang t={t} n={36} cy={380} rong={1300} r={7} mo={0.6 * p01(t, len)} c="#F2E2D2" />
      <ChamSang t={t} n={24} cy={720} rong={1000} r={9} mo={0.5 * p01(t, len)} c="#F6D9A8" />
      <Chu x={960} y={980} s={30} font="ui" w={400} c={P.trang} o={clamp((t - 60) / 30) * (1 - clamp((t - len + 40) / 30))}>May 20, 2013 · May 3, 1999</Chu>
    </g>
  ),
};

// bản nâng các cảnh phẳng (công thức hình mới) đè lên bản cũ
Object.assign(S, NANG);
// cảnh 3D Blender (21 cảnh chính) đè lên bản 2D
Object.assign(S, S3D);

// ---------- cảnh chèn "<id>i": cảnh gốc phóng gần + dải số liệu đặt trên cảnh (không phủ tối cả khung). Nguồn: 02-bang-du-kien.md.
const THE_CHEN: Record<string, [string, string?]> = {
  M1i: ['3:01 PM', 'Monday · May 20, 2013'], M2i: ['TORNADO EMERGENCY', 'exceedingly rare situations'], M3i: ['ONLY TWICE BEFORE', '1999 · 2003 · per NIST'],
  M4i: [''], M8i: ['SCHOOL · STORE · BUSINESS', 'where others were lost'], M9i: ['A SAFE PLACE TO GO', 'what a warning cannot provide'],
  H1i: ['~60 TORNADOES', 'May 3, 1999 · largest outbreak in state records'], H2i: ['38 MILES', '61 km · Bridge Creek → SW Oklahoma City → north Moore'],
  H4i: ['300+ mph', '480+ km/h · mobile Doppler radar'], H5i: ['RATED BY DAMAGE', 'F5 damage: under 1% of the damaged area'],
  H7i: ['~¼ MILE', '~400 m · about a dozen cars carried'], H9i: ['583', 'injured · estimate'], T1i: ['MAY 8, 2003', 'Moore struck again'],
  T2i: ['21 MIN', 'of warning'], T6i: ['EF SCALE', 'replaced the F scale in 2007'], K1i: ['≈ 10,000', 'safe rooms funded · Oklahoma'],
  K2i: ['3,000+', 'registered home shelters · Moore'], D1i: ['EF4 · MAY 19', 'near Shawnee'], D2i: ['~58,000', 'people in Moore'],
  D3i: ['~400 LEADERS', '56 counties · 2 states'], D4i: ['BUSES HELD', 'students sheltered at school'], D6i: ['DRYLINE', 'very dry air meets moist air'],
  D8i: ['1 IN 4', 'false alarms in Moore'], D10i: ['36 MIN', 'of warning when it entered Moore'], D11i: ['3:01 PM', 'Tornado Emergency'],
  D12i: ['6×', 'outdoor sirens'], D13i: ['SHELTER IN PLACE', 'unless in a mobile home'], C1i: [''], C2i: ['1+ MILE WIDE', '1.6+ km · moving over 20 mph | 32 km/h'],
  C3i: ['200+ mph', '320+ km/h · estimated winds · EF5'], C4i: ['~10 TONS', 'lifted ~½ mile | 800 m'], C5i: ['1999 · 2003 · 2013', 'close, partly overlapping paths'],
  C6i: ['NOT ANSWERED', 'in the official reports'], S1i: ['2 SCHOOLS', 'a few minutes apart'], S6i: ['EVERYONE SURVIVED', 'first school · EF5 damage'],
  B2i: ['SHELL BREACHED', 'hospital stopped working'], C7i: ['I-35', 'homes east of the highway'], C8i: ['~14 MILES', '~23 km · ~40 minutes on the ground'],
  C9i: ['~$2 BILLION', 'costliest in Oklahoma at the time'], F2i: ['NO SAFE ROOM', 'no basement · 3 buildings'], F4i: ['STILL STANDING', 'small interior rooms'],
  F5i: ['100+', 'FEMA-funded safe rooms'], F7i: ['BUILT AFTER 1999', 'rode out 2013 inside'], F8i: ['FLYING METAL', 'punched through · family survived'],
  F9i: ['DOORS · LOCKS', 'not strong enough'], F11i: ['REGISTER', 'so rescuers check first'], F12i: ['PROPERLY BUILT', 'it protected them'],
  F13i: ['EF1 RANGE', 'design winds for ordinary homes'], F14i: ['4 MORE', 'a convenience store · a business'], F15i: ['NO CODE REQUIRED IT', 'school · business · home'],
  A1i: ['BASEMENT · SHELTER · SAFE ROOM', ''], A2i: ['AWAY FROM WINDOWS', 'lowest floor · interior room'], A4i: ['KEEP THE EXIT CLEAR', ''],
  A5i: ['WHERE IS THE SAFE PLACE?', 'school · workplace'], N1i: ['30+ MIN', 'of warning in 2013'],
};
const ids = (timeline as { shots: { id: string }[] }).shots.map((s) => s.id);
for (const id of ids) {
  if (!id.endsWith('i') || S[id]) continue;
  const goc = S[id.slice(0, -1)];
  const [lon, nho] = THE_CHEN[id] ?? [''];
  S[id] = (p) => (
    <g>
      <g transform={camT(960 + Math.sin(p.t / 40) * 60, 500 + Math.sin(p.t / 25) * 12, 1.35 + 0.003 * p.t)}>{goc ? React.createElement(goc, p) : null}</g>
      {lon ? <DaiSo t={p.t + 12} lon={lon} nho={nho} /> : null}
    </g>
  );
}

// ---------- đồng hồ HUD (đoạn 20/5): vẽ ngoài lớp máy quay
const CO_GIO = new Set(['D9', 'D10', 'D11', 'D12', 'C1', 'C2', 'C3', 'C4', 'S1', 'S2', 'S4', 'S5', 'B1', 'B2', 'C7', 'C8']);

// ---------- lớp hoàn thiện chung (công thức đợt 1–2): tông màu theo đoạn phim, ánh sáng trên, sương chân khung, viền tối góc.
// Cảnh dùng CanhPho (Pho) đã có PhuTong riêng → không phủ tông lần hai.
const CO_PHO = new Set(['M4', 'M5', 'M9', 'T5', 'D2', 'D8', 'D13', 'F1', 'F11', 'A1', 'N1']);
/** Bảng màu theo giây phim (color script): khớp mốc các đoạn của kịch bản bản 9. */
const bangDoan = (x: number) => x < 181 ? BANG.bao_toi
  : x < 230 ? tronBang(BANG.chieu_yen, BANG.bao_toi, clamp((x - 200) / 30))
    : x < 260 ? tronBang(BANG.bao_toi, BANG.cu_danh, clamp((x - 245) / 15))
      : x < 433 ? BANG.cu_danh
        : x < 552 ? BANG.cuu_ho : BANG.tuong_niem;
const HoanThien: React.FC<{ x: number; phu: boolean }> = ({ x, phu }) => {
  const bang = bangDoan(x);
  return (
    <g>
      <defs>
        <linearGradient id="ep2-tren" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={bang.troi.sang} stopOpacity={0.12} /><stop offset="0.5" stopColor={bang.troi.sang} stopOpacity={0} />
        </linearGradient>
        <linearGradient id="ep2-chan" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={bang.troi.chan} stopOpacity={0} /><stop offset="1" stopColor={bang.troi.chan} stopOpacity={0.16} />
        </linearGradient>
        <radialGradient id="ep2-goc" cx="0.5" cy="0.5" r="0.75">
          <stop offset="0.55" stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={0.5} />
        </radialGradient>
      </defs>
      {phu ? <rect width={1920} height={1080} fill={bang.phu} opacity={bang.phuO * 0.8} /> : null}
      <rect width={1920} height={540} fill="url(#ep2-tren)" style={{ mixBlendMode: 'screen' }} />
      <rect y={700} width={1920} height={380} fill="url(#ep2-chan)" />
      <rect width={1920} height={1080} fill="url(#ep2-goc)" />
    </g>
  );
};

// ---------- máy quay thở: mọi cảnh đẩy vào chậm + trượt ngang liên tục (luật B5: không đứng hình > 1 s)
const THO: Record<string, F> = {};
for (const [id, C] of Object.entries(S)) {
  const huong = (id.charCodeAt(0) + id.length) % 2 ? 1 : -1;
  const goc = id.endsWith('i') ? id.slice(0, -1) : id;
  THO[id] = (p) => {
    const tg = (x: number, chuKy: number) => { const u = ((x % chuKy) + chuKy) % chuKy / chuKy; return u < 0.5 ? 4 * u - 1 : 3 - 4 * u; };
    const s = 1.065 + 0.025 * tg(p.t, 360);
    const dx = huong * 26 * tg(p.t + 60, 220);
    const dy = 9 * tg(p.t + 30, 160);
    return (
      <g>
        <g transform={camT(960 + dx, 540 + dy, s)}>{React.createElement(C, p)}</g>
        <HoanThien x={sec(p.f)} phu={!CO_PHO.has(goc)} />
        {CO_GIO.has(goc) ? <DongHo gio={gio2013(sec(p.f))} /> : null}
        <VanHat t={p.t} />
      </g>
    );
  };
}
export const SHOTS = THO;
