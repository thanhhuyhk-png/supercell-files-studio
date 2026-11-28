import React from 'react';
import { clamp, lerp, kf, easeOut, easeInOut, rnd, FONT } from '../../engine';
import { BANDO } from './bando-data';

// Bộ khối hình dùng chung của EP001 (Supercell Files). Mọi hình vẽ bằng SVG, không ảnh chụp, không logo, không tên.
// Màu nhận diện kênh: Kenh/01-supercell-files/01-Brand/thuong-hieu.json
export const P = {
  bg: '#0D1F26', may: '#1E3A44', teal: '#3FD1C7', amber: '#F2A93B', trang: '#F2F5F4',
  mo: '#8FA7AE', toi: '#08141A', do: '#C8553D', dat: '#2A3A33', go: '#B98B5E', betong: '#9AA4A6', kinh: '#7FB7C9',
};
export const W = 1920;
export const H = 1080;

/** Nền bão: dải mây trôi chậm theo t. */
export const NenBao: React.FC<{ t: number; sang?: number; chop?: boolean }> = ({ t, sang = 0, chop = false }) => {
  // chớp mềm khoảng 4 s một lần, lên/xuống trong ~0,5 s (không nhấp nháy gắt; an toàn cho người nhạy cảm ánh sáng)
  const pha = (t % 120) / 15;
  const flash = chop && pha < 1 ? Math.sin(pha * Math.PI) * 0.35 : 0;
  return (
    <g>
      <defs>
        <linearGradient id="kbSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={P.toi} />
          <stop offset="1" stopColor={P.may} />
        </linearGradient>
      </defs>
      <rect width={W} height={H} fill="url(#kbSky)" />
      {Array.from({ length: 7 }, (_, i) => (
        <ellipse key={i} cx={((i * 380 + t * (0.6 + i * 0.15)) % 2600) - 340} cy={120 + i * 55} rx={420} ry={60 + i * 6}
          fill={P.may} opacity={0.35 + 0.06 * i} />
      ))}
      <rect width={W} height={H} fill={P.trang} opacity={clamp(sang * 0.15 + flash)} />
    </g>
  );
};

/** Chữ HUD (nhãn, thẻ số). */
export const Chu: React.FC<{ x: number; y: number; s?: number; c?: string; a?: 'start' | 'middle' | 'end'; o?: number; w?: number; font?: 'title' | 'ui'; children: React.ReactNode }> =
  ({ x, y, s = 40, c = P.trang, a = 'middle', o = 1, w = 800, font = 'title', children }) => (
    <text x={x} y={y} fontSize={s} fill={c} textAnchor={a} opacity={o} fontWeight={w}
      fontFamily={font === 'ui' ? FONT.ui : FONT.title}>{children}</text>
  );

/** Thẻ số: dòng lớn + dòng nhỏ, hiện dần. */
export const The: React.FC<{ t: number; x?: number; y?: number; lon: string; nho?: string; c?: string; s?: number }> =
  ({ t, x = 960, y = 540, lon, nho, c = P.amber, s = 120 }) => {
    const p = easeOut(clamp(t / 12));
    return (
      <g opacity={p} transform={`translate(0 ${(1 - p) * 20})`}>
        <Chu x={x} y={y} s={s} c={c} w={900}>{lon}</Chu>
        {nho ? <Chu x={x} y={y + s * 0.6} s={s * 0.32} c={P.trang} font="ui" w={400}>{nho}</Chu> : null}
      </g>
    );
  };

/** Đồng hồ góc màn hình. */
export const DongHo: React.FC<{ gio: string; x?: number; y?: number; s?: number }> = ({ gio, x = 1760, y = 92, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-140} y={-52} width={280} height={74} rx={10} fill={P.toi} opacity={0.75} stroke={P.teal} strokeWidth={2} />
    <Chu x={0} y={4} s={46} c={P.teal} font="ui" w={500}>{gio}</Chu>
  </g>
);

/** Giờ đồng hồ trong đoạn cú đánh theo giây của phim (mốc lấy từ words.json: 5:34 / 5:36 / 5:38 / khoảng 5:50). */
export const gioTheoGiay = (sec: number) => {
  const phut = kf(sec, [[237.6, 34], [250.4, 36], [254.2, 38], [456, 50]], (x) => x);
  const m = Math.floor(phut);
  const s = Math.floor((phut - m) * 60);
  return `5:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')} PM`;
};

/** Bóng người không mặt (góc nhìn "Bạn"): chỉ thể hiện vị trí và tư thế. */
export const BongNguoi: React.FC<{ x: number; y: number; s?: number; tu?: 'dung' | 'ngoi' | 'cui' | 'nhin'; c?: string }> = ({ x, y, s = 1, tu = 'dung', c = P.trang }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} fill={c} opacity={0.92}>
    {tu === 'ngoi' ? (
      <>
        <circle cx={0} cy={-118} r={22} />
        <path d="M -24 -92 Q 0 -100 24 -92 L 30 -30 L 58 -28 L 60 0 L -30 0 Z" />
      </>
    ) : tu === 'cui' ? (
      <>
        <circle cx={18} cy={-70} r={22} />
        <path d="M -40 -60 Q 0 -80 30 -48 L 30 0 L -46 0 Z" />
      </>
    ) : (
      <>
        <circle cx={0} cy={-170} r={24} transform={tu === 'nhin' ? 'rotate(-18 0 -150)' : undefined} />
        <path d="M -30 -140 Q 0 -148 30 -140 L 36 -60 L 22 -60 L 20 0 L 4 0 L 0 -50 L -4 0 L -20 0 L -22 -60 L -36 -60 Z" />
      </>
    )}
  </g>
);

/** Phễu lốc (có thể bọc mưa). */
export const Pheu: React.FC<{ x: number; y: number; s?: number; t: number; mua?: number }> = ({ x, y, s = 1, t, mua = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={`M -260 -520 Q -120 -380 -60 -200 Q -30 -80 ${-20 + Math.sin(t * 0.2) * 8} 0 L ${24 + Math.sin(t * 0.2) * 8} 0 Q 40 -80 70 -200 Q 130 -380 260 -520 Z`}
      fill={P.may} opacity={0.95} />
    {Array.from({ length: 9 }, (_, i) => (
      <path key={i} d={`M ${-200 + i * 50} ${-500 + ((t * 6 + i * 60) % 480)} q 40 -10 80 0`} stroke={P.mo} strokeWidth={3} fill="none" opacity={0.4} />
    ))}
    <ellipse cx={0} cy={0} rx={140 + Math.sin(t * 0.3) * 10} ry={34} fill={P.mo} opacity={0.35} />
    {Array.from({ length: 6 }, (_, i) => <ellipse key={`b${i}`} cx={Math.sin(t * 0.05 + i) * 90} cy={-30 - i * 22} rx={200 - i * 18} ry={42 - i * 4} fill={P.mo} opacity={0.18} />)}
    {Array.from({ length: 24 }, (_, i) => {
      const g = t * 0.12 + i * 0.9;
      const r = 120 + (i % 5) * 40;
      return <rect key={`d${i}`} x={Math.cos(g) * r} y={-40 - ((i * 37 + t * 2) % 260)} width={8 + (i % 3) * 4} height={4 + (i % 2) * 3} fill={P.toi} opacity={0.5 + 0.4 * Math.sin(g)} transform={`rotate(${t * 4 + i * 30} ${Math.cos(g) * r} ${-40 - ((i * 37 + t * 2) % 260)})`} />;
    })}
    {mua > 0 ? (
      <g>
        <defs><radialGradient id="kbMua" cx="0.5" cy="0.55" r="0.5"><stop offset="0" stopColor={P.mo} stopOpacity={0.75 * mua} /><stop offset="0.7" stopColor={P.mo} stopOpacity={0.45 * mua} /><stop offset="1" stopColor={P.mo} stopOpacity={0} /></radialGradient></defs>
        <ellipse cx={0} cy={-300} rx={900} ry={560} fill="url(#kbMua)" />
      </g>
    ) : null}
    {mua > 0 ? Array.from({ length: 40 }, (_, i) => (
      <line key={i} x1={-600 + rnd(3, i) * 1200} y1={-700 + ((t * 30 + rnd(5, i) * 760) % 760)} x2={-620 + rnd(3, i) * 1200} y2={-640 + ((t * 30 + rnd(5, i) * 760) % 760)}
        stroke={P.trang} strokeWidth={2} opacity={0.35 * mua * Math.sin(Math.PI * clamp(((t * 30 + rnd(5, i) * 760) % 760) / 760))} />
    )) : null}
  </g>
);

// ---------------------------------------------------------------- bản đồ 2.5D (dữ liệu thật)
// Ranh giới: Census 2010 TIGER; đường phố: Census TIGER; đường đi lốc: SPC (đầu/cuối) + các mốc NIST NCSTAR 3 chương 1.
// Sinh bởi tap/EP001-joplin-2011/ke-hoach/b5_ban_do.py -> bando-data.ts. Đường gấp khúc 22,05 dặm; trong ranh giới 6,78 dặm.
const WP = BANDO.duongDi as unknown as [number, number][];
const SEGL = WP.slice(1).map((q, i) => Math.hypot(q[0] - WP[i][0], q[1] - WP[i][1]));
const TONG = SEGL.reduce((a, b) => a + b, 0);
/** Điểm trên đường đi ở tỷ lệ p (0..1) theo chiều dài. */
export const diemTren = (p: number): [number, number] => {
  let d = clamp(p) * TONG;
  for (let i = 0; i < SEGL.length; i++) {
    if (d <= SEGL[i] || i === SEGL.length - 1) {
      const k = SEGL[i] ? d / SEGL[i] : 0;
      return [lerp(WP[i][0], WP[i + 1][0], k), lerp(WP[i][1], WP[i + 1][1], k)];
    }
    d -= SEGL[i];
  }
  return WP[WP.length - 1];
};
const doanDen = (p: number) => {
  const out: [number, number][] = [WP[0]];
  let d = clamp(p) * TONG;
  for (let i = 0; i < SEGL.length && d > 0; i++) {
    if (d >= SEGL[i]) { out.push(WP[i + 1]); d -= SEGL[i]; } else { out.push(diemTren(clamp(p))); d = 0; }
  }
  return 'M ' + out.map(([x, y]) => `${x} ${y}`).join(' L ');
};
/** Tỷ lệ đường đi lúc vào / rời ranh giới thành phố. */
export const VAO = BANDO.vao;
export const RA = BANDO.ra;
/** Tâm khung mặc định: giữa đoạn đường đi trong thành phố. */
const TAM = diemTren((BANDO.vao + BANDO.ra) / 2);
const NHAN_DUONG: [string, string][] = [['W 26th St', '26th St'], ['W 20th St', '20th St'], ['S Range Line Rd', 'Range Line Rd'], ['S Main St', 'Main St'], ['S Schifferdecker Ave', 'Schifferdecker Ave'], ['I- 44', 'I-44']];
export const BanDo: React.FC<{
  t: number; p?: number; nghieng?: number; zoom?: number; cx?: number; cy?: number; dem?: number;
  bieuTuong?: boolean; tangHam?: boolean; denSang?: number; truongGio?: number; banKinh?: number; ranhGioi?: boolean; nhan?: boolean; children?: React.ReactNode;
}> = ({ t, p = 0, nghieng = 0.55, zoom = 1.7, cx = TAM[0], cy = TAM[1], dem = 0, bieuTuong = false, tangHam = false, denSang = 0, truongGio = 0, banKinh = 0, ranhGioi = true, nhan = true, children }) => {
  const k = BANDO.pxMoiDam;
  const rong = BANDO.rongPx;
  const [hx, hy] = diemTren(p);
  const pheuY = 540 + (hy - 540) * nghieng;
  return (
    <g transform={`translate(960 560) scale(${zoom}) translate(${-cx} ${-cy})`}>
      <defs><clipPath id="bdCity"><path d={BANDO.ranhGioi} /></clipPath></defs>
      <g transform={`translate(960 540) scale(1 ${nghieng}) translate(-960 -540)`}>
        <rect x={-6000} y={-6000} width={14000} height={14000} fill={P.dat} opacity={0.55 - dem * 0.4} />
        {banKinh > 0 ? <circle cx={WP[2][0]} cy={WP[2][1]} r={80 * k * banKinh} fill="none" stroke={P.amber} strokeWidth={4 / zoom} strokeDasharray={`${18 / zoom} ${14 / zoom}`} opacity={0.8} /> : null}
        {banKinh > 0 ? Array.from({ length: 182 }, (_, i) => (
          <circle key={i} cx={WP[2][0] + Math.cos(i * 2.39) * 80 * k * Math.sqrt(rnd(7, i)) * banKinh} cy={WP[2][1] + Math.sin(i * 2.39) * 80 * k * Math.sqrt(rnd(7, i)) * banKinh}
            r={6 / zoom} fill={P.amber} opacity={clamp(t / 40 - rnd(9, i)) * 0.8} />
        )) : null}
        {ranhGioi ? <path d={BANDO.ranhGioi} fill={P.may} opacity={0.5 - dem * 0.3} stroke={P.teal} strokeWidth={3 / zoom} fillRule="evenodd" /> : null}
        {Object.entries(BANDO.duongPho).map(([n, d]) => (
          <path key={n} d={d} stroke={n.startsWith('I-') ? P.mo : P.teal} strokeWidth={(n.startsWith('I-') ? 5 : 2.5) / zoom} fill="none" opacity={0.45 - dem * 0.25} />
        ))}
        {tangHam ? (
          <g clipPath="url(#bdCity)">
            {Array.from({ length: 900 }, (_, i) => (
              <rect key={i} x={200 + (i % 45) * 34} y={140 + Math.floor(i / 45) * 40} width={20} height={14}
                fill={rnd(11, i) < 0.82 ? P.do : P.teal} opacity={0.75 * clamp(t / 20 - (i % 45) * 0.01)} />
            ))}
          </g>
        ) : null}
        {truongGio > 0 ? (
          <g opacity={truongGio} fill="none" strokeLinecap="round" strokeLinejoin="round">
            <path d={doanDen(1)} stroke={P.amber} strokeWidth={rong * 1.6} opacity={0.3} />
            <path d={doanDen(1)} stroke={P.do} strokeWidth={rong * 0.55} opacity={0.55} />
          </g>
        ) : null}
        {p > 0 ? <path d={doanDen(p)} stroke={P.amber} strokeWidth={rong} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={0.6} /> : null}
        {bieuTuong ? ['S', 'C', 'S', 'F', 'C', 'S', 'C'].map((kh, i) => {
          const q = lerp(VAO + 0.02, RA - 0.12, i / 6);
          const [x, y] = diemTren(q);
          const dy = (i % 2 ? 1 : -1) * rong * 0.7;
          return (
            <g key={i} transform={`translate(${x} ${y + dy})`} opacity={clamp((p - q) * 40 + 0.3)}>
              <rect x={-22} y={-22} width={44} height={44} rx={8} fill={p > q ? P.amber : P.may} stroke={P.trang} strokeWidth={2} />
              <Chu x={0} y={12} s={28} font="ui" w={500}>{kh}</Chu>
            </g>
          );
        }) : null}
        {denSang > 0 ? Array.from({ length: 158 }, (_, i) => {
          const [x, y] = diemTren(lerp(VAO - 0.02, RA - 0.05, rnd(13, i)));
          return <circle key={i} cx={x + (rnd(19, i) - 0.5) * rong * 0.6} cy={y + (rnd(17, i) - 0.5) * rong * 1.1} r={4 / Math.max(zoom, 0.5)}
            fill="#FFD9A0" opacity={denSang * (0.6 + 0.4 * Math.sin(t * 0.08 + i))} />;
        }) : null}
        {children}
      </g>
      {nhan ? NHAN_DUONG.map(([key, ten]) => {
        const d = (BANDO.duongPho as Record<string, string>)[key];
        if (!d) return null;
        const m = d.match(/M ([\d.-]+) ([\d.-]+)/);
        if (!m) return null;
        const x = Number(m[1]); const y = 540 + (Number(m[2]) - 540) * nghieng;
        return <Chu key={key} x={x + 6} y={y - 6} s={18 / zoom} font="ui" a="start" w={400} c={P.trang} o={0.55 - dem * 0.3}>{ten}</Chu>;
      }) : null}
      {nhan ? <Chu x={cx + 900 / zoom} y={cy + 470 / zoom} s={26 / zoom} font="ui" a="end" w={500} c={P.trang} o={0.7 - dem * 0.4}>JOPLIN, MISSOURI</Chu> : null}
      {p > 0 && p < 1 ? <Pheu x={hx} y={pheuY} s={0.28 / Math.max(zoom, 0.6)} t={t} /> : null}
      {/* thước tỷ lệ đúng theo px/dặm và hướng bắc; đơn vị song song */}
      <g transform={`translate(${cx - 960 / zoom + 120 / zoom} ${cy + 420 / zoom}) scale(${1 / zoom})`} opacity={0.85}>
        <line x1={0} y1={0} x2={k * zoom} y2={0} stroke={P.trang} strokeWidth={4} />
        <Chu x={(k * zoom) / 2} y={-14} s={22} font="ui" w={400}>1 mi | 1.6 km</Chu>
        <path d={`M ${k * zoom + 60} 10 L ${k * zoom + 75} -40 L ${k * zoom + 90} 10 Z`} fill={P.trang} />
        <Chu x={k * zoom + 75} y={36} s={22} font="ui" w={400}>N</Chu>
      </g>
    </g>
  );
};

// ---------------------------------------------------------------- mặt cắt nhà gỗ
export const NhaGo: React.FC<{ t: number; x?: number; y?: number; s?: number; matMai?: number; tachNoi?: number; tangHam?: boolean; dai?: boolean; luc?: boolean; nguoi?: 'ham' | 'phong' | 'khach' | null }> =
  ({ t, x = 960, y = 760, s = 1, matMai = 0, tachNoi = 0, tangHam = false, dai = false, luc = false, nguoi = null }) => {
    const lift = matMai * 260;
    const tach = tachNoi * 40;
    return (
      <g transform={`translate(${x} ${y}) scale(${s})`}>
        <rect x={-3000} y={0} width={6000} height={900} fill={P.dat} />
        {tangHam ? <rect x={-300} y={0} width={600} height={240} fill={P.toi} stroke={P.betong} strokeWidth={10} /> : null}
        <rect x={-320} y={-10} width={640} height={14} fill={P.betong} />
        <g transform={`translate(0 ${-tach * 0.3})`} opacity={1 - matMai * 0.5}>
          <rect x={-290} y={-300} width={580} height={300} fill={P.go} opacity={0.22} />
          {[-200, 60, 200].map((wx, i) => <rect key={i} x={wx - 34} y={-220} width={68} height={86} fill={P.kinh} opacity={0.35} stroke={P.trang} strokeWidth={2} />)}
          <rect x={-130} y={-150} width={70} height={150} fill={P.toi} opacity={0.4} />
          {Array.from({ length: 9 }, (_, i) => <line key={i} x1={-290} y1={-290 + i * 34} x2={290} y2={-290 + i * 34} stroke={P.go} strokeWidth={1} opacity={0.35} />)}
        </g>
        <g transform={`translate(0 ${-tach * 0.3})`}>
          <rect x={-300} y={-300 - tach * 0.2} width={20} height={300} fill={P.go} />
          <rect x={280} y={-300 - tach * 0.2} width={20} height={300} fill={P.go} />
          <rect x={-40} y={-300} width={14} height={300} fill={P.go} opacity={0.8} />
          <rect x={120} y={-300} width={14} height={300} fill={P.go} opacity={0.8} />
        </g>
        <g transform={`translate(${matMai * 80} ${-lift - tach}) rotate(${matMai * 14})`}>
          <path d="M -360 -300 L 0 -480 L 360 -300 Z" fill={P.go} opacity={0.95} />
          <path d="M -360 -300 L 0 -480 L 360 -300" stroke={P.trang} strokeWidth={4} fill="none" opacity={0.5} />
        </g>
        {dai ? [[-290, -300], [290, -300], [-290, 0], [290, 0]].map(([a, b], i) => (
          <rect key={i} x={a - 12} y={b - 22} width={24} height={44} fill={P.teal} opacity={0.6 + 0.4 * Math.sin(t * 0.2 + i)} />
        )) : null}
        {tachNoi > 0 ? [[-290, -300], [290, -300], [-290, 0], [290, 0]].map(([a, b], i) => (
          <circle key={i} cx={a} cy={b - (b < 0 ? tach : tach * 0.3)} r={26} fill="none" stroke={P.amber} strokeWidth={5} />
        )) : null}
        {luc ? [-200, 0, 200].map((a, i) => (
          <g key={i} opacity={0.9}>
            <line x1={a} y1={-560 - lift} x2={a} y2={-660 - lift - Math.sin(t * 0.15 + i) * 20} stroke={P.amber} strokeWidth={8} />
            <path d={`M ${a - 18} ${-640 - lift} L ${a} ${-690 - lift} L ${a + 18} ${-640 - lift} Z`} fill={P.amber} />
          </g>
        )) : null}
        {nguoi === 'ham' ? <BongNguoi x={0} y={230} s={0.9} tu="ngoi" /> : null}
        {nguoi === 'phong' ? <BongNguoi x={40} y={0} s={1} tu="cui" /> : null}
        {nguoi === 'khach' ? <BongNguoi x={-120} y={0} s={1.1} tu="dung" /> : null}
      </g>
    );
  };

/** Cửa hàng hộp tường bê tông (màu trung tính, không chữ, không logo). phase 0..1: mái nhấc → tường đổ ra ngoài quanh chân. */
export const CuaHangHop: React.FC<{ t: number; phase: number; x?: number; y?: number; s?: number; matCat?: boolean; khuTru?: boolean }> = ({ t, phase, x = 960, y = 800, s = 1, matCat = false, khuTru = false }) => {
  const mai = clamp(phase / 0.4);
  const tuong = clamp((phase - 0.45) / 0.5);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-3000} y={0} width={6000} height={900} fill={P.dat} />
      <g transform={`translate(0 ${-mai * 320}) rotate(${mai * -8})`} opacity={1 - mai * 0.4}>
        <rect x={-620} y={-372} width={1240} height={18} fill={P.mo} />
        {matCat ? Array.from({ length: 12 }, (_, i) => <line key={i} x1={-600 + i * 105} y1={-354} x2={-560 + i * 105} y2={-330} stroke={P.trang} strokeWidth={3} />) : null}
      </g>
      <rect x={-600} y={-360} width={40} height={360} fill={P.betong} transform={`rotate(${-tuong * 80} -600 0)`} />
      <rect x={560} y={-360} width={40} height={360} fill={P.betong} transform={`rotate(${tuong * 80} 600 0)`} />
      {!matCat ? (
        <g opacity={1 - tuong}>
          <rect x={-560} y={-360} width={1120} height={360} fill={P.betong} />
          {Array.from({ length: 14 }, (_, i) => <line key={i} x1={-560 + i * 80} y1={-360} x2={-560 + i * 80} y2={0} stroke={P.mo} strokeWidth={2} opacity={0.5} />)}
          <rect x={-160} y={-150} width={320} height={150} fill={P.kinh} opacity={0.45} />
          <rect x={-200} y={-176} width={400} height={26} fill={P.mo} />
          <rect x={-560} y={-372} width={1120} height={14} fill={P.mo} opacity={0.8} />
        </g>
      ) : null}
      {matCat ? <rect x={-560} y={-6} width={1120} height={6} fill={P.amber} opacity={0.8} /> : null}
      {matCat && phase < 0.45 ? [-560, 560].map((a, i) => (
        <path key={i} d={`M ${a} -350 l ${i ? 60 : -60} 0`} stroke={P.teal} strokeWidth={6} strokeDasharray="10 8" />
      )) : null}
      {khuTru ? <rect x={-200} y={-160} width={260} height={160} fill="none" stroke={P.amber} strokeWidth={6} strokeDasharray="16 10" /> : null}
      {mai > 0 && mai < 1 ? [-400, 0, 400].map((a, i) => (
        <path key={i} d={`M ${a} -420 l 0 -${80 + Math.sin(t * 0.2 + i) * 20}`} stroke={P.amber} strokeWidth={8} />
      )) : null}
    </g>
  );
};

/** Bệnh viện (không tên): mặt đứng vỏ kính. vo 0..1 = vỏ vỡ dần; giuTang = một tầng kính chống va đập giữ được. */
export const BenhVien: React.FC<{ t: number; vo: number; x?: number; y?: number; s?: number; giuTang?: boolean; toi?: number; heThong?: number }> =
  ({ t, vo, x = 960, y = 880, s = 1, giuTang = false, toi = 0, heThong = 0 }) => (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-3000} y={0} width={6000} height={900} fill={P.dat} />
      <rect x={-560} y={-640} width={1120} height={640} fill={P.may} stroke={P.mo} strokeWidth={6} />
      {Array.from({ length: 8 }, (_, r) => Array.from({ length: 14 }, (_, c) => {
        const i = r * 14 + c;
        const giu = giuTang && r === 3;
        const vo1 = !giu && rnd(21, i) < vo * (giuTang && r === 3 ? 0.15 : 1);
        return <rect key={i} x={-530 + c * 76} y={-610 + r * 76} width={60} height={56}
          fill={vo1 ? P.toi : P.kinh} opacity={vo1 ? 0.9 : (0.55 - toi * 0.4) * (giu ? 1.2 : 1)} stroke={giu ? P.teal : 'none'} strokeWidth={3} />;
      }))}
      {heThong > 0 ? ['POWER', 'WATER', 'GAS', 'AIR', 'LIFT'].map((k, i) => (
        <g key={k} transform={`translate(${-440 + i * 220} -300)`} opacity={clamp(heThong * 5 - i)}>
          <rect x={-90} y={-40} width={180} height={80} rx={8} fill={P.toi} stroke={P.do} strokeWidth={4} />
          <Chu x={0} y={12} s={30} font="ui" w={500} c={P.do}>{k}</Chu>
        </g>
      )) : null}
      {vo > 0 ? Array.from({ length: 30 }, (_, i) => (
        <rect key={i} x={-700 + ((t * 9 + rnd(4, i) * 1400) % 1400)} y={-700 + rnd(6, i) * 600} width={10} height={6} fill={P.mo} opacity={0.7 * vo} transform={`rotate(${t * 3 + i * 20})`} />
      )) : null}
    </g>
  );

/** Nhà khung thép tiền chế: vỏ rách, khung đứng. */
export const KhungThep: React.FC<{ t: number; rach: number }> = ({ t, rach }) => (
  <g transform="translate(960 820)">
    <rect x={-3000} y={0} width={6000} height={900} fill={P.dat} />
    {[-480, -240, 0, 240, 480].map((a, i) => (
      <path key={i} d={`M ${a - 30} 0 L ${a - 30} -320 L ${a} -380 L ${a + 30} -320 L ${a + 30} 0`} stroke={P.teal} strokeWidth={14} fill="none" />
    ))}
    {Array.from({ length: 20 }, (_, i) => (
      <rect key={i} x={-500 + i * 50} y={-320} width={46} height={320} fill={P.mo} opacity={rnd(8, i) < rach ? 0 : 0.5} />
    ))}
    <Chu x={0} y={-430} s={30} font="ui" w={400} c={P.trang} o={0.7}>{`steel frame standing  ·  panels torn`}</Chu>
  </g>
);

/** Cột số so sánh. */
export const Cot: React.FC<{ t: number; items: { nhan: string; gt: number; c?: string; chu?: string }[]; max: number }> = ({ t, items, max }) => (
  <g>
    {items.map((it, i) => {
      const h = 520 * (it.gt / max) * easeOut(clamp(t / 20 - i * 0.2));
      const x = 960 + (i - (items.length - 1) / 2) * 460;
      return (
        <g key={i}>
          <rect x={x - 90} y={820 - h} width={180} height={h} fill={it.c ?? P.teal} />
          <Chu x={x} y={800 - h - 20} s={56} c={it.c ?? P.teal}>{it.chu ?? String(it.gt)}</Chu>
          <Chu x={x} y={880} s={30} font="ui" w={400}>{it.nhan}</Chu>
        </g>
      );
    })}
    <line x1={400} y1={820} x2={1520} y2={820} stroke={P.trang} strokeWidth={3} />
  </g>
);

/** Thang EF0–EF5. */
export const ThangEF: React.FC<{ t: number; sang?: number[] }> = ({ t, sang = [] }) => (
  <g>
    {[0, 1, 2, 3, 4, 5].map((k) => {
      const on = sang.includes(k);
      const p = easeOut(clamp(t / 6 - k * 0.5));
      return (
        <g key={k} opacity={p} transform={`translate(${380 + k * 232} ${760 - k * 70})`}>
          <rect x={0} y={0} width={200} height={70 + k * 70} fill={on ? P.amber : P.may} stroke={P.teal} strokeWidth={3} />
          <Chu x={100} y={-20} s={48} c={on ? P.amber : P.trang}>{`EF${k}`}</Chu>
        </g>
      );
    })}
  </g>
);

/** Thang báo động 3 bậc (watch → thảo luận → warning). */
export const ThangBaoDong: React.FC<{ t: number; bac: number }> = ({ t, bac }) => (
  <g transform="translate(120 260)">
    {['WATCH  1:30 PM', 'UPDATE  3:48 PM', 'WARNING  5:09 PM'].map((k, i) => (
      <g key={k} transform={`translate(0 ${i * 120})`} opacity={i < bac ? 1 : 0.3}>
        <rect x={0} y={0} width={420} height={92} rx={10} fill={i < bac ? (i === 2 ? P.do : P.amber) : P.may} opacity={0.9} />
        <Chu x={210} y={58} s={32} font="ui" w={500} c={P.toi}>{k}</Chu>
      </g>
    ))}
  </g>
);

/** Cột còi ngoài trời, sóng âm lan ra. */
export const Coi: React.FC<{ t: number; keu: boolean }> = ({ t, keu }) => (
  <g transform="translate(960 900)">
    <rect x={-10} y={-560} width={20} height={560} fill={P.mo} />
    <path d="M -10 -560 L -90 -600 L -90 -500 L -10 -540 Z" fill={P.betong} />
    <path d="M 10 -560 L 90 -600 L 90 -500 L 10 -540 Z" fill={P.betong} />
    {keu ? [0, 1, 2, 3].map((i) => {
      const r = ((t * 4 + i * 60) % 240) + 40;
      return <circle key={i} cx={0} cy={-550} r={r} fill="none" stroke={P.amber} strokeWidth={4} opacity={1 - r / 280} />;
    }) : null}
  </g>
);

/** Mặt cắt radar: chùm quét cao trên mái nhà. */
export const ChumRadar: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <rect x={0} y={860} width={W} height={220} fill={P.dat} />
    <rect x={150} y={760} width={40} height={100} fill={P.mo} />
    <circle cx={170} cy={740} r={36} fill={P.betong} />
    <path d={`M 170 740 L 1800 ${380 - Math.sin(t * 0.05) * 10} L 1800 ${520 - Math.sin(t * 0.05) * 10} Z`} fill={P.teal} opacity={0.25} />
    {Array.from({ length: 12 }, (_, i) => <rect key={i} x={1300 + i * 40} y={800} width={30} height={60} fill={P.go} opacity={0.8} />)}
    <line x1={1250} y1={450} x2={1250} y2={860} stroke={P.amber} strokeWidth={3} strokeDasharray="10 8" />
    <Chu x={1270} y={640} s={30} font="ui" a="start" w={400}>5,000 ft | 1,500 m</Chu>
    <line x1={170} y1={960} x2={1700} y2={960} stroke={P.trang} strokeWidth={3} />
    <Chu x={935} y={1010} s={30} font="ui" w={400}>60+ miles | 95+ km</Chu>
    <Chu x={1450} y={780} s={26} font="ui" w={400} c={P.do}>no direct measurement</Chu>
  </g>
);

/** Sơ đồ cánh máy bay ↔ mái nhà: dòng khí nhanh phía trên, mũi tên lực nâng. */
export const CanhMai: React.FC<{ t: number; mai?: boolean }> = ({ t, mai = false }) => (
  <g>
    {mai ? <path d="M 560 640 L 960 440 L 1360 640 Z" fill={P.go} /> : <path d="M 520 600 Q 900 420 1420 560 Q 980 640 520 600 Z" fill={P.betong} />}
    {Array.from({ length: 6 }, (_, i) => {
      const off = (t * 14 + i * 90) % 540;
      return <path key={i} d={`M ${300 + off} ${400 - i * 10} q 200 -60 400 0`} stroke={P.teal} strokeWidth={4} fill="none" opacity={0.7} />;
    })}
    {[760, 960, 1160].map((a, i) => (
      <g key={i} transform={`translate(0 ${-Math.sin(t * 0.15 + i) * 10})`}>
        <line x1={a} y1={420} x2={a} y2={280} stroke={P.amber} strokeWidth={10} />
        <path d={`M ${a - 24} 300 L ${a} 240 L ${a + 24} 300 Z`} fill={P.amber} />
      </g>
    ))}
  </g>
);

/** Lịch một năm, chỉ một ô còi. */
export const Lich: React.FC<{ t: number }> = ({ t }) => (
  <g transform="translate(560 260)">
    {Array.from({ length: 12 }, (_, i) => (
      <g key={i} transform={`translate(${(i % 4) * 210} ${Math.floor(i / 4) * 190})`}>
        <rect x={0} y={0} width={190} height={170} rx={10} fill={P.may} stroke={P.mo} strokeWidth={2} />
        {i === 4 ? <circle cx={95} cy={90} r={40 + Math.sin(t * 0.2) * 4} fill={P.amber} /> : null}
      </g>
    ))}
    <Chu x={410} y={-40} s={36} font="ui" w={500}>sirens: about once a year</Chu>
  </g>
);

/** Các nguồn tin chồng chéo (biểu tượng trung tính). */
export const NguonTin: React.FC<{ t: number }> = ({ t }) => (
  <g>
    {[[560, 420], [960, 340], [1360, 440], [760, 680], [1180, 700]].map(([x, y], i) => (
      <g key={i} transform={`translate(${x} ${y + Math.sin(t * 0.1 + i) * 8})`}>
        <rect x={-130} y={-80} width={260} height={160} rx={16} fill={P.may} stroke={i % 2 ? P.amber : P.teal} strokeWidth={4} />
        <Chu x={0} y={16} s={44} font="ui" w={500} c={i % 2 ? P.amber : P.teal}>{i % 2 ? '?' : '!'}</Chu>
      </g>
    ))}
  </g>
);

/** Phòng an toàn bê tông / tầng hầm, mặt cắt. */
export const PhongAnToan: React.FC<{ t: number; nguoi?: boolean; nhan?: string }> = ({ t, nguoi = true, nhan }) => (
  <g transform="translate(960 640)">
    <rect x={-3000} y={60} width={6000} height={900} fill={P.dat} />
    <rect x={-240} y={-260} width={480} height={320} fill={P.toi} stroke={P.betong} strokeWidth={28} />
    {nguoi ? <BongNguoi x={0} y={40} s={0.9} tu="ngoi" /> : null}
    {Array.from({ length: 16 }, (_, i) => (
      <rect key={i} x={-700 + ((t * 8 + i * 90) % 1400)} y={-400 + rnd(2, i) * 200} width={14} height={8} fill={P.mo} opacity={0.6} />
    ))}
    {nhan ? <Chu x={0} y={-320} s={34} font="ui" w={500} c={P.teal}>{nhan}</Chu> : null}
  </g>
);

/** Xe hơi kèm dấu gạch chéo. */
export const XeX: React.FC<{ t: number }> = ({ t }) => (
  <g transform="translate(960 640)">
    <path d="M -300 0 L -260 -110 L 180 -110 L 260 -20 L 320 0 L 320 70 L -300 70 Z" fill={P.may} stroke={P.mo} strokeWidth={4} />
    <circle cx={-170} cy={70} r={50} fill={P.toi} /><circle cx={180} cy={70} r={50} fill={P.toi} />
    <g opacity={clamp(t / 10)}>
      <line x1={-360} y1={-220} x2={380} y2={200} stroke={P.do} strokeWidth={22} />
      <line x1={380} y1={-220} x2={-360} y2={200} stroke={P.do} strokeWidth={22} />
    </g>
  </g>
);

/** Chồng hồ sơ 16 khuyến nghị / 3 trụ. */
export const HoSo: React.FC<{ t: number; tru?: boolean }> = ({ t, tru = false }) => tru ? (
  <g>
    {['TORNADO WINDS', 'BUILDINGS & SHELTERS', 'WARNINGS & RESPONSE'].map((k, i) => (
      <g key={k} transform={`translate(${460 + i * 500} 360)`} opacity={easeOut(clamp(t / 8 - i * 0.6))}>
        <rect x={-180} y={0} width={360} height={420} fill={P.may} stroke={P.teal} strokeWidth={4} />
        <Chu x={0} y={-30} s={30} font="ui" w={500} c={P.teal}>{k}</Chu>
      </g>
    ))}
  </g>
) : (
  <g>
    {Array.from({ length: 16 }, (_, i) => (
      <rect key={i} x={760 + i * 3} y={300 + i * 22 * easeOut(clamp(t / 20))} width={400} height={18} rx={3} fill={i % 2 ? P.may : P.mo} stroke={P.teal} strokeWidth={1} />
    ))}
    <Chu x={960} y={240} s={90} c={P.amber}>16</Chu>
  </g>
);

/** Ánh trời chiều yên ả. */
export const TroiChieu: React.FC<{ t: number; may?: number }> = ({ t, may = 0.2 }) => (
  <g>
    <rect width={W} height={H} fill="#3B5866" />
    <rect y={760} width={W} height={320} fill={P.dat} />
    {Array.from({ length: 30 }, (_, i) => <rect key={i} x={i * 66} y={760 - 40 - rnd(1, i) * 60} width={56} height={40 + rnd(1, i) * 60} fill={P.toi} opacity={0.7} />)}
    {Array.from({ length: 5 }, (_, i) => <ellipse key={i} cx={(i * 420 + t * 0.4) % 2200 - 140} cy={160 + i * 40} rx={260} ry={34} fill={P.trang} opacity={may} />)}
  </g>
);

export { clamp, lerp, kf, easeOut, easeInOut, rnd };
