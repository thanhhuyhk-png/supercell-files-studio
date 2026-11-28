import React from 'react';
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { BANG_CANH as bangCanh, EN, LOP_PHU as lopPhu } from './ngon-ngu';
import toaDoCu from './du-lieu/toa-do.json';
import toaDoChayCu from './du-lieu/toa-do-chay.json';
import toaDoToon from './du-lieu-toon/toa-do.json';
import toaDoChayToon from './du-lieu-toon/toa-do-chay.json';
import toaDoToonEn from './du-lieu-toon-en/toa-do.json';
import toaDoChayToonEn from './du-lieu-toon-en/toa-do-chay.json';
import { BangDem, BangKeo, ChuNo, DauBat, GiotMoHoi, LopPhuDefs, TheGio, TheNhan, TiaYTuong, TieuDe, TimGiay, VienPhim, Zzz, type Diem } from './bieu-tuong';
import { DoHoa } from './do-hoa';
import { HieuUng } from './hieu-ung';

// Lớp chữ và biểu tượng Remotion lồng lên animatic 3D "Sinh tồn 365".
//   Nền: khung Blender studio/public/sinh-ton-365/nen/c###.png (animatic.py --lop-phu, bảng đếm để trống chữ). Cảnh có
//   máy chạy thật (animatic.py --chay) dùng chuỗi khung chay/c###/####.png và toạ độ từng khung (du-lieu/toa-do-chay.json);
//   cảnh còn lại trôi 2.5D nhẹ theo trường "may" của bảng cảnh để không khung nào đứng chết.
//   Chỗ gắn: toạ độ màn hình của đầu, tay, đạo cụ, bảng (du-lieu/toa-do.json, gộp bằng tools/kiem/chuan-bi-lop-phu.py).
//   Nội dung: tap/sinh-ton-365/ke-hoach/lop-phu.json (loại, gắn vào đâu, chữ, giờ hiện). Bản tiếng Anh sau này chỉ cần
//   một file chữ song song.
// Hai composition: SinhTon365LopPhuBang (151 khung, mỗi cảnh một khung đã hiện đủ lớp phủ, để so cột) và
// SinhTon365LopPhu (cả phim theo giờ thật của bảng cảnh).

export type Canh = (typeof bangCanh)[number];
type Muc = {
  loai: string; gan?: string | [number, number]; chu?: string; luc?: number; het?: number; ben?: number;
  nam?: number; nu?: number; tu?: { nam: number; nu: number }; tong?: number;
};
type NvTd = { dau: number[]; dinh: number[]; r: number; tay_p: number[]; tay_t: number[]; chan: number[] };
type TaDo = { nv: NvTd[]; vat: { ten: string; hop: number[] }[]; bang: number[] | null };

const W = 1920, H = 1080, LE = 70;
// REMOTION_GOHA_LOOK=toon renders the toon draft: its coordinates come from du-lieu-toon/ and its frames from the
// public dir passed with --public-dir (studio/out/sinh-ton-365/nhap-toon/public); the old look keeps du-lieu/.
const TOON = process.env.REMOTION_GOHA_LOOK === 'toon';
// Bản tiếng Anh (REMOTION_GOHA_LANG=en) dựng lại cảnh có chữ 3D, nên toạ độ gắn lấy từ du-lieu-toon-en/.
const toaDo = TOON ? (EN ? toaDoToonEn : toaDoToon) : toaDoCu;
const toaDoChay = TOON ? (EN ? toaDoChayToonEn : toaDoChayToon) : toaDoChayCu;
const MUC = (lopPhu as unknown as { canh: Record<string, Muc[]> }).canh;
const TD = toaDo as unknown as Record<string, TaDo>;
const TDC = toaDoChay as unknown as Record<string, TaDo[]>;
/** Lớp phủ gắn vào màn hình (không theo máy): nhãn giờ, tiêu đề, viền, hồi tưởng, chú thích không gắn chỗ. */
const theoMan = (m: Muc) => ['the-gio', 'tieu-de', 'vien', 'hoi-tuong'].includes(m.loai) || (m.loai === 'chu-thich' && !m.gan);
const emVaoRa = (t: number) => 0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, Math.max(0, (t - 0.06) / 0.88)));

/** Trôi 2.5D cho cảnh chưa có máy chạy thật: đẩy, kéo lùi, lia hay trôi rất chậm quanh đầu nhân vật chính. */
const troiTinh = (c: Canh, f: number, td?: TaDo) => {
  const t = Math.min(1, Math.max(0, f / Math.max(1, khungCanh(c) - 1)));
  const n0 = td?.nv.find((n) => n.dau[2] > 0);
  const ox = n0 ? kep(n0.dau[0], 0.15, 0.85) * W : W / 2, oy = n0 ? kep(n0.dau[1], 0.15, 0.85) * H : H / 2;
  const ben = c.canh % 2 ? 1 : -1;
  // biên độ theo nhịp của mẫu: máy chạy gần như mọi giây, đẩy và kéo lùi thấy rõ trong 2–3 giây
  if (c.may === 'day') return { s: 1 + 0.14 * emVaoRa(t), tx: 0, ox, oy };
  if (c.may === 'keo-lui') return { s: 1.16 - 0.16 * (1 - (1 - t) ** 3), tx: 0, ox, oy };
  if (c.may === 'lia') return { s: 1.1, tx: ben * W * 0.045 * (2 * emVaoRa(t) - 1), ox, oy };
  return { s: 1.02 + 0.07 * t, tx: ben * W * 0.012 * (2 * t - 1), ox, oy };
};
export const CANH = bangCanh as Canh[];
export const FPS = 30;
export const khungCanh = (c: Canh) => Math.max(1, Math.round(c.dai * FPS));

const kep = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

/** Điểm gắn trên khung (px): tâm, đỉnh, bán kính đầu; hoặc hộp đạo cụ / bảng; hoặc toạ độ khung. */
type Gan = { x: number; y: number; r: number; dinh: number; hop?: number[]; nguoi: boolean; thieu?: boolean };
const timGan = (gan: Muc['gan'], td?: TaDo): Gan => {
  if (Array.isArray(gan)) return { x: gan[0] * W, y: gan[1] * H, r: 60, dinh: gan[1] * H, nguoi: false };
  if (typeof gan === 'string' && td) {
    const m = /^nv(\d)$/.exec(gan);
    const n = m ? td.nv[Number(m[1])] : undefined;
    if (n && n.dau[2] > 0) return { x: n.dau[0] * W, y: n.dau[1] * H, r: Math.max(18, n.r * H), dinh: n.dinh[1] * H, nguoi: true };
    const v = gan.startsWith('vat:') ? td.vat.find((o) => o.ten === gan.slice(4)) : undefined;
    const h = v?.hop ?? (gan === 'bang' ? td.bang ?? undefined : undefined);
    if (h) return { x: ((h[0] + h[2]) / 2) * W, y: ((h[1] + h[3]) / 2) * H, r: ((h[3] - h[1]) * H) / 2, dinh: h[1] * H, hop: h, nguoi: false };
  }
  // không thấy chỗ gắn (đạo cụ không có hình như lửa, hay nằm ngoài khung): chỗ trống phía đối diện người thứ nhất
  const n0 = td?.nv.find((n) => n.dau[2] > 0);
  const x = n0 ? (n0.dau[0] > 0.5 ? 0.24 : 0.76) : 0.5;
  return { x: x * W, y: H * 0.62, r: 70, dinh: H * 0.55, nguoi: false, thieu: true };
};

/** Ký hiệu cạnh đầu: đặt trên đầu, lệch về phía giữa khung; đầu quá to hoặc sát mép trên thì đặt sang bên. */
const quanhDau = (g: Gan, co: number, ben: number, cao: number, ngang: number): Diem => {
  let x = g.x + ben * g.r * ngang;
  let y = g.y - g.r * cao;
  if (y - co * 0.6 < LE) {
    x = g.x + ben * (g.r * 1.05 + co * 0.7);
    y = Math.max(g.y - g.r * 0.55, LE + co * 0.6);
  }
  return { x: kep(x, LE + co * 0.6, W - LE - co * 0.6), y: kep(y, LE + co * 0.6, H - LE - co * 0.6) };
};

const coKyHieu = (g: Gan, a: number, b: number, k: number) => kep(g.r * k, a, b);

const MotMuc: React.FC<{ m: Muc; f: number; td?: TaDo; seed: string; vienTren: boolean }> = ({ m, f, td, seed, vienTren }) => {
  const { fps } = useVideoConfig();
  const g = timGan(m.gan, td);
  const ben = m.ben ?? (g.x > W / 2 ? -1 : 1);
  switch (m.loai) {
    case 'no': {
      const co = kep(g.nguoi ? g.r * 1.3 : 190, 150, 260);
      // gắn vật: đặt chéo phía ngoài vật, nhường phía giữa khung cho thẻ nhãn của cùng vật
      const nuaVat = g.hop ? ((g.hop[2] - g.hop[0]) * W) / 2 : 0;
      const p = g.nguoi ? { x: g.x + ben * (g.r + co * 0.9), y: g.y + g.r * 0.2 } : g.hop ? { x: g.x - ben * (nuaVat + co * 0.55), y: g.y - co * 0.25 } : { x: g.x, y: g.y };
      return <ChuNo p={{ x: kep(p.x, LE + co, W - LE - co), y: kep(p.y, LE + co * 0.5, H - LE - co * 0.5) }} chu={m.chu ?? ''} f={f} fps={fps} co={co} seed={seed} />;
    }
    case 'y-tuong': { const co = coKyHieu(g, 70, 190, 0.9); return <TiaYTuong p={quanhDau(g, co, ben, 1.6, 0.5)} f={f} fps={fps} co={co} />; }
    case 'sao': { const co = coKyHieu(g, 60, 180, 0.8); return <DauBat p={quanhDau(g, co, ben, 1.5, 0.7)} chu={m.chu ?? '!'} f={f} fps={fps} co={co} />; }
    case 'mo-hoi': {
      const co = coKyHieu(g, 26, 110, 0.36);
      const p = { x: kep(g.x + ben * g.r * 1.02, LE, W - LE), y: kep(g.y - g.r * 0.3, LE + co, H - LE) };
      return <GiotMoHoi p={p} f={f} fps={fps} co={co} ben={ben} />;
    }
    case 'tim': { const co = coKyHieu(g, 50, 150, 0.6); return <TimGiay p={quanhDau(g, co, ben, 1.25, 0.9)} f={f} fps={fps} co={co} />; }
    case 'zzz': { const co = coKyHieu(g, 60, 160, 0.7); return <Zzz p={quanhDau(g, co, ben, 1.0, 0.8)} f={f} fps={fps} co={co} ben={ben} />; }
    case 'nhan': {
      const co = 150;
      const neo = g.nguoi ? { x: g.x, y: g.dinh } : { x: g.x, y: g.hop ? g.hop[1] * H : g.y };
      const nua = ((m.chu ?? '').length * 45 * 0.66 + 75) / 2;
      const tren = vienTren ? 175 : LE + 50; // dưới viền điện ảnh nếu cảnh có viền
      const p = { x: kep(neo.x + ben * 90, LE + nua, W - LE - nua), y: kep(neo.y - 140, tren, H - LE - 50) };
      return <TheNhan p={p} neo={neo} chu={m.chu ?? ''} f={f} fps={fps} co={co} day={!g.thieu} />;
    }
    case 'chu-thich': {
      const co = 130;
      const w = (m.chu ?? '').length * co * 0.17 + co * 0.6;
      // không gắn: dải chú thích nằm dưới khung như một dòng bình luận, trên viền điện ảnh
      const p = !m.gan ? { x: W / 2, y: H - 205 } : g.nguoi ? { x: g.x + ben * (g.r * 1.25 + w / 2), y: g.y + g.r * 0.15 } : { x: g.x, y: (g.hop ? g.hop[3] * H : g.y) + 80 };
      return <BangKeo p={{ x: kep(p.x, LE + w / 2, W - LE - w / 2), y: kep(p.y, LE + 50, H - LE - 50) }} chu={m.chu ?? ''} f={f} fps={fps} co={co} seed={seed} />;
    }
    case 'the-gio': return <TheGio chu={m.chu ?? ''} f={f} fps={fps} y={vienTren ? 150 : 86} />;
    case 'tieu-de': return <TieuDe chu={m.chu ?? ''} f={f} fps={fps} />;
    case 'bang-dem': {
      if (!td?.bang) return null;
      const h = td.bang.map((v, i) => v * (i % 2 ? H : W)) as [number, number, number, number];
      return <BangDem hop={h} f={f} fps={fps} nam={m.nam} nu={m.nu} tu={m.tu} tong={m.tong} chu={m.chu} />;
    }
    default: return null;
  }
};

/** Một cảnh: nền Blender + mọi lớp phủ. f = khung tính từ đầu cảnh. tinh = khung tĩnh để so cột (bỏ qua giờ hết). */
export const CanhLopPhu: React.FC<{ c: Canh; f: number; tinh?: boolean }> = ({ c, f, tinh }) => {
  const { fps } = useVideoConfig();
  const ds = MUC[String(c.canh)] ?? [];
  const so = String(c.canh).padStart(3, '0');
  const chay = TDC[String(c.canh)];
  const fi = chay ? Math.min(chay.length - 1, Math.max(0, f)) : 0;
  const td: TaDo | undefined = chay ? { ...TD[String(c.canh)], ...chay[fi] } : TD[String(c.canh)];
  const nen = chay ? `sinh-ton-365/chay/c${so}/${String(fi + 1).padStart(4, '0')}.png` : `sinh-ton-365/nen/c${so}.png`;
  const troi = chay ? null : troiTinh(c, f, td);
  const hoiTuong = ds.some((m) => m.loai === 'hoi-tuong');
  const vien = ds.find((m) => m.loai === 'vien');
  if (c.bo_canh === 'do-hoa') return <DoHoa c={c} f={f} />;
  // bảng trên trời mà kế hoạch không ghi số: viết chữ của cảnh lên bảng (bảng Blender đã để trống chữ)
  const coBang = ds.some((m) => m.loai === 'bang-dem');
  const chuBang = !coBang && td?.bang ? c.bang_dem ?? c.chu : null;
  const ve = (m: Muc, i: number) => {
    const bd = Math.round((m.luc ?? 0) * fps);
    const lf = f - bd;
    if (lf < 0 || m.loai === 'vien' || m.loai === 'hoi-tuong') return null;
    const het = !tinh && m.het !== undefined ? Math.round(m.het * fps) - bd : undefined;
    if (het !== undefined && lf > het) return null;
    const o = het !== undefined ? Math.min(1, (het - lf) / 6) : 1;
    return <g key={i} opacity={o}><MotMuc m={m} f={lf} td={td} seed={`${c.canh}-${i}`} vienTren={!!vien} /></g>;
  };
  const svg = { width: W, height: H, viewBox: `0 0 ${W} ${H}`, style: { position: 'absolute' as const, inset: 0 } };
  return (
    <AbsoluteFill style={{ backgroundColor: '#140D0B', overflow: 'hidden' }}>
      {/* lớp theo cảnh: nền và mọi thứ gắn vào người, vật, bảng; trôi cùng nền */}
      <div style={{ position: 'absolute', inset: 0, transform: troi ? `translateX(${troi.tx}px) scale(${troi.s})` : undefined, transformOrigin: troi ? `${troi.ox}px ${troi.oy}px` : undefined }}>
        <Img src={staticFile(nen)} style={{ width: W, height: H, filter: hoiTuong ? 'sepia(0.85) saturate(0.7) contrast(1.05) brightness(0.95)' : undefined }} />
        <svg {...svg}>
          <LopPhuDefs f={f} />
          {chay ? <HieuUng canh={c.canh} gio={c.gio} f={fi} vat={td?.vat ?? []}
            dau={(td?.nv ?? []).filter((n) => n.dau[2] > 0).map((n) => ({ x: n.dau[0] * W, y: n.dau[1] * H, r: Math.max(18, n.r * H) }))} /> : null}
          {chuBang && td?.bang ? <BangDem hop={td.bang.map((v, i) => v * (i % 2 ? H : W)) as [number, number, number, number]} f={f} fps={fps} chu={chuBang} /> : null}
          {ds.map((m, i) => (theoMan(m) ? null : ve(m, i)))}
        </svg>
      </div>
      {/* lớp theo màn hình: đứng yên khi máy chạy */}
      <svg {...svg}>
        {hoiTuong ? <><rect width={W} height={H} filter="url(#lpHat)" /><rect width={W} height={H} fill="url(#lpToi)" /></> : null}
        {ds.map((m, i) => (theoMan(m) ? ve(m, i) : null))}
        {vien ? <VienPhim f={f - Math.round((vien.luc ?? 0) * fps)} fps={fps} /> : null}
      </svg>
    </AbsoluteFill>
  );
};

/** Khung "đã hiện đủ" của một cảnh để so cột: sau mục hiện muộn nhất 0,7 s, không quá 90 % độ dài cảnh. */
export const khungTinh = (c: Canh): number => {
  const ds = MUC[String(c.canh)] ?? [];
  const muon = ds.reduce((a, m) => Math.max(a, m.luc ?? 0), 0);
  const t = c.bo_canh === 'do-hoa' ? c.dai * 0.85 : Math.min(c.dai * 0.9, muon + 1.4);
  return Math.max(0, Math.round(t * FPS));
};

/** 151 khung: khung thứ i là cảnh i+1 ở lúc đã hiện đủ lớp phủ. */
export const SinhTon365LopPhuBang: React.FC = () => {
  const i = useCurrentFrame();
  const c = CANH[i];
  return c ? <CanhLopPhu c={c} f={khungTinh(c)} tinh /> : null;
};

/** Cả phim animatic có lớp phủ chạy theo giờ thật: cảnh có máy chạy dùng chuỗi khung Blender, cảnh khác trôi 2.5D. */
export const SinhTon365LopPhu: React.FC = () => {
  let bd = 0;
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      {CANH.map((c) => {
        const from = bd;
        const dur = khungCanh(c);
        bd += dur;
        return (
          <Sequence key={c.canh} from={from} durationInFrames={dur}>
            <MotCanhChay c={c} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

const MotCanhChay: React.FC<{ c: Canh }> = ({ c }) => <CanhLopPhu c={c} f={useCurrentFrame()} />;

export const TONG_KHUNG = CANH.reduce((a, c) => a + khungCanh(c), 0);
