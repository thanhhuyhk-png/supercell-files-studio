import React from 'react';
import { clamp, easeOut, easeInOut, backOut, rnd, lerp } from './anim';
import { FONT } from './fonts';
import { Glow } from './light';
import { Hero, LOOKS, HEAD, basePose, joints, toWorld, Pose, Expr } from './rig';
import { Chai } from './vat-dung';
import { STUDIO } from '../studio.config';

/*
 * ĐIỆN THOẠI VÀ 16 MÀN HÌNH cho cảnh INSERT (phim «bán mật ong giả cho chính mẹ mình»). Mọi thứ hư cấu:
 * không logo, không giao diện thương hiệu thật, không người thật.
 *
 * HỆ TOẠ ĐỘ
 *   Màn hình cục bộ 390 × 844 (MAN), gốc ở góc trên trái màn; mọi `Man*` vẽ trong khung này.
 *   `DienThoai` đặt máy trong thế giới 1920 × 1080: (x, y) = TÂM máy, s = tỉ lệ, rot = độ nghiêng (độ, + là theo
 *   chiều kim đồng hồ). Vỏ máy dày 13 đơn vị quanh màn (cả máy 416 × 870 khi s = 1).
 *   `diemMan(x, y, s, rot, px, py)` đổi điểm cục bộ (px, py) trên màn ra toạ độ thế giới (để đặt ngón tay đúng nút).
 *
 * API
 *   <DienThoai x y s rot? glow? dark? gio? id> {màn} </DienThoai>
 *     glow: 0..1 (hoặc true = 0.55) quầng sáng xanh lạnh hắt ra ngoài (ánh màn lên mặt người). Cần SetDefs (g3cool).
 *     dark: 0..1 làm tối màn (1 = màn tắt, chỉ còn phản chiếu kính).
 *     gio: chuỗi giờ của máy («20:15», «23:58»…), mặc định '21:47'. Mọi màn bên trong đọc theo: thanh trạng thái,
 *       đồng hồ lớn ở màn khoá (ManThongBao), giờ tin vừa tới (ManTinNhan). DienThoaiTrangThai({gio}) vẫn ghi đè riêng được.
 *     id: duy nhất trong khung (dùng cho clipPath, gradient). Màn bên trong có id riêng, khác id máy.
 *   Mỗi màn: `t` (khung hình của shot), `id` (duy nhất), cộng props riêng. Mỗi màn tự vẽ thanh trạng thái
 *   (DienThoaiTrangThai, giờ theo `gio` của máy) đúng màu mực, nên shot không cần biết màn sáng hay tối.
 *   ManLive / ManLiveKol nhúng Hero (filter rimR của KitDefs: tập thật và KhungKiem đều đã mount).
 *
 * ĐẶT ĐẦY KHUNG (INSERT): <DienThoai x={960} y={540} s={1.2} rot={-4} glow={0.5} id="dt1"> — máy cao ~1044 px.
 *   s 1.15–1.25 cho INSERT đứng; nghiêng rot −6..6 cho sống; x lệch 860–1060 để chừa chỗ ngón cái vào từ cạnh.
 *   Phóng sâu hơn vào một vùng: s 1.6–2.4 và dời x, y (máy tràn khung là bình thường).
 *
 * 16 MÀN (props ngoài t, id)
 *   1  ManLive          xem=5, binhLuan?: {ten, nd, avatar?: 'hoa'|'thung'}[], wow?, avatarDau?, ten?
 *   2  ManLiveKol       dem 0..1 (0..0.8 đếm 0→300 đơn; 0.8..1 «300 đơn» chốt và nảy). Chị KOL tóc buộc cao, dây hồng.
 *   3  ManNganHang      nhay 0..1 (số «47.000đ» nhấp nháy đỏ nhẹ)
 *   4  ManChuyenKhoan   tien 0..1 (0.25–0.4 bấm nút, 0.45+ màn «Thành công» bật tick). Nút: NUT_XAC_NHAN
 *   5  ManNhomHo        kieu 'khoe' (ảnh: chai vuông «MẬT RỪNG – HÀNG QUÊ» xếp trên chiếu) | 'chot'
 *                       | 'lo' (ảnh: chai dán tem, tem bong nửa từ góc dưới trái, lộ một phần «XI-RÔ», dấu «!» đỏ)
 *   6  ManBanHang       lai 0..1 («+1.200.000đ» nhảy số; lai = 0 thì ẩn dòng lãi)
 *   7  ManBienLai       kieu 'tro' | 'mua'
 *   8  ManBinhLuan      kieu 'thung' | 'bongHoa' (+ AvatarBongHoa, AvatarThung dùng lại được)
 *   9  ManTinNhan       tGo=16 (khung bắt đầu hiện tin mới sau dấu đang gõ)
 *   10 ManHuyDon        nut 'huy' | 'giao', bam 0..1 (với 'giao': lún + sóng, rồi «Đã giao» + tick). NUT_HUY, NUT_GIAO
 *   11 ManTimKiem       go=0.7 (ký tự mỗi khung)
 *   12 ManThongKe       dem 0..1 («300 chai», «Lãi» 78.000.000đ, ghi phụ «chưa trừ ship»)
 *   13 ManChat          tAnh=2 (ảnh hũ mắm tôm nâu tím đục, nhãn «MẮM TÔM», hiện), tGo=22 (bắt đầu gõ «ok anh, gửi em 1 thùng»)
 *   14 ManThongBao      anh?: ReactNode (thumbnail vẽ trong hộp 100 × 100 cục bộ, bị cắt bo góc), tVao=0
 *   15 ManDanhBa ; ManCuocGoi kieu 'den' | 'dang', rung (biên độ px, 0..12), giay0=7. NUT_NGHE
 *   16 ManAnh           children = nội dung ảnh trong hộp ANH_HOP (340 × 460 cục bộ, gốc góc trên trái hộp),
 *                       zoom=1, cx=170, cy=230 (điểm trong hộp ảnh để đẩy máy vào; zoom quanh điểm đó)
 *
 * TOẠ ĐỘ NÚT (cục bộ màn): NUT_XAC_NHAN (195, 724) · NUT_HUY (195, 640) · NUT_GIAO (195, 744) · NUT_NGHE (292, 716)
 *   Ví dụ đặt ngón cái lên nút GIAO HÀNG: const p = diemMan(960, 540, 1.2, -4, NUT_GIAO.x, NUT_GIAO.y);
 *
 * VÍ DỤ
 *   <DienThoai x={960} y={540} s={1.2} rot={-4} glow={0.5} gio="20:15" id="dt7">
 *     <ManHuyDon t={t} id="hd7" nut="giao" bam={clamp((t - 10) / 24)} />
 *   </DienThoai>
 *   Phụ trợ: dienThoaiRung(t, amp) trả { x, y } để lắc cả máy khi có cuộc gọi đến.
 */

export const MAN = { w: 390, h: 844 };
const W = 390;
const H = 844;
const VIEN = 13;
const TF = FONT.title;
const MONO = FONT.ui;

export const NUT_XAC_NHAN = { x: 195, y: 724 };
export const NUT_HUY = { x: 195, y: 640 };
export const NUT_GIAO = { x: 195, y: 744 };
export const NUT_NGHE = { x: 292, y: 716 };
export const ANH_HOP = { x: 25, y: 192, w: 340, h: 460 };

/** Điểm cục bộ (px, py) trên màn → toạ độ thế giới, cho máy đặt ở (x, y), tỉ lệ s, nghiêng rot độ. */
export const diemMan = (x: number, y: number, s: number, rot: number, px: number, py: number) => {
  const a = (rot * Math.PI) / 180;
  const dx = (px - W / 2) * s;
  const dy = (py - H / 2) * s;
  return { x: x + dx * Math.cos(a) - dy * Math.sin(a), y: y + dx * Math.sin(a) + dy * Math.cos(a) };
};

/** Máy rung khi có cuộc gọi: độ lệch cho x, y của DienThoai (rung theo cụm, nghỉ giữa các cụm). */
export const dienThoaiRung = (t: number, amp = 6) => {
  const cum = t % 36 < 22 ? 1 : 0;
  return { x: Math.sin(t * 2.7) * amp * cum, y: Math.cos(t * 3.3) * amp * 0.35 * cum };
};

// ---------- tiện ích chữ ----------
// Bề rộng ký tự ASCII 32..126 của Be Vietnam Pro ExtraBold (phần nghìn em, đo từ file font). Chữ có dấu lấy theo chữ
// gốc (NFD); bản SemiBold hẹp hơn ~2%, nên ước lượng này hơi rộng: an toàn cho việc co bong bóng và cỡ chữ.
const ADV = '230,361,416,858,651,878,770,237,458,458,519,666,361,606,352,553,708,446,669,687,723,689,706,599,679,706,352,361,579,761,579,637,1023,780,721,781,758,649,647,793,740,301,499,728,650,900,754,829,690,828,726,677,698,742,758,1074,786,736,669,519,546,519,629,747,317,663,673,635,673,624,416,665,617,306,310,613,299,897,607,663,673,673,441,546,441,596,600,888,624,601,527,498,443,498,498'
  .split(',')
  .map(Number);
const ADV_RIENG: Record<string, number> = { 'đ': 692, 'Đ': 783, '…': 908, '–': 711, '·': 321 };
/** Bề rộng chữ (đơn vị màn) ở cỡ fs, cộng giãn chữ ls. */
const rongChu = (s: string, fs: number, ls = 0) => {
  let w = 0;
  let n = 0;
  for (const ch of s.normalize('NFC')) {
    n++;
    const rieng = ADV_RIENG[ch];
    if (rieng) {
      w += rieng;
      continue;
    }
    const code = ch.normalize('NFD').charCodeAt(0);
    w += code >= 32 && code <= 126 ? ADV[code - 32] : 650;
  }
  return (w / 1000) * fs + ls * n;
};
/** Cỡ chữ lớn nhất ≤ fsMax để chữ vừa bề rộng maxW. */
const fsVua = (s: string, maxW: number, fsMax: number, ls = 0) => Math.min(fsMax, (maxW - ls * s.length) / rongChu(s, 1));
/** Gõ dần n ký tự qua nhiều dòng; trả các dòng đã hiện và dòng đang có con trỏ. */
const goDan = (lines: string[], n: number) => {
  let left = Math.max(0, Math.floor(n));
  let tro = 0;
  const hien = lines.map((l, i) => {
    const v = l.slice(0, clamp(left, 0, l.length));
    if (left > 0) tro = i;
    left -= l.length + 1;
    return v;
  });
  const xong = Math.floor(n) >= lines.reduce((a, l) => a + l.length, 0) + lines.length - 1;
  return { hien, tro, xong };
};
const cham = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const dong = (n: number) => `${cham(n)}đ`;
const bam = (s: string) => Array.from(s).reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 100003, 7);

/** Danh sách cuộn kiểu chat/bình luận: c dòng đã hiện, s tiến độ trượt của dòng mới nhất (0..1). */
const cuon = (t: number, nhip: number, truoc: number, n: number, lap: boolean) => {
  const raw = Math.floor(Math.max(0, t) / nhip) + truoc;
  const c = lap ? raw : Math.min(raw, n);
  const tMoi = (c - truoc) * nhip;
  const s = c <= truoc ? 1 : easeOut(clamp((t - tMoi) / Math.min(5, nhip)));
  return { c, s };
};

const Chu: React.FC<{ x: number; y: number; s: number; c?: string; w?: number; a?: 'start' | 'middle' | 'end'; mono?: boolean; o?: number; ls?: number; children: React.ReactNode }> = ({
  x, y, s, c = '#FFFFFF', w = 700, a = 'start', mono = false, o = 1, ls = 0, children,
}) => (
  <text x={x} y={y} fontSize={s} fill={c} fontFamily={mono ? MONO : TF} fontWeight={mono ? 400 : w} textAnchor={a} opacity={o} letterSpacing={ls}>
    {children}
  </text>
);

/** Dòng chữ gõ dần với con trỏ «|» nháy (con trỏ là tspan nên luôn đứng sát chữ). */
const ChuGo: React.FC<{ x: number; y: number; s: number; lines: string[]; n: number; t: number; lh?: number; c?: string; tro?: string; w?: number }> = ({
  x, y, s, lines, n, t, lh = 1.3, c = '#FFFFFF', tro = '#7FB2FF', w = 600,
}) => {
  const g = goDan(lines, n);
  const on = !g.xong || Math.floor(t / 8) % 2 === 0;
  return (
    <g>
      {g.hien.map((v, i) => (
        <text key={i} x={x} y={y + i * s * lh} fontSize={s} fontFamily={TF} fontWeight={w} fill={c}>
          {v}
          {i === g.tro ? (
            <tspan fill={tro} fillOpacity={on ? 1 : 0} fontWeight={400} dx={2}>
              |
            </tspan>
          ) : null}
        </text>
      ))}
    </g>
  );
};

// ---------- biểu tượng nhỏ ----------
const IcBack: React.FC<{ x: number; y: number; c: string }> = ({ x, y, c }) => (
  <path d={`M ${x + 7} ${y - 13} L ${x - 6} ${y} L ${x + 7} ${y + 13}`} stroke={c} strokeWidth={4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
);
const IcLup: React.FC<{ x: number; y: number; r?: number; c: string }> = ({ x, y, r = 11, c }) => (
  <g stroke={c} strokeWidth={3.5} fill="none" strokeLinecap="round">
    <circle cx={x} cy={y} r={r} />
    <path d={`M ${x + r * 0.72} ${y + r * 0.72} L ${x + r * 1.45} ${y + r * 1.45}`} />
  </g>
);
const PHONE_D =
  'M -15 -18 C -12 -21 -8 -20 -6 -17 L -2 -11 C -0.5 -8.5 -1 -6 -3 -4.5 L -5.5 -2.5 C -3 2.5 1 6.5 5.5 8.5 L 7.5 6 C 9 4 11.5 3.5 14 5 L 19 8.5 C 21.5 10.5 21.5 14 19 16.5 L 16.5 19 C 13 22 7 21 0 16 C -8 10 -15 2 -19 -6 C -21.5 -11 -20 -15.5 -17.5 -18 Z';
const IcPhone: React.FC<{ x: number; y: number; s?: number; c: string; rot?: number }> = ({ x, y, s = 1, c, rot = 0 }) => (
  <path transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} d={PHONE_D} fill={c} />
);
const TIM_D = 'M 0 9 C -3 6 -12 1 -12 -5 C -12 -10 -8 -12 -5 -12 C -2.5 -12 -1 -10.5 0 -9 C 1 -10.5 2.5 -12 5 -12 C 8 -12 12 -10 12 -5 C 12 1 3 6 0 9 Z';
const Tim: React.FC<{ x: number; y: number; r: number; c: string; o?: number; rot?: number }> = ({ x, y, r, c, o = 1, rot = 0 }) => (
  <path transform={`translate(${x} ${y}) rotate(${rot}) scale(${r / 12})`} d={TIM_D} fill={c} opacity={o} />
);
const IcTick: React.FC<{ x: number; y: number; s: number; p: number; c?: string; w?: number }> = ({ x, y, s, p, c = '#FFFFFF', w = 10 }) => (
  <path
    transform={`translate(${x} ${y}) scale(${s})`}
    d="M -26 2 L -8 20 L 28 -18"
    stroke={c}
    strokeWidth={w / s}
    fill="none"
    strokeLinecap="round"
    strokeLinejoin="round"
    strokeDasharray={90}
    strokeDashoffset={90 * (1 - clamp(p))}
  />
);

const MAU_TIM = ['#FF3B6B', '#FF5C8A', '#FF8A3D', '#FFC24B', '#FF4FA0', '#E8417A'];
/** Tim bay lên liên tục (kiểu live): một tim mỗi `chu` khung, sống `tuoi` khung, có tim đang bay ngay từ t = 0. */
const TimBay: React.FC<{ t: number; x: number; y: number; seed: number; chu?: number; cao?: number; tuoi?: number; ngang?: number; r?: number }> = ({
  t, x, y, seed, chu = 9, cao = 380, tuoi = 54, ngang = 40, r = 17,
}) => {
  const out: React.ReactNode[] = [];
  for (let k = Math.floor((t - tuoi) / chu); k <= Math.floor(t / chu); k++) {
    const a = t - k * chu;
    if (a < 0 || a > tuoi) continue;
    const p = a / tuoi;
    const xx = x + (rnd(seed, k) - 0.5) * ngang + Math.sin(a / 6 + k) * 16 * p;
    const yy = y - (p * 0.75 + easeOut(p) * 0.25) * cao;
    const sc = backOut(clamp(a / 6)) * (0.8 + rnd(seed + 1, k) * 0.55);
    out.push(<Tim key={k} x={xx} y={yy} r={r * sc} c={MAU_TIM[Math.floor(rnd(seed + 2, k) * MAU_TIM.length)]} o={clamp((1 - p) / 0.35)} rot={(rnd(seed + 3, k) - 0.5) * 34} />);
  }
  return <g>{out}</g>;
};

// ---------- avatar ----------
/** Avatar của mẹ: bông hoa đỏ hồng nhụy vàng trên nền hồng nhạt. Không dùng id, tái dùng thoải mái. */
export const AvatarBongHoa: React.FC<{ x: number; y: number; r: number }> = ({ x, y, r }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill="#FCE4E8" />
    <path d={`M ${-r * 0.1} ${r * 0.25} Q ${-r * 0.05} ${r * 0.6} ${r * 0.05} ${r * 0.98}`} stroke="#4E9A5A" strokeWidth={r * 0.09} fill="none" strokeLinecap="round" />
    <ellipse cx={r * 0.26} cy={r * 0.66} rx={r * 0.2} ry={r * 0.09} transform={`rotate(-30 ${r * 0.26} ${r * 0.66})`} fill="#5BAE66" />
    <g transform={`translate(${-r * 0.06} ${-r * 0.1})`}>
      {[0, 72, 144, 216, 288].map((a) => (
        <ellipse key={a} cx={0} cy={-r * 0.3} rx={r * 0.22} ry={r * 0.3} transform={`rotate(${a + 10})`} fill="#E8506F" stroke="#C93A5A" strokeWidth={r * 0.03} />
      ))}
      {[36, 108, 180, 252, 324].map((a) => (
        <ellipse key={a} cx={0} cy={-r * 0.2} rx={r * 0.12} ry={r * 0.18} transform={`rotate(${a + 10})`} fill="#F47A93" />
      ))}
      <circle r={r * 0.17} fill="#FFC93C" stroke="#E8A21C" strokeWidth={r * 0.03} />
      <circle cx={-r * 0.05} cy={-r * 0.05} r={r * 0.05} fill="#FFF1B8" />
    </g>
    <circle r={r} fill="none" stroke="#FFFFFF" strokeOpacity={0.85} strokeWidth={Math.max(1.5, r * 0.07)} />
  </g>
);

/** Avatar «anh_bán_sỉ»: thùng carton nâu dán băng keo trên nền be. Không dùng id. */
export const AvatarThung: React.FC<{ x: number; y: number; r: number }> = ({ x, y, r }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill="#E9DCC6" />
    <ellipse cx={0} cy={r * 0.62} rx={r * 0.62} ry={r * 0.1} fill="#000" opacity={0.18} />
    {/* thân thùng nhìn 3/4: mặt trước, mặt bên, nắp trên, băng keo */}
    <path d={`M ${-r * 0.56} ${-r * 0.12} L ${r * 0.24} ${-r * 0.12} L ${r * 0.24} ${r * 0.58} L ${-r * 0.56} ${r * 0.58} Z`} fill="#B97C45" />
    <path d={`M ${r * 0.24} ${-r * 0.12} L ${r * 0.58} ${-r * 0.32} L ${r * 0.58} ${r * 0.36} L ${r * 0.24} ${r * 0.58} Z`} fill="#94602F" />
    <path d={`M ${-r * 0.56} ${-r * 0.12} L ${-r * 0.22} ${-r * 0.32} L ${r * 0.58} ${-r * 0.32} L ${r * 0.24} ${-r * 0.12} Z`} fill="#D49A5E" />
    <path d={`M ${-r * 0.17} ${-r * 0.12} L ${r * 0.17} ${-r * 0.32} L ${r * 0.31} ${-r * 0.32} L ${-r * 0.03} ${-r * 0.12} Z`} fill="#E8C690" />
    <rect x={-r * 0.17} y={-r * 0.12} width={r * 0.14} height={r * 0.3} fill="#E8C690" />
    <path d={`M ${-r * 0.46} ${r * 0.3} L ${-r * 0.24} ${r * 0.3} M ${-r * 0.46} ${r * 0.4} L ${-r * 0.3} ${r * 0.4}`} stroke="#7A4E25" strokeWidth={r * 0.05} strokeLinecap="round" />
    <path d={`M ${-r * 0.56} ${-r * 0.12} L ${r * 0.24} ${-r * 0.12} L ${r * 0.24} ${r * 0.58}`} stroke="#6E4520" strokeWidth={r * 0.04} fill="none" strokeLinejoin="round" opacity={0.6} />
    <circle r={r} fill="none" stroke="#FFFFFF" strokeOpacity={0.85} strokeWidth={Math.max(1.5, r * 0.07)} />
  </g>
);

const MAU_AV = ['#4F8FD9', '#E07A5F', '#5BAE8A', '#9B6ED1', '#D9A23B', '#3FA7B5', '#C85C8E', '#7A8B99'];
/** Avatar chữ cái đầu cho người thân, khách (màu theo tên, cố định). */
const AvChu: React.FC<{ x: number; y: number; r: number; ten: string }> = ({ x, y, r, ten }) => {
  const parts = ten.normalize('NFC').split(/[ ._]/).filter(Boolean);
  const ch = (parts[parts.length - 1] ?? ten)[0]?.toUpperCase() ?? '?';
  return (
    <g>
      <circle cx={x} cy={y} r={r} fill={MAU_AV[bam(ten) % MAU_AV.length]} />
      <text x={x} y={y + r * 0.36} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={r * 1.02} fill="#FFFFFF">
        {ch}
      </text>
    </g>
  );
};
type AvKieu = 'hoa' | 'thung';
const Av: React.FC<{ x: number; y: number; r: number; ten: string; kieu?: AvKieu }> = ({ x, y, r, ten, kieu }) =>
  kieu === 'hoa' ? <AvatarBongHoa x={x} y={y} r={r} /> : kieu === 'thung' ? <AvatarThung x={x} y={y} r={r} /> : <AvChu x={x} y={y} r={r} ten={ten} />;

// ---------- vỏ máy ----------
/** Giờ của máy: DienThoai({gio}) đặt, mọi thanh trạng thái, màn khoá và giờ tin nhắn bên trong đọc theo. */
const GIO_MAC_DINH = '21:47';
const GioCtx = React.createContext(GIO_MAC_DINH);
/** Thanh trạng thái (giờ, sóng, wifi, pin) và vạch home. sang = màn nền sáng (mực tối). */
export const DienThoaiTrangThai: React.FC<{ sang?: boolean; gio?: string; home?: boolean }> = ({ sang = false, gio: gioRieng, home = true }) => {
  const gioMay = React.useContext(GioCtx);
  const gio = gioRieng ?? gioMay;
  const c = sang ? '#14161C' : '#F5F7FA';
  return (
    <g>
      <text x={34} y={37} fontFamily={TF} fontWeight={700} fontSize={21} fill={c}>
        {gio}
      </text>
      {[0, 1, 2, 3].map((i) => (
        <rect key={i} x={276 + i * 6} y={34 - (5 + i * 3)} width={4} height={5 + i * 3} rx={1} fill={c} />
      ))}
      <g stroke={c} strokeWidth={2.6} fill="none" strokeLinecap="round">
        <path d="M 304 25 Q 314 16 324 25" />
        <path d="M 308 29.5 Q 314 24.5 320 29.5" />
      </g>
      <circle cx={314} cy={33.5} r={2.2} fill={c} />
      <rect x={333} y={22} width={30} height={15} rx={4} stroke={c} strokeWidth={1.8} fill="none" opacity={0.85} />
      <rect x={335.5} y={24.5} width={21} height={10} rx={2} fill={c} />
      <rect x={364.5} y={27} width={2.5} height={5} rx={1} fill={c} opacity={0.85} />
      {home ? <rect x={130} y={826} width={130} height={5} rx={2.5} fill={c} opacity={0.75} /> : null}
    </g>
  );
};

/**
 * Chiếc điện thoại: vỏ graphite bo góc có viền sáng, nút cạnh, lỗ camera, bóng đổ, phản chiếu kính rất mờ; nội dung
 * màn (children, toạ độ 390 × 844) bị cắt theo góc bo. Tuỳ chọn quầng sáng lạnh hắt ra ngoài.
 */
export const DienThoai: React.FC<{ x: number; y: number; s: number; rot?: number; glow?: number | boolean; dark?: number; gio?: string; id: string; children?: React.ReactNode }> = ({
  x, y, s, rot = 0, glow = 0, dark = 0, gio = GIO_MAC_DINH, id, children,
}) => {
  const g = glow === true ? 0.55 : glow === false ? 0 : glow;
  const tf = `translate(${x} ${y}) rotate(${rot}) scale(${s}) translate(${-W / 2} ${-H / 2})`;
  const B = VIEN;
  return (
    <g>
      <defs>
        <clipPath id={`${id}-man`}>
          <rect width={W} height={H} rx={46} />
        </clipPath>
        <linearGradient id={`${id}-vo`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#3B3E4D" />
          <stop offset="45%" stopColor="#1B1C25" />
          <stop offset="100%" stopColor="#0D0E14" />
        </linearGradient>
        <linearGradient id={`${id}-vien`} x1="1" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#FFD9A8" stopOpacity={0.95} />
          <stop offset="30%" stopColor="#9AA0B8" stopOpacity={0.45} />
          <stop offset="65%" stopColor="#5A5E70" stopOpacity={0.15} />
          <stop offset="100%" stopColor="#9FC0FF" stopOpacity={0.35} />
        </linearGradient>
        <linearGradient id={`${id}-kinh`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FFFFFF" stopOpacity={0.11} />
          <stop offset="40%" stopColor="#FFFFFF" stopOpacity={0.035} />
          <stop offset="41%" stopColor="#FFFFFF" stopOpacity={0} />
          <stop offset="100%" stopColor="#FFFFFF" stopOpacity={0} />
        </linearGradient>
        <filter id={`${id}-bong`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation={18} />
        </filter>
      </defs>
      {g > 0 ? <Glow x={x} y={y} r={H * 0.95 * s} kind="cool" o={g} /> : null}
      <g transform={`translate(${16 * s} ${26 * s})`} opacity={0.6}>
        <g transform={tf}>
          <rect x={-B - 6} y={-B - 6} width={W + 2 * B + 12} height={H + 2 * B + 12} rx={66} fill="#000" filter={`url(#${id}-bong)`} />
        </g>
      </g>
      <g transform={tf}>
        {/* nút cạnh: âm lượng bên trái, nguồn bên phải */}
        <rect x={-B - 4} y={168} width={6} height={62} rx={3} fill="#2A2C38" />
        <rect x={-B - 4} y={246} width={6} height={62} rx={3} fill="#2A2C38" />
        <rect x={W + B - 2} y={214} width={6} height={96} rx={3} fill="#3A3D4C" />
        <rect x={W + B + 2} y={220} width={1.6} height={84} rx={0.8} fill="#FFD9A8" opacity={0.5} />
        <rect x={-B} y={-B} width={W + 2 * B} height={H + 2 * B} rx={59} fill={`url(#${id}-vo)`} />
        <rect x={-B + 1} y={-B + 1} width={W + 2 * B - 2} height={H + 2 * B - 2} rx={58} fill="none" stroke={`url(#${id}-vien)`} strokeWidth={2.6} />
        <rect x={-5} y={-5} width={W + 10} height={H + 10} rx={51} fill="#050508" />
        <g clipPath={`url(#${id}-man)`}>
          <rect width={W} height={H} fill="#000" />
          <GioCtx.Provider value={gio}>{children}</GioCtx.Provider>
          {dark > 0 ? <rect width={W} height={H} fill="#000" opacity={clamp(dark)} /> : null}
          {/* phản chiếu kính: một mảng chéo rất mờ và một vệt mảnh */}
          <polygon points={`0,0 ${W * 0.95},0 0,${H * 0.62}`} fill={`url(#${id}-kinh)`} />
          <path d={`M ${W * 0.78} 0 L ${W} 0 L ${W} ${H * 0.09} Z`} fill="#FFFFFF" opacity={0.035} />
        </g>
        <rect width={W} height={H} rx={46} fill="none" stroke="#000" strokeOpacity={0.55} strokeWidth={3} />
        {/* lỗ camera */}
        <circle cx={W / 2} cy={22} r={10.5} fill="#030305" />
        <circle cx={W / 2} cy={22} r={4.6} fill="#141A30" />
        <circle cx={W / 2 + 2} cy={20} r={1.6} fill="#8FA8FF" opacity={0.7} />
      </g>
    </g>
  );
};

// ---------- khối giao diện dùng chung ----------
type BL = { ten: string; nd: string; avatar?: AvKieu };

/** Một dòng bình luận live: viên mờ, avatar, tên đậm màu, nội dung trắng. y là tâm dòng. */
const DongBL: React.FC<{ x: number; y: number; b: BL; fs: number; mauTen?: string }> = ({ x, y, b, fs, mauTen = '#FFD27A' }) => {
  const r = fs * 0.82;
  const tx = x + r * 2 + 12;
  const w = rongChu(b.ten, fs * 0.92) + 10 + rongChu(b.nd, fs);
  return (
    <g>
      <rect x={x - 6} y={y - fs * 0.95} width={tx - x + w + 22} height={fs * 1.9} rx={fs * 0.95} fill="#000" opacity={0.36} />
      <Av x={x + r} y={y} r={r} ten={b.ten} kieu={b.avatar} />
      <text x={tx} y={y + fs * 0.36} fontFamily={TF} fontSize={fs}>
        <tspan fontWeight={700} fill={mauTen} fontSize={fs * 0.92}>
          {b.ten}
        </tspan>
        <tspan fontWeight={600} fill="#FFFFFF" dx={10}>
          {b.nd}
        </tspan>
      </text>
    </g>
  );
};

/** Cột bình luận cuộn lên: dòng mới vào ở đáy (y), dòng cũ đẩy lên và mờ dần ở đỉnh. */
const CotBL: React.FC<{ t: number; ds: BL[]; x: number; y: number; nhip: number; hang?: number; hien?: number; lap?: boolean; fs?: number; truoc?: number; mauTen?: string }> = ({
  t, ds, x, y, nhip, hang = 60, hien = 5, lap = false, fs = 24, truoc = 1, mauTen,
}) => {
  const L = ds.length;
  if (!L) return null;
  const { c, s } = cuon(t, nhip, truoc, L, lap);
  const out: React.ReactNode[] = [];
  for (let j = 0; j <= hien && j < c; j++) {
    const k = c - 1 - j;
    const pos = j - (1 - s);
    const o = clamp(hien - pos) * (j === 0 ? clamp(s * 2) : 1);
    if (o <= 0) continue;
    out.push(
      <g key={k} opacity={o}>
        <DongBL x={x} y={y - j * hang + (1 - s) * hang} b={ds[((k % L) + L) % L]} fs={fs} mauTen={mauTen} />
      </g>,
    );
  }
  return <g>{out}</g>;
};

/** Thanh live trên cùng: chủ phòng, LIVE đỏ, số người xem. */
const ThanhLive: React.FC<{ ten: string; xem: number; av: React.ReactNode }> = ({ ten, xem, av }) => {
  const xemChu = `${cham(xem)} đang xem`;
  const fx = fsVua(xemChu, 188, 26);
  const wx = rongChu(xemChu, fx) + 62;
  return (
    <g>
      <rect x={14} y={56} width={Math.min(300, Math.max(rongChu(ten, 21), 180) + 84)} height={56} rx={28} fill="#000" opacity={0.38} />
      {av}
      <Chu x={74} y={81} s={21}>
        {ten}
      </Chu>
      <Chu x={74} y={102} s={14} w={600} o={0.75}>
        đang phát trực tiếp
      </Chu>
      <g stroke="#FFFFFF" strokeWidth={3.5} strokeLinecap="round" opacity={0.85}>
        <path d="M 350 72 L 368 90 M 368 72 L 350 90" />
      </g>
      <rect x={14} y={124} width={106} height={46} rx={10} fill="#FF2D55" />
      <circle cx={34} cy={147} r={6} fill="#FFFFFF" />
      <Chu x={46} y={157} s={27} w={800} ls={1}>
        LIVE
      </Chu>
      <rect x={128} y={124} width={wx} height={46} rx={23} fill="#000" opacity={0.42} />
      <g transform="translate(154 147)">
        <path d="M -14 0 Q 0 -13 14 0 Q 0 13 -14 0 Z" fill="none" stroke="#FFFFFF" strokeWidth={3} />
        <circle r={5} fill="#FFFFFF" />
      </g>
      <Chu x={176} y={156} s={fx}>
        {xemChu}
      </Chu>
    </g>
  );
};

/** Thanh dưới của live: ô bình luận, túi hàng, tim. */
const DayLive: React.FC = () => (
  <g>
    <rect x={14} y={774} width={236} height={46} rx={23} fill="#000" opacity={0.45} stroke="#FFFFFF" strokeOpacity={0.25} />
    <Chu x={34} y={804} s={19} w={600} o={0.7}>
      Bình luận…
    </Chu>
    <rect x={262} y={774} width={46} height={46} rx={14} fill="#FF8A3D" />
    <path d="M 273 789 L 297 789 L 294 812 L 276 812 Z M 279 789 Q 279 779 285 779 Q 291 779 291 789" fill="none" stroke="#FFFFFF" strokeWidth={3} strokeLinejoin="round" />
    <circle cx={346} cy={797} r={23} fill="#000" opacity={0.45} />
    <Tim x={346} y={798} r={14} c="#FF3B6B" />
  </g>
);

/** Chai mật ong: thân thuỷ tinh, mật vàng hổ phách, nắp, nhãn (`nhan` vẽ quanh tâm nhãn). Gốc ở đáy giữa. */
const ChaiMat: React.FC<{ x: number; y: number; w: number; h: number; id: string; nhan?: React.ReactNode; nhanW?: number; nhanH?: number }> = ({ x, y, w, h, id, nhan, nhanW, nhanH }) => {
  const nw = nhanW ?? w * 0.92;
  const nh = nhanH ?? h * 0.36;
  const vai = h * 0.2;
  const co = w * 0.34;
  return (
    <g transform={`translate(${x} ${y})`}>
      <defs>
        <linearGradient id={`${id}-mat`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#B8650C" />
          <stop offset="35%" stopColor="#F6B53A" />
          <stop offset="60%" stopColor="#E9A024" />
          <stop offset="100%" stopColor="#9A520A" />
        </linearGradient>
      </defs>
      <ellipse cx={0} cy={h * 0.02} rx={w * 0.62} ry={w * 0.09} fill="#000" opacity={0.3} />
      <path
        d={`M ${-w / 2} 0 L ${-w / 2} ${-h + vai + 6} Q ${-w / 2} ${-h + vai * 0.4} ${-co / 2} ${-h + vai * 0.25} L ${co / 2} ${-h + vai * 0.25} Q ${w / 2} ${-h + vai * 0.4} ${w / 2} ${-h + vai + 6} L ${w / 2} 0 Q 0 ${w * 0.06} ${-w / 2} 0 Z`}
        fill={`url(#${id}-mat)`}
        stroke="#7A3E06"
        strokeWidth={2}
      />
      <rect x={-co / 2 - 3} y={-h - 2} width={co + 6} height={vai * 0.36} rx={4} fill="#7A2E12" />
      <rect x={-co / 2 - 3} y={-h - 2} width={co + 6} height={vai * 0.1} rx={3} fill="#A8482A" />
      <rect x={-w / 2 + 6} y={-h + vai + 6} width={w * 0.1} height={h - vai - 18} rx={w * 0.05} fill="#FFF3C8" opacity={0.45} />
      <g transform={`translate(0 ${-h * 0.42})`}>
        <rect x={-nw / 2} y={-nh / 2} width={nw} height={nh} rx={6} fill="#FBF3E2" stroke="#C9B48E" strokeWidth={1.5} />
        {nhan}
      </g>
    </g>
  );
};

/** Hũ mắm tôm: hũ thuỷ tinh, mắm nâu tím đục, nắp tối, nhãn «MẮM TÔM». Gốc ở đáy giữa. */
const HuMamTom: React.FC<{ x: number; y: number; s: number; id: string }> = ({ x, y, s, id }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <defs>
      <linearGradient id={`${id}-mam`} x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stopColor="#7E5A62" />
        <stop offset="45%" stopColor="#634350" />
        <stop offset="100%" stopColor="#3F2A33" />
      </linearGradient>
      <linearGradient id={`${id}-kinhhu`} x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stopColor="#FFFFFF" stopOpacity={0.28} />
        <stop offset="25%" stopColor="#FFFFFF" stopOpacity={0.05} />
        <stop offset="80%" stopColor="#FFFFFF" stopOpacity={0.02} />
        <stop offset="100%" stopColor="#FFFFFF" stopOpacity={0.22} />
      </linearGradient>
    </defs>
    <ellipse cx={0} cy={2} rx={78} ry={11} fill="#000" opacity={0.35} />
    <path d="M -64 -6 L -64 -118 Q -64 -132 -50 -134 L 50 -134 Q 64 -132 64 -118 L 64 -6 Q 64 4 50 4 L -50 4 Q -64 4 -64 -6 Z" fill="#CFDCE2" opacity={0.35} stroke="#E8F0F4" strokeOpacity={0.6} strokeWidth={2} />
    <path d="M -58 -8 L -58 -112 Q 0 -120 58 -112 L 58 -8 Q 58 -2 50 -2 L -50 -2 Q -58 -2 -58 -8 Z" fill={`url(#${id}-mam)`} />
    {/* mắm sệt đục: vệt sẫm và đốm nhạt, không trong */}
    <path d="M -50 -100 Q -20 -92 6 -104 Q 30 -114 52 -98 M -46 -60 Q -10 -50 20 -64 M -40 -30 Q 0 -22 44 -36" stroke="#8C6872" strokeWidth={4} fill="none" opacity={0.6} />
    {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((i) => (
      <ellipse key={i} cx={-48 + rnd(171, i) * 96} cy={-104 + rnd(172, i) * 92} rx={3 + rnd(173, i) * 5} ry={2 + rnd(174, i) * 2} fill={i % 2 ? '#94707A' : '#3A2630'} opacity={0.5} />
    ))}
    <path d="M -58 -112 Q 0 -120 58 -112" stroke="#9A7680" strokeWidth={2.5} fill="none" opacity={0.7} />
    <rect x={-50} y={-86} width={100} height={58} rx={6} fill="#F4ECDC" />
    <rect x={-50} y={-86} width={100} height={58} rx={6} fill="none" stroke="#C8B89A" strokeWidth={1.5} />
    <rect x={-45} y={-81} width={90} height={48} rx={4} fill="none" stroke="#9A3B2E" strokeWidth={1.4} />
    <text x={0} y={-49} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={24} fill="#8A2E22" textLength={80} lengthAdjust="spacingAndGlyphs">
      MẮM TÔM
    </text>
    <path d="M -64 -6 L -64 -118 Q -64 -132 -50 -134 L 50 -134 Q 64 -132 64 -118 L 64 -6 Q 64 4 50 4 L -50 4 Q -64 4 -64 -6 Z" fill={`url(#${id}-kinhhu)`} />
    <rect x={-54} y={-122} width={8} height={104} rx={4} fill="#FFFFFF" opacity={0.35} />
    <rect x={-58} y={-160} width={116} height={30} rx={7} fill="#2B1E22" />
    {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => (
      <rect key={i} x={-52 + i * 11} y={-156} width={3} height={22} fill="#433036" />
    ))}
    <rect x={-58} y={-160} width={116} height={6} rx={3} fill="#4C3A40" />
  </g>
);

/** Đầu trang kiểu chat (nền trắng): quay lại, avatar, tên, dòng phụ. */
const DauChat: React.FC<{ ten: string; phu: string; av: React.ReactNode; phuXanh?: boolean }> = ({ ten, phu, av, phuXanh = false }) => (
  <g>
    <rect width={W} height={134} fill="#FFFFFF" />
    <rect y={133} width={W} height={1.5} fill="#E3E6EC" />
    <DienThoaiTrangThai sang home={false} />
    <IcBack x={28} y={96} c="#2C3140" />
    {av}
    <Chu x={112} y={96} s={29} w={800} c="#16181F">
      {ten}
    </Chu>
    {phuXanh ? <circle cx={118} cy={114} r={5} fill="#22C55E" /> : null}
    <Chu x={phuXanh ? 128 : 112} y={120} s={17} w={600} c="#7A8090">
      {phu}
    </Chu>
    <IcPhone x={344} y={92} s={0.85} c="#2F8F83" />
  </g>
);

/** Ô nhập tin ở đáy màn sáng. */
const NhapTin: React.FC<{ goi?: string }> = ({ goi = 'Nhắn tin' }) => (
  <g>
    <rect y={760} width={W} height={84} fill="#FFFFFF" />
    <rect y={760} width={W} height={1.5} fill="#E3E6EC" />
    <rect x={16} y={772} width={300} height={44} rx={22} fill="#F0F2F5" />
    <Chu x={36} y={801} s={19} w={600} c="#9AA0AE">
      {goi}
    </Chu>
    <circle cx={348} cy={794} r={22} fill="#2F8F83" />
    <path d="M 339 794 L 358 785 L 352 804 L 348 796 Z" fill="#FFFFFF" />
  </g>
);

/** Bong bóng chat: x là mép trái (hoặc mép phải nếu phai), y là mép trên. */
const Bong: React.FC<{ x: number; y: number; lines: string[]; fs: number; phai?: boolean; nen?: string; chu?: string; o?: number; minW?: number }> = ({
  x, y, lines, fs, phai = false, nen = '#FFFFFF', chu = '#1B1D24', o = 1, minW = 0,
}) => {
  const lh = fs * 1.3;
  const px = fs * 0.62;
  const py = fs * 0.5;
  const w = Math.max(minW, Math.max(...lines.map((l) => rongChu(l, fs))) + px * 2);
  const h = py * 2 + fs * 1.05 + (lines.length - 1) * lh;
  const x0 = phai ? x - w : x;
  return (
    <g opacity={o}>
      <rect x={x0} y={y + 2} width={w} height={h} rx={Math.min(24, fs * 0.85)} fill="#000" opacity={0.06} />
      <rect x={x0} y={y} width={w} height={h} rx={Math.min(24, fs * 0.85)} fill={nen} />
      {lines.map((l, i) => (
        <text key={i} x={x0 + px} y={y + py + fs * 0.86 + i * lh} fontFamily={TF} fontWeight={600} fontSize={fs} fill={chu}>
          {l}
        </text>
      ))}
    </g>
  );
};
const caoBong = (n: number, fs: number) => fs * 0.5 * 2 + fs * 1.05 + (n - 1) * fs * 1.3;

// =====================================================================================================
// 1. ManLive — live của «bạn»
// =====================================================================================================
const BL_LIVE: BL[] = [
  { ten: 'Mẹ', nd: 'mẹ vào xem đây con' },
  { ten: 'tuan.92', nd: 'giá sao shop' },
  { ten: 'lan_anh', nd: 'mật rừng thật hả' },
  { ten: 'khoa.vu', nd: 'xem thử' },
  { ten: 'hai.dang', nd: 'ship tỉnh không' },
];
const BL_WOW: BL[] = [
  { ten: 'lan_anh', nd: 'WOW' },
  { ten: 'tuan.92', nd: 'wow!!' },
  { ten: 'minh.thu', nd: 'WOWWW' },
  { ten: 'hai.dang', nd: 'đẹp quá' },
  { ten: 'bao.ngoc', nd: 'WOW' },
  { ten: 'khoa.vu', nd: 'nhìn mê ghê' },
  { ten: 'thao.my', nd: 'WOW!!!' },
  { ten: 'quang.le', nd: 'giọt mật kìa' },
];

export const ManLive: React.FC<{ t: number; id: string; xem?: number; binhLuan?: BL[]; wow?: boolean; avatarDau?: boolean; ten?: string }> = ({
  t, id, xem = 5, binhLuan, wow = false, avatarDau = false, ten = 'Mật ong rừng',
}) => {
  const ds0 = binhLuan ?? (wow ? BL_WOW : BL_LIVE);
  const ds = avatarDau ? ds0.map((b, i) => (i === 0 ? { ...b, avatar: 'hoa' as AvKieu } : b)) : ds0;
  const pose: Pose = {
    ...basePose, x: 195, y: 520, scale: 1.5, yaw: 0.1, expr: 'happy',
    armL: { a: 26, b: -96 }, armR: { a: 26, b: -96 }, headTilt: Math.sin(t / 14) * 3,
  };
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-nen`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#2C2236" />
          <stop offset="100%" stopColor="#120E18" />
        </linearGradient>
        <linearGradient id={`${id}-day`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#000" stopOpacity={0} />
          <stop offset="100%" stopColor="#000" stopOpacity={0.75} />
        </linearGradient>
        <filter id={`${id}-mo`} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation={5} />
        </filter>
        <filter id={`${id}-mo2`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={22} />
        </filter>
      </defs>
      {/* nền video: phòng tối, đèn ấm, «bạn» mờ cầm hũ mật */}
      <rect width={W} height={H} fill={`url(#${id}-nen)`} />
      <g filter={`url(#${id}-mo2)`}>
        <circle cx={300} cy={190} r={90} fill="#FFB45E" opacity={0.45} />
        <circle cx={70} cy={330} r={60} fill="#7A5AA0" opacity={0.4} />
        <rect x={-40} y={610} width={480} height={300} fill="#4A3329" />
      </g>
      <g filter={`url(#${id}-mo)`} opacity={0.82}>
        <Hero look={LOOKS.ban} pose={pose} shadow={0} rimId="rimR" />
        <ChaiMat x={195} y={508} w={74} h={104} id={`${id}-c`} />
      </g>
      <rect y={400} width={W} height={H - 400} fill={`url(#${id}-day)`} />
      {wow ? <Glow x={195} y={420} r={300} kind="warm" o={0.35 + 0.15 * Math.sin(t / 3)} /> : null}
      <ThanhLive ten={ten} xem={xem} av={<circle cx={44} cy={84} r={22} fill="#2F8F83" stroke="#FFFFFF" strokeWidth={2} />} />
      <g transform="translate(44 84)">
        <path d="M -7 -9 L 7 -9 L 9 -4 L 9 11 Q 0 14 -9 11 L -9 -4 Z" fill="#F6B53A" />
        <rect x={-6} y={-14} width={12} height={5} rx={1.5} fill="#7A2E12" />
      </g>
      <CotBL t={t} ds={ds} x={16} y={724} nhip={wow ? 4 : 20} hang={58} hien={wow ? 6 : 5} lap={wow} truoc={wow ? 5 : 2} fs={23} />
      <TimBay t={t} x={346} y={760} seed={11} chu={wow ? 2 : 10} ngang={wow ? 70 : 30} cao={wow ? 520 : 380} r={wow ? 20 : 16} />
      {wow ? <TimBay t={t + 1} x={300} y={760} seed={23} chu={3} ngang={90} cao={460} r={18} /> : null}
      <DayLive />
      <DienThoaiTrangThai />
    </g>
  );
};

// =====================================================================================================
// 2. ManLiveKol — live của chị KOL
// =====================================================================================================
const BL_KOL: BL[] = [
  { ten: 'thu.ha', nd: 'chốt 2' },
  { ten: 'ngoc.anh', nd: 'chốt 1 chị ơi' },
  { ten: 'van.long', nd: 'lấy 3' },
  { ten: 'my.tran', nd: 'chốt' },
  { ten: 'hoa.le', nd: 'còn không chị' },
  { ten: 'bich.ngoc', nd: '2 chai nhé' },
  { ten: 'tuan.anh', nd: 'chốt 5' },
  { ten: 'kim.oanh', nd: 'em chốt 1' },
  { ten: 'minh.khoa', nd: 'chốt chốt' },
  { ten: 'quoc.bao', nd: 'lấy 2 chị' },
];

/**
 * Tóc buộc cao của chị KOL (khác búi thấp của mẹ): đuôi ngựa dày mọc từ đỉnh đầu, vồng lên rồi rủ xuống bên trái đầu,
 * buộc dây hồng. lop 'sau' vẽ đuôi tóc (trước Hero, nên không che mặt), 'truoc' vẽ chân tóc và dây buộc trên đỉnh đầu.
 * Cùng chuỗi biến đổi với đầu trong rig: translate · scale · spin · tilt · headTilt.
 */
const ToiCaoKol: React.FC<{ pose: Pose; t: number; lop: 'sau' | 'truoc' }> = ({ pose, t, lop }) => {
  const L = LOOKS.chiKol;
  const hy = HEAD.y;
  const cx = -pose.yaw * 14;
  const sw = Math.sin(t / 7) * 6 + pose.sway * 0.4;
  const tf = `translate(${pose.x} ${pose.y}) scale(${pose.scale}) rotate(${pose.spin} 0 -90) rotate(${pose.tilt}) rotate(${pose.headTilt} 0 ${hy + 40})`;
  if (lop === 'sau') {
    const d = `M ${cx - 14} ${hy - 66} C ${cx - 22} ${hy - 112} ${cx - 76} ${hy - 118} ${cx - 98 + sw * 0.5} ${hy - 78} C ${cx - 116 + sw} ${hy - 40} ${cx - 104 + sw} ${hy + 4} ${cx - 92 + sw} ${hy + 30} C ${cx - 86 + sw} ${hy + 4} ${cx - 82 + sw * 0.6} ${hy - 40} ${cx - 70 + sw * 0.4} ${hy - 72} C ${cx - 58} ${hy - 96} ${cx - 30} ${hy - 92} ${cx + 10} ${hy - 68} Z`;
    return (
      <g transform={tf} filter="url(#rimR)">
        <path d={d} fill={L.hair} stroke={L.line} strokeWidth={4} strokeLinejoin="round" />
        <path d={`M ${cx - 60} ${hy - 98} C ${cx - 86} ${hy - 90} ${cx - 98 + sw} ${hy - 50} ${cx - 96 + sw} ${hy - 4}`} stroke="#5A4036" strokeWidth={3} fill="none" opacity={0.7} strokeLinecap="round" />
      </g>
    );
  }
  return (
    <g transform={tf}>
      <ellipse cx={cx - 4} cy={hy - 70} rx={26} ry={13} fill={L.hair} stroke={L.line} strokeWidth={4} />
      <ellipse cx={cx - 8} cy={hy - 76} rx={17} ry={8} transform={`rotate(-14 ${cx - 8} ${hy - 76})`} fill={L.accent} stroke={L.line} strokeWidth={3} />
      <path d={`M ${cx - 20} ${hy - 78} Q ${cx - 8} ${hy - 84} ${cx + 4} ${hy - 80}`} stroke="#FFD2DA" strokeWidth={2.5} fill="none" strokeLinecap="round" />
    </g>
  );
};

export const ManLiveKol: React.FC<{ t: number; id: string; dem?: number }> = ({ t, id, dem = 0 }) => {
  const k = Math.floor(t / 3);
  const expr: Expr = rnd(7, k) > 0.42 ? 'happy' : 'neutral';
  const pose: Pose = {
    ...basePose, x: 195, y: 592, scale: 1.55, yaw: 0.15, expr, blink: (t + 30) % 64 < 3 ? 1 : 0, look: 0.1,
    armR: { a: 146 + Math.sin(t / 6) * 4, b: 14 }, armL: { a: 16, b: -24 }, headTilt: Math.sin(t / 9) * 3, sway: Math.sin(t / 5) * 9,
  };
  const tay = toWorld(pose, joints(pose).armR.end);
  const so = Math.round(300 * easeOut(clamp(dem / 0.8)));
  const p = clamp((dem - 0.8) / 0.2);
  const chot = so >= 300;
  const nay = chot ? 1 + 0.3 * Math.sin(p * Math.PI) * (1 - p * 0.6) : 1;
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-nen`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#F4D3C8" />
          <stop offset="60%" stopColor="#E3ADA4" />
          <stop offset="100%" stopColor="#B97E7C" />
        </linearGradient>
        <linearGradient id={`${id}-day`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#000" stopOpacity={0} />
          <stop offset="100%" stopColor="#000" stopOpacity={0.72} />
        </linearGradient>
        <linearGradient id={`${id}-don`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor={chot ? '#FFD34D' : '#FF8A3D'} />
          <stop offset="100%" stopColor={chot ? '#FF9A1F' : '#FF3D6B'} />
        </linearGradient>
        <filter id={`${id}-mo`} x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation={9} />
        </filter>
      </defs>
      {/* phòng live sáng: tường hồng phấn, đèn vòng, kệ hàng mờ phía sau */}
      <rect width={W} height={H} fill={`url(#${id}-nen)`} />
      <g filter={`url(#${id}-mo)`}>
        <circle cx={195} cy={300} r={150} fill="none" stroke="#FFF8EE" strokeWidth={20} opacity={0.75} />
        {[0, 1, 2].map((r) => (
          <g key={r}>
            <rect x={-10} y={250 + r * 120} width={90} height={10} fill="#C99088" />
            <rect x={312} y={250 + r * 120} width={90} height={10} fill="#C99088" />
            {[0, 1, 2].map((i) => (
              <rect key={`a${i}`} x={6 + i * 24} y={214 + r * 120} width={16} height={36} rx={4} fill="#F2A93B" opacity={0.85} />
            ))}
            {[0, 1, 2].map((i) => (
              <rect key={`b${i}`} x={322 + i * 24} y={214 + r * 120} width={16} height={36} rx={4} fill="#F2A93B" opacity={0.85} />
            ))}
          </g>
        ))}
      </g>
      <ChaiMat x={tay.x + 6} y={tay.y + 12} w={44} h={78} id={`${id}-c`} />
      <ToiCaoKol pose={pose} t={t} lop="sau" />
      <Hero look={LOOKS.chiKol} pose={pose} shadow={0} rimId="rimR" />
      <ToiCaoKol pose={pose} t={t} lop="truoc" />
      <Glow x={tay.x + 6} y={tay.y - 30} r={70} kind="warm" o={0.5 + 0.2 * Math.sin(t / 4)} />
      <rect y={420} width={W} height={H - 420} fill={`url(#${id}-day)`} />
      <ThanhLive ten="Review Đồ Quê" xem={12408 + Math.floor(t / 4) * 3} av={<circle cx={44} cy={84} r={22} fill="#E07A8A" stroke="#FFFFFF" strokeWidth={2} />} />
      <g transform="translate(44 84)">
        <circle cy={-6} r={8} fill="#2A1C18" />
        <circle cy={-3} r={6} fill="#F6EFE3" />
        <path d="M -10 14 Q 0 2 10 14 Z" fill="#F3EEE6" />
      </g>
      <TimBay t={t} x={346} y={760} seed={5} chu={3} ngang={50} cao={330} r={17} />
      {/* bộ đếm đơn */}
      <g transform={`translate(195 478) scale(${nay})`}>
        {chot ? <Glow x={0} y={0} r={190} kind="warm" o={0.6} /> : null}
        <rect x={-150} y={-46} width={300} height={92} rx={24} fill={`url(#${id}-don)`} stroke="#FFFFFF" strokeWidth={3} />
        <g transform="translate(-112 -2)">
          <path d="M -20 -16 L -12 -16 L -6 10 L 18 10 L 23 -8 L -9 -8" fill="none" stroke="#FFFFFF" strokeWidth={4.5} strokeLinejoin="round" strokeLinecap="round" />
          <circle cx={-2} cy={19} r={4} fill="#FFFFFF" />
          <circle cx={14} cy={19} r={4} fill="#FFFFFF" />
        </g>
        <text x={-78} y={18} fontFamily={TF} fontWeight={800} fontSize={50} fill="#FFFFFF" stroke="#7A1E2E" strokeOpacity={0.35} strokeWidth={4} paintOrder="stroke">
          {so} đơn
        </text>
      </g>
      {chot
        ? [0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
            const a = (i / 8) * Math.PI * 2 + 0.3;
            const d = 160 + 60 * p;
            return <circle key={i} cx={195 + Math.cos(a) * d} cy={478 + Math.sin(a) * d * 0.45} r={6 * (1 - p) + 1} fill="#FFE27A" opacity={1 - p * 0.8} />;
          })
        : null}
      <CotBL t={t} ds={BL_KOL} x={16} y={736} nhip={4} hang={54} hien={3} lap truoc={4} fs={22} />
      <DayLive />
      <DienThoaiTrangThai />
    </g>
  );
};

// =====================================================================================================
// 3. ManNganHang — app ngân hàng chung chung: một ô «Tiền ăn» 47.000đ
// =====================================================================================================
const DauNganHang: React.FC<{ tieuDe: string; back?: boolean }> = ({ tieuDe, back = false }) => (
  <g>
    <DienThoaiTrangThai />
    {back ? (
      <IcBack x={30} y={100} c="#FFFFFF" />
    ) : (
      <g transform="translate(38 100)">
        <rect x={-20} y={-20} width={40} height={40} rx={12} fill="#F2C14E" />
        <path d="M -12 4 Q -6 -8 0 2 Q 6 12 12 -2" stroke="#0A1E3C" strokeWidth={4.5} fill="none" strokeLinecap="round" />
      </g>
    )}
    <Chu x={72} y={111} s={29} w={800}>
      {tieuDe}
    </Chu>
    {back ? null : (
      <g transform="translate(350 98)" stroke="#FFFFFF" strokeWidth={3} fill="none" opacity={0.85} strokeLinejoin="round">
        <path d="M -11 6 L -11 -3 Q -11 -14 0 -14 Q 11 -14 11 -3 L 11 6 L 14 9 L -14 9 Z" />
        <path d="M -4 13 Q 0 17 4 13" strokeLinecap="round" />
      </g>
    )}
  </g>
);
const NenNganHang: React.FC<{ id: string }> = ({ id }) => (
  <g>
    <defs>
      <linearGradient id={`${id}-nh`} x1="0" y1="0" x2="0.4" y2="1">
        <stop offset="0%" stopColor="#0E2A52" />
        <stop offset="100%" stopColor="#071630" />
      </linearGradient>
    </defs>
    <rect width={W} height={H} fill={`url(#${id}-nh)`} />
    <circle cx={360} cy={60} r={180} fill="#1E4E8C" opacity={0.25} />
  </g>
);

export const ManNganHang: React.FC<{ t: number; id: string; nhay?: number }> = ({ t, id, nhay = 0 }) => {
  const pul = clamp(nhay) * (0.5 + 0.5 * Math.sin(t / 3.2));
  const mau = `rgb(${Math.round(lerp(10, 220, pul))}, ${Math.round(lerp(30, 40, pul))}, ${Math.round(lerp(60, 50, pul))})`;
  return (
    <g>
      <NenNganHang id={id} />
      <DauNganHang tieuDe="Ví của tôi" />
      <Chu x={24} y={176} s={20} w={600} o={0.6}>
        Các hũ chi tiêu
      </Chu>
      {/* ô duy nhất có tiền */}
      <rect x={20} y={196} width={350} height={250} rx={28} fill="#FFFFFF" />
      {pul > 0 ? <rect x={20} y={196} width={350} height={250} rx={28} fill="none" stroke="#E5383B" strokeWidth={5} opacity={pul} /> : null}
      <g transform="translate(62 252)">
        <circle r={24} fill="#FFF1D6" />
        <path d="M -14 -2 L 14 -2 Q 13 13 0 13 Q -13 13 -14 -2 Z" fill="#F2A93B" />
        <path d="M -4 -8 L 2 -18 M 4 -8 L 10 -18" stroke="#8A5A2B" strokeWidth={2.5} strokeLinecap="round" />
      </g>
      <Chu x={98} y={264} s={34} w={700} c="#3B4A63">
        Tiền ăn
      </Chu>
      <text x={195} y={386} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={fsVua('47.000đ', 300, 76)} fill={mau}>
        47.000đ
      </text>
      {/* các ô khác: mờ, trống */}
      {[0, 1, 2, 3].map((i) => {
        const x = 20 + (i % 2) * 180;
        const y = 470 + Math.floor(i / 2) * 160;
        return (
          <g key={i} opacity={0.32}>
            <rect x={x} y={y} width={170} height={146} rx={22} fill="#1B3B6A" stroke="#2C5490" strokeWidth={2} />
            <circle cx={x + 34} cy={y + 38} r={16} fill="#2C5490" />
            <rect x={x + 22} y={y + 72} width={90} height={12} rx={6} fill="#4C6FA6" />
            <rect x={x + 22} y={y + 100} width={60} height={18} rx={9} fill="#3A5C92" />
          </g>
        );
      })}
      <rect y={784} width={W} height={60} fill="#06122A" />
      {[0, 1, 2, 3].map((i) => (
        <circle key={i} cx={60 + i * 90} cy={806} r={9} fill="#FFFFFF" opacity={i === 0 ? 0.9 : 0.35} />
      ))}
    </g>
  );
};

// =====================================================================================================
// 4. ManChuyenKhoan — xác nhận chuyển 1.800.000đ cho «Cơ sở mật rừng»
// =====================================================================================================
export const ManChuyenKhoan: React.FC<{ t: number; id: string; tien?: number }> = ({ id, tien = 0 }) => {
  const nhan = clamp((tien - 0.25) / 0.15);
  const lun = Math.sin(nhan * Math.PI);
  const xong = clamp((tien - 0.45) / 0.12);
  const tick = clamp((tien - 0.55) / 0.2);
  const chu = clamp((tien - 0.62) / 0.12);
  return (
    <g>
      <NenNganHang id={id} />
      <DauNganHang tieuDe="Chuyển khoản" back />
      <rect x={20} y={150} width={350} height={500} rx={28} fill="#FFFFFF" />
      <Chu x={44} y={198} s={19} w={600} c="#7A8499">
        Người nhận
      </Chu>
      <circle cx={68} cy={242} r={24} fill="#FFE9C2" />
      <path d="M 58 252 L 58 236 L 68 228 L 78 236 L 78 252 Z" fill="#E09A2B" />
      <Chu x={102} y={253} s={30} w={800} c="#0A1E3C">
        Cơ sở mật rừng
      </Chu>
      <rect x={44} y={286} width={302} height={2} fill="#E6E9F0" />
      <Chu x={44} y={326} s={19} w={600} c="#7A8499">
        Nội dung
      </Chu>
      <Chu x={44} y={368} s={fsVua('mật rừng nguyên chất', 300, 28)} w={700} c="#1F2B44">
        mật rừng nguyên chất
      </Chu>
      <Chu x={44} y={406} s={fsVua('mật rừng nguyên chất', 300, 28)} w={700} c="#1F2B44">
        – 10 chai
      </Chu>
      <rect x={44} y={436} width={302} height={2} fill="#E6E9F0" />
      <Chu x={44} y={478} s={19} w={600} c="#7A8499">
        Số tiền
      </Chu>
      <text x={195} y={570} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={fsVua('1.800.000đ', 300, 58)} fill="#0A1E3C">
        1.800.000đ
      </text>
      <g transform={`translate(${NUT_XAC_NHAN.x} ${NUT_XAC_NHAN.y}) scale(${1 - 0.06 * lun})`}>
        <rect x={-175} y={-42} width={350} height={84} rx={42} fill={lun > 0.2 ? '#1F5FC4' : '#2F7BF6'} />
        <rect x={-175} y={-42} width={350} height={40} rx={20} fill="#FFFFFF" opacity={0.08} />
        <text y={12} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={33} fill="#FFFFFF" letterSpacing={2}>
          XÁC NHẬN
        </text>
      </g>
      {nhan > 0 && nhan < 1 ? <circle cx={NUT_XAC_NHAN.x} cy={NUT_XAC_NHAN.y} r={30 + 140 * nhan} fill="#FFFFFF" opacity={0.35 * (1 - nhan)} /> : null}
      {xong > 0 ? (
        <g opacity={xong}>
          <rect width={W} height={H} fill="#071630" />
          <g transform={`translate(195 360) scale(${backOut(xong)})`}>
            <circle r={104} fill="#22C55E" opacity={0.18} />
            <circle r={84} fill="#22C55E" />
            <IcTick x={0} y={0} s={1.6} p={tick} w={13} />
          </g>
          <g opacity={chu} transform={`translate(0 ${(1 - chu) * 16})`}>
            <Chu x={195} y={530} s={50} w={800} a="middle">
              Thành công
            </Chu>
            <Chu x={195} y={584} s={32} w={700} a="middle" o={0.8}>
              1.800.000đ
            </Chu>
          </g>
          <DienThoaiTrangThai />
        </g>
      ) : null}
    </g>
  );
};

// =====================================================================================================
// 5. ManNhomHo — nhóm chat «Họ nhà mình»: khoe / chốt / lộ
// =====================================================================================================
const CHOT: BL[] = [
  { ten: 'Bác Hai', nd: 'chốt' },
  { ten: 'Dì Tư', nd: 'chị yên tâm' },
  { ten: 'Chú Út', nd: 'cho em 2 chai' },
  { ten: 'Bác Cả', nd: 'để tôi 3 chai' },
  { ten: 'Cô Ba', nd: 'chốt 1 chai' },
  { ten: 'Bà Sáu', nd: 'cho bà 2 chai' },
  { ten: 'Cậu Tám', nd: 'chốt' },
  { ten: 'Mợ Tám', nd: 'nhà em 2 chai' },
  { ten: 'Chú Năm', nd: 'ủng hộ cháu' },
  { ten: 'Thím Năm', nd: 'để chị 1 chai' },
  { ten: 'Anh Tâm', nd: 'chốt 2' },
  { ten: 'Chị Lan', nd: 'em lấy 3 chai' },
  { ten: 'Dì Bảy', nd: 'cho dì 2 chai' },
  { ten: 'Ông Tư', nd: 'chốt' },
];
const LO: BL[] = [
  { ten: 'Cô Ba', nd: '???' },
  { ten: 'Dì Tư', nd: 'xi-rô à' },
  { ten: 'Bác Cả', nd: 'trả hàng' },
  { ten: 'Chú Út', nd: 'nhà tôi uống rồi' },
  { ten: 'Mợ Tám', nd: 'thật hả trời' },
  { ten: 'Bác Hai', nd: 'hỏi lại cháu xem' },
  { ten: 'Chị Lan', nd: 'ơ kìa' },
  { ten: 'Chú Năm', nd: 'mua 3 chai rồi đó' },
];

/** Tin nhắn trái trong nhóm: avatar, tên màu, bong bóng. y là mép trên của tên. */
const TinNhom: React.FC<{ y: number; b: BL; fs: number; o?: number }> = ({ y, b, fs, o = 1 }) => (
  <g opacity={o}>
    <Av x={36} y={y + 30} r={20} ten={b.ten} kieu={b.avatar} />
    <Chu x={68} y={y + 12} s={16} w={700} c={MAU_AV[bam(b.ten) % MAU_AV.length]}>
      {b.ten}
    </Chu>
    <Bong x={66} y={y + 18} lines={[b.nd]} fs={fs} />
  </g>
);

/** Bình luận gọn trong nhóm (một dòng: tên màu + nội dung trong bong bóng trắng), cuộn lên nhanh. */
const CotChat: React.FC<{ t: number; ds: BL[]; y: number; nhip: number; truoc: number; hang: number; hien: number }> = ({ t, ds, y, nhip, truoc, hang, hien }) => {
  const { c, s } = cuon(t, nhip, truoc, ds.length, false);
  const out: React.ReactNode[] = [];
  for (let j = 0; j <= hien && j < c; j++) {
    const k = c - 1 - j;
    const b = ds[k];
    const pos = j - (1 - s);
    const o = clamp(hien - pos) * (j === 0 ? clamp(s * 2) : 1);
    const yy = y - j * hang + (1 - s) * hang;
    const fs = 25;
    const w = rongChu(b.ten, 18) + 12 + rongChu(b.nd, fs) + 30;
    out.push(
      <g key={k} opacity={o}>
        <AvChu x={36} y={yy} r={19} ten={b.ten} />
        <rect x={64} y={yy - 22} width={w} height={44} rx={22} fill="#FFFFFF" />
        <text x={80} y={yy + 8} fontFamily={TF}>
          <tspan fontSize={18} fontWeight={800} fill={MAU_AV[bam(b.ten) % MAU_AV.length]}>
            {b.ten}
          </tspan>
          <tspan dx={10} fontSize={fs} fontWeight={600} fill="#1B1D24">
            {b.nd}
          </tspan>
        </text>
      </g>,
    );
  }
  return <g>{out}</g>;
};

/** Chiếu cói trải sàn trong ảnh chụp: nền vàng rơm, sợi đan ngang, vài sọc đỏ. */
const ChieuAnh: React.FC<{ x: number; y: number; w: number; h: number }> = ({ x, y, w, h }) => (
  <g>
    <rect x={x} y={y} width={w} height={h} fill="#C9A464" />
    {Array.from({ length: Math.ceil(h / 7) }).map((_, i) => (
      <rect key={i} x={x} y={y + i * 7} width={w} height={2.2} fill="#A9843E" opacity={0.55} />
    ))}
    {Array.from({ length: Math.ceil(w / 14) }).map((_, i) => (
      <rect key={`d${i}`} x={x + i * 14} y={y} width={1.2} height={h} fill="#8E6A2E" opacity={0.25} />
    ))}
    <rect x={x} y={y + h * 0.42} width={w} height={5} fill="#B5423A" opacity={0.75} />
    <rect x={x} y={y + h * 0.42 + 9} width={w} height={2.5} fill="#3F7A4A" opacity={0.7} />
    <rect x={x} y={y} width={w} height={4} fill="#E9C98A" opacity={0.5} />
  </g>
);

/** Ảnh mẹ khoe: chai vuông nhãn «MẬT RỪNG – HÀNG QUÊ» (Chai của vat-dung) xếp trên chiếu, đèn ấm. */
const AnhChaiKhoe: React.FC<{ x: number; y: number; w: number; h: number; id: string }> = ({ x, y, w, h, id }) => (
  <g>
    <defs>
      <clipPath id={`${id}-anh`}>
        <rect x={x} y={y} width={w} height={h} rx={18} />
      </clipPath>
      <radialGradient id={`${id}-den`} cx="0.7" cy="0.2" r="0.85">
        <stop offset="0%" stopColor="#FFE2B0" />
        <stop offset="100%" stopColor="#7A5034" />
      </radialGradient>
    </defs>
    <g clipPath={`url(#${id}-anh)`}>
      <rect x={x} y={y} width={w} height={h} fill={`url(#${id}-den)`} />
      <ChieuAnh x={x} y={y + h * 0.6} w={w} h={h * 0.4} />
      <Chai x={x + w * 0.2} y={y + h * 0.8} s={(w / 240) * 1.3} toi={0.25} id={`${id}-c1`} />
      <Chai x={x + w * 0.8} y={y + h * 0.8} s={(w / 240) * 1.3} toi={0.25} id={`${id}-c2`} />
      <Chai x={x + w * 0.5} y={y + h * 0.94} s={(w / 240) * 2} id={`${id}-c0`} />
    </g>
  </g>
);

/** Ảnh bà Sáu gửi: chai đã dán tem, tem bong nửa từ góc dưới trái, lộ một phần chữ «XI-RÔ» của nhãn gốc. */
const AnhChaiLo: React.FC<{ x: number; y: number; w: number; h: number; id: string }> = ({ x, y, w, h, id }) => (
  <g>
    <defs>
      <clipPath id={`${id}-anh`}>
        <rect x={x} y={y} width={w} height={h} rx={18} />
      </clipPath>
    </defs>
    <g clipPath={`url(#${id}-anh)`}>
      <rect x={x} y={y} width={w} height={h} fill="#CDB89A" />
      <rect x={x} y={y + h * 0.8} width={w} height={h * 0.2} fill="#7B5A3E" />
      <rect x={x} y={y + h * 0.8} width={w} height={3} fill="#E9C9A0" opacity={0.6} />
      <circle cx={x + w * 0.85} cy={y + h * 0.1} r={w * 0.4} fill="#FFF3D6" opacity={0.35} />
      <Chai x={x + w * 0.42} y={y + h * 0.93} s={(h / 304) * 2.3} loai="xiro" nhan="xiRo" tem={1} bong={0.55} id={`${id}-c`} />
    </g>
    <rect x={x} y={y} width={w} height={h} rx={18} fill="none" stroke="#000" strokeOpacity={0.08} strokeWidth={2} />
  </g>
);

export const ManNhomHo: React.FC<{ t: number; id: string; kieu: 'khoe' | 'chot' | 'lo' }> = ({ t, id, kieu }) => {
  const dau = (
    <DauChat
      ten="Họ nhà mình"
      phu="nhóm gia đình"
      av={
        <g>
          <circle cx={78} cy={92} r={14} fill="#E07A5F" stroke="#FFFFFF" strokeWidth={2} />
          <circle cx={68} cy={108} r={14} fill="#4F8FD9" stroke="#FFFFFF" strokeWidth={2} />
          <circle cx={88} cy={108} r={14} fill="#5BAE8A" stroke="#FFFFFF" strokeWidth={2} />
        </g>
      }
    />
  );
  const nen = <rect width={W} height={H} fill="#ECE5DA" />;
  if (kieu === 'khoe') {
    const tims = [0, 1, 2, 3].map((i) => 6 + i * 7);
    const n = tims.filter((s) => t >= s).length;
    return (
      <g>
        {nen}
        {dau}
        <rect x={150} y={150} width={90} height={30} rx={15} fill="#000" opacity={0.12} />
        <Chu x={195} y={171} s={16} w={700} c="#5A5248" a="middle">
          Hôm nay
        </Chu>
        <AvatarBongHoa x={36} y={232} r={22} />
        <Chu x={68} y={212} s={18} w={800} c="#D9486A">
          Mẹ
        </Chu>
        <Bong x={66} y={220} lines={['Hàng con tôi bán', 'đây nhé cả nhà']} fs={30} />
        <rect x={66} y={334} width={256} height={316} rx={22} fill="#FFFFFF" />
        <AnhChaiKhoe x={74} y={342} w={240} h={300} id={`${id}-a`} />
        {n > 0 ? (
          <g transform={`translate(262 650) scale(${backOut(clamp((t - tims[n - 1]) / 5)) * 0.15 + 0.85})`}>
            <rect x={-6} y={-18} width={66} height={36} rx={18} fill="#FFFFFF" stroke="#E3E6EC" strokeWidth={1.5} />
            <Tim x={14} y={1} r={11} c="#FF3B6B" />
            <Chu x={32} y={9} s={20} w={800} c="#2C3140">
              {n}
            </Chu>
          </g>
        ) : null}
        {tims.map((s0, i) => {
          const a = t - s0;
          if (a < 0 || a > 34) return null;
          const p = a / 34;
          return <Tim key={i} x={290 + Math.sin(a / 5 + i) * 18 + (i - 1.5) * 14} y={630 - easeOut(p) * 230} r={22 * backOut(clamp(a / 6))} c={MAU_TIM[i % 3]} o={clamp((1 - p) / 0.4)} />;
        })}
        <NhapTin />
      </g>
    );
  }
  if (kieu === 'chot') {
    const { c, s } = cuon(t, 5, 7, CHOT.length, false);
    const hang = 82;
    const day = 560;
    return (
      <g>
        <defs>
          <clipPath id={`${id}-vung`}>
            <rect x={0} y={140} width={W} height={day - 140 + 80} />
          </clipPath>
        </defs>
        {nen}
        <g clipPath={`url(#${id}-vung)`}>
          {Array.from({ length: Math.min(c, 7) }).map((_, j) => {
            const k = c - 1 - j;
            const y = day - j * hang + (1 - s) * hang;
            return <TinNhom key={k} y={y} b={CHOT[k]} fs={27} o={j === 0 ? clamp(s * 2) : 1} />;
          })}
        </g>
        {/* tin của mẹ, nổi bật ở dưới */}
        <rect x={0} y={652} width={W} height={108} fill="#FFF4F0" />
        <rect x={0} y={652} width={W} height={1.5} fill="#F1C9C0" />
        <AvatarBongHoa x={40} y={706} r={24} />
        <Chu x={76} y={684} s={18} w={800} c="#D9486A">
          Mẹ
        </Chu>
        <Bong x={74} y={692} lines={['Hàng con tôi bán']} fs={30} nen="#FFFFFF" />
        <g transform={`translate(${74 + rongChu('Hàng con tôi bán', 30) + 30 * 1.24 - 6} ${692 + caoBong(1, 30) - 2})`}>
          <circle r={15} fill="#FFFFFF" stroke="#F1C9C0" strokeWidth={1.5} />
          <Tim x={0} y={1} r={10} c="#FF3B6B" />
        </g>
        {dau}
        <NhapTin />
      </g>
    );
  }
  // 'lo': ảnh bà Sáu gửi lộ nhãn XI-RÔ, dấu chấm than đỏ nhấp nháy, bình luận dồn dập
  const nhay = Math.floor(t / 5) % 2 === 0;
  return (
    <g>
      {nen}
      {dau}
      <AvChu x={36} y={186} r={20} ten="Bà Sáu" />
      <Chu x={68} y={168} s={17} w={800} c="#7A8B99">
        Bà Sáu
      </Chu>
      <rect x={66} y={176} width={296} height={320} rx={22} fill="#FFFFFF" />
      <AnhChaiLo x={74} y={184} w={280} h={304} id={`${id}-a`} />
      <g transform={`translate(352 190) scale(${nhay ? 1.08 : 0.94})`} opacity={nhay ? 1 : 0.55}>
        <circle r={30} fill="#E5383B" opacity={0.25} />
        <circle r={24} fill="#E5383B" stroke="#FFFFFF" strokeWidth={3} />
        <text y={13} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={36} fill="#FFFFFF">
          !
        </text>
      </g>
      <defs>
        <clipPath id={`${id}-vung`}>
          <rect x={0} y={504} width={W} height={256} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id}-vung)`}>
        <CotChat t={t} ds={LO} y={736} nhip={5} truoc={2} hang={58} hien={4} />
      </g>
      <NhapTin />
    </g>
  );
};

// =====================================================================================================
// 6. ManBanHang — ĐÃ BÁN 10/10, lãi +1.200.000đ
// =====================================================================================================
export const ManBanHang: React.FC<{ t: number; id: string; lai?: number }> = ({ t, id, lai = 0 }) => {
  const TEAL = '#2DD4BF';
  const v = Math.round((1200000 * easeOut(clamp(lai))) / 1000) * 1000;
  const hienLai = clamp(lai * 8);
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-nen`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#0E1A1E" />
          <stop offset="100%" stopColor="#080C10" />
        </linearGradient>
        <linearGradient id={`${id}-thanh`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#14B8A6" />
          <stop offset="100%" stopColor="#5EEAD4" />
        </linearGradient>
      </defs>
      <rect width={W} height={H} fill={`url(#${id}-nen)`} />
      <circle cx={195} cy={330} r={260} fill={TEAL} opacity={0.06} />
      <DienThoaiTrangThai />
      <IcBack x={30} y={100} c="#FFFFFF" />
      <Chu x={58} y={110} s={27} w={800}>
        Quản lý bán hàng
      </Chu>
      <rect x={20} y={150} width={350} height={320} rx={30} fill="#111C22" stroke={TEAL} strokeOpacity={0.35} strokeWidth={2} />
      <Chu x={195} y={226} s={38} w={800} c={TEAL} a="middle" ls={3}>
        ĐÃ BÁN
      </Chu>
      <text x={195} y={360} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={fsVua('10/10', 300, 112)} fill="#FFFFFF">
        10/10
      </text>
      <rect x={48} y={400} width={294} height={24} rx={12} fill="#FFFFFF" opacity={0.1} />
      <rect x={48} y={400} width={294} height={24} rx={12} fill={`url(#${id}-thanh)`} />
      <rect x={48} y={400} width={294} height={24} rx={12} fill="none" stroke="#99F6E4" strokeOpacity={0.4 + 0.3 * Math.sin(t / 5)} strokeWidth={4} />
      <Glow x={195} y={412} r={180} kind="cool" o={0.25} />
      {hienLai > 0 ? (
        <g opacity={hienLai}>
          <rect x={20} y={496} width={350} height={190} rx={30} fill="#0F2A28" />
          <Chu x={195} y={556} s={28} w={700} c="#99F6E4" a="middle" o={0.9}>
            Lãi
          </Chu>
          <text x={195} y={636} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={fsVua('+1.200.000đ', 310, 56)} fill={TEAL}>
            +{dong(v)}
          </text>
          {lai >= 1 ? <Glow x={195} y={616} r={190} kind="cool" o={0.3 + 0.15 * Math.sin(t / 4)} /> : null}
        </g>
      ) : null}
    </g>
  );
};

// =====================================================================================================
// 7. ManBienLai — biên lai: 'tro' (Đã đóng trọ 1.800.000đ) và 'mua' (+9.000.000đ Đơn của mẹ)
// =====================================================================================================
export const ManBienLai: React.FC<{ t: number; id: string; kieu: 'tro' | 'mua' }> = ({ t, id, kieu }) => {
  const pop = backOut(clamp(t / 8)) * 0.25 + 0.75;
  const tick = clamp((t - 3) / 10);
  return (
    <g>
      <NenNganHang id={id} />
      <DauNganHang tieuDe={kieu === 'tro' ? 'Biên lai' : 'Tiền vào'} back />
      <rect x={24} y={156} width={342} height={500} rx={30} fill="#FFFFFF" />
      {/* răng cưa đáy biên lai */}
      <path d={`M 24 640 ${Array.from({ length: 19 }).map((_, i) => `L ${24 + i * 18 + 9} 668 L ${24 + (i + 1) * 18} 640`).join(' ')} Z`} fill="#FFFFFF" />
      <g transform={`translate(195 284) scale(${pop})`}>
        <circle r={86} fill="#22C55E" opacity={0.15} />
        <circle r={70} fill="#22C55E" />
        {kieu === 'tro' ? (
          <IcTick x={0} y={0} s={1.35} p={tick} w={12} />
        ) : (
          <path d="M 0 -34 L 0 30 M -26 6 L 0 32 L 26 6" stroke="#FFFFFF" strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" fill="none" />
        )}
      </g>
      {kieu === 'tro' ? (
        <g>
          <Chu x={195} y={430} s={42} w={800} c="#0A1E3C" a="middle">
            Đã đóng trọ
          </Chu>
          <text x={195} y={512} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={fsVua('1.800.000đ', 300, 56)} fill="#0A1E3C">
            1.800.000đ
          </text>
        </g>
      ) : (
        <g>
          <text x={195} y={450} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={fsVua('+9.000.000đ', 300, 54)} fill="#16A34A">
            +9.000.000đ
          </text>
          <AvatarBongHoa x={195 - (rongChu('Đơn của mẹ', 34) + 54) / 2 + 22} y={510} r={22} />
          <Chu x={195 - (rongChu('Đơn của mẹ', 34) + 54) / 2 + 54} y={522} s={34} w={700} c="#3B4A63">
            Đơn của mẹ
          </Chu>
        </g>
      )}
      <path d="M 52 568 L 338 568" stroke="#D5DAE3" strokeWidth={2.5} strokeDasharray="10 8" />
      {[0, 1].map((i) => (
        <g key={i} opacity={0.5}>
          <rect x={52} y={590 + i * 26} width={110} height={10} rx={5} fill="#C9CFDA" />
          <rect x={238} y={590 + i * 26} width={100} height={10} rx={5} fill="#C9CFDA" />
        </g>
      ))}
    </g>
  );
};

// =====================================================================================================
// 8. ManBinhLuan — khung bình luận live phóng to: 'thung' (anh_bán_sỉ) và 'bongHoa' (Mẹ)
// =====================================================================================================
export const ManBinhLuan: React.FC<{ t: number; id: string; kieu: 'thung' | 'bongHoa' }> = ({ t, id, kieu }) => {
  const thung = kieu === 'thung';
  const ten = thung ? 'anh_bán_sỉ' : 'Mẹ';
  const lines = thung ? ['thử chai này', 'đi em'] : ['đặt 2 chai', 'nhé con'];
  const n = thung ? 1 + t * 0.75 : 99;
  const pop = thung ? 1 : 0.86 + 0.14 * backOut(clamp(t / 7));
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-nen`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#2C2236" />
          <stop offset="100%" stopColor="#0E0B14" />
        </linearGradient>
        <filter id={`${id}-mo`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={20} />
        </filter>
      </defs>
      <rect width={W} height={H} fill={`url(#${id}-nen)`} />
      <g filter={`url(#${id}-mo)`}>
        <circle cx={300} cy={200} r={110} fill="#FFB45E" opacity={0.4} />
        <ellipse cx={195} cy={330} rx={120} ry={160} fill="#2F8F83" opacity={0.35} />
        <circle cx={60} cy={720} r={90} fill="#7A5AA0" opacity={0.3} />
      </g>
      {/* bình luận cũ phía trên: mờ, không đọc được */}
      {[0, 1, 2].map((i) => (
        <g key={i} opacity={0.18 + i * 0.08}>
          <rect x={16} y={200 + i * 62} width={200 + rnd(3, i) * 100} height={44} rx={22} fill="#000" opacity={0.5} />
          <circle cx={40} cy={222 + i * 62} r={16} fill="#8A90A0" />
          <rect x={66} y={216 + i * 62} width={100 + rnd(4, i) * 80} height={12} rx={6} fill="#C9CFDA" />
        </g>
      ))}
      <g transform={`translate(195 530) scale(${pop}) translate(-195 -530)`}>
        <rect x={14} y={404} width={334} height={250} rx={34} fill="#000" opacity={0.58} />
        <rect x={14} y={404} width={334} height={250} rx={34} fill="none" stroke="#FFFFFF" strokeOpacity={0.18} strokeWidth={2} />
        {thung ? <AvatarThung x={68} y={460} r={40} /> : <AvatarBongHoa x={68} y={460} r={40} />}
        <Chu x={122} y={474} s={30} w={800} c={thung ? '#FFD27A' : '#FF9DB5'}>
          {ten}
        </Chu>
        {thung ? (
          <ChuGo x={36} y={556} s={46} lines={lines} n={n} t={t} lh={1.3} c="#FFFFFF" tro="#FFD27A" w={700} />
        ) : (
          lines.map((l, i) => (
            <Chu key={i} x={36} y={556 + i * 60} s={46} w={700}>
              {l}
            </Chu>
          ))
        )}
      </g>
      <TimBay t={t} x={366} y={760} seed={9} chu={12} ngang={12} cao={330} r={13} />
      <DayLive />
      <DienThoaiTrangThai />
    </g>
  );
};

// =====================================================================================================
// 9. ManTinNhan — nhắn tin với mẹ (chữ KHÔNG DẤU của mẹ, cố ý)
// =====================================================================================================
export const ManTinNhan: React.FC<{ t: number; id: string; tGo?: number }> = ({ t, tGo = 16 }) => {
  const gio = React.useContext(GioCtx);
  const a = t - tGo;
  const pop = a >= 0 ? backOut(clamp(a / 6)) : 0;
  const yb = 418;
  const hb = caoBong(3, 34);
  return (
    <g>
      <rect width={W} height={H} fill="#EEF0F3" />
      <DauChat ten="Mẹ" phu="đang hoạt động" phuXanh av={<AvatarBongHoa x={78} y={100} r={24} />} />
      <rect x={150} y={168} width={90} height={30} rx={15} fill="#000" opacity={0.08} />
      <Chu x={195} y={189} s={16} w={700} c="#6A7080" a="middle">
        Hôm qua
      </Chu>
      <AvatarBongHoa x={36} y={262} r={20} />
      <Bong x={66} y={218} lines={['con an com chua']} fs={30} o={0.55} />
      <Chu x={70} y={312} s={15} w={600} c="#8A90A0" o={0.8}>
        19:02
      </Chu>
      <rect x={150} y={360} width={90} height={30} rx={15} fill="#000" opacity={0.08} />
      <Chu x={195} y={381} s={16} w={700} c="#6A7080" a="middle">
        Hôm nay
      </Chu>
      <AvatarBongHoa x={36} y={a < 0 ? yb + 44 : yb + hb - 20} r={20} />
      {a < 0 ? (
        <g>
          <rect x={66} y={yb} width={110} height={64} rx={26} fill="#FFFFFF" />
          {[0, 1, 2].map((i) => (
            <circle key={i} cx={98 + i * 23} cy={yb + 32 + Math.sin(t / 2.5 - i * 1.2) * 5} r={7} fill="#9AA0AE" opacity={0.6 + 0.4 * Math.sin(t / 2.5 - i * 1.2)} />
          ))}
        </g>
      ) : (
        <g transform={`translate(66 ${yb + hb}) scale(${pop}) translate(-66 ${-(yb + hb)})`}>
          <Bong x={66} y={yb} lines={['me gom don', 'ca ho 30 chai', 'nhe con']} fs={34} />
          <Chu x={70} y={yb + hb + 24} s={15} w={600} c="#8A90A0">
            {gio}
          </Chu>
        </g>
      )}
      <NhapTin />
    </g>
  );
};

// =====================================================================================================
// 10. ManHuyDon — chi tiết «Đơn của mẹ»: HUỶ ĐƠN / GIAO HÀNG
// =====================================================================================================
export const ManHuyDon: React.FC<{ t: number; id: string; nut?: 'huy' | 'giao'; bam?: number }> = ({ t, id, nut, bam: bp = 0 }) => {
  const giao = nut === 'giao';
  const lun = giao ? Math.sin(clamp(bp / 0.25) * Math.PI) : 0;
  const song = giao ? clamp((bp - 0.12) / 0.45) : 0;
  const da = giao ? clamp((bp - 0.45) / 0.1) : 0;
  const tick = giao ? clamp((bp - 0.52) / 0.22) : 0;
  const huy = nut === 'huy';
  const hl = huy ? 0.75 + 0.25 * Math.sin(t / 4) : 0;
  return (
    <g>
      <defs>
        <clipPath id={`${id}-nut`}>
          <rect x={NUT_GIAO.x - 165} y={NUT_GIAO.y - 42} width={330} height={84} rx={42} />
        </clipPath>
      </defs>
      <rect width={W} height={H} fill="#F3F4F7" />
      <rect width={W} height={134} fill="#FFFFFF" />
      <DienThoaiTrangThai sang />
      <IcBack x={28} y={98} c="#2C3140" />
      <Chu x={58} y={108} s={27} w={800} c="#16181F">
        Chi tiết đơn hàng
      </Chu>
      <rect x={20} y={156} width={350} height={364} rx={28} fill="#FFFFFF" />
      <AvatarBongHoa x={68} y={218} r={34} />
      <Chu x={116} y={232} s={40} w={800} c="#16181F">
        Đơn của mẹ
      </Chu>
      <g transform="translate(116 252)">
        <rect width={da > 0 ? 112 : 106} height={30} rx={15} fill={da > 0 ? '#DCFCE7' : '#FFEDD5'} />
        <Chu x={da > 0 ? 56 : 53} y={21} s={17} w={700} c={da > 0 ? '#15803D' : '#C2410C'} a="middle">
          {da > 0 ? 'Đã giao' : 'Chờ giao'}
        </Chu>
      </g>
      <rect x={44} y={306} width={302} height={2} fill="#ECEEF2" />
      {[0, 1, 2].map((i) => (
        <ChaiMat key={i} x={80 + i * 34} y={410} w={30} h={66} id={`${id}-c${i}`} />
      ))}
      <Chu x={190} y={372} s={22} w={600} c="#6A7080">
        Mật ong rừng
      </Chu>
      <rect x={190} y={390} width={120} height={10} rx={5} fill="#E3E6EC" />
      <text x={195} y={476} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={fsVua('30 chai · 9.000.000đ', 310, 32)} fill="#16181F">
        30 chai · 9.000.000đ
      </text>
      {/* HUỶ ĐƠN */}
      <g>
        {huy ? <rect x={NUT_HUY.x - 175} y={NUT_HUY.y - 52} width={350} height={104} rx={52} fill="#E5383B" opacity={0.12 * hl} /> : null}
        <rect x={NUT_HUY.x - 165} y={NUT_HUY.y - 42} width={330} height={84} rx={42} fill={huy ? '#FFECEC' : '#FFFFFF'} stroke={huy ? '#E5383B' : '#C9CDD6'} strokeWidth={huy ? 3.5 : 2.5} />
        <text x={NUT_HUY.x} y={NUT_HUY.y + 11} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={31} fill={huy ? '#D62F33' : '#8A90A0'} letterSpacing={2}>
          HUỶ ĐƠN
        </text>
      </g>
      {/* GIAO HÀNG */}
      <g transform={`translate(${NUT_GIAO.x} ${NUT_GIAO.y}) scale(${1 - 0.06 * lun}) translate(${-NUT_GIAO.x} ${-NUT_GIAO.y})`}>
        <rect x={NUT_GIAO.x - 165} y={NUT_GIAO.y - 42} width={330} height={84} rx={42} fill={da > 0 ? '#16A34A' : lun > 0.3 ? '#0A5C45' : '#0F7A5C'} />
        <g clipPath={`url(#${id}-nut)`}>
          {song > 0 && song < 1 ? <circle cx={NUT_GIAO.x} cy={NUT_GIAO.y} r={20 + 200 * easeOut(song)} fill="#FFFFFF" opacity={0.3 * (1 - song)} /> : null}
          <rect x={NUT_GIAO.x - 165} y={NUT_GIAO.y - 42} width={330} height={38} fill="#FFFFFF" opacity={0.07} />
        </g>
        {da > 0 ? (
          <g opacity={da}>
            <text x={NUT_GIAO.x - 18} y={NUT_GIAO.y + 11} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={31} fill="#FFFFFF" letterSpacing={1}>
              Đã giao
            </text>
            <IcTick x={NUT_GIAO.x + 72} y={NUT_GIAO.y} s={0.62} p={tick} w={6} />
          </g>
        ) : (
          <text x={NUT_GIAO.x} y={NUT_GIAO.y + 11} textAnchor="middle" fontFamily={TF} fontWeight={800} fontSize={31} fill="#FFFFFF" letterSpacing={2}>
            GIAO HÀNG
          </text>
        )}
      </g>
      {song > 0 && song < 1 ? <circle cx={NUT_GIAO.x} cy={NUT_GIAO.y} r={60 + 120 * easeOut(song)} fill="none" stroke="#16A34A" strokeWidth={4} opacity={0.6 * (1 - song)} /> : null}
    </g>
  );
};

// =====================================================================================================
// 11. ManTimKiem — trình duyệt chung chung, gõ «bán hàng giả bị phạt thế nào», kết quả mờ
// =====================================================================================================
export const ManTimKiem: React.FC<{ t: number; id: string; go?: number }> = ({ t, id, go = 0.7 }) => {
  const lines = ['bán hàng giả bị', 'phạt thế nào'];
  const n = t * go;
  const tong = lines.join(' ').length;
  const kq = clamp((n - tong) / 12);
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-nen`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#0F1830" />
          <stop offset="100%" stopColor="#070A14" />
        </linearGradient>
        <radialGradient id={`${id}-anh`} cx="0.5" cy="0.25" r="0.6">
          <stop offset="0%" stopColor="#4A7BFF" stopOpacity={0.35} />
          <stop offset="100%" stopColor="#4A7BFF" stopOpacity={0} />
        </radialGradient>
        <filter id={`${id}-mo`} x="-10%" y="-30%" width="120%" height="160%">
          <feGaussianBlur stdDeviation={2.6} />
        </filter>
      </defs>
      <rect width={W} height={H} fill={`url(#${id}-nen)`} />
      <rect width={W} height={H} fill={`url(#${id}-anh)`} />
      <DienThoaiTrangThai />
      <rect x={18} y={62} width={354} height={46} rx={23} fill="#1A2440" />
      <g transform="translate(44 85)" fill="none" stroke="#9FB4E8" strokeWidth={2.5}>
        <rect x={-7} y={-3} width={14} height={11} rx={2} fill="#9FB4E8" />
        <path d="M -4 -3 L -4 -7 Q 0 -12 4 -7 L 4 -3" />
      </g>
      <rect x={64} y={80} width={190} height={10} rx={5} fill="#3B4D7A" />
      <rect x={326} y={74} width={24} height={22} rx={6} fill="none" stroke="#9FB4E8" strokeWidth={2.5} />
      {/* ô tìm kiếm lớn */}
      <rect x={18} y={150} width={354} height={196} rx={30} fill="#18213A" stroke="#4A6CC8" strokeOpacity={0.7} strokeWidth={2.5} />
      <rect x={18} y={150} width={354} height={196} rx={30} fill="none" stroke="#7FB2FF" strokeOpacity={0.25 + 0.2 * Math.sin(t / 6)} strokeWidth={8} />
      <IcLup x={50} y={190} r={11} c="#7FB2FF" />
      <Chu x={76} y={198} s={18} w={600} c="#7F8DB0">
        Tìm kiếm
      </Chu>
      <ChuGo x={40} y={262} s={fsVua('bán hàng giả bị |', 316, 38)} lines={lines} n={n} t={t} lh={1.32} c="#FFFFFF" tro="#7FB2FF" w={700} />
      {/* kết quả mờ: đường kẻ thay chữ */}
      <g filter={`url(#${id}-mo)`} opacity={0.35 + 0.35 * kq}>
        {[0, 1, 2, 3].map((i) => {
          const y = 384 + i * 108;
          return (
            <g key={i}>
              <circle cx={40} cy={y + 12} r={10} fill="#5A6A90" />
              <rect x={58} y={y + 6} width={120 + rnd(5, i) * 60} height={10} rx={5} fill="#5A6A90" />
              <rect x={24} y={y + 32} width={250 + rnd(6, i) * 90} height={16} rx={8} fill="#8FB0FF" />
              <rect x={24} y={y + 60} width={320} height={10} rx={5} fill="#46557A" />
              <rect x={24} y={y + 78} width={220 + rnd(7, i) * 90} height={10} rx={5} fill="#46557A" />
            </g>
          );
        })}
      </g>
    </g>
  );
};

// =====================================================================================================
// 12. ManThongKe — 300 chai, 78.000.000đ đếm lên; nền sáng ấm
// =====================================================================================================
export const ManThongKe: React.FC<{ t: number; id: string; dem?: number }> = ({ t, id, dem = 1 }) => {
  const e = easeOut(clamp(dem));
  const chai = Math.round(300 * e);
  const tien = Math.round(78000 * e) * 1000;
  const cot = [0.16, 0.24, 0.3, 0.44, 0.56, 0.76, 1];
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-cot`} x1="0" y1="1" x2="0" y2="0">
          <stop offset="0%" stopColor="#F59E0B" />
          <stop offset="100%" stopColor="#F97316" />
        </linearGradient>
      </defs>
      <rect width={W} height={H} fill="#FFF6EA" />
      <circle cx={340} cy={120} r={200} fill="#FFE2B8" opacity={0.6} />
      <DienThoaiTrangThai sang />
      <IcBack x={28} y={98} c="#3A2A1A" />
      <Chu x={58} y={108} s={27} w={800} c="#2A1E12">
        Thống kê bán hàng
      </Chu>
      <rect x={20} y={146} width={350} height={180} rx={28} fill="#FFFFFF" />
      <Chu x={44} y={190} s={22} w={600} c="#8A7A68">
        Đã bán
      </Chu>
      <text x={44} y={290} fontFamily={TF} fontWeight={800} fontSize={fsVua('300 chai', 304, 76)} fill="#E8590C">
        {chai} chai
      </text>
      <rect x={20} y={342} width={350} height={150} rx={28} fill="#FFFFFF" />
      <Chu x={44} y={386} s={22} w={600} c="#8A7A68">
        Lãi
      </Chu>
      <Chu x={346} y={386} s={17} w={600} c="#B5A592" a="end">
        chưa trừ ship
      </Chu>
      <text x={44} y={458} fontFamily={TF} fontWeight={800} fontSize={fsVua('78.000.000đ', 304, 50)} fill="#2A1E12">
        {dong(tien)}
      </text>
      <rect x={20} y={508} width={350} height={272} rx={28} fill="#FFFFFF" />
      {[0, 1, 2].map((i) => (
        <rect key={i} x={44} y={560 + i * 60} width={302} height={1.5} fill="#F1E6D6" />
      ))}
      {cot.map((h, i) => {
        const g = easeOut(clamp(dem * 1.4 - i * 0.06));
        const hh = 190 * h * g;
        return (
          <g key={i}>
            <rect x={52 + i * 42} y={746 - hh} width={30} height={hh} rx={8} fill={`url(#${id}-cot)`} opacity={i === cot.length - 1 ? 1 : 0.75} />
            <rect x={52 + i * 42} y={756} width={30} height={6} rx={3} fill="#E9DCC8" />
          </g>
        );
      })}
      {dem >= 1 ? <Glow x={52 + 6 * 42 + 15} y={560} r={70} kind="warm" o={0.4 + 0.2 * Math.sin(t / 4)} /> : null}
    </g>
  );
};

// =====================================================================================================
// 13. ManChat — chat với anh bán sỉ: ảnh hũ mắm tôm, bạn gõ «ok anh, gửi em 1 thùng»
// =====================================================================================================
export const ManChat: React.FC<{ t: number; id: string; tAnh?: number; tGo?: number }> = ({ t, id, tAnh = 2, tGo = 22 }) => {
  const p = clamp((t - tAnh) / 12);
  const lines = ['ok anh, gửi em', '1 thùng'];
  const n = (t - tGo) * 0.85;
  const dangGo = n >= 1;
  const ax = 66;
  const ay = 352;
  const aw = 250;
  const ah = 280;
  return (
    <g>
      <defs>
        <clipPath id={`${id}-anh`}>
          <rect x={ax} y={ay} width={aw} height={ah} rx={20} />
        </clipPath>
        <filter id={`${id}-mo`} x="-10%" y="-10%" width="120%" height="120%">
          <feGaussianBlur stdDeviation={10} />
        </filter>
      </defs>
      <rect width={W} height={H} fill="#EEF0F3" />
      <DauChat ten="anh_bán_sỉ" phu="đang hoạt động" phuXanh av={<AvatarThung x={78} y={100} r={24} />} />
      <AvatarThung x={36} y={196} r={20} />
      <Bong x={66} y={168} lines={['hàng mới về nè em']} fs={27} />
      <Bong x={372} y={242} lines={['có gì hay không anh']} fs={27} phai nen="#2F8F83" chu="#FFFFFF" />
      <AvatarThung x={36} y={ay + ah - 20} r={20} />
      {/* khung ảnh: xám chờ tải → ảnh hũ mắm tôm hiện dần */}
      <rect x={ax} y={ay} width={aw} height={ah} rx={20} fill="#D9DDE3" />
      <g clipPath={`url(#${id}-anh)`} opacity={easeInOut(p)}>
        <g filter={p < 1 ? `url(#${id}-mo)` : undefined}>
          <rect x={ax} y={ay} width={aw} height={ah} fill="#5A4636" />
          <rect x={ax} y={ay + ah * 0.68} width={aw} height={ah * 0.32} fill="#8A6446" />
          <rect x={ax} y={ay + ah * 0.68} width={aw} height={3} fill="#D9A877" opacity={0.6} />
          <circle cx={ax + 40} cy={ay + 40} r={90} fill="#FFD7A0" opacity={0.25} />
          <HuMamTom x={ax + aw / 2} y={ay + ah * 0.93} s={1.25} id={`${id}-hu`} />

        </g>
        {p < 1 ? <rect x={ax} y={ay} width={aw} height={ah} fill="#D9DDE3" opacity={1 - p} /> : null}
      </g>
      {/* ô nhập hai dòng: bạn đang gõ */}
      <rect y={694} width={W} height={150} fill="#FFFFFF" />
      <rect y={694} width={W} height={1.5} fill="#E3E6EC" />
      <rect x={14} y={708} width={306} height={110} rx={26} fill="#F0F2F5" stroke={dangGo ? '#2F8F83' : 'none'} strokeWidth={2} />
      {dangGo ? (
        <ChuGo x={34} y={752} s={31} lines={lines} n={n} t={t} lh={1.32} c="#1B1D24" tro="#2F8F83" w={600} />
      ) : (
        <Chu x={34} y={752} s={22} w={600} c="#9AA0AE">
          Nhắn tin
        </Chu>
      )}
      <circle cx={350} cy={790} r={26} fill={goDan(lines, n).xong ? '#2F8F83' : '#9FCFC8'} />
      <path d="M 340 790 L 362 780 L 355 802 L 350 793 Z" fill="#FFFFFF" />
    </g>
  );
};

// =====================================================================================================
// 14. ManThongBao — màn khoá, thông báo «Em họ đã gửi một ảnh» kèm thumbnail
// =====================================================================================================
export const ManThongBao: React.FC<{ t: number; id: string; anh?: React.ReactNode; tVao?: number }> = ({ t, id, anh, tVao = 0 }) => {
  const gio = React.useContext(GioCtx);
  const a = t - tVao;
  const p = 0.86 + 0.14 * backOut(clamp(a / 8));
  const o = clamp((a + 1) / 4);
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-nen`} x1="0" y1="0" x2="0.3" y2="1">
          <stop offset="0%" stopColor="#1C2246" />
          <stop offset="55%" stopColor="#2A1F3D" />
          <stop offset="100%" stopColor="#120E1E" />
        </linearGradient>
        <filter id={`${id}-mo`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={40} />
        </filter>
        <clipPath id={`${id}-thumb`}>
          <rect x={262} y={386} width={92} height={92} rx={16} />
        </clipPath>
      </defs>
      <rect width={W} height={H} fill={`url(#${id}-nen)`} />
      <g filter={`url(#${id}-mo)`}>
        <circle cx={80} cy={640} r={150} fill="#6A3FA0" opacity={0.5} />
        <circle cx={330} cy={760} r={130} fill="#2F6EA0" opacity={0.45} />
      </g>
      <DienThoaiTrangThai />
      <g transform="translate(195 96)" fill="none" stroke="#FFFFFF" strokeWidth={2.6} opacity={0.85}>
        <rect x={-10} y={-2} width={20} height={16} rx={3} fill="#FFFFFF" />
        <path d="M -6 -2 L -6 -8 Q 0 -15 6 -8 L 6 -2" />
      </g>
      <Chu x={195} y={156} s={22} w={600} a="middle" o={0.85}>
        Thứ Bảy
      </Chu>
      <text x={195} y={262} textAnchor="middle" fontFamily={TF} fontWeight={600} fontSize={104} fill="#FFFFFF" opacity={0.95}>
        {gio}
      </text>
      <g opacity={o} transform={`translate(195 413) scale(${p}) translate(-195 -413)`}>
        <rect x={16} y={330} width={358} height={166} rx={30} fill="#F2F3F7" opacity={0.95} />
        <rect x={34} y={348} width={30} height={30} rx={8} fill="#22B07D" />
        <path d="M 42 357 L 56 357 Q 59 357 59 360 L 59 366 Q 59 369 56 369 L 49 369 L 44 373 L 44 369 Q 41 369 41 366 L 41 360 Q 41 357 42 357 Z" fill="#FFFFFF" />
        <Chu x={74} y={370} s={18} w={700} c="#5A6070">
          Tin nhắn
        </Chu>
        <Chu x={248} y={370} s={16} w={600} c="#8A90A0" a="end">
          bây giờ
        </Chu>
        <Chu x={34} y={428} s={34} w={800} c="#14161C">
          Em họ
        </Chu>
        <Chu x={34} y={470} s={26} w={600} c="#3A4050">
          đã gửi một ảnh
        </Chu>
        <rect x={262} y={386} width={92} height={92} rx={16} fill="#C9CFDA" />
        <g clipPath={`url(#${id}-thumb)`}>
          <g transform="translate(262 386) scale(0.92)">
            {anh ?? (
              <g>
                <rect width={100} height={100} fill="#9FB8D8" />
                <path d="M 0 100 L 0 70 L 30 46 L 52 64 L 72 40 L 100 66 L 100 100 Z" fill="#5E7A5A" />
                <circle cx={76} cy={24} r={10} fill="#FFE7A0" />
              </g>
            )}
          </g>
        </g>
      </g>
      <circle cx={70} cy={760} r={28} fill="#FFFFFF" opacity={0.14} />
      <circle cx={320} cy={760} r={28} fill="#FFFFFF" opacity={0.14} />
      <path d="M 64 750 L 76 750 L 74 760 L 74 772 L 66 772 L 66 760 Z" fill="#FFFFFF" opacity={0.85} />
      <rect x={308} y={751} width={24} height={18} rx={4} fill="none" stroke="#FFFFFF" strokeWidth={2.5} opacity={0.85} />
      <circle cx={320} cy={760} r={5} fill="none" stroke="#FFFFFF" strokeWidth={2.5} opacity={0.85} />
    </g>
  );
};

// =====================================================================================================
// 15a. ManDanhBa — danh bạ, dòng «Mẹ» nổi bật
// =====================================================================================================
export const ManDanhBa: React.FC<{ t: number; id: string }> = ({ t }) => {
  const off = (1 - easeOut(clamp(t / 14))) * 40;
  const nhom: [string, string[]][] = [
    ['B', ['Bà Sáu', 'Bác Hai']],
    ['C', ['Cô Ba']],
    ['E', ['Em họ']],
    ['M', ['Mẹ']],
    ['T', ['Tâm']],
    ['U', ['Út']],
  ];
  const rows: React.ReactNode[] = [];
  let y = 248 + off;
  for (const [ch, ds] of nhom) {
    rows.push(
      <Chu key={`h${ch}`} x={26} y={y} s={18} w={700} c="#7A8090">
        {ch}
      </Chu>,
    );
    y += 12;
    for (const ten of ds) {
      const me = ten === 'Mẹ';
      const h = me ? 92 : 62;
      const cy = y + h / 2;
      if (me) {
        const pul = 0.5 + 0.5 * Math.sin(t / 6);
        rows.push(
          <g key={ten}>
            <rect x={12} y={y + 4} width={352} height={h - 8} rx={24} fill="#16302B" stroke="#2DD4BF" strokeOpacity={0.5 + 0.4 * pul} strokeWidth={2.5} />
            <AvatarBongHoa x={58} y={cy} r={32} />
            <Chu x={106} y={cy + 15} s={42} w={800}>
              Mẹ
            </Chu>
            <circle cx={326} cy={cy} r={24} fill="#22C55E" />
            <IcPhone x={326} y={cy} s={0.7} c="#FFFFFF" />

          </g>,
        );
      } else {
        rows.push(
          <g key={ten}>
            <AvChu x={52} y={cy} r={22} ten={ten} />
            <Chu x={90} y={cy + 10} s={27} w={600} c="#E8EAF0">
              {ten}
            </Chu>
            <rect x={90} y={y + h - 1} width={270} height={1} fill="#262A33" />
          </g>,
        );
      }
      y += h;
    }
    y += 26;
  }

  return (
    <g>
      <rect width={W} height={H} fill="#0F1115" />
      {rows}
      <rect width={W} height={210} fill="#0F1115" />
      <DienThoaiTrangThai />
      <Chu x={24} y={126} s={42} w={800}>
        Danh bạ
      </Chu>
      <rect x={18} y={150} width={354} height={44} rx={14} fill="#1D2028" />
      <IcLup x={44} y={171} r={9} c="#7A8090" />
      <Chu x={64} y={179} s={19} w={600} c="#7A8090">
        Tìm kiếm
      </Chu>
      {['A', 'B', 'C', 'Đ', 'E', 'G', 'H', 'K', 'L', 'M', 'N', 'P', 'T', 'U'].map((c, i) => (
        <text key={c} x={380} y={262 + i * 34} textAnchor="middle" fontFamily={TF} fontWeight={700} fontSize={12} fill="#2DD4BF" opacity={c === 'M' ? 1 : 0.55}>
          {c}
        </text>
      ))}
    </g>
  );
};

// =====================================================================================================
// 15b. ManCuocGoi — 'den' (Mẹ đang gọi…) và 'dang' (đang nghe, đồng hồ đếm giây)
// =====================================================================================================
export const ManCuocGoi: React.FC<{ t: number; id: string; kieu: 'den' | 'dang'; rung?: number; giay0?: number }> = ({ t, id, kieu, rung = 0, giay0 = 7 }) => {
  const den = kieu === 'den';
  const cum = t % 36 < 22 ? 1 : 0;
  const lx = den ? Math.sin(t * 2.7) * rung * cum : 0;
  const lr = den ? Math.sin(t * 2.2) * rung * 1.2 * cum : 0;
  const giay = giay0 + Math.floor(Math.max(0, t) / STUDIO.fps);
  const dongHo = `${String(Math.floor(giay / 60)).padStart(2, '0')}:${String(giay % 60).padStart(2, '0')}`;
  return (
    <g>
      <defs>
        <linearGradient id={`${id}-nen`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#2A2238" />
          <stop offset="55%" stopColor="#151A26" />
          <stop offset="100%" stopColor="#0B0E15" />
        </linearGradient>
        <filter id={`${id}-mo`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation={45} />
        </filter>
      </defs>
      <rect width={W} height={H} fill={`url(#${id}-nen)`} />
      <g filter={`url(#${id}-mo)`}>
        <circle cx={195} cy={260} r={160} fill="#E8506F" opacity={0.35} />
        <circle cx={120} cy={330} r={80} fill="#FFC93C" opacity={0.18} />
      </g>
      <DienThoaiTrangThai />
      {den ? (
        <g>
          <g transform={`translate(${lx} 0)`}>
            {[0, 1, 2].map((i) => {
              const a = ((t + i * 12) % 36) / 36;
              return <circle key={i} cx={195} cy={286} r={96 + a * 80} fill="none" stroke="#FF9DB5" strokeWidth={3} opacity={0.5 * (1 - a)} />;
            })}
            <AvatarBongHoa x={195} y={286} r={96} />
          </g>
          <Chu x={195} y={472} s={74} w={800} a="middle">
            Mẹ
          </Chu>
          <Chu x={195} y={522} s={30} w={600} a="middle" o={0.8}>
            đang gọi…
          </Chu>
          <circle cx={98} cy={NUT_NGHE.y} r={44} fill="#E5383B" />
          <IcPhone x={98} y={NUT_NGHE.y + 2} s={1.05} c="#FFFFFF" rot={135} />
          <Chu x={98} y={NUT_NGHE.y + 84} s={20} w={600} a="middle" o={0.8}>
            Từ chối
          </Chu>
          <g transform={`translate(${NUT_NGHE.x} ${NUT_NGHE.y}) rotate(${lr})`}>
            <circle r={62 + 6 * Math.sin(t / 3)} fill="#22C55E" opacity={0.22} />
            <circle r={52} fill="#22C55E" />
            <IcPhone x={0} y={0} s={1.25} c="#FFFFFF" />
          </g>
          <Chu x={NUT_NGHE.x} y={NUT_NGHE.y + 84} s={20} w={600} a="middle" o={0.8}>
            Nghe
          </Chu>
        </g>
      ) : (
        <g>
          <AvatarBongHoa x={195} y={258} r={80} />
          <Chu x={195} y={412} s={64} w={800} a="middle">
            Mẹ
          </Chu>
          <text x={195} y={470} textAnchor="middle" fontFamily={MONO} fontSize={42} fill="#7EE2A8">
            {dongHo}
          </text>
          {Array.from({ length: 19 }).map((_, i) => {
            const h = 8 + Math.abs(Math.sin(t / 3.2 + i * 0.7) * Math.sin(t / 5.1 + i * 1.3)) * 46 * (1 - Math.abs(i - 9) / 12);
            return <rect key={i} x={105 + i * 10} y={540 - h / 2} width={6} height={h} rx={3} fill="#7EE2A8" opacity={0.85} />;
          })}
          {[0, 1, 2].map((i) => (
            <circle key={i} cx={95 + i * 100} cy={636} r={34} fill="#FFFFFF" opacity={0.12} />
          ))}
          {/* tắt tiếng, bàn phím, loa */}
          <g fill="none" stroke="#FFFFFF" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" opacity={0.75}>
            <rect x={89} y={618} width={12} height={22} rx={6} />
            <path d="M 83 634 Q 83 647 95 647 Q 107 647 107 634 M 95 647 L 95 654" />
            <path d="M 280 641 L 285 641 L 293 648 L 293 624 L 285 631 L 280 631 Z M 299 630 Q 304 636 299 642 M 304 625 Q 313 636 304 647" />
          </g>
          {[0, 1, 2].map((r) => [0, 1, 2].map((c) => <circle key={`${r}${c}`} cx={183 + c * 12} cy={624 + r * 12} r={3} fill="#FFFFFF" opacity={0.75} />))}
          <circle cx={195} cy={752} r={44} fill="#E5383B" />
          <IcPhone x={195} y={754} s={1.05} c="#FFFFFF" rot={135} />
        </g>
      )}
    </g>
  );
};

// =====================================================================================================
// 16. ManAnh — trình xem ảnh: tấm ảnh viền trắng nghiêng ~3°, children vẽ trong hộp 340 × 460
// =====================================================================================================
export const ManAnh: React.FC<{ t: number; id: string; zoom?: number; cx?: number; cy?: number; children?: React.ReactNode }> = ({ id, zoom = 1, cx = 170, cy = 230, children }) => {
  const { x: hx, y: hy, w: hw, h: hh } = ANH_HOP;
  // zoom quanh điểm (cx, cy) của ảnh, đồng thời kéo điểm đó dần về giữa màn khi zoom lớn
  const px = hx + cx;
  const py = hy + cy;
  const k = 1 - 1 / Math.max(1, zoom);
  const fx = lerp(px, W / 2, k);
  const fy = lerp(py, H / 2, k);
  return (
    <g>
      <defs>
        <clipPath id={`${id}-hop`}>
          <rect x={hx} y={hy} width={hw} height={hh} />
        </clipPath>
        <radialGradient id={`${id}-vig`} cx="0.5" cy="0.5" r="0.72">
          <stop offset="55%" stopColor="#000" stopOpacity={0} />
          <stop offset="100%" stopColor="#000" stopOpacity={0.55} />
        </radialGradient>
        <filter id={`${id}-bong`} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation={12} />
        </filter>
      </defs>
      <rect width={W} height={H} fill="#060608" />
      <g transform={`translate(${fx} ${fy}) scale(${zoom}) translate(${-px} ${-py})`}>
        <g transform={`rotate(-3 ${W / 2} ${H / 2})`}>
          <rect x={hx - 4} y={hy + 2} width={hw + 24} height={hh + 24} fill="#000" opacity={0.7} filter={`url(#${id}-bong)`} />
          <rect x={hx - 12} y={hy - 12} width={hw + 24} height={hh + 24} rx={3} fill="#F7F4EE" />
          <g clipPath={`url(#${id}-hop)`}>
            <rect x={hx} y={hy} width={hw} height={hh} fill="#2A2A30" />
            <g transform={`translate(${hx} ${hy})`}>
              {children ?? (
                <g>
                  <rect width={hw} height={hh} fill="#8FA9C8" />
                  <path d={`M 0 ${hh} L 0 ${hh * 0.66} L 110 ${hh * 0.48} L 190 ${hh * 0.6} L 270 ${hh * 0.44} L ${hw} ${hh * 0.58} L ${hw} ${hh} Z`} fill="#4E6A4C" />
                </g>
              )}
            </g>
            <rect x={hx} y={hy} width={hw} height={hh} fill={`url(#${id}-vig)`} />
          </g>
        </g>
      </g>
      <rect width={W} height={128} fill="#000" opacity={0.35} />
      <DienThoaiTrangThai />
      <IcBack x={30} y={96} c="#FFFFFF" />
      {[0, 1, 2].map((i) => (
        <circle key={i} cx={340 + i * 10} cy={96} r={3} fill="#FFFFFF" />
      ))}
      <rect y={760} width={W} height={84} fill="#000" opacity={0.35} />
      <g stroke="#FFFFFF" strokeWidth={3} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={0.85}>
        <path d="M 60 800 L 60 778 M 50 786 L 60 776 L 70 786 M 48 790 L 48 808 L 72 808 L 72 790" />
        <path d="M 330 784 L 350 784 M 334 784 L 336 810 L 344 810 L 346 784 M 338 784 L 338 778 L 342 778 L 342 784" />
      </g>
      <path transform="translate(195 795) scale(1.25)" d={TIM_D} fill="none" stroke="#FFFFFF" strokeWidth={2.4} opacity={0.85} />
    </g>
  );
};
