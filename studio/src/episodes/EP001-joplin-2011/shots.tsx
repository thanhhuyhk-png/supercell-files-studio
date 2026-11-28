import React from 'react';
import { Img, staticFile } from 'remotion';
import { ShotProps, camT } from '../../engine';
import timeline from './timeline.json';
import {
  P, NenBao, Chu, The, DongHo, gioTheoGiay, BongNguoi, Pheu, BanDo, NhaGo, CuaHangHop, BenhVien, KhungThep, Cot, ThangEF,
  ThangBaoDong, Coi, ChumRadar, CanhMai, Lich, NguonTin, PhongAnToan, XeX, HoSo, TroiChieu, clamp, kf, diemTren, VAO, RA,
} from './kit';
import { BANDO } from './bando-data';

// EP001 Joplin 2011 — 118 cảnh. Mỗi cảnh là hàm thuần của đồng hồ riêng t (khung). Cảnh chèn "<id>i" = cảnh gốc phóng gần
// + thẻ chi tiết lấy từ chính câu đang đọc (để B4 duyệt bố cục; nội dung thẻ cuối cùng chốt theo bảng dữ kiện).
type F = React.FC<ShotProps>;
const p01 = (t: number, len: number) => clamp(t / Math.max(1, len));
const gio = (f: number) => gioTheoGiay(f / 30);
/** Vị trí lốc trên đường đi theo giây phim: 5:34 chạm đất (0) → 5:36 ngoại ô tây → 5:38 vào ranh giới (VAO) → khoảng 5:50 rời thành phố (RA). */
const pGio = (f: number) => kf(f / 30, [[237.6, 0], [250.4, VAO * 0.75], [254.2, VAO], [456, RA]], (x) => x);
const CamDay: React.FC<{ t: number; len: number; tu?: number; den?: number; cx?: number; cy?: number; children: React.ReactNode }> =
  ({ t, len, tu = 1, den = 1.08, cx = 960, cy = 540, children }) => <g transform={camT(cx, cy, kf(t, [[0, tu], [len, den]]))}>{children}</g>;

const S: Record<string, F> = {
  // ---------- 1 mở lạnh
  O1: ({ t, len }) => (
    <g>
      <NenBao t={t} />
      <g clipPath="inset(0)"><g transform="translate(-480 0)"><CuaHangHop t={t} phase={0.2 + 0.2 * p01(t, len)} s={0.55} y={860} /></g></g>
      <g transform="translate(480 0)"><NhaGo t={t} s={0.6} y={720} matMai={0.6} tangHam nguoi="ham" /></g>
      <line x1={960} y1={0} x2={960} y2={1080} stroke={P.teal} strokeWidth={4} />
      <Pheu x={960} y={560} s={0.5} t={t} />
    </g>
  ),
  O2: ({ t, len }) => <g><NenBao t={t} /><BanDo t={t} p={kf(t, [[0, 0.01], [len, RA]])} nghieng={0.5} /><Chu x={960} y={140} s={44} font="ui" w={500}>6 miles | 9.7 km across the city</Chu></g>,
  O3: ({ t, len }) => <g><NenBao t={t} chop /><CamDay t={t} len={len}><CuaHangHop t={t} phase={0.15 + 0.85 * p01(t, len)} /></CamDay></g>,
  O4: ({ t, len }) => <g><NenBao t={t} /><CamDay t={t} len={len} cy={760}><NhaGo t={t} matMai={0.4 + 0.6 * p01(t, len)} tangHam nguoi="ham" /></CamDay></g>,
  O5: ({ t, len }) => (
    <g><NenBao t={t} />
      <g opacity={0.35}><CuaHangHop t={t} phase={0.3} s={0.8} /></g>
      <rect x={560} y={240} width={800} height={600} fill="none" stroke={P.teal} strokeWidth={6} />
      <g clipPath="url(#o5c)"><NhaGo t={t} s={0.7} y={720} tangHam nguoi="ham" /></g>
      <Chu x={960} y={180} s={44} font="ui" w={500} c={P.teal}>{p01(t, len) > 0.3 ? 'LOOK THROUGH THE WALLS' : ''}</Chu>
    </g>
  ),
  // ---------- 2 quy mô
  Q1: ({ t }) => <g><rect width={1920} height={1080} fill={P.toi} /><BanDo t={t} p={1} dem={1} denSang={1} nghieng={0.5} /><The t={t} y={170} lon="158" nho="lives lost · more than 1,000 injured" s={110} /></g>,
  Q2: ({ t }) => (
    <g><rect width={1920} height={1080} fill={P.bg} />
      <line x1={260} y1={600} x2={1660} y2={600} stroke={P.trang} strokeWidth={4} />
      {[[1953, 360], [2011, 1560]].map(([y, x]) => <g key={y}><circle cx={x} cy={600} r={18} fill={P.amber} /><Chu x={x} y={680} s={48} font="ui" w={500}>{String(y)}</Chu></g>)}
      <The t={t} y={420} lon="100+" nho="first since 1953 · costliest building damage on record" s={100} />
    </g>
  ),
  Q3: ({ t, len }) => <g><TroiChieu t={t} /><CamDay t={t} len={len}><BanDo t={t} nghieng={0.42} /></CamDay><The t={t} y={170} lon="50,175" nho="people in Joplin" s={90} c={P.teal} /></g>,
  Q7: ({ t, len }) => <g><NenBao t={t} /><BanDo t={t} p={1} truongGio={0.4 * p01(t, len)} nghieng={0.9} /><The t={t} y={160} lon="4 in 10" nho="lived inside the damage area" s={90} /></g>,
  Q4: ({ t, len }) => (
    <g><TroiChieu t={t} may={0.1} />
      <path d={`M 0 760 Q 480 ${640 - p01(t, len) * 40} 960 700 T 1920 680 L 1920 1080 L 0 1080 Z`} fill={P.dat} />
      {[0, 1, 2].map((i) => <path key={i} d={`M ${200 + i * 200} 300 q 300 80 500 ${200 + i * 30}`} stroke={P.mo} strokeWidth={5} strokeDasharray="14 12" fill="none" opacity={0.6} />)}
      <Chu x={960} y={180} s={40} font="ui" w={500} c={P.mo}>a common belief: the land protects the city</Chu>
    </g>
  ),
  Q8: ({ t }) => <g><TroiChieu t={t} may={0.05} /><rect width={1920} height={1080} fill={P.toi} opacity={0.6} /><The t={t} lon="NO SCIENTIFIC BASIS" nho="federal engineering investigation" s={96} c={P.teal} /></g>,
  Q5: ({ t, len }) => (
    <g><NenBao t={t} /><BanDo t={t} nghieng={0.9} /><The t={t} y={140} lon="1971" nho="the only EF2+ tornado to hit the city, 1950 – spring 2011" s={80} /></g>
  ),
  Q6: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><ThangEF t={t} sang={t > 30 ? [2, 3, 4, 5] : []} /><Chu x={960} y={180} s={40} font="ui" w={500}>rated by the damage they cause</Chu></g>,
  Q9: ({ t, len }) => <g><NenBao t={t} /><BanDo t={t} nghieng={0.9} zoom={kf(t, [[0, 0.16], [len, 0.085]])} cx={BANDO.duongDi[2][0]} cy={BANDO.duongDi[2][1]} banKinh={1} nhan={false} /><The t={t} y={130} lon="182" nho="EF2+ tornadoes within 80 miles | 129 km" s={80} /></g>,
  W1: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><CanhMai t={t} /><Chu x={960} y={860} s={36} font="ui" w={400}>fast air over the top → lift</Chu></g>,
  W2: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><g transform={camT(960, 520, 1.3)}><CanhMai t={t} mai /></g><Chu x={960} y={940} s={36} font="ui" w={400} c={P.amber}>the roof is pulled up</Chu></g>,
  // ---------- 3 leo thang
  E1: ({ t }) => <g><TroiChieu t={t} may={0.25} /><Chu x={960} y={160} s={36} font="ui" w={400} c={P.trang} o={0.8}>Sunday afternoon · relatively calm</Chu></g>,
  E2: ({ t, len }) => <g><NenBao t={t} /><BanDo t={t} nghieng={0.85} zoom={1.1} /><rect width={1920} height={1080} fill={P.amber} opacity={0.1 + 0.05 * Math.sin(t * 0.1)} /><Chu x={960} y={1010} s={30} font="ui" w={500} c={P.amber}>all of southwest Missouri</Chu><ThangBaoDong t={t} bac={1} /></g>,
  E3: ({ t }) => (
    <g><rect width={1920} height={1080} fill={P.toi} />
      {Array.from({ length: 5 }, (_, i) => <circle key={i} cx={960} cy={540} r={120 + i * 110} fill="none" stroke={P.teal} strokeWidth={2} opacity={0.3} />)}
      <line x1={960} y1={540} x2={960 + Math.cos(t * 0.06) * 600} y2={540 + Math.sin(t * 0.06) * 600} stroke={P.teal} strokeWidth={4} />
      <path d="M 1100 420 q 120 -40 200 60 q 40 120 -80 160 q -140 20 -160 -80 Z" fill={P.do} opacity={0.6} />
      <ThangBaoDong t={t} bac={2} />
    </g>
  ),
  E4: ({ t, f }) => (
    <g><NenBao t={t} /><BanDo t={t} nghieng={0.9}>
      <g clipPath="url(#bdCity)">{f < 159 * 30
        ? <rect x={diemTren(0.2)[0]} y={0} width={2000} height={diemTren(0.2)[1]} fill={P.do} opacity={0.32} />
        : <rect x={-2000} y={-2000} width={6000} height={6000} fill={P.do} opacity={0.32} />}</g>
    </BanDo><ThangBaoDong t={t} bac={3} /><Chu x={960} y={1010} s={30} font="ui" w={500} c={P.do}>{f < 159 * 30 ? 'warning: western Jasper County · northeast Joplin' : 'warning: the entire city'}</Chu></g>
  ),
  E5: ({ t }) => <g><TroiChieu t={t} may={0.1} /><rect width={1920} height={1080} fill={P.toi} opacity={0.35} /><Coi t={t} keu /></g>,
  E6: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill={P.bg} /><The t={t} lon="17 min" nho="from the 5:17 warning to the 5:34 touchdown" s={160} c={P.teal} />
      <rect x={460} y={760} width={1000} height={16} fill={P.may} /><rect x={460} y={760} width={1000 * p01(t, len)} height={16} fill={P.teal} />
      <Chu x={460} y={820} s={28} font="ui" a="start" w={400}>5:17</Chu><Chu x={1460} y={820} s={28} font="ui" a="end" w={400}>5:34</Chu></g>
  ),
  E7: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><Cot t={t} max={20} items={[{ nhan: 'Joplin 2011', gt: 17, c: P.teal }, { nhan: 'U.S. average 2008', gt: 14, c: P.mo }]} /></g>,
  E8: ({ t }) => <g><TroiChieu t={t} may={0.05} /><rect width={1920} height={1080} fill={P.toi} opacity={0.45} /><NhaGo t={t} s={0.8} y={820} nguoi="khach" /><Chu x={960} y={180} s={64} c={P.amber}>17 minutes. Why not enough?</Chu></g>,
  E13: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><Lich t={t} /></g>,
  E9: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><NguonTin t={t} /><Chu x={960} y={960} s={34} font="ui" w={400}>a siren cannot say where, or how bad</Chu></g>,
  E10: ({ t, len }) => <g><NenBao t={t} /><BanDo t={t} tangHam nghieng={0.7} zoom={kf(t, [[0, 1.1], [len, 1]])} /><The t={t} y={140} lon="82%" nho="of homes had no basement" s={90} c={P.do} /></g>,
  E14: ({ t }) => <g><rect width={1920} height={1080} fill={P.toi} /><The t={t} lon="NO PUBLIC STORM SHELTERS" nho="in the city or the county" s={84} c={P.amber} /></g>,
  E12: ({ t }) => (
    <g><NenBao t={t} chop /><Pheu x={1500} y={760} s={0.6} t={t} mua={0.5} />
      <rect y={760} width={1920} height={320} fill={P.dat} />
      {[500, 640, 820].map((x, i) => <BongNguoi key={i} x={x} y={820} s={1.1 - i * 0.1} tu="nhin" />)}
    </g>
  ),
  E11: ({ t }) => (
    <g><rect width={1920} height={1080} fill="#2B2620" />
      <BongNguoi x={960} y={880} s={1.4} />
      {[['BASEMENT', 420, true], ['INTERIOR ROOM', 960, false], ['HALLWAY', 1500, false]].map(([k, x, cam]) => (
        <g key={k as string} transform={`translate(${x} 300)`} opacity={clamp(t / 10)}>
          <rect x={-200} y={-60} width={400} height={120} rx={12} fill={P.may} stroke={cam ? P.do : P.teal} strokeWidth={4} />
          <Chu x={0} y={14} s={34} font="ui" w={500}>{k as string}</Chu>
          {cam ? <line x1={-200} y1={-60} x2={200} y2={60} stroke={P.do} strokeWidth={8} /> : null}
        </g>
      ))}
    </g>
  ),
  // ---------- 4 cú đánh (đồng hồ chạy liên tục)
  S1: ({ t, f }) => <g><NenBao t={t} chop /><BanDo t={t} p={pGio(f)} nghieng={0.5} zoom={1.3} cx={760} /></g>,
  S2: ({ t, f }) => <g><NenBao t={t} chop /><Pheu x={960} y={860} s={1.2} t={t} mua={0.85} /><rect y={860} width={1920} height={220} fill={P.dat} /></g>,
  S3: ({ t, f }) => (
    <g><NenBao t={t} chop /><BanDo t={t} p={pGio(f)} nghieng={0.6} zoom={1.8} cx={diemTren(VAO)[0]} cy={diemTren(VAO)[1]}>
      <circle cx={diemTren(VAO)[0]} cy={diemTren(VAO)[1]} r={(t * 6) % 300} fill="none" stroke={P.amber} strokeWidth={6} opacity={1 - ((t * 6) % 300) / 300} />
    </BanDo></g>
  ),
  S4: ({ t, f, len }) => <g><NenBao t={t} chop /><CamDay t={t} len={len}>{[-560, 0, 560].map((x) => <NhaGo key={x} t={t} x={960 + x} s={0.5} y={760} matMai={0.2} />)}</CamDay></g>,
  S5: ({ t, f, len }) => <g><rect width={1920} height={1080} fill={P.bg} /><NhaGo t={t} tachNoi={p01(t, len)} luc matMai={0.2 * p01(t, len)} /><Chu x={120} y={140} s={36} font="ui" a="start" w={500} c={P.teal}>SLOW · roof → walls → foundation</Chu></g>,
  S6: ({ t, f, len }) => <g><rect width={1920} height={1080} fill={P.bg} /><g transform={camT(680, 460, 2.2)}><NhaGo t={t} tachNoi={0.4 + 0.6 * p01(t, len)} /></g><Chu x={960} y={980} s={36} font="ui" w={500} c={P.amber}>failure at the joints</Chu></g>,
  S7: ({ t, f }) => <g><NenBao t={t} chop /><NhaGo t={t} dai /><Chu x={960} y={160} s={36} font="ui" w={500} c={P.teal}>hurricane connectors</Chu></g>,
  S8: ({ t, f, len }) => <g><NenBao t={t} chop /><g transform={camT(960, 560, 1.4)}><NhaGo t={t} matMai={1} nguoi="phong" /></g><Chu x={960} y={980} s={34} font="ui" w={500}>interior room · lowest floor · away from windows</Chu></g>,
  S9: ({ t, f }) => <g><NenBao t={t} chop /><BanDo t={t} p={pGio(f)} nghieng={0.9} bieuTuong /></g>,
  S10: ({ t, f }) => <g><NenBao t={t} chop /><BenhVien t={t} vo={f / 30 > 380 ? 0.8 : 0.1} toi={f / 30 > 380 ? 1 : 0} /></g>,
  S11: ({ t, f, len }) => <g><NenBao t={t} chop /><g transform={camT(960, 560, 1.25)}><BenhVien t={t} vo={p01(t, len)} /></g><Chu x={120} y={140} s={36} font="ui" a="start" w={500} c={P.teal}>SLOW · frame stands, shell breaks</Chu></g>,
  S12: ({ t, f, len }) => <g><rect width={1920} height={1080} fill={P.bg} /><BenhVien t={t} vo={1} heThong={p01(t, len)} toi={0.6} /></g>,
  S13: ({ t, f }) => <g><NenBao t={t} chop /><g transform={camT(960, 500, 2.1)}><BenhVien t={t} vo={0.7} giuTang /></g><Chu x={960} y={980} s={34} font="ui" w={500} c={P.teal}>impact-resistant windows · most held</Chu></g>,
  S14: ({ t, f }) => (
    <g><NenBao t={t} chop />
      {Array.from({ length: 80 }, (_, i) => { const x = (i * 97 + t * 22) % 2000 - 40; return <circle key={i} cx={x} cy={300 + ((i * 53) % 500) + Math.sin(t * 0.1 + i) * 20} r={4 + (i % 4)} fill={P.mo} opacity={clamp((x + 40) / 160) * clamp((1960 - x) / 160)} />; })}
      <Chu x={960} y={960} s={34} font="ui" w={500}>roof gravel becomes flying debris</Chu>
    </g>
  ),
  S22: ({ t }) => <g><rect width={1920} height={1080} fill={P.toi} /><g opacity={0.3}><BenhVien t={t} vo={0.8} /></g><The t={t} lon="NOT REQUIRED" nho="codes then: no debris resistance for a hospital's outer shell" s={90} c={P.amber} /></g>,
  S15: ({ t, f }) => <g><NenBao t={t} chop /><CuaHangHop t={t} phase={0.05} s={0.9} /></g>,
  S16: ({ t, f, len }) => <g><rect width={1920} height={1080} fill={P.bg} /><CuaHangHop t={t} phase={p01(t, len)} matCat /><Chu x={120} y={140} s={36} font="ui" a="start" w={500} c={P.teal}>SLOW · roof lifts → walls lose bracing → walls fall</Chu></g>,
  S17: ({ t }) => <g><rect width={1920} height={1080} fill={P.toi} /><g opacity={0.25}><CuaHangHop t={t} phase={0} /></g><The t={t} lon="~115–120 mph" nho="code-level roof connections | ~185–193 km/h" s={110} c={P.amber} /></g>,
  S18: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><g transform="translate(960 540) scale(1 0.8) translate(-960 -540)"><CuaHangHop t={t} phase={0} khuTru /></g><Chu x={960} y={180} s={34} font="ui" w={500}>designated shelter spot · no design standard</Chu></g>,
  S19: ({ t, len }) => <g><NenBao t={t} /><KhungThep t={t} rach={0.3 + 0.5 * p01(t, len)} /></g>,
  S20: ({ t, f }) => <g><NenBao t={t} /><BanDo t={t} p={pGio(f)} nghieng={0.9} /></g>,
  S21: ({ t }) => <g><NenBao t={t} /><BanDo t={t} p={1} nghieng={0.5} zoom={0.42} cx={diemTren(0.5)[0]} cy={diemTren(0.5)[1]} nhan={false} /><The t={t} y={150} lon="22+ miles" nho="on the ground · up to 1 mile wide | 35+ km · 1.6 km" s={80} /></g>,
  // ---------- 5 hậu quả
  A1: ({ t }) => <g><rect width={1920} height={1080} fill={P.toi} /><BanDo t={t} p={1} dem={1} nghieng={0.9} /><Chu x={960} y={150} s={40} font="ui" w={500} c={P.mo}>power · water · gas: out</Chu></g>,
  A2: ({ t }) => <g><rect width={1920} height={1080} fill={P.toi} /><BanDo t={t} dem={1} nghieng={0.6}>{[0.12, 0.24, 0.4].map((q, i) => <circle key={i} cx={diemTren(q)[0]} cy={diemTren(q)[1] - 40} r={30} fill="#FFD9A0" opacity={clamp(t / 20 - i * 0.3)} />)}</BanDo><The t={t} y={150} lon="24 h" nho="critical facilities restored" s={80} c={P.teal} /></g>,
  A3: ({ t }) => (
    <g><rect width={1920} height={1080} fill={P.bg} />
      {Array.from({ length: 10 }, (_, i) => <circle key={i} cx={510 + i * 100} cy={640} r={30} fill={i < 8 ? '#FFD9A0' : P.may} opacity={i < 8 ? 0.85 + 0.15 * Math.sin(t * 0.08 + i) : 0.6} />)}
      <The t={t} y={240} lon="8+ in 10" nho="lives lost tied to damaged or failing buildings" s={90} />
    </g>
  ),
  A4: ({ t }) => <g><NenBao t={t} /><BanDo t={t} p={1} nghieng={0.5} bieuTuong /><The t={t} y={140} lon="7,400+" nho="homes damaged · 550+ other buildings" s={80} /></g>,
  A5: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><Cot t={t} max={5} items={[{ nhan: 'under 60', gt: 1, c: P.mo, chu: '1×' }, { nhan: '60 and older', gt: 4, c: P.amber, chu: '~4×' }]} /></g>,
  A6: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><ChumRadar t={t} /></g>,
  A12: ({ t }) => (
    <g><rect width={1920} height={1080} fill={P.bg} />
      <rect x={660} y={200} width={600} height={720} rx={16} fill={P.trang} opacity={0.92} />
      {Array.from({ length: 8 }, (_, i) => <g key={i}><rect x={720} y={270 + i * 76} width={360} height={14} fill={P.mo} /><Chu x={1180} y={286 + i * 76} s={30} font="ui" w={500} c={P.toi}>{`EF${[1, 2, 3, 2, 4, 3, 1, 2][i]}`}</Chu></g>)}
      <Chu x={960} y={980} s={34} font="ui" w={500}>winds estimated from the damage</Chu>
    </g>
  ),
  A7: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><Cot t={t} max={240} items={[{ nhan: 'NWS · estimated', gt: 200, c: P.amber, chu: '200+ mph' }, { nhan: 'investigators · ±25%', gt: 175, c: P.teal, chu: '~175 mph' }]} /></g>,
  A8: ({ t, len }) => <g><NenBao t={t} /><BanDo t={t} truongGio={0.3 + 0.7 * p01(t, len)} nghieng={0.85} /><The t={t} y={140} lon="up to 90%" nho="of the area: EF3 or lower" s={80} /></g>,
  A9: ({ t }) => <g><rect width={1920} height={1080} fill={P.toi} /><The t={t} lon="TORNADO WINDS: NOT IN THE CODE" nho="standard building codes at the time" s={70} c={P.amber} /></g>,
  A10: ({ t }) => (
    <g><NenBao t={t} chop /><rect y={800} width={1920} height={280} fill={P.dat} />
      <g transform="translate(-200 160) scale(0.7)"><XeX t={0} /></g>
      <BongNguoi x={1300} y={860} s={1} /><BongNguoi x={1440} y={860} s={0.9} />
      <Chu x={960} y={160} s={34} font="ui" w={500}>outdoors · in vehicles · on the way to shelter</Chu>
    </g>
  ),
  A11: ({ t }) => <g><NenBao t={t} /><PhongAnToan t={t} nhan="basement · in-home shelter" /></g>,
  // ---------- 6 di sản
  L1: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><HoSo t={t} /></g>,
  L2: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><HoSo t={t} tru /></g>,
  L3: ({ t, len }) => (
    <g><rect width={1920} height={1080} fill={P.bg} />
      <g transform="translate(-460 0) scale(1)"><g transform="translate(960 540) scale(0.5) translate(-960 -540)"><BenhVien t={t} vo={0.6} /></g></g>
      <g transform="translate(460 0)"><g transform="translate(960 540) scale(0.5) translate(-960 -540)"><BenhVien t={t} vo={0} /></g></g>
      <Chu x={500} y={200} s={34} font="ui" w={500} c={P.mo}>2011</Chu>
      <Chu x={1420} y={200} s={34} font="ui" w={500} c={P.teal} o={p01(t, len) * 2}>ASCE 7-22 · IBC 2024</Chu>
    </g>
  ),
  // B8 (phản biện Gemini): khung trống 8 s → thêm người trú bên trong, mũi tên gió lốc dội vào tường, chú thích tiêu chuẩn [#34]
  L4: ({ t }) => <g><NenBao t={t} /><PhongAnToan t={t} nhan="ICC 500-2023" />
    {[0, 1, 2].map((i) => {
      const x = 440 + ((t * 9 + i * 70) % 210);
      const y = 480 + i * 95;
      return <g key={i} opacity={clamp((t - i * 6) / 12) * 0.9}>
        <line x1={x - 160} y1={y} x2={x} y2={y} stroke={P.amber} strokeWidth={10} strokeLinecap="round" />
        <path d={`M ${x + 22} ${y} L ${x - 8} ${y - 20} L ${x - 8} ${y + 20} Z`} fill={P.amber} />
      </g>;
    })}
    <Chu x={960} y={980} s={34} font="ui" w={500} c={P.teal} o={clamp((t - 20) / 15)}>storm shelter standard · tornado wind loads</Chu>
  </g>,
  // ---------- 7 kết
  K1: ({ t }) => <g><NenBao t={t} /><NhaGo t={t} tangHam nguoi="ham" /><Chu x={960} y={160} s={36} font="ui" w={500} c={P.teal}>basement · storm shelter · safe room</Chu></g>,
  K2: ({ t }) => <g><NenBao t={t} /><g transform={camT(960, 560, 1.4)}><NhaGo t={t} nguoi="phong" /></g><Chu x={960} y={980} s={34} font="ui" w={500} c={P.teal}>interior room · lowest floor · sturdy building · away from windows</Chu></g>,
  K3: ({ t }) => <g><NenBao t={t} /><XeX t={t} /></g>,
  K4: ({ t }) => <g><TroiChieu t={t} may={0.05} /><rect width={1920} height={1080} fill={P.toi} opacity={0.4} /><NhaGo t={t} s={0.9} y={820} /><Chu x={960} y={180} s={60} c={P.amber}>Where would you go?</Chu></g>,
  K6: ({ t }) => <g><rect width={1920} height={1080} fill={P.bg} /><The t={t} lon="17 minutes" nho="May 22, 2011 · warning before touchdown" s={140} c={P.teal} /></g>,
  K5: ({ t, len }) => <g><rect width={1920} height={1080} fill={P.toi} /><BanDo t={t} dem={1} denSang={1 - 0.6 * p01(t, len)} nghieng={kf(t, [[0, 0.5], [len, 0.7]], (x) => x)} zoom={kf(t, [[0, 1.5], [len, 2.4]], (x) => x)} /><Chu x={960} y={180} s={40} font="ui" w={400} c={P.trang} o={0.85}>In memory of the 158</Chu></g>,
};

// ---------- cảnh chèn "<id>i": cảnh gốc phóng gần + thẻ chi tiết viết tay theo câu đang đọc (nguồn: 02-bang-du-kien.md).
// Rỗng = chỉ phóng gần, không thẻ (câu đọc không có con số riêng).
const THE_CHEN: Record<string, [string, string?]> = {
  O1i: ['5:34 PM', 'Sunday · May 22, 2011'], O2i: ['6 MILES', '9.7 km across the city'], O4i: ['BASEMENT', 'the space below held'],
  Q1i: ['1,000+', 'people injured'], Q2i: ['COSTLIEST', 'building damage on record · U.S. tornado'], Q4i: [''],
  Q5i: ['EF2+', 'only one in the city · 1971'], Q9i: ['80 MILES', '129 km radius · 182 tornadoes EF2+'], E1i: [''],
  E2i: ['WATCH', 'tornadoes are possible'], E3i: ['REPEATING TORNADOES', 'one storm · one after another'],
  E4i: ['WARNING', 'a tornado spotted or on radar'], E13i: ['~1 / YEAR', 'average siren activations'], E9i: [''],
  E10i: ['82%', 'no basement'], E12i: ['SEE · HEAR', 'what moved people to shelter'], E11i: ['?', 'where would you go'],
  S2i: [''], S1i: [''], S3i: ['5:38 PM', 'into the city · sirens again'],
  S7i: [''], S8i: [''],
  S9i: [''], S13i: [''], S14i: [''], S10i: [''],
  S18i: [''], S19i: [''], S21i: ['UP TO 1 MILE', '1.6 km wide'],
  A1i: ['POWER · WATER · GAS', 'failed in the heavily damaged areas'], A3i: ['8+ IN 10', 'tied to damaged or failing buildings'],
  A4i: ['3,000+ HOMES', 'heavily damaged or destroyed · 10 of 20 schools'], A5i: ['~4×', 'age 60 and older'],
  A6i: ['60+ MILES', '95+ km to the nearest radars'], A12i: ['FROM THE DAMAGE', 'near-ground winds estimated'],
  A7i: ['200+ mph · ~175 mph', 'two estimates · ±25%'], A8i: ['UP TO 90%', 'of the area: EF3 or lower'],
  A10i: [''], A11i: ['BASEMENT · SHELTER', 'kept people safe'], L2i: ['3 AREAS', 'winds · buildings · warnings'],
  L3i: ['FIRST TIME', 'tornado loads in model standards'], K1i: ['BASEMENT · SHELTER', 'or safe room'], K4i: ['?', ''],
  K6i: ['5:17 → 5:34', 'warning to touchdown'],
};
// O1i: cảnh 3D Blender (tap/EP001-joplin-2011/3d/lo_o1i.py, 110 khung) — lốc vừa chạm đất phía tây Joplin, bị mưa bọc
// [#11, #54]; thẻ giờ là dải chữ thấp (không phủ tối cả khung để khỏi che lốc). Chủ kênh duyệt hình 2026-11-28.
const KHUNG_O1I = 110;
S.O1i = ({ t }) => {
  const k = Math.min(KHUNG_O1I, Math.max(1, Math.round(t) + 1));
  return (
    <g>
      <foreignObject x={0} y={0} width={1920} height={1080}>
        <Img src={staticFile(`EP001-joplin-2011/3d/o1i/${String(k).padStart(4, '0')}.jpg`)} style={{ width: 1920, height: 1080, display: 'block' }} />
      </foreignObject>
      <defs>
        <linearGradient id="o1iDai" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={P.toi} stopOpacity={0} />
          <stop offset="0.45" stopColor={P.toi} stopOpacity={0.7} />
          <stop offset="1" stopColor={P.toi} stopOpacity={0.85} />
        </linearGradient>
      </defs>
      <rect x={0} y={760} width={1920} height={320} fill="url(#o1iDai)" />
      <The t={t + 12} x={960} y={905} lon="5:34 PM" nho="Sunday · May 22, 2011" s={84} c={P.amber} />
    </g>
  );
};

const ids = (timeline as { shots: { id: string }[] }).shots.map((s) => s.id);
for (const id of ids) {
  if (!id.endsWith('i') || S[id]) continue;
  const goc = S[id.slice(0, -1)];
  const [lon, nho] = THE_CHEN[id] ?? [''];
  S[id] = (p) => (
    <g>
      <g transform={camT(1120 - p.t * 1.4, 520 + Math.sin(p.t / 25) * 12, 1.7 + 0.004 * p.t)}>{goc ? React.createElement(goc, p) : null}</g>
      {lon ? <rect width={1920} height={1080} fill={P.toi} opacity={0.72} /> : null}
      {lon ? <g transform={`translate(${Math.sin(p.t / 14) * 10} ${Math.cos(p.t / 17) * 8}) `}><The t={p.t + 12} x={960} y={560} lon={lon} nho={nho} s={96 + Math.sin(p.t / 20) * 3} c={P.amber} /></g> : null}
    </g>
  );
}

// ---------- đồng hồ HUD: vẽ ngoài lớp máy quay để không bị cắt mép (mốc giờ theo giọng thật)
const GIO: Record<string, (p: ShotProps) => string> = {
  O1: () => '5:34 PM',
  E4: (p) => p.f < 159 * 30 ? '5:09 PM' : '5:17 PM',
  S1: (p) => gio(p.f),
  S2: (p) => gio(p.f),
  S3: (p) => gio(p.f),
  S4: (p) => gio(p.f),
  S5: (p) => gio(p.f),
  S6: (p) => gio(p.f),
  S7: (p) => gio(p.f),
  S8: (p) => gio(p.f),
  S9: (p) => gio(p.f),
  S10: (p) => gio(p.f),
  S11: (p) => gio(p.f),
  S12: (p) => gio(p.f),
  S13: (p) => gio(p.f),
  S14: (p) => gio(p.f),
  S15: (p) => gio(p.f),
  S16: (p) => gio(p.f),
  S20: (p) => gio(p.f),
};

// ---------- máy quay thở: mọi cảnh đẩy vào chậm + trượt ngang liên tục theo đồng hồ riêng (luật B5: không đứng hình > 1 s)
const THO: Record<string, F> = {};
for (const [id, C] of Object.entries(S)) {
  const huong = (id.charCodeAt(0) + id.length) % 2 ? 1 : -1;
  const goc = id.endsWith('i') ? id.slice(0, -1) : id;
  THO[id] = (p) => {
    // biên độ trượt luôn nhỏ hơn phần dư do phóng (s - 1) * 960 ngang / * 540 dọc, nên không lộ mép nền
    // sóng tam giác: tốc độ đều, không có quãng chậm ở điểm đổi chiều (sin làm cảnh nền phẳng bị đứng ở đỉnh sóng)
    const tg = (x: number, chuKy: number) => { const u = ((x % chuKy) + chuKy) % chuKy / chuKy; return u < 0.5 ? 4 * u - 1 : 3 - 4 * u; };
    const s = 1.065 + 0.025 * tg(p.t, 360);
    const dx = huong * 26 * tg(p.t + 60, 220);
    const dy = 9 * tg(p.t + 30, 160);
    const g = GIO[goc];
    return (
      <g>
        <g transform={camT(960 + dx, 540 + dy, s)}>{React.createElement(C, p)}</g>
        {g ? <DongHo gio={g(p)} /> : null}
      </g>
    );
  };
}
export const SHOTS = THO;
