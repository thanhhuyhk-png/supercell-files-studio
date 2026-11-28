import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { KitDefs } from '../kit';
import { SetDefs } from '../light';
import { Mark, Cam, WIDE, frameOn, clampCam } from './cam';
import { Nv, LIGHT } from '../goha-nv';
import { Bep, BEP, Plate } from './bep';
import { BepTren, BEP_TREN, PlateTop } from './bep-tren';
import { NhaAnTren } from './nha-an-tren';
import { NhaAn, NHA_AN, cafMark } from './nha-an';
import { SanTap, SAN_TAP } from './san-tap';
import { Gara, GARA } from './gara';
import { SanTruong, SAN_TRUONG } from './san-truong';
import { PhongYTe, PHONG_Y_TE } from './phong-y-te';
import { KhungCua, KHUNG_CUA } from './khung-cua';
import { PhongKhach, PHONG_KHACH } from './phong-khach';
import { SoDo, SO_DO, DrawOn, SchLabel, SD } from './so-do';
import { HanhLang, HANH_LANG, hallMark } from './hanh-lang';

// Bảng thử bối cảnh 2D: mỗi khung là một góc nhìn (khung xa, khung gần) của một bối cảnh, có người đứng thế màu
// xám để soi tỉ lệ (người thật là việc của P1). Render một khung:
//   npx remotion still src/index.ts XemBoiCanh2D out/lie-shrink/2d/boi-canh/<ten>.png --frame=<n>

/** Người đứng thế: khối đầu + thân theo tỉ lệ đầu : thân ≈ 1 : 1,6, cao đúng cm ở mark. Chỉ để soi tỉ lệ. */
export const StandIn: React.FC<{ m: Mark; cm: number; c?: string; label?: boolean }> = ({ m, cm, c = '#E8DCCB', label = true }) => {
  const H = cm * m.k;
  const head = H * 0.385;
  const bodyW = H * 0.3;
  return (
    <g opacity={0.85}>
      <ellipse cx={m.x} cy={m.y} rx={bodyW * 0.7} ry={bodyW * 0.12} fill="#000" opacity={0.25} />
      <rect x={m.x - bodyW / 2} y={m.y - H + head * 0.9} width={bodyW} height={H - head * 0.9} rx={bodyW * 0.3} fill={c} />
      <ellipse cx={m.x} cy={m.y - H + head / 2} rx={head * 0.52} ry={head / 2} fill={c} />
      {label ? (
        <text x={m.x} y={m.y - H - 10} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={22} fill="#fff">
          {cm}
        </text>
      ) : null}
    </g>
  );
};

type View = { name: string; draw: (t: number) => React.ReactNode };
const M = BEP.marks;
const kitchenNear: Cam = clampCam(frameOn(M.stove, 160, 'medium', { side: 1 }), BEP.bounds);

export const VIEWS: View[] = [
  {
    name: 'bep-dem-xa',
    draw: (t) => (
      <Bep cam={WIDE} t={t} night={1} wallMarkCm={160} steam front={<StandIn m={M.stove} cm={160} />}>
        <StandIn m={M.youSeat} cm={156} c="#E9A93A" />
        <Plate x={BEP.table.cx} y={772} />
      </Bep>
    ),
  },
  {
    name: 'bep-dem-gan',
    draw: (t) => (
      <Bep cam={kitchenNear} t={t} night={1} steam front={<StandIn m={M.stove} cm={160} />}>
        <Plate x={BEP.table.cx} y={772} />
      </Bep>
    ),
  },
  {
    name: 'bep-sang-xa',
    draw: (t) => (
      <Bep cam={WIDE} t={t} night={0} front={<StandIn m={M.momStand} cm={160} />}>
        <StandIn m={M.youSeat} cm={156} c="#E9A93A" />
      </Bep>
    ),
  },
  {
    name: 'hanh-lang-xa',
    draw: (t) => (
      <HanhLang t={t}>
        <StandIn m={hallMark(0.45, 0.4)} cm={172} c="#5E8A4A" />
        <StandIn m={HANH_LANG.marks.lockers} cm={156} c="#E9A93A" />
        <StandIn m={HANH_LANG.marks.door} cm={168} c="#C0612B" />
      </HanhLang>
    ),
  },
  {
    name: 'hanh-lang-gan',
    draw: (t) => (
      <HanhLang t={t} cam={clampCam(frameOn(HANH_LANG.marks.door, 168, 'medium', { side: 1 }), HANH_LANG.bounds)}>
        <StandIn m={HANH_LANG.marks.door} cm={168} c="#C0612B" />
      </HanhLang>
    ),
  },
  {
    name: 'nha-an-am-xa',
    draw: (t) => (
      <NhaAn t={t} cold={0}>
        <StandIn m={cafMark(0.3, 0.465)} cm={165} c="#B9C93A" />
        <StandIn m={NHA_AN.marks.seat} cm={156} c="#E9A93A" />
        <StandIn m={NHA_AN.marks.seatL} cm={170} c="#6E4FA8" />
        <StandIn m={NHA_AN.marks.seatR} cm={158} c="#E27A9A" />
      </NhaAn>
    ),
  },
  {
    name: 'nha-an-lanh-xa',
    draw: (t) => (
      <NhaAn t={t} cold={1} front={<StandIn m={NHA_AN.marks.aisle} cm={156} c="#E9A93A" />}>
        <StandIn m={NHA_AN.marks.seatL} cm={170} c="#6E4FA8" />
        <StandIn m={NHA_AN.marks.seatR} cm={158} c="#E27A9A" />
      </NhaAn>
    ),
  },
  {
    name: 'nha-an-gan',
    draw: (t) => (
      <NhaAn t={t} cold={0} cam={clampCam(frameOn(NHA_AN.marks.seatL, 170, 'mcu', { side: -1 }), NHA_AN.bounds)}>
        <StandIn m={NHA_AN.marks.seatL} cm={170} c="#6E4FA8" />
      </NhaAn>
    ),
  },
  {
    name: 'san-tap-xa',
    draw: (t) => (
      <SanTap t={t}>
        {SAN_TAP.marks.team.map((m, i) => (
          <StandIn key={i} m={m} cm={166} c="#2F6DB5" label={i === 0} />
        ))}
        <StandIn m={SAN_TAP.marks.coach} cm={183} c="#B8322E" />
      </SanTap>
    ),
  },
  {
    name: 'san-tap-gan',
    draw: (t) => (
      <SanTap t={t} cam={clampCam(frameOn(SAN_TAP.marks.coach, 183, 'close', { side: 1 }), SAN_TAP.bounds)}>
        <StandIn m={SAN_TAP.marks.coach} cm={183} c="#B8322E" />
      </SanTap>
    ),
  },
  {
    name: 'gara-xa',
    draw: (t) => (
      <Gara t={t}>
        <StandIn m={GARA.marks.seller} cm={176} c="#5B7FA6" />
        <StandIn m={GARA.marks.you} cm={156} c="#E9A93A" />
      </Gara>
    ),
  },
  {
    name: 'gara-gan',
    draw: (t) => (
      <Gara t={t} cam={clampCam(frameOn(GARA.marks.seller, 176, 'medium', { side: 1 }), GARA.bounds)}>
        <StandIn m={GARA.marks.seller} cm={176} c="#5B7FA6" />
      </Gara>
    ),
  },
  {
    name: 'san-truong-xa',
    draw: (t) => (
      <SanTruong t={t}>
        {[0, 1, 2, 3].map((i) => (
          <StandIn key={i} m={{ ...SAN_TRUONG.marks.path, x: 600 + i * 220 }} cm={150 + i * 6} c={['#E9A93A', '#5E8A4A', '#E27A9A', '#2F6DB5'][i]} label={false} />
        ))}
      </SanTruong>
    ),
  },
  {
    name: 'san-truong-gan',
    draw: (t) => <SanTruong t={t} cam={{ x: 1100, y: 640, z: 1.8 }} />,
  },
  {
    name: 'phong-y-te-xa',
    draw: (t) => (
      <PhongYTe t={t} headCm={156}>
        <StandIn m={PHONG_Y_TE.marks.measure} cm={156} c="#E9A93A" />
      </PhongYTe>
    ),
  },
  {
    name: 'phong-y-te-gan',
    draw: (t) => (
      <PhongYTe t={t} headCm={156} cam={clampCam(frameOn(PHONG_Y_TE.marks.measure, 156, 'close', { side: -1 }), PHONG_Y_TE.bounds)}>
        <StandIn m={PHONG_Y_TE.marks.measure} cm={156} c="#E9A93A" />
      </PhongYTe>
    ),
  },
  {
    name: 'khung-cua-xa',
    draw: (t) => (
      <KhungCua t={t} night={1}>
        <StandIn m={KHUNG_CUA.marks.door} cm={160} c="#4F8C88" />
      </KhungCua>
    ),
  },
  {
    name: 'khung-cua-gan',
    draw: (t) => (
      <KhungCua t={t} night={1} cam={{ x: 1140, y: 330, z: 2.4 }} marks={[...KHUNG_CUA.family, ...[159, 158, 157].map((cm) => ({ cm, c: '#C0306A' }))]} />
    ),
  },
  {
    name: 'phong-khach-xa',
    draw: (t) => (
      <PhongKhach t={t}>
        <StandIn m={PHONG_KHACH.marks.mom} cm={150} c="#4F8C88" />
      </PhongKhach>
    ),
  },
  {
    name: 'phong-khach-gan',
    draw: (t) => <PhongKhach t={t} cam={clampCam(frameOn(PHONG_KHACH.marks.sofa, 156, 'medium', { side: 0, dy: 0.1 }), PHONG_KHACH.bounds)} />,
  },
  {
    name: 'so-do-xa',
    draw: (t) => (
      <SoDo t={t}>
        <StandIn m={SO_DO.marks.host} cm={156} c="#E9A93A" />
        <DrawOn d="M 900 700 L 1100 420 L 1300 560 L 1600 300" t={60} color={SD.live} width={8} />
        <SchLabel x={1250} y={240} t={20} text="1.65 LIES / DAY" size={56} />
      </SoDo>
    ),
  },
  {
    name: 'so-do-nghieng',
    draw: (t) => (
      <SoDo t={t} tilt={1}>
        <StandIn m={SO_DO.marks.host} cm={156} c="#E9A93A" />
      </SoDo>
    ),
  },
  {
    name: 'bep-tren',
    draw: (t) => (
      <BepTren t={t}>
        <PlateTop x={BEP_TREN.center.x} y={BEP_TREN.center.y} />
        <PlateTop x={BEP_TREN.you.x} y={BEP_TREN.you.y} r={100} lid={false} food={0.3} />
      </BepTren>
    ),
  },
  {
    name: 'nha-an-tren',
    draw: (t) => <NhaAnTren t={t} />,
  },
  {
    name: 'bep-dem-cuc-xa',
    draw: (t) => (
      <Bep cam={clampCam({ x: 960, y: 540, z: 0.78 }, BEP.bounds)} t={t} night={1} front={<StandIn m={M.stove} cm={160} />}>
        <StandIn m={M.youSeat} cm={156} c="#E9A93A" />
      </Bep>
    ),
  },
  {
    name: 'hanh-lang-cuc-xa',
    draw: (t) => <HanhLang t={t} cam={clampCam({ x: 960, y: 540, z: 0.8 }, HANH_LANG.bounds)} />,
  },
  {
    name: 'bep-dem-nv-xa',
    draw: (t) => (
      <Bep cam={WIDE} t={t} night={1} steam front={<Nv who="mom" x={M.stove.x} floor={M.stove.y} pxPerCm={M.stove.k} face="smile" yaw={0.5} facing={-1} light={LIGHT.night} t={t} />}>
        <Nv who="you" x={M.youSeat.x} floor={M.youSeat.y} pxPerCm={M.youSeat.k} seat={45} body="sitTable" face="neutral" yaw={0.5} facing={1} light={LIGHT.night} t={t} />
        <Plate x={BEP.table.cx} y={772} />
      </Bep>
    ),
  },
  {
    name: 'bep-dem-nv-gan',
    draw: (t) => {
      const cam = clampCam(frameOn(M.stove, 160, 'mcu', { side: 1 }), BEP.bounds);
      return <Bep cam={cam} t={t} night={1} steam front={<Nv who="mom" x={M.stove.x} floor={M.stove.y} pxPerCm={M.stove.k} face="smile" yaw={0.5} facing={-1} light={LIGHT.night} t={t} zoom={cam.z} />} />;
    },
  },
];

export const XemBoiCanh2D: React.FC = () => {
  const f = useCurrentFrame();
  const v = VIEWS[Math.min(VIEWS.length - 1, f)];
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <KitDefs />
        <SetDefs />
        {v.draw(48)}
      </svg>
    </AbsoluteFill>
  );
};
export const XEM_BOI_CANH_FRAMES = VIEWS.length;
export default XemBoiCanh2D;
