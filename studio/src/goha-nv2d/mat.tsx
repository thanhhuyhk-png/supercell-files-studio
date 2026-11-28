import React from 'react';
import type { BieuCam, Gioi, Huong } from './mau';
import { catLoi, catNua, duong, elip, netCo, netThuon, type Diem } from './hinh-hoc';

// Nét mặt nhân vật 2D: chép từng nét từ atlas 3D (tools/blender/goha-moi/nhan_vat/ve_mat.py) sang SVG để bản thẻ 2D và
// bản khối 3D cùng một gương mặt. Toạ độ mặt x, y ∈ [-1, 1], x trái → phải như người xem nhìn, y hướng LÊN; nhóm ngoài
// lật trục y (scale(R, -R)) nên số liệu giữ nguyên như bản Python.

type Kieu = {
  ex: number; ey: number; ea: number; eb: number; mauMat: string; may: string; mayR: number; mayY: number;
  mayDai: number; mieng: string; trong: string; luoi: string; miengR: number; my: number; ma: string; maA: number;
  maX: number; maY: number; maAR: number; maBR: number; sang: string; muc: boolean;
};

const KIEU: Record<Huong, Kieu> = {
  'banh-bao': {
    ex: 0.36, ey: -0.02, ea: 0.15, eb: 0.205, mauMat: '#22161C', may: '#3B2620', mayR: 0.042, mayY: 0.34, mayDai: 0.13,
    mieng: '#4A1E26', trong: '#6A1F30', luoi: '#E8707C', miengR: 0.026, my: -0.38, ma: '#F2877F', maA: 0.55,
    maX: 0.56, maY: -0.2, maAR: 0.13, maBR: 0.075, sang: '#FFFFFF', muc: false,
  },
  'den-long': {
    ex: 0.34, ey: 0.02, ea: 0.115, eb: 0.155, mauMat: '#2A160E', may: '#2A160E', mayR: 0.04, mayY: 0.32, mayDai: 0.14,
    mieng: '#2A160E', trong: '#5A1A12', luoi: '#D8604A', miengR: 0.03, my: -0.34, ma: '#FF5A3C', maA: 0.45,
    maX: 0.55, maY: -0.18, maAR: 0.12, maBR: 0.07, sang: '#FFF4DC', muc: true,
  },
};

const P = (d: string, fill: string, op = 1) => <path d={d} fill={fill} opacity={op} />;

/** mí trên cắt mắt: giữ y <= cy + b*h + k*(s*x - |cx|) */
const catMi = (pts: Diem[], cx: number, cy: number, b: number, k: number, h: number, s: number) =>
  catNua(pts, -k * s, 1, cy + b * h - k * Math.abs(cx));

type MatMo = { s: number; cx: number; cy: number; a: number; b: number; mi?: [number, number]; kSang?: number; lech?: Diem };

const MatMoNet: React.FC<{ S: Kieu } & MatMo> = ({ S, s, cx, cy, a, b, mi, kSang = 1, lech = [0, 0] }) => {
  let hinh = elip(cx, cy, a, b);
  if (mi) hinh = catMi(hinh, cx, cy, b, mi[0], mi[1], s);
  const r = a * 0.42 * kSang;
  let dom = elip(cx + a * 0.32 + lech[0], cy + b * 0.38 + lech[1], r, r * 1.1, 32);
  if (mi) dom = catMi(dom, cx, cy, b, mi[0], mi[1] - 0.12, s);
  const dom2 = elip(cx - a * 0.3 + lech[0] * 0.5, cy - b * 0.42 + lech[1] * 0.5, r * 0.42, r * 0.42, 24);
  return (
    <g>
      {P(duong(hinh), S.mauMat)}
      {P(duong(dom), S.sang)}
      {P(duong(dom2), S.sang, 0.9)}
    </g>
  );
};

const LongMi: React.FC<{ S: Kieu; s: number; cx: number; cy: number; a: number; b: number }> = ({ S, s, cx, cy, a, b }) => (
  <g>
    {([[25, 0.085], [52, 0.075]] as const).map(([th, dai]) => {
      const t = (th * Math.PI) / 180;
      const x0 = cx + s * a * Math.cos(t) * 0.97;
      const y0 = cy + b * Math.sin(t) * 0.97;
      const dx = s * Math.cos(t + 0.25) * dai;
      const dy = Math.sin(t + 0.25) * dai;
      return <path key={th} d={netCo([x0, y0], [x0 + dx * 0.55, y0 + dy * 0.45], [x0 + dx, y0 + dy], 0.017)} fill={S.mauMat} />;
    })}
  </g>
);

const MatNham: React.FC<{ S: Kieu; s: number; cx: number; cy: number; a: number; nu: boolean; cong: number; day?: number }> = ({
  S, s, cx, cy, a, nu, cong, day,
}) => {
  const r = day ?? S.mayR * 0.95;
  const mi = nu
    ? ([[0.06, cong > 0 ? 0.03 : -0.03], [0.05, cong > 0 ? 0.065 : -0.06]] as const).map(([dx, dy], i) => {
      const x0 = cx + s * a;
      const y0 = cy + 0.01;
      return <path key={i} d={netCo([x0, y0], [x0 + s * dx * 0.6, y0 + dy * 0.4], [x0 + s * dx, y0 + dy], 0.015)} fill={S.mauMat} />;
    })
    : null;
  return (
    <g>
      <path d={netThuon([cx - a * 1.05, cy + 0.01], [cx, cy + cong * 2], [cx + a * 1.05, cy + 0.01], r)} fill={S.mauMat} />
      {mi}
    </g>
  );
};

const May: React.FC<{ S: Kieu; s: number; cx: number; y: number; trong: number; ngoai: number; cong?: number; day?: number }> = ({
  S, s, cx, y, trong, ngoai, cong = 0.03, day = 1,
}) => {
  const p0: Diem = [cx - s * S.mayDai, y + trong];
  const p2: Diem = [cx + s * S.mayDai, y + ngoai];
  const p1: Diem = [(p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2 + cong];
  const d = S.muc ? netCo(p0, p1, p2, S.mayR * 1.15 * day) : netThuon(p0, p1, p2, S.mayR * day, S.mayR * 0.8 * day);
  return <path d={d} fill={S.may} />;
};

const Giot: React.FC<{ cx: number; cy: number; r: number }> = ({ cx, cy, r }) => {
  const k = 0.552 * r;
  const d = `M${cx},${cy + 2.2 * r} C${cx + 0.3 * r},${cy + 1.4 * r} ${cx + r},${cy + 0.8 * r} ${cx + r},${cy}` +
    ` C${cx + r},${cy - k} ${cx + k},${cy - r} ${cx},${cy - r} C${cx - k},${cy - r} ${cx - r},${cy - k} ${cx - r},${cy}` +
    ` C${cx - r},${cy + 0.8 * r} ${cx - 0.3 * r},${cy + 1.4 * r} ${cx},${cy + 2.2 * r}Z`;
  return (
    <g>
      <path d={d} fill="#9ED8FF" />
      <ellipse cx={cx - r * 0.35} cy={cy + r * 0.1} rx={r * 0.25} ry={r * 0.35} fill="#FFFFFF" opacity={0.9} />
    </g>
  );
};

const Mieng: React.FC<{ S: Kieu; ten: BieuCam; nham: boolean; ex: number; ey: number; b: number }> = ({ S, ten, nham, ex, ey, b }) => {
  const my = S.my;
  const nen = (d: string, w: number, mau = S.mieng) => <path d={d} fill="none" stroke={mau} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />;
  const tron = (a: number, bb: number, y: number, luoi: boolean) => {
    const vung = elip(0, y, a, bb);
    return (
      <g>
        <ellipse cx={0} cy={y} rx={a + S.miengR * 0.6} ry={bb + S.miengR * 0.6} fill={S.mieng} />
        <ellipse cx={0} cy={y} rx={a} ry={bb} fill={S.trong} />
        {luoi ? P(duong(catLoi(elip(0, y - bb * 0.75, a * 0.7, bb * 0.45), vung)), S.luoi) : null}
      </g>
    );
  };
  switch (ten) {
    case 'vui': {
      const rong = 0.16;
      const cao = 0.15;
      const vung = catNua(elip(0, my, rong, cao), 0, 1, my + 0.025);
      const vien = catNua(elip(0, my, rong + S.miengR * 0.6, cao + S.miengR * 0.6), 0, 1, my + 0.045);
      return (
        <g>
          {P(duong(vien), S.mieng)}
          {P(duong(vung), S.trong)}
          {P(duong(catLoi(elip(0, my - cao * 0.78, rong * 0.6, cao * 0.42), vung)), S.luoi)}
        </g>
      );
    }
    case 'buon':
      return (
        <g>
          <path d={netThuon([-0.1, my - 0.05], [0, my + 0.06], [0.1, my - 0.05], S.miengR)} fill={S.mieng} />
          {nham ? null : <Giot cx={ex + 0.02} cy={ey - b - 0.1} r={0.045} />}
        </g>
      );
    case 'so':
      return (
        <g>
          {nen(duong(Array.from({ length: 9 }, (_, i) => [-0.14 + 0.035 * i, my + (i % 2 ? 0.022 : -0.022)] as Diem), false), S.miengR * 1.8)}
          <Giot cx={-0.66} cy={0.4} r={0.05} />
        </g>
      );
    case 'ngac-nhien':
      return tron(0.07, 0.095, my - 0.02, false);
    case 'gian': {
      const y = my - 0.02;
      return (
        <g>
          {nen(`M-0.13,${y}L0.13,${y}`, 0.12)}
          {nen(`M-0.125,${y + 0.004}L0.125,${y + 0.004}`, 0.08, '#F4ECE4')}
          {nen(`M-0.12,${y + 0.004}L0.12,${y + 0.004}`, 0.014)}
          {[-0.06, 0, 0.06].map((x) => <g key={x} opacity={0.8}>{nen(`M${x},${y - 0.03}L${x},${y + 0.035}`, 0.012)}</g>)}
        </g>
      );
    }
    case 'nguong':
      return nen(duong(Array.from({ length: 9 }, (_, i) => [-0.09 + 0.0225 * i, my + 0.01 + 0.018 * Math.sin((i * Math.PI) / 2)] as Diem), false), S.miengR * 1.7);
    case 'noi':
      return tron(0.1, 0.075, my - 0.01, true);
    default:
      return <path d={netThuon([-0.11, my + 0.02], [0, my - 0.1], [0.11, my + 0.02], S.miengR)} fill={S.mieng} />;
  }
};

export type MatProps = {
  huong: Huong;
  gioi: Gioi;
  bieuCam: BieuCam;
  /** mắt nhắm (chớp mắt) */
  nham?: boolean;
  /** tâm mặt và bán kính mặt theo đơn vị của nhóm ngoài */
  x: number;
  y: number;
  R: number;
  /** id duy nhất cho gradient má */
  uid: string;
  /** liếc xuống (đơn vị mặt, 0 = nhìn thẳng); chỉ dịch tròng mắt, không dịch mày */
  nhinXuong?: number;
};

export const Mat: React.FC<MatProps> = ({ huong, gioi, bieuCam: ten, nham = false, x, y, R, uid, nhinXuong = 0 }) => {
  const S = KIEU[huong];
  const nu = gioi === 'nu';
  const { ex, ey } = S;
  const a = S.ea * (nu ? 1.06 : 1);
  const b = S.eb * (nu ? 1.06 : 1);
  const kMa = ({ vui: 1.35, nguong: 1.8, gian: 0.5, so: 0.4, buon: 0.8 } as Partial<Record<BieuCam, number>>)[ten] ?? 1;
  const idMa = `${uid}-ma`;
  const hai = [-1, 1];
  return (
    <g transform={`translate(${x},${y}) scale(${R},${-R})`}>
      <defs>
        <radialGradient id={idMa}>
          <stop offset={0} stopColor={S.ma} stopOpacity={Math.min(1, S.maA * kMa)} />
          <stop offset={0.55} stopColor={S.ma} stopOpacity={Math.min(1, S.maA * kMa) * 0.75} />
          <stop offset={1} stopColor={S.ma} stopOpacity={0} />
        </radialGradient>
      </defs>
      {hai.map((s) => (
        <g key={`ma${s}`}>
          <ellipse cx={s * S.maX} cy={S.maY} rx={S.maAR * (1 + 0.15 * (kMa - 1)) * 1.25} ry={S.maBR * 1.3} fill={`url(#${idMa})`} />
          {ten === 'nguong'
            ? [0, 1, 2].map((i) => {
              const gx = s * S.maX - 0.07 + 0.07 * i;
              return <path key={i} d={`M${gx - 0.025},${S.maY - 0.04}L${gx + 0.025},${S.maY + 0.04}`} stroke="#D8505E" strokeWidth={0.022} strokeLinecap="round" opacity={0.85} />;
            })
            : null}
        </g>
      ))}
      {hai.map((s) => {
        const cx = s * ex;
        if (ten === 'vui') {
          return (
            <g key={s}>
              <May S={S} s={s} cx={cx} y={S.mayY + 0.07} trong={-0.01} ngoai={-0.02} cong={0.06} />
              <MatNham S={S} s={s} cx={cx} cy={ey - 0.02} a={a} nu={nu} cong={0.1} day={S.mayR * 1.1} />
            </g>
          );
        }
        const may = {
          buon: <May S={S} s={s} cx={cx} y={S.mayY + 0.02} trong={0.08} ngoai={-0.05} cong={0} />,
          so: <May S={S} s={s} cx={cx} y={S.mayY + 0.08} trong={0.07} ngoai={-0.02} cong={-0.01} />,
          'ngac-nhien': <May S={S} s={s} cx={cx} y={S.mayY + 0.13} trong={0} ngoai={-0.02} cong={0.06} />,
          gian: <May S={S} s={s} cx={cx} y={S.mayY - 0.02} trong={-0.09} ngoai={0.05} cong={-0.015} day={1.25} />,
          nguong: <May S={S} s={s} cx={cx} y={S.mayY + 0.03} trong={0.05} ngoai={-0.02} cong={0.01} />,
        }[ten as string] ?? <May S={S} s={s} cx={cx} y={S.mayY} trong={-0.005} ngoai={0} cong={0.035} />;
        if (nham) {
          return (
            <g key={s}>
              {may}
              <MatNham S={S} s={s} cx={cx} cy={ey - 0.03} a={a} nu={nu} cong={-0.075} />
            </g>
          );
        }
        let mat: React.ReactNode;
        if (ten === 'buon') mat = <MatMoNet S={S} s={s} cx={cx} cy={ey - 0.02} a={a} b={b * 0.95} mi={[-0.45, 0.55]} />;
        else if (ten === 'so') {
          const ra = a * 1.15;
          const rb = b * 1.12;
          mat = (
            <g>
              <ellipse cx={cx} cy={ey + 0.01} rx={ra} ry={rb} fill="#F6EFE8" />
              <ellipse cx={cx - s * 0.01} cy={ey - 0.01} rx={a * 0.5} ry={a * 0.56} fill={S.mauMat} />
              <ellipse cx={cx - s * 0.01 + a * 0.15} cy={ey + a * 0.18} rx={a * 0.15} ry={a * 0.15} fill={S.sang} />
              <ellipse cx={cx} cy={ey + 0.01} rx={ra + S.mayR * 0.25} ry={rb + S.mayR * 0.25} fill="none" stroke={S.mauMat} strokeWidth={S.mayR * 0.5} />
            </g>
          );
        } else if (ten === 'ngac-nhien') mat = <MatMoNet S={S} s={s} cx={cx} cy={ey + 0.03} a={a * 1.18} b={b * 1.12} kSang={1.15} />;
        else if (ten === 'gian') mat = <MatMoNet S={S} s={s} cx={cx} cy={ey - 0.02} a={a} b={b * 0.95} mi={[0.75, 0.32]} />;
        else if (ten === 'nguong') mat = <MatMoNet S={S} s={s} cx={cx - 0.05} cy={ey - 0.03} a={a * 0.95} b={b * 0.9} mi={[0, 0.42]} lech={[-0.03, -0.02]} />;
        else mat = <MatMoNet S={S} s={s} cx={cx} cy={ey} a={a} b={b} />;
        return (
          <g key={s}>
            {may}
            <g transform={`translate(0,${-nhinXuong})`}>{mat}</g>
            {nu && ten !== 'so' ? <LongMi S={S} s={s} cx={ten === 'nguong' ? cx - 0.05 : cx} cy={ey} a={a} b={b} /> : null}
          </g>
        );
      })}
      <Mieng S={S} ten={ten} nham={nham} ex={ex} ey={ey} b={b} />
    </g>
  );
};

