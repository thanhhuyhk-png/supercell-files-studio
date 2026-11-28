import React from 'react';
import { AbsoluteFill, Easing, interpolate, random, useVideoConfig } from 'remotion';
import { LOP_PHU as lopPhu, soNghin, tr } from './ngon-ngu';
import { FONT } from '../engine/fonts';
import { LopPhuDefs, MAU, giayXe, nay } from './bieu-tuong';
import type { Canh } from './canh';

// 11 cảnh đồ hoạ thuần của "Sinh tồn 365" vẽ toàn khung bằng Remotion (thay tấm chữ tạm của Blender). Cùng ngôn ngữ
// giấy cắt dán với lớp phủ: tờ giấy kraft trên nền tối nâu tím, hình giấy viền espresso, bóng đổ cứng. Nâu đồng = đảo
// Nam, tím = đảo Nữ. Chữ lấy từ lop-phu.json khoá do_hoa (tieu_de, nhan); số liệu theo science.md (ghi ở từng cảnh).

type DoHoaChu = { tieu_de?: string; nhan?: string[] };
const CHU = ((lopPhu as unknown as { do_hoa?: Record<string, DoHoaChu> }).do_hoa ?? {}) as Record<string, DoHoaChu>;
const NAM = MAU.dong, NU = MAU.timSang;

const ra = (f: number, a: number, b: number, e = Easing.out(Easing.cubic)) =>
  interpolate(f, [a, b], [0, 1], { easing: e, extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

const T: React.FC<{ x: number; y: number; s: number; c?: string; w?: number; a?: 'middle' | 'start' | 'end'; hand?: boolean; o?: number; ls?: number; stroke?: boolean; children: React.ReactNode }> = ({
  x, y, s, c = MAU.latte, w = 800, a = 'middle', hand, o = 1, ls = 0, stroke, children,
}) => (
  <text x={x} y={y} fontSize={s} fill={c} fontFamily={hand ? FONT.hand : FONT.title} fontWeight={hand ? 400 : w} textAnchor={a} dominantBaseline="central" opacity={o} letterSpacing={ls}
    stroke={stroke ? MAU.den : undefined} strokeWidth={stroke ? s * 0.1 : 0} paintOrder="stroke" strokeLinejoin="round">{children}</text>
);

/** Hình giấy: bóng cứng + nền + viền espresso. */
const G: React.FC<{ d: string; fill: string; w?: number; bong?: boolean }> = ({ d, fill, w = 5, bong = true }) => (
  <>
    {bong ? <path d={d} transform="translate(6,8)" fill={MAU.den} opacity={0.5} /> : null}
    <path d={d} fill={fill} stroke={MAU.den} strokeWidth={w} strokeLinejoin="round" />
  </>
);
const hcn = (x: number, y: number, w: number, h: number, r = 10) =>
  `M${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h - r}Q${x + w},${y + h} ${x + w - r},${y + h}H${x + r}Q${x},${y + h} ${x},${y + h - r}V${y + r}Q${x},${y} ${x + r},${y}Z`;

/** Người giấy nhỏ (đầu tròn, thân bo), màu áo theo phe. */
const Nguoi: React.FC<{ x: number; y: number; s: number; mau: string; tay?: number }> = ({ x, y, s, mau, tay = 0 }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <G d={hcn(-22, -40, 44, 62, 18)} fill={mau} w={4} />
    <path d={`M-20,-30 L${-38},${-30 - tay * 30}`} stroke={MAU.den} strokeWidth={9} strokeLinecap="round" />
    <path d={`M20,-30 L${38},${-30 - tay * 30}`} stroke={MAU.den} strokeWidth={9} strokeLinecap="round" />
    <G d="M0,-92 a26,26 0 1,0 0.1,0Z" fill="#E8C8A8" w={4} />
    <circle cx={-8} cy={-68} r={3.2} fill={MAU.den} /><circle cx={8} cy={-68} r={3.2} fill={MAU.den} />
  </g>
);

/** Bụi giấy lơ lửng trôi chậm suốt bảng (mẫu không có giây nào đứng yên). */
const BuiGiay: React.FC<{ f: number }> = ({ f }) => (
  <g>
    {Array.from({ length: 34 }, (_, i) => {
      const sp = 0.5 + random(`bg${i}s`);
      const x = ((random(`bg${i}x`) * 2100 + f * 1.6 * sp) % 2100) - 90;
      const y = ((random(`bg${i}y`) * 1200 - f * 0.9 * sp + 2400) % 1200) - 60;
      const lon = i < 6;
      return <circle key={i} cx={x} cy={y} r={lon ? 9 + 8 * random(`bg${i}r`) : 1.6 + 2.4 * random(`bg${i}r`)} fill={MAU.latte}
        opacity={(lon ? 0.08 : 0.4) * (0.5 + 0.5 * Math.abs(Math.sin(f * 0.06 + i)))} />;
    })}
  </g>
);

/** Nền chung: tối nâu tím, quầng giữa, hạt giấy, tờ kraft xé mép, tiêu đề trên dải giấy. */
const Nen: React.FC<{ f: number; tieuDe?: string; children: React.ReactNode }> = ({ f, tieuDe, children }) => {
  const { fps } = useVideoConfig();
  const k = nay(f, fps, 14);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, #3A2632 0%, #221519 55%, #140D0B 100%)' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <LopPhuDefs f={f} />
        <rect width={1920} height={1080} filter="url(#lpHat)" opacity={0.6} />
        <BuiGiay f={f} />
        <g transform={`translate(960,585) scale(${0.96 + 0.04 * k})`} opacity={Math.min(1, k * 1.4)}>
          <path d={giayXe(760, 400, 'to-kraft', 120, 0.025)} transform="translate(10,14)" fill={MAU.den} opacity={0.55} />
          <path d={giayXe(760, 400, 'to-kraft', 120, 0.025)} fill="#4E343C" stroke={MAU.den} strokeWidth={6} />
          <path d={giayXe(735, 378, 'to-kraft2', 110, 0.02)} fill="none" stroke={MAU.nau} strokeWidth={2} strokeDasharray="14 10" opacity={0.7} />
        </g>
        {tieuDe ? (
          <g transform={`translate(960,${interpolate(k, [0, 1], [40, 120])}) rotate(-1.5)`} opacity={k}>
            <G d={giayXe(Math.max(260, tieuDe.length * 21 + 70), 52, 'td', 60, 0.06)} fill={MAU.caramel} />
            <T x={0} y={2} s={46} c={MAU.den} ls={2}>{tieuDe}</T>
          </g>
        ) : null}
        {children}
      </svg>
    </AbsoluteFill>
  );
};

const nhan = (n: number, i: number, mac: string) => CHU[String(n)]?.nhan?.[i] ?? tr(mac);

/** 6: tờ lịch xé, số chạy 1 → 365 rồi đứng. */
const Lich: React.FC<{ f: number; dur: number }> = ({ f, dur }) => {
  const v = Math.round(interpolate(f, [4, dur * 0.7], [1, 365], { easing: Easing.inOut(Easing.cubic), extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const lat = (f % 4) / 4;
  return (
    <g transform="translate(960,600)">
      <G d={hcn(-230, -250, 460, 480, 24)} fill={MAU.kem} />
      <G d={hcn(-230, -250, 460, 120, 24)} fill={MAU.caTim} bong={false} />
      {[-120, -40, 40, 120].map((x) => <rect key={x} x={x - 9} y={-275} width={18} height={50} rx={9} fill={MAU.nau} stroke={MAU.den} strokeWidth={4} />)}
      <T x={0} y={-190} s={52} c={MAU.latte} ls={6}>{nhan(6, 0, 'NGÀY')}</T>
      <T x={0} y={40} s={200} c={MAU.espresso}>{v}</T>
      {v < 365 ? <path d={`M-230,${-130 + lat * 40} L230,${-130 + lat * 10} L230,${-110 + lat * 60} L-230,${-110 + lat * 120}Z`} fill={MAU.latte} opacity={0.6 * (1 - lat)} /> : null}
    </g>
  );
};

/** Đồng hồ đo lực có kim; v là newton, thang 0–700. */
const DongHo: React.FC<{ x: number; v: number; mau: string; ten: string; f: number }> = ({ x, v, mau, ten, f }) => {
  const k = ra(f, 8, 40, Easing.out(Easing.back(1.6)));
  const run = Math.sin(f * 0.9 + x) * 1.6 + Math.sin(f * 0.37) * 1.2; // tay bóp còn gồng: kim run
  const goc = -120 + (v / 700) * 240 * k + run * k;
  return (
    <g transform={`translate(${x},600)`}>
      <G d="M0,-230 a230,230 0 1,0 0.1,0Z" fill={MAU.kem} />
      {Array.from({ length: 15 }, (_, i) => {
        const a = ((-120 + i * (240 / 14) - 90) * Math.PI) / 180;
        return <line key={i} x1={Math.cos(a) * 190} y1={Math.sin(a) * 190} x2={Math.cos(a) * (i % 2 ? 175 : 160)} y2={Math.sin(a) * (i % 2 ? 175 : 160)} stroke={MAU.espresso} strokeWidth={i % 2 ? 3 : 6} />;
      })}
      <g transform={`rotate(${goc})`}><path d="M-10,20 L0,-185 L10,20Z" fill={mau} stroke={MAU.den} strokeWidth={4} /></g>
      <circle r={22} fill={MAU.espresso} />
      <T x={0} y={95} s={58} c={MAU.espresso}>{`${Math.round(v * k + run * 2 * k)} N`}</T>
      <T x={0} y={290} s={48} c={mau} stroke ls={4}>{ten}</T>
    </g>
  );
};

/** Đường chuông theo phân bố chuẩn, vẽ dần. */
const chuong = (mu: number, sd: number, x0: number, x1: number, y0: number, cao: number, toX: (v: number) => number) => {
  const pts: string[] = [];
  for (let v = x0; v <= x1; v += 5) pts.push(`${toX(v).toFixed(1)},${(y0 - cao * Math.exp(-((v - mu) ** 2) / (2 * sd * sd))).toFixed(1)}`);
  return `M${pts.join('L')}`;
};

/** Cột có nhãn, lớn dần. */
const Cot: React.FC<{ x: number; day: number; cao: number; mau: string; ten: string; so?: string; f: number; tre?: number }> = ({ x, day, cao, mau, ten, so, f, tre = 0 }) => {
  const k = ra(f, 6 + tre, 34 + tre);
  return (
    <g>
      <G d={hcn(x - 90, day - cao * k, 180, Math.max(1, cao * k), 12)} fill={mau} />
      <rect x={x - 90} y={day - cao * k} width={180} height={Math.max(1, cao * k)} fill={MAU.kem} opacity={0.18 * k * Math.max(0, Math.sin(f * 0.15 + x))} />
      {so ? <T x={x} y={day - cao * k - 46} s={52} c={MAU.kem} o={k} stroke>{demSo(so, k)}</T> : null}
      <T x={x} y={day + 50} s={42} c={mau} ls={3} stroke>{ten}</T>
    </g>
  );
};

/** "2.600" chạy từ 0 theo tỉ lệ k, giữ dấu chấm nghìn. */
const demSo = (so: string, k: number) => soNghin(Math.round(Number(so.replace(/[.,]/g, '')) * k));

/** Tàu giấy nhỏ (thân, cabin, ống khói). */
const Tau: React.FC<{ x: number; y: number; s: number; nghieng?: number; mau?: string }> = ({ x, y, s, nghieng = 0, mau = MAU.nau }) => (
  <g transform={`translate(${x},${y}) rotate(${nghieng}) scale(${s})`}>
    <G d="M-90,0 L90,0 L66,40 L-66,40Z" fill={mau} w={5} />
    <G d={hcn(-40, -46, 80, 46, 6)} fill={MAU.kem} w={5} bong={false} />
    <G d={hcn(10, -86, 22, 40, 4)} fill={MAU.caTim} w={4} bong={false} />
    {[-24, 0].map((cx) => <circle key={cx} cx={cx} cy={-24} r={7} fill={MAU.espresso} />)}
  </g>
);

const Bat: React.FC<{ x: number; y: number; mau: string; sang: number }> = ({ x, y, mau, sang }) => (
  <g transform={`translate(${x},${y})`}>
    {sang > 0 ? <ellipse cx={0} cy={-10} rx={95} ry={70} fill={mau} opacity={0.28 * sang} /> : null}
    <G d="M-70,-20 Q-70,50 0,50 Q70,50 70,-20Z" fill={mau} />
    <ellipse cx={0} cy={-20} rx={70} ry={14} fill={MAU.espresso} stroke={MAU.den} strokeWidth={5} />
  </g>
);

const Song: React.FC<{ y: number; f: number }> = ({ y, f }) => (
  <path d={`M440,${y} ${Array.from({ length: 10 }, (_, i) => `Q${475 + i * 100},${y - 22 + 6 * Math.sin(f * 0.15 + i)} ${520 + i * 100},${y}`).join(' ')} L1440,${y + 90} Q960,${y + 150} 440,${y + 90}Z`} fill="#4A3A5A" stroke={MAU.den} strokeWidth={5} />
);

export const DoHoa: React.FC<{ c: Canh; f: number }> = ({ c, f }) => {
  const { fps } = useVideoConfig();
  const dur = Math.round(c.dai * fps);
  const td = CHU[String(c.canh)]?.tieu_de ?? (c.chu ?? undefined);
  const n = c.canh;
  let noi: React.ReactNode = null;
  if (n === 6) noi = <Lich f={f} dur={dur} />;
  // S9 Leyk 2007: lực nắm tay trung bình 20–25 tuổi, nam 541 N, nữ 329 N
  if (n === 21) noi = <><DongHo x={680} v={541} mau={NAM} ten={nhan(21, 0, 'NAM')} f={f} /><DongHo x={1240} v={329} mau={NU} ten={nhan(21, 1, 'NỮ')} f={f} /></>;
  if (n === 22) {
    // hai phân bố lực nắm tay chồng nhau (S9: trung bình 541 / 329 N; độ rộng minh hoạ, không phải số đo)
    const toX = (v: number) => 360 + ((v - 100) / 700) * 1200;
    const k = ra(f, 4, dur * 0.6, Easing.inOut(Easing.cubic));
    const vung = `${chuong(329, 75, 100, 800, 820, 360, toX)}L${toX(800)},820 L${toX(100)},820Z`;
    noi = (
      <g>
        <defs><clipPath id="dh22"><rect x={0} y={0} width={360 + 1200 * k} height={1080} /></clipPath>
          <pattern id="soc" width={14} height={14} patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width={6} height={14} fill={MAU.latte} opacity={0.5} /></pattern>
          <clipPath id="dh22b"><path d={`${chuong(541, 85, 100, 800, 820, 360, toX)}L${toX(800)},820 L${toX(100)},820Z`} /></clipPath></defs>
        <line x1={340} y1={820} x2={1580} y2={820} stroke={MAU.latte} strokeWidth={5} />
        <g clipPath="url(#dh22)">
          <path d={vung} fill="url(#soc)" clipPath="url(#dh22b)" opacity={0.6 + 0.4 * Math.sin(f * 0.2)} />
          <path d={chuong(541, 85, 100, 800, 820, 360, toX)} fill="none" stroke={NAM} strokeWidth={12} strokeLinecap="round" />
          <path d={chuong(329, 75, 100, 800, 820, 360, toX)} fill="none" stroke={NU} strokeWidth={12} strokeLinecap="round" />
        </g>
        <line x1={toX(250 + 360 * ((f / 45) % 1))} y1={470} x2={toX(250 + 360 * ((f / 45) % 1))} y2={820} stroke={MAU.kem} strokeWidth={8} opacity={0.5 * k} strokeLinecap="round" />
        <T x={toX(541)} y={420} s={44} c={NAM} o={k} stroke ls={3}>{nhan(22, 0, 'NAM')}</T>
        <T x={toX(329)} y={420} s={44} c={NU} o={k} stroke ls={3}>{nhan(22, 1, 'NỮ')}</T>
        <T x={toX(430)} y={870} s={40} c={MAU.latte} hand o={ra(f, dur * 0.55, dur * 0.7)}>{nhan(22, 2, '(vùng chồng nhau)')}</T>
      </g>
    );
  }
  // S7 Dietary Guidelines 2015–2020: vận động vừa, nam 26–30 tuổi 2.600 kcal, nữ 2.000 kcal → chênh 600
  if (n === 30) noi = (
    <g>
      <line x1={560} y1={840} x2={1360} y2={840} stroke={MAU.latte} strokeWidth={5} />
      <Cot x={680} day={840} cao={2600 * 0.17} mau={NAM} ten={nhan(30, 0, 'NAM')} so="2.600" f={f} />
      <Cot x={1040} day={840} cao={2000 * 0.17} mau={NU} ten={nhan(30, 1, 'NỮ')} so="2.000" f={f} tre={6} />
      {Array.from({ length: 6 }, (_, i) => {
        const k = ra(f, 52 + i * 8, 60 + i * 8, Easing.out(Easing.back(2)));
        return <g key={i} transform={`translate(${620 + (i % 3) * 60},${790 - Math.floor(i / 3) * 70 - k * 20}) scale(${k})`} opacity={k}>
          <path d="M0,-32 C10,-18 18,-6 12,8 C8,18 -8,18 -12,8 C-16,-2 -8,-10 -5,-20 C-2,-12 2,-12 3,-16 C4,-22 2,-28 0,-32Z" fill={MAU.kem} stroke={MAU.den} strokeWidth={4} />
        </g>;
      })}
      <g opacity={ra(f, 40, 52)} transform={`translate(${6 * Math.sin(f * 0.18)},0)`}>
        <path d={`M1150,${840 - 442} L1180,${840 - 442} L1180,${840 - 340} L1150,${840 - 340}`} fill="none" stroke={MAU.caramel} strokeWidth={6} />
        <T x={1200} y={840 - 391} s={56} c={MAU.caramel} a="start" stroke>{nhan(30, 2, '+600')}</T>
        <T x={960} y={930} s={36} c={MAU.latte} hand>{nhan(30, 3, '')}</T>
      </g>
    </g>
  );
  if (n === 33) {
    const k = ra(f, 6, 30);
    noi = (
      <g>
        <G d="M960,360 Q760,320 520,350 L520,850 Q760,820 960,860 Q1160,820 1400,850 L1400,350 Q1160,320 960,360Z" fill={MAU.kem} />
        <line x1={960} y1={360} x2={960} y2={860} stroke={MAU.nau} strokeWidth={4} />
        <Tau x={740} y={560 + 6 * Math.sin(f * 0.15)} s={1.1} nghieng={-14 + 5 * Math.sin(f * 0.11)} />
        <Bat x={1180} y={590} mau={MAU.latte} sang={0.4 + 0.4 * Math.sin(f * 0.17)} />
        <T x={740} y={665} s={40} c={MAU.espresso} ls={2}>{nhan(33, 0, 'TÀU ĐẮM')}</T>
        <T x={1180} y={665} s={40} c={MAU.espresso} ls={2}>{nhan(33, 1, 'NẠN ĐÓI')}</T>
        {[[740, NAM, NU], [1180, NU, NAM]].map(([x, len, xuong]) => (
          <g key={String(x)} opacity={k} transform={`translate(0,${10 * Math.sin(f * 0.2 + Number(x))})`}>
            <path d={`M${Number(x) - 50},835 L${Number(x) - 50},${835 - 110 * k} M${Number(x) - 70},${815 - 110 * k} L${Number(x) - 50},${795 - 110 * k} L${Number(x) - 30},${815 - 110 * k}`} stroke={String(len)} strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" />
            <path d={`M${Number(x) + 50},${725} L${Number(x) + 50},${725 + 80 * k} M${Number(x) + 30},${705 + 80 * k} L${Number(x) + 50},${725 + 80 * k} L${Number(x) + 70},${705 + 80 * k}`} stroke={String(xuong)} strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" />
          </g>
        ))}
      </g>
    );
  }
  // S6 Elinder 2012: 18 vụ đắm tàu
  if (n === 34) noi = (
    <g>
      {Array.from({ length: 18 }, (_, i) => {
        const k = ra(f, 4 + i * 4, 12 + i * 4, Easing.out(Easing.back(2)));
        return <g key={i} opacity={Math.min(1, k * 2)}><Tau x={520 + (i % 6) * 176} y={420 + Math.floor(i / 6) * 150 + 7 * Math.sin(f * 0.16 + i)} s={0.85 * k} nghieng={(random(`t${i}`) - 0.5) * 30 + 6 * Math.sin(f * 0.12 + i * 1.7)} /></g>;
      })}
      <T x={960} y={845} s={40} c={MAU.latte} hand o={ra(f, 80, 95)}>{nhan(34, 0, '')}</T>
    </g>
  );
  if (n === 35) {
    const leo = ra(f, 10, dur * 0.8, Easing.inOut(Easing.quad));
    noi = (
      <g>
        <Tau x={760} y={640} s={2.6} nghieng={18 + 4 * Math.sin(f * 0.08)} />
        <G d={hcn(1110, 690, 300, 70, 30)} fill={MAU.caramel} />
        {[0, 1, 2, 3].map((i) => {
          const t = kep01(leo * 1.6 - i * 0.25);
          return <Nguoi key={i} x={980 + t * (180 + i * 50)} y={660 - Math.sin(t * Math.PI) * 120 + t * 20} s={0.8} mau={i % 2 ? NU : NAM} tay={1} />;
        })}
        <Song y={760} f={f} />
        <T x={1260} y={880} s={44} c={MAU.latte} hand o={ra(f, 20, 34)}>{nhan(35, 0, '')}</T>
      </g>
    );
  }
  // S1 Zarulli 2018: 7 quần thể đói kém, dịch bệnh; nữ sống lâu hơn ở 6; 1 quần thể (Trinidad) không rõ chiều
  if (n === 37) noi = (
    <g>
      {Array.from({ length: 7 }, (_, i) => {
        const k = ra(f, 4 + i * 5, 14 + i * 5, Easing.out(Easing.back(2)));
        return <g key={i} transform={`translate(0,${(1 - k) * 60 + 6 * Math.sin(f * 0.18 + i)})`} opacity={k}><Bat x={480 + i * 160} y={620} mau={i === 4 ? '#8A8088' : NU} sang={i === 4 ? 0 : ra(f, 45, 60) * (0.6 + 0.4 * Math.sin(f * 0.22 + i))} /></g>;
      })}
      <T x={960} y={820} s={44} c={NU} stroke ls={2} o={ra(f, 50, 62)}>{nhan(37, 0, '')}</T>
      <T x={480 + 4 * 160} y={720} s={34} c={MAU.latte} hand o={ra(f, 56, 66)}>{nhan(37, 1, '')}</T>
    </g>
  );
  if (n === 38) noi = (
    <g>
      <G d="M500,340 L1420,330 L1440,840 L480,860Z" fill="#D8BE96" />
      <path d="M560,520 Q760,420 900,560 T1240,520 T1380,700" fill="none" stroke={MAU.nau} strokeWidth={4} strokeDasharray="12 10" strokeDashoffset={-f * 1.5} />
      {[[620, 480], [820, 690], [980, 430], [1100, 640], [1260, 450], [1320, 760], [700, 780]].map(([x, y], i) => {
        const k = ra(f, 6 + i * 8, 16 + i * 8);
        const tim = i !== 4;
        return (
          <g key={i} transform={`translate(${x},${y}) scale(${k})`}>
            {tim ? <circle r={64 + 8 * Math.sin(f * 0.15 + i)} fill={NU} opacity={0.3 * ra(f, 70, 90) + 0.12 * Math.max(0, Math.sin(f * 0.15 + i))} /> : null}
            <G d="M-30,10 L-30,-14 L0,-40 L30,-14 L30,10Z" fill={tim ? MAU.caTim : '#7A7076'} w={4} />
          </g>
        );
      })}
      <T x={960} y={885} s={40} c={MAU.latte} hand o={ra(f, 90, 110)}>{nhan(38, 0, '')}</T>
    </g>
  );
  if (n === 39) {
    const k = ra(f, 6, dur * 0.65, Easing.out(Easing.quad));
    const u = k * (0.88 + 0.07 * Math.sin(f * 0.12)); // chấm 365 dừng gần phía nạn đói nhưng còn lưỡng lự
    const x = 560 + 800 * u;
    const vong = (f % 40) / 40;
    noi = (
      <g transform="translate(960,600) scale(0.84) translate(-960,-590)">
        <G d={hcn(560, 590, 800, 26, 13)} fill={MAU.espresso} />
        <G d={hcn(560, 590, 800 * u, 26, 13)} fill={`url(#dhGrad)`} bong={false} />
        <defs><linearGradient id="dhGrad" x1="0" x2="1"><stop offset="0" stopColor={NAM} /><stop offset="1" stopColor={NU} /></linearGradient></defs>
        {/* chấm càng về phía nạn đói, quầng tím quanh bát càng sáng và thở; tàu bên kia chòng chành */}
        <ellipse cx={1440} cy={510} rx={190 + 70 * u + 50 * Math.sin(f * 0.16)} ry={140 + 50 * u + 35 * Math.sin(f * 0.16)} fill={NU} opacity={(0.15 + 0.35 * u) * (0.6 + 0.4 * Math.sin(f * 0.16))} />
        <Tau x={480} y={500 + 10 * Math.sin(f * 0.15)} s={0.9} nghieng={-12 + 12 * Math.sin(f * 0.12)} />
        <Bat x={1440} y={500 + 5 * Math.sin(f * 0.13 + 1)} mau={MAU.latte} sang={0.3 + 0.3 * Math.sin(f * 0.2)} />
        <T x={480} y={680} s={36} c={NAM} stroke ls={2}>{nhan(39, 0, 'VÀI GIỜ')}</T>
        <T x={1440} y={680} s={36} c={NU} stroke ls={2}>{nhan(39, 1, 'VÀI THÁNG')}</T>
        <circle cx={x} cy={603} r={36 + 40 * vong} fill="none" stroke={MAU.caramel} strokeWidth={6} opacity={(1 - vong) * k} />
        <g transform={`translate(${x},603) scale(${1 + 0.12 * Math.sin(f * 0.3)})`}><G d="M0,-36 a36,36 0 1,0 0.1,0Z" fill={MAU.caramel} /></g>
        <g opacity={ra(f, dur * 0.7, dur * 0.8)} transform={`translate(${x},${520 - 14 * Math.abs(Math.sin(f * 0.2))})`}>
          <G d={hcn(-80, -40, 160, 64, 14)} fill={MAU.kem} />
          <T x={0} y={-8} s={40} c={MAU.espresso}>365</T>
          <path d="M0,24 L0,52" stroke={MAU.kem} strokeWidth={5} />
        </g>
      </g>
    );
  }
  // S5 (Donner, qua Discover): người đi lẻ phần lớn không qua nổi; người trong nhóm gia đình sống nhiều hơn. Cột minh hoạ, không ghi số.
  if (n === 102) noi = (
    <g>
      <line x1={560} y1={840} x2={1360} y2={840} stroke={MAU.latte} strokeWidth={5} />
      <Cot x={720} day={840} cao={140} mau={MAU.tim} ten={nhan(102, 0, 'ĐI LẺ')} f={f} />
      <Cot x={1200} day={840} cao={400} mau={MAU.caramel} ten={nhan(102, 1, 'CÓ NHÓM')} f={f} tre={10} />
      <g opacity={ra(f, 30, 44)}>
        <Nguoi x={920} y={820} s={1.3} mau={NAM} tay={0.3 + 0.25 * Math.sin(f * 0.2)} />
        <Nguoi x={1010} y={820} s={1.3} mau={NU} tay={0.3 + 0.25 * Math.sin(f * 0.2 + 1)} />
        {Array.from({ length: 5 }, (_, i) => {
          const u = ((f - 30) / 40 + i / 5) % 1;
          return f < 30 ? null : <path key={i} d="M0,8 C-14,-4 -10,-18 0,-10 C10,-18 14,-4 0,8Z" transform={`translate(${965 + 22 * Math.sin(u * 7 + i)},${700 - u * 260}) scale(${1.4 + u})`}
            fill={MAU.man} stroke={MAU.den} strokeWidth={2} opacity={Math.sin(Math.PI * u)} />;
        })}
        <path d="M955,780 Q965,795 975,780" stroke={MAU.den} strokeWidth={9} fill="none" strokeLinecap="round" />
      </g>
    </g>
  );
  // nội dung vẽ quanh tâm (960, 600) rồi phóng 1,3 lần cho đầy tờ giấy như đồ hoạ của mẫu
  const t = f / Math.max(1, dur - 1);
  return (
    <Nen f={f} tieuDe={td}>
      <g transform={`translate(${1020 - 120 * t},${610 + 14 * Math.sin(t * Math.PI)}) rotate(${-1.2 + 2.4 * t}) scale(${1.3 * (1 + 0.14 * t)}) translate(-960,-600)`}>{noi}</g>
    </Nen>
  );
};

const kep01 = (v: number) => Math.min(1, Math.max(0, v));
