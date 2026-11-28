import React from 'react';
import { random } from 'remotion';
import mayTay from './du-lieu-ke-thua/may-tay.json';
import hieuUngCu from './du-lieu/hieu-ung.json';
import hieuUngToon from './du-lieu-toon/hieu-ung.json';
// REMOTION_GOHA_LOOK=toon: the toon draft's effect points (du-lieu-toon/, written by chuan-bi-lop-phu.py for nhap-toon)
const hieuUng = process.env.REMOTION_GOHA_LOOK === 'toon' ? hieuUngToon : hieuUngCu;

// Hiệu ứng môi trường của "Sinh tồn 365", vẽ trên khung Blender ở lớp theo cảnh. Mỗi cảnh bật bằng khoá "hieu_ung" trong
// may-tay.json (danh sách tên dưới đây), chỉ bật khi lời hoặc hình của cảnh có lý do. Điểm phát lấy từ
// du-lieu/hieu-ung.json (animatic.py --chay ghi c###-hieu.json từng khung: lửa, mép nước, chân người, trực thăng; gộp
// bằng tools/kiem/chuan-bi-lop-phu.py), nên hạt bám đúng chỗ khi máy chạy.
//   cat  cát tung dưới chân người chạy, người rơi chạm đất, gió cánh quạt trực thăng sát đất
//   bot  bọt và bụi nước dọc mép nước, theo nhịp sóng
//   khoi khói và tàn lửa bốc từ mọi đống lửa, ngọn đuốc trên khung
//   hoi  hơi nước bốc từ ấm nhôm (vat "am-nhom" của toa-do)
//   mua  mưa xiên và lá bay ngang (bão)
//   dom  đom đóm, bụi sáng lơ lửng (đêm)
//   bui  hạt bụi trong nắng (cảnh ngày rộng)
// Mọi hạt mờ đi khi lấn vào đầu các vai có tên (không che mặt). Màu theo tông đen, nâu, tím của phim.

type HK = { lua: number[][]; bo: number[][]; chan: number[][]; tt: number[][] };
export type DauVai = { x: number; y: number; r: number };
export type VatTd = { ten: string; hop: number[] };

const W = 1920, H = 1080, FPS = 30;
const PX_M = 1867; // điểm ảnh mỗi mét ở 1 m với ống 35 mm (ước, cho mép nước khi không có người làm thước)
const HU = hieuUng as unknown as Record<string, HK[]>;
const MT = mayTay as unknown as Record<string, { hieu_ung?: string[] } | string>;
export const hieuCanh = (canh: number): string[] => {
  const o = MT[String(canh)];
  return typeof o === 'object' && o?.hieu_ung ? o.hieu_ung : [];
};

const MAU_CAT: Record<string, string> = { 'binh-minh': '#D9A47E', ngay: '#D6B48E', 'hoang-hon': '#C98C68', dem: '#9C8AAE', bao: '#8C8698' };
const MAU_BOT: Record<string, string> = { 'binh-minh': '#F2DCD4', ngay: '#EEE4EE', 'hoang-hon': '#EACAC0', dem: '#B8A8DC', bao: '#CFCADA' };
const MAU_KHOI: Record<string, string> = { 'binh-minh': '#7A6670', ngay: '#857480', 'hoang-hon': '#6E5A62', dem: '#8C7C9C', bao: '#7A7484' }; // đêm: khói ánh trăng, sáng hơn nền
const MAU_BUI: Record<string, string> = { 'binh-minh': '#F4C99E', ngay: '#F6E3C4', 'hoang-hon': '#F2B88E', dem: '#CDB8F0', bao: '#D0CAD8' };

const kep = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
const r = (s: string) => random(s);

/** Hệ số mờ khi hạt lấn vào đầu một vai có tên: 1 ngoài vùng, 0 sát tâm đầu. */
const cheDau = (x: number, y: number, dau: DauVai[]) => {
  let a = 1;
  for (const d of dau) {
    const k = Math.hypot(x - d.x, y - d.y) / (d.r * 1.8);
    if (k < 1) a = Math.min(a, Math.max(0, (k - 0.55) / 0.45));
  }
  return a;
};

type Hat = { x: number; y: number; r: number; o: number; c: string; rx?: number };
const Cham: React.FC<{ ds: Hat[]; loc?: string }> = ({ ds, loc }) => (
  <g filter={loc ? `url(#${loc})` : undefined}>
    {ds.map((h, i) => (h.o > 0.01 ? (h.rx ? <ellipse key={i} cx={h.x} cy={h.y} rx={h.rx} ry={h.r} fill={h.c} opacity={h.o} /> : <circle key={i} cx={h.x} cy={h.y} r={h.r} fill={h.c} opacity={h.o} />) : null))}
  </g>
);

/** Cát tung: hạt văng theo đường parabol và một làn bụi nở ra dưới chân; trực thăng thổi bụi toả tròn. */
const catTung = (ks: HK[], f: number, canh: number, mau: string, dau: DauVai[]) => {
  const hat: Hat[] = [], bui: Hat[] = [];
  const L = 18;
  for (let s = Math.max(0, f - L); s <= f; s++) {
    const k = ks[s];
    if (!k) continue;
    const a = f - s, t = a / FPS;
    for (const e of k.chan) {
      const [x, y, , v, vz, cao, i] = e;
      const pm = (cao * H) / 1.7;
      if (pm < 6) continue;
      const truoc = ks[s - 1]?.chan.find((p) => p[6] === i);
      const cham = truoc !== undefined && truoc[4] < -2.5 && vz > -1;
      const chay = v > 0.8 && (s + i) % 2 === 0;
      if (!cham && !chay) continue;
      const n = cham ? 14 : v > 3 ? 4 : 2;
      for (let j = 0; j < n; j++) {
        const sd = `${canh}-c-${s}-${i}-${j}`;
        const life = 9 + 9 * r(sd + 'l');
        if (a > life) continue;
        const vx = (r(sd + 'x') - 0.5) * (cham ? 3 : 1.6);
        const vy = (cham ? 1.2 : 0.8) + 1.4 * r(sd + 'y');
        const len = Math.max(0, vy * t - 0.5 * 6 * t * t);
        const px = x * W + vx * t * pm, py = y * H - len * pm;
        hat.push({ x: px, y: py, r: kep((0.012 + 0.018 * r(sd + 'r')) * pm, 1.4, 7), o: 0.8 * (1 - a / life) * cheDau(px, py, dau), c: mau });
      }
      if (a <= 16) {
        const u = a / 16;
        const px = x * W, py = y * H - 0.05 * pm;
        bui.push({ x: px, y: py, r: kep((0.08 + 0.22 * u) * pm * (cham ? 1.8 : 1), 3, 160), rx: kep((0.16 + 0.5 * u) * pm * (cham ? 1.8 : 1), 5, 320), o: 0.32 * (1 - u) * cheDau(px, py, dau), c: mau });
      }
    }
    for (const [x, y, z, cao] of k.tt) {
      if (cao > 16 || z <= 0) continue;
      const pm = PX_M / z, manh = 1 - cao / 16;
      for (let j = 0; j < 3; j++) {
        const sd = `${canh}-t-${s}-${j}`;
        const life = 20;
        if (a > life) continue;
        const goc = r(sd) * Math.PI * 2;
        const vt = (2 + 3 * r(sd + 'v')) * manh;
        const px = x * W + Math.cos(goc) * vt * t * pm, py = y * H + Math.sin(goc) * vt * t * pm * 0.3 - 0.4 * t * pm;
        bui.push({ x: px, y: py, r: kep((0.3 + 0.9 * t) * pm, 3, 200), rx: kep((0.6 + 1.6 * t) * pm, 6, 380), o: 0.3 * manh * (1 - a / life) * cheDau(px, py, dau), c: mau });
      }
    }
  }
  return <><Cham ds={bui} loc="huMo6" /><Cham ds={hat} /></>;
};

/** Bọt và bụi nước dọc mép nước, dồn theo nhịp sóng khoảng 2,2 s. */
const botSong = (ks: HK[], f: number, canh: number, mau: string, dau: DauVai[]) => {
  const giot: Hat[] = [], bot: Hat[] = [];
  const L = 26;
  for (let s = Math.max(0, f - L); s <= f; s++) {
    const k = ks[s];
    if (!k) continue;
    const a = f - s, t = a / FPS;
    k.bo.forEach(([x, y, z, id], j0) => {
      const p = id ?? j0; // chỉ số điểm dọc bờ, ổn định giữa các khung
      if (z <= 0 || (s + p) % 3 !== 0) return;
      const song = 0.3 + 0.7 * Math.max(0, Math.sin((2 * Math.PI * s) / 66 + p * 0.9));
      const sd = `${canh}-b-${s}-${p}`;
      if (r(sd) > song) return;
      const pm = PX_M / z;
      const px0 = x * W + (r(sd + 'x') - 0.5) * 0.8 * pm;
      if (a <= L) {
        const u = a / L;
        const rx = kep((0.3 + 0.6 * u) * pm, 4, 110); // một vệt bọt mảnh nằm dọc mép nước, nở ra rồi tan
        bot.push({ x: px0, y: y * H, r: Math.max(1, rx * 0.1), rx, o: 0.4 * Math.sin(Math.PI * u) * cheDau(px0, y * H, dau), c: mau });
      }
      for (let j = 0; j < 2; j++) {
        const sj = sd + 'g' + j;
        const life = 12 + 8 * r(sj + 'l');
        if (a > life) continue;
        const vy = 0.6 + 0.8 * r(sj + 'y');
        const len = Math.max(0, vy * t - 0.5 * 7 * t * t);
        const px = px0 + (r(sj + 'x') - 0.5) * 0.9 * t * pm, py = y * H - len * pm;
        giot.push({ x: px, y: py, r: kep(0.02 * pm, 1.1, 3.5), o: 0.7 * (1 - a / life) * cheDau(px, py, dau), c: mau });
      }
    });
  }
  return <><Cham ds={bot} loc="huMo3" /><Cham ds={giot} /></>;
};

/** Khói và tàn lửa: tối đa 6 đống lửa lớn nhất trên khung, mỗi đống một cột khói uốn và tàn bay lên. */
const khoiLua = (k: HK, vat: VatTd[], f: number, canh: number, mau: string, dau: DauVai[]) => {
  const khoi: Hat[] = [], tan: Hat[] = [];
  // lõi lửa ra ngoài khung (máy cận ngọn lửa) thì phát từ đỉnh hộp đạo cụ "lua" của toa-do: rộng khoảng 1 m
  const hop = vat.filter((v) => v.ten === 'lua').map((v) => [(v.hop[0] + v.hop[2]) / 2, v.hop[1] + 0.25 * (v.hop[3] - v.hop[1]), 1, (0.6 * (v.hop[2] - v.hop[0]) * W) / H]);
  const ds = (k.lua.length ? [...k.lua] : hop).sort((a, b) => b[3] - a[3]).slice(0, 6);
  ds.forEach(([x, y, , h], q) => {
    const pm = (h * H) / 0.6;
    if (pm < 4) return;
    const fx = x * W, fy = y * H - 0.25 * pm;
    for (let j = 0; j < 10; j++) {
      const sd = `${canh}-k-${q}-${j}`;
      const u = (f / 75 + j / 10 + r(sd) * 0.1) % 1;
      const px = fx + (Math.sin(u * 3 + r(sd + 'p') * 6) * 0.22 + 0.5 * u * (r(sd + 'd') - 0.3)) * pm;
      const py = fy - (0.3 + u * 2.6) * pm;
      khoi.push({ x: px, y: py, r: kep((0.1 + 0.45 * u) * pm, 3, 240), o: 0.42 * Math.sin(Math.PI * u) * cheDau(px, py, dau), c: mau });
    }
    for (let j = 0; j < 9; j++) {
      const sd = `${canh}-e-${q}-${j}`;
      const u = (f / 42 + j / 9 + r(sd) * 0.3) % 1;
      const px = fx + ((r(sd + 'x') - 0.5) * 0.35 + Math.sin(u * 9 + r(sd + 'p') * 6) * 0.12) * pm;
      const py = fy - (0.05 + u * 1.9) * pm;
      const nhay = 0.6 + 0.4 * Math.sin(f * 0.9 + j * 2.1);
      tan.push({ x: px, y: py, r: kep(0.022 * pm, 1.3, 5), o: (1 - u) * nhay * cheDau(px, py, dau), c: u < 0.4 ? '#FFC060' : '#FF7A2A' });
    }
  });
  return <><Cham ds={khoi} loc="huMo6" /><Cham ds={tan} loc="huSang" /></>;
};

/** Hơi nước từ ấm nhôm: vài làn trắng mảnh bốc lên từ miệng ấm. */
const hoiNuoc = (vat: VatTd[], f: number, canh: number, dau: DauVai[]) => {
  const ds: Hat[] = [];
  vat.filter((v) => v.ten === 'am-nhom').forEach((v, q) => {
    const [x0, y0, x1] = v.hop;
    const pm = ((x1 - x0) * W) / 0.45;
    if (pm < 4) return;
    const fx = ((x0 + x1) / 2) * W, fy = y0 * H;
    for (let j = 0; j < 8; j++) {
      const sd = `${canh}-h-${q}-${j}`;
      const u = (f / 50 + j / 8 + r(sd) * 0.1) % 1;
      const px = fx + Math.sin(u * 4 + r(sd + 'p') * 6) * 0.1 * pm, py = fy - u * 0.9 * pm;
      ds.push({ x: px, y: py, r: kep((0.05 + 0.18 * u) * pm, 2, 120), o: 0.4 * Math.sin(Math.PI * u) * cheDau(px, py, dau), c: '#EEE6EE' });
    }
  });
  return <Cham ds={ds} loc="huMo3" />;
};

/** Bão: mưa xiên hai lớp (gần dày, xa mảnh) và lá cọ bay ngang, gió giật theo nhịp. */
const muaLa = (f: number, canh: number, dau: DauVai[]) => {
  const giat = 0.75 + 0.25 * Math.sin(f * 0.13);
  const vach: React.ReactNode[] = [];
  for (let i = 0; i < 170; i++) {
    const sd = `${canh}-m-${i}`;
    const gan = i < 50;
    const v = (gan ? 70 : 48) + 20 * r(sd + 'v');
    const dai = gan ? 70 + 40 * r(sd + 'l') : 30 + 20 * r(sd + 'l');
    const y = ((f * v + r(sd + 'y') * H * 1.4) % (H * 1.4)) - 0.2 * H;
    const x = r(sd + 'x') * W * 1.3 - 0.15 * W + 0.3 * y * giat;
    const o = (gan ? 0.32 : 0.22) * cheDau(x, y, dau);
    if (o > 0.01) vach.push(<line key={i} x1={x} y1={y} x2={x - 0.3 * dai * giat} y2={y - dai} stroke="#C8C4D8" strokeWidth={gan ? 2.6 : 1.3} opacity={o} strokeLinecap="round" />);
  }
  const la: React.ReactNode[] = [];
  for (let i = 0; i < 9; i++) {
    const sd = `${canh}-la-${i}`;
    const vx = (18 + 16 * r(sd + 'v')) * giat;
    const x = ((f * vx + r(sd + 'x') * W * 1.6) % (W * 1.6)) - 0.3 * W;
    const y = (0.1 + 0.75 * r(sd + 'y')) * H + Math.sin(f * 0.11 + r(sd + 'p') * 6) * 70;
    const co = 12 + 18 * r(sd + 'c');
    const o = 0.85 * cheDau(x, y, dau);
    if (o > 0.01) la.push(
      <g key={i} transform={`translate(${x},${y}) rotate(${f * (8 + 10 * r(sd + 'q')) + r(sd) * 360}) scale(1,${0.35 + 0.65 * Math.abs(Math.sin(f * 0.2 + i))})`} opacity={o}>
        <path d={`M${-co},0 Q0,${-co * 0.45} ${co},0 Q0,${co * 0.45} ${-co},0Z`} fill={i % 3 ? '#5E5A34' : '#7A5A3A'} stroke="#2E1E18" strokeWidth={1.5} />
      </g>,
    );
  }
  return <><g>{vach}</g><g>{la}</g></>;
};

/** Đêm: đom đóm vàng và bụi sáng tím lơ lửng, chập chờn, trôi chậm. */
const domDom = (f: number, canh: number, dau: DauVai[]) => {
  const loi: Hat[] = [], quang: Hat[] = [];
  for (let i = 0; i < 26; i++) {
    const sd = `${canh}-d-${i}`;
    const sp = 0.6 + 0.8 * r(sd + 's');
    const x = r(sd + 'x') * W + 70 * Math.sin(f * 0.021 * sp + r(sd + 'a') * 6) + 30 * Math.sin(f * 0.053 + r(sd + 'b') * 6);
    const y = (0.22 + 0.72 * r(sd + 'y')) * H + 45 * Math.sin(f * 0.017 * sp + r(sd + 'c') * 6) - ((f * 0.4 * sp) % 120);
    const sang = 0.2 + 0.8 * Math.max(0, Math.sin(f * 0.07 * (0.7 + r(sd + 'n')) + r(sd + 'p') * 6)) ** 2;
    const c = i % 3 === 0 ? '#CDB8F0' : '#F2CF86';
    const che = cheDau(x, y, dau);
    const co = 2.2 + 2.6 * r(sd + 'r');
    loi.push({ x, y, r: co, o: 0.95 * sang * che, c });
    quang.push({ x, y, r: co * 4.5, o: 0.32 * sang * che, c });
  }
  return <><Cham ds={quang} loc="huMo6" /><Cham ds={loi} loc="huSang" /></>;
};

/** Ngày rộng: hạt bụi trong nắng, vài hạt lớn nhoè như ở gần ống kính. */
const buiNang = (f: number, canh: number, mau: string, dau: DauVai[]) => {
  const nho: Hat[] = [], to: Hat[] = [];
  for (let i = 0; i < 40; i++) {
    const sd = `${canh}-n-${i}`;
    const lon = i < 7;
    const sp = (lon ? 1.6 : 0.6) * (0.6 + 0.8 * r(sd + 's'));
    const x = ((r(sd + 'x') * W * 1.2 + f * sp * 0.9) % (W * 1.2)) - 0.1 * W + 25 * Math.sin(f * 0.03 + r(sd + 'a') * 6);
    const y = ((((r(sd + 'y') * H * 1.2 - f * sp * 0.45) % (H * 1.2)) + H * 1.2) % (H * 1.2)) - 0.1 * H;
    const nhay = 0.45 + 0.55 * Math.abs(Math.sin(f * 0.05 * (0.5 + r(sd + 'n')) + r(sd + 'p') * 6));
    const che = cheDau(x, y, dau);
    if (lon) to.push({ x, y, r: 12 + 14 * r(sd + 'r'), o: 0.13 * nhay * che, c: mau });
    else nho.push({ x, y, r: 1.4 + 2.2 * r(sd + 'r'), o: 0.55 * nhay * che, c: mau });
  }
  return <><Cham ds={to} loc="huMo6" /><Cham ds={nho} loc="huMo1" /></>;
};

/** Các hiệu ứng bật cho cảnh, ở khung fi (khung Blender tính từ đầu cảnh). */
export const HieuUng: React.FC<{ canh: number; gio: string; f: number; dau: DauVai[]; vat: VatTd[] }> = ({ canh, gio, f, dau, vat }) => {
  const bat = hieuCanh(canh);
  if (!bat.length) return null;
  const ks = HU[String(canh)] ?? [];
  const k = ks[Math.min(ks.length - 1, Math.max(0, f))];
  return (
    <g>
      <defs>
        <filter id="huMo1" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1" /></filter>
        <filter id="huMo3" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" /></filter>
        <filter id="huMo6" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7" /></filter>
        <filter id="huSang" x="-100%" y="-100%" width="300%" height="300%">
          <feGaussianBlur stdDeviation="2.5" result="m" /><feMerge><feMergeNode in="m" /><feMergeNode in="SourceGraphic" /></feMerge>
        </filter>
      </defs>
      {bat.includes('bui') ? buiNang(f, canh, MAU_BUI[gio] ?? MAU_BUI.ngay, dau) : null}
      {bat.includes('dom') ? domDom(f, canh, dau) : null}
      {bat.includes('bot') && ks.length ? botSong(ks, f, canh, MAU_BOT[gio] ?? MAU_BOT.ngay, dau) : null}
      {bat.includes('khoi') && k ? khoiLua(k, vat, f, canh, MAU_KHOI[gio] ?? MAU_KHOI.ngay, dau) : null}
      {bat.includes('hoi') ? hoiNuoc(vat, f, canh, dau) : null}
      {bat.includes('cat') && ks.length ? catTung(ks, f, canh, MAU_CAT[gio] ?? MAU_CAT.ngay, dau) : null}
      {bat.includes('mua') ? muaLa(f, canh, dau) : null}
    </g>
  );
};
