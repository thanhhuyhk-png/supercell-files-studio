import React from 'react';
import { lerp, rnd } from '../anim';
import { makeRoom, Box, Room } from '../room';
import { RoomShell, FloorShadow, WallClock, stand } from '../furnish';
import { Glow, LightVeil, Dust, WallTexture } from '../light';
import { Sun } from '../kit';
import { LEG_LEN } from '../rig';

/*
 * NHÀ MẸ Ở QUÊ (Goha, demo «mật ong giả»). Ba khu, dựng bằng room kit, mọi thứ là hàm thuần của t.
 * Nhà cấp bốn mái tôn hiện đại: tường vôi, chân tường ốp gạch men, nền gạch hoa, cửa gỗ hai cánh, chiếu hoa,
 * bóng đèn sợi đốt, ghế nhựa, xe máy, giàn hoa giấy. Hư cấu: không thương hiệu, không người thật, không vùng miền.
 *
 * Toạ độ: mỗi khu là makeRoom(điểm tụ, hộp tường sau, độ sâu); điểm R.P(u, v, w): u ngang 0..1, v xuống 0..1 (v = 1 là
 * sàn/nền), w về phía camera (0 = tường sau). Người đứng: stand(R, u, w) (k mặc định 0.62: người cao 0.62 hộp tường sau,
 * khoảng 1,6 m trên tường 2,6 m). Người ngồi: ngoiTai(y, x, scale, kiểu, { facing, yaw }) (engine/tu-the.ts), y là mặt
 * ngồi (sàn, chiếu, phản, bậc), chỉ đọc đúng khi nghiêng yaw ±0.5..0.9.
 *
 * 1) GIAN GIỮA: GIAN_GIUA = makeRoom({960,300}, tường sau 500-1420 x 230-640, 3.0). Camera cao (mắt ~2,1 m) nhìn xuống
 *    mâm. Trần cao: người ở đây cao 0.5 tường (GG_NEO.k), người đứng dùng stand(GIAN_GIUA, u, w, GG_NEO.k).
 *    Bàn thờ giữa tường sau (u .37-.63), ảnh thờ ông nội trên khám (960, 340-424), bát hương (960, 477), khói bay lên.
 *    Phản gỗ góc trái sau (phích, ấm chén), lịch đỏ, ảnh, đồng hồ, nón lá trên tường; tủ chè kính + ti vi tường trái;
 *    quạt cây góc trái sau; cửa ra hiên ở tường phải (w .22-.52) lộ trời chiều/đêm (prop time).
 *    Ba chiếu hoa (u .12-.88, w .41-.7), ba mâm cỗ ở w .55, u .29/.5/.71 (GG_NEO.mam ≈ (655|960|1265, 837)); mâm bên cạnh
 *    của bà Sáu + cháu trên chiếu nhỏ góc trái gần camera (GG_NEO.mamBaSau (306, 971)). Bóng đèn chính GG_NEO.bongDen
 *    (1077, 388), bóng phụ trên mâm trái (684, 416).
 *    Thứ tự vẽ khi có người ngồi:  <GianGiua mam={false}/> → mẹ đứng (w .3) → CHO_NGOI layer 'sau' → <MamCo/>
 *    → CHO_NGOI layer 'truoc' → bà Sáu, cháu → <Foreground><NhaQueTruoc kind="gian"/></Foreground> (ngoài nhóm camera).
 *    CHO_NGOI: 14 chỗ đã xếp xa → gần; mỗi chỗ { x, y (mặt chiếu), scale, facing, yaw, layer, u, w, ten? }; ten 'ban' là
 *    chỗ «bạn» cuối mâm (1575, 914). Vẽ: <Hero pose={ngoiTai(c.y, c.x, c.scale, 'xepBang', { facing: c.facing, yaw: c.yaw })} />.
 *    GG_NEO: meDung (1092, hông 630, scale .68; yaw -0.35, giơ armL vì yaw < 0, rim 'rimL'), banNgoi, baSau / chau (ngồi
 *    xếp bằng, y = mặt chiếu), mam, mamBaSau, bongDen, bongDen2, banThoAnh, batHuong, cua, k.
 *    Khung gợi ý: toàn gian giữa camT(960, 600, 1.0) (veil 0.32) · trung mẹ giơ chai camT(1050, 430, 2.0)
 *    · trung bạn cuối mâm camT(1400, 700, 1.9) · cận mâm bà Sáu camT(310, 830, 2.8).
 *
 * 2) BẬC CỬA BẾP: CUA_BEP = makeRoom({960,430}, mặt sau nhà 500-1420 x 150-740, 3.2), camera đứng ngoài sân sau.
 *    Cửa bếp u .44-.64 (x 905-1089, y 168-622) mở vào bếp tối (lò củi có than hồng, bếp ga, nồi, cột, can nước).
 *    Chiếu nghỉ trước cửa u .34-.7 mặt v .8 (cao ~0,26 m), bậc dưới u .3-.8 mặt v .9, rồi nền sân. Mái hiên tôn trên đầu,
 *    bóng đèn tròn ngay trên chỗ mẹ ngồi (nguồn sáng duy nhất). CB_NEO.meNgoi: ngoiTai(y, x, scale, 'them',
 *    { facing: 1, yaw: 0.6 }) (chân đặt lên bậc dưới), rimId 'rimR'. Khung: trung mẹ ngồi bậc camT(1075, 470, 1.8)
 *    · cận mẹ áp tai camT(1070, 395, 3.6) · rộng camT(960, 520, 1.05).
 *
 * 3) SÂN: SAN_ROOM = makeRoom({960,350}, mặt tiền 380-1300 x 160-610, 3.4). Mặt tiền nhà u -.35..72, hiên v .95 (w 0-.13);
 *    mái tôn che sân từ đỉnh tường ra tới w .62 (cột thép u .7, w .6), rỉ sét, dột ở SAN_NEO.giot. Bàn ghép dài u .17-.51,
 *    w .35-.43, mặt v .71; chai đặt theo chỉ số (0..36) nên tăng `chai` thì chai hiện lần lượt. Chậu hứng nước cạnh đầu bàn
 *    phải; mẹ đứng cạnh chậu (SAN_NEO.meDung, cảnh chốt: tay chắp armL/armR { a: -10, b: -70 }, headTilt ~10, rim 'rimL'
 *    ban đêm). Cổng sắt + giàn hoa giấy u .8-1.02 ở tường sau phải; nhà bà Sáu bên kia ngõ (w -.6). Đêm: bóng đèn dưới mái
 *    (SAN_NEO.bongDen) là nguồn chính, có thiêu thân. nha='baSau': sân nhà bà Sáu (tường xanh nhạt, ghế nhựa, chậu cây,
 *    bàn nhựa thấp), không mái tôn che sân, không dột; nhà mẹ ở xa. Người: stand(SAN_ROOM, u, w); đi từ cổng: nội suy
 *    SAN_NEO.duongMe (u, w) rồi stand. Khung: toàn sân chiều camT(960, 540, 1.0) · toàn sân đêm camT(900, 470, 1.15)
 *    (đêm nửa dưới nền rất tối, nên nâng khung) · trung bàn chai camT(600, 470, 1.8)
 *    · trung mẹ đứng cạnh bàn (chốt) camT(840, 520, 1.75) · trung bà Sáu dưới hiên (nha 'baSau') camT(700, 470, 1.8).
 *
 * Vật lẻ cho cận: BongDen (bóng đèn treo + dây + quầng; (x, y) là điểm treo), ChauHung (chậu nhựa có giọt rơi + sóng),
 * MaiTonGiot (mép mái tôn rỉ, giọt đọng và rơi). Tiền cảnh mờ: NhaQueTruoc vẽ theo toạ độ màn hình 1920x1080, đặt NGOÀI
 * nhóm camT và bọc <Foreground blur={10}>.
 */

type SP = { x: number; y: number };
const tron = (a: SP[]) => a.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
/** Độ dẹt (ry/rx) của một hình tròn nằm ngang ở độ cao v, độ sâu w, với camera cách tường sau D (px tường sau). */
const det = (r: Room, v: number, w: number, D = 1660) => Math.max(0.05, Math.abs(((lerp(r.back.y0, r.back.y1, v) - r.vp.y) * r.s(w)) / D));
const pha = (t: number, nhip: number, lech: number) => ((((t + lech) % nhip) + nhip) % nhip);

// ======================================================================================== vật dùng chung

/** Chai mật ong nhìn xa: thuỷ tinh vàng nhạt, mật sẫm bên trong, nắp, một vệt sáng. (x, y) là đáy chai. */
const ChaiXa: React.FC<{ x: number; y: number; s?: number; nap?: string; sang?: number }> = ({ x, y, s = 1, nap = '#A83A2C', sang = 0.55 }) => (
  <g transform={`translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${s.toFixed(3)})`}>
    <ellipse cx={4} cy={1} rx={14} ry={3.6} fill="#000" opacity={0.4} />
    <path d="M -10 0 L -10 -29 Q -10 -37 -4 -40 L -4 -46 L 4 -46 L 4 -40 Q 10 -37 10 -29 L 10 0 Z" fill="#C8A35A" />
    <path d="M -10 -25 L 10 -25 L 10 0 L -10 0 Z" fill="#A06A26" />
    <rect x={-10} y={-20} width={20} height={9} fill="#D8CBB0" opacity={0.55} />
    <rect x={-5.5} y={-53} width={11} height={8} rx={1.5} fill={nap} />
    <path d="M -6 -33 L -6 -4" stroke="#FFF0C8" strokeWidth={2.4} opacity={sang} strokeLinecap="round" />
    <path d="M 8 -29 L 8 0" stroke="#000" strokeWidth={4} opacity={0.2} />
  </g>
);

/** Một giọt dột: phồng ở (x, y0), rời ra, rơi theo trọng lực, chạm y1 đúng lúc giọt sau bắt đầu (chu kỳ `nhip` khung). */
const GiotRoi: React.FC<{ t: number; x: number; y0: number; y1: number; k?: number; nhip?: number; lech?: number; o?: number }> = ({ t, x, y0, y1, k = 1, nhip = 30, lech = 0, o = 0.9 }) => {
  const ph = pha(t, nhip, lech);
  const tach = nhip * 0.5;
  const r = k * (1.3 + 2.4 * (ph < tach ? ph / tach : 0.12));
  const out: React.ReactNode[] = [
    <path key="h" d={`M ${x - r} ${y0} Q ${x - r} ${y0 + r * 2.3} ${x} ${y0 + r * 2.7} Q ${x + r} ${y0 + r * 2.3} ${x + r} ${y0} Z`} fill="#D6E6EE" opacity={o * 0.85} />,
  ];
  if (ph >= tach) {
    const T = nhip - tach;
    const ft = ph - tach;
    const g = (2 * (y1 - y0)) / (T * T);
    const y = y0 + 0.5 * g * ft * ft;
    const len = Math.min(g * ft * 0.9, 52 * k);
    out.push(<path key="v" d={`M ${x} ${y - len} L ${x} ${y}`} stroke="#D6E6EE" strokeWidth={1.5 * k} opacity={o * 0.4} strokeLinecap="round" />);
    out.push(<ellipse key="d" cx={x} cy={y} rx={2.6 * k} ry={(3.6 + Math.min(4, g * ft * 0.06)) * k} fill="#E4F0F6" opacity={o} />);
  }
  return <g>{out}</g>;
};

/** Vòng sóng trên mặt nước nơi giọt rơi xuống (hai vòng gần nhất) và vài hạt bắn ngay sau mỗi lần chạm. */
const SongNuoc: React.FC<{ t: number; x: number; y: number; rmax: number; q: number; k?: number; nhip?: number; lech?: number }> = ({ t, x, y, rmax, q, k = 1, nhip = 30, lech = 0 }) => {
  const ph = pha(t, nhip, lech);
  const out: React.ReactNode[] = [];
  [ph, ph + nhip].forEach((a, i) => {
    const R = Math.min(rmax, (3 + a * 2) * k);
    const o = Math.max(0, 0.8 * (1 - a / (nhip * 1.5)));
    if (o > 0.02) out.push(<ellipse key={`a${i}`} cx={x} cy={y} rx={R} ry={R * q} fill="none" stroke="#E6F0F4" strokeWidth={1.5 * k} opacity={o} />);
    if (o > 0.1 && a > 4) out.push(<ellipse key={`b${i}`} cx={x} cy={y} rx={R * 0.55} ry={R * 0.55 * q} fill="none" stroke="#E6F0F4" strokeWidth={k} opacity={o * 0.6} />);
  });
  if (ph < 7) {
    [-1, 0.25, 1].forEach((d, i) => {
      const sx = x + d * ph * 1.7 * k;
      const sy = y - (ph * 4.6 - ph * ph * 0.7) * k;
      out.push(<circle key={`p${i}`} cx={sx} cy={sy} r={1.6 * k} fill="#E6F0F4" opacity={0.85 * (1 - ph / 7)} />);
    });
  }
  return <g>{out}</g>;
};

/** Khói hương: ba sợi uốn lượn bốc lên, toả rộng và nhạt dần lên cao. */
const KhoiHuong: React.FC<{ t: number; id: string; x: number; y: number; h: number; k?: number; o?: number }> = ({ t, id, x, y, h, k = 1, o = 0.55 }) => (
  <g style={{ mixBlendMode: 'screen' }}>
    <defs>
      <linearGradient id={`${id}kh`} gradientUnits="userSpaceOnUse" x1={0} y1={y} x2={0} y2={y - h}>
        <stop offset="0%" stopColor="#E8E2D8" stopOpacity={0.95} />
        <stop offset="55%" stopColor="#D8D2C8" stopOpacity={0.45} />
        <stop offset="100%" stopColor="#D8D2C8" stopOpacity={0} />
      </linearGradient>
    </defs>
    <g filter="url(#blur3)">
      {[-1, 0, 1].map((sI) => {
        let d = '';
        const n = 30;
        for (let i = 0; i <= n; i++) {
          const f = i / n;
          const amp = (1.5 + f * f * 34) * k;
          const xx = x + sI * 5 * k + Math.sin(f * 7.5 + sI * 1.9 - t * 0.11) * amp + Math.sin(f * 3.2 - t * 0.047 + sI) * amp * 0.7 + f * f * 26 * k * Math.sin(t / 70);
          d += `${i ? 'L' : 'M'} ${xx.toFixed(1)} ${(y - f * h).toFixed(1)} `;
        }
        return <path key={sI} d={d} stroke={`url(#${id}kh)`} strokeWidth={(2.2 + (sI + 1) * 0.8) * k} fill="none" opacity={o * (sI === 0 ? 1 : 0.7)} strokeLinecap="round" />;
      })}
    </g>
  </g>
);

/** Ghế nhựa quay mặt về camera, đặt bằng toạ độ phòng: lưng ở w, mặt ngồi tới w + dw. */
const GheNhua: React.FC<{ r: Room; u: number; w: number; mau?: string; dw?: number; du?: number; vSeat?: number; vBack?: number }> = ({ r, u, w, mau = '#A8382E', dw = 0.06, du = 0.042, vSeat = 0.82, vBack = 0.6 }) => {
  const P = r.P;
  const toi = mau === '#2F6A8A' ? '#204A62' : '#7A2620';
  const lung = `M ${P(u - du, vSeat, w).x} ${P(u - du, vSeat, w).y} L ${P(u - du * 1.08, vBack + 0.04, w).x} ${P(u - du * 1.08, vBack + 0.04, w).y} Q ${P(u, vBack - 0.03, w).x} ${P(u, vBack - 0.03, w).y} ${P(u + du * 1.08, vBack + 0.04, w).x} ${P(u + du * 1.08, vBack + 0.04, w).y} L ${P(u + du, vSeat, w).x} ${P(u + du, vSeat, w).y} Z`;
  const chan = [[-1, dw * 0.95], [1, dw * 0.95], [-1, 0.004], [1, 0.004]].map(([sx, dd], i) => {
    const a = P(u + sx * du * 0.95, vSeat, w + dd);
    const b = P(u + sx * du * 1.12, 1, w + dd + 0.006);
    return <path key={i} d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke={i < 2 ? mau : toi} strokeWidth={5.5 * r.s(w)} strokeLinecap="round" />;
  });
  const bo = P(u, 1, w + dw * 0.5);
  return (
    <g>
      <ellipse cx={bo.x + 6} cy={bo.y + 2} rx={(60 * r.s(w) * (r.back.x1 - r.back.x0)) / 920} ry={9 * r.s(w)} fill="#000" opacity={0.35} />
      {chan.slice(2)}
      <path d={lung} fill={toi} />
      {[0.66, 0.71, 0.76].map((v) => (
        <path key={v} d={`M ${P(u - du * 0.7, v, w).x} ${P(u - du * 0.7, v, w).y} L ${P(u + du * 0.7, v, w).x} ${P(u + du * 0.7, v, w).y}`} stroke="#000" strokeWidth={3 * r.s(w)} opacity={0.35} />
      ))}
      <polygon points={r.Q([[u - du, vSeat, w], [u + du, vSeat, w], [u + du * 1.12, vSeat, w + dw], [u - du * 1.12, vSeat, w + dw]])} fill={mau} />
      <polygon points={r.Q([[u - du * 1.12, vSeat, w + dw], [u + du * 1.12, vSeat, w + dw], [u + du * 1.12, vSeat + 0.02, w + dw], [u - du * 1.12, vSeat + 0.02, w + dw]])} fill={toi} />
      {chan.slice(0, 2)}
    </g>
  );
};

/** Cây cau: thân mảnh có đốt, tàu lá rủ, buồng cau. (x, y) gốc; h chiều cao (px). */
const CayCau: React.FC<{ x: number; y: number; h: number; k?: number; t: number; mau?: string; vien?: string }> = ({ x, y, h, k = 1, t, mau = '#232A22', vien }) => {
  const cong = 18 * k;
  const top = { x: x + cong, y: y - h };
  const sway = Math.sin(t / 47 + x) * 3;
  return (
    <g>
      <path d={`M ${x} ${y} Q ${x + cong * 0.2} ${y - h * 0.5} ${top.x} ${top.y}`} stroke={mau} strokeWidth={9 * k} fill="none" strokeLinecap="round" />
      {vien ? <path d={`M ${x + 4 * k} ${y} Q ${x + cong * 0.2 + 4 * k} ${y - h * 0.5} ${top.x + 4 * k} ${top.y}`} stroke={vien} strokeWidth={1.6 * k} fill="none" opacity={0.6} /> : null}
      {Array.from({ length: 9 }).map((_, i) => {
        const yy = y - h * (0.1 + i * 0.09);
        const xx = x + cong * 0.2 * (1 - Math.pow(1 - (y - yy) / h, 2)) + cong * Math.pow((y - yy) / h, 2) * 0.8;
        return <path key={i} d={`M ${xx - 5 * k} ${yy} L ${xx + 5 * k} ${yy}`} stroke="#000" strokeWidth={1.4 * k} opacity={0.35} />;
      })}
      <g transform={`rotate(${sway} ${top.x} ${top.y})`}>
        {[-150, -120, -95, -70, -45, -20, 10, 200, 230].map((deg, i) => {
          const a = (deg * Math.PI) / 180;
          const L = (92 + rnd(7, i) * 30) * k;
          const ex = top.x + Math.cos(a) * L;
          const ey = top.y + Math.sin(a) * L * 0.6 + 34 * k;
          const cx = top.x + Math.cos(a) * L * 0.5;
          const cy = top.y + Math.sin(a) * L * 0.5 - 18 * k;
          const la: React.ReactNode[] = [];
          for (let j = 1; j < 8; j++) {
            const f = j / 8;
            const px = (1 - f) * (1 - f) * top.x + 2 * (1 - f) * f * cx + f * f * ex;
            const py = (1 - f) * (1 - f) * top.y + 2 * (1 - f) * f * cy + f * f * ey;
            la.push(<path key={j} d={`M ${px} ${py} l ${-6 * k} ${16 * k} M ${px} ${py} l ${6 * k} ${15 * k}`} stroke={mau} strokeWidth={2.4 * k} strokeLinecap="round" />);
          }
          return (
            <g key={i}>
              <path d={`M ${top.x} ${top.y} Q ${cx} ${cy} ${ex} ${ey}`} stroke={mau} strokeWidth={3 * k} fill="none" />
              {la}
            </g>
          );
        })}
        {[[-6, 18], [4, 22], [-2, 28], [8, 30], [-9, 26]].map(([dx, dy], i) => (
          <circle key={i} cx={top.x + dx * k} cy={top.y + dy * k} r={4.5 * k} fill={mau} />
        ))}
      </g>
    </g>
  );
};

/** Bụi chuối: hai thân giả, lá to rủ, vài lá rách. (x, y) gốc. */
const BuiChuoi: React.FC<{ x: number; y: number; k?: number; t: number; mau?: string; mau2?: string; vien?: string; lat?: boolean }> = ({ x, y, k = 1, t, mau = '#2E4A2C', mau2 = '#3A5A34', vien, lat = false }) => {
  const f = lat ? -1 : 1;
  const leaves: [number, number, number][] = [
    [-120, 210, 0], [-60, 230, 1], [-15, 240, 0], [30, 220, 1], [80, 200, 0], [135, 180, 1], [-160, 170, 1],
  ];
  return (
    <g transform={`translate(${x} ${y}) scale(${f * k} ${k})`}>
      <ellipse cx={0} cy={4} rx={90} ry={14} fill="#000" opacity={0.35} />
      <path d="M -16 0 Q -20 -140 -8 -230 L 10 -230 Q 18 -140 16 0 Z" fill="#3A4A30" />
      <path d="M 22 0 Q 30 -90 40 -150 L 54 -148 Q 46 -80 44 0 Z" fill="#33422C" />
      {leaves.map(([deg, L, tone], i) => {
        const a = ((deg - 90) * Math.PI) / 180;
        const sw = Math.sin(t / 39 + i * 1.3) * 2.5;
        const bx = i % 2 ? 0 : 47;
        const by = i % 2 ? -225 : -145;
        const ex = bx + Math.cos(a) * L;
        const ey = by + Math.sin(a) * L * 0.55 + 60;
        const mx = bx + Math.cos(a) * L * 0.5;
        const my = by + Math.sin(a) * L * 0.5 - 30;
        const nx = -(ey - by);
        const ny = ex - bx;
        const nl = Math.hypot(nx, ny) || 1;
        const wv = 34;
        const p1 = { x: mx + (nx / nl) * wv, y: my + (ny / nl) * wv };
        const p2 = { x: mx - (nx / nl) * wv, y: my - (ny / nl) * wv };
        const rach = i === 2 || i === 5;
        return (
          <g key={i} transform={`rotate(${sw} ${bx} ${by})`}>
            <path d={`M ${bx} ${by} Q ${p1.x} ${p1.y} ${ex} ${ey} Q ${p2.x} ${p2.y} ${bx} ${by} Z`} fill={tone ? mau2 : mau} />
            {rach ? <path d={`M ${mx} ${my} L ${p1.x * 0.7 + mx * 0.3} ${p1.y * 0.7 + my * 0.3} M ${(mx + ex) / 2} ${(my + ey) / 2} L ${(p1.x + ex) / 2} ${(p1.y + ey) / 2}`} stroke="#1A2418" strokeWidth={3} /> : null}
            <path d={`M ${bx} ${by} Q ${mx} ${my} ${ex} ${ey}`} stroke="#1E2C1C" strokeWidth={3} fill="none" opacity={0.6} />
            {vien ? <path d={`M ${bx} ${by} Q ${p1.x} ${p1.y} ${ex} ${ey}`} stroke={vien} strokeWidth={2} fill="none" opacity={0.45} /> : null}
          </g>
        );
      })}
    </g>
  );
};

/** Giàn hoa giấy: từng chùm lá sẫm và hoa hồng sen dọc một đường cong (danh sách điểm), rủ xuống hai bên. */
const HoaGiay: React.FC<{ duong: SP[]; k?: number; seed?: number; t: number; toi?: number }> = ({ duong, k = 1, seed = 5, t, toi = 0 }) => {
  const out: React.ReactNode[] = [];
  const la = toi ? '#1E2A20' : '#2C4030';
  const hoa = toi ? ['#5A2A44', '#6A3050'] : ['#A8386C', '#C24C80', '#8E2E5C'];
  let n = 0;
  for (let i = 0; i < duong.length - 1; i++) {
    const a = duong[i];
    const b = duong[i + 1];
    for (let j = 0; j < 6; j++) {
      const f = j / 6;
      const x = lerp(a.x, b.x, f) + (rnd(seed, n) - 0.5) * 30 * k;
      const y = lerp(a.y, b.y, f) + (rnd(seed + 1, n) - 0.3) * 34 * k + Math.sin(t / 50 + n) * 1.5;
      out.push(<circle key={`l${n}`} cx={x} cy={y} r={(13 + rnd(seed + 2, n) * 12) * k} fill={la} />);
      n++;
    }
  }
  for (let i = 0; i < n * 1.4; i++) {
    const seg = Math.floor(rnd(seed + 3, i) * (duong.length - 1));
    const f = rnd(seed + 4, i);
    const a = duong[seg];
    const b = duong[seg + 1];
    const x = lerp(a.x, b.x, f) + (rnd(seed + 5, i) - 0.5) * 44 * k;
    const y = lerp(a.y, b.y, f) + (rnd(seed + 6, i) - 0.35) * 46 * k;
    out.push(<circle key={`h${i}`} cx={x} cy={y} r={(4 + rnd(seed + 7, i) * 5) * k} fill={hoa[i % hoa.length]} />);
  }
  return <g>{out}</g>;
};

// ======================================================================================== vật lẻ (xuất)

/** Toạ độ bóng đèn sau khi đu đưa: (x, y) điểm treo, dây dài len*s. */
const tamDen = (t: number, x: number, y: number, len: number, s: number, sway: number) => {
  const a = ((Math.sin(t / 34) * 2.4 + Math.sin(t / 13.7) * 0.5) * sway * Math.PI) / 180;
  return { x: x - Math.sin(a) * len * s, y: y + Math.cos(a) * len * s };
};

/**
 * Bóng đèn tròn sợi đốt vàng treo bằng dây điện: (x, y) là điểm treo, bóng ở dưới len px, s là cỡ bóng, đu đưa nhẹ theo t.
 * on 0..1 (tắt / sáng), glow nhân quầng sáng. Đặt LightVeil có lỗ ở bóng (khoảng 380*s) trong set.
 */
export const BongDen: React.FC<{ t: number; x: number; y: number; len?: number; s?: number; sway?: number; on?: number; glow?: number }> = ({ t, x, y, len = 120, s = 1, sway = 1, on = 1, glow = 1 }) => {
  const a = (Math.sin(t / 34) * 2.4 + Math.sin(t / 13.7) * 0.5) * sway;
  const by = y + len;
  const k = s;
  const c = tamDen(t, x, y, len + 6 * k, 1, sway);
  return (
    <g>
      <g transform={`rotate(${a.toFixed(3)} ${x} ${y})`}>
        <path d={`M ${x} ${y} L ${x} ${by - 24 * k}`} stroke="#120E0C" strokeWidth={2.6 * k} />
        <rect x={x - 7 * k} y={by - 28 * k} width={14 * k} height={16 * k} rx={2.5 * k} fill="#2A2420" />
        <rect x={x - 7 * k} y={by - 28 * k} width={3 * k} height={16 * k} fill="#6A5A48" opacity={0.6} />
        <path
          d={`M ${x - 5.5 * k} ${by - 12 * k} C ${x - 5.5 * k} ${by - 6 * k} ${x - 14 * k} ${by - 4 * k} ${x - 14 * k} ${by + 7 * k} A ${14 * k} ${14 * k} 0 0 0 ${x + 14 * k} ${by + 7 * k} C ${x + 14 * k} ${by - 4 * k} ${x + 5.5 * k} ${by - 6 * k} ${x + 5.5 * k} ${by - 12 * k} Z`}
          fill={on > 0.5 ? '#FFE4A0' : '#5E584E'}
        />
        {on > 0.5 ? <path d={`M ${x - 5 * k} ${by + 6 * k} Q ${x - 2.5 * k} ${by - 1 * k} ${x} ${by + 6 * k} Q ${x + 2.5 * k} ${by - 1 * k} ${x + 5 * k} ${by + 6 * k}`} stroke="#FFFBEA" strokeWidth={2 * k} fill="none" /> : null}
        <path d={`M ${x - 9 * k} ${by + 1 * k} Q ${x - 10 * k} ${by + 10 * k} ${x - 4 * k} ${by + 16 * k}`} stroke="#FFFFFF" strokeWidth={1.8 * k} fill="none" opacity={0.5 * on} />
      </g>
      {on > 0 ? (
        <g>
          <Glow x={c.x} y={c.y} r={70 * k} o={0.95 * on} />
          <Glow x={c.x} y={c.y} r={260 * k * glow} o={0.42 * on} />
        </g>
      ) : null}
    </g>
  );
};

const CHAU_MAU: Record<'do' | 'xanh', { than: string; toi: string; mieng: string; trong: string }> = {
  do: { than: '#9A3832', toi: '#6A2420', mieng: '#B4483E', trong: '#7A2C28' },
  xanh: { than: '#2E6888', toi: '#1E4660', mieng: '#3C7E9E', trong: '#24546E' },
};
/**
 * Chậu nhựa hứng nước dột: (x, y) là đáy chậu trên nền; size nhân cỡ (1 = rộng ~128 px); cao: giọt rơi từ cao bao nhiêu px
 * trên mặt nước (0 = không vẽ giọt, ví dụ khi set đã vẽ giọt từ mái); nhịp giọt `nhip` khung, lệch pha `lech`.
 */
export const ChauHung: React.FC<{ t: number; x: number; y: number; size?: number; cao?: number; mau?: 'do' | 'xanh'; nhip?: number; lech?: number; nuoc?: number; anh?: string }> = ({
  t, x, y, size = 1, cao = 320, mau = 'do', nhip = 30, lech = 0, nuoc = 0.65, anh = '#FFD9A0',
}) => {
  const k = size;
  const M = CHAU_MAU[mau];
  const rx = 64 * k;
  const rb = 47 * k;
  const h = 44 * k;
  const q = 0.3;
  const top = y - h;
  const wy = top + (1 - nuoc) * h * 0.85 + 3 * k;
  const wrx = lerp(rx, rb, (wy - top) / h) - 4 * k;
  return (
    <g>
      <ellipse cx={x + 10 * k} cy={y + 3 * k} rx={rb * 1.6} ry={rb * 0.38} fill="#000" opacity={0.42} />
      <ellipse cx={x} cy={top} rx={rx} ry={rx * q} fill={M.trong} />
      <ellipse cx={x} cy={wy} rx={wrx} ry={wrx * q} fill="#28343E" />
      <ellipse cx={x - wrx * 0.25} cy={wy - wrx * q * 0.2} rx={wrx * 0.35} ry={wrx * q * 0.22} fill={anh} opacity={0.22} />
      <SongNuoc t={t} x={x + 4 * k} y={wy} rmax={wrx * 0.92} q={q} k={k} nhip={nhip} lech={lech} />
      <path d={`M ${x - rx} ${top} A ${rx} ${rx * q} 0 0 0 ${x + rx} ${top} L ${x + rb} ${y} A ${rb} ${rb * q} 0 0 1 ${x - rb} ${y} Z`} fill={M.than} />
      <path d={`M ${x + rx * 0.35} ${top + rx * q * 0.9} L ${x + rb * 0.35} ${y + rb * q * 0.9} A ${rb} ${rb * q} 0 0 0 ${x + rb} ${y} L ${x + rx} ${top} A ${rx} ${rx * q} 0 0 1 ${x + rx * 0.35} ${top + rx * q * 0.9} Z`} fill={M.toi} opacity={0.7} />
      <path d={`M ${x - rx} ${top} A ${rx} ${rx * q} 0 0 0 ${x + rx} ${top}`} stroke={M.mieng} strokeWidth={5 * k} fill="none" />
      <path d={`M ${x - rx * 0.8} ${top + rx * q * 0.55} A ${rx} ${rx * q} 0 0 0 ${x - rx * 0.2} ${top + rx * q * 0.98}`} stroke={anh} strokeWidth={2 * k} fill="none" opacity={0.5} />
      {cao > 0 ? <GiotRoi t={t} x={x + 4 * k} y0={wy - cao} y1={wy} k={k} nhip={nhip} lech={lech} /> : null}
    </g>
  );
};

/**
 * Mép mái tôn rỉ nhìn từ dưới, cho cận cảnh dột: (x, y) giữa mép trước, rộng w, s cỡ sóng tôn; nước đọng ở các rãnh,
 * `giot` chỗ đang nhỏ giọt quanh giữa (hoặc đặt đúng x bằng giotX), rơi xuống dưới `cao` px. dem: tối, mép rọi vàng.
 */
export const MaiTonGiot: React.FC<{ t: number; x: number; y: number; w?: number; s?: number; cao?: number; giot?: number; giotX?: number[]; nhip?: number; dem?: boolean }> = ({
  t, x, y, w = 1200, s = 1, cao = 700, giot = 2, giotX, nhip = 30, dem = false,
}) => {
  const k = s;
  const pitch = 46 * k;
  const x0 = x - w / 2;
  const n = Math.ceil(w / pitch) + 1;
  const sau = 170 * k;
  const conv = (xx: number) => x + (xx - x) * 0.72;
  const mau = dem ? { a: '#3E3834', b: '#2C2724', vien: '#C89A62', ri: '#5A3420' } : { a: '#6A625A', b: '#4E4842', vien: '#E8B070', ri: '#8A4A28' };
  const song: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    const xa = x0 + i * pitch;
    song.push(<polygon key={`s${i}`} points={`${conv(xa)},${y - sau} ${conv(xa + pitch / 2)},${y - sau} ${xa + pitch / 2},${y} ${xa},${y}`} fill={mau.a} />);
    song.push(<polygon key={`t${i}`} points={`${conv(xa + pitch / 2)},${y - sau} ${conv(xa + pitch)},${y - sau} ${xa + pitch},${y} ${xa + pitch / 2},${y}`} fill={mau.b} />);
  }
  const ri: React.ReactNode[] = [];
  for (let i = 0; i < 26; i++) {
    const rx = x0 + rnd(81, i) * w;
    const ry = y - rnd(82, i) * sau * 0.9;
    ri.push(<ellipse key={`r${i}`} cx={rx} cy={ry} rx={(10 + rnd(83, i) * 30) * k} ry={(5 + rnd(84, i) * 10) * k} fill={mau.ri} opacity={0.35 + rnd(85, i) * 0.4} />);
  }
  const mep = (xx: number) => y + Math.sin(((xx - x0) / pitch) * Math.PI * 2) * 5 * k;
  let edge = `M ${x0} ${mep(x0)}`;
  for (let xx = x0; xx <= x0 + w; xx += 6) edge += ` L ${xx} ${mep(xx)}`;
  const day = `${edge} L ${x0 + w} ${y + 9 * k} L ${x0} ${y + 9 * k} Z`;
  const ranh = Array.from({ length: n }).map((_, i) => x0 + i * pitch + pitch * 0.25);
  // chỗ nhỏ giọt: rãnh gần nhất với từng x trong giotX, hoặc `giot` rãnh quanh giữa
  const ganNhat = (gx: number) => ranh.reduce((a, b) => (Math.abs(b - gx) < Math.abs(a - gx) ? b : a), ranh[0]);
  const nho = (giotX ?? Array.from({ length: Math.max(0, giot) }).map((_, i) => x + (i - (giot - 1) / 2) * pitch * 5)).map(ganNhat);
  return (
    <g>
      {song}
      {ri}
      {Array.from({ length: 6 }).map((_, i) => {
        const xx = x0 + (0.12 + rnd(86, i) * 0.76) * w;
        return <path key={`v${i}`} d={`M ${conv(xx)} ${y - sau} L ${xx} ${y}`} stroke={mau.ri} strokeWidth={(3 + rnd(87, i) * 5) * k} opacity={0.4} />;
      })}
      <path d={day} fill="#221E1C" />
      <path d={edge} stroke={mau.vien} strokeWidth={2.4 * k} fill="none" opacity={0.75} />
      {ranh.map((rx0, i) => (
        <ellipse key={`d${i}`} cx={rx0} cy={mep(rx0) + (2.5 + 1.5 * Math.sin(t / 9 + i)) * k} rx={2.4 * k} ry={(2.6 + 1.2 * Math.sin(t / 9 + i)) * k} fill="#D6E6EE" opacity={0.55} />
      ))}
      {nho.map((gx, i) => (
        <GiotRoi key={`g${i}`} t={t} x={gx} y0={mep(gx) + 3 * k} y1={mep(gx) + cao} k={k * 1.3} nhip={nhip} lech={i * 11} />
      ))}
    </g>
  );
};

// ======================================================================================== mâm cỗ

type MonProps = { x: number; y: number; k: number; q: number };
const DiaSu: React.FC<MonProps & { r: number }> = ({ x, y, k, q, r }) => (
  <g>
    <ellipse cx={x + 2 * k} cy={y + 2 * k} rx={r * k} ry={r * k * q} fill="#000" opacity={0.25} />
    <ellipse cx={x} cy={y} rx={r * k} ry={r * k * q} fill="#C9BFAC" />
    <ellipse cx={x} cy={y - 0.6 * k} rx={r * 0.72 * k} ry={r * 0.72 * k * q} fill="#B3A894" />
  </g>
);
const GaLuoc: React.FC<MonProps> = ({ x, y, k, q }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`}>
    <DiaSu x={0} y={0} k={1} q={q} r={30} />
    <path d="M -22 -2 Q -24 -22 -2 -22 Q 20 -22 22 -4 Q 14 6 -2 6 Q -18 6 -22 -2 Z" fill="#CF9440" />
    <path d="M -16 2 Q 0 8 18 -2 Q 12 6 -2 7 Z" fill="#A06A26" />
    <path d="M -8 -14 Q 4 -20 14 -12" stroke="#E2B060" strokeWidth={3} fill="none" strokeLinecap="round" />
    <path d="M -6 -8 Q 4 -4 12 -10" stroke="#A86E2C" strokeWidth={2} fill="none" />
    <path d="M 16 -6 L 26 -2 Q 30 2 26 4 L 18 2 Z" fill="#C88A38" />
    <circle cx={-22} cy={-12} r={5} fill="#C48A3A" />
    <path d="M 0 -24 q 6 -8 10 -2" stroke="#A8382A" strokeWidth={2.4} fill="none" strokeLinecap="round" />
    <path d="M -14 -20 l 6 -3 M -10 -22 l 7 -1" stroke="#3E5A30" strokeWidth={2} strokeLinecap="round" />
  </g>
);
const DiaXoi: React.FC<MonProps> = ({ x, y, k, q }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`}>
    <DiaSu x={0} y={0} k={1} q={q} r={28} />
    <path d="M -21 2 Q -20 -21 0 -23 Q 20 -21 21 2 Q 0 7 -21 2 Z" fill="#B04A36" />
    <path d="M -12 -14 Q -2 -20 8 -16" stroke="#C86A4A" strokeWidth={3.4} fill="none" strokeLinecap="round" />
    {[[-8, -6], [4, -10], [10, -2], [-2, -2], [-14, -2]].map(([a, b], i) => (
      <circle key={i} cx={a} cy={b} r={1.2} fill="#E0C090" />
    ))}
  </g>
);
const BatCanh: React.FC<MonProps> = ({ x, y, k, q }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`}>
    <ellipse cx={3} cy={8} rx={20} ry={20 * q} fill="#000" opacity={0.25} />
    <path d="M -24 -6 Q -22 12 0 13 Q 22 12 24 -6 Z" fill="#BDB4A3" />
    <path d="M -23 -1 Q 0 7 23 -1" stroke="#42607E" strokeWidth={2.4} fill="none" />
    <ellipse cx={0} cy={-6} rx={24} ry={24 * q} fill="#C9C0AE" />
    <ellipse cx={0} cy={-5.5} rx={21} ry={21 * q} fill="#5C6838" />
    {[[-8, -6], [6, -4], [0, -8], [10, -7]].map(([a, b], i) => (
      <ellipse key={i} cx={a} cy={b} rx={3.5} ry={1.4} fill="#7E9A48" />
    ))}
    <path d="M 8 -7 L 26 -16" stroke="#C9C0AE" strokeWidth={3} strokeLinecap="round" />
  </g>
);
const DiaNem: React.FC<MonProps> = ({ x, y, k, q }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`}>
    <DiaSu x={0} y={0} k={1} q={q} r={28} />
    {[-12, -6, 0, 6, 12].map((dx, i) => (
      <rect key={i} x={dx - 3} y={-14 + (i % 2) * 2} width={6.5} height={18} rx={3} fill="#A8622C" stroke="#6E3E1A" strokeWidth={1} transform={`rotate(${68 + i * 3} ${dx} ${-5})`} />
    ))}
    <path d="M -16 -4 l 5 -4 M 12 -10 l 6 -2" stroke="#3E5A30" strokeWidth={2} strokeLinecap="round" />
  </g>
);
const DiaGio: React.FC<MonProps> = ({ x, y, k, q }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`}>
    <DiaSu x={0} y={0} k={1} q={q} r={28} />
    {[-14, -7, 0, 7, 14].map((dx, i) => (
      <ellipse key={i} cx={dx} cy={-4 - Math.abs(dx) * 0.1} rx={7} ry={9} fill="#D2B2A2" stroke="#4E6A3A" strokeWidth={1.6} transform={`rotate(${dx * 1.2} ${dx} -4)`} />
    ))}
  </g>
);
const DiaRau: React.FC<MonProps> = ({ x, y, k, q }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`}>
    <DiaSu x={0} y={0} k={1} q={q} r={26} />
    {[[-12, -4, -30], [0, -8, 10], [10, -3, 40], [-4, -1, 70], [6, -10, -10], [-10, -10, 20]].map(([a, b, rr], i) => (
      <ellipse key={i} cx={a} cy={b} rx={9} ry={4.5} fill={i % 2 ? '#4E7A3E' : '#3E6634'} transform={`rotate(${rr} ${a} ${b})`} />
    ))}
  </g>
);
const BatCom: React.FC<MonProps & { dua?: number }> = ({ x, y, k, q, dua = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`}>
    <ellipse cx={2} cy={4} rx={10} ry={10 * q} fill="#000" opacity={0.25} />
    <path d="M -11 -3 Q -10 6 0 7 Q 10 6 11 -3 Z" fill="#B6AD9C" />
    <path d="M -10 -3 Q -9 -13 0 -14 Q 9 -13 10 -3 Z" fill="#E0D9CA" />
    {dua ? <path d={`M ${-14 * dua} 8 L ${20 * dua} -2 M ${-13 * dua} 10 L ${21 * dua} 1`} stroke="#C6A472" strokeWidth={1.6} strokeLinecap="round" /> : null}
  </g>
);
const ChenRuou: React.FC<MonProps> = ({ x, y, k, q }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`}>
    <path d="M -5 -6 L 5 -6 L 3.5 1 L -3.5 1 Z" fill="#C2B9A6" />
    <ellipse cx={0} cy={-6} rx={5} ry={5 * q} fill="#B8904E" />
  </g>
);

type Mon = { fx: number; fy: number; draw: (p: SP) => React.ReactNode };
/** Một mâm cỗ (mâm nhôm) nằm trên mặt phẳng ngang: tâm (cx, cy), bán kính rx, độ dẹt q. kieu 'nho': mâm ít món. */
const Mam: React.FC<{ cx: number; cy: number; rx: number; q: number; kieu?: 'du' | 'nho'; chai?: boolean }> = ({ cx, cy, rx, q, kieu = 'du', chai = false }) => {
  const ry = rx * q;
  const k = rx / 100;
  const mon: Mon[] =
    kieu === 'du'
      ? [
          { fx: -0.36, fy: -0.4, draw: (p) => <GaLuoc x={p.x} y={p.y} k={k} q={q} /> },
          { fx: 0.38, fy: -0.42, draw: (p) => <DiaXoi x={p.x} y={p.y} k={k} q={q} /> },
          { fx: 0.02, fy: -0.06, draw: (p) => <BatCanh x={p.x} y={p.y} k={k} q={q} /> },
          { fx: -0.44, fy: 0.3, draw: (p) => <DiaNem x={p.x} y={p.y} k={k} q={q} /> },
          { fx: 0.44, fy: 0.28, draw: (p) => <DiaGio x={p.x} y={p.y} k={k} q={q} /> },
          { fx: 0.0, fy: 0.5, draw: (p) => <DiaRau x={p.x} y={p.y} k={k} q={q} /> },
          { fx: -0.8, fy: -0.12, draw: (p) => <BatCom x={p.x} y={p.y} k={k} q={q} dua={1} /> },
          { fx: 0.8, fy: -0.12, draw: (p) => <BatCom x={p.x} y={p.y} k={k} q={q} dua={-1} /> },
          { fx: -0.62, fy: 0.62, draw: (p) => <BatCom x={p.x} y={p.y} k={k} q={q} dua={1} /> },
          { fx: 0.64, fy: 0.6, draw: (p) => <BatCom x={p.x} y={p.y} k={k} q={q} dua={-1} /> },
          { fx: -0.2, fy: 0.78, draw: (p) => <ChenRuou x={p.x} y={p.y} k={k} q={q} /> },
          { fx: 0.22, fy: 0.8, draw: (p) => <ChenRuou x={p.x} y={p.y} k={k} q={q} /> },
          { fx: 0.2, fy: 0.16, draw: (p) => <BatCom x={p.x} y={p.y} k={k * 0.7} q={q} /> },
        ]
      : [
          { fx: -0.34, fy: -0.38, draw: (p) => <DiaXoi x={p.x} y={p.y} k={k} q={q} /> },
          { fx: 0.36, fy: -0.36, draw: (p) => <GaLuoc x={p.x} y={p.y} k={k} q={q} /> },
          { fx: 0.0, fy: 0.12, draw: (p) => <BatCanh x={p.x} y={p.y} k={k} q={q} /> },
          { fx: -0.66, fy: 0.42, draw: (p) => <BatCom x={p.x} y={p.y} k={k} q={q} dua={1} /> },
          { fx: 0.66, fy: 0.42, draw: (p) => <BatCom x={p.x} y={p.y} k={k} q={q} dua={-1} /> },
          { fx: 0.3, fy: 0.75, draw: (p) => <ChenRuou x={p.x} y={p.y} k={k} q={q} /> },
        ];
  const sorted = [...mon].sort((a, b) => a.fy - b.fy);
  const at = (fx: number, fy: number): SP => ({ x: cx + fx * rx * 0.86, y: cy + fy * ry * 0.86 });
  return (
    <g>
      <ellipse cx={cx + 6 * k} cy={cy + 9 * k} rx={rx * 1.04} ry={ry * 1.25} fill="#000" opacity={0.4} />
      <ellipse cx={cx} cy={cy + 4 * k} rx={rx} ry={ry} fill="#5E5A56" />
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="#8C8781" />
      <ellipse cx={cx} cy={cy + 1.5 * k} rx={rx * 0.93} ry={ry * 0.93} fill="#6E6A65" />
      <path d={`M ${cx - rx * 0.9} ${cy - ry * 0.3} A ${rx} ${ry} 0 0 1 ${cx + rx * 0.9} ${cy - ry * 0.3}`} stroke="#E8C48A" strokeWidth={2 * k} fill="none" opacity={0.55} />
      {sorted.map((m, i) => (
        <g key={i}>{m.draw(at(m.fx, m.fy))}</g>
      ))}
      {chai ? (
        <g transform={`translate(${at(0.78, -0.7).x} ${at(0.78, -0.7).y}) scale(${k * 0.9})`}>
          <path d="M -7 0 L -7 -28 Q -7 -34 -3 -36 L -3 -46 L 3 -46 L 3 -36 Q 7 -34 7 -28 L 7 0 Z" fill="#5A6E4A" />
          <rect x={-4} y={-50} width={8} height={5} fill="#3A2A22" />
          <path d="M -4 -30 L -4 -4" stroke="#C8E0B0" strokeWidth={1.6} opacity={0.5} />
        </g>
      ) : null}
    </g>
  );
};

// ======================================================================================== 1) GIAN GIỮA

export const GIAN_GIUA = makeRoom({ x: 960, y: 300 }, { x0: 500, x1: 1420, y0: 230, y1: 640 }, 3.0);
const GGM = {
  wall: '#5A4A3C', side: '#493D32', ceiling: '#211915', floor: '#4C3430', lines: '#2C1E1B', men: '#3C4A47', menLine: '#28322F',
  hoa1: '#6A4A3A', hoa2: '#34443E',
};
type ChoNgoi = { x: number; y: number; scale: number; facing: 1 | -1; yaw: number; layer: 'sau' | 'truoc'; u: number; w: number; ten?: string };
/** Người trong gian giữa cao GG_K tường sau (trần cao ~3,2 m): đứng thì stand(GIAN_GIUA, u, w, GG_NEO.k). */
const GG_K = 0.5;
const cho = (u: number, w: number, facing: 1 | -1, yaw: number, layer: 'sau' | 'truoc' = 'sau', ten?: string): ChoNgoi => {
  const p = GIAN_GIUA.P(u, 1, w);
  return { x: p.x, y: p.y, scale: stand(GIAN_GIUA, u, w, GG_K).scale, facing, yaw, layer, u, w, ...(ten ? { ten } : {}) };
};
const MAM_W = 0.55;
const MAM_GG = [
  { u: 0.29, w: MAM_W },
  { u: 0.5, w: MAM_W },
  { u: 0.71, w: MAM_W },
];
/**
 * 14 chỗ ngồi quanh ba mâm, đã xếp từ xa đến gần: hàng sau mâm (3 người mỗi mâm, layer 'sau'), hai đầu, một chỗ giữa
 * hai mâm trái, và hàng trước chỉ ở góc phải + khe giữa mâm phải (layer 'truoc') để mâm luôn lộ ra.
 */
export const CHO_NGOI: ChoNgoi[] = [
  cho(0.23, 0.45, 1, 0.6), cho(0.29, 0.445, 1, 0.5), cho(0.35, 0.45, -1, -0.6),
  cho(0.44, 0.45, 1, 0.6), cho(0.5, 0.445, 1, 0.5), cho(0.56, 0.45, -1, -0.6),
  cho(0.65, 0.45, 1, 0.6), cho(0.71, 0.445, -1, -0.5), cho(0.77, 0.45, -1, -0.6),
  cho(0.165, 0.555, 1, 0.85), cho(0.835, 0.555, -1, -0.85), cho(0.395, 0.565, -1, -0.8),
  cho(0.605, 0.67, -1, -0.7, 'truoc'), cho(0.87, 0.67, -1, -0.7, 'truoc', 'ban'),
].sort((a, b) => a.y - b.y);

const GG_DEN1 = { x: GIAN_GIUA.P(0.6, 0, 0.32).x, y: GIAN_GIUA.P(0.6, 0, 0.32).y, len: GIAN_GIUA.P(0.6, 0.34, 0.32).y - GIAN_GIUA.P(0.6, 0, 0.32).y };
const GG_DEN2 = { x: GIAN_GIUA.P(0.3, 0, 0.5).x, y: GIAN_GIUA.P(0.3, 0, 0.5).y, len: GIAN_GIUA.P(0.3, 0.36, 0.5).y - GIAN_GIUA.P(0.3, 0, 0.5).y };
const sanNgoi = (u: number, w: number) => {
  const p = GIAN_GIUA.P(u, 1, w);
  return { x: p.x, y: p.y, scale: stand(GIAN_GIUA, u, w, GG_K).scale };
};

/** Neo của gian giữa (toạ độ thế giới). */
export const GG_NEO = {
  /** mẹ đứng giơ chai, giữa nhà dưới bóng đèn chính: pose { x, y, scale } + gợi ý yaw -0.35, giơ armL, rim 'rimL' */
  meDung: { ...stand(GIAN_GIUA, 0.615, 0.3, GG_K), u: 0.615, w: 0.3, yaw: -0.35 },
  /** tỉ lệ người so tường của gian giữa: stand(GIAN_GIUA, u, w, GG_NEO.k) */
  k: GG_K,
  /** «bạn» ngồi cuối mâm (cũng có trong CHO_NGOI, ten 'ban') */
  banNgoi: CHO_NGOI.find((c) => c.ten === 'ban') as ChoNgoi,
  /** bà Sáu và cháu ngồi xếp bằng ở mâm bên cạnh (chiếu nhỏ góc trái, gần camera), y là mặt chiếu; vẽ cùng layer 'truoc' */
  baSau: { ...sanNgoi(0.085, 0.74), facing: 1 as const, yaw: 0.6 },
  chau: { ...sanNgoi(0.195, 0.74), scale: sanNgoi(0.195, 0.74).scale * 0.72, facing: -1 as const, yaw: -0.6 },
  mamBaSau: GIAN_GIUA.P(0.14, 1, 0.74),
  /** tâm ba mâm cỗ trên chiếu */
  mam: MAM_GG.map((m) => GIAN_GIUA.P(m.u, 1, m.w)),
  /** bóng đèn chính (tâm bóng khi đứng yên) và bóng phụ trên mâm trái */
  bongDen: { x: GG_DEN1.x, y: GG_DEN1.y + GG_DEN1.len },
  bongDen2: { x: GG_DEN2.x, y: GG_DEN2.y + GG_DEN2.len },
  banThoAnh: { x: 960, y: 382 },
  batHuong: GIAN_GIUA.P(0.5, 0.58, 0.075),
  cua: GIAN_GIUA.P(1, 0.6, 0.37),
};

/** Ba mâm cỗ trên chiếu: vẽ sau người ngồi layer 'sau', trước layer 'truoc'. */
export const MamCo: React.FC = () => {
  const R = GIAN_GIUA;
  return (
    <g>
      {MAM_GG.map((m, i) => {
        const c = R.P(m.u, 1, m.w);
        return <Mam key={i} cx={c.x} cy={c.y - 3} rx={0.072 * 920 * R.s(m.w)} q={det(R, 1, m.w)} chai={i === 1} />;
      })}
      <Mam cx={GG_NEO.mamBaSau.x} cy={GG_NEO.mamBaSau.y - 3} rx={0.05 * 920 * R.s(0.74)} q={det(R, 1, 0.74)} kieu="nho" />
    </g>
  );
};

/** Cảnh nhìn qua cửa ra hiên (chiều tà hoặc đêm), vẽ trong hộp rồi cắt theo khung cửa. */
const NgoaiCua: React.FC<{ id: string; t: number; clip: string; x0: number; y0: number; x1: number; y1: number; dem: boolean }> = ({ id, t, clip, x0, y0, x1, y1, dem }) => {
  const W = x1 - x0;
  const H = y1 - y0;
  const san = y0 + H * 0.68;
  return (
    <g>
      <defs>
        <clipPath id={`${id}ccl`}>
          <polygon points={clip} />
        </clipPath>
        <linearGradient id={`${id}cs`} x1="0" y1={y0} x2="0" y2={san} gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor={dem ? '#0C1028' : '#3A2858'} />
          <stop offset="60%" stopColor={dem ? '#18203E' : '#A0506A'} />
          <stop offset="100%" stopColor={dem ? '#26284A' : '#F0985A'} />
        </linearGradient>
      </defs>
      <g clipPath={`url(#${id}ccl)`}>
        <rect x={x0} y={y0} width={W} height={H} fill={`url(#${id}cs)`} />
        {dem ? <circle cx={x0 + W * 0.66} cy={y0 + H * 0.2} r={9} fill="#E8E2D0" opacity={0.85} /> : <Sun x={x0 + W * 0.6} y={san - 18} r={24} t={t} rays={false} />}
        <CayCau x={x0 + W * 0.3} y={san + 10} h={H * 0.62} k={0.55} t={t} mau={dem ? '#0E1018' : '#2A1E2C'} />
        <CayCau x={x0 + W * 0.82} y={san + 14} h={H * 0.5} k={0.45} t={t + 20} mau={dem ? '#0E1018' : '#2A1E2C'} />
        <BuiChuoi x={x0 + W * 0.95} y={san + 30} k={0.45} t={t} mau={dem ? '#0E1418' : '#2A2A26'} mau2={dem ? '#121820' : '#33302A'} lat />
        <rect x={x0} y={san - 4} width={W} height={18} fill={dem ? '#14141E' : '#3A2A2E'} />
        {Array.from({ length: 9 }).map((_, i) => (
          <rect key={i} x={x0 + i * (W / 8)} y={san - 26} width={3} height={26} fill={dem ? '#14141E' : '#3A2A2E'} />
        ))}
        <rect x={x0} y={san + 14} width={W} height={H} fill={dem ? '#1A1820' : '#6A4A3C'} />
        {!dem ? <rect x={x0} y={san + 14} width={W} height={H * 0.4} fill="#F0A060" opacity={0.25} /> : null}
        <rect x={x0} y={san + 70} width={W} height={H} fill={dem ? '#221E22' : '#4E3A34'} />
        <rect x={x0 + W * 0.12} y={y0} width={26} height={san + 70 - y0} fill={dem ? '#0E0C10' : '#2A1E22'} />
        {dem ? <rect x={x0 + W * 0.7} y={san - 60} width={14} height={10} fill="#FFC27A" opacity={0.8} /> : null}
      </g>
    </g>
  );
};

/** Gian giữa ngày giỗ: bàn thờ, khói hương, ba mâm cỗ trên chiếu, phản, tủ chè, cửa ra hiên. time: trời ngoài cửa. */
export const GianGiua: React.FC<{ t: number; id: string; veil?: number; time?: 'chieu' | 'dem'; mam?: boolean }> = ({ t, id, veil = 0.42, time = 'chieu', mam = true }) => {
  const R = GIAN_GIUA;
  const { P, Q } = R;
  const B = (u: number, v: number) => P(u, v, 0);
  const dem = time === 'dem';
  const nhap = (i: number) => 0.82 + 0.18 * Math.sin(t * 0.9 + i * 2.1 + Math.sin(t * 0.37 + i) * 1.6);

  // nền gạch hoa: mỗi ô một hoa văn quả trám hai lớp
  const hoa: React.ReactNode[] = [];
  for (let i = 0; i < 12; i++) {
    for (let j = 0; j < 14; j++) {
      const u = (i + 0.5) / 12;
      const w = (j + 0.5) / 14;
      const du = 0.34 / 12;
      const dw = 0.34 / 14;
      hoa.push(<polygon key={`h${i}-${j}`} points={Q([[u - du, 1, w], [u, 1, w - dw], [u + du, 1, w], [u, 1, w + dw]])} fill={GGM.hoa1} />);
      hoa.push(<polygon key={`k${i}-${j}`} points={Q([[u - du * 0.45, 1, w], [u, 1, w - dw * 0.45], [u + du * 0.45, 1, w], [u, 1, w + dw * 0.45]])} fill={GGM.hoa2} />);
    }
  }
  // chân tường ốp gạch men: tường sau và hai tường bên (trừ khoảng cửa)
  const men: React.ReactNode[] = [];
  const ym = B(0, 0.8).y;
  men.push(<rect key="mb" x={R.back.x0} y={ym} width={R.back.x1 - R.back.x0} height={R.back.y1 - ym} fill={GGM.men} />);
  for (let x = R.back.x0; x < R.back.x1; x += 36) men.push(<path key={`mx${x}`} d={`M ${x} ${ym} L ${x} ${R.back.y1}`} stroke={GGM.menLine} strokeWidth={2} />);
  for (const v of [0.85, 0.9, 0.95]) men.push(<path key={`mv${v}`} d={`M ${R.back.x0} ${B(0, v).y} L ${R.back.x1} ${B(0, v).y}`} stroke={GGM.menLine} strokeWidth={2} />);
  men.push(<polygon key="ml" points={Q([[0, 0.8, 0], [0, 0.8, 1], [0, 1, 1], [0, 1, 0]])} fill={GGM.men} />);
  men.push(<polygon key="mr1" points={Q([[1, 0.8, 0], [1, 0.8, 0.22], [1, 1, 0.22], [1, 1, 0]])} fill={GGM.men} />);
  men.push(<polygon key="mr2" points={Q([[1, 0.8, 0.52], [1, 0.8, 1], [1, 1, 1], [1, 1, 0.52]])} fill={GGM.men} />);
  for (const v of [0.85, 0.9, 0.95]) {
    men.push(<path key={`ml${v}`} d={`M ${P(0, v, 0).x} ${P(0, v, 0).y} L ${P(0, v, 1).x} ${P(0, v, 1).y}`} stroke={GGM.menLine} strokeWidth={2} />);
    men.push(<path key={`mr${v}`} d={`M ${P(1, v, 0).x} ${P(1, v, 0).y} L ${P(1, v, 0.22).x} ${P(1, v, 0.22).y} M ${P(1, v, 0.52).x} ${P(1, v, 0.52).y} L ${P(1, v, 1).x} ${P(1, v, 1).y}`} stroke={GGM.menLine} strokeWidth={2} />);
  }
  for (let w = 0.04; w < 1; w += 0.045) {
    men.push(<path key={`mlw${w}`} d={`M ${P(0, 0.8, w).x} ${P(0, 0.8, w).y} L ${P(0, 1, w).x} ${P(0, 1, w).y}`} stroke={GGM.menLine} strokeWidth={2} />);
    if (w < 0.22 || w > 0.52) men.push(<path key={`mrw${w}`} d={`M ${P(1, 0.8, w).x} ${P(1, 0.8, w).y} L ${P(1, 1, w).x} ${P(1, 1, w).y}`} stroke={GGM.menLine} strokeWidth={2} />);
  }

  // phông thờ đỏ, dây đèn nháy viền quanh
  const pa = B(0.36, 0.06);
  const pb = B(0.64, 0.58);
  const den: React.ReactNode[] = [];
  const chuVi: SP[] = [];
  const nX = 16;
  const nY = 11;
  for (let i = 0; i <= nX; i++) chuVi.push({ x: lerp(pa.x, pb.x, i / nX), y: pa.y + 8 });
  for (let i = 1; i <= nY; i++) chuVi.push({ x: pb.x - 8, y: lerp(pa.y + 8, pb.y - 30, i / nY) });
  for (let i = 1; i <= nY; i++) chuVi.push({ x: pa.x + 8, y: lerp(pa.y + 8, pb.y - 30, i / nY) });
  const MAU_NHAY = ['#FF6A4A', '#FFD25A', '#7ADA7A', '#6AB4FF'];
  chuVi.forEach((p, i) => {
    const on = (i + Math.floor(t / 7)) % 3 !== 0;
    den.push(<circle key={`dn${i}`} cx={p.x} cy={p.y} r={3.2} fill={on ? MAU_NHAY[i % 4] : '#3A2A2A'} opacity={on ? 0.95 : 0.8} />);
  });

  // bàn thờ: tủ thờ, khám, ảnh thờ, đồ thờ
  const mat = 0.58; // mặt tủ thờ
  const tren = (u: number, w: number) => P(u, mat, w);
  const den1 = tren(0.395, 0.07);
  const den2 = tren(0.605, 0.07);
  const bh = tren(0.5, 0.075);
  const lo = tren(0.435, 0.06);
  const qua = tren(0.565, 0.068);
  const anhB = P(0.5, 0.47, 0.02);
  const AW = 64;
  const AH = 84;
  const ax = anhB.x - AW / 2;
  const ay = anhB.y - AH;

  // cửa ra hiên ở tường phải
  const cuaPts = Q([[1, 0.16, 0.22], [1, 0.16, 0.52], [1, 1, 0.52], [1, 1, 0.22]]);
  const c0 = P(1, 0.16, 0.22);
  const c1 = P(1, 1, 0.52);

  const veilHoles: [number, number, number][] = [
    [GG_NEO.bongDen.x, GG_NEO.bongDen.y + 90, 500],
    [GG_NEO.bongDen2.x, GG_NEO.bongDen2.y + 90, 420],
    [960, 430, 250],
    [P(1, 0.6, 0.37).x - 40, P(1, 0.6, 0.37).y, 250],
    [P(0.84, 1, 0.42).x, P(0.84, 1, 0.42).y, 260],
    [P(0.14, 1, 0.74).x, P(0.14, 1, 0.74).y - 120, 300],
  ];
  const tu = { u0: 0, u1: 0.065, v0: 0.62, w0: 0.24, w1: 0.52 };
  const quat = P(0.05, 1, 0.21);
  const qk = R.s(0.21) / 1.25;
  const quay = t * 0.9;
  const nghien = Math.sin(t / 40) * 0.25;

  return (
    <g>
      <RoomShell r={R} id={id} floor="tiles" wall={GGM.wall} side={GGM.side} floorC={GGM.floor} ceiling={GGM.ceiling} lines={GGM.lines} />
      {hoa}
      {men}
      <path d={`M ${R.back.x0} ${ym} L ${R.back.x1} ${ym}`} stroke="#6E7A72" strokeWidth={2} opacity={0.5} />
      {/* xà gỗ trên trần */}
      {[0.14, 0.32, 0.5, 0.7].map((w) => (
        <g key={`xa${w}`}>
          <polygon points={Q([[0, 0, w], [1, 0, w], [1, 0, w + 0.025], [0, 0, w + 0.025]])} fill="#140F0C" />
          <polygon points={Q([[0, 0, w + 0.025], [1, 0, w + 0.025], [1, 0.03, w + 0.025], [0, 0.03, w + 0.025]])} fill="#3A2820" />
        </g>
      ))}

      {/* tường sau bên trái: lịch đỏ, ảnh gia đình, bằng khen */}
      {(() => {
        const l = B(0.165, 0.14);
        return (
          <g>
            <rect x={l.x - 30} y={l.y} width={60} height={96} rx={3} fill="#7E2622" />
            <rect x={l.x - 30} y={l.y} width={60} height={96} rx={3} fill="none" stroke="#B8903E" strokeWidth={2.5} />
            <rect x={l.x - 22} y={l.y + 10} width={44} height={20} fill="#9A3A2E" />
            <circle cx={l.x} cy={l.y + 20} r={6} fill="#C8A048" opacity={0.8} />
            <rect x={l.x - 19} y={l.y + 38} width={38} height={46} fill="#CDBFA6" />
            {[0, 1, 2, 3].map((r) => (
              <path key={r} d={`M ${l.x - 13} ${l.y + 48 + r * 9} L ${l.x + 13} ${l.y + 48 + r * 9}`} stroke="#8A7A64" strokeWidth={2} opacity={0.6} />
            ))}
            <path d={`M ${l.x} ${l.y} L ${l.x} ${l.y - 12}`} stroke="#1A1210" strokeWidth={2} />
          </g>
        );
      })()}
      {([
        [0.05, 0.2, 46, 58, '#56606A'],
        [0.27, 0.22, 52, 40, '#6A5A48'],
        [0.27, 0.36, 40, 34, '#4E5E54'],
      ] as [number, number, number, number, string][]).map(([u, v, w, h, c], i) => {
        const p = B(u, v);
        return (
          <g key={`kh${i}`}>
            <rect x={p.x - w / 2} y={p.y} width={w} height={h} fill="#1E1612" />
            <rect x={p.x - w / 2 + 5} y={p.y + 5} width={w - 10} height={h - 10} fill={c} />
            {i === 0 ? (
              <g>
                <circle cx={p.x - 8} cy={p.y + 22} r={7} fill="#B8AC98" />
                <circle cx={p.x + 9} cy={p.y + 24} r={7} fill="#B8AC98" />
                <rect x={p.x - 17} y={p.y + 31} width={34} height={16} fill="#3A3640" />
              </g>
            ) : i === 1 ? (
              <rect x={p.x - 16} y={p.y + 12} width={32} height={16} fill="#B8A57A" opacity={0.6} />
            ) : null}
          </g>
        );
      })}
      {/* tường sau bên phải: cửa buồng có rèm hoa, đồng hồ, nón lá */}
      {(() => {
        const a = B(0.66, 0.2);
        const b = B(0.82, 1);
        const sw = Math.sin(t / 45) * 3;
        return (
          <g>
            <rect x={a.x - 8} y={a.y - 8} width={b.x - a.x + 16} height={b.y - a.y + 8} fill="#2A1A14" />
            <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} fill="#0E0A0A" />
            <rect x={a.x} y={a.y} width={b.x - a.x} height={14} fill="#1A1210" />
            <path d={`M ${a.x} ${a.y + 6} L ${a.x + 60} ${a.y + 6} Q ${a.x + 70 + sw} ${a.y + 200} ${a.x + 46 + sw} ${b.y - 20} L ${a.x} ${b.y - 20} Z`} fill="#4E3242" />
            {[0.3, 0.55, 0.8].map((f, i) => (
              <path key={i} d={`M ${a.x + 60 * f} ${a.y + 8} Q ${a.x + 66 * f + sw} ${a.y + 200} ${a.x + 50 * f + sw} ${b.y - 22}`} stroke="#3A2432" strokeWidth={5} fill="none" />
            ))}
            {Array.from({ length: 14 }).map((_, i) => (
              <circle key={i} cx={a.x + 8 + rnd(91, i) * 44} cy={a.y + 20 + rnd(92, i) * (b.y - a.y - 60)} r={3} fill="#8A5A6A" opacity={0.7} />
            ))}
            <path d={`M ${b.x} ${a.y + 6} L ${b.x - 34} ${a.y + 6} Q ${b.x - 40 - sw} ${a.y + 200} ${b.x - 28 - sw} ${b.y - 20} L ${b.x} ${b.y - 20} Z`} fill="#46303C" />
          </g>
        );
      })()}
      <WallClock x={B(0.74, 0.09).x} y={B(0.74, 0.09).y} r={21} t={t} />
      {(() => {
        const n = B(0.92, 0.28);
        return (
          <g>
            <path d={`M ${n.x} ${n.y - 34} L ${n.x - 46} ${n.y + 10} Q ${n.x} ${n.y + 22} ${n.x + 46} ${n.y + 10} Z`} fill="#9A8456" />
            <path d={`M ${n.x} ${n.y - 34} L ${n.x - 46} ${n.y + 10}`} stroke="#B89E66" strokeWidth={2} />
            {[-30, -15, 0, 15, 30].map((d) => (
              <path key={d} d={`M ${n.x} ${n.y - 34} L ${n.x + d} ${n.y + 14}`} stroke="#7A6644" strokeWidth={1.2} opacity={0.7} />
            ))}
            <path d={`M ${n.x - 30} ${n.y + 12} Q ${n.x - 10} ${n.y + 40} ${n.x + 8} ${n.y + 14}`} stroke="#5A3A4A" strokeWidth={2.5} fill="none" />
          </g>
        );
      })()}

      {/* phông thờ */}
      <rect x={pa.x} y={pa.y} width={pb.x - pa.x} height={pb.y - pa.y} fill="#4E1A18" />
      <rect x={pa.x + 14} y={pa.y + 14} width={pb.x - pa.x - 28} height={pb.y - pa.y - 28} fill="none" stroke="#8A6A30" strokeWidth={3} />
      <circle cx={960} cy={anhB.y - AH / 2} r={70} fill="#6A2620" />
      <circle cx={960} cy={anhB.y - AH / 2} r={70} fill="none" stroke="#9A7A3A" strokeWidth={3} />
      {Array.from({ length: 16 }).map((_, i) => (
        <path key={`tia${i}`} d={`M 960 ${anhB.y - AH / 2} L ${960 + Math.cos((i / 16) * Math.PI * 2) * 66} ${anhB.y - AH / 2 + Math.sin((i / 16) * Math.PI * 2) * 66}`} stroke="#8A5A2A" strokeWidth={2} opacity={0.5} />
      ))}
      {[pa.x + 34, pb.x - 34].map((x, i) => (
        <path key={`rong${i}`} d={`M ${x} ${pa.y + 40} Q ${x + (i ? -16 : 16)} ${pa.y + 90} ${x} ${pa.y + 140} Q ${x + (i ? 16 : -16)} ${pa.y + 180} ${x} ${pb.y - 40}`} stroke="#9A7A3A" strokeWidth={4} fill="none" opacity={0.6} />
      ))}
      {den}

      {/* cửa ra hiên (tường phải): cảnh ngoài, khung, cánh xa mở vuông góc, cánh gần áp tường */}
      <NgoaiCua id={id} t={t} clip={cuaPts} x0={c0.x - 10} y0={c0.y - 10} x1={c1.x + 10} y1={c1.y + 10} dem={dem} />
      <polygon points={Q([[1, 0.16, 0.22], [1.035, 0.16, 0.22], [1.035, 1, 0.22], [1, 1, 0.22]])} fill={dem ? '#3A3036' : '#8A5E48'} />
      <polygon points={Q([[1, 0.14, 0.2], [1, 0.14, 0.54], [1, 0.16, 0.54], [1, 0.16, 0.2]])} fill="#2A1A14" />
      <polygon points={Q([[1, 0.16, 0.52], [1, 1, 0.52], [1, 1, 0.545], [1, 0.16, 0.545]])} fill="#2A1A14" />
      <polygon points={Q([[0.845, 0.16, 0.22], [1, 0.16, 0.22], [1, 1, 0.22], [0.845, 1, 0.22]])} fill="#5A3222" />
      {[
        [0.2, 0.52],
        [0.58, 0.95],
      ].map(([v0, v1], i) => (
        <polygon key={`pn${i}`} points={Q([[0.865, v0, 0.22], [0.98, v0, 0.22], [0.98, v1, 0.22], [0.865, v1, 0.22]])} fill="#4A281C" stroke="#6E4030" strokeWidth={2} />
      ))}
      <path d={`M ${P(0.845, 0.16, 0.22).x} ${P(0.845, 0.16, 0.22).y} L ${P(0.845, 1, 0.22).x} ${P(0.845, 1, 0.22).y}`} stroke={dem ? '#6A5A50' : '#E8A060'} strokeWidth={2.5} opacity={0.7} />
      <polygon points={Q([[1, 0.16, 0.56], [1, 0.16, 0.7], [1, 1, 0.7], [1, 1, 0.56]])} fill="#4A281C" />
      {[0.2, 0.58].map((v, i) => (
        <polygon key={`pg${i}`} points={Q([[1, v, 0.575], [1, v, 0.685], [1, v + 0.33, 0.685], [1, v + 0.33, 0.575]])} fill="#3E2016" stroke="#5E3626" strokeWidth={2} />
      ))}
      {/* vệt nắng/ánh trời qua cửa đổ trên nền */}
      <polygon points={Q([[1, 1, 0.24], [1, 1, 0.5], [0.66, 1, 0.47], [0.72, 1, 0.2]])} fill={dem ? '#7A90C0' : '#FFB46A'} opacity={dem ? 0.05 : 0.16} style={{ mixBlendMode: 'screen' }} />

      {/* tủ chè kính + ti vi (tường trái) */}
      <FloorShadow r={R} u={[tu.u0, tu.u1 + 0.02]} w={[tu.w0, tu.w1]} o={0.4} />
      <Box r={R} u={[tu.u0, tu.u1]} v={[tu.v0, 0.97]} w={[tu.w0, tu.w1]} front="#3A2218" side="#4E2E20" top="#6A4232" />
      {[[0.26, 0.38], [0.385, 0.5]].map(([w0, w1], i) => (
        <g key={`kinh${i}`}>
          <polygon points={Q([[tu.u1, 0.66, w0], [tu.u1, 0.66, w1], [tu.u1, 0.86, w1], [tu.u1, 0.86, w0]])} fill="#1A2224" stroke="#6A4232" strokeWidth={3} />
          {[0.7, 0.78].map((v) =>
            [0.2, 0.4, 0.6, 0.8].map((f) => {
              const c = P(tu.u1, v + 0.05, lerp(w0, w1, f));
              const k = R.s(lerp(w0, w1, f));
              return <path key={`${v}${f}`} d={`M ${c.x - 4 * k} ${c.y} L ${c.x - 4 * k} ${c.y - 10 * k} L ${c.x + 4 * k} ${c.y - 10 * k} L ${c.x + 4 * k} ${c.y} Z`} fill="#A89E8C" opacity={0.75} />;
            }),
          )}
          <path d={`M ${P(tu.u1, 0.67, lerp(w0, w1, 0.2)).x} ${P(tu.u1, 0.67, lerp(w0, w1, 0.2)).y} L ${P(tu.u1, 0.85, lerp(w0, w1, 0.55)).x} ${P(tu.u1, 0.85, lerp(w0, w1, 0.55)).y}`} stroke="#FFFFFF" strokeWidth={3} opacity={0.12} />
        </g>
      ))}
      {[0.31, 0.45].map((w) => {
        const c = P(tu.u1, 0.92, w);
        return <circle key={w} cx={c.x} cy={c.y} r={3.5 * R.s(w)} fill="#C8A060" />;
      })}
      <Box r={R} u={[0.005, 0.045]} v={[0.49, 0.62]} w={[0.31, 0.47]} front="#141418" side="#1C1C22" top="#24242C" />
      <polygon points={Q([[0.045, 0.505, 0.32], [0.045, 0.505, 0.46], [0.045, 0.605, 0.46], [0.045, 0.605, 0.32]])} fill="#0C0E14" />
      <path d={`M ${P(0.045, 0.52, 0.34).x} ${P(0.045, 0.52, 0.34).y} L ${P(0.045, 0.59, 0.4).x} ${P(0.045, 0.59, 0.4).y}`} stroke="#6A7AA0" strokeWidth={3} opacity={0.25} />
      {(() => {
        const v = P(0.03, 0.62, 0.5);
        const k = R.s(0.5);
        return (
          <g>
            <path d={`M ${v.x - 8 * k} ${v.y} Q ${v.x - 12 * k} ${v.y - 20 * k} ${v.x - 5 * k} ${v.y - 30 * k} L ${v.x + 5 * k} ${v.y - 30 * k} Q ${v.x + 12 * k} ${v.y - 20 * k} ${v.x + 8 * k} ${v.y} Z`} fill="#3E5A6A" />
            {[[-10, -48], [0, -56], [9, -46], [-4, -40], [6, -36]].map(([a, b], i) => (
              <circle key={i} cx={v.x + a * k} cy={v.y + b * k} r={6 * k} fill={i % 2 ? '#A8386C' : '#C24C80'} />
            ))}
          </g>
        );
      })()}
      {[[0.3, 0.42, 0.33, 0.38], [0.44, 0.52, 0.3, 0.42]].map(([w0, w1, v0, v1], i) => (
        <g key={`bk${i}`}>
          <polygon points={Q([[0, v0, w0], [0, v0, w1], [0, v1, w1], [0, v1, w0]])} fill="#1E1612" />
          <polygon points={Q([[0, v0 + 0.012, w0 + 0.01], [0, v0 + 0.012, w1 - 0.01], [0, v1 - 0.012, w1 - 0.01], [0, v1 - 0.012, w0 + 0.01]])} fill={i ? '#8A7A56' : '#7A6A5A'} opacity={0.8} />
        </g>
      ))}

      {/* phản gỗ góc trái, mâm nhỏ, phích, ấm chén */}
      <FloorShadow r={R} u={[0.01, 0.31]} w={[0, 0.19]} o={0.45} />
      {[0.025, 0.16, 0.295].map((u) => (
        <polygon key={`cp${u}`} points={Q([[u - 0.008, 0.93, 0.17], [u + 0.008, 0.93, 0.17], [u + 0.008, 1, 0.17], [u - 0.008, 1, 0.17]])} fill="#26150F" />
      ))}
      <Box r={R} u={[0.01, 0.31]} v={[0.82, 0.93]} w={[0, 0.18]} front="#3E2418" side="#2E1A12" top="#6A4430" />
      {[0.03, 0.06, 0.09, 0.12, 0.15].map((w) => (
        <path key={`van${w}`} d={`M ${P(0.01, 0.82, w).x} ${P(0.01, 0.82, w).y} L ${P(0.31, 0.82, w).x} ${P(0.31, 0.82, w).y}`} stroke="#54341F" strokeWidth={2} />
      ))}
      <path d={`M ${P(0.01, 0.82, 0.18).x} ${P(0.01, 0.82, 0.18).y} L ${P(0.31, 0.82, 0.18).x} ${P(0.31, 0.82, 0.18).y}`} stroke="#E8B070" strokeWidth={2.2} opacity={0.5} />
      {(() => {
        const p = P(0.29, 0.82, 0.03);
        const k = R.s(0.03);
        return (
          <g>
            <ellipse cx={p.x + 3} cy={p.y + 2} rx={16 * k} ry={4 * k} fill="#000" opacity={0.35} />
            <path d={`M ${p.x - 13 * k} ${p.y} L ${p.x - 13 * k} ${p.y - 80 * k} Q ${p.x} ${p.y - 86 * k} ${p.x + 13 * k} ${p.y - 80 * k} L ${p.x + 13 * k} ${p.y} Z`} fill="#8A2E2A" />
            {[[-5, -60], [5, -44], [-4, -28], [6, -70]].map(([a, b], i) => (
              <circle key={i} cx={p.x + a * k} cy={p.y + b * k} r={3.5 * k} fill="#C89A5A" opacity={0.8} />
            ))}
            <rect x={p.x - 10 * k} y={p.y - 96 * k} width={20 * k} height={14 * k} rx={3 * k} fill="#8E8A84" />
            <path d={`M ${p.x - 9 * k} ${p.y - 76 * k} L ${p.x - 9 * k} ${p.y - 6 * k}`} stroke="#E8B070" strokeWidth={2} opacity={0.4} />
          </g>
        );
      })()}
      {(() => {
        const p = P(0.04, 0.82, 0.03);
        const k = R.s(0.03);
        return (
          <g>
            <ellipse cx={p.x} cy={p.y} rx={26 * k} ry={6 * k} fill="#5A3A28" />
            <path d={`M ${p.x - 10 * k} ${p.y - 2 * k} Q ${p.x - 12 * k} ${p.y - 20 * k} ${p.x} ${p.y - 20 * k} Q ${p.x + 12 * k} ${p.y - 20 * k} ${p.x + 10 * k} ${p.y - 2 * k} Z`} fill="#A89E8C" />
            <path d={`M ${p.x + 10 * k} ${p.y - 12 * k} Q ${p.x + 18 * k} ${p.y - 16 * k} ${p.x + 20 * k} ${p.y - 22 * k}`} stroke="#A89E8C" strokeWidth={3 * k} fill="none" />
            {[-19, 17].map((d) => (
              <path key={d} d={`M ${p.x + d * k - 4 * k} ${p.y + 1} L ${p.x + d * k + 4 * k} ${p.y + 1} L ${p.x + d * k + 3 * k} ${p.y - 6 * k} L ${p.x + d * k - 3 * k} ${p.y - 6 * k} Z`} fill="#B6AD9C" />
            ))}
          </g>
        );
      })()}

      {/* tủ thờ, khám, ảnh thờ ông nội, đồ thờ */}
      <FloorShadow r={R} u={[0.36, 0.64]} w={[0, 0.11]} o={0.45} />
      {[0.38, 0.62].map((u) => (
        <polygon key={`ct${u}`} points={Q([[u - 0.01, 0.95, 0.095], [u + 0.01, 0.95, 0.095], [u + 0.012, 1, 0.095], [u - 0.012, 1, 0.095]])} fill="#1E100C" />
      ))}
      <Box r={R} u={[0.37, 0.63]} v={[mat, 0.95]} w={[0, 0.1]} front="#3A1E16" side="#2A140E" top="#5A3024" />
      {[[0.385, 0.48], [0.52, 0.615]].map(([u0, u1], i) => (
        <g key={`ngan${i}`}>
          <polygon points={Q([[u0, 0.64, 0.1], [u1, 0.64, 0.1], [u1, 0.9, 0.1], [u0, 0.9, 0.1]])} fill="none" stroke="#6E3E2A" strokeWidth={3} />
          <polygon points={Q([[u0 + 0.015, 0.68, 0.1], [u1 - 0.015, 0.68, 0.1], [u1 - 0.015, 0.86, 0.1], [u0 + 0.015, 0.86, 0.1]])} fill="none" stroke="#7A4A30" strokeWidth={1.6} opacity={0.6} />
          <circle cx={P(i ? u0 + 0.012 : u1 - 0.012, 0.77, 0.1).x} cy={P(0.5, 0.77, 0.1).y} r={3.5} fill="#B8904A" />
        </g>
      ))}
      <polygon points={Q([[0.49, 0.64, 0.1], [0.51, 0.64, 0.1], [0.51, 0.9, 0.1], [0.49, 0.9, 0.1]])} fill="#2A140E" />
      <path d={`M ${P(0.37, mat, 0.1).x} ${P(0.37, mat, 0.1).y} L ${P(0.63, mat, 0.1).x} ${P(0.63, mat, 0.1).y}`} stroke="#E8A060" strokeWidth={2.5} opacity={0.55} />
      <Box r={R} u={[0.43, 0.57]} v={[0.47, mat]} w={[0, 0.045]} front="#341A12" side="#24120C" top="#5A3024" />
      <polygon points={Q([[0.44, 0.49, 0.045], [0.56, 0.49, 0.045], [0.56, 0.565, 0.045], [0.44, 0.565, 0.045]])} fill="none" stroke="#7A4A30" strokeWidth={2} />
      {/* ảnh thờ: người que cao tuổi hư cấu, tóc bạc, áo sẫm, khung gỗ, dải băng đen ở hai góc trên */}
      <g>
        <rect x={ax - 6} y={ay - 6} width={AW + 12} height={AH + 12} fill="#1A0E0A" />
        <rect x={ax} y={ay} width={AW} height={AH} fill="#56606C" />
        <path d={`M ${ax + 6} ${ay + AH} Q ${ax + 8} ${ay + AH - 26} ${ax + AW / 2} ${ay + AH - 28} Q ${ax + AW - 8} ${ay + AH - 26} ${ax + AW - 6} ${ay + AH} Z`} fill="#2A2A32" />
        <path d={`M ${ax + AW / 2 - 8} ${ay + AH - 28} L ${ax + AW / 2} ${ay + AH - 18} L ${ax + AW / 2 + 8} ${ay + AH - 28}`} fill="#BDB4A3" />
        <circle cx={ax + AW / 2} cy={ay + 34} r={17} fill="#D6C8B2" stroke="#1A1612" strokeWidth={1.5} />
        <path d={`M ${ax + AW / 2 - 17} ${ay + 30} Q ${ax + AW / 2 - 18} ${ay + 16} ${ax + AW / 2 - 8} ${ay + 18} M ${ax + AW / 2 + 17} ${ay + 30} Q ${ax + AW / 2 + 18} ${ay + 16} ${ax + AW / 2 + 8} ${ay + 18}`} stroke="#E4E0D8" strokeWidth={4} fill="none" strokeLinecap="round" />
        <path d={`M ${ax + AW / 2 - 7} ${ay + 18} Q ${ax + AW / 2} ${ay + 14} ${ax + AW / 2 + 7} ${ay + 18}`} stroke="#E4E0D8" strokeWidth={2.5} fill="none" />
        <circle cx={ax + AW / 2 - 6} cy={ay + 33} r={1.8} fill="#1A1612" />
        <circle cx={ax + AW / 2 + 6} cy={ay + 33} r={1.8} fill="#1A1612" />
        <path d={`M ${ax + AW / 2 - 10} ${ay + 28} L ${ax + AW / 2 - 3} ${ay + 28} M ${ax + AW / 2 + 3} ${ay + 28} L ${ax + AW / 2 + 10} ${ay + 28}`} stroke="#E4E0D8" strokeWidth={1.6} />
        <path d={`M ${ax + AW / 2 - 5} ${ay + 41} Q ${ax + AW / 2} ${ay + 44} ${ax + AW / 2 + 5} ${ay + 41}`} stroke="#1A1612" strokeWidth={1.5} fill="none" />
        <path d={`M ${ax - 6} ${ay - 6} L ${ax + 16} ${ay - 6} L ${ax - 6} ${ay + 16} Z M ${ax + AW + 6} ${ay - 6} L ${ax + AW - 16} ${ay - 6} L ${ax + AW + 6} ${ay + 16} Z`} fill="#050404" />
        <rect x={ax - 6} y={ay - 6} width={AW + 12} height={AH + 12} fill="none" stroke="#6A4A2A" strokeWidth={1.5} />
      </g>
      {/* bình hoa cúc vàng */}
      {(() => {
        const k = R.s(0.06);
        return (
          <g>
            <path d={`M ${lo.x - 9 * k} ${lo.y} Q ${lo.x - 14 * k} ${lo.y - 24 * k} ${lo.x - 6 * k} ${lo.y - 40 * k} L ${lo.x + 6 * k} ${lo.y - 40 * k} Q ${lo.x + 14 * k} ${lo.y - 24 * k} ${lo.x + 9 * k} ${lo.y} Z`} fill="#3E5E54" />
            <path d={`M ${lo.x - 6 * k} ${lo.y - 6 * k} Q ${lo.x - 10 * k} ${lo.y - 22 * k} ${lo.x - 4 * k} ${lo.y - 36 * k}`} stroke="#8AB0A0" strokeWidth={1.6} fill="none" opacity={0.5} />
            {[[-14, -56], [0, -66], [13, -54], [-6, -48], [7, -44], [-18, -44], [16, -66]].map(([a, b], i) => (
              <g key={i}>
                <path d={`M ${lo.x} ${lo.y - 40 * k} L ${lo.x + a * k} ${lo.y + b * k}`} stroke="#3E5A30" strokeWidth={1.6} />
                <circle cx={lo.x + a * k} cy={lo.y + b * k} r={6.5 * k} fill={i % 3 ? '#D09A34' : '#B8802A'} />
                <circle cx={lo.x + a * k} cy={lo.y + b * k} r={2.2 * k} fill="#8A5A1A" />
              </g>
            ))}
          </g>
        );
      })()}
      {/* mâm ngũ quả trên đĩa chân cao */}
      {(() => {
        const k = R.s(0.068);
        const p = qua;
        return (
          <g>
            <path d={`M ${p.x - 7 * k} ${p.y} L ${p.x - 4 * k} ${p.y - 16 * k} L ${p.x + 4 * k} ${p.y - 16 * k} L ${p.x + 7 * k} ${p.y} Z`} fill="#7A5E2E" />
            <ellipse cx={p.x} cy={p.y - 17 * k} rx={30 * k} ry={6 * k} fill="#8A6E36" />
            {[-22, -12, -2, 8, 18].map((d, i) => (
              <path key={i} d={`M ${p.x + d * k} ${p.y - 18 * k} Q ${p.x + (d - 6) * k} ${p.y - 36 * k} ${p.x + (d + 2) * k} ${p.y - 46 * k}`} stroke="#5E7A34" strokeWidth={6 * k} fill="none" strokeLinecap="round" />
            ))}
            <circle cx={p.x + 2 * k} cy={p.y - 52 * k} r={17 * k} fill="#9AA850" />
            <path d={`M ${p.x - 8 * k} ${p.y - 60 * k} Q ${p.x} ${p.y - 66 * k} ${p.x + 9 * k} ${p.y - 62 * k}`} stroke="#C8D27A" strokeWidth={2} fill="none" opacity={0.6} />
            <circle cx={p.x - 20 * k} cy={p.y - 30 * k} r={8 * k} fill="#D0782A" />
            <circle cx={p.x + 22 * k} cy={p.y - 32 * k} r={8 * k} fill="#C86A26" />
            <circle cx={p.x + 12 * k} cy={p.y - 26 * k} r={6.5 * k} fill="#A83A2E" />
          </g>
        );
      })()}
      {/* bát hương, ba nén hương, chén nước */}
      {(() => {
        const k = R.s(0.075);
        return (
          <g>
            <path d={`M ${bh.x - 20 * k} ${bh.y - 22 * k} Q ${bh.x - 22 * k} ${bh.y} ${bh.x} ${bh.y + 2 * k} Q ${bh.x + 22 * k} ${bh.y} ${bh.x + 20 * k} ${bh.y - 22 * k} Z`} fill="#A49C8C" />
            <path d={`M ${bh.x - 21 * k} ${bh.y - 14 * k} Q ${bh.x} ${bh.y - 8 * k} ${bh.x + 21 * k} ${bh.y - 14 * k}`} stroke="#3E5A7A" strokeWidth={3 * k} fill="none" />
            <ellipse cx={bh.x} cy={bh.y - 22 * k} rx={20 * k} ry={5 * k} fill="#8A8070" />
            {[-6, 0, 6].map((d, i) => (
              <g key={i}>
                <path d={`M ${bh.x + d * k} ${bh.y - 23 * k} L ${bh.x + d * 1.6 * k} ${bh.y - 62 * k}`} stroke="#7A3A2A" strokeWidth={2} />
                <circle cx={bh.x + d * 1.6 * k} cy={bh.y - 63 * k} r={2.2 * k} fill="#FF7A3A" opacity={0.7 + 0.3 * Math.sin(t / 5 + i)} />
              </g>
            ))}
            {[-0.035, 0, 0.035].map((du, i) => {
              const c = tren(0.5 + du, 0.095);
              return (
                <g key={`ch${i}`}>
                  <path d={`M ${c.x - 5 * k} ${c.y - 7 * k} L ${c.x + 5 * k} ${c.y - 7 * k} L ${c.x + 3.5 * k} ${c.y} L ${c.x - 3.5 * k} ${c.y} Z`} fill="#B2A996" />
                  <ellipse cx={c.x} cy={c.y - 7 * k} rx={5 * k} ry={1.6 * k} fill="#8AA2B0" />
                </g>
              );
            })}
          </g>
        );
      })()}
      {/* hai chân đèn điện, ngọn đèn hình búp nhấp nháy */}
      {[den1, den2].map((p, i) => {
        const k = R.s(0.07);
        const sang = nhap(i);
        return (
          <g key={`cd${i}`}>
            <ellipse cx={p.x} cy={p.y} rx={11 * k} ry={3 * k} fill="#5A1E16" />
            <path d={`M ${p.x - 8 * k} ${p.y} L ${p.x - 3 * k} ${p.y - 10 * k} L ${p.x - 3 * k} ${p.y - 58 * k} L ${p.x + 3 * k} ${p.y - 58 * k} L ${p.x + 3 * k} ${p.y - 10 * k} L ${p.x + 8 * k} ${p.y} Z`} fill="#8A2A20" />
            <ellipse cx={p.x} cy={p.y - 58 * k} rx={9 * k} ry={2.5 * k} fill="#B8903E" />
            <path d={`M ${p.x} ${p.y - 84 * k} Q ${p.x - 8 * k} ${p.y - 68 * k} ${p.x - 4 * k} ${p.y - 60 * k} L ${p.x + 4 * k} ${p.y - 60 * k} Q ${p.x + 8 * k} ${p.y - 68 * k} ${p.x} ${p.y - 84 * k} Z`} fill="#FFB060" opacity={0.6 + 0.4 * sang} />
            <path d={`M ${p.x} ${p.y - 76 * k} Q ${p.x - 3 * k} ${p.y - 68 * k} ${p.x} ${p.y - 62 * k} Q ${p.x + 3 * k} ${p.y - 68 * k} ${p.x} ${p.y - 76 * k} Z`} fill="#FFF0C0" opacity={sang} />
          </g>
        );
      })}

      {/* ba chiếu hoa giữa nhà */}
      {[[0.12, 0.38, 0.41, 0.7], [0.38, 0.62, 0.41, 0.7], [0.62, 0.88, 0.41, 0.7], [0.0, 0.26, 0.69, 0.84]].map(([u0, u1, w0, w1], i) => {
        const vien = 0.012;
        return (
          <g key={`chieu${i}`}>
            <polygon points={Q([[u0, 1, w0], [u1, 1, w0], [u1, 1, w1], [u0, 1, w1]])} fill="#7A5C38" />
            {Array.from({ length: 22 }).map((_, j) => {
              const u = lerp(u0, u1, (j + 0.5) / 22);
              return <path key={j} d={`M ${P(u, 1, w0).x} ${P(u, 1, w0).y} L ${P(u, 1, w1).x} ${P(u, 1, w1).y}`} stroke="#6A4E2E" strokeWidth={1.2} opacity={0.7} />;
            })}
            <polygon points={Q([[u0 + vien, 1, w0 + vien], [u1 - vien, 1, w0 + vien], [u1 - vien, 1, w1 - vien], [u0 + vien, 1, w1 - vien]])} fill="none" stroke="#8E3A2C" strokeWidth={4} />
            <polygon points={Q([[u0 + vien * 2.2, 1, w0 + vien * 2.4], [u1 - vien * 2.2, 1, w0 + vien * 2.4], [u1 - vien * 2.2, 1, w1 - vien * 2.4], [u0 + vien * 2.2, 1, w1 - vien * 2.4]])} fill="none" stroke="#3E6A4A" strokeWidth={2.5} />
            {[0.25, 0.5, 0.75].map((f) =>
              [0.3, 0.7].map((g) => {
                const u = lerp(u0, u1, f);
                const w = lerp(w0, w1, g);
                const du = 0.022;
                const dw = 0.03;
                return <polygon key={`${f}${g}`} points={Q([[u - du, 1, w], [u, 1, w - dw], [u + du, 1, w], [u, 1, w + dw]])} fill={(f + g) % 0.5 < 0.25 ? '#9A4430' : '#4E7650'} opacity={0.85} />;
              }),
            )}
          </g>
        );
      })}

      {/* quạt cây gần camera bên trái, cánh quay */}
      {(() => {
        const hd = { x: quat.x + 6 * qk, y: quat.y - 300 * qk };
        return (
          <g>
            <ellipse cx={quat.x + 10 * qk} cy={quat.y + 4 * qk} rx={70 * qk} ry={16 * qk} fill="#000" opacity={0.4} />
            <ellipse cx={quat.x} cy={quat.y - 4 * qk} rx={56 * qk} ry={14 * qk} fill="#3A3A40" />
            <path d={`M ${quat.x} ${quat.y - 8 * qk} L ${hd.x - 4 * qk} ${hd.y + 40 * qk}`} stroke="#4A4A52" strokeWidth={9 * qk} />
            <rect x={hd.x - 26 * qk} y={hd.y + 20 * qk} width={34 * qk} height={30 * qk} rx={8 * qk} fill="#3A3A40" />
            <g transform={`translate(${hd.x + 26 * qk} ${hd.y}) scale(${0.42 + nghien * 0.2} 1)`}>
              <circle r={66 * qk} fill="#20222A" opacity={0.6} />
              {[0, 1, 2].map((b) => (
                <ellipse key={b} cx={0} cy={-34 * qk} rx={18 * qk} ry={34 * qk} fill="#6A8AA0" opacity={0.5} transform={`rotate(${quay * 57 + b * 120})`} />
              ))}
              <circle r={70 * qk} fill="none" stroke="#7A7A84" strokeWidth={3 * qk} />
              {Array.from({ length: 12 }).map((_, i) => (
                <path key={i} d={`M 0 0 L ${Math.cos((i / 12) * Math.PI * 2) * 70 * qk} ${Math.sin((i / 12) * Math.PI * 2) * 70 * qk}`} stroke="#7A7A84" strokeWidth={1.5 * qk} opacity={0.7} />
              ))}
              <circle r={12 * qk} fill="#4A4A52" />
            </g>
            <path d={`M ${hd.x + 26 * qk} ${hd.y - 70 * qk} A ${70 * qk * 0.42} ${70 * qk} 0 0 1 ${hd.x + 26 * qk} ${hd.y + 70 * qk}`} stroke="#E8A060" strokeWidth={2.5} fill="none" opacity={0.4} />
          </g>
        );
      })()}

      {/* hai bóng đèn tròn treo từ xà */}
      <BongDen t={t} x={GG_DEN2.x} y={GG_DEN2.y} len={GG_DEN2.len} s={R.s(0.5) / 1.3} sway={0.8} glow={0.8} />
      <BongDen t={t + 17} x={GG_DEN1.x} y={GG_DEN1.y} len={GG_DEN1.len} s={R.s(0.32) / 1.3} />

      <LightVeil id={`${id}veil`} lights={veilHoles} o={veil} />
      {[GG_NEO.bongDen, GG_NEO.bongDen2].map((d, i) => (
        <path key={`non${i}`} d={`M ${d.x - 10} ${d.y} L ${d.x + 10} ${d.y} L ${d.x + 260 - i * 40} ${d.y + 420} L ${d.x - 260 + i * 40} ${d.y + 420} Z`} fill="url(#g3cone)" opacity={0.22 - i * 0.06} style={{ mixBlendMode: 'screen' }} />
      ))}
      <Glow x={GG_NEO.bongDen.x} y={GG_NEO.bongDen.y + 30} r={360} o={0.3} />
      <Glow x={GG_NEO.bongDen2.x} y={GG_NEO.bongDen2.y + 30} r={280} o={0.22} />
      {[den1, den2].map((p, i) => (
        <Glow key={`gd${i}`} x={p.x} y={p.y - 70 * R.s(0.07)} r={60} kind="red" o={0.35 + 0.35 * nhap(i)} />
      ))}
      <Glow x={960} y={pa.y + 40} r={170} kind="red" o={0.18} />
      {!dem ? <Glow x={P(1, 0.62, 0.37).x - 20} y={P(1, 0.62, 0.37).y} r={240} o={0.3} /> : <Glow x={P(1, 0.5, 0.37).x - 20} y={P(1, 0.5, 0.37).y} r={200} kind="cool" o={0.12} />}
      <KhoiHuong t={t} id={id} x={bh.x} y={bh.y - 63 * R.s(0.075)} h={230} k={1} />
      <Dust t={t} seed={57} x0={GG_NEO.bongDen.x - 220} y0={GG_NEO.bongDen.y - 20} w={440} h={360} n={34} o={0.5} />
      <Dust t={t + 30} seed={73} x0={1300} y0={480} w={360} h={360} n={18} o={0.4} />
      {mam ? <MamCo /> : null}
    </g>
  );
};

// ======================================================================================== 2) BẬC CỬA BẾP

export const CUA_BEP = makeRoom({ x: 960, y: 430 }, { x0: 500, x1: 1420, y0: 150, y1: 740 }, 3.2);
const CB_DEN = { x: CUA_BEP.P(0.66, -0.024, 0.14).x, y: CUA_BEP.P(0.66, -0.024, 0.14).y, len: CUA_BEP.P(0.66, 0.2, 0.14).y - CUA_BEP.P(0.66, -0.024, 0.14).y };
/** Neo bậc cửa bếp. meNgoi: ngoiTai(meNgoi.y, meNgoi.x, meNgoi.scale, 'them', { facing: 1, yaw: 0.6 }). */
export const CB_NEO = {
  meNgoi: { x: CUA_BEP.P(0.6, 0.8, 0.065).x, y: CUA_BEP.P(0.6, 0.8, 0.065).y, scale: stand(CUA_BEP, 0.6, 0.065).scale, facing: 1 as const, yaw: 0.6 },
  /** bậc dưới (nơi bàn chân mẹ đặt) */
  bacDuoi: CUA_BEP.P(0.68, 0.9, 0.08),
  cua: CUA_BEP.P(0.54, 0.4, 0),
  bongDen: { x: CB_DEN.x, y: CB_DEN.y + CB_DEN.len },
  /** người đứng ngoài sân sau: stand(CUA_BEP, u, w) với w 0.25..0.6 */
  sanSau: stand(CUA_BEP, 0.25, 0.45),
};

/** Bậc cửa bếp lúc chập tối: mặt sau nhà, cửa bếp mở vào bếp tối, hai bậc xi măng, mái hiên tôn, bóng đèn ngay trên đầu. */
export const CuaBep: React.FC<{ t: number; id: string; veil?: number }> = ({ t, id, veil = 0.58 }) => {
  const R = CUA_BEP;
  const { P, Q } = R;
  const B = (u: number, v: number) => P(u, v, 0);
  const d0 = B(0.44, 0.03);
  const d1 = B(0.64, 0.8);
  const cuaClip = `${d0.x},${d0.y} ${d1.x},${d0.y} ${d1.x},${d1.y} ${d0.x},${d1.y}`;
  const IW = -1.1;
  const den = { x: CB_DEN.x, y: CB_DEN.y + CB_DEN.len };
  const lo = P(0.455, 0.8, IW + 0.16);
  const thanLo = 0.7 + 0.3 * Math.sin(t / 11) * Math.sin(t / 4.3 + 1);
  const mai0 = -0.04;
  return (
    <g>
      <defs>
        <clipPath id={`${id}cua`}>
          <polygon points={cuaClip} />
        </clipPath>
        <linearGradient id={`${id}troi`} x1="0" y1="-200" x2="0" y2="140" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#120E22" />
          <stop offset="100%" stopColor="#34264A" />
        </linearGradient>
        <linearGradient id={`${id}am`} x1="0" y1={B(0, 0.8).y} x2="0" y2={B(0, 1).y} gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#000" stopOpacity={0} />
          <stop offset="100%" stopColor="#1A1E14" stopOpacity={0.6} />
        </linearGradient>
      </defs>
      <rect x={-1500} y={-1500} width={5000} height={1700} fill={`url(#${id}troi)`} />
      {/* tường sau nhà (vôi cũ, chân tường ẩm) */}
      <rect x={-1500} y={B(0, mai0).y} width={5000} height={B(0, 1).y - B(0, mai0).y} fill="#55473A" />
      <WallTexture rect={[-200, B(0, mai0).y, 2400, B(0, 1).y - B(0, mai0).y]} />
      <rect x={-1500} y={B(0, 0.8).y} width={5000} height={B(0, 1).y - B(0, 0.8).y} fill={`url(#${id}am)`} />
      {[[0.12, 0.12, 0.3, 0.25], [0.86, 0.5, 0.95, 0.7], [-0.2, 0.3, -0.12, 0.6]].map(([u0, v0, u1, v1], i) => (
        <path key={`nut${i}`} d={`M ${B(u0, v0).x} ${B(u0, v0).y} L ${B((u0 + u1) / 2, (v0 + v1) / 2).x + 8} ${B((u0 + u1) / 2, (v0 + v1) / 2).y} L ${B(u1, v1).x} ${B(u1, v1).y}`} stroke="#2E261E" strokeWidth={2} fill="none" />
      ))}
      {/* nền sân sau: tấm xi măng, rêu, vũng nước */}
      <polygon points={Q([[-1.2, 1, 0], [2.2, 1, 0], [2.2, 1, 0.9], [-1.2, 1, 0.9]])} fill="#34302E" />
      {[-0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75].map((u) => (
        <path key={`sx${u}`} d={`M ${P(u, 1, 0).x} ${P(u, 1, 0).y} L ${P(u, 1, 0.9).x} ${P(u, 1, 0.9).y}`} stroke="#262220" strokeWidth={2.5} />
      ))}
      {[0.24, 0.38, 0.54, 0.7].map((w) => (
        <path key={`sw${w}`} d={`M ${P(-1.2, 1, w).x} ${P(-1.2, 1, w).y} L ${P(2.2, 1, w).x} ${P(2.2, 1, w).y}`} stroke="#262220" strokeWidth={2.5} />
      ))}
      {Array.from({ length: 22 }).map((_, i) => {
        const p = P(-0.6 + rnd(31, i) * 2.2, 1, 0.22 + rnd(32, i) * 0.5);
        return <ellipse key={`reu${i}`} cx={p.x} cy={p.y} rx={10 + rnd(33, i) * 26} ry={3 + rnd(34, i) * 6} fill="#2E3A26" opacity={0.6} />;
      })}
      <polygon points={Q([[-1.2, 1, 0.3], [2.2, 1, 0.3], [2.2, 1, 0.34], [-1.2, 1, 0.34]])} fill="#1C1A18" />
      {(() => {
        const p = P(0.86, 1, 0.5);
        return (
          <g>
            <ellipse cx={p.x} cy={p.y} rx={120} ry={18} fill="#1C2028" />
            <ellipse cx={p.x - 30} cy={p.y - 2} rx={30} ry={5} fill="#FFD9A0" opacity={0.3} />
          </g>
        );
      })()}

      {/* bếp tối nhìn qua cửa */}
      <g clipPath={`url(#${id}cua)`}>
        <rect x={d0.x - 10} y={d0.y - 10} width={d1.x - d0.x + 20} height={d1.y - d0.y + 20} fill="#120E0C" />
        <polygon points={Q([[0.15, 0.8, IW], [0.95, 0.8, IW], [0.95, 0.8, 0], [0.15, 0.8, 0]])} fill="#1E1814" />
        <polygon points={Q([[0.15, -0.06, IW], [0.95, -0.06, IW], [0.95, 0.8, IW], [0.15, 0.8, IW]])} fill="#1A1412" />
        <polygon points={Q([[0.15, -0.06, IW], [0.95, -0.06, IW], [0.95, -0.06, 0], [0.15, -0.06, 0]])} fill="#0E0A0A" />
        {/* lò củi có than hồng, ấm đen */}
        <Box r={R} u={[0.38, 0.53]} v={[0.64, 0.8]} w={[IW, IW + 0.16]} front="#3A2420" top="#46302A" side="#2A1814" />
        <ellipse cx={lo.x} cy={lo.y - 22} rx={18} ry={11} fill="#0A0606" />
        <ellipse cx={lo.x} cy={lo.y - 18} rx={12} ry={5} fill="#FF6A2A" opacity={0.55 * thanLo} />
        <Glow x={lo.x} y={lo.y - 20} r={70} kind="red" o={0.5 * thanLo} />
        {(() => {
          const k = P(0.455, 0.64, IW + 0.08);
          return <path d={`M ${k.x - 16} ${k.y} Q ${k.x - 18} ${k.y - 22} ${k.x} ${k.y - 24} Q ${k.x + 18} ${k.y - 22} ${k.x + 16} ${k.y} Z`} fill="#141012" />;
        })()}
        {/* bàn bếp xây, bếp ga, nồi nhôm, kệ chai lọ, xoong treo */}
        <Box r={R} u={[0.58, 0.9]} v={[0.55, 0.8]} w={[IW, IW + 0.22]} front="#2E2824" top="#3E3632" side="#221C18" />
        <Box r={R} u={[0.62, 0.76]} v={[0.52, 0.55]} w={[IW + 0.04, IW + 0.17]} front="#141416" top="#202024" />
        {(() => {
          const n = P(0.66, 0.52, IW + 0.1);
          return (
            <g>
              <path d={`M ${n.x - 20} ${n.y} L ${n.x - 20} ${n.y - 26} L ${n.x + 20} ${n.y - 26} L ${n.x + 20} ${n.y} Z`} fill="#4E4E54" />
              <ellipse cx={n.x} cy={n.y - 26} rx={20} ry={4} fill="#5E5E66" />
              <path d={`M ${n.x - 26} ${n.y - 22} L ${n.x - 20} ${n.y - 22} M ${n.x + 20} ${n.y - 22} L ${n.x + 26} ${n.y - 22}`} stroke="#3A3A40" strokeWidth={4} />
              <path d={`M ${n.x - 18} ${n.y - 24} L ${n.x - 18} ${n.y - 4}`} stroke="#E8B070" strokeWidth={1.5} opacity={0.35} />
            </g>
          );
        })()}
        <polygon points={Q([[0.58, 0.3, IW], [0.9, 0.3, IW], [0.9, 0.3, IW + 0.08], [0.58, 0.3, IW + 0.08]])} fill="#3A2A20" />
        {[0.62, 0.66, 0.7, 0.75, 0.8, 0.85].map((u, i) => {
          const b = P(u, 0.3, IW + 0.04);
          const h = 20 + rnd(41, i) * 16;
          return <rect key={i} x={b.x - 4} y={b.y - h} width={8} height={h} rx={2} fill={['#3A2A1A', '#2A3A2A', '#4A3A28'][i % 3]} />;
        })}
        {[0.22, 0.3].map((u, i) => {
          const c = P(u, 0.25, IW);
          return <circle key={i} cx={c.x} cy={c.y} r={14 - i * 3} fill="none" stroke="#2A2626" strokeWidth={4} />;
        })}
        {/* can nước trong bếp */}
        {(() => {
          const c = P(0.48, 0.8, -0.35);
          return (
            <g>
              <rect x={c.x - 14} y={c.y - 42} width={28} height={42} rx={4} fill="#22384A" />
              <rect x={c.x - 6} y={c.y - 50} width={10} height={9} fill="#1A2A38" />
            </g>
          );
        })()}
        {/* cột nhà gỗ */}
        {(() => {
          const a = P(0.585, -0.06, -0.55);
          const b = P(0.585, 0.8, -0.55);
          return (
            <g>
              <rect x={a.x - 10} y={a.y} width={20} height={b.y - a.y} fill="#2A1C14" />
              <rect x={a.x + 6} y={a.y} width={3} height={b.y - a.y} fill="#E8B070" opacity={0.25} />
            </g>
          );
        })()}
        {/* ánh đèn ngoài rọi vào nền bếp */}
        <polygon points={Q([[0.45, 0.8, 0], [0.64, 0.8, 0], [0.62, 0.8, -0.4], [0.47, 0.8, -0.4]])} fill="#FFB46A" opacity={0.1} style={{ mixBlendMode: 'screen' }} />
        {/* cánh cửa mở vào trong */}
        <polygon points={Q([[0.64, 0.03, 0], [0.605, 0.03, -0.17], [0.605, 0.8, -0.17], [0.64, 0.8, 0]])} fill="#3A2418" />
        <path d={`M ${P(0.605, 0.03, -0.17).x} ${P(0.605, 0.03, -0.17).y} L ${P(0.605, 0.8, -0.17).x} ${P(0.605, 0.8, -0.17).y}`} stroke="#E8B070" strokeWidth={2} opacity={0.4} />
      </g>
      {/* khung cửa gỗ */}
      <rect x={d0.x - 12} y={d0.y - 12} width={d1.x - d0.x + 24} height={12} fill="#3A2418" />
      <rect x={d0.x - 12} y={d0.y - 12} width={12} height={d1.y - d0.y + 12} fill="#3A2418" />
      <rect x={d1.x} y={d0.y - 12} width={12} height={d1.y - d0.y + 12} fill="#3A2418" />
      <rect x={d1.x} y={d0.y - 12} width={3} height={d1.y - d0.y + 12} fill="#E8B070" opacity={0.5} />
      {/* cửa sổ song sắt bên trái */}
      {(() => {
        const a = B(0.08, 0.3);
        const b = B(0.26, 0.58);
        return (
          <g>
            <rect x={a.x - 10} y={a.y - 10} width={b.x - a.x + 20} height={b.y - a.y + 20} fill="#2E2018" />
            <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} fill="#100C0C" />
            <path d={`M ${a.x + 10} ${a.y + 10} Q ${a.x + 40} ${a.y + 80} ${a.x + 20} ${b.y - 6} L ${a.x + 6} ${b.y - 6} Z`} fill="#3A2A38" opacity={0.7} />
            {Array.from({ length: 8 }).map((_, i) => (
              <rect key={i} x={a.x + 10 + i * ((b.x - a.x - 20) / 7) - 2} y={a.y} width={4} height={b.y - a.y} fill="#3A3438" />
            ))}
            <rect x={a.x - 14} y={b.y + 8} width={b.x - a.x + 28} height={8} fill="#4A3E34" />
          </g>
        );
      })()}
      {/* công tơ điện, chậu nhôm treo, dây điện chạy tới đui đèn */}
      {(() => {
        const m = B(0.8, 0.3);
        const c = B(0.93, 0.36);
        return (
          <g>
            <rect x={m.x - 22} y={m.y - 30} width={44} height={56} rx={3} fill="#4A4C50" />
            <rect x={m.x - 14} y={m.y - 20} width={28} height={16} fill="#22282E" />
            <path d={`M ${m.x} ${m.y - 30} L ${m.x} ${B(0, mai0).y + 6} L ${CB_DEN.x} ${B(0, mai0).y + 6}`} stroke="#141010" strokeWidth={2} fill="none" />
            <ellipse cx={c.x} cy={c.y} rx={44} ry={44} fill="#7A3A30" />
            <ellipse cx={c.x} cy={c.y} rx={34} ry={34} fill="#5E2A24" />
            <circle cx={c.x} cy={c.y - 46} r={3} fill="#1A1410" />
          </g>
        );
      })()}
      {/* chổi dựng tường */}
      {(() => {
        const a = B(0.745, 0.36);
        const b = P(0.77, 0.86, 0.04);
        return (
          <g>
            <path d={`M ${a.x} ${a.y} L ${b.x} ${b.y}`} stroke="#6A5034" strokeWidth={6} />
            <path d={`M ${b.x - 6} ${b.y} L ${b.x - 28} ${b.y + 74} L ${b.x + 34} ${b.y + 78} L ${b.x + 8} ${b.y} Z`} fill="#8A7244" />
            {[-20, -8, 4, 16, 26].map((d) => (
              <path key={d} d={`M ${b.x} ${b.y} L ${b.x + d} ${b.y + 76}`} stroke="#6A5634" strokeWidth={1.5} />
            ))}
          </g>
        );
      })()}
      {/* đống củi sát tường trái */}
      <Box r={R} u={[-0.24, 0.04]} v={[0.8, 1]} w={[0, 0.07]} front="#3A2A1E" top="#4A3626" />
      {Array.from({ length: 16 }).map((_, i) => {
        const c = P(-0.22 + (i % 8) * 0.034, 0.84 + Math.floor(i / 8) * 0.08, 0.07);
        return <circle key={`cui${i}`} cx={c.x} cy={c.y} r={11 + rnd(51, i) * 4} fill={i % 3 ? '#6A5038' : '#7A5E42'} stroke="#2E2018" strokeWidth={2} />;
      })}

      {/* bậc thềm xi măng: bậc dưới, chiếu nghỉ */}
      <polygon points={Q([[0.28, 1, 0], [0.84, 1, 0], [0.84, 1, 0.24], [0.28, 1, 0.24]])} fill="#000" opacity={0.35} />
      <Box r={R} u={[0.3, 0.8]} v={[0.9, 1]} w={[0, 0.21]} front="#4E4844" top="#625A54" side="#3E3834" />
      <Box r={R} u={[0.34, 0.7]} v={[0.8, 0.9]} w={[0, 0.12]} front="#4A4440" top="#665E58" side="#3A3430" />
      <path d={`M ${P(0.3, 0.9, 0.21).x} ${P(0.3, 0.9, 0.21).y} L ${P(0.8, 0.9, 0.21).x} ${P(0.8, 0.9, 0.21).y}`} stroke="#E8B070" strokeWidth={2} opacity={0.45} />
      <path d={`M ${P(0.34, 0.8, 0.12).x} ${P(0.34, 0.8, 0.12).y} L ${P(0.7, 0.8, 0.12).x} ${P(0.7, 0.8, 0.12).y}`} stroke="#E8B070" strokeWidth={2} opacity={0.55} />
      {[[0.42, 0.205], [0.74, 0.205]].map(([u, w], i) => (
        <path key={`me${i}`} d={`M ${P(u, 0.9, w).x} ${P(u, 0.9, w).y} l 8 6 l 10 -3`} stroke="#2E2A26" strokeWidth={2} fill="none" />
      ))}
      {/* rổ rau trên chiếu nghỉ, đôi dép trên bậc dưới */}
      {(() => {
        const c = P(0.4, 0.8, 0.06);
        const k = R.s(0.06);
        return (
          <g>
            <ellipse cx={c.x + 4} cy={c.y + 2} rx={40 * k} ry={8 * k} fill="#000" opacity={0.35} />
            <path d={`M ${c.x - 36 * k} ${c.y - 26 * k} L ${c.x - 28 * k} ${c.y} L ${c.x + 28 * k} ${c.y} L ${c.x + 36 * k} ${c.y - 26 * k} Z`} fill="#8A6A3E" />
            {[0.25, 0.5, 0.75].map((f) => (
              <path key={f} d={`M ${c.x - 36 * k + f * 4 * k} ${c.y - 26 * k + f * 26 * k} L ${c.x + 36 * k - f * 4 * k} ${c.y - 26 * k + f * 26 * k}`} stroke="#6A4E2A" strokeWidth={1.6} />
            ))}
            {[[-20, -32], [-6, -38], [8, -34], [22, -30], [0, -28], [-14, -26], [14, -26]].map(([a, b], i) => (
              <ellipse key={i} cx={c.x + a * k} cy={c.y + b * k} rx={11 * k} ry={6 * k} fill={i % 2 ? '#4E7A3E' : '#3E6634'} transform={`rotate(${a} ${c.x + a * k} ${c.y + b * k})`} />
            ))}
            <ellipse cx={c.x} cy={c.y - 26 * k} rx={36 * k} ry={5 * k} fill="none" stroke="#9A7A4A" strokeWidth={2.5} />
          </g>
        );
      })()}
      {(() => {
        const c = P(0.5, 0.9, 0.17);
        const k = R.s(0.17);
        return (
          <g>
            {[-1, 1].map((sd) => (
              <g key={sd} transform={`rotate(${sd * 8} ${c.x + sd * 16 * k} ${c.y})`}>
                <ellipse cx={c.x + sd * 16 * k} cy={c.y} rx={11 * k} ry={5 * k} fill="#5A3A2A" />
                <path d={`M ${c.x + sd * 16 * k - 8 * k} ${c.y - 1} Q ${c.x + sd * 16 * k} ${c.y - 7 * k} ${c.x + sd * 16 * k + 8 * k} ${c.y - 1}`} stroke="#3A2418" strokeWidth={2.5} fill="none" />
              </g>
            ))}
          </g>
        );
      })()}
      {/* chum nước, can nhựa bên trái cửa */}
      {(() => {
        const c = P(0.2, 1, 0.1);
        const k = R.s(0.1);
        return (
          <g>
            <ellipse cx={c.x + 10} cy={c.y + 3} rx={80 * k} ry={14 * k} fill="#000" opacity={0.45} />
            <path d={`M ${c.x - 40 * k} ${c.y - 2} Q ${c.x - 76 * k} ${c.y - 80 * k} ${c.x - 44 * k} ${c.y - 150 * k} L ${c.x + 44 * k} ${c.y - 150 * k} Q ${c.x + 76 * k} ${c.y - 80 * k} ${c.x + 40 * k} ${c.y - 2} Z`} fill="#4A3020" />
            <path d={`M ${c.x + 24 * k} ${c.y - 140 * k} Q ${c.x + 60 * k} ${c.y - 80 * k} ${c.x + 34 * k} ${c.y - 8 * k}`} stroke="#E8B070" strokeWidth={3} fill="none" opacity={0.35} />
            <path d={`M ${c.x - 60 * k} ${c.y - 90 * k} Q ${c.x} ${c.y - 78 * k} ${c.x + 60 * k} ${c.y - 90 * k}`} stroke="#2E1C12" strokeWidth={3} fill="none" />
            <ellipse cx={c.x} cy={c.y - 150 * k} rx={50 * k} ry={10 * k} fill="#3A2A1E" />
            <ellipse cx={c.x} cy={c.y - 156 * k} rx={52 * k} ry={10 * k} fill="#5E4A30" />
            <path d={`M ${c.x - 10 * k} ${c.y - 162 * k} Q ${c.x + 20 * k} ${c.y - 176 * k} ${c.x + 30 * k} ${c.y - 162 * k}`} fill="#3E2A1A" />
            <path d={`M ${c.x + 26 * k} ${c.y - 164 * k} L ${c.x + 70 * k} ${c.y - 180 * k}`} stroke="#6A5034" strokeWidth={4} />
          </g>
        );
      })()}
      {(() => {
        const c = P(0.3, 1, 0.07);
        const k = R.s(0.07);
        return (
          <g>
            <ellipse cx={c.x + 6} cy={c.y + 2} rx={34 * k} ry={7 * k} fill="#000" opacity={0.4} />
            <rect x={c.x - 24 * k} y={c.y - 76 * k} width={48 * k} height={76 * k} rx={6 * k} fill="#2E5068" />
            <rect x={c.x - 6 * k} y={c.y - 88 * k} width={14 * k} height={12 * k} rx={2} fill="#C8B040" />
            <path d={`M ${c.x - 18 * k} ${c.y - 70 * k} L ${c.x - 18 * k} ${c.y - 10 * k}`} stroke="#8AB0C8" strokeWidth={2} opacity={0.4} />
            <path d={`M ${c.x - 10 * k} ${c.y - 76 * k} Q ${c.x + 4 * k} ${c.y - 96 * k} ${c.x + 18 * k} ${c.y - 76 * k}`} stroke="#22405A" strokeWidth={5 * k} fill="none" />
          </g>
        );
      })()}
      {/* ghế nhựa thấp, xô, bên phải */}
      {(() => {
        const c = P(0.9, 1, 0.16);
        const k = R.s(0.16);
        return (
          <g>
            <ellipse cx={c.x + 6} cy={c.y + 2} rx={40 * k} ry={8 * k} fill="#000" opacity={0.4} />
            <path d={`M ${c.x - 30 * k} ${c.y} L ${c.x - 24 * k} ${c.y - 54 * k} L ${c.x + 24 * k} ${c.y - 54 * k} L ${c.x + 30 * k} ${c.y} L ${c.x + 20 * k} ${c.y} L ${c.x + 14 * k} ${c.y - 30 * k} L ${c.x - 14 * k} ${c.y - 30 * k} L ${c.x - 20 * k} ${c.y} Z`} fill="#9A3430" />
            <ellipse cx={c.x} cy={c.y - 56 * k} rx={30 * k} ry={8 * k} fill="#B4443C" />
          </g>
        );
      })()}
      {(() => {
        const c = P(0.84, 1, 0.3);
        const k = R.s(0.3);
        return (
          <g>
            <ellipse cx={c.x + 6} cy={c.y + 2} rx={36 * k} ry={7 * k} fill="#000" opacity={0.4} />
            <path d={`M ${c.x - 28 * k} ${c.y - 60 * k} L ${c.x - 22 * k} ${c.y} L ${c.x + 22 * k} ${c.y} L ${c.x + 28 * k} ${c.y - 60 * k} Z`} fill="#3E5A6E" />
            <ellipse cx={c.x} cy={c.y - 60 * k} rx={28 * k} ry={7 * k} fill="#2A3E4E" />
            <path d={`M ${c.x - 26 * k} ${c.y - 58 * k} Q ${c.x} ${c.y - 100 * k} ${c.x + 26 * k} ${c.y - 58 * k}`} stroke="#22303A" strokeWidth={3} fill="none" />
          </g>
        );
      })()}
      {/* mái hiên tôn trên đầu, xà gồ, hai cột */}
      <polygon points={Q([[-1.2, mai0, 0], [2.2, mai0, 0], [2.2, 0, 0.36], [-1.2, 0, 0.36]])} fill="#3A3432" />
      {Array.from({ length: 56 }).map((_, i) => {
        const u = -1.2 + i * 0.06;
        return <path key={`ton${i}`} d={`M ${P(u, mai0, 0).x} ${P(u, mai0, 0).y} L ${P(u, 0, 0.36).x} ${P(u, 0, 0.36).y}`} stroke={i % 2 ? '#2A2624' : '#46403C'} strokeWidth={4} />;
      })}
      {[0.1, 0.24].map((w) => (
        <polygon key={`xg${w}`} points={Q([[-1.2, mai0 + 0.04 * (w / 0.36), w], [2.2, mai0 + 0.04 * (w / 0.36), w], [2.2, mai0 + 0.04 * (w / 0.36) + 0.025, w], [-1.2, mai0 + 0.04 * (w / 0.36) + 0.025, w]])} fill="#1C1614" />
      ))}
      {Array.from({ length: 9 }).map((_, i) => {
        const u = 0.1 + i * 0.1;
        const p = P(u, mai0 + 0.02, 0.15 + rnd(55, i) * 0.15);
        return <ellipse key={`rs${i}`} cx={p.x} cy={p.y} rx={18 + rnd(56, i) * 20} ry={4} fill="#6A3A22" opacity={0.5} />;
      })}
      <path d={`M ${P(-1.2, 0, 0.36).x} ${P(-1.2, 0, 0.36).y} L ${P(2.2, 0, 0.36).x} ${P(2.2, 0, 0.36).y}`} stroke="#1A1614" strokeWidth={8} />
      {[-0.08, 1.08].map((u, i) => {
        const a = P(u, 0, 0.34);
        const b = P(u, 1, 0.34);
        const k = R.s(0.34);
        return (
          <g key={`cot${i}`}>
            <ellipse cx={b.x + 10} cy={b.y + 3} rx={50 * k} ry={9 * k} fill="#000" opacity={0.4} />
            <rect x={a.x - 18 * k} y={a.y} width={36 * k} height={b.y - a.y} fill="#4A4038" />
            <rect x={a.x + (i ? -18 : 12) * k} y={a.y} width={6 * k} height={b.y - a.y} fill={i ? '#2E2620' : '#E8B070'} opacity={i ? 0.6 : 0.3} />
          </g>
        );
      })}
      {/* dây phơi từ cột phải ra ngoài, khăn và áo */}
      {(() => {
        const a = P(1.08, 0.3, 0.34);
        const b = P(1.7, 0.33, 0.2);
        const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 + 26 };
        const f = (x: number) => {
          const tt = (x - a.x) / (b.x - a.x);
          return (1 - tt) * (1 - tt) * a.y + 2 * (1 - tt) * tt * mid.y + tt * tt * b.y;
        };
        return (
          <g>
            <path d={`M ${a.x} ${a.y} Q ${mid.x} ${mid.y} ${b.x} ${b.y}`} stroke="#141010" strokeWidth={2} fill="none" />
            <path d={`M ${a.x + 50} ${f(a.x + 50)} L ${a.x + 120} ${f(a.x + 120)} L ${a.x + 118} ${f(a.x + 120) + 120} L ${a.x + 54} ${f(a.x + 50) + 116} Z`} fill="#3E4A5E" />
            <path d={`M ${a.x + 150} ${f(a.x + 150)} L ${a.x + 230} ${f(a.x + 230)} L ${a.x + 250} ${f(a.x + 230) + 40} L ${a.x + 226} ${f(a.x + 230) + 40} L ${a.x + 222} ${f(a.x + 230) + 130} L ${a.x + 160} ${f(a.x + 150) + 130} L ${a.x + 156} ${f(a.x + 150) + 40} L ${a.x + 132} ${f(a.x + 150) + 40} Z`} fill="#5A3A3E" />
          </g>
        );
      })()}
      {/* bóng đèn ngay trên chỗ mẹ ngồi */}
      <BongDen t={t} x={CB_DEN.x} y={CB_DEN.y} len={CB_DEN.len} s={1.05} />
      <LightVeil id={`${id}veil`} lights={[[den.x - 20, den.y + 150, 470], [lo.x, lo.y - 20, 60]]} o={veil} />
      <Glow x={den.x} y={den.y + 10} r={320} o={0.32} />
      <polygon points={Q([[0.4, 0.8, 0.0], [0.72, 0.8, 0.0], [0.82, 1, 0.35], [0.3, 1, 0.35]])} fill="#FFB46A" opacity={0.07} style={{ mixBlendMode: 'screen' }} />
      <Dust t={t} seed={61} x0={den.x - 200} y0={den.y - 30} w={400} h={360} n={30} o={0.55} />
      {[0, 1, 2].map((i) => {
        const a = t * (0.21 + i * 0.05) + i * 2.1;
        const x = den.x + Math.cos(a) * (34 + i * 16) + Math.sin(t / 7 + i) * 6;
        const y = den.y + Math.sin(a * 1.3) * (22 + i * 10) - 6;
        const fl = Math.sin(t * 2.2 + i) * 4;
        return (
          <g key={`tt${i}`}>
            <ellipse cx={x - 3} cy={y - fl * 0.4} rx={4} ry={2 + Math.abs(fl) * 0.3} fill="#D8C8A8" opacity={0.75} />
            <ellipse cx={x + 3} cy={y - fl * 0.4} rx={4} ry={2 + Math.abs(fl) * 0.3} fill="#D8C8A8" opacity={0.75} />
          </g>
        );
      })}
    </g>
  );
};

// ======================================================================================== 3) SÂN

export const SAN_ROOM = makeRoom({ x: 960, y: 350 }, { x0: 380, x1: 1300, y0: 160, y1: 610 }, 3.4);
const BAN = { u0: 0.17, u1: 0.51, w0: 0.35, w1: 0.43, v: 0.71 };
const vMai = (w: number) => -0.2 + 0.06 * (w / 0.62);
const SAN_DEN = { x: SAN_ROOM.P(0.36, vMai(0.36), 0.36).x, y: SAN_ROOM.P(0.36, vMai(0.36), 0.36).y, len: SAN_ROOM.P(0.36, 0.02, 0.36).y - SAN_ROOM.P(0.36, vMai(0.36), 0.36).y };
const GIOT_U = 0.6;
const GIOT_W = 0.45;

/** 36 chỗ đặt chai trên bàn; chỉ số i < chai thì có chai. Thứ tự rải đều để chai hiện lần lượt cho tự nhiên. */
const CHO_CHAI = (() => {
  const o: { u: number; w: number; nap: string }[] = [];
  for (let r = 0; r < 3; r++) {
    for (let c = 0; c < 12; c++) {
      const i = r * 12 + c;
      o.push({ u: BAN.u0 + 0.025 + c * 0.0264 + (rnd(71, i) - 0.5) * 0.006 + (r % 2) * 0.008, w: BAN.w0 + 0.014 + r * 0.025 + (rnd(72, i) - 0.5) * 0.006, nap: rnd(73, i) > 0.7 ? '#C8A040' : '#A83A2C' });
    }
  }
  const key = (i: number) => Math.abs(o[i].u - 0.34) * 1.2 + rnd(74, i) * 0.22 - (2 - Math.floor(i / 12)) * 0.02;
  const thuTu = o.map((_, i) => i).sort((a, b) => key(a) - key(b));
  return thuTu.map((i) => o[i]);
})();

/** Neo sân. Người: stand(SAN_ROOM, u, w). */
export const SAN_NEO = {
  /** mặt bàn ghép (góc trước trái, trước phải) và tâm mặt bàn */
  ban: { trai: SAN_ROOM.P(BAN.u0, BAN.v, BAN.w1), phai: SAN_ROOM.P(BAN.u1, BAN.v, BAN.w1), tam: SAN_ROOM.P((BAN.u0 + BAN.u1) / 2, BAN.v, (BAN.w0 + BAN.w1) / 2) },
  /** chậu hứng: đáy chậu trên nền, cỡ (truyền cho ChauHung nếu vẽ riêng) */
  chau: { ...SAN_ROOM.P(GIOT_U, 1, GIOT_W), size: stand(SAN_ROOM, GIOT_U, GIOT_W).scale * 0.82 },
  /** chỗ dột trên mái (đầu giọt) và đáy chậu (cuối giọt) */
  giot: { tren: SAN_ROOM.P(GIOT_U, vMai(GIOT_W), GIOT_W), duoi: SAN_ROOM.P(GIOT_U, 1, GIOT_W) },
  /** mẹ đứng cạnh bàn chai, ngay dưới chỗ dột (cảnh chốt): yaw ~0.25 nhìn xuống bàn, rim 'rimL' ban đêm */
  meDung: { ...stand(SAN_ROOM, 0.535, 0.455), u: 0.535, w: 0.455 },
  /** cổng sắt (giữa lối vào), hiên (giữa) */
  cong: SAN_ROOM.P(0.86, 1, 0.02),
  hien: SAN_ROOM.P(0.3, 0.95, 0.07),
  /** đường mẹ đi từ cổng vào giữa sân: các điểm (u, w), nội suy rồi stand(SAN_ROOM, u, w) */
  duongMe: [{ u: 0.86, w: 0.03 }, { u: 0.84, w: 0.35 }, { u: 0.78, w: 0.62 }, { u: 0.6, w: 0.68 }],
  /** người que ra đón (đứng ở hiên rồi bước ra) */
  donTu: { u: 0.36, w: 0.16 },
  bongDen: { x: SAN_DEN.x, y: SAN_DEN.y + SAN_DEN.len },
  /** sân nhà bà Sáu (nha 'baSau'): bà Sáu ngồi ghế nhựa dưới hiên (mặt ghế y), cháu đứng cạnh bàn thấp */
  baSauGhe: { x: SAN_ROOM.P(0.28, 0.82, 0.1).x, y: SAN_ROOM.P(0.28, 0.82, 0.1).y, scale: stand(SAN_ROOM, 0.28, 0.1).scale, facing: 1 as const, yaw: 0.6 },
  chauDung: (() => {
    const s = stand(SAN_ROOM, 0.44, 0.17);
    const k = s.scale * 0.68;
    return { x: s.x, y: s.y + LEG_LEN * (s.scale - k), scale: k };
  })(),
  banThap: SAN_ROOM.P(0.37, 0.86, 0.12),
};

/** Một ngôi nhà bên kia ngõ (mặt phẳng w < 0): tường, mái tôn, cửa sổ (sáng ban đêm). */
const NhaXa: React.FC<{ r: Room; u0: number; u1: number; w: number; tuong: string; dem: boolean; t: number }> = ({ r, u0, u1, w, tuong, dem, t }) => {
  const { P, Q } = r;
  const a = P(u0, -0.18, w);
  const b = P(u1, 1, w);
  return (
    <g>
      <polygon points={Q([[u0 - 0.04, -0.18, w], [u1 + 0.04, -0.18, w], [u1 - 0.02, -0.5, w - 0.4], [u0 + 0.02, -0.5, w - 0.4]])} fill={dem ? '#14121A' : '#4A3A42'} />
      <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} fill={tuong} />
      <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} fill="#000" opacity={dem ? 0.55 : 0.18} />
      {[0.2, 0.62].map((f, i) => {
        const p = P(lerp(u0, u1, f), 0.25, w);
        const q = P(lerp(u0, u1, f + 0.2), 0.6, w);
        const sang = dem && (i === 0 || Math.sin(t / 23) > -0.6);
        return (
          <g key={i}>
            <rect x={p.x} y={p.y} width={q.x - p.x} height={q.y - p.y} fill={sang ? (i ? '#7A9AD0' : '#FFC27A') : '#1A1418'} opacity={sang ? 0.8 : 1} />
            {Array.from({ length: 4 }).map((_, j) => (
              <rect key={j} x={p.x + ((q.x - p.x) * (j + 1)) / 5 - 1.5} y={p.y} width={3} height={q.y - p.y} fill="#1A1418" />
            ))}
            {sang ? <Glow x={(p.x + q.x) / 2} y={(p.y + q.y) / 2} r={60} kind={i ? 'cool' : 'warm'} o={0.5} /> : null}
          </g>
        );
      })}
      <path d={`M ${a.x - 8} ${a.y} L ${b.x + 8} ${a.y}`} stroke={dem ? '#0E0C12' : '#2E2830'} strokeWidth={6} />
    </g>
  );
};

/**
 * Sân trước nhà ở quê. time 'chieu' (nắng chiều vàng từ phía cổng) hoặc 'dem' (bóng đèn dưới mái là nguồn chính).
 * nha 'me': sân nhà mẹ, mái tôn che sân bị dột, bàn ghép dài với `chai` chai (0..36). nha 'baSau': sân nhà bà Sáu.
 */
export const San: React.FC<{ t: number; id: string; time?: 'chieu' | 'dem'; nha?: 'me' | 'baSau'; chai?: number; veil?: number }> = ({ t, id, time = 'chieu', nha = 'me', chai = 0, veil }) => {
  const R = SAN_ROOM;
  const { P, Q } = R;
  const B = (u: number, v: number) => P(u, v, 0);
  const dem = time === 'dem';
  const me = nha === 'me';
  const tuong = me ? '#5E5040' : '#4E6258';
  const tuongTo = me ? '#4A3E32' : '#3E4E46';
  const hu0 = -0.35;
  const hu1 = 0.72;
  const top = -0.28;
  const vien = dem ? '#E8B070' : '#FFC27A';
  const nSo = Math.max(0, Math.min(36, Math.floor(chai)));
  const giotTren = SAN_NEO.giot.tren;
  const chauK = SAN_NEO.chau.size;
  const chauTop = SAN_NEO.giot.duoi.y - 44 * chauK;
  const veilO = veil ?? (dem ? 0.62 : 0.34);
  const holes: [number, number, number][] = dem
    ? [[SAN_NEO.bongDen.x, SAN_NEO.bongDen.y + 240, 560], [SAN_NEO.bongDen.x, SAN_NEO.bongDen.y, 200], [1260, 300, 120]]
    : [[1560, 330, 520], [1150, 760, 420], [700, 620, 520], [300, 560, 300]];
  const ghe: { u: number; w: number; mau: string }[] = me
    ? [{ u: 0.22, w: 0.3, mau: '#A8382E' }, { u: 0.31, w: 0.3, mau: '#2F6A8A' }, { u: 0.4, w: 0.3, mau: '#A8382E' }, { u: 0.11, w: 0.36, mau: '#2F6A8A' }]
    : [];
  return (
    <g>
      <defs>
        <linearGradient id={`${id}sky`} x1="0" y1="-300" x2="0" y2="560" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor={dem ? '#060818' : '#24184A'} />
          <stop offset="55%" stopColor={dem ? '#101634' : '#7A3E6E'} />
          <stop offset="100%" stopColor={dem ? '#1E2448' : '#F2985A'} />
        </linearGradient>
        <linearGradient id={`${id}nen`} x1="0" y1={B(0, 1).y} x2="0" y2="1100" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#000" stopOpacity={0.3} />
          <stop offset="100%" stopColor="#000" stopOpacity={0} />
        </linearGradient>
      </defs>
      {/* trời */}
      <rect x={-1500} y={-1500} width={5000} height={2300} fill={`url(#${id}sky)`} />
      {dem ? (
        <g>
          {Array.from({ length: 40 }).map((_, i) => (
            <circle key={i} cx={1000 + rnd(21, i) * 1000} cy={-100 + rnd(22, i) * 420} r={0.8 + rnd(23, i) * 1.6} fill="#E8E8F0" opacity={0.3 + 0.4 * (0.5 + 0.5 * Math.sin(t / 13 + i))} />
          ))}
          <circle cx={1640} cy={120} r={22} fill="#E6E0CC" opacity={0.9} />
          <Glow x={1640} y={120} r={110} kind="cool" o={0.35} />
        </g>
      ) : (
        <g>
          <g filter="url(#blur6)">
            {[[1400, 140, 260, 18], [1700, 230, 220, 14], [1250, 260, 160, 10]].map(([cx, cy, rx, ry], i) => (
              <g key={i} transform={`translate(${(t * 0.15) % 40} 0)`}>
                <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="#6A3E6E" opacity={0.7} />
                <ellipse cx={cx + 10} cy={cy + ry * 0.5} rx={rx * 0.9} ry={ry * 0.45} fill="#F29A6A" opacity={0.55} />
              </g>
            ))}
          </g>
          <Sun x={1600} y={350} r={46} t={t} />
        </g>
      )}
      {/* cột điện, dây điện ngang trời */}
      {(() => {
        const a = P(1.48, -0.6, -0.3);
        const b = P(1.48, 1, -0.3);
        return (
          <g>
            <rect x={a.x - 7} y={a.y} width={14} height={b.y - a.y} fill={dem ? '#0E0E16' : '#2A2232'} />
            <rect x={a.x - 30} y={a.y + 20} width={60} height={6} fill={dem ? '#0E0E16' : '#2A2232'} />
            {[0, 1, 2].map((i) => (
              <path key={i} d={`M ${a.x - 26 + i * 26} ${a.y + 22} Q ${a.x - 300} ${a.y + 70 + i * 8} ${a.x - 700} ${a.y + 10 + i * 12}`} stroke={dem ? '#0A0A12' : '#2A1E2E'} strokeWidth={1.8} fill="none" />
            ))}
          </g>
        );
      })()}
      {/* cây cau sau rào, nhà bên kia ngõ */}
      <CayCau x={P(1.3, 1, -0.5).x} y={P(1.3, 1, -0.5).y} h={560} k={1.1} t={t} mau={dem ? '#0A0C12' : '#22182A'} />
      <CayCau x={P(1.12, 1, -0.7).x} y={P(1.12, 1, -0.7).y} h={480} k={0.9} t={t + 13} mau={dem ? '#0A0C12' : '#2A1E30'} />
      <NhaXa r={R} u0={0.8} u1={1.36} w={-0.6} tuong={me ? '#4E6258' : '#6A5A44'} dem={dem} t={t} />
      <BuiChuoi x={P(1.5, 1, -0.4).x} y={P(1.5, 1, -0.4).y} k={0.8} t={t} mau={dem ? '#0C1210' : '#2A2A2A'} mau2={dem ? '#101614' : '#323028'} lat />
      {/* ngõ bê tông bên kia rào */}
      <polygon points={Q([[0.7, 1, -0.6], [2, 1, -0.6], [2, 1, 0], [0.7, 1, 0]])} fill={dem ? '#1A1A20' : '#5A4A4A'} />
      {!dem ? <polygon points={Q([[0.7, 1, -0.6], [2, 1, -0.6], [2, 1, 0], [0.7, 1, 0]])} fill="#F2A060" opacity={0.18} /> : null}

      {/* mặt tiền nhà */}
      <rect x={B(hu0, 0).x} y={B(0, top).y} width={B(hu1, 0).x - B(hu0, 0).x} height={B(0, 1).y - B(0, top).y} fill={tuong} />
      <WallTexture rect={[B(hu0, 0).x, B(0, top).y, B(hu1, 0).x - B(hu0, 0).x, B(0, 1).y - B(0, top).y]} />
      <rect x={B(hu0, 0).x} y={B(0, 0.8).y} width={B(hu1, 0).x - B(hu0, 0).x} height={B(0, 1).y - B(0, 0.8).y} fill={tuongTo} />
      {Array.from({ length: 30 }).map((_, i) => (
        <path key={`gm${i}`} d={`M ${B(hu0, 0).x + i * 34} ${B(0, 0.8).y} L ${B(hu0, 0).x + i * 34} ${B(0, 0.95).y}`} stroke="#000" strokeWidth={1.5} opacity={0.25} />
      ))}
      <rect x={B(hu1, 0).x - 14} y={B(0, top).y} width={14} height={B(0, 1).y - B(0, top).y} fill={tuongTo} />
      {/* cửa chính hai cánh mở vào trong; trong nhà tối (chiều) hoặc ánh đèn ấm (đêm) */}
      {(() => {
        const a = B(0.24, 0.1);
        const b = B(0.44, 0.95);
        return (
          <g>
            <rect x={a.x - 12} y={a.y - 12} width={b.x - a.x + 24} height={b.y - a.y + 12} fill="#3A2418" />
            <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} fill={dem ? '#5A3A22' : '#140E0C'} />
            {dem ? <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} fill="#FFB46A" opacity={0.35} /> : null}
            <rect x={a.x} y={a.y} width={30} height={b.y - a.y} fill="#4A2A1C" />
            <rect x={b.x - 30} y={a.y} width={30} height={b.y - a.y} fill="#4A2A1C" />
            {dem ? <rect x={a.x + 60} y={a.y + 100} width={80} height={60} fill="#3A2A20" opacity={0.6} /> : null}
          </g>
        );
      })()}
      {/* cửa sổ song sắt, cánh gỗ mở */}
      {[[-0.22, -0.04], [0.52, 0.68]].map(([u0, u1], i) => {
        const a = B(u0, 0.3);
        const b = B(u1, 0.64);
        const wd = (b.x - a.x) / 2;
        return (
          <g key={`cs${i}`}>
            <rect x={a.x - wd - 6} y={a.y - 4} width={wd} height={b.y - a.y + 8} fill={me ? '#3E5A4E' : '#5A4A3A'} />
            <rect x={b.x + 6} y={a.y - 4} width={wd} height={b.y - a.y + 8} fill={me ? '#3E5A4E' : '#5A4A3A'} />
            {[0.33, 0.66].map((f) => (
              <g key={f}>
                <path d={`M ${a.x - wd - 6} ${a.y + (b.y - a.y) * f} L ${a.x - 6} ${a.y + (b.y - a.y) * f}`} stroke="#000" strokeWidth={2} opacity={0.3} />
                <path d={`M ${b.x + 6} ${a.y + (b.y - a.y) * f} L ${b.x + 6 + wd} ${a.y + (b.y - a.y) * f}`} stroke="#000" strokeWidth={2} opacity={0.3} />
              </g>
            ))}
            <rect x={a.x - 6} y={a.y - 6} width={b.x - a.x + 12} height={b.y - a.y + 12} fill="#2A1C16" />
            <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} fill={dem ? (i ? '#4A3424' : '#2A2028') : '#16100E'} />
            {dem && i ? <rect x={a.x} y={a.y} width={b.x - a.x} height={b.y - a.y} fill="#FFB46A" opacity={0.25} /> : null}
            {Array.from({ length: 7 }).map((_, j) => (
              <rect key={j} x={a.x + ((b.x - a.x) * (j + 1)) / 8 - 2} y={a.y} width={4} height={b.y - a.y} fill="#3A3438" />
            ))}
            <rect x={a.x - 12} y={b.y + 6} width={b.x - a.x + 24} height={8} fill={tuongTo} />
          </g>
        );
      })}
      {/* hiên lát gạch, bậc lên */}
      <Box r={R} u={[hu0, hu1]} v={[0.95, 1]} w={[0, 0.13]} front="#4A3E36" top="#6A4A3E" side="#3A3028" />
      {Array.from({ length: 12 }).map((_, i) => {
        const u = hu0 + ((hu1 - hu0) * (i + 1)) / 13;
        return <path key={`gh${i}`} d={`M ${P(u, 0.95, 0).x} ${P(u, 0.95, 0).y} L ${P(u, 0.95, 0.13).x} ${P(u, 0.95, 0.13).y}`} stroke="#4E3830" strokeWidth={2} />;
      })}
      <path d={`M ${P(hu0, 0.95, 0.065).x} ${P(hu0, 0.95, 0.065).y} L ${P(hu1, 0.95, 0.065).x} ${P(hu1, 0.95, 0.065).y}`} stroke="#4E3830" strokeWidth={2} />
      <path d={`M ${P(hu0, 0.95, 0.13).x} ${P(hu0, 0.95, 0.13).y} L ${P(hu1, 0.95, 0.13).x} ${P(hu1, 0.95, 0.13).y}`} stroke={vien} strokeWidth={2} opacity={0.4} />
      {/* nền sân xi măng: vết nứt, rêu, vũng nước */}
      <polygon points={Q([[-1.4, 1, 0.13], [hu1, 1, 0.13], [hu1, 1, 0], [2.2, 1, 0], [2.2, 1, 0.95], [-1.4, 1, 0.95]])} fill={dem ? '#26242A' : '#4A3E3A'} />
      {[0.3, 0.5, 0.7].map((w) => (
        <path key={`ns${w}`} d={`M ${P(-1.4, 1, w).x} ${P(-1.4, 1, w).y} L ${P(2.2, 1, w).x} ${P(2.2, 1, w).y}`} stroke="#000" strokeWidth={2} opacity={0.25} />
      ))}
      {[-0.4, 0, 0.4, 0.8, 1.2].map((u) => (
        <path key={`nu${u}`} d={`M ${P(u, 1, 0.13).x} ${P(u, 1, 0.13).y} L ${P(u, 1, 0.95).x} ${P(u, 1, 0.95).y}`} stroke="#000" strokeWidth={2} opacity={0.22} />
      ))}
      <polygon points={Q([[-1.4, 1, 0.13], [2.2, 1, 0.13], [2.2, 1, 0.95], [-1.4, 1, 0.95]])} fill={`url(#${id}nen)`} />
      {Array.from({ length: 18 }).map((_, i) => {
        const p = P(-0.4 + rnd(41, i) * 1.8, 1, 0.16 + rnd(42, i) * 0.7);
        return <ellipse key={`ru${i}`} cx={p.x} cy={p.y} rx={10 + rnd(43, i) * 24} ry={3 + rnd(44, i) * 6} fill="#2E3A28" opacity={0.5} />;
      })}
      {me ? (
        <g>
          {[[0.72, 0.58, 110], [0.1, 0.66, 90], [0.48, 0.74, 70]].map(([u, w, r], i) => {
            const p = P(u, 1, w);
            return (
              <g key={`vn${i}`}>
                <ellipse cx={p.x} cy={p.y} rx={r} ry={r * 0.14} fill={dem ? '#1A2030' : '#5A4A50'} opacity={0.85} />
                <ellipse cx={p.x - r * 0.2} cy={p.y - 1} rx={r * 0.4} ry={r * 0.04} fill={dem ? '#FFD9A0' : '#F2A060'} opacity={0.3} />
              </g>
            );
          })}
        </g>
      ) : null}
      {!dem ? <polygon points={Q([[0.62, 1, 0.02], [1.6, 1, 0.02], [1.6, 1, 0.8], [0.9, 1, 0.8]])} fill="#F2A060" opacity={0.14} style={{ mixBlendMode: 'screen' }} /> : null}

      {/* rào: tường thấp + song sắt; cổng sắt hai cánh (trái mở vào sân), giàn hoa giấy trên cổng */}
      {(() => {
        const ra = (u0: number, u1: number) => (
          <g>
            <rect x={B(u0, 0).x} y={B(0, 0.84).y} width={B(u1, 0).x - B(u0, 0).x} height={B(0, 1).y - B(0, 0.84).y} fill={dem ? '#2A2628' : '#5A4A42'} />
            <rect x={B(u0, 0).x} y={B(0, 0.84).y - 6} width={B(u1, 0).x - B(u0, 0).x} height={8} fill={dem ? '#36302E' : '#6E5A4E'} />
            {Array.from({ length: Math.floor((B(u1, 0).x - B(u0, 0).x) / 22) }).map((_, i) => (
              <rect key={i} x={B(u0, 0).x + 10 + i * 22} y={B(0, 0.52).y} width={4} height={B(0, 0.84).y - B(0, 0.52).y} fill={dem ? '#141216' : '#2A2028'} />
            ))}
            <rect x={B(u0, 0).x} y={B(0, 0.52).y} width={B(u1, 0).x - B(u0, 0).x} height={5} fill={dem ? '#141216' : '#2A2028'} />
          </g>
        );
        const cot = (u: number) => (
          <g>
            <rect x={B(u, 0).x - 16} y={B(0, 0.24).y} width={32} height={B(0, 1).y - B(0, 0.24).y} fill={dem ? '#2E2A2C' : '#6A5A4E'} />
            <rect x={B(u, 0).x - 20} y={B(0, 0.24).y - 10} width={40} height={12} fill={dem ? '#3A3436' : '#7A6858'} />
            <rect x={B(u, 0).x + 10} y={B(0, 0.24).y} width={4} height={B(0, 1).y - B(0, 0.24).y} fill={vien} opacity={dem ? 0.15 : 0.45} />
          </g>
        );
        const songCong = (pts4: SP[], n: number) => {
          const out: React.ReactNode[] = [];
          for (let i = 0; i <= n; i++) {
            const f = i / n;
            const t0 = { x: lerp(pts4[0].x, pts4[1].x, f), y: lerp(pts4[0].y, pts4[1].y, f) };
            const b0 = { x: lerp(pts4[3].x, pts4[2].x, f), y: lerp(pts4[3].y, pts4[2].y, f) };
            out.push(<path key={i} d={`M ${t0.x} ${t0.y} L ${b0.x} ${b0.y}`} stroke={dem ? '#121014' : '#24202A'} strokeWidth={4} />);
          }
          return out;
        };
        const canhMo = [P(0.8, 0.3, 0), P(0.86, 0.3, 0.15), P(0.86, 0.98, 0.15), P(0.8, 0.98, 0)];
        const canhDong = [B(0.91, 0.3), B(1.02, 0.3), B(1.02, 0.98), B(0.91, 0.98)];
        return (
          <g>
            {ra(0.72, 0.8)}
            {ra(1.02, 1.9)}
            <polygon points={tron(canhDong)} fill="none" stroke={dem ? '#121014' : '#24202A'} strokeWidth={6} />
            {songCong(canhDong, 7)}
            {cot(0.8)}
            {cot(1.02)}
            <polygon points={tron(canhMo)} fill="none" stroke={dem ? '#121014' : '#24202A'} strokeWidth={6} />
            {songCong(canhMo, 6)}
            <path d={`M ${canhMo[0].x} ${(canhMo[0].y + canhMo[3].y) / 2} L ${canhMo[1].x} ${(canhMo[1].y + canhMo[2].y) / 2}`} stroke={dem ? '#121014' : '#24202A'} strokeWidth={5} />
            <path d={`M ${canhMo[1].x} ${canhMo[1].y} L ${canhMo[2].x} ${canhMo[2].y}`} stroke={vien} strokeWidth={2} opacity={dem ? 0.2 : 0.6} />
            <path d={`M ${B(0.8, 0).x} ${B(0, 0.12).y} Q ${B(0.91, 0).x} ${B(0, -0.02).y} ${B(1.02, 0).x} ${B(0, 0.12).y}`} stroke={dem ? '#141216' : '#2A2028'} strokeWidth={6} fill="none" />
            <HoaGiay
              duong={[B(0.77, 0.6), B(0.78, 0.3), B(0.8, 0.12), B(0.86, 0.04), B(0.91, 0.02), B(0.97, 0.04), B(1.02, 0.12), B(1.04, 0.3), B(1.05, 0.5)]}
              k={1}
              t={t}
              toi={dem ? 1 : 0}
            />
          </g>
        );
      })()}
      {/* chum nước góc nhà, cây cảnh trên hiên */}
      {(() => {
        const c = P(0.69, 0.95, 0.06);
        const k = R.s(0.06) * 0.9;
        return (
          <g>
            <ellipse cx={c.x + 8} cy={c.y + 3} rx={70 * k} ry={12 * k} fill="#000" opacity={0.4} />
            <path d={`M ${c.x - 36 * k} ${c.y} Q ${c.x - 70 * k} ${c.y - 74 * k} ${c.x - 40 * k} ${c.y - 136 * k} L ${c.x + 40 * k} ${c.y - 136 * k} Q ${c.x + 70 * k} ${c.y - 74 * k} ${c.x + 36 * k} ${c.y} Z`} fill={dem ? '#2A1E16' : '#4A3020'} />
            <path d={`M ${c.x + 22 * k} ${c.y - 128 * k} Q ${c.x + 56 * k} ${c.y - 74 * k} ${c.x + 30 * k} ${c.y - 8 * k}`} stroke={vien} strokeWidth={3} fill="none" opacity={0.35} />
            <ellipse cx={c.x} cy={c.y - 140 * k} rx={46 * k} ry={9 * k} fill={dem ? '#3A2E22' : '#5E4A30'} />
          </g>
        );
      })()}
      {(me ? [0.47, -0.3] : [0.47, 0.56, 0.62, -0.3, -0.12]).map((u, i) => {
        const c = P(u, 0.95, 0.09);
        const k = R.s(0.09);
        return (
          <g key={`cc${i}`}>
            <ellipse cx={c.x + 4} cy={c.y + 2} rx={30 * k} ry={6 * k} fill="#000" opacity={0.4} />
            <path d={`M ${c.x - 22 * k} ${c.y - 34 * k} L ${c.x + 22 * k} ${c.y - 34 * k} L ${c.x + 16 * k} ${c.y} L ${c.x - 16 * k} ${c.y} Z`} fill={i % 2 ? '#3E5A6A' : '#7A4A34'} />
            {[[-26, -60], [-8, -78], [12, -72], [26, -54], [0, -52]].map(([a, b], j) => (
              <circle key={j} cx={c.x + a * k} cy={c.y + b * k} r={(14 + (j % 2) * 4) * k} fill={j % 2 ? '#2E4A2E' : '#3A5A36'} />
            ))}
            {!me && i % 2 === 0 ? [[-10, -70], [14, -60], [4, -84]].map(([a, b], j) => <circle key={`f${j}`} cx={c.x + a * k} cy={c.y + b * k} r={4 * k} fill="#D0603A" />) : null}
          </g>
        );
      })}
      {/* dây phơi dưới hiên, quần áo */}
      {(() => {
        const a = P(-0.32, 0.3, 0.1);
        const b = P(0.08, 0.3, 0.1);
        const mid = { x: (a.x + b.x) / 2, y: a.y + 18 };
        const yAt = (x: number) => {
          const tt = (x - a.x) / (b.x - a.x);
          return (1 - tt) * (1 - tt) * a.y + 2 * (1 - tt) * tt * mid.y + tt * tt * b.y;
        };
        const ao = [
          { x: a.x + 40, w: 54, h: 70, c: '#3E5A7A' },
          { x: a.x + 112, w: 44, h: 96, c: '#6A4A3A' },
          { x: a.x + 176, w: 60, h: 64, c: '#7A3A44' },
          { x: a.x + 256, w: 38, h: 80, c: '#C8B89A' },
        ];
        return (
          <g>
            <path d={`M ${a.x} ${a.y} Q ${mid.x} ${mid.y} ${b.x} ${b.y}`} stroke="#141012" strokeWidth={2} fill="none" />
            {ao.map((o, i) => {
              const sw = Math.sin(t / 30 + i) * 3;
              return (
                <g key={i}>
                  <path d={`M ${o.x} ${yAt(o.x)} L ${o.x + o.w} ${yAt(o.x + o.w)} L ${o.x + o.w + sw} ${yAt(o.x + o.w) + o.h} L ${o.x + sw} ${yAt(o.x) + o.h} Z`} fill={dem ? '#2A2630' : o.c} opacity={dem ? 0.9 : 0.85} />
                  <path d={`M ${o.x + 3} ${yAt(o.x) + 3} L ${o.x + 3 + sw} ${yAt(o.x) + o.h}`} stroke={vien} strokeWidth={1.5} opacity={0.3} />
                </g>
              );
            })}
          </g>
        );
      })()}
      {/* xe máy dựng chân chống (nhìn ngang, đầu xe sang phải) */}
      {(() => {
        const g = P(0.02, 1, 0.22);
        const k = stand(R, 0.02, 0.22).scale * 0.82;
        const W = 70 * k;
        const r1 = { x: g.x - 150 * k, y: g.y - W };
        const r2 = { x: g.x + 150 * k, y: g.y - W };
        const than = dem ? '#3A1C1E' : '#7A2A2A';
        return (
          <g>
            <ellipse cx={g.x + 10} cy={g.y + 4} rx={230 * k} ry={16 * k} fill="#000" opacity={0.45} />
            {[r1, r2].map((c, i) => (
              <g key={i}>
                <circle cx={c.x} cy={c.y} r={W} fill="#141214" />
                <circle cx={c.x} cy={c.y} r={W * 0.62} fill="#4A4A50" />
                <circle cx={c.x} cy={c.y} r={W * 0.2} fill="#7A7A82" />
                <path d={`M ${c.x - W * 0.8} ${c.y - W * 0.5} A ${W} ${W} 0 0 1 ${c.x + W * 0.5} ${c.y - W * 0.85}`} stroke={vien} strokeWidth={2} fill="none" opacity={0.35} />
              </g>
            ))}
            <path d={`M ${r1.x - 60 * k} ${r1.y - 70 * k} Q ${r1.x} ${r1.y - 100 * k} ${r1.x + 90 * k} ${r1.y - 92 * k} L ${r1.x + 150 * k} ${r1.y - 40 * k} L ${r1.x + 100 * k} ${r1.y - 20 * k} L ${r1.x - 40 * k} ${r1.y - 30 * k} Z`} fill={than} />
            <path d={`M ${r1.x - 50 * k} ${r1.y - 104 * k} Q ${r1.x + 20 * k} ${r1.y - 118 * k} ${r1.x + 110 * k} ${r1.y - 104 * k} L ${r1.x + 104 * k} ${r1.y - 92 * k} L ${r1.x - 46 * k} ${r1.y - 92 * k} Z`} fill="#1A1618" />
            <path d={`M ${r1.x + 140 * k} ${r1.y - 30 * k} Q ${r2.x - 70 * k} ${r1.y - 30 * k} ${r2.x - 40 * k} ${r2.y - 150 * k} L ${r2.x - 10 * k} ${r2.y - 150 * k} Q ${r2.x - 10 * k} ${r2.y - 60 * k} ${r1.x + 160 * k} ${r1.y - 4 * k} Z`} fill={than} />
            <path d={`M ${r2.x - 26 * k} ${r2.y - 150 * k} L ${r2.x} ${r2.y}`} stroke="#5A5A62" strokeWidth={8 * k} />
            <path d={`M ${r2.x - 60 * k} ${r2.y - 168 * k} L ${r2.x + 10 * k} ${r2.y - 172 * k}`} stroke="#2A2628" strokeWidth={8 * k} strokeLinecap="round" />
            <ellipse cx={r2.x + 6 * k} cy={r2.y - 146 * k} rx={14 * k} ry={10 * k} fill={dem ? '#5A5040' : '#C8B890'} />
            <path d={`M ${r2.x - 40 * k} ${r2.y - 172 * k} L ${r2.x - 46 * k} ${r2.y - 200 * k}`} stroke="#2A2628" strokeWidth={3 * k} />
            <ellipse cx={r2.x - 47 * k} cy={r2.y - 206 * k} rx={9 * k} ry={6 * k} fill="#3A3A42" />
            <path d={`M ${r1.x - 10 * k} ${r1.y + 10 * k} L ${r1.x + 120 * k} ${r1.y + 2 * k}`} stroke="#8A8A90" strokeWidth={10 * k} strokeLinecap="round" />
            <path d={`M ${r1.x + 60 * k} ${r1.y - 10 * k} L ${r1.x + 76 * k} ${g.y}`} stroke="#2A2628" strokeWidth={5 * k} />
            <path d={`M ${r1.x - 50 * k} ${r1.y - 106 * k} Q ${r1.x + 20 * k} ${r1.y - 120 * k} ${r1.x + 110 * k} ${r1.y - 106 * k}`} stroke={vien} strokeWidth={2} fill="none" opacity={0.4} />
          </g>
        );
      })()}
      {/* đồ trên nền sân: chồng két nhựa, ống nước cuộn, cánh hoa giấy rụng, cái chổi dựng cột */}
      {(() => {
        const c = P(1.02, 1, 0.5);
        const k = R.s(0.5);
        return (
          <g>
            <ellipse cx={c.x + 10} cy={c.y + 4} rx={80 * k} ry={12 * k} fill="#000" opacity={0.45} />
            {[0, 1, 2].map((i) => (
              <g key={i}>
                <rect x={c.x - 52 * k + (i % 2) * 4 * k} y={c.y - (i + 1) * 40 * k} width={104 * k} height={38 * k} rx={3 * k} fill={i === 1 ? (dem ? '#1E2A3A' : '#2F5A7A') : dem ? '#3A1A1C' : '#8A2E2A'} />
                {[0.2, 0.4, 0.6, 0.8].map((f) => (
                  <rect key={f} x={c.x - 52 * k + f * 104 * k - 6 * k} y={c.y - (i + 1) * 40 * k + 8 * k} width={10 * k} height={22 * k} rx={2 * k} fill="#000" opacity={0.35} />
                ))}
              </g>
            ))}
            <path d={`M ${c.x - 52 * k} ${c.y - 120 * k} L ${c.x + 52 * k} ${c.y - 120 * k}`} stroke={vien} strokeWidth={2} opacity={dem ? 0.2 : 0.5} />
          </g>
        );
      })()}
      {(() => {
        const c = P(-0.05, 1, 0.74);
        const k = R.s(0.74);
        return (
          <g fill="none" stroke={dem ? '#1A3020' : '#2E6A3A'} strokeWidth={7 * k}>
            {[0, 1, 2].map((i) => (
              <ellipse key={i} cx={c.x + i * 6 * k} cy={c.y - i * 4 * k} rx={(60 - i * 6) * k} ry={(14 - i) * k} />
            ))}
            <path d={`M ${c.x + 60 * k} ${c.y} Q ${c.x + 200 * k} ${c.y + 30 * k} ${c.x + 340 * k} ${c.y + 10 * k}`} />
          </g>
        );
      })()}
      {Array.from({ length: 24 }).map((_, i) => {
        const p = P(0.74 + rnd(101, i) * 0.3, 1, 0.03 + rnd(102, i) * 0.3);
        return <ellipse key={`cg${i}`} cx={p.x} cy={p.y} rx={4 + rnd(103, i) * 3} ry={2} fill={dem ? '#4A2236' : '#B0386E'} opacity={0.7} transform={`rotate(${rnd(104, i) * 180} ${p.x} ${p.y})`} />;
      })}
      {me ? (() => {
        const a = P(0.7, 0.42, 0.6);
        const b = P(0.66, 1, 0.64);
        return (
          <g>
            <path d={`M ${a.x + 8} ${a.y} L ${b.x} ${b.y - 60}`} stroke="#6A5034" strokeWidth={5} />
            <path d={`M ${b.x - 6} ${b.y - 62} L ${b.x - 34} ${b.y} L ${b.x + 26} ${b.y + 4} L ${b.x + 6} ${b.y - 62} Z`} fill={dem ? '#3A3020' : '#8A7244'} />
          </g>
        );
      })() : null}
      {/* bụi chuối góc trái sân */}
      <BuiChuoi x={P(-0.12, 1, 0.42).x} y={P(-0.12, 1, 0.42).y} k={1.25} t={t} mau={dem ? '#141C16' : '#2E4A2C'} mau2={dem ? '#18221A' : '#3A5A34'} vien={dem ? undefined : '#F2A060'} />

      {/* sân nhà bà Sáu: ghế nhựa đỏ dưới hiên, bàn nhựa thấp có ấm chén và một chai, lồng gà */}
      {!me ? (
        <g>
          <GheNhua r={R} u={0.28} w={0.06} mau="#A8382E" />
          {(() => {
            const c = SAN_NEO.banThap;
            const k = R.s(0.12);
            const day = P(0.37, 1, 0.12).y;
            return (
              <g>
                <ellipse cx={c.x + 6} cy={day + 3} rx={66 * k} ry={10 * k} fill="#000" opacity={0.4} />
                {[-1, 1].map((sd) => (
                  <path key={sd} d={`M ${c.x + sd * 44 * k} ${c.y} L ${c.x + sd * 50 * k} ${day}`} stroke="#22506A" strokeWidth={6 * k} />
                ))}
                <ellipse cx={c.x} cy={c.y} rx={56 * k} ry={12 * k} fill="#2F6A8A" />
                <ellipse cx={c.x} cy={c.y - 2} rx={56 * k} ry={12 * k} fill="#3C7E9E" />
                <path d={`M ${c.x - 22 * k} ${c.y - 4} Q ${c.x - 24 * k} ${c.y - 22 * k} ${c.x - 12 * k} ${c.y - 22 * k} Q ${c.x} ${c.y - 22 * k} ${c.x - 2 * k} ${c.y - 4}`} fill="#A89E8C" />
                {[8, 18].map((d) => (
                  <rect key={d} x={c.x + d * k - 3 * k} y={c.y - 10 * k} width={6 * k} height={7 * k} fill="#B6AD9C" />
                ))}
                <ChaiXa x={c.x + 34 * k} y={c.y - 2} s={k * 0.9} />
              </g>
            );
          })()}
          {(() => {
            const c = P(0.62, 1, 0.3);
            const k = R.s(0.3);
            return (
              <g>
                <ellipse cx={c.x + 8} cy={c.y + 3} rx={80 * k} ry={12 * k} fill="#000" opacity={0.4} />
                <path d={`M ${c.x - 70 * k} ${c.y} Q ${c.x - 70 * k} ${c.y - 96 * k} ${c.x} ${c.y - 100 * k} Q ${c.x + 70 * k} ${c.y - 96 * k} ${c.x + 70 * k} ${c.y} Z`} fill="#2A2018" opacity={0.6} />
                <path d={`M ${c.x - 34 * k} ${c.y - 4} Q ${c.x - 44 * k} ${c.y - 50 * k} ${c.x - 10 * k} ${c.y - 54 * k} Q ${c.x + 4 * k} ${c.y - 72 * k} ${c.x + 14 * k} ${c.y - 52 * k} Q ${c.x + 34 * k} ${c.y - 30 * k} ${c.x + 20 * k} ${c.y - 4} Z`} fill={dem ? '#3A2A20' : '#8A5A34'} />
                <circle cx={c.x + 8 * k} cy={c.y - 62 * k} r={3 * k} fill="#A8382E" />
                {Array.from({ length: 11 }).map((_, i) => {
                  const a = Math.PI + (i / 10) * Math.PI;
                  return <path key={i} d={`M ${c.x + Math.cos(a) * 70 * k} ${c.y} Q ${c.x + Math.cos(a) * 72 * k} ${c.y - 60 * k} ${c.x} ${c.y - 100 * k}`} stroke="#8A6A3E" strokeWidth={2.5} fill="none" />;
                })}
                {[0.3, 0.6].map((f) => (
                  <ellipse key={f} cx={c.x} cy={c.y - 100 * k * f} rx={70 * k * Math.sqrt(1 - f * f * 0.5)} ry={8 * k} fill="none" stroke="#8A6A3E" strokeWidth={2.5} />
                ))}
              </g>
            );
          })()}
        </g>
      ) : null}

      {/* mái tôn che sân (nhà mẹ) hoặc mái hiên ngắn (nhà bà Sáu) */}
      {me ? (
        <g>
          <polygon points={Q([[hu0 - 0.4, vMai(0), 0], [hu1, vMai(0), 0], [hu1, vMai(0.62), 0.62], [hu0 - 0.4, vMai(0.62), 0.62]])} fill={dem ? '#2A2624' : '#4E4844'} />
          {Array.from({ length: 50 }).map((_, i) => {
            const u = hu0 - 0.4 + i * 0.03;
            if (u > hu1) return null;
            return <path key={`sm${i}`} d={`M ${P(u, vMai(0), 0).x} ${P(u, vMai(0), 0).y} L ${P(u, vMai(0.62), 0.62).x} ${P(u, vMai(0.62), 0.62).y}`} stroke={i % 2 ? (dem ? '#1E1A18' : '#3E3834') : dem ? '#34302C' : '#5E5852'} strokeWidth={5} />;
          })}
          {Array.from({ length: 30 }).map((_, i) => {
            const u = hu0 - 0.3 + rnd(61, i) * (hu1 - hu0 + 0.2);
            const w = 0.05 + rnd(62, i) * 0.55;
            const p = P(u, vMai(w), w);
            const near = Math.hypot(u - GIOT_U, w - GIOT_W) < 0.12;
            return <ellipse key={`rs${i}`} cx={p.x} cy={p.y} rx={(14 + rnd(63, i) * 34) * R.s(w)} ry={(4 + rnd(64, i) * 8) * R.s(w)} fill={dem ? '#3A2416' : '#7A4428'} opacity={near ? 0.8 : 0.3 + rnd(65, i) * 0.3} />;
          })}
          <ellipse cx={giotTren.x} cy={giotTren.y} rx={26 * R.s(GIOT_W)} ry={8 * R.s(GIOT_W)} fill={dem ? '#2A1A10' : '#5A2E18'} />
          {[0.18, 0.4, 0.6].map((w) => (
            <polygon key={`xg${w}`} points={Q([[hu0 - 0.4, vMai(w), w], [hu1, vMai(w), w], [hu1, vMai(w) + 0.02, w], [hu0 - 0.4, vMai(w) + 0.02, w]])} fill={dem ? '#121012' : '#2A2426'} />
          ))}
          {[[hu1, 0], [hu1, 0.62]].map(([u, w], i) => (
            <path key={`me${i}`} d={`M ${P(u, vMai(0), 0).x} ${P(u, vMai(0), 0).y} L ${P(u, vMai(0.62), 0.62).x} ${P(u, vMai(0.62), 0.62).y}`} stroke={vien} strokeWidth={3} opacity={dem ? 0.2 : 0.55} />
          ))}
          {[-0.05, 0.7].map((u) => {
            const a = P(u, vMai(0.6), 0.6);
            const b = P(u, 1, 0.6);
            const k = R.s(0.6);
            return (
              <g key={`ct${u}`}>
                <ellipse cx={b.x + 8} cy={b.y + 3} rx={30 * k} ry={6 * k} fill="#000" opacity={0.45} />
                <rect x={a.x - 7 * k} y={a.y} width={14 * k} height={b.y - a.y} fill={dem ? '#26242A' : '#4A4650'} />
                <rect x={a.x + 3 * k} y={a.y} width={3 * k} height={b.y - a.y} fill={vien} opacity={dem ? 0.2 : 0.55} />
              </g>
            );
          })}
        </g>
      ) : (
        <g>
          <polygon points={Q([[hu0, top, 0], [hu1, top, 0], [hu1 + 0.02, -0.12, 0.16], [hu0 - 0.02, -0.12, 0.16]])} fill={dem ? '#24222A' : '#4A4648'} />
          {Array.from({ length: 36 }).map((_, i) => {
            const u = hu0 + i * 0.03;
            if (u > hu1) return null;
            return <path key={`sm${i}`} d={`M ${P(u, top, 0).x} ${P(u, top, 0).y} L ${P(u, -0.12, 0.16).x} ${P(u, -0.12, 0.16).y}`} stroke={i % 2 ? '#3A3634' : '#5A5450'} strokeWidth={4} />;
          })}
          <path d={`M ${P(hu0 - 0.02, -0.12, 0.16).x} ${P(hu0 - 0.02, -0.12, 0.16).y} L ${P(hu1 + 0.02, -0.12, 0.16).x} ${P(hu1 + 0.02, -0.12, 0.16).y}`} stroke="#1E1A1C" strokeWidth={7} />
          {[0.0, 0.6].map((u) => {
            const a = P(u, -0.12, 0.15);
            const b = P(u, 0.95, 0.15);
            return <rect key={u} x={a.x - 12} y={a.y} width={24} height={b.y - a.y} fill="#5A6A60" />;
          })}
        </g>
      )}

      {/* bàn ghép dài giữa sân dưới mái, ghế nhựa, chai, chậu hứng nước dột */}
      {me ? (
        <g>
          {ghe.map((g, i) => (
            <GheNhua key={i} r={R} u={g.u} w={g.w} mau={g.mau} />
          ))}
          <polygon points={Q([[BAN.u0 - 0.01, 1, BAN.w0], [BAN.u1 + 0.02, 1, BAN.w0], [BAN.u1 + 0.03, 1, BAN.w1 + 0.03], [BAN.u0, 1, BAN.w1 + 0.03]])} fill="#000" opacity={0.45} />
          {[[BAN.u0 + 0.01, BAN.w1 - 0.005], [BAN.u1 - 0.01, BAN.w1 - 0.005], [0.34, BAN.w1 - 0.005], [BAN.u0 + 0.01, BAN.w0 + 0.005], [BAN.u1 - 0.01, BAN.w0 + 0.005]].map(([u, w], i) => (
            <polygon key={`ch${i}`} points={Q([[u - 0.006, BAN.v, w], [u + 0.006, BAN.v, w], [u + 0.006, 1, w], [u - 0.006, 1, w]])} fill={i < 3 ? '#3A2418' : '#2A1810'} />
          ))}
          <Box r={R} u={[BAN.u0, 0.34]} v={[BAN.v, BAN.v + 0.035]} w={[BAN.w0, BAN.w1]} front="#4A2E20" top="#7A5240" />
          <Box r={R} u={[0.34, BAN.u1]} v={[BAN.v, BAN.v + 0.035]} w={[BAN.w0, BAN.w1]} front="#4A2E20" top="#74503E" />
          <path d={`M ${P(0.34, BAN.v, BAN.w0).x} ${P(0.34, BAN.v, BAN.w0).y} L ${P(0.34, BAN.v, BAN.w1).x} ${P(0.34, BAN.v, BAN.w1).y}`} stroke="#3A2418" strokeWidth={2.5} />
          <path d={`M ${P(BAN.u0, BAN.v, BAN.w1).x} ${P(BAN.u0, BAN.v, BAN.w1).y} L ${P(BAN.u1, BAN.v, BAN.w1).x} ${P(BAN.u1, BAN.v, BAN.w1).y}`} stroke={vien} strokeWidth={2.5} opacity={0.55} />
          {CHO_CHAI.slice(0, nSo)
            .map((c, i) => ({ ...c, i }))
            .sort((a, b) => a.w - b.w)
            .map((c) => {
              const p = P(c.u, BAN.v, c.w);
              return <ChaiXa key={`chai${c.i}`} x={p.x} y={p.y} s={stand(R, c.u, c.w).scale * 0.95} nap={c.nap} sang={dem ? 0.7 : 0.5} />;
            })}
          <ChauHung t={t} x={SAN_NEO.chau.x} y={SAN_NEO.chau.y} size={chauK} cao={0} anh={dem ? '#FFD9A0' : '#F2A060'} />
          <GiotRoi t={t} x={giotTren.x} y0={giotTren.y} y1={chauTop + 10 * chauK} k={chauK * 1.2} />
          <GiotRoi t={t + 9} x={P(0.3, vMai(0.5), 0.5).x} y0={P(0.3, vMai(0.5), 0.5).y} y1={P(0.3, 1, 0.52).y} k={1.1} nhip={46} o={0.6} />
        </g>
      ) : null}

      {/* đêm: bóng đèn dưới mái, thiêu thân; LightVeil; ánh nắng chiều */}
      {dem && me ? <BongDen t={t} x={SAN_DEN.x} y={SAN_DEN.y} len={SAN_DEN.len} s={1.25} /> : null}
      <LightVeil id={`${id}veil`} lights={holes} o={veilO} />
      {dem ? (
        <g>
          {me ? <Glow x={SAN_NEO.bongDen.x} y={SAN_NEO.bongDen.y + 20} r={420} o={0.3} /> : null}
          <rect x={-1500} y={-1500} width={5000} height={4500} fill="#1A2450" opacity={0.18} style={{ mixBlendMode: 'multiply' }} />
          {me
            ? Array.from({ length: 6 }).map((_, i) => {
                const a = t * (0.16 + i * 0.04) + i * 1.7;
                const x = SAN_NEO.bongDen.x + Math.cos(a) * (36 + i * 14) + Math.sin(t / 6 + i) * 8;
                const y = SAN_NEO.bongDen.y + Math.sin(a * 1.4) * (26 + i * 9);
                const fl = Math.sin(t * 2.4 + i) * 4;
                return (
                  <g key={`tt${i}`}>
                    <ellipse cx={x - 3} cy={y - fl * 0.4} rx={4} ry={2 + Math.abs(fl) * 0.3} fill="#E0D0B0" opacity={0.8} />
                    <ellipse cx={x + 3} cy={y - fl * 0.4} rx={4} ry={2 + Math.abs(fl) * 0.3} fill="#E0D0B0" opacity={0.8} />
                  </g>
                );
              })
            : null}
          {me ? <Dust t={t} seed={67} x0={SAN_NEO.bongDen.x - 260} y0={SAN_NEO.bongDen.y} w={520} h={460} n={30} o={0.45} /> : null}
        </g>
      ) : (
        <g>
          <Glow x={1600} y={350} r={520} o={0.35} />
          <rect x={-1500} y={-1500} width={5000} height={4500} fill="#FF9A4A" opacity={0.06} style={{ mixBlendMode: 'screen' }} />
          <Dust t={t} seed={69} x0={1050} y0={300} w={600} h={500} n={26} o={0.45} />
        </g>
      )}
    </g>
  );
};

// ======================================================================================== tiền cảnh

/**
 * Vật sát camera cho chiều sâu, vẽ theo toạ độ màn hình (1920 x 1080), NGOÀI nhóm camera, bọc <Foreground blur={10}>.
 * gian: cột gỗ bên trái + mép mâm, bát, đũa góc dưới phải. bep: lá chuối góc trên phải + cột + miệng xô góc dưới trái.
 * san: cành hoa giấy góc trên trái + lưng ghế nhựa góc dưới phải. flip lật trái phải.
 */
export const NhaQueTruoc: React.FC<{ kind: 'gian' | 'bep' | 'san'; flip?: boolean; t?: number }> = ({ kind, flip = false, t = 0 }) => {
  const f = flip ? 'translate(1920 0) scale(-1 1)' : undefined;
  if (kind === 'gian') {
    return (
      <g transform={f}>
        <rect x={-40} y={-40} width={130} height={1200} fill="#120A08" />
        <rect x={84} y={-40} width={8} height={1200} fill="#E8A060" opacity={0.25} />
        <ellipse cx={1700} cy={1130} rx={440} ry={120} fill="#141210" />
        <ellipse cx={1700} cy={1122} rx={420} ry={108} fill="#24211E" />
        <path d="M 1300 1080 A 420 108 0 0 1 2100 1080" stroke="#E8B070" strokeWidth={4} fill="none" opacity={0.3} />
        <path d="M 1430 1100 Q 1436 1030 1520 1022 Q 1604 1030 1610 1100 Z" fill="#1C1A18" />
        <path d="M 1446 1050 Q 1520 1018 1596 1050" stroke="#3A3630" strokeWidth={6} fill="none" />
        <path d="M 1640 1020 L 1880 950 M 1650 1034 L 1890 966" stroke="#2A1E14" strokeWidth={10} strokeLinecap="round" />
      </g>
    );
  }
  if (kind === 'bep') {
    return (
      <g transform={f}>
        <rect x={-30} y={-40} width={110} height={1200} fill="#14100C" />
        <rect x={74} y={-40} width={6} height={1200} fill="#E8A060" opacity={0.2} />
        <g transform={`rotate(${Math.sin(t / 40) * 1.5} 1920 0)`}>
          <path d="M 1960 -60 Q 1660 20 1500 300 Q 1560 330 1620 250 Q 1760 120 1960 120 Z" fill="#0A100A" />
          <path d="M 1960 100 Q 1740 170 1620 420 Q 1690 430 1730 360 Q 1820 260 1960 260 Z" fill="#0C140C" />
          <path d="M 1940 -40 Q 1700 80 1540 290 M 1940 140 Q 1760 220 1650 400" stroke="#18221A" strokeWidth={5} fill="none" />
        </g>
        <path d="M -40 1120 Q 120 940 360 960 Q 300 1040 340 1120 Z" fill="#0A0C0A" />
      </g>
    );
  }
  return (
    <g transform={f}>
      <g transform={`rotate(${Math.sin(t / 45) * 1.2} 0 0)`}>
        <path d="M -40 -40 Q 260 40 420 200 Q 300 160 -40 220 Z" fill="#101A12" />
        {Array.from({ length: 16 }).map((_, i) => (
          <circle key={i} cx={20 + rnd(97, i) * 380} cy={20 + rnd(98, i) * 170} r={14 + rnd(99, i) * 16} fill={i % 3 ? '#14201A' : '#5A1E3A'} />
        ))}
      </g>
      <path d="M 1560 1120 L 1600 860 Q 1740 820 1880 860 L 1960 1120 Z" fill="#240C0E" />
      <path d="M 1610 900 Q 1740 870 1870 900" stroke="#160608" strokeWidth={14} fill="none" />
    </g>
  );
};
