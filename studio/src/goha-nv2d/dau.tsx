import React from 'react';
import { DA, DEN_THEO_CAM, GO_SAM, TOC, type BieuCam, type Gioi, type Look, nhanSang, sangHon, toiHon, tron } from './mau';
import { boGoc, catmull, duong, muot, netDay, type Diem } from './hinh-hoc';
import { Mat } from './mat';
import { Mang, Net, type Ve } from './ve';

// Đầu nhân vật 2D, gốc toạ độ ở tâm đầu, đơn vị cm, y âm là lên.

// ------------------------------------------------------------------ Đèn Lồng
export const DL = { rx: 23.25, ry: 25, tam: 108.5 } as const;

/** nửa bề ngang quả trứng ở độ cao z (z dương là lên) */
const rongTrung = (z: number) => {
  const u = Math.max(-1, Math.min(1, z / DL.ry));
  return DL.rx * Math.sqrt(1 - u * u) * (1 - 0.05 * u);
};

const trung = (): Diem[] =>
  Array.from({ length: 96 }, (_, i) => {
    const t = (2 * Math.PI * i) / 96;
    const u = Math.sin(t);
    return [DL.rx * Math.cos(t) * (1 - 0.05 * u), -DL.ry * u] as Diem;
  });

/** Một sườn (nan tre) ở kinh độ psi: đường cong dọc theo mặt trứng. */
const suon = (psi: number) => {
  const pts: Diem[] = [];
  for (let i = 0; i <= 24; i++) {
    const z = -0.93 * DL.ry + (1.86 * DL.ry * i) / 24;
    pts.push([Math.sin(psi) * rongTrung(z), -z]);
  }
  return pts;
};

/** Vị trí hạt tua (dưới mép đáy đèn, hai bên cổ) trong hệ toạ độ đầu. */
export const HAT_TUA: Diem[] = [[-8.8, 24.5], [8.8, 24.5]];

export const DauDenLong: React.FC<{ ve: Ve; gioi: Gioi; L: Look; bieuCam: BieuCam; nham: boolean; chap: number; nhinXuong?: number }> = ({
  ve, gioi, L, bieuCam, nham, chap, nhinXuong,
}) => {
  const u = ve.uid;
  const lua = sangHon(L.ao, 0.12);
  const den = DEN_THEO_CAM[bieuCam];
  const k = den.k * chap;
  const mo = k < 1 ? 0.55 + 0.45 * k : 1; // buồn: cả đèn mờ đi
  // độ pha màu đèn vào lụa: giận đỏ rực, ngượng hồng, buồn xanh lạnh rõ hơn các cảm xúc khác
  const w = ({ gian: 1.9, nguong: 1.4, buon: 1.5 } as Partial<Record<BieuCam, number>>)[bieuCam] ?? 1;
  const loi = nhanSang(sangHon(tron(lua, den.mau, Math.min(0.85, 0.35 * w)), Math.max(0, Math.min(0.62, 0.14 + 0.3 * (k - 0.6)))), mo);
  const giua = nhanSang(tron(lua, den.mau, Math.min(0.6, 0.2 * w)), mo);
  const mep = nhanSang(toiHon(lua, 0.22), mo);
  const nan = tron(lua, '#4A2A1A', 0.45);
  const vo = duong(trung());
  const go = (d: string, i: number) => <Mang key={i} ve={ve} d={d} mau={GO_SAM} />;
  const ngang = (w: number, z0: number, z1: number, r: number | number[]) =>
    boGoc([[-w, -z0], [w, -z0], [w, -z1], [-w, -z1]], r);
  // độ cao tính từ tâm đầu (cm): đỉnh trứng 25, đáy −25
  return (
    <g>
      <defs>
        <radialGradient id={`${u}-lua`} cx={0.5} cy={0.56} r={0.58}>
          <stop offset={0} stopColor={loi} />
          <stop offset={0.5} stopColor={giua} />
          <stop offset={0.86} stopColor={mep} />
          <stop offset={1} stopColor={toiHon(mep, 0.12)} />
        </radialGradient>
        <clipPath id={`${u}-vo`}>
          <path d={vo} />
        </clipPath>
      </defs>
      <path d={vo} fill={`url(#${u}-lua)`} />
      <g clipPath={`url(#${u}-vo)`}>
        {/* múi sáng giữa, tối dần về nan: dải tối mềm dọc mỗi nan */}
        {[-67.5, -22.5, 22.5, 67.5].map((g) => (
          <path key={`m${g}`} d={duong(suon((g * Math.PI) / 180), false)} fill="none" stroke={toiHon(lua, 0.45)} strokeWidth={4} opacity={0.26 * mo} />
        ))}
        {[-67.5, -22.5, 22.5, 67.5].map((g) => (
          <Net key={`n${g}`} d={duong(suon((g * Math.PI) / 180), false)} mau={nan} w={0.4} op={0.9} />
        ))}
        {/* hai nan ngang mảnh gần nắp và đáy */}
        <Net d={`M${-rongTrung(19.5)},-19.5Q0,-17.5 ${rongTrung(19.5)},-19.5`} mau={nan} w={0.26} op={0.5} />
        <Net d={`M${-rongTrung(-19.5)},19.5Q0,21.5 ${rongTrung(-19.5)},19.5`} mau={nan} w={0.26} op={0.5} />
      </g>
      <path d={vo} fill="none" stroke={toiHon(lua, 0.3)} strokeWidth={0.3} opacity={0.6} />
      <Mat huong="den-long" gioi={gioi} bieuCam={bieuCam} nham={nham} x={0} y={2} R={20} uid={u} nhinXuong={nhinXuong} />
      {/* đáy gỗ hai tầng có gờ */}
      {[ngang(6, -28.55, -24.95, [0.8, 0.8, 0.4, 0.4]), ngang(9.5, -25.75, -21.75, 1.4), ngang(10.5, -25.5, -23.2, 1.1)].map(go)}
      <Net d="M-10.2,23.4L10.2,23.4" mau={sangHon(GO_SAM, 0.3)} w={0.3} op={0.8} />
      {/* nắp gỗ tiện hai tầng, hai gờ, núm */}
      {[ngang(10.5, 21.75, 25.75, [1.6, 1.6, 1.6, 1.6]), ngang(11.6, 23.15, 25.55, 1.1), ngang(7, 24.95, 30.95, [1, 1, 2, 2]), ngang(8, 29.75, 31.75, 0.9)].map(go)}
      <Mang ve={ve} d={duong([[0, -36.1], ...Array.from({ length: 23 }, (_, i) => {
        const t = Math.PI * (i + 1) / 12;
        return [2.6 * Math.sin(t), -33.55 - 2.2 * Math.cos(t)] as Diem;
      })])} mau={GO_SAM} />
      <Net d="M-11.2,-25.3L11.2,-25.3" mau={sangHon(GO_SAM, 0.3)} w={0.3} op={0.8} />
      <Net d="M-7.6,-31.55L7.6,-31.55" mau={sangHon(GO_SAM, 0.3)} w={0.28} op={0.8} />
      <Net d="M-6.6,-28L6.6,-28" mau={toiHon(GO_SAM, 0.4)} w={0.22} op={0.8} />
    </g>
  );
};

/** Tua ngắn loe đuôi treo dưới mép đáy đèn; luôn rủ thẳng theo trọng lực. */
export const Tua: React.FC<{ ve: Ve; gioi: Gioi; L: Look; x: number; y: number; lac: number }> = ({ ve, gioi, L, x, y, lac }) => {
  const dai = gioi === 'nu' ? 12 : 9;
  const mau = gioi === 'nu' ? L.phu : '#D8392C';
  const t0 = dai * 0.42;
  const d = `M-0.9,0L0.9,0L1.1,${t0}Q2.6,${dai * 0.75} 3.3,${dai}Q1.6,${dai + 0.9} 0,${dai + 0.4}Q-1.6,${dai + 0.9} -3.3,${dai}Q-2.6,${dai * 0.75} -1.1,${t0}Z`;
  return (
    <g transform={`translate(${x},${y}) rotate(${lac})`}>
      <Mang ve={ve} d={d} mau={mau} />
      {[-1.9, -0.65, 0.65, 1.9].map((sx) => (
        <Net key={sx} d={`M${sx * 0.45},${t0 + 1}L${sx},${dai - 0.2}`} mau={toiHon(mau, 0.25)} w={0.2} op={0.8} />
      ))}
      <path d={boGoc([[-1.5, t0 - 0.4], [1.5, t0 - 0.4], [1.5, t0 + 0.9], [-1.5, t0 + 0.9]], 0.4)} fill={toiHon(mau, 0.2)} />
      <circle cx={0} cy={-0.4} r={2} fill={GO_SAM} />
      <circle cx={-0.6} cy={-1} r={0.6} fill={sangHon(GO_SAM, 0.35)} />
    </g>
  );
};

// ------------------------------------------------------------------ Bánh Bao
export const BB = { R: 26.2, tam: 90 } as const;

const vongToc = (r: number, a0: number, a1: number, n = 24): Diem[] =>
  Array.from({ length: n + 1 }, (_, i) => {
    const a = ((a0 + ((a1 - a0) * i) / n) * Math.PI) / 180;
    return [r * Math.cos(a), -r * Math.sin(a)] as Diem;
  });

const da = (): Diem[] =>
  Array.from({ length: 96 }, (_, i) => {
    const t = (2 * Math.PI * i) / 96;
    const u = Math.sin(t);
    return [BB.R * Math.cos(t) * (1 + 0.07 * Math.pow(Math.max(0, -u), 1.3)), -0.9 * BB.R * u] as Diem;
  });

export const DauBanhBao: React.FC<{ ve: Ve; gioi: Gioi; L: Look; bieuCam: BieuCam; nham: boolean; nhinXuong?: number }> = ({ ve, gioi, L, bieuCam, nham, nhinXuong }) => {
  const nu = gioi === 'nu';
  const sangToc = sangHon(TOC, 0.16);
  const sau = nu ? [...vongToc(28, -38, 218, 40)] : [...vongToc(27.6, -2, 182, 36)];
  const truoc = nu
    ? [...vongToc(28, 2, 178, 30), [-26.2, -0.5], [-23.5, -3], [-20.5, -8], [-16.5, -11.6], [-12, -12.2], [-6, -11.2], [0, -9.4],
      [6, -7.4], [11, -6], [15.5, -5.2], [20, -4], [24, -1.6]] as Diem[]
    : [...vongToc(27.6, 6, 174, 30), [-25.8, -1.8], [-23.6, -2.6], [-21.4, -7.4], [-17.6, -10.6], [-14.5, -10.9], [-10.4, -7.4],
      [-6.8, -11.4], [-3.6, -11.8], [0.6, -7], [4, -11.4], [7.4, -11.6], [11.5, -7.6], [15, -10.9], [19, -10.4], [22, -7],
      [24, -2.6], [26.2, -2]] as Diem[];
  // tô màu tóc: lớp sau (khung mặt hai bên), lớp trước (mái)
  const ve1 = (d: string) => <Mang ve={ve} d={d} mau={TOC} />;
  const hoi: Diem[] = [[0, -1.0], [0, -1.18], [0.07, -1.32], [0.12, -1.46], [0.06, -1.58], [-0.04, -1.6], [-0.1, -1.51], [-0.09, -1.42]]
    .map(([x, z]) => [x * 1.4 * BB.R, z * BB.R] as Diem);
  return (
    <g>
      {ve1(muot(sau))}
      {nu ? null : [-1, 1].map((s) => (
        <g key={s}>
          <Mang ve={ve} d={duong([...Array.from({ length: 24 }, (_, i) => {
            const t = (2 * Math.PI * i) / 24;
            return [s * 27 + 3 * Math.cos(t), 1.1 + 4.4 * Math.sin(t)] as Diem;
          })])} mau={DA} />
          <ellipse cx={s * 27.6} cy={1.1} rx={1.3} ry={2.4} fill={toiHon(DA, 0.18)} />
        </g>
      ))}
      <Mang ve={ve} d={duong(da())} mau={DA} day />
      {nu ? [-1, 1].map((s) => (
        <Mang key={`b${s}`} ve={ve} d={duong(Array.from({ length: 32 }, (_, i) => {
          const t = (2 * Math.PI * i) / 32;
          return [s * 18.9 + 7.9 * Math.cos(t), -21.5 + 7.9 * Math.sin(t)] as Diem;
        }))} mau={TOC} />
      )) : <path d={netDay(catmull(hoi, 6), (t) => 1.5 - 0.75 * t)} fill={TOC} />}
      {ve1(muot(truoc))}
      {/* ánh tóc: cung sáng mảnh phía có đèn */}
      <path d={`M${ve.Ls * 6},-25.2Q${ve.Ls * 16},-22.6 ${ve.Ls * 21},-15.5`} fill="none" stroke={sangToc} strokeWidth={1.1} strokeLinecap="round" opacity={0.75} />
      {nu ? (
        <g>
          {[-1, 1].map((s) => {
            // dây buộc: dải ôm theo vành tóc ngay chân búi
            const g = Math.atan2(-21.5, s * 18.9);
            const r = 27.3;
            const p = (d: number): Diem => [r * Math.cos(g + d), r * Math.sin(g + d)];
            const [a, b] = [p(-0.22), p(0.22)];
            return (
              <path key={s} d={`M${a[0]},${a[1]}A${r},${r} 0 0 1 ${b[0]},${b[1]}`} fill="none" stroke={L.phu} strokeWidth={2} strokeLinecap="round" />
            );
          })}
          <g transform="translate(13.6,-15.7) rotate(-14)">
            {[-1, 1].map((s) => (
              <Mang key={s} ve={ve} d={`M0,0L${s * 4.2},-2.4Q${s * 5.4},0 ${s * 4.2},2.4Z`} mau={L.phu} />
            ))}
            <circle cx={0} cy={0} r={1.1} fill={toiHon(L.phu, 0.18)} />
          </g>
          {[[-12, -26, -16, -12.4], [-3, -27.4, -6, -10.6]].map(([x0, y0, x1, y1], i) => (
            <Net key={i} d={`M${x0},${y0}Q${(x0 + x1) / 2 + 3},${(y0 + y1) / 2} ${x1},${y1}`} mau={sangToc} w={0.3} op={0.6} />
          ))}
        </g>
      ) : null}
      <Mat huong="banh-bao" gioi={gioi} bieuCam={bieuCam} nham={nham} x={0} y={0.8} R={0.9 * BB.R} uid={ve.uid} nhinXuong={nhinXuong} />
    </g>
  );
};
