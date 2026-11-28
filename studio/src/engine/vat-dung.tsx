import React from 'react';
import { clamp, lerp, rnd, easeInOut } from './anim';
import { FONT } from './fonts';
import { LOOKS, Look, Pose, joints, toWorld } from './rig';

/**
 * ĐẠO CỤ cho demo «bán mật ong giả cho mẹ»: chai mật, tem, thùng carton, phong bì, tờ giấy, bếp trọ, cánh tay vào cảnh insert.
 *
 * Phong cách (như props.tsx): màu phẳng, mặt tối phía xa nguồn sáng (nguồn sáng ở BÊN PHẢI, khớp filter rimR), một nét
 * viền sáng ấm ở cạnh phải, bóng tiếp đất lệch sang trái. Vật tối hơn mặt nhân vật một bậc. Mọi thứ là hàm thuần của
 * props (và `t` nếu có): không Math.random, không state; rải bằng rnd(seed, i). Id clip: đạo cụ có hình đổi theo prop
 * (tem, bong, ...) ghép `id` với giá trị prop, nên chỉ hai vật cùng tham số mới chung id (nội dung y hệt, vô hại).
 * Vẫn nên truyền `id` riêng cho mỗi chai trong một khung.
 *
 * QUY CÁCH CHAI CHUẨN (mọi đạo cụ khác đo theo nó):
 *   CHAI_H = 120 đơn vị (đáy tới đỉnh nắp), CHAI_W = 52 (thân). (x, y) = ĐÁY GIỮA chai. s = 1: chai 500 ml cạnh người
 *   que scale 1 (người cao 378, chai ≈ 1/3 thân). Insert / macro: s 3–5 (chai cao 360–600 px), chữ nhãn đọc rõ.
 *   Nhãn cũ chiếm y −66..−15, tem dán đè y −69,5..−11,5, rộng hết thân, nên tem = 1 che kín nhãn cũ.
 *   THUNG: dài 292 × rộng 122 × cao 132, vừa 10 chai (5 × 2) đứng sát nhau.
 *
 * GẮN CHAI VÀO TAY NHÂN VẬT (traps.md «Lands and catches»): găng tay nằm ~12 đơn vị quá cổ tay theo hướng cẳng tay,
 * nên lấy tâm lòng bàn tay bằng longBanTay (dựng trên toWorld(pose, joints(pose).armR.end)):
 *   const p = longBanTay(pose, 'R');                  // 'L' cho tay trái
 *   <Chai x={p.x} y={p.y + 6 * pose.scale} s={pose.scale} nen={0} id="cam1" />   // vẽ TRƯỚC <Hero/>: găng nắm sát dưới nhãn
 *
 * API (mặc định trong ngoặc):
 *   Chai({x,y,s=1,rot=0,loai='mat'|'xiro',nhan='matRung'|'xiRo'|'khong',tem=0,venh=0,bong=0,toi=0,nen=1,nap=true,id})
 *       tem 0..1: tem «MẬT RỪNG NGUYÊN CHẤT – HÀNG QUÊ» dán dần từ mép trên xuống (phần chưa dính chìa ra, co ngắn);
 *       venh 0..1: góc dưới trái tem vênh, hở khe tối.
 *       bong 0..1: tem nâu bị cậy từ GÓC DƯỚI TRÁI, đường gấp chéo 45° tiến dần lên phải. Vạt bong cong lật về phía
 *         người xem, thấy MẶT SAU giấy (trắng ngà, viền nâu), đổ bóng xuống chai; phần còn dính giữ mặt in nâu; chỗ đã bong
 *         lộ nhãn cũ cùng vết keo, xơ giấy dọc mép. 0,3: lộ góc dưới nhãn cũ (chưa tới «XI-RÔ»); 0,5–0,6: lộ «XI-» một phần;
 *         1: lộ trọn «XI-RÔ MẬT ONG», còn một góc tem dính trên phải dưới vạt lật. Dùng với tem = 1 (thường kèm venh trước đó).
 *       tem = 1, bong = 0: không lộ chữ nào của nhãn cũ. toi 0..1 phủ tối (chai ở xa). nen: bóng tiếp đất (0 khi cầm tay).
 *       vd: <Chai x={960} y={960} s={4} loai="xiro" nhan="xiRo" tem={1} venh={0.8} id="s12" />
 *           <Chai x={960} y={960} s={4.6} loai="xiro" nhan="xiRo" tem={1} bong={kf(t, [[21, 0], [40, 1]])} id="s58" />
 *   dinhTemBong(bong, venh=0) — đỉnh vạt tem (góc đang bị cậy) toạ độ cục bộ Chai, chưa nhân s: đặt đầu ngón tay cậy ở
 *       { x: x + p.x * s, y: y + p.y * s }. Khớp đúng hình bong mới (shot tự tính theo công thức cũ sẽ lệch).
 *   ChaiNghieng({x,y,s=1,goc=125,dong=1,dai=170,t=0,loai='mat',nhan='matRung',id}) — (x,y) = miệng chai; sợi mật dài dai·dong.
 *   Thung({x,y,s=1,rot=0,goc='tren'|'xien',dan=0,chu='',mo=0,id}) — 'tren': (x,y) tâm; 'xien': (x,y) đáy giữa mặt trước.
 *       dan 0..1 băng keo chạy dọc khe nắp; chu chữ bút lông (trên nắp ở 'tren', mặt trước ở 'xien'); mo 0..1 mở nắp.
 *       vd: <Thung x={960} y={540} s={2.4} dan={0.5} chu="MẸ – 30" />
 *   ThungMoChai({x,y,s=1,n=10,loai='mat',rot=0}) — thùng mở nhìn từ trên, n chai (≤ 10) đứng sát, thấy nắp tròn.
 *   XepChai({x,y,s=1,n,loai='xiro'}) — chai đã dán tem, 5 hàng × 10; (x,y) = đáy giữa hàng sau cùng; chai mới vào hàng trước.
 *   BangKeo({x,y,s=1,rot=0,keo=0}) — cuộn băng keo, keo 0..1 đoạn băng đang kéo ra.
 *   PhongBi({x,y,s=1,rot=0,day=0,chu='TRỌ 1.800.000'}) — phong bì dán băng giấy ghi tay; day 0 xẹp, 1 dày tiền lố mép.
 *   ToGiay({x,y,s=1,rot=0,gach=0}) — giấy ô li viết bút bi; gach 0..1 gạch chân «260k» hai nét rồi khoanh tròn.
 *   ButBi({x,y,s=1,rot=0}) — (x,y) = ngòi, thân theo +x trước khi xoay.
 *   GoiMi({x,y,s=1,rot=0,xe=0}) — gói mì cam đỏ không nhãn hiệu, xe 0..1 xé mép trên. GoiGiaVi({x,y,s,rot}) gói bột nhỏ.
 *   BatSu({x,y,s=1,goc='xien'|'tren'}) — bát sứ trống. BatPho({x,y,s=1,nguoi=0,t=0,id}) — 0 nóng bốc khói; 1 nguội bỏ dở:
 *       nước đục sẫm tụt mức (lộ ngấn), váng mỡ trắng loang mảng, bánh phở trương nhô lên và vắt qua miệng bát, rau úa, không khói.
 *   AmSieuToc({x,y,s=1,den=0,hoi=0,t=0}) — đèn báo đỏ khi den=1, hơi ở vòi. DuaMuong({x,y,s=1,rot=0}) — đũa + thìa sứ (nhìn trên).
 *   CocNuoc({x,y,s=1,t=0,giotT,loai='mat'}) — giotT = frame kể từ lúc giọt mật chạm nước (âm: còn rơi phía trên; bỏ trống: không giọt);
 *       giọt xuyên mặt nước, chìm thành giọt tròn (~46 frame) rồi nằm đáy, không loang; gợn mặt nước ~30 frame.
 *   HuMamTom({x,y,s=1}) — hũ mắm tôm nắp trắng, nhãn trống.
 *   MiengTem({x,y,s=1,rot=0,venh=0,id}) — tem rời, (x,y) = tâm. GocTem({x,y,s=1,venh=0,t=0,id,loai='xiro'}) — cận góc tem ×10,
 *       (x,y) = góc dưới trái tem; tự vẽ nền thân chai kín khung quanh đó.
 *   CanhTay({tu,x,y,rot=0,s=1,kieu='mo',look=LOOKS.ban,nho=false,lop='ca',lat=false,cong=0.25,om=110}) — tay vào cảnh insert từ mép
 *       tu ('trai'|'phai'|'tren'|'duoi') tới lòng bàn tay ở (x,y) (toạ độ màn hình 1920×1080, đừng bọc trong scale lớn).
 *       kieu 'mo' xoè | 'chi' chỉ/cậy | 'nam' nắm | 'cam' ôm vật | 'ngon' chìa ngón cái. Ôm vật ('cam', om = bề rộng vật px,
 *       (x,y) ở mép vật phía tay vào): <CanhTay lop="sau"/> <Vat/> <CanhTay lop="truoc"/>. nho = tay cháu bé (×0,68). Theo traps.md: tay vào từ phía nhân vật đứng ở cảnh kề, và chừa
 *       khoảng trống quanh đường tay vào (vật mảnh nằm dọc đường đó bị đọc nhầm là tay).
 *   NgonCai({x,y,rot=-28,s=1,bam=0,look}) — ngón cái phóng to, (x,y) = đầu ngón; bam 0 lơ lửng → 1 nhấn xuống.
 *   Giot({x,y,t,g=0.8,r=4,mau,san,o}) — giọt rơi từ (x,y), t frame từ lúc rời; chạm san (y sàn) thì toé.
 *   HoiNuoc({x,y,t,o=1,s=1,n=3}) — làn hơi bốc lên từ (x,y).
 */

// ---------- bảng màu ----------
export const VD = {
  vien: '#24160C',
  rim: '#FFB15A',
  nap: '#B8862E',
  napToi: '#7A561A',
  napSang: '#E9C978',
  carton: '#B5854F',
  cartonToi: '#8E6438',
  cartonSang: '#C99A62',
  cartonNap: '#C79A63',
  cartonTrong: '#D6B482',
  keo: '#A86C2C',
  muc: '#22357A',
  giay: '#E3DACA',
  su: '#E2DDD2',
  suToi: '#B3AC9E',
  suXanh: '#3E5C8A',
};
type MauMat = { base: string; toi: string; sau: string; sang: string; op: number };
const MAT: MauMat = { base: '#D9922A', toi: '#A9661C', sau: '#6E3C10', sang: '#F6C566', op: 1 };
const XIRO: MauMat = { base: '#E9C871', toi: '#C9A456', sau: '#9C7A3A', sang: '#FCEAB4', op: 0.9 };
const mauMat = (loai: 'mat' | 'xiro') => (loai === 'xiro' ? XIRO : MAT);

const mix = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return '#' + pa.map((v, i) => Math.round(lerp(v, pb[i], clamp(t))).toString(16).padStart(2, '0')).join('');
};
const f2 = (n: number) => n.toFixed(2);
type V = { x: number; y: number };
const poly = (ps: V[]) => ps.map((p) => `${f2(p.x)},${f2(p.y)}`).join(' ');
const add = (a: V, b: V, k = 1): V => ({ x: a.x + b.x * k, y: a.y + b.y * k });

// ---------- quy cách chai ----------
export const CHAI_H = 120;
export const CHAI_W = 52;
export const THUNG = { dai: 292, rong: 122, cao: 132 };

const THAN = 'M -26 -74 L -26 -6 Q -26 0 -20 1.6 Q 0 4.2 20 1.6 Q 26 0 26 -6 L 26 -74 Q 26 -80.5 21.5 -84.5 Q 13.5 -89.5 13 -94 L 13 -99 L -13 -99 L -13 -94 Q -13.5 -89.5 -21.5 -84.5 Q -26 -80.5 -26 -74 Z';
const LONG = 'M -23.6 -76 L -23.6 -6.5 Q -23.6 -3.4 -18 -2.6 Q 0 -0.6 18 -2.6 Q 23.6 -3.4 23.6 -6.5 L 23.6 -76 Q 23.6 -80.6 19.6 -84 L 16.6 -86.4 L -16.6 -86.4 L -19.6 -84 Q -23.6 -80.6 -23.6 -76 Z';
const LONG_DAY = 'M -23.6 -76 L -23.6 -6.5 Q -23.6 -3.4 -18 -2.6 Q 0 -0.6 18 -2.6 Q 23.6 -3.4 23.6 -6.5 L 23.6 -76 Q 23.6 -80.6 19.6 -84 Q 11.6 -89 11 -93 L 11 -99.5 L -11 -99.5 L -11 -93 Q -11.6 -89 -19.6 -84 Q -23.6 -80.6 -23.6 -76 Z';
const NHAN = { y0: -66, y1: -15 };
const TEM = { y0: -69.5, y1: -11.5 };
const TEM_DAI = 52 + (TEM.y1 - TEM.y0);
const CONG = 1.8; // nhìn hơi từ trên: mép ngang của nhãn võng xuống ở giữa

/** Dải cong quấn quanh thân chai (x0..x1 trong ±26), mép trên y0, mép dưới y1. */
const cung = (x0: number, x1: number, y0: number, y1: number) => {
  const n = 8;
  const top: string[] = [];
  const bot: string[] = [];
  for (let i = 0; i <= n; i++) {
    const x = x0 + ((x1 - x0) * i) / n;
    const c = CONG * (1 - (x / 26) ** 2);
    top.push(`${f2(x)} ${f2(y0 + c)}`);
    bot.push(`${f2(x)} ${f2(y1 + c)}`);
  }
  return `M ${top.join(' L ')} L ${bot.reverse().join(' L ')} Z`;
};
const NHAN_D = cung(-26, 26, NHAN.y0, NHAN.y1);
const TEM_D = cung(-26, 26, TEM.y0, TEM.y1);

/** Bóng hình trụ phủ lên nhãn/tem: tối bên trái, sáng mảnh bên phải. */
const BongTru: React.FC<{ y0: number; y1: number }> = ({ y0, y1 }) => (
  <g>
    <path d={cung(-26, -12, y0, y1)} fill="#000" opacity={0.16} />
    <path d={cung(-26, -19, y0, y1)} fill="#000" opacity={0.18} />
    <path d={cung(12, 16, y0, y1)} fill="#FFF" opacity={0.13} />
    <path d={cung(23, 26, y0, y1)} fill="#000" opacity={0.12} />
  </g>
);

const LucGiac: React.FC<{ x: number; y: number; r: number; fill?: string; stroke?: string; sw?: number }> = ({ x, y, r, fill = 'none', stroke, sw = 0.6 }) => (
  <path
    d={Array.from({ length: 6 })
      .map((_, i) => `${i ? 'L' : 'M'} ${f2(x + Math.cos((i * Math.PI) / 3) * r)} ${f2(y + Math.sin((i * Math.PI) / 3) * r)}`)
      .join(' ') + ' Z'}
    fill={fill}
    stroke={stroke}
    strokeWidth={sw}
  />
);

/** Chữ in trên nhãn: ép đúng bề rộng w để không tràn mép dù font đo khác. */
const Chu: React.FC<{ x?: number; y: number; size: number; w?: number; fill: string; weight?: number; children: string }> = ({ x = 0, y, size, w, fill, weight = 800, children }) => (
  <text x={x} y={y} textAnchor="middle" fontFamily={FONT.title} fontWeight={weight} fontSize={size} fill={fill} textLength={w} lengthAdjust={w ? 'spacingAndGlyphs' : undefined}>
    {children}
  </text>
);

/** Nhãn in «MẬT RỪNG – HÀNG QUÊ» (nâu kem, viền). */
const NhanMatRung: React.FC = () => (
  <g>
    <path d={NHAN_D} fill="#D3B684" />
    <path d={cung(-23.5, 23.5, NHAN.y0 + 2.4, NHAN.y1 - 2.4)} fill="none" stroke="#6B3E1E" strokeWidth={0.9} />
    <path d={cung(-26, 26, NHAN.y0, NHAN.y0 + 0.9)} fill="#6B3E1E" />
    <path d={cung(-26, 26, NHAN.y1 - 0.9, NHAN.y1)} fill="#6B3E1E" />
    <LucGiac x={0} y={-55.5} r={4} fill="#B8782C" stroke="#6B3E1E" sw={0.7} />
    <LucGiac x={0} y={-55.5} r={1.6} fill="#6B3E1E" />
    <Chu y={-38.5} size={12} w={42} fill="#4A2410">MẬT RỪNG</Chu>
    <path d="M -17 -32.6 L 17 -32.6" stroke="#6B3E1E" strokeWidth={0.6} />
    <Chu y={-24.2} size={6.6} w={30} fill="#6B3E1E" weight={700}>HÀNG QUÊ</Chu>
    <path d="M -20.5 -26.3 L -17 -26.3 M 17 -26.3 L 20.5 -26.3" stroke="#6B3E1E" strokeWidth={0.8} />
  </g>
);

/** Nhãn cũ «XI-RÔ MẬT ONG» (nhạt, chữ đen đậm to, dòng nhỏ «hương mật ong»). */
const NhanXiRo: React.FC = () => (
  <g>
    <path d={NHAN_D} fill="#E4DDCB" />
    <path d={cung(-26, 26, NHAN.y0, NHAN.y0 + 3.2)} fill="#C9B98C" />
    <Chu y={-45.5} size={15} w={42} fill="#111111">XI-RÔ</Chu>
    <Chu y={-31.5} size={11.5} w={44} fill="#111111">MẬT ONG</Chu>
    <path d="M -15 -27.2 L 15 -27.2" stroke="#7A7262" strokeWidth={0.5} />
    <Chu y={-20.4} size={5.6} w={27} fill="#4A4438" weight={600}>hương mật ong</Chu>
  </g>
);

/** Mặt in của tem dán «MẬT RỪNG NGUYÊN CHẤT – HÀNG QUÊ» (nâu sẫm, chữ kem, viền vàng). */
const TemMat: React.FC = () => (
  <g>
    <path d={TEM_D} fill="#4A2A14" />
    <path d={cung(-23.8, 23.8, TEM.y0 + 2.2, TEM.y1 - 2.2)} fill="none" stroke="#C9A04A" strokeWidth={0.9} />
    <path d={cung(-22.4, 22.4, TEM.y0 + 3.4, TEM.y1 - 3.4)} fill="none" stroke="#C9A04A" strokeWidth={0.35} />
    <LucGiac x={-5} y={-59.3} r={3} fill="#C9A04A" />
    <LucGiac x={0.2} y={-62.3} r={3} fill="#C9A04A" />
    <LucGiac x={5.4} y={-59.3} r={3} fill="#C9A04A" />
    <Chu y={-42.5} size={12.6} w={42} fill="#F1E2BE">MẬT RỪNG</Chu>
    <Chu y={-32.2} size={7.4} w={38} fill="#E2B85A">NGUYÊN CHẤT</Chu>
    <path d="M -15 -27.6 L 15 -27.6" stroke="#C9A04A" strokeWidth={0.5} />
    <Chu y={-19.6} size={6.2} w={28} fill="#F1E2BE" weight={700}>HÀNG QUÊ</Chu>
    <path d="M -19.5 -21.6 L -16.4 -21.6 M 16.4 -21.6 L 19.5 -21.6" stroke="#F1E2BE" strokeWidth={0.7} />
  </g>
);
/** Mặt sau tem: giấy trắng ngà đục, thớ giấy mờ, viền nâu (mực in thấm mép) và khung in hằn nhạt. */
const TemLung: React.FC = () => (
  <g>
    <path d={TEM_D} fill="#EEE3C8" />
    {Array.from({ length: 9 }).map((_, i) => (
      <path key={i} d={`M ${f2(-22 + rnd(301, i) * 40)} ${f2(-66 + rnd(302, i) * 50)} l ${f2(3 + rnd(303, i) * 5)} ${f2(-1 + rnd(304, i) * 2)}`} stroke="#B8A27A" strokeWidth={0.5} opacity={0.4} strokeLinecap="round" />
    ))}
    <path d={cung(-23.8, 23.8, TEM.y0 + 2.2, TEM.y1 - 2.2)} fill="none" stroke="#B89A6A" strokeWidth={0.6} opacity={0.45} />
    <path d={`${TEM_D} ${cung(-24.2, 24.2, TEM.y0 + 1.8, TEM.y1 - 1.8)}`} fill="#6B4524" fillRule="evenodd" />
  </g>
);

/**
 * Độ bong → cạnh L của tam giác góc đã bong (đường gấp x − y = L + cx − cy, chéo 45°). Đi nhanh lúc đầu (mũ 0,8):
 * bong 0,3 lộ góc dưới nhãn cũ (chưa tới «XI-RÔ»), 0,5 lộ phần dưới chữ «XI», 1 lộ trọn «XI-RÔ» (còn một tam giác
 * tem dính ở góc trên phải, nằm dưới vạt lật).
 */
const bongCanh = (bong: number, dai: number) => 0.86 * dai * Math.pow(clamp(bong), 0.8);
/** Hệ số co của vạt lật về phía đường gấp: vạt càng to càng cong vồng ra trước, trông càng ngắn. */
const bongCo = (bong: number) => (1 - (0.42 - 0.12 * clamp(bong))) / 2;

/**
 * Đỉnh vạt tem (góc dưới trái tem lúc chưa bong) theo bong / venh, toạ độ cục bộ của Chai (đáy giữa = 0, chưa nhân s):
 * chỗ đặt đầu ngón tay cậy tem. Thế giới: { x: x + p.x * s, y: y + p.y * s } (chai không xoay).
 */
export const dinhTemBong = (bong: number, venh = 0) => {
  const cx = -26;
  const cy = TEM.y1;
  if (bong <= 0.005) return { x: cx - 1.6 * clamp(venh), y: cy + 1.3 * clamp(venh) };
  const k = (1 - bongCo(bong)) * bongCanh(bong, TEM_DAI);
  return { x: cx + k, y: cy - k };
};

/**
 * Lớp tem có thể vênh / bong ở góc dưới trái (cx, cy). Đường gấp cắt tam giác góc với cạnh L. Dùng chung cho Chai,
 * MiengTem, GocTem. `children` = mặt in, `lung` = mặt sau (khi lật), `vienD` = viền tem.
 */
const TemLop: React.FC<{ id: string; venh: number; bong: number; cx: number; cy: number; dai: number; children: React.ReactNode; lung: React.ReactNode; vienD: string }> = ({
  id, venh, bong, cx, cy, dai, children, lung, vienD,
}) => {
  const L = bong > 0.005 ? bongCanh(bong, dai) : venh * 0.17 * dai;
  if (L < 0.05) return <g>{children}</g>;
  const K = L + cx - cy; // đường gấp: x − y = K
  const B = dai * 8;
  const giu = `${f2(K - B)},${f2(-B)} ${f2(K + B)},${f2(B)} ${f2(K + B)},${f2(-B)}`;
  const bo = `${f2(K - B)},${f2(-B)} ${f2(K + B)},${f2(B)} ${f2(K - B)},${f2(B)}`;
  const cid = `${id}-tl${Math.round(L * 100)}`;
  const g1 = { x: cx, y: cy - L };
  const g2 = { x: cx + L, y: cy };
  const fold = `M ${f2(g1.x)} ${f2(g1.y)} L ${f2(g2.x)} ${f2(g2.y)}`;
  const defs = (
    <defs>
      <clipPath id={`${cid}g`}><polygon points={giu} /></clipPath>
      <clipPath id={`${cid}b`}><polygon points={bo} /></clipPath>
      <clipPath id={`${cid}v`}><path d={vienD} /></clipPath>
    </defs>
  );
  if (bong > 0.005) {
    // Vạt tem bị cậy từ góc dưới trái: lật qua đường gấp, (x, y) → (y + e, x + f), rồi co về phía đường gấp (vạt cong
    // chìa ra phía người xem nên trông ngắn lại). Người xem thấy MẶT SAU vạt (giấy ngà, viền nâu); phần còn dính giữ mặt
    // in nâu; dưới chỗ đã bong là nhãn cũ cùng vết keo, xơ giấy sót lại dọc mép bong.
    const e = cx + L - cy;
    const f = cy - L - cx;
    const c1 = bongCo(bong);
    const lat = `matrix(${f2(1 - c1)} ${f2(c1)} ${f2(c1)} ${f2(1 - c1)} ${f2(c1 * K)} ${f2(-c1 * K)}) matrix(0 1 1 0 ${f2(e)} ${f2(f)})`;
    const m = { x: (g1.x + g2.x) / 2, y: (g1.y + g2.y) / 2 };
    const xo = Array.from({ length: 7 }).map((_, i) => {
      const k = (i + 0.5 + (rnd(311, i) - 0.5) * 0.6) / 7;
      const r = 0.9 + rnd(312, i) * 1.8;
      return { x: g1.x + (g2.x - g1.x) * k - 0.7 - r * 0.4, y: g1.y + (g2.y - g1.y) * k + 0.7 + r * 0.4, r };
    });
    return (
      <g>
        {defs}
        <defs>
          <linearGradient id={`${cid}s`} gradientUnits="userSpaceOnUse" x1={f2(cx)} y1={f2(cy)} x2={f2(m.x)} y2={f2(m.y)}>
            <stop offset="0%" stopColor="#FFFFFF" stopOpacity={0.3} />
            <stop offset="45%" stopColor="#000000" stopOpacity={0.05} />
            <stop offset="76%" stopColor="#3A2410" stopOpacity={0.24} />
            <stop offset="89%" stopColor="#FFF8E6" stopOpacity={0.75} />
            <stop offset="100%" stopColor="#4A2A12" stopOpacity={0.65} />
          </linearGradient>
        </defs>
        {/* phần tem còn dính: mặt in nâu */}
        <g clipPath={`url(#${cid}g)`}>{children}</g>
        <g clipPath={`url(#${cid}v)`}>
          {/* vết keo và xơ giấy sót lại trên nhãn cũ, sát mép bong */}
          <g clipPath={`url(#${cid}b)`}>
            <path d={`M ${f2(g1.x - 3)} ${f2(g1.y + 3)} L ${f2(g2.x - 3)} ${f2(g2.y + 3)}`} stroke="#C9B48A" strokeWidth={3.4} opacity={0.35} strokeLinecap="round" />
            {xo.map((p, i) => (
              <ellipse key={i} cx={f2(p.x)} cy={f2(p.y)} rx={f2(p.r)} ry={f2(p.r * 0.55)} transform={`rotate(-45 ${f2(p.x)} ${f2(p.y)})`} fill="#F4ECD8" opacity={0.85} />
            ))}
          </g>
          {/* bóng vạt tem đổ xuống thân chai */}
          <g filter="url(#blur3)" opacity={0.55}>
            <g transform={`translate(-2.6 3.6) ${lat}`}>
              <g clipPath={`url(#${cid}b)`}><path d={vienD} fill="#1A0C04" /></g>
            </g>
          </g>
          <path d={`M ${f2(g1.x - 0.6)} ${f2(g1.y + 0.6)} L ${f2(g2.x - 0.6)} ${f2(g2.y + 0.6)}`} stroke="#000" strokeWidth={1.1} opacity={0.5} />
        </g>
        {/* vạt tem lật: mặt sau giấy ngà, viền nâu, cong (sáng ở chỗ uốn, tối ở nếp gấp) */}
        <g transform={lat}>
          <g clipPath={`url(#${cid}b)`}>
            {lung}
            <path d={vienD} fill={`url(#${cid}s)`} />
            <path d={vienD} fill="none" stroke="#2E1A0A" strokeWidth={0.9} />
          </g>
        </g>
        <g clipPath={`url(#${cid}v)`}>
          <path d={fold} stroke="#FFF4DA" strokeWidth={0.7} opacity={0.7} strokeLinecap="round" />
        </g>
      </g>
    );
  }
  // vênh: góc nhấc khỏi thân, phồng về phía người xem, hở khe tối
  const mx = (g1.x + g2.x) / 2;
  const my = (g1.y + g2.y) / 2;
  const k = 1 + 0.07 * venh;
  return (
    <g>
      {defs}
      <g clipPath={`url(#${cid}g)`}>{children}</g>
      <g clipPath={`url(#${cid}b)`}>
        <path d={vienD} fill="#000" opacity={0.55} />
      </g>
      <g filter="url(#blur3)" opacity={0.5 * venh}>
        <g transform={`translate(${f2(-3.4 * venh)} ${f2(3.4 * venh)}) translate(${f2(mx)} ${f2(my)}) rotate(${f2(-5 * venh)}) scale(${f2(k)}) translate(${f2(-mx)} ${f2(-my)})`}>
          <g clipPath={`url(#${cid}b)`}><path d={vienD} fill="#000" /></g>
        </g>
      </g>
      <g transform={`translate(${f2(-1.6 * venh)} ${f2(1.3 * venh)}) translate(${f2(mx)} ${f2(my)}) rotate(${f2(-5 * venh)}) scale(${f2(k)}) translate(${f2(-mx)} ${f2(-my)})`}>
        <g clipPath={`url(#${cid}b)`}>
          {children}
          <path d={vienD} fill="#FFE9C0" opacity={0.2 * venh} />
          <path d={vienD} fill="none" stroke="#F6EAD0" strokeWidth={0.9} />
        </g>
      </g>
      <path d={fold} stroke="#000" strokeWidth={0.8} opacity={0.45} />
    </g>
  );
};

export type NhanChai = 'matRung' | 'xiRo' | 'khong';
export type ChaiProps = {
  x: number;
  y: number;
  s?: number;
  rot?: number;
  loai?: 'mat' | 'xiro';
  nhan?: NhanChai;
  /** 0..1 tem dán đè, dán dần từ mép trên xuống */
  tem?: number;
  /** 0..1 góc dưới trái tem vênh */
  venh?: number;
  /** 0..1 tem bị cậy bong, lộ nhãn cũ */
  bong?: number;
  /** 0..1 phủ tối (hàng xa) */
  toi?: number;
  /** độ đậm bóng tiếp đất (0 khi cầm trên tay) */
  nen?: number;
  nap?: boolean;
  id?: string;
  /** nội bộ: mật đầy tới miệng (chai nghiêng đang rót) */
  dayCo?: boolean;
};

/** Thân chai ở toạ độ cục bộ, đáy giữa = (0, 0). */
const ThanChai: React.FC<Omit<ChaiProps, 'x' | 'y' | 's' | 'rot'>> = ({ loai = 'mat', nhan = 'matRung', tem = 0, venh = 0, bong = 0, toi = 0, nen = 1, nap = true, id = 'chai', dayCo = false }) => {
  const M = mauMat(loai);
  const tid = `${id}-${loai}${nhan}${Math.round(tem * 100)}`;
  const temDan = clamp(tem);
  const ys = TEM.y0 + (TEM.y1 - TEM.y0) * temDan; // mép đã dính
  const co = 0.42 + 0.4 * temDan; // phần chưa dính chìa ra phía người xem nên trông ngắn lại
  const nhanCu = nhan === 'matRung' ? <NhanMatRung /> : nhan === 'xiRo' ? <NhanXiRo /> : null;
  const longD = dayCo ? LONG_DAY : LONG;
  const clipId = `${id}-cl${dayCo ? 'd' : ''}`;
  return (
    <g>
      <defs>
        <clipPath id={clipId}><path d={longD} /></clipPath>
      </defs>
      {nen > 0 ? (
        <g>
          <ellipse cx={-9} cy={1.8} rx={36} ry={6} fill="#000" opacity={0.3 * nen} />
          <ellipse cx={-3} cy={1.2} rx={25} ry={3.6} fill="#000" opacity={0.35 * nen} />
          <ellipse cx={-13} cy={2.6} rx={10} ry={2} fill={M.sang} opacity={0.18 * nen} />
        </g>
      ) : null}
      {/* thuỷ tinh rỗng (vai, cổ), rồi mật bên trong */}
      <path d={THAN} fill="#2E3B3D" opacity={0.42} />
      <g opacity={M.op}>
        <path d={longD} fill={M.base} />
        <g clipPath={`url(#${clipId})`}>
          <rect x={-24} y={-100} width={15} height={100} fill={M.toi} opacity={0.55} />
          <rect x={-24} y={-100} width={6} height={100} fill={M.sau} opacity={0.5} />
          <rect x={18} y={-100} width={6} height={100} fill={M.sau} opacity={0.35} />
        </g>
        <ellipse cx={2} cy={-8} rx={16} ry={5} fill={M.sang} opacity={0.3} />
        {dayCo ? null : (
          <g>
            <path d="M -16.6 -86.4 L 16.6 -86.4 L 22 -78 L -22 -78 Z" fill={M.sang} opacity={0.22} />
            <ellipse cx={0} cy={-86.2} rx={16.4} ry={1.7} fill={M.sang} opacity={0.75} />
          </g>
        )}
        {[0, 1, 2, 3, 4].map((i) => (
          <circle key={i} cx={-12 + rnd(7, i) * 26} cy={-84 + rnd(8, i) * (dayCo ? 70 : 9)} r={0.5 + rnd(9, i) * 0.7} fill="#FFF8E0" opacity={0.6} />
        ))}
      </g>
      {/* phản chiếu trên thuỷ tinh (sáng từ phải) */}
      <path d="M 15.5 -78 Q 17.6 -79 19.6 -77 L 19.6 -9 Q 17.6 -7 15.5 -8 Z" fill="#FFFFFF" opacity={0.5} />
      <rect x={21} y={-74} width={1.2} height={64} fill="#FFFFFF" opacity={0.32} />
      <rect x={-21.6} y={-72} width={1.2} height={60} fill="#FFFFFF" opacity={0.16} />
      <path d="M 13.8 -89 Q 20.5 -85 22.6 -78.5" stroke="#FFFFFF" strokeWidth={1.7} fill="none" opacity={0.6} strokeLinecap="round" />
      <path d="M -11.6 -95 L -11.6 -90" stroke="#FFFFFF" strokeWidth={1} opacity={0.3} strokeLinecap="round" />
      <path d="M -19 -1.4 Q 0 1.8 19 -1.4" stroke={M.sang} strokeWidth={1.3} fill="none" opacity={0.55} />
      {/* nhãn cũ */}
      {nhanCu ? (
        <g>
          {nhanCu}
          <BongTru y0={NHAN.y0} y1={NHAN.y1} />
        </g>
      ) : null}
      {/* tem dán đè */}
      {temDan > 0.001 ? (
        temDan < 0.999 ? (
          <g>
            <defs>
              <clipPath id={`${tid}t`}><rect x={-40} y={-120} width={80} height={ys + 120} /></clipPath>
              <clipPath id={`${tid}d`}><rect x={-40} y={ys} width={80} height={40} /></clipPath>
            </defs>
            <g clipPath={`url(#${tid}t)`}>
              <TemMat />
              <BongTru y0={TEM.y0} y1={TEM.y1} />
            </g>
            <rect x={-26} y={ys + (TEM.y1 - ys) * co} width={52} height={3.5} fill="#000" opacity={0.3} />
            <g transform={`translate(0 ${f2(ys + 0.8)}) scale(1 ${f2(co)}) translate(0 ${f2(-ys)})`}>
              <g clipPath={`url(#${tid}d)`}>
                <TemMat />
                <path d={TEM_D} fill="#FFF" opacity={0.1} />
              </g>
            </g>
            <path d={`M -26 ${f2(ys)} L 26 ${f2(ys)}`} stroke="#000" strokeWidth={0.5} opacity={0.35} />
          </g>
        ) : (
          <TemLop id={tid} venh={clamp(venh)} bong={clamp(bong)} cx={-26} cy={TEM.y1} dai={TEM_DAI} vienD={TEM_D} lung={<TemLung />}>
            <TemMat />
            <BongTru y0={TEM.y0} y1={TEM.y1} />
          </TemLop>
        )
      ) : null}
      {/* nắp xoay vàng đồng, hoặc miệng chai */}
      <rect x={-14.6} y={-101.2} width={29.2} height={2.6} rx={1} fill="#9FB2B0" opacity={0.75} />
      {nap ? (
        <g>
          <rect x={-15.6} y={-120} width={31.2} height={19.4} rx={1.8} fill={VD.nap} />
          <rect x={-15.6} y={-120} width={8.6} height={19.4} rx={1.8} fill={VD.napToi} opacity={0.7} />
          {Array.from({ length: 14 }).map((_, i) => (
            <path key={i} d={`M ${f2(-13.6 + i * 2.1)} -117.6 L ${f2(-13.6 + i * 2.1)} -102.6`} stroke={VD.napToi} strokeWidth={0.55} opacity={0.55} />
          ))}
          <rect x={6} y={-119} width={3.2} height={17.4} fill={VD.napSang} opacity={0.85} />
          <rect x={11.2} y={-119} width={1.2} height={17.4} fill={VD.napSang} opacity={0.5} />
          <ellipse cx={0} cy={-120} rx={15.6} ry={2.3} fill={VD.napSang} />
          <ellipse cx={-3} cy={-120.2} rx={9} ry={1.1} fill="#FFF3C8" opacity={0.6} />
          <path d="M -15.6 -101.6 L 15.6 -101.6" stroke={VD.napToi} strokeWidth={0.9} />
          <path d="M 15.6 -119.4 L 15.6 -101.4" stroke={VD.rim} strokeWidth={1.1} />
        </g>
      ) : (
        <g>
          <rect x={-13} y={-104} width={26} height={5} fill="#7E9493" opacity={0.6} />
          <ellipse cx={0} cy={-104} rx={13} ry={2.2} fill={dayCo ? M.toi : '#1A2224'} stroke="#C9D8D6" strokeWidth={0.8} />
        </g>
      )}
      {/* viền + viền sáng ấm phía phải */}
      <path d={THAN} fill="none" stroke={VD.vien} strokeWidth={1.2} opacity={0.75} />
      <path d="M 21.5 -84.5 Q 26 -80.5 26 -74 L 26 -6 Q 26 0 20 1.6" fill="none" stroke={VD.rim} strokeWidth={1.3} opacity={0.9} />
      {toi > 0 ? (
        <g opacity={toi}>
          <path d={THAN} fill="#0B0710" />
          {nap ? <rect x={-15.6} y={-121.5} width={31.2} height={21} rx={1.8} fill="#0B0710" /> : null}
        </g>
      ) : null}
    </g>
  );
};

/** Tâm lòng bàn tay (găng) của nhân vật, toạ độ thế giới: cổ tay + 12 đơn vị theo hướng cẳng tay. */
export const longBanTay = (pose: Pose, ben: 'L' | 'R' = 'R') => {
  const a = joints(pose)[ben === 'R' ? 'armR' : 'armL'];
  const dx = a.end.x - a.mid.x;
  const dy = a.end.y - a.mid.y;
  const l = Math.hypot(dx, dy) || 1;
  return toWorld(pose, { x: a.end.x + (dx / l) * 12, y: a.end.y + (dy / l) * 12 });
};

/** Chai thuỷ tinh 500 ml nắp xoay vàng đồng; (x, y) = đáy giữa. */
export const Chai: React.FC<ChaiProps> = ({ x, y, s = 1, rot = 0, ...p }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <ThanChai {...p} />
  </g>
);

// ---------- chai nghiêng rót sợi mật ----------
/** Chai mật nghiêng, không nắp, rót một sợi mật mảnh. (x, y) = miệng chai; goc độ nghiêng (90 nằm ngang, miệng sang phải). */
export const ChaiNghieng: React.FC<{ x: number; y: number; s?: number; goc?: number; dong?: number; dai?: number; t?: number; loai?: 'mat' | 'xiro'; nhan?: NhanChai; id?: string }> = ({
  x, y, s = 1, goc = 125, dong = 1, dai = 170, t = 0, loai = 'mat', nhan = 'matRung', id = 'chaiNg',
}) => {
  const M = mauMat(loai);
  const r = (goc * Math.PI) / 180;
  const d = { x: Math.sin(r), y: -Math.cos(r) }; // hướng miệng chai
  const len = dai * clamp(dong);
  const sway = Math.sin(t / 6) * 1.2;
  const P0 = { x: d.x * 1.5, y: d.y * 1.5 };
  const P1 = { x: d.x * 9, y: d.y * 9 };
  const P2 = { x: d.x * 12, y: Math.min(len, 28) };
  const P3 = { x: d.x * 12 + sway, y: Math.max(16, len) };
  const pt = (u: number) => {
    const a = (1 - u) ** 3, b = 3 * (1 - u) ** 2 * u, c = 3 * (1 - u) * u * u, e = u ** 3;
    return { x: a * P0.x + b * P1.x + c * P2.x + e * P3.x, y: a * P0.y + b * P1.y + c * P2.y + e * P3.y };
  };
  const N = 28;
  const Ls: string[] = [];
  const Rs: string[] = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N;
    const p = pt(u);
    const q = pt(Math.min(1, u + 0.01));
    const p0 = pt(Math.max(0, u - 0.01));
    const tx = q.x - p0.x;
    const ty = q.y - p0.y;
    const tl = Math.hypot(tx, ty) || 1;
    const w = lerp(3.6, 1.1, Math.sqrt(u)) / 2;
    Ls.push(`${f2(p.x - (ty / tl) * w)} ${f2(p.y + (tx / tl) * w)}`);
    Rs.push(`${f2(p.x + (ty / tl) * w)} ${f2(p.y - (tx / tl) * w)}`);
  }
  const soi = `M ${Ls.join(' L ')} L ${Rs.reverse().join(' L ')} Z`;
  const end = pt(1);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {len > 0.5 ? (
        <g>
          <path d={soi} fill={M.base} />
          <path d={`M ${f2(P0.x)} ${f2(P0.y)} C ${f2(P1.x + 0.8)} ${f2(P1.y)} ${f2(P2.x + 0.6)} ${f2(P2.y)} ${f2(P3.x + 0.4)} ${f2(P3.y)}`} stroke={M.sang} strokeWidth={0.6} fill="none" opacity={0.8} />
          {dong < 1 ? <ellipse cx={end.x} cy={end.y + 0.6} rx={1.3} ry={1.9} fill={M.base} /> : null}
        </g>
      ) : null}
      <g transform={`rotate(${goc}) translate(0 104)`}>
        <ThanChai loai={loai} nhan={nhan} nap={false} nen={0} id={id} dayCo />
      </g>
    </g>
  );
};

// ---------- tem rời ----------
/** Miếng tem rời đang đưa xuống dán; (x, y) = tâm tem, venh 0..1 góc dưới trái cong lên. */
export const MiengTem: React.FC<{ x: number; y: number; s?: number; rot?: number; venh?: number; id?: string }> = ({ x, y, s = 1, rot = 0, venh = 0, id = 'miengTem' }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s}) translate(0 ${-(TEM.y0 + TEM.y1) / 2})`}>
    <path d={TEM_D} fill="#000" opacity={0.28} transform="translate(-3 4)" />
    <TemLop id={id} venh={clamp(venh)} bong={0} cx={-26} cy={TEM.y1} dai={TEM_DAI} vienD={TEM_D} lung={<TemLung />}>
      <TemMat />
      <path d={cung(12, 18, TEM.y0, TEM.y1)} fill="#FFF" opacity={0.1} />
    </TemLop>
  </g>
);

/** Cận góc tem vênh (phóng ×10 so với chai), (x, y) = góc dưới trái tem. Tự vẽ nền thân chai kín khung quanh đó. */
export const GocTem: React.FC<{ x: number; y: number; s?: number; venh?: number; t?: number; id?: string; loai?: 'mat' | 'xiro' }> = ({ x, y, s = 1, venh = 0, t = 0, id = 'gocTem', loai = 'xiro' }) => {
  const M = mauMat(loai);
  const v = clamp(venh);
  const sheen = Math.sin(t / 20) * 6;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {/* thân chai: mật sau thuỷ tinh, dải phản chiếu dọc */}
      <rect x={-1400} y={-1000} width={2800} height={2000} fill={M.toi} />
      <rect x={-1400} y={-1000} width={1100} height={2000} fill={M.sau} opacity={0.45} />
      <rect x={-300} y={-1000} width={420} height={2000} fill={M.base} opacity={0.75} />
      <rect x={640 + sheen} y={-1000} width={70} height={2000} fill="#FFFFFF" opacity={0.32} />
      <rect x={760 + sheen} y={-1000} width={18} height={2000} fill="#FFFFFF" opacity={0.22} />
      {Array.from({ length: 9 }).map((_, i) => (
        <circle key={i} cx={-900 + rnd(31, i) * 1600} cy={200 + rnd(32, i) * 500} r={4 + rnd(33, i) * 9} fill="#FFF6DC" opacity={0.35} />
      ))}
      {/* nhãn cũ (trơn, không chữ) thụt vào trong tem 30 đơn vị: chỉ thấy khi góc vênh */}
      <rect x={30} y={-550} width={460} height={520} fill="#E4DDCB" />
      <rect x={30} y={-550} width={460} height={520} fill="#000" opacity={0.18} />
      <g transform={`scale(10) translate(26 ${-TEM.y1})`}>
        <TemLop id={id} venh={v} bong={0} cx={-26} cy={TEM.y1} dai={TEM_DAI} vienD={TEM_D} lung={<TemLung />}>
          <TemMat />
          <path d={cung(-26, -18, TEM.y0, TEM.y1)} fill="#000" opacity={0.15} />
        </TemLop>
      </g>
    </g>
  );
};

// ---------- thùng carton ----------
/** Dấu in trên thùng: hai mũi tên lên + ly thuỷ tinh (dễ vỡ). */
const DauIn: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} stroke="#3A2410" strokeWidth={1.6} fill="none" opacity={0.55} strokeLinecap="round" strokeLinejoin="round">
    <path d="M -10 8 L -10 -6 M -14 -2 L -10 -7 L -6 -2 M 0 8 L 0 -6 M -4 -2 L 0 -7 L 4 -2" />
    <path d="M 12 -7 L 22 -7 Q 22 2 17 3 L 17 8 M 13 8 L 21 8" />
  </g>
);

/** Băng keo nâu trong nằm ngang từ x0 tới x1; cut = đã cắt (mép răng cưa). */
const BangKeoNgang: React.FC<{ x0: number; x1: number; y: number; w: number; cut: boolean }> = ({ x0, x1, y, w, cut }) => {
  if (x1 <= x0 + 0.5) return null;
  const teeth = Array.from({ length: 9 })
    .map((_, i) => `L ${f2(x1 + (i % 2 ? 2.4 : 0))} ${f2(y - w / 2 + (w * (i + 1)) / 9)}`)
    .join(' ');
  const d = cut ? `M ${x0} ${y - w / 2} L ${x1} ${y - w / 2} ${teeth} L ${x0} ${y + w / 2} Z` : `M ${x0} ${y - w / 2} L ${x1} ${y - w / 2} L ${x1} ${y + w / 2} L ${x0} ${y + w / 2} Z`;
  return (
    <g>
      <path d={d} fill={VD.keo} opacity={0.82} />
      <path d={`M ${x0} ${y - w / 2 + 1} L ${x1} ${y - w / 2 + 1} M ${x0} ${y + w / 2 - 1} L ${x1} ${y + w / 2 - 1}`} stroke="#6E4418" strokeWidth={1.4} opacity={0.6} />
      <rect x={x0} y={y - w * 0.28} width={x1 - x0} height={w * 0.16} fill="#FFE2B0" opacity={0.28} />
      {Array.from({ length: Math.floor((x1 - x0) / 46) }).map((_, i) => (
        <path key={i} d={`M ${f2(x0 + 20 + i * 46 + rnd(51, i) * 16)} ${y - w / 2 + 2} l ${f2(8 + rnd(52, i) * 6)} ${w - 4}`} stroke="#FFE7C0" strokeWidth={1} opacity={0.25} />
      ))}
      {cut ? null : <rect x={x1 - 6} y={y - w / 2} width={6} height={w} fill="#FFE2B0" opacity={0.25} />}
    </g>
  );
};

/** Chữ bút lông viết tay. */
const ChuBut: React.FC<{ x: number; y: number; size: number; rot?: number; children: string; fill?: string }> = ({ x, y, size, rot = 0, children, fill = '#141210' }) => (
  <text x={x} y={y} transform={rot ? `rotate(${rot} ${x} ${y})` : undefined} textAnchor="middle" fontFamily={FONT.hand} fontWeight={400} fontSize={size} fill={fill} stroke={fill} strokeWidth={size * 0.035} opacity={0.92}>
    {children}
  </text>
);

/** Thùng carton 10 chai. 'tren': nhìn từ trên, (x,y) tâm. 'xien': 3/4, (x,y) đáy giữa mặt trước. children vẽ trong lòng thùng khi mở. */
export const Thung: React.FC<{ x: number; y: number; s?: number; rot?: number; goc?: 'tren' | 'xien'; dan?: number; chu?: string; mo?: number; id?: string; children?: React.ReactNode }> = ({
  x, y, s = 1, rot = 0, goc = 'tren', dan = 0, chu = '', mo = 0, id = 'thung', children,
}) => {
  const W = THUNG.dai;
  const R = THUNG.rong;
  const H = THUNG.cao;
  const m = clamp(mo);
  const tape = clamp(dan);
  if (goc === 'tren') {
    const hw = W / 2;
    const hr = R / 2;
    const th = (m * 172 * Math.PI) / 180;
    const fl = hr * Math.cos(th); // hình chiếu vạt dài (dương: còn phủ vào trong)
    const fe = hr * 0.9 * Math.cos(th * 1.04);
    const vat = (ps: V[], ngoai: boolean, k: number) => (
      <g key={k}>
        <polygon points={poly(ps)} fill={ngoai ? VD.cartonNap : VD.cartonTrong} />
        <polygon points={poly(ps)} fill="none" stroke={VD.cartonToi} strokeWidth={1.4} />
      </g>
    );
    return (
      <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
        <rect x={-hw - 12} y={-hr + 10} width={W} height={R} rx={4} fill="#000" opacity={0.35} />
        <rect x={-hw} y={-hr} width={W} height={R} rx={2} fill={VD.cartonToi} />
        {m > 0.001 ? (
          <g>
            <rect x={-hw + 3} y={-hr + 3} width={W - 6} height={R - 6} fill="#2A1C10" />
            <rect x={-hw + 3} y={-hr + 3} width={W - 6} height={9} fill="#5A3E22" opacity={0.8} />
            <rect x={-hw + 3} y={-hr + 3} width={9} height={R - 6} fill="#4A3218" opacity={0.8} />
            <rect x={hw - 12} y={-hr + 3} width={9} height={R - 6} fill="#1C120A" opacity={0.8} />
            {children}
            {vat([{ x: -hw, y: -hr * 0.92 }, { x: -hw, y: hr * 0.92 }, { x: -hw + fe, y: hr * 0.8 }, { x: -hw + fe, y: -hr * 0.8 }], fe > 0, 1)}
            {vat([{ x: hw, y: -hr * 0.92 }, { x: hw, y: hr * 0.92 }, { x: hw - fe, y: hr * 0.8 }, { x: hw - fe, y: -hr * 0.8 }], fe > 0, 2)}
            {vat([{ x: -hw, y: -hr }, { x: hw, y: -hr }, { x: hw, y: -hr + fl }, { x: -hw, y: -hr + fl }], fl > 0, 3)}
            {vat([{ x: -hw, y: hr }, { x: hw, y: hr }, { x: hw, y: hr - fl }, { x: -hw, y: hr - fl }], fl > 0, 4)}
          </g>
        ) : (
          <g>
            <rect x={-hw + 2} y={-hr + 2} width={W - 4} height={hr - 3} fill={VD.cartonNap} />
            <rect x={-hw + 2} y={1} width={W - 4} height={hr - 3} fill={VD.cartonNap} />
            <rect x={-hw + 2} y={1} width={W - 4} height={hr - 3} fill="#000" opacity={0.05} />
            <rect x={-hw + 2} y={-hr + 2} width={40} height={R - 4} fill="#000" opacity={0.08} />
            <rect x={-hw} y={-1.2} width={W} height={2.4} fill="#3A2814" />
            {Array.from({ length: 10 }).map((_, i) => (
              <path key={i} d={`M ${-hw + 6} ${f2(-hr + 6 + rnd(61, i) * (R - 12))} l ${W - 12} ${f2(rnd(62, i) * 2 - 1)}`} stroke="#8E6438" strokeWidth={0.8} opacity={0.12} />
            ))}
            <DauIn x={hw - 38} y={hr - 20} s={1.1} />
            {chu ? <ChuBut x={-hw * 0.28} y={-hr + 40} size={33} rot={-2.5}>{chu}</ChuBut> : null}
            {tape > 0 ? <BangKeoNgang x0={-hw - 4} x1={-hw - 4 + tape * (W + 8)} y={0} w={40} cut={tape >= 1} /> : null}
          </g>
        )}
        <path d={`M ${hw} ${-hr} L ${hw} ${hr}`} stroke={VD.rim} strokeWidth={2} opacity={0.85} />
        <path d={`M ${-hw} ${-hr} L ${hw} ${-hr}`} stroke={VD.rim} strokeWidth={1.2} opacity={0.4} />
      </g>
    );
  }
  // ---- 3/4: mặt trước, mặt phải (được chiếu sáng), nắp; dv = hướng chiều sâu trên màn hình ----
  const dv: V = { x: R * 0.5, y: -R * 0.42 };
  const FL: V = { x: -W / 2, y: -H };
  const FR: V = { x: W / 2, y: -H };
  const BL = add(FL, dv);
  const BR = add(FR, dv);
  const up = (k: number): V => ({ x: 0, y: -k });
  const hr = R / 2;
  const cid = `${id}-x${Math.round(m * 100)}`;
  const flap = (A: V, B: V, o: V, k: number, ngoai: boolean) => (
    <g key={k}>
      <polygon points={poly([A, B, add(B, o), add(A, o)])} fill={ngoai ? VD.cartonNap : VD.cartonTrong} />
      <polygon points={poly([A, B, add(B, o), add(A, o)])} fill="none" stroke={VD.cartonToi} strokeWidth={1.4} strokeLinejoin="round" />
    </g>
  );
  const rad = (deg: number) => (deg * Math.PI) / 180;
  const thB = rad(m * 112);
  const thF = rad(m * 205);
  const thE = rad(m * 190);
  const oB = add({ x: (-dv.x / 2) * Math.cos(thB), y: (-dv.y / 2) * Math.cos(thB) }, up(hr * Math.sin(thB)));
  const oF = add({ x: (dv.x / 2) * Math.cos(thF), y: (dv.y / 2) * Math.cos(thF) }, up(hr * Math.sin(thF)));
  const oL = add({ x: hr * Math.cos(thE), y: 0 }, up(hr * Math.sin(thE)));
  const oR = add({ x: -hr * Math.cos(thE), y: 0 }, up(hr * Math.sin(thE)));
  const tapeTop = Math.min(1, tape * ((W + 50) / W));
  const tapeSide = clamp((tape * (W + 50) - W) / 50);
  const midL = add(FL, dv, 0.5);
  const midR = add(FR, dv, 0.5);
  const tw = 20 / R; // nửa bề rộng băng keo theo chiều sâu
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <polygon points={poly([{ x: -W / 2 - 18, y: 4 }, { x: W / 2, y: 4 }, add({ x: W / 2, y: 0 }, dv), add({ x: -W / 2 - 18, y: 0 }, dv)])} fill="#000" opacity={0.3} />
      <polygon points={poly([{ x: W / 2, y: 0 }, add({ x: W / 2, y: 0 }, dv), BR, FR])} fill={VD.cartonSang} />
      <rect x={-W / 2} y={-H} width={W} height={H} fill={VD.carton} />
      <rect x={-W / 2} y={-H} width={60} height={H} fill="#000" opacity={0.08} />
      {Array.from({ length: 12 }).map((_, i) => (
        <path key={i} d={`M ${-W / 2 + 10 + i * 24} ${-H + 4} L ${-W / 2 + 10 + i * 24} -4`} stroke={VD.cartonToi} strokeWidth={0.8} opacity={0.12} />
      ))}
      <path d={`M ${-W / 2} ${-H + 1} L ${W / 2} ${-H + 1}`} stroke={VD.cartonToi} strokeWidth={2} />
      <DauIn x={W / 2 - 40} y={-30} s={1.2} />
      {chu ? <ChuBut x={-W * 0.12} y={-H * 0.42} size={40} rot={-2}>{chu}</ChuBut> : null}
      {m > 0.001 ? (
        <g>
          <defs>
            <clipPath id={`${cid}c`}><polygon points={poly([FL, FR, BR, BL])} /></clipPath>
          </defs>
          <polygon points={poly([FL, FR, BR, BL])} fill="#24180E" />
          <g clipPath={`url(#${cid}c)`}>
            <polygon points={poly([BL, BR, add(BR, { x: 0, y: H * 0.6 }), add(BL, { x: 0, y: H * 0.6 })])} fill="#6A4A2A" />
            <polygon points={poly([FR, BR, add(BR, { x: 0, y: H * 0.6 }), add(FR, { x: 0, y: H * 0.6 })])} fill="#3A2614" />
            <polygon points={poly([FL, BL, add(BL, { x: 0, y: H * 0.6 }), add(FL, { x: 0, y: H * 0.6 })])} fill="#7A5634" />
            {children}
          </g>
          {flap(BL, BR, oB, 1, Math.cos(thB) > 0)}
          {flap(FL, BL, oL, 2, Math.cos(thE) > 0)}
          {flap(FR, BR, oR, 3, Math.cos(thE) > 0)}
          {flap(FL, FR, oF, 4, Math.cos(thF) > 0)}
        </g>
      ) : (
        <g>
          <polygon points={poly([FL, FR, BR, BL])} fill={VD.cartonNap} />
          <path d={`M ${f2(midL.x)} ${f2(midL.y)} L ${f2(midR.x)} ${f2(midR.y)}`} stroke="#3A2814" strokeWidth={2} />
          {tapeTop > 0 ? (
            <g>
              <polygon points={poly([add(midL, dv, -tw), add(add(midL, dv, -tw), { x: W * tapeTop, y: 0 }), add(add(midL, dv, tw), { x: W * tapeTop, y: 0 }), add(midL, dv, tw)])} fill={VD.keo} opacity={0.82} />
              <polygon points={poly([add(midL, dv, -tw * 0.3), add(add(midL, dv, -tw * 0.3), { x: W * tapeTop, y: 0 }), add(add(midL, dv, -tw * 0.05), { x: W * tapeTop, y: 0 }), add(midL, dv, -tw * 0.05)])} fill="#FFE2B0" opacity={0.25} />
            </g>
          ) : null}
          {tapeSide > 0 ? (
            <polygon points={poly([add(midR, dv, -tw), add(midR, dv, tw), add(add(midR, dv, tw), { x: 0, y: 50 * tapeSide }), add(add(midR, dv, -tw), { x: 0, y: 50 * tapeSide })])} fill={VD.keo} opacity={0.82} />
          ) : null}
        </g>
      )}
      <path d={`M ${W / 2} 0 L ${W / 2} ${-H}`} stroke={VD.cartonToi} strokeWidth={1.6} />
      <path d={`M ${f2(BR.x)} ${f2(BR.y)} L ${f2(BR.x)} ${f2(dv.y)}`} stroke={VD.rim} strokeWidth={2} opacity={0.85} />
      <path d={`M ${f2(FR.x)} ${f2(FR.y)} L ${f2(BR.x)} ${f2(BR.y)}`} stroke={VD.rim} strokeWidth={1.4} opacity={0.6} />
    </g>
  );
};

/** Chai nhìn từ trên: vai thuỷ tinh có mật + nắp vàng đồng. */
const NapTren: React.FC<{ x: number; y: number; loai?: 'mat' | 'xiro' }> = ({ x, y, loai = 'mat' }) => {
  const M = mauMat(loai);
  return (
    <g transform={`translate(${x} ${y})`}>
      <circle cx={-3} cy={4} r={27} fill="#000" opacity={0.35} />
      <circle r={26} fill={M.sau} />
      <circle r={24} fill={M.toi} />
      <circle cx={2} cy={-1} r={19} fill={M.base} opacity={0.8} />
      <path d="M 10 -20 A 22 22 0 0 1 22 -6" stroke="#FFF" strokeWidth={2.2} fill="none" opacity={0.55} strokeLinecap="round" />
      <circle r={15.6} fill={VD.napToi} />
      {Array.from({ length: 24 }).map((_, i) => {
        const a = (i / 24) * Math.PI * 2;
        return <path key={i} d={`M ${f2(Math.cos(a) * 13.6)} ${f2(Math.sin(a) * 13.6)} L ${f2(Math.cos(a) * 15.6)} ${f2(Math.sin(a) * 15.6)}`} stroke={VD.nap} strokeWidth={1.1} />;
      })}
      <circle r={13.4} fill={VD.nap} />
      <path d="M -13.4 0 A 13.4 13.4 0 0 0 -2 13.2 A 15 15 0 0 1 -13.4 0 Z" fill={VD.napToi} opacity={0.6} />
      <path d="M 3 -11 A 11 11 0 0 1 11 -3" stroke={VD.napSang} strokeWidth={2.4} fill="none" strokeLinecap="round" />
      <circle r={15.6} fill="none" stroke={VD.vien} strokeWidth={0.8} opacity={0.6} />
    </g>
  );
};

/** Thùng mở nhìn từ trên với n chai (≤ 10) đứng sát nhau. */
export const ThungMoChai: React.FC<{ x: number; y: number; s?: number; n?: number; loai?: 'mat' | 'xiro'; rot?: number }> = ({ x, y, s = 1, n = 10, loai = 'mat', rot = 0 }) => (
  <Thung x={x} y={y} s={s} rot={rot} goc="tren" mo={1}>
    {Array.from({ length: Math.min(10, Math.max(0, Math.round(n))) }).map((_, i) => (
      <NapTren key={i} x={-112 + (i % 5) * 56} y={i < 5 ? -28 : 28} loai={loai} />
    ))}
  </Thung>
);

/** Chai đã dán tem xếp 5 hàng × 10; (x, y) = đáy giữa hàng sau cùng; chai mới thêm vào hàng trước, bên phải. */
export const XepChai: React.FC<{ x: number; y: number; s?: number; n: number; loai?: 'mat' | 'xiro' }> = ({ x, y, s = 1, n, loai = 'xiro' }) => {
  const cnt = Math.min(50, Math.max(0, Math.round(n)));
  const out: React.ReactNode[] = [];
  for (let r = 0; r < 5; r++) {
    const sr = s * (0.84 + 0.045 * r);
    const yr = y + r * 30 * s;
    for (let c = 0; c < 10; c++) {
      const i = r * 10 + c;
      if (i >= cnt) continue;
      out.push(
        <Chai
          key={i}
          x={x + (c - 4.5) * 55 * sr + (r % 2 ? 6 : -6) * s}
          y={yr}
          s={sr}
          rot={(rnd(71, i) - 0.5) * 3}
          loai={loai}
          nhan="xiRo"
          tem={1}
          venh={rnd(72, i) > 0.86 ? 0.35 : 0}
          toi={(4 - r) * 0.09}
          id={`xep${i}`}
        />,
      );
    }
  }
  return <g>{out}</g>;
};

/** Cuộn băng keo (nhìn xiên từ trên) và đoạn băng đang kéo ra sang phải, keo 0..1. */
export const BangKeo: React.FC<{ x: number; y: number; s?: number; rot?: number; keo?: number }> = ({ x, y, s = 1, rot = 0, keo = 0 }) => {
  const Ro = 46;
  const Ri = 31;
  const h = 38;
  const k = 0.48;
  const len = 220 * clamp(keo);
  const yTop = -h * 0.25 + len * 0.18;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <ellipse cx={-8} cy={4} rx={Ro + 8} ry={Ro * k + 4} fill="#000" opacity={0.35} />
      {len > 1 ? (
        <g>
          <polygon points={`${Ro - 4},${-h + 2} ${f2(Ro + len)},${f2(yTop)} ${f2(Ro + len)},${f2(yTop + h * 0.6)} ${Ro - 4},2`} fill={VD.keo} opacity={0.85} />
          <path d={`M ${Ro - 4} ${-h + 2} L ${f2(Ro + len)} ${f2(yTop)}`} stroke="#FFE2B0" strokeWidth={1.2} opacity={0.5} />
          <path
            d={`M ${f2(Ro + len)} ${f2(yTop)} ${Array.from({ length: 8 })
              .map((_, i) => `L ${f2(Ro + len + (i % 2 ? 3 : 0))} ${f2(yTop + (h * 0.6 * (i + 1)) / 8)}`)
              .join(' ')}`}
            stroke="#6E4418"
            strokeWidth={1}
            fill="none"
            opacity={0.7}
          />
        </g>
      ) : null}
      <path d={`M ${-Ro} 0 L ${-Ro} ${-h} A ${Ro} ${Ro * k} 0 0 0 ${Ro} ${-h} L ${Ro} 0 A ${Ro} ${Ro * k} 0 0 1 ${-Ro} 0 Z`} fill={VD.keo} />
      <path d={`M ${-Ro} 0 L ${-Ro} ${-h} A ${Ro} ${Ro * k} 0 0 0 ${-Ro * 0.4} ${f2(-h + Ro * k * 0.92)} L ${-Ro * 0.4} ${f2(Ro * k * 0.92)} A ${Ro} ${Ro * k} 0 0 1 ${-Ro} 0 Z`} fill="#000" opacity={0.25} />
      <path d={`M ${Ro * 0.55} ${f2(-h + Ro * k * 0.82)} L ${Ro * 0.55} ${f2(Ro * k * 0.82)}`} stroke="#FFE7C0" strokeWidth={4} opacity={0.35} />
      <ellipse cx={0} cy={-h} rx={Ro} ry={Ro * k} fill="#C08440" />
      {[0.92, 0.84, 0.76].map((q) => (
        <ellipse key={q} cx={0} cy={-h} rx={Ro * q} ry={Ro * k * q} fill="none" stroke="#8E5A24" strokeWidth={0.8} opacity={0.4} />
      ))}
      <ellipse cx={0} cy={-h} rx={Ri + 3} ry={(Ri + 3) * k} fill="#C9A673" />
      <ellipse cx={0} cy={-h} rx={Ri} ry={Ri * k} fill="#2A1E14" />
      <path d={`M ${Ro} ${-h} L ${Ro} 0`} stroke={VD.rim} strokeWidth={1.6} opacity={0.85} />
    </g>
  );
};

// ---------- phong bì ----------
const TIEN = ['#5FA8B8', '#C4705A', '#5FA8B8', '#7A9A5A', '#B88C3E', '#5FA8B8', '#C4705A'];
/** Phong bì dán băng giấy ghi tay (nhìn từ trên); day 0 xẹp rỗng, 1 dày, mép tiền polymer lố ra ở mép trên. */
export const PhongBi: React.FC<{ x: number; y: number; s?: number; rot?: number; day?: number; chu?: string }> = ({ x, y, s = 1, rot = 0, day = 0, chu = 'TRỌ 1.800.000' }) => {
  const d = clamp(day);
  const b = 7 * d;
  const W = 92;
  const Hh = 50;
  const than = `M ${-W} ${-Hh} Q 0 ${-Hh - b} ${W} ${-Hh} Q ${W + b} 0 ${W} ${Hh} Q 0 ${Hh + b} ${-W} ${Hh} Q ${-W - b} 0 ${-W} ${-Hh} Z`;
  const nTien = Math.round(d * TIEN.length);
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <path d={than} fill="#000" opacity={0.3 + 0.1 * d} transform={`translate(${-6 - 4 * d} ${7 + 6 * d})`} />
      {Array.from({ length: nTien }).map((_, i) => {
        const xo = -74 + i * 15 + rnd(81, i) * 8;
        const lo = 5 + rnd(82, i) * 6;
        const yo = -Hh - lo - b * 0.6;
        const w = Math.min(84, W - 10 - xo);
        return (
          <g key={i} transform={`rotate(${f2((rnd(83, i) - 0.5) * 5)} ${f2(xo)} ${-Hh})`}>
            <rect x={xo} y={yo} width={w} height={lo + 12} fill={TIEN[i]} />
            <rect x={xo + w * 0.72} y={yo + 1.5} width={12} height={lo} fill="#E8F2F2" opacity={0.55} />
            <path d={`M ${f2(xo + 4)} ${f2(yo + 2.5)} l 40 0`} stroke="#FFF" strokeWidth={0.7} opacity={0.35} />
          </g>
        );
      })}
      {d > 0.01 ? <path d={than} fill="#A89C86" transform={`translate(0 ${9 * d})`} /> : null}
      <path d={than} fill={VD.giay} />
      <path d={`M ${-W} ${-Hh} Q ${-W - b} 0 ${-W} ${Hh} L ${-W + 34} ${Hh} L ${-W + 34} ${-Hh} Z`} fill="#000" opacity={0.06 + 0.08 * d} />
      <ellipse cx={14} cy={-6} rx={56} ry={26} fill="#FFF" opacity={0.1 * d} />
      <path d={`M ${-W} ${Hh} L -8 6 M ${W} ${Hh} L 8 6`} stroke="#B5A88E" strokeWidth={1.2} fill="none" />
      <path d={`M ${-W} ${-Hh} L 0 ${10 + 4 * d} L ${W} ${-Hh}`} fill={mix(VD.giay, '#FFFFFF', 0.12)} stroke="#A99C82" strokeWidth={1.3} strokeLinejoin="round" />
      <path d={`M ${-W + 6} ${-Hh + 3} L 0 ${12 + 4 * d}`} stroke="#000" strokeWidth={2} opacity={0.08} />
      {d < 0.2 ? <path d={`M ${-W + 12} 8 Q 0 12 ${W - 12} 6`} stroke="#B5A88E" strokeWidth={0.8} fill="none" opacity={0.6} /> : null}
      <g transform={`rotate(-4) translate(0 ${2 + 2 * d})`}>
        <path d="M -72 -14 L 72 -14 L 74 -10 L 71 -5 L 74 0 L 71 5 L 74 10 L 72 14 L -72 14 L -74 9 L -71 4 L -74 -1 L -71 -6 L -74 -11 Z" fill="#EEE4CC" />
        <path d="M -72 -14 L 72 -14" stroke="#FFF" strokeWidth={1} opacity={0.5} />
        <path d="M -72 14 L 72 14" stroke="#B5A88E" strokeWidth={1} opacity={0.6} />
        <text x={0} y={7} textAnchor="middle" fontFamily={FONT.hand} fontSize={21} fill={VD.muc} stroke={VD.muc} strokeWidth={0.4}>
          {chu}
        </text>
      </g>
      <path d={`M ${W} ${-Hh} Q ${W + b} 0 ${W} ${Hh}`} stroke={VD.rim} strokeWidth={2} fill="none" opacity={0.85} />
    </g>
  );
};

// ---------- tờ giấy + bút bi ----------
/** Tờ giấy ô li viết bút bi (lãi mật thật / xi-rô); gach 0..1 gạch chân «260k» hai nét rồi khoanh tròn. */
export const ToGiay: React.FC<{ x: number; y: number; s?: number; rot?: number; gach?: number }> = ({ x, y, s = 1, rot = 0, gach = 0 }) => {
  const W = 340;
  const H = 420;
  const hw = W / 2;
  const hh = H / 2;
  const g = clamp(gach);
  const p1 = clamp(g / 0.32);
  const p2 = clamp((g - 0.32) / 0.22);
  const p3 = clamp((g - 0.56) / 0.44);
  const rach = Array.from({ length: 34 })
    .map((_, i) => `L ${f2(hw - ((i + 1) * W) / 34)} ${f2(-hh + (i % 2 ? 4 : 0) + rnd(91, i) * 3)}`)
    .join(' ');
  const a = 16; // mép phải cụm chữ đầu dòng
  const L1 = -38;
  const L2 = 38;
  const so = a + 30; // tâm chữ số
  const duoi = a + 56; // đầu «/chai»
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <rect x={-hw - 10} y={-hh + 12} width={W} height={H} fill="#000" opacity={0.32} />
      <path d={`M ${hw} ${-hh} L ${hw} ${hh} L ${-hw} ${hh} L ${-hw} ${-hh} ${rach} Z`} fill="#DCD5C6" />
      {/* ô li: dòng mảnh mỗi 7, dòng đậm mỗi 28, cột mỗi 28, lề đỏ */}
      {Array.from({ length: Math.floor((H - 30) / 7) }).map((_, i) => {
        const yy = -hh + 24 + i * 7;
        return <path key={`h${i}`} d={`M ${-hw} ${yy} L ${hw} ${yy}`} stroke="#8F84B8" strokeWidth={i % 4 === 0 ? 1.1 : 0.5} opacity={i % 4 === 0 ? 0.55 : 0.32} />;
      })}
      {Array.from({ length: Math.floor(W / 28) }).map((_, i) => (
        <path key={`v${i}`} d={`M ${-hw + 14 + i * 28} ${-hh + 10} L ${-hw + 14 + i * 28} ${hh}`} stroke="#8F84B8" strokeWidth={0.6} opacity={0.35} />
      ))}
      <path d={`M ${-hw + 42} ${-hh + 6} L ${-hw + 42} ${hh}`} stroke="#C0504A" strokeWidth={1.4} opacity={0.6} />
      <rect x={-hw} y={-hh} width={70} height={H} fill="#000" opacity={0.05} />
      <g fontFamily={FONT.hand} fontSize={27} fill={VD.muc}>
        <text x={a} y={L1} textAnchor="end">MẬT THẬT lãi</text>
        <text x={so} y={L1} textAnchor="middle">120k</text>
        <text x={duoi} y={L1} textAnchor="start">/chai</text>
        <text x={a} y={L2} textAnchor="end">XI-RÔ lãi</text>
        <text x={so} y={L2} textAnchor="middle">260k</text>
        <text x={duoi} y={L2} textAnchor="start">/chai</text>
      </g>
      <g stroke={VD.muc} fill="none" strokeLinecap="round">
        {p1 > 0 ? <path d={`M ${so - 32} ${L2 + 7} Q ${so} ${L2 + 10} ${so + 33} ${L2 + 6}`} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p1} strokeWidth={2.6} /> : null}
        {p2 > 0 ? <path d={`M ${so - 30} ${L2 + 13} Q ${so} ${L2 + 15} ${so + 31} ${L2 + 12}`} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p2} strokeWidth={2.4} /> : null}
        {p3 > 0 ? (
          <path
            d={`M ${so + 30} ${L2 - 26} C ${so + 52} ${L2 - 14} ${so + 46} ${L2 + 22} ${so + 2} ${L2 + 23} C ${so - 44} ${L2 + 24} ${so - 50} ${L2 - 10} ${so - 24} ${L2 - 27} C ${so - 4} ${L2 - 38} ${so + 26} ${L2 - 34} ${so + 40} ${L2 - 20}`}
            pathLength={1}
            strokeDasharray="1 1"
            strokeDashoffset={1 - p3}
            strokeWidth={2.4}
          />
        ) : null}
      </g>
      <path d={`M ${hw} ${-hh} L ${hw} ${hh}`} stroke={VD.rim} strokeWidth={2} opacity={0.7} />
    </g>
  );
};

/** Bút bi (nhìn từ trên); (x, y) = ngòi, thân chạy theo +x. */
export const ButBi: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M 4 6 L 150 10 L 150 18 L 14 14 Z" fill="#000" opacity={0.3} />
    <path d="M 0 0 L 8 -2.2 L 8 2.2 Z" fill="#9AA0A6" />
    <path d="M 8 -3.6 L 20 -5.6 L 20 5.6 L 8 3.6 Z" fill="#C9CED2" />
    <rect x={20} y={-5.6} width={112} height={11.2} rx={1.5} fill="#CFD8DC" opacity={0.6} />
    <rect x={20} y={-1.4} width={110} height={2.8} fill={VD.muc} opacity={0.85} />
    <rect x={20} y={-5.6} width={112} height={2.6} fill="#FFF" opacity={0.35} />
    <rect x={20} y={2.4} width={112} height={3.2} fill="#000" opacity={0.15} />
    <rect x={118} y={-6.4} width={34} height={12.8} rx={3} fill="#2E4A9A" />
    <rect x={124} y={-9} width={26} height={3.4} rx={1.5} fill="#2E4A9A" />
    <rect x={118} y={-6.4} width={34} height={3} rx={1.5} fill="#5F7ACF" opacity={0.7} />
    <path d="M 20 -5.6 L 132 -5.6" stroke={VD.rim} strokeWidth={1} opacity={0.6} />
  </g>
);

// ---------- bếp trọ: mì, bát, ấm, phở, đũa ----------
/** Gói mì ăn liền cam đỏ (không nhãn hiệu), nhìn từ trên; xe 0..1 xé mép trên từ trái sang. */
export const GoiMi: React.FC<{ x: number; y: number; s?: number; rot?: number; xe?: number }> = ({ x, y, s = 1, rot = 0, xe = 0 }) => {
  const W = 108;
  const H = 76;
  const e = clamp(xe);
  const xt = -W + e * 2 * W; // điểm xé tới
  const yt = -H + 15; // đường xé
  const jagPts = (x0: number, x1: number, dy = 0) => {
    const n = Math.max(1, Math.round((x1 - x0) / 7));
    return Array.from({ length: n + 1 })
      .map((_, i) => `L ${f2(x0 + ((x1 - x0) * i) / n)} ${f2(yt + dy + (rnd(101, i) - 0.5) * 3)}`)
      .join(' ');
  };
  const than = e > 0.01 ? `M ${-W} ${yt} ${jagPts(-W, xt)} L ${f2(xt)} ${-H} L ${W} ${-H} L ${W} ${H} L ${-W} ${H} Z` : `M ${-W} ${-H} L ${W} ${-H} L ${W} ${H} L ${-W} ${H} Z`;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <path d={than} fill="#000" opacity={0.32} transform="translate(-8 9)" />
      <path d={than} fill="#D24E26" />
      <rect x={-W} y={-H + 15} width={40} height={2 * H - 30} fill="#000" opacity={0.14} />
      <ellipse cx={10} cy={0} rx={80} ry={44} fill="#FFB070" opacity={0.18} />
      {Array.from({ length: 36 }).map((_, i) => {
        const xx = -W + 3 + i * 6;
        return (
          <g key={i}>
            {xx > xt ? <path d={`M ${xx} ${-H + 1} L ${xx} ${-H + 14}`} stroke="#9E3414" strokeWidth={1.4} opacity={0.6} /> : null}
            <path d={`M ${xx} ${H - 14} L ${xx} ${H - 1}`} stroke="#9E3414" strokeWidth={1.4} opacity={0.6} />
          </g>
        );
      })}
      {/* minh hoạ: dải vàng, bát mì, ngôi sao — không chữ, không nhãn hiệu */}
      <path d={`M ${-W} 30 Q -20 10 ${W} 34 L ${W} 48 Q -20 24 ${-W} 44 Z`} fill="#F2B33D" opacity={0.9} />
      <g transform="translate(18 -2)">
        <ellipse cx={0} cy={6} rx={46} ry={13} fill="#2A1A14" opacity={0.25} />
        <path d="M -44 -2 Q 0 44 44 -2 Z" fill="#EDE6D8" />
        <ellipse cx={0} cy={-2} rx={44} ry={11} fill="#E9C26A" />
        {[0, 1, 2, 3, 4].map((i) => (
          <path key={i} d={`M ${-34 + i * 4} ${-4 + i} q 8 -6 16 0 t 16 0 t 16 0`} stroke="#F6DC8A" strokeWidth={2.2} fill="none" />
        ))}
        <path d="M -20 -8 q 6 -6 12 -2" stroke="#E0503A" strokeWidth={4} fill="none" strokeLinecap="round" />
        <circle cx={14} cy={-6} r={3} fill="#5FA845" />
        <circle cx={22} cy={-3} r={2.4} fill="#5FA845" />
        <path d="M -44 -2 Q 0 44 44 -2" stroke={VD.suXanh} strokeWidth={2} fill="none" opacity={0.6} />
      </g>
      <g transform="translate(-66 -24)">
        <path d={Array.from({ length: 16 }).map((_, i) => `${i ? 'L' : 'M'} ${f2(Math.cos((i / 16) * Math.PI * 2) * (i % 2 ? 13 : 20))} ${f2(Math.sin((i / 16) * Math.PI * 2) * (i % 2 ? 13 : 20))}`).join(' ') + ' Z'} fill="#F2D23D" />
        <circle r={9} fill="#E04A2A" />
      </g>
      {e > 0.01 ? (
        <g>
          <path d={`M ${-W} ${yt} ${jagPts(-W, xt)}`} stroke="#E4E4E0" strokeWidth={2.4} fill="none" />
          <path d={`M ${-W} ${yt + 2.5} ${jagPts(-W, xt, 2.5)}`} stroke="#3A1A0A" strokeWidth={2} fill="none" opacity={0.7} />
          {e < 0.98 ? (
            <g transform={`translate(${f2(xt)} ${yt}) rotate(-28)`}>
              <path d="M 0 0 L -26 -2 L -26 -14 L 0 -15 Z" fill="#C24420" />
              <path d="M 0 0 L -26 -2" stroke="#E4E4E0" strokeWidth={1.6} />
            </g>
          ) : null}
        </g>
      ) : null}
      <path d={`M ${W} ${-H} L ${W} ${H}`} stroke={VD.rim} strokeWidth={2} opacity={0.8} />
    </g>
  );
};

/** Gói bột gia vị nhỏ (bạc, sọc đỏ). */
export const GoiGiaVi: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <rect x={-26} y={-15} width={52} height={30} fill="#000" opacity={0.3} transform="translate(-4 5)" />
    <rect x={-26} y={-15} width={52} height={30} rx={1} fill="#C9C6BE" />
    <rect x={-26} y={-15} width={14} height={30} fill="#000" opacity={0.12} />
    <rect x={-18} y={-4} width={36} height={8} fill="#C8402A" />
    {Array.from({ length: 9 }).map((_, i) => (
      <path key={i} d={`M ${-24 + i * 6} -15 L ${-24 + i * 6} -11 M ${-24 + i * 6} 11 L ${-24 + i * 6} 15`} stroke="#8E8A80" strokeWidth={1} />
    ))}
    <path d="M 26 -15 L 26 15" stroke={VD.rim} strokeWidth={1.4} opacity={0.8} />
  </g>
);

/** Thân bát sứ nhìn xiên: đáy giữa ở (0,0), rx bán kính miệng, h cao; `trong` vẽ trong lòng bát (trên miệng). */
const ThanBat: React.FC<{ rx: number; h: number; trong: React.ReactNode }> = ({ rx, h, trong }) => {
  const ry = rx * 0.3;
  const foot = rx * 0.38;
  return (
    <g>
      <ellipse cx={-rx * 0.12} cy={2} rx={rx * 0.7} ry={rx * 0.12} fill="#000" opacity={0.38} />
      <path d={`M ${-rx} ${-h} C ${-rx} ${-h * 0.35} ${-foot - 6} -8 ${-foot} -6 L ${-foot} 0 L ${foot} 0 L ${foot} -6 C ${foot + 6} -8 ${rx} ${-h * 0.35} ${rx} ${-h} A ${rx} ${ry} 0 0 1 ${-rx} ${-h} Z`} fill={VD.su} />
      <path d={`M ${-rx} ${-h} C ${-rx} ${-h * 0.35} ${-foot - 6} -8 ${-foot} -6 L ${-foot} 0 L ${-foot * 0.2} 0 C ${-rx * 0.4} ${-h * 0.3} ${-rx * 0.6} ${-h * 0.6} ${-rx * 0.62} ${-h + ry * 0.9} A ${rx} ${ry} 0 0 1 ${-rx} ${-h} Z`} fill={VD.suToi} opacity={0.7} />
      <path d={`M ${-rx * 0.97} ${-h + ry * 0.55} A ${rx} ${ry * 1.05} 0 0 0 ${rx * 0.97} ${-h + ry * 0.55}`} stroke={VD.suXanh} strokeWidth={rx * 0.035} fill="none" />
      <path d={`M ${-rx * 0.86} ${-h + ry * 1.6} A ${rx * 0.9} ${ry} 0 0 0 ${rx * 0.86} ${-h + ry * 1.6}`} stroke={VD.suXanh} strokeWidth={rx * 0.015} fill="none" opacity={0.8} />
      <path d={`M ${-foot} -1 L ${foot} -1`} stroke={VD.suXanh} strokeWidth={rx * 0.02} />
      <ellipse cx={0} cy={-h} rx={rx} ry={ry} fill="#D8D2C4" />
      <ellipse cx={0} cy={-h} rx={rx} ry={ry} fill="none" stroke="#F2EEE6" strokeWidth={rx * 0.03} />
      {trong}
      <path d={`M ${rx} ${-h} C ${rx} ${-h * 0.35} ${foot + 6} -8 ${foot} -6`} stroke={VD.rim} strokeWidth={Math.max(1.4, rx * 0.025)} fill="none" opacity={0.85} />
    </g>
  );
};

/** Bát sứ trống (men trắng, viền xanh). 'xien': (x,y) đáy giữa; 'tren': (x,y) tâm. */
export const BatSu: React.FC<{ x: number; y: number; s?: number; goc?: 'xien' | 'tren' }> = ({ x, y, s = 1, goc = 'xien' }) =>
  goc === 'tren' ? (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <circle cx={-8} cy={9} r={64} fill="#000" opacity={0.32} />
      <circle r={62} fill={VD.su} />
      <circle r={58} fill="none" stroke={VD.suXanh} strokeWidth={2.4} />
      <circle r={50} fill="#D2CCBE" />
      <circle cx={6} cy={-4} r={40} fill="#E2DDD2" />
      <circle r={20} fill="none" stroke={VD.suXanh} strokeWidth={1.2} opacity={0.7} />
      <path d="M 40 -38 A 56 56 0 0 1 58 -6" stroke="#FFF" strokeWidth={4} fill="none" opacity={0.5} strokeLinecap="round" />
    </g>
  ) : (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ThanBat
        rx={70}
        h={58}
        trong={
          <g>
            <ellipse cx={0} cy={-55} rx={64} ry={18} fill="#C9C2B4" />
            <ellipse cx={-6} cy={-50} rx={30} ry={7} fill="#E6E1D7" opacity={0.7} />
          </g>
        }
      />
    </g>
  );

/**
 * Bát phở nhìn xiên, (x,y) đáy giữa. nguoi 0 = nóng: nước trong vàng óng, giọt mỡ vàng, bốc khói. nguoi 1 = nguội bỏ dở:
 * nước đục sẫm và tụt mức (lộ vệt ngấn trên thành bát), váng mỡ trắng loang thành mảng, bánh phở trương thành búi
 * nhô lên và vắt qua miệng bát, thịt xám, rau úa sẫm rũ, không khói.
 */
export const BatPho: React.FC<{ x: number; y: number; s?: number; nguoi?: number; t?: number; id?: string }> = ({ x, y, s = 1, nguoi = 0, t = 0, id = 'pho' }) => {
  const n = clamp(nguoi);
  const rx = 100;
  const h = 72;
  const cy0 = -h + 5;
  const cy = cy0 + 6 * n; // nguội: nước tụt mức
  const ex = 92 * (1 - 0.05 * n);
  const ey = 26 * (1 - 0.05 * n);
  const cid = `${id}-${Math.round(n * 100)}`;
  const nuoc = mix('#C88A3C', '#8C7A5C', n);
  const thit = mix('#9C5A48', '#776660', n);
  const la = mix('#5FA845', '#46552E', n);
  const pt = (i: number, seed: number, k = 0.85) => {
    const a = rnd(seed, i) * Math.PI * 2;
    const r = Math.sqrt(rnd(seed + 1, i)) * k;
    return { x: Math.cos(a) * ex * r, y: cy + Math.sin(a) * ey * r };
  };
  const blob = (px: number, py: number, r: number, k: number) => {
    const ps = Array.from({ length: 7 }).map((_, j) => {
      const a = (j / 7) * Math.PI * 2;
      const rr = r * (0.7 + rnd(k, j) * 0.6);
      return { x: px + Math.cos(a) * rr, y: py + Math.sin(a) * rr * 0.42 };
    });
    return `M ${ps.map((p) => `${f2(p.x)} ${f2(p.y)}`).join(' L ')} Z`;
  };
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ThanBat
        rx={rx}
        h={h}
        trong={
          <g>
            <defs>
              <clipPath id={`${cid}c`}><ellipse cx={0} cy={cy} rx={ex} ry={ey} /></clipPath>
            </defs>
            {n > 0.02 ? (
              <g opacity={n}>
                {/* ngấn nước cũ trên thành bát phía sau */}
                <path d={`M -92 ${cy0} A 92 26 0 0 1 92 ${cy0}`} stroke="#A68A58" strokeWidth={2.4} fill="none" opacity={0.55} />
                <path d={`M -90 ${cy0 + 2.5} A 90 25 0 0 1 90 ${cy0 + 2.5}`} stroke="#C2AE86" strokeWidth={3} fill="none" opacity={0.4} />
              </g>
            ) : null}
            <ellipse cx={0} cy={cy} rx={ex} ry={ey} fill={nuoc} />
            <g clipPath={`url(#${cid}c)`}>
              <ellipse cx={-20} cy={cy + 6} rx={70} ry={18} fill="#000" opacity={0.12 + 0.08 * n} />
              <g opacity={1 - n}>
                {Array.from({ length: 9 }).map((_, i) => (
                  <path key={i} d={`M ${-70 + i * 6} ${f2(cy - 10 + i * 2.6)} q 20 ${f2(-8 + rnd(111, i) * 6)} 40 0 t 40 ${f2(2 - rnd(112, i) * 4)} t 36 0`} stroke="#F1EADB" strokeWidth={4.2} fill="none" strokeLinecap="round" opacity={0.95} />
                ))}
              </g>
              {/* bánh phở trương: búi bết nhô khỏi mặt nước */}
              <g opacity={n}>
                <path d={`M -72 ${cy + 2} q 4 -20 34 -22 q 26 -8 52 0 q 26 4 22 16 q -6 12 -40 12 q -40 4 -62 0 q -10 -2 -6 -6 Z`} fill="#E3D8BE" />
                {Array.from({ length: 7 }).map((_, i) => (
                  <path key={i} d={`M ${-66 + i * 4} ${f2(cy - 2 - i * 2.2)} q 22 ${f2(-6 + rnd(181, i) * 4)} 46 ${f2(-1 + rnd(182, i) * 3)} t 40 ${f2(rnd(183, i) * 4)}`} stroke="#D2C4A4" strokeWidth={6.5} fill="none" strokeLinecap="round" />
                ))}
                {Array.from({ length: 5 }).map((_, i) => (
                  <path key={`s${i}`} d={`M ${-60 + i * 7} ${f2(cy - 6 - i * 2.4)} q 22 -4 44 0`} stroke="#F0E8D4" strokeWidth={2} fill="none" strokeLinecap="round" opacity={0.7} />
                ))}
              </g>
              {[[-34, -6, -14], [-6, -10, 18], [22, -4, -8], [44, 2, 24], [6, 6, 4]].map(([dx, dy, a], i) => (
                <g key={i} transform={`translate(${dx} ${cy + dy}) rotate(${a})`}>
                  <path d="M -16 -5 Q -4 -10 14 -6 Q 18 0 12 5 Q -2 8 -16 4 Q -19 0 -16 -5 Z" fill={thit} />
                  <path d="M -12 -3 Q 0 -6 10 -3" stroke={mix('#C88070', '#9A8A80', n)} strokeWidth={1.4} fill="none" />
                </g>
              ))}
              {/* hành: tươi tròn → úa sẫm, xẹp */}
              {Array.from({ length: 14 }).map((_, i) => {
                const p = pt(i, 121);
                const r = 2.6 + rnd(123, i) * 1.4;
                return <ellipse key={i} cx={f2(p.x)} cy={f2(p.y)} rx={f2(r * (1 + 0.25 * n))} ry={f2(r * (1 - 0.45 * n))} fill="none" stroke={la} strokeWidth={1.5} />;
              })}
              {Array.from({ length: 5 }).map((_, i) => {
                const p = pt(i, 131, 0.7);
                return <path key={i} d={`M ${f2(p.x - 7)} ${f2(p.y)} q 7 -6 14 0`} stroke="#F2EEE2" strokeWidth={2} fill="none" opacity={0.75 * (1 - n)} />;
              })}
              {/* rau thơm: lá tươi → úa sẫm, rũ dẹt, gân nâu */}
              {[[58, -6], [66, 2], [52, 4]].map(([dx, dy], i) => (
                <g key={i}>
                  <ellipse cx={dx} cy={cy + dy} rx={9 * (1 + 0.15 * n)} ry={4 * (1 - 0.35 * n)} transform={`rotate(${-20 + i * 25 + 18 * n} ${dx} ${cy + dy})`} fill={mix('#4F8F3A', '#2E3A22', n)} />
                  <path d={`M ${dx - 8} ${cy + dy} q 8 ${-3 + 5 * n} 16 ${2 * n}`} stroke={mix('#7BC060', '#5A4A2A', n)} strokeWidth={1} fill="none" opacity={0.7 * n} />
                </g>
              ))}
              {[[-58, 4], [-50, -2]].map(([dx, dy], i) => (
                <circle key={i} cx={dx} cy={cy + dy} r={3} fill="none" stroke={mix('#D8402A', '#8A4A3A', n)} strokeWidth={1.6} />
              ))}
              {/* mỡ: giọt vàng óng (nóng) */}
              {Array.from({ length: 16 }).map((_, i) => {
                const p = pt(i, 141, 0.95);
                const r = 1.2 + rnd(143, i) * 3;
                return (
                  <g key={i} opacity={1 - n}>
                    <ellipse cx={f2(p.x)} cy={f2(p.y)} rx={f2(r)} ry={f2(r * 0.5)} fill="#F6CB5E" opacity={0.75} />
                    <circle cx={f2(p.x + r * 0.3)} cy={f2(p.y - r * 0.15)} r={f2(r * 0.3)} fill="#FFF8E0" opacity={0.8} />
                  </g>
                );
              })}
              {/* nguội: nước đục, váng mỡ trắng đông loang thành mảng, viền mỡ bám quanh mép nước */}
              <g opacity={n}>
                <ellipse cx={0} cy={cy} rx={ex} ry={ey} fill="#B9AC8C" opacity={0.45} />
                {Array.from({ length: 6 }).map((_, i) => {
                  const p = pt(i, 191, 0.8);
                  return <path key={`m${i}`} d={blob(p.x, p.y, 14 + rnd(192, i) * 10, 193 + i)} fill="#6E5E44" opacity={0.18} />;
                })}
                <path d={blob(30, cy + 6, 34, 201)} fill="#ECE5D3" opacity={0.75} />
                <path d={blob(-10, cy + 12, 22, 202)} fill="#ECE5D3" opacity={0.7} />
                <path d={blob(-62, cy + 8, 16, 203)} fill="#ECE5D3" opacity={0.65} />
                {Array.from({ length: 16 }).map((_, i) => {
                  const p = pt(i, 151, 0.92);
                  const r = 2.5 + rnd(153, i) * 6;
                  return <path key={i} d={blob(p.x, p.y, r, 211 + i)} fill="#F6F1E4" opacity={0.9} />;
                })}
                {Array.from({ length: 24 }).map((_, i) => {
                  const p = pt(i, 161, 0.95);
                  return <circle key={`d${i}`} cx={f2(p.x)} cy={f2(p.y)} r={f2(0.8 + rnd(163, i) * 1.2)} fill="#FBF8EE" opacity={0.85} />;
                })}
                <ellipse cx={0} cy={cy} rx={ex - 2} ry={ey - 1} fill="none" stroke="#F2ECDD" strokeWidth={3.2} opacity={0.75} />
              </g>
              <path d={`M ${ex * 0.2} ${cy - ey * 0.7} A ${ex} ${ey} 0 0 1 ${ex * 0.85} ${cy - ey * 0.25}`} stroke="#FFF" strokeWidth={2.2} fill="none" opacity={0.45 * (1 - n)} />
            </g>
          </g>
        }
      />
      {/* nguội bỏ dở: vài sợi phở trương vắt qua miệng bát, rủ xuống thành ngoài */}
      {n > 0.02 ? (
        <g opacity={n}>
          {[[22, 0, 1], [34, 3, 0.85], [44, -2, 0.7]].map(([sx, dl, k], i) => {
            const d = `M ${sx - 6} ${f2(cy + ey * 0.55)} Q ${sx} ${f2(-h + 26)} ${sx + 4} ${f2(-h + 30)} q 5 ${f2(8 * k)} ${f2(2 + dl)} ${f2(16 * k)} q -3 ${f2(6 * k)} 1 ${f2(12 * k)}`;
            return (
              <g key={i}>
                <path d={d} stroke="#A89A78" strokeWidth={4.4} fill="none" strokeLinecap="round" />
                <path d={d} stroke="#E8DFC8" strokeWidth={2.8} fill="none" strokeLinecap="round" />
              </g>
            );
          })}
        </g>
      ) : null}
      {n < 0.98 ? <HoiNuoc x={0} y={cy - 10} t={t} o={1 - n} s={1.3} n={4} /> : null}
    </g>
  );
};

/** Ấm siêu tốc inox, (x,y) đáy giữa; den 0..1 đèn báo đỏ, hoi 0..1 hơi ở vòi. */
export const AmSieuToc: React.FC<{ x: number; y: number; s?: number; den?: number; hoi?: number; t?: number }> = ({ x, y, s = 1, den = 0, hoi = 0, t = 0 }) => {
  const dn = clamp(den);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={-10} cy={2} rx={66} ry={9} fill="#000" opacity={0.38} />
      <path d="M -58 0 L -54 -14 L 54 -14 L 58 0 Z" fill="#24242A" />
      <path d="M -54 -14 L 54 -14" stroke="#4A4A52" strokeWidth={2} />
      <path d="M 40 -126 Q 84 -126 82 -84 Q 80 -46 44 -36" stroke="#1E1E24" strokeWidth={15} fill="none" strokeLinecap="round" />
      <path d="M 40 -126 Q 84 -126 82 -84 Q 80 -46 44 -36" stroke={VD.rim} strokeWidth={1.6} fill="none" opacity={0.7} transform="translate(5 0)" />
      <path d="M -42 -112 L -70 -128 L -64 -134 L -40 -124 Z" fill="#9AA3A8" />
      <path d="M -70 -128 L -64 -134" stroke="#5E666A" strokeWidth={2} />
      {/* thân inox: dải sáng tối dọc cho ra chất kim loại */}
      <path d="M -50 -16 L -42 -130 L 42 -130 L 50 -16 Z" fill="#A9B2B8" />
      <path d="M -50 -16 L -42 -130 L -28 -130 L -34 -16 Z" fill="#5E666C" />
      <path d="M -34 -16 L -28 -130 L -18 -130 L -22 -16 Z" fill="#C9D1D6" opacity={0.8} />
      <path d="M 14 -16 L 12 -130 L 22 -130 L 26 -16 Z" fill="#E6ECEE" opacity={0.85} />
      <path d="M 32 -16 L 28 -130 L 34 -130 L 39 -16 Z" fill="#6E767C" opacity={0.6} />
      <path d="M -50 -16 L 50 -16" stroke="#4A5054" strokeWidth={2.4} />
      <path d="M -44 -130 Q 0 -150 44 -130 Z" fill="#26262C" />
      <rect x={-10} y={-150} width={20} height={9} rx={4} fill="#1A1A20" />
      <rect x={52} y={-52} width={12} height={16} rx={3} fill="#2E2E36" />
      <circle cx={58} cy={-44} r={3.6} fill={mix('#4A1E1A', '#FF4A2A', dn)} />
      {dn > 0.01 ? <circle cx={58} cy={-44} r={14} fill="url(#g3red)" opacity={0.8 * dn} /> : null}
      <path d="M 50 -16 L 42 -130" stroke={VD.rim} strokeWidth={1.8} opacity={0.85} />
      {hoi > 0.01 ? <HoiNuoc x={-70} y={-136} t={t} o={hoi} s={0.8} n={3} /> : null}
    </g>
  );
};

/** Đũa tre + thìa sứ (nhìn từ trên). */
export const DuaMuong: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    {[-14, -4].map((dy, i) => (
      <g key={i} transform={`rotate(${i * 1.5})`}>
        <path d={`M -120 ${dy + 6} L 116 ${dy + 7} L 116 ${dy + 10} L -120 ${dy + 12} Z`} fill="#000" opacity={0.3} />
        <path d={`M -120 ${dy - 3} L 116 ${dy - 1.4} L 116 ${dy + 1.4} L -120 ${dy + 3} Z`} fill="#C9A06A" />
        <path d={`M -120 ${dy - 3} L 116 ${dy - 1.4}`} stroke="#E8C98E" strokeWidth={1.2} />
        <path d={`M -120 ${dy + 3} L 116 ${dy + 1.4}`} stroke="#8E6A3A" strokeWidth={1} />
      </g>
    ))}
    <g transform="translate(-10 28)">
      <path d="M -84 4 Q -40 0 10 -2 L 10 6 Q -40 8 -84 10 Z" fill="#000" opacity={0.28} transform="translate(-4 6)" />
      <ellipse cx={34} cy={6} rx={30} ry={18} fill="#000" opacity={0.28} />
      <path d="M -84 -3 Q -40 -4 6 -5 L 8 5 Q -40 6 -84 5 Q -88 1 -84 -3 Z" fill={VD.su} />
      <path d="M -70 0 L -20 -1" stroke={VD.suXanh} strokeWidth={2} />
      <ellipse cx={30} cy={0} rx={30} ry={18} fill={VD.su} />
      <ellipse cx={32} cy={0} rx={23} ry={13} fill="#CFC8BA" />
      <path d="M 40 -12 A 22 13 0 0 1 54 2" stroke="#FFF" strokeWidth={2} fill="none" opacity={0.5} />
      <path d="M 60 -4 A 30 18 0 0 1 50 14" stroke={VD.rim} strokeWidth={1.4} fill="none" opacity={0.8} />
    </g>
  </g>
);

// ---------- cốc nước + giọt mật ----------
/** Cốc thuỷ tinh nước trong, (x,y) đáy giữa; giọt mật rơi, xuyên mặt nước, chìm thành giọt tròn nằm đáy (không loang). */
export const CocNuoc: React.FC<{ x: number; y: number; s?: number; t?: number; giotT?: number; loai?: 'mat' | 'xiro' }> = ({ x, y, s = 1, t = 0, giotT, loai = 'mat' }) => {
  const M = mauMat(loai);
  const wt = 36; // nửa miệng
  const wb = 29; // nửa đáy
  const H = 104;
  const lv = -74; // mặt nước
  const halfAt = (yy: number) => lerp(wb, wt, -yy / H);
  const wl = halfAt(lv) - 2;
  const bottomIn = -9;
  let drop: React.ReactNode = null;
  let ripple: React.ReactNode = null;
  if (giotT !== undefined) {
    const g = giotT;
    if (g < 0) {
      const fall = 4.5 * -g + 0.35 * g * g;
      const yd = lv - fall - 6;
      const e = clamp((4.5 + 0.7 * -g) / 18);
      drop = (
        <g transform={`translate(0 ${f2(yd)})`}>
          <path d={`M 0 ${f2(-9 - 10 * e)} C 3 ${f2(-4 - 4 * e)} 5.4 -1 5.4 2 A 5.4 5.4 0 0 1 -5.4 2 C -5.4 -1 -3 ${f2(-4 - 4 * e)} 0 ${f2(-9 - 10 * e)} Z`} fill={M.base} />
          <circle cx={1.8} cy={0.5} r={1.4} fill="#FFF6D8" opacity={0.85} />
        </g>
      );
    } else {
      const p = easeInOut(clamp(g / 46));
      const yd = lerp(lv + 4, bottomIn - 5, p);
      const rest = clamp((g - 40) / 8);
      const sq = g < 5 ? 1 - 0.25 * Math.sin((g / 5) * Math.PI) : 1;
      const trail = clamp(1 - g / 14);
      drop = (
        <g>
          {trail > 0 ? <path d={`M 0 ${lv} L 0 ${f2(yd - 4)}`} stroke={M.base} strokeWidth={1.2} opacity={0.45 * trail} /> : null}
          <ellipse cx={0} cy={bottomIn - 0.5} rx={7 * rest} ry={1.6 * rest} fill={M.sau} opacity={0.35 * rest} />
          <ellipse cx={0} cy={f2(yd + rest * 0.6)} rx={f2((5.2 * (1 + 0.15 * rest)) / sq)} ry={f2(5.2 * sq * (1 - 0.12 * rest))} fill={M.base} />
          <ellipse cx={-1.5} cy={f2(yd + 1.5)} rx={3} ry={1.6} fill={M.toi} opacity={0.6} />
          <circle cx={1.8} cy={f2(yd - 1.6)} r={1.3} fill="#FFF6D8" opacity={0.85} />
        </g>
      );
      if (g < 32) {
        ripple = (
          <g fill="none" stroke="#EAF6F8">
            {[0, 7].map((d0, i) => {
              const gg = g - d0;
              if (gg < 0) return null;
              const r = Math.min(wl, 3 + gg * 1.5);
              return <ellipse key={i} cx={0} cy={lv} rx={f2(r)} ry={f2(r * 0.16)} strokeWidth={1.1} opacity={0.65 * clamp(1 - gg / 26)} />;
            })}
            {g < 6
              ? [-1, 1].map((sd) => <circle key={sd} cx={f2(sd * (2 + g * 1.2))} cy={f2(lv - 2 - Math.sin((g / 6) * Math.PI) * 7)} r={1} fill="#EAF6F8" stroke="none" opacity={0.7} />)
              : null}
          </g>
        );
      }
    }
  }
  const wob = Math.sin(t / 9) * 0.6;
  const glass = `M ${-wt} ${-H} L ${-wb} 0 L ${wb} 0 L ${wt} ${-H}`;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={-8} cy={2} rx={42} ry={7} fill="#000" opacity={0.3} />
      <ellipse cx={-14} cy={2.5} rx={14} ry={2.5} fill="#FFF2D0" opacity={0.2} />
      <path d={`${glass} Z`} fill="#9FC3CF" opacity={0.1} />
      <path d={`M ${f2(-halfAt(lv) + 2)} ${lv} L ${-wb + 2} -4 L ${wb - 2} -4 L ${f2(halfAt(lv) - 2)} ${lv} Z`} fill="#7FB0C4" opacity={0.2} />
      {drop}
      <ellipse cx={0} cy={lv} rx={f2(wl)} ry={f2(4 + wob * 0.3)} fill="#CFE7EE" opacity={0.28} />
      <ellipse cx={0} cy={lv} rx={f2(wl)} ry={f2(4 + wob * 0.3)} fill="none" stroke="#E6F4F6" strokeWidth={0.9} opacity={0.6} />
      {ripple}
      <path d={`M ${-wb + 1} -1 L ${wb - 1} -1 L ${wb - 1.6} -8 Q 0 -6 ${-wb + 1.6} -8 Z`} fill="#CFE3EA" opacity={0.35} />
      <ellipse cx={0} cy={-H} rx={wt} ry={5.5} fill="none" stroke="#E6F2F4" strokeWidth={1.4} opacity={0.75} />
      <path d={glass} fill="none" stroke="#BFD6DC" strokeWidth={1.3} opacity={0.6} />
      <path d={`M ${wt - 6} ${-H + 8} L ${wb - 5} -10`} stroke="#FFF" strokeWidth={3.2} opacity={0.42} strokeLinecap="round" />
      <path d={`M ${-wt + 5} ${-H + 12} L ${-wb + 4} -14`} stroke="#FFF" strokeWidth={1.2} opacity={0.22} strokeLinecap="round" />
      <path d={`M ${wt} ${-H} L ${wb} 0`} stroke={VD.rim} strokeWidth={1.3} opacity={0.85} />
    </g>
  );
};

// ---------- hũ mắm tôm ----------
/** Hũ thuỷ tinh mắm tôm tím nâu, nắp nhựa trắng, nhãn trống; (x, y) = đáy giữa. */
export const HuMamTom: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse cx={-8} cy={2} rx={42} ry={6} fill="#000" opacity={0.35} />
    <path d="M -33 -76 L -33 -6 Q -33 0 -26 1.5 Q 0 4 26 1.5 Q 33 0 33 -6 L 33 -76 Q 33 -84 26 -86 L -26 -86 Q -33 -84 -33 -76 Z" fill="#2E3B3D" opacity={0.42} />
    <path d="M -30.5 -70 L -30.5 -6 Q -30.5 -3 -24 -2.4 Q 0 -0.4 24 -2.4 Q 30.5 -3 30.5 -6 L 30.5 -70 Z" fill="#86607A" />
    <path d="M -30.5 -70 L -16 -70 L -16 -2.4 L -30.5 -3 Z" fill="#5A3C50" opacity={0.6} />
    {Array.from({ length: 14 }).map((_, i) => (
      <ellipse key={i} cx={f2(-26 + rnd(161, i) * 52)} cy={f2(-66 + rnd(162, i) * 60)} rx={f2(2 + rnd(163, i) * 3)} ry={f2(1.2 + rnd(164, i) * 1.6)} fill={i % 2 ? '#A88094' : '#6E4A62'} opacity={0.6} />
    ))}
    <ellipse cx={0} cy={-70} rx={30.5} ry={2} fill="#A88094" opacity={0.8} />
    <rect x={-33} y={-56} width={66} height={32} fill="#DED6C4" />
    <rect x={-29} y={-52} width={58} height={24} fill="none" stroke="#B9AE96" strokeWidth={0.9} />
    <rect x={-33} y={-56} width={14} height={32} fill="#000" opacity={0.15} />
    <path d="M 21 -80 L 25 -80 L 25 -8 L 21 -8 Z" fill="#FFF" opacity={0.4} />
    <rect x={-31} y={-100} width={62} height={16} rx={2.4} fill="#DCD8D0" />
    <rect x={-31} y={-100} width={16} height={16} rx={2.4} fill="#A9A49A" opacity={0.7} />
    {Array.from({ length: 20 }).map((_, i) => (
      <path key={i} d={`M ${-29 + i * 3} -98 L ${-29 + i * 3} -86`} stroke="#B5B0A6" strokeWidth={0.7} opacity={0.6} />
    ))}
    <ellipse cx={0} cy={-100} rx={31} ry={3} fill="#EAE6DE" />
    <path d="M 33 -76 L 33 -6 M 31 -99 L 31 -85" stroke={VD.rim} strokeWidth={1.4} opacity={0.85} />
  </g>
);

// ---------- cánh tay vào cảnh insert ----------
export type KieuTay = 'mo' | 'chi' | 'nam' | 'cam' | 'ngon';
export type HuongTay = 'trai' | 'phai' | 'tren' | 'duoi';

/** Bàn tay găng (mitten) cục bộ: cổ tay ở (0,0), ngón hướng +y. sd = phía ngón cái (±1); omL = bề rộng vật đang ôm. */
const BanTay: React.FC<{ kieu: KieuTay; L: Look; sd: 1 | -1; lop: 'ca' | 'sau' | 'truoc'; sw: number; omL: number }> = ({ kieu, L, sd, lop, sw, omL }) => {
  const st = { fill: L.hand, stroke: L.line, strokeWidth: sw, strokeLinejoin: 'round' as const };
  const sau = lop !== 'truoc';
  const truoc = lop !== 'sau';
  if (kieu === 'chi') {
    return sau ? (
      <g>
        <rect x={-4} y={10} width={8} height={24} rx={4} {...st} />
        <path d="M -11 -2 Q -14 14 -6 18 L 7 18 Q 14 14 11 -2 Z" {...st} />
        <ellipse cx={sd * 10} cy={6} rx={4.5} ry={7} {...st} />
      </g>
    ) : null;
  }
  if (kieu === 'nam' || kieu === 'ngon') {
    return sau ? (
      <g>
        {kieu === 'ngon' ? <rect x={sd > 0 ? 6 : -14} y={-2} width={8} height={22} rx={4} transform={`rotate(${-sd * 32} ${sd * 10} 2)`} {...st} /> : null}
        <path d="M -12 -1 Q -15 12 -11 20 Q 0 25 11 20 Q 15 12 12 -1 Z" {...st} />
        <path d="M -8 19 q 2 3 4 0 M -2 21 q 2 3 4 0 M 4 19 q 2 3 4 0" stroke={L.line} strokeWidth={sw * 0.55} fill="none" opacity={0.55} />
        {kieu === 'nam' ? (
          <g transform={`scale(${sd} 1)`}>
            <path d="M 13 1 Q 3 4 -5 9 Q -9 12 -5 14.5 Q 4 13.5 12.5 10 Z" {...st} />
          </g>
        ) : null}
      </g>
    ) : null;
  }
  if (kieu === 'cam') {
    // lòng bàn tay áp mép phải vật (sau), bốn ngón găng quấn ngang mặt trước vật (trước), ngón cái ló phía bên kia
    const y1 = 6 + Math.max(14, omL * 0.78);
    return (
      <g>
        {sau ? (
          <g>
            <ellipse cx={sd * 13} cy={10 + omL * 0.4} rx={4.5} ry={8.5} transform={`rotate(${sd * -12} ${sd * 13} ${10 + omL * 0.4})`} {...st} />
            <path d="M -13 -2 Q -15 8 -12.5 14 L 12.5 14 Q 15 8 13 -2 Z" {...st} />
          </g>
        ) : null}
        {truoc ? (
          <g>
            <path d={`M -12.5 4 L -12.5 ${f2(y1 - 8)} Q -12.5 ${f2(y1)} -4 ${f2(y1)} L 4 ${f2(y1)} Q 12.5 ${f2(y1)} 12.5 ${f2(y1 - 8)} L 12.5 4 Q 0 1 -12.5 4 Z`} {...st} />
            <path d={`M ${-sd * 12.5} 6 L ${-sd * 12.5} ${f2(y1 - 8)}`} stroke="#000" strokeOpacity={0.1} strokeWidth={7} transform={`translate(${sd * 3.5} 0)`} />
            <path d={`M -4 ${f2(y1 - 7)} L -4 ${f2(y1 - 2)} M 3.5 ${f2(y1 - 7)} L 3.5 ${f2(y1 - 2)}`} stroke={L.line} strokeWidth={sw * 0.5} opacity={0.45} strokeLinecap="round" />
          </g>
        ) : null}
      </g>
    );
  }
  return sau ? (
    <g>
      <ellipse cx={sd * 11} cy={4} rx={5.5} ry={9.5} transform={`rotate(${sd * -30} ${sd * 11} 4)`} {...st} />
      <ellipse cx={0} cy={12} rx={12} ry={16} {...st} />
      <path d="M -4 20 L -4 26 M 3 21 L 3 27" stroke={L.line} strokeWidth={sw * 0.5} opacity={0.45} strokeLinecap="round" />
    </g>
  ) : null;
};

/**
 * Cánh tay đi vào cảnh INSERT từ mép khung tới lòng bàn tay ở (x, y), toạ độ màn hình 1920×1080. Bề rộng tay ~104·s,
 * găng tay ×4,8·s (như copy-paste S2/S4); viền sáng ấm rimR. Mặt tối của tay nằm phía xa nguồn sáng.
 */
export const CanhTay: React.FC<{
  tu: HuongTay;
  x: number;
  y: number;
  rot?: number;
  s?: number;
  kieu?: KieuTay;
  look?: Look;
  nho?: boolean;
  lop?: 'ca' | 'sau' | 'truoc';
  lat?: boolean;
  /** độ cong cánh tay (−1..1) */
  cong?: number;
  /** kieu 'cam': bề rộng vật đang ôm, px màn hình; (x, y) đặt ở mép vật phía tay vào */
  om?: number;
}> = ({ tu, x, y, rot = 0, s = 1, kieu = 'mo', look = LOOKS.ban, nho = false, lop = 'ca', lat = false, cong = 0.25, om = 110 }) => {
  const k = s * (nho ? 0.68 : 1);
  const A = 104 * k;
  const hs = 4.8 * k;
  const E: V = tu === 'trai' ? { x: -360, y: y + 220 } : tu === 'phai' ? { x: 2280, y: y + 220 } : tu === 'tren' ? { x: x + 240, y: -360 } : { x: x + 200, y: 1440 };
  const dl = Math.hypot(x - E.x, y - E.y) || 1;
  const u: V = { x: (x - E.x) / dl, y: (y - E.y) / dl };
  const ang = (Math.atan2(u.x, u.y) * 180) / Math.PI;
  const W: V = { x: x - u.x * 12 * hs, y: y - u.y * 12 * hs };
  let nrm: V = { x: -u.y, y: u.x };
  if (nrm.x - 0.6 * nrm.y > 0) nrm = { x: -nrm.x, y: -nrm.y }; // phía tối: ngược hướng sáng (phải, trên)
  const mid: V = { x: (W.x + E.x) / 2 + nrm.x * dl * 0.18 * cong, y: (W.y + E.y) / 2 + nrm.y * dl * 0.18 * cong };
  const d = `M ${f2(W.x)} ${f2(W.y)} Q ${f2(mid.x)} ${f2(mid.y)} ${f2(E.x)} ${f2(E.y)}`;
  const sd = ((tu === 'trai' || tu === 'tren' ? -1 : 1) * (lat ? -1 : 1)) as 1 | -1;
  return (
    <g filter="url(#rimR)">
      {lop !== 'truoc' ? (
        <g>
          <path d={d} stroke={look.line} strokeWidth={A + 18 * k} fill="none" strokeLinecap="round" />
          <path d={d} stroke={look.limb} strokeWidth={A} fill="none" strokeLinecap="round" />
          <path d={d} transform={`translate(${f2(nrm.x * A * 0.3)} ${f2(nrm.y * A * 0.3)})`} stroke="#000" strokeOpacity={0.09} strokeWidth={A * 0.36} fill="none" strokeLinecap="round" />
        </g>
      ) : null}
      <g transform={`translate(${f2(W.x)} ${f2(W.y)}) rotate(${f2(-ang + rot)}) scale(${f2(hs)})`}>
        <BanTay kieu={kieu} L={look} sd={sd} lop={lop} sw={2.3} omL={om / hs} />
      </g>
    </g>
  );
};

/** Ngón cái phóng to (khựng trên nút điện thoại rồi nhấn); (x, y) = đầu ngón, bam 0 lơ lửng → 1 nhấn. */
export const NgonCai: React.FC<{ x: number; y: number; rot?: number; s?: number; bam?: number; look?: Look }> = ({ x, y, rot = -28, s = 1, bam = 0, look = LOOKS.ban }) => {
  const b = clamp(bam);
  const lift = 1 - b;
  const k = s * (1 + 0.05 * lift);
  return (
    <g>
      <ellipse cx={x + (16 + 34 * lift) * s} cy={y + (34 + 40 * lift) * s} rx={(70 + 16 * lift) * s} ry={(40 + 10 * lift) * s} fill="#000" opacity={0.28 - 0.1 * lift} filter="url(#blur10)" />
      {b > 0.6 ? <ellipse cx={x} cy={y + 6 * s} rx={60 * s} ry={22 * s} fill="#000" opacity={0.25 * (b - 0.6) * 2.5} /> : null}
      <g filter="url(#rimR)">
        <g transform={`translate(${x} ${f2(y - 22 * lift * s)}) rotate(${rot}) scale(${f2(k * (1 + 0.03 * b))} ${f2(k * (1 - 0.04 * b))})`}>
          <path d="M -74 1000 L -74 70 Q -74 -12 0 -14 Q 74 -12 74 70 L 74 1000 Z" fill={look.hand} stroke={look.line} strokeWidth={9} strokeLinejoin="round" />
          <path d="M -74 1000 L -74 70 Q -74 -12 -20 -12 Q -52 30 -50 120 L -50 1000 Z" fill="#000" opacity={0.08} />
          <path d="M -40 72 Q -40 14 0 12 Q 40 14 40 72 Q 40 112 0 114 Q -40 112 -40 72 Z" fill={look.skinShade} opacity={0.55} stroke={look.line} strokeWidth={3} strokeOpacity={0.35} />
          <path d="M -30 40 Q 0 22 30 40" stroke="#FFF" strokeWidth={5} fill="none" opacity={0.35} strokeLinecap="round" />
          <path d="M -44 250 Q 0 262 44 250 M -36 272 Q 0 282 36 272" stroke={look.line} strokeWidth={4} fill="none" opacity={0.35} strokeLinecap="round" />
        </g>
      </g>
    </g>
  );
};

// ---------- giọt nước, hơi nước ----------
/** Giọt rơi từ (x, y); t = frame từ lúc rời. Chạm `san` thì toé rồi tan (10 frame). */
export const Giot: React.FC<{ x: number; y: number; t: number; g?: number; r?: number; mau?: string; san?: number; o?: number }> = ({ x, y, t, g = 0.8, r = 4, mau = '#BFE3F0', san, o = 0.85 }) => {
  if (t < 0) return null;
  const yd = y + 0.5 * g * t * t;
  if (san !== undefined && yd >= san) {
    const a = t - Math.sqrt((2 * (san - y)) / g);
    if (a > 10) return null;
    const q = a / 10;
    return (
      <g opacity={o * (1 - q)} fill={mau}>
        <ellipse cx={x} cy={san} rx={r * (1 + 2.5 * q)} ry={r * 0.35} fill="none" stroke={mau} strokeWidth={1.2} />
        {[-1, 1].map((sd) => (
          <circle key={sd} cx={x + sd * r * (1 + 3 * q)} cy={san - r * 2.4 * Math.sin(q * Math.PI)} r={r * 0.35} />
        ))}
      </g>
    );
  }
  const e = clamp((g * t) / 12);
  return (
    <g transform={`translate(${x} ${f2(yd)})`} opacity={o}>
      <path d={`M 0 ${f2(-r * (1.4 + 1.6 * e))} C ${f2(r * 0.6)} ${f2(-r * 0.8)} ${r} ${f2(-r * 0.2)} ${r} ${f2(r * 0.25)} A ${r} ${r} 0 0 1 ${-r} ${f2(r * 0.25)} C ${-r} ${f2(-r * 0.2)} ${f2(-r * 0.6)} ${f2(-r * 0.8)} 0 ${f2(-r * (1.4 + 1.6 * e))} Z`} fill={mau} />
      <circle cx={r * 0.35} cy={0} r={r * 0.28} fill="#FFF" opacity={0.85} />
    </g>
  );
};

/** Làn hơi nước bốc lên từ (x, y): n sợi uốn lượn, mỗi sợi sinh ra, lên cao, tan (chu kỳ 72 frame). */
export const HoiNuoc: React.FC<{ x: number; y: number; t: number; o?: number; s?: number; n?: number }> = ({ x, y, t, o = 1, s = 1, n = 3 }) => {
  if (o <= 0) return null;
  const P = 72;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} filter="url(#blur3)">
      {Array.from({ length: n }).map((_, i) => {
        const a = ((((t + (i * P) / n) % P) + P) % P) / P;
        const x0 = (i - (n - 1) / 2) * 16;
        const base = -a * 46;
        const pts = Array.from({ length: 6 }).map((__, j) => `${f2(x0 + Math.sin(t / 14 + j * 0.9 + i * 2.1) * (4 + j * 2.6))} ${f2(base - j * 22)}`);
        return <path key={i} d={`M ${pts.join(' L ')}`} stroke="#FFFFFF" strokeWidth={7 - a * 3} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={o * Math.sin(Math.PI * a) * 0.55} />;
      })}
    </g>
  );
};
