import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { KitDefs } from './kit';
import { SetDefs } from './light';
import { Nv, LIGHT } from './goha-nv';
import { Cam, WIDE, Layer, frameOn, clampCam, HanhLangBack, HanhLangFront, HANH_LANG, PhongKhach, SoDo, SO_DO, Bep, BEP, LinGrad } from './sets2d';
import {
  CamKey, camTrack, camVel, Smear, Depth, depthCss, focusTrack, EdgeFg, WhipPan, PushThrough, Dip, Plate, Flight, FlightFx, flightL, flightTotal, Hole,
} from './may25d';

// Bảng xem thử engine/may25d.tsx (composition XemMay25D, 360 khung, 30 fps). Một mạch 12 s theo đồng hồ cả phim:
//   0–136   bay nhiều cấp: trời cao → mái trường → mặt tiền trường (mây che chỗ đổi cấp) → chui cửa vào hành lang
//   136–240 hành lang: giữ, đẩy 1,9 lần (thị sai + mép tủ che), giữ, kéo nét ra bạn đứng gần, lia nhanh (quét nhoè)
//   240–252 whip-pan sang phòng khách; 262–298 đẩy xuyên màn hình TV vào sơ đồ (loá kính)
//   306     dip kem đổi chương sang bếp sáng; 316–358 cú đẩy có lấy đà
//   npx remotion still src/index.ts XemMay25D out/lie-shrink/25d/may/<ten>.png --frame=<n>

const label = (s: string) => (
  <text x={40} y={60} fontFamily="IBM Plex Mono" fontSize={26} fill="#FFFFFF" opacity={0.75} stroke="#00000055" strokeWidth={3} paintOrder="stroke">
    {s}
  </text>
);

// ------------------------------------------------------------------ các tấm của cú bay (hình khối đơn giản)
/** Sân trường nhìn từ trên (khung 1920 × 1080): ba dãy mái chữ U, sân cát, sân bóng, cây, học sinh chấm nhỏ. */
const Campus: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <rect x={-400} y={-300} width={2720} height={1680} fill="#5E8A5A" />
    <rect x={60} y={60} width={1800} height={960} rx={30} fill="#E8B880" />
    {[[120, 120, 400, 840], [120, 120, 1680, 260], [1400, 120, 400, 840]].map(([x, y, w, h], i) => (
      <g key={i}>
        <rect x={x} y={y} width={w} height={h} fill="#C9577E" />
        <rect x={x + 16} y={y + 16} width={w - 32} height={h - 32} fill="#DA6E90" />
        <path d={w > h ? `M ${x + 20} ${y + h / 2} L ${x + w - 20} ${y + h / 2}` : `M ${x + w / 2} ${y + 20} L ${x + w / 2} ${y + h - 20}`} stroke="#F2A0B4" strokeWidth={10} />
      </g>
    ))}
    <rect x={720} y={560} width={480} height={300} fill="#E9925A" />
    <rect x={740} y={580} width={440} height={260} fill="none" stroke="#FFF1DA" strokeWidth={6} />
    <circle cx={960} cy={710} r={46} fill="none" stroke="#FFF1DA" strokeWidth={6} />
    {[[600, 480], [1320, 480], [600, 920], [1320, 920], [880, 440], [1040, 440]].map(([x, y], i) => (
      <g key={i}>
        <circle cx={x} cy={y + 10} r={56} fill="#2E5A4A" opacity={0.4} />
        <circle cx={x} cy={y} r={56} fill="#3E8A6A" />
        <circle cx={x - 14} cy={y - 16} r={22} fill="#5CB088" />
      </g>
    ))}
    {Array.from({ length: 14 }).map((_, i) => (
      <circle key={i} cx={560 + ((i * 97 + t * (i % 2 ? 1.2 : -1)) % 800 + 800) % 800} cy={470 + (i % 5) * 110} r={9} fill={['#E9A93A', '#3A9E9C', '#E0607A'][i % 3]} />
    ))}
  </g>
);

/** Thành phố lúc hoàng hôn nhìn từ rất cao; khu trường ở giữa là bản thu nhỏ của Campus (ô của cấp sau). */
const CAMPUS_HOLE: Hole = { x: 1000, y: 560, w: 400 };
const City: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <rect x={-400} y={-300} width={2720} height={1680} fill="#4E3A78" />
    {Array.from({ length: 12 * 7 }).map((_, i) => {
      const cx = -300 + (i % 12) * 220;
      const cy = -200 + Math.floor(i / 12) * 220;
      const park = (i * 37) % 11 === 0;
      return <rect key={i} x={cx} y={cy} width={180} height={180} rx={10} fill={park ? '#4E7A5A' : ['#7A4E8E', '#8A5A9A', '#6E4682'][i % 3]} />;
    })}
    <path d="M -400 900 C 300 700 700 1100 1200 880 S 2000 700 2400 820 L 2400 960 C 2000 860 1500 1040 1200 1010 S 300 860 -400 1040 Z" fill="#3A6AA0" />
    {Array.from({ length: 40 }).map((_, i) => (
      <circle key={i} cx={-200 + ((i * 263) % 2400)} cy={-150 + ((i * 151) % 1400)} r={4} fill="#FFD27A" opacity={0.5 + 0.5 * Math.sin(t / 9 + i)} />
    ))}
    <rect x={CAMPUS_HOLE.x - 220} y={CAMPUS_HOLE.y - 135} width={440} height={270} rx={14} fill="#5E8A5A" />
    <g transform={`translate(${CAMPUS_HOLE.x - 200} ${CAMPUS_HOLE.y - 112.5}) scale(${400 / 1920})`}>
      <Campus t={t} />
    </g>
  </g>
);

/** Mặt tiền trường lúc hoàng hôn (hình khối): trời p 0,15, đồi p 0,4, nhà p 1 có cổng 16:9 sáng (ô vào hành lang), bụi p 1,5. */
const DOOR: Hole = { x: 960, y: 832, w: 128, r: 6 };
const Front: React.FC<{ cam: Cam; t: number }> = ({ cam, t }) => (
  <g>
    <defs>
      <LinGrad id="xmSky" stops={[[0, '#3A2A86'], [0.45, '#A0447E'], [0.8, '#FF9A5A'], [1, '#FFD490']]} />
    </defs>
    <Layer cam={cam} p={0.15}>
      <rect x={-500} y={-400} width={2920} height={1500} fill="url(#xmSky)" />
      <circle cx={1300} cy={520} r={90} fill="#FFE2A0" />
    </Layer>
    <Layer cam={cam} p={0.4}>
      <path d="M -500 720 Q 300 560 900 690 T 2400 640 L 2400 1300 L -500 1300 Z" fill="#7A3E86" />
    </Layer>
    <Layer cam={cam}>
      <rect x={-500} y={868} width={2920} height={700} fill="#B8688A" />
      <path d="M 880 868 L 1040 868 L 1300 1500 L 620 1500 Z" fill="#D88A9A" />
      <rect x={360} y={480} width={1200} height={390} fill="#C0628E" />
      <path d="M 330 490 L 960 360 L 1590 490 Z" fill="#7A3470" />
      {Array.from({ length: 20 }).map((_, i) => (
        <rect key={i} x={410 + (i % 10) * 112 + (i % 10 >= 5 ? 40 : 0)} y={540 + Math.floor(i / 10) * 130} width={60} height={80} rx={6} fill={(i * 7) % 5 ? '#FFD27A' : '#8A5A9A'} />
      ))}
      <rect x={DOOR.x - 82} y={DOOR.y - 46} width={164} height={82} rx={8} fill="#5A2456" />
      <rect x={DOOR.x - 64} y={DOOR.y - 36} width={128} height={72} rx={6} fill="#FFD58A" />
      {[260, 1660].map((x) => (
        <g key={x}>
          <rect x={x - 10} y={760} width={20} height={120} fill="#5A2456" />
          <circle cx={x} cy={720} r={80} fill="#4E7A6A" />
        </g>
      ))}
      {Array.from({ length: 5 }).map((_, i) => (
        <rect key={i} x={((i * 260 + t * 2) % 1600) + 160} y={890} width={10} height={26} rx={5} fill="#3A1650" />
      ))}
    </Layer>
    {cam.z < 3 ? (
      <Layer cam={cam} p={1.5}>
        <path d="M -500 1120 Q -200 960 120 1060 Q 300 980 420 1100 L 420 1500 L -500 1500 Z" fill="#3A1650" />
        <path d="M 1500 1100 Q 1700 960 1950 1050 Q 2200 990 2420 1080 L 2420 1500 L 1500 1500 Z" fill="#3A1650" />
      </Layer>
    ) : null}
  </g>
);

// ------------------------------------------------------------------ hành lang (dùng cả ở cuối cú bay)
const YOU = HANH_LANG.marks.lockers;
/** Bạn thân đứng gần máy, ở lớp p 1,3 (toạ độ của lớp đó). */
const FRIEND = { x: 1040, y: 1060, k: 2.9 };

const Hall: React.FC<{ cam: Cam; t: number; focus?: number }> = ({ cam, t, focus = 1 }) => (
  <g>
    <g style={depthCss(0.75, focus, cam.z)}>
      <HanhLangBack cam={cam} t={t} dofK={0} />
    </g>
    <Depth cam={cam} p={1} focus={focus}>
      <Nv who="you" x={YOU.x} floor={YOU.y} pxPerCm={YOU.k} zoom={cam.z} light={LIGHT.day} face="neutral" yaw={0.5} facing={1} t={t} />
    </Depth>
    <Depth cam={cam} p={1.3} focus={focus}>
      <Nv who="friend" x={FRIEND.x} floor={FRIEND.y} pxPerCm={FRIEND.k} zoom={cam.z} light={LIGHT.day} face="smile" yaw={0.5} facing={-1} t={t} />
    </Depth>
    <HanhLangFront cam={cam} t={t} noFg />
    <EdgeFg cam={cam} kind="tu" side="left" c="#2A6A6E" p={1.6} />
    <EdgeFg cam={cam} kind="la" side="right" v="bottom" c="#2E6A4E" p={1.7} y={40} size={0.9} seed={4} />
  </g>
);

const PLATES: Plate[] = [
  { draw: (cam, t) => <Layer cam={cam}><City t={t} /></Layer>, hole: CAMPUS_HOLE },
  { draw: (cam, t) => <Layer cam={cam}><Campus t={t} /></Layer>, hole: { x: 960, y: 700, w: 480 }, fade: [0.2, 0.22] },
  { draw: (cam, t) => <Front cam={cam} t={t} />, hole: DOOR, fade: [0.5, 0.8] },
  { draw: (cam, t) => <Hall cam={cam} t={t} />, fade: [0.15, 0.4] },
];
const FLY_AT = 6;
const FLY_LEN = 130;
const L1 = Math.log(1920 / CAMPUS_HOLE.w); // đầu cấp 1 (mái trường)

const FlightPart: React.FC<{ f: number }> = ({ f }) => {
  const L = flightL(f, PLATES, FLY_AT, FLY_LEN);
  return (
    <g>
      <Flight plates={PLATES} L={L} t={f} />
      <FlightFx L={L} t={f} span={[0.2, L1 + 0.5]} cover={[[L1 + 0.62, L1 + 1.22]]} birdsAt={flightTotal(PLATES) - 1.6} />
      {label(`bay nhiều cấp · L ${L.toFixed(2)} / ${flightTotal(PLATES).toFixed(2)}`)}
    </g>
  );
};

// ------------------------------------------------------------------ hành lang: giữ–chạy–giữ, kéo nét, lia nhanh
const P1: Cam = { x: 760, y: 640, z: 1.9 };
const P2: Cam = { x: 1260, y: 640, z: 1.9 };
const HALL_KEYS: CamKey[] = [[136, WIDE], [146, P1, 58, 'cam'], [226, P2, 14, 'snap']];
const hallCam = (f: number) => camTrack(f, HALL_KEYS, HANH_LANG.bounds);
const hallFocus = (f: number) => focusTrack(f, [[208, 1], [222, 1.3]]);

const HallPart: React.FC<{ f: number }> = ({ f }) => (
  <g>
    <Smear v={camVel(f, HALL_KEYS, HANH_LANG.bounds)}>
      <Hall cam={hallCam(f)} t={f} focus={hallFocus(f)} />
    </Smear>
    {label(`giữ–chạy–giữ · z ${hallCam(f).z.toFixed(2)} · nét ${hallFocus(f).toFixed(2)}`)}
  </g>
);

// ------------------------------------------------------------------ whip-pan, chui qua TV, dip kem, cú đẩy lấy đà
const TV: Hole = { x: 1660, y: 645, w: 376, r: 6 };
const Living: React.FC<{ cam: Cam; t: number }> = ({ cam, t }) => <PhongKhach cam={cam} t={t} />;
const Schema: React.FC<{ t: number }> = ({ t }) => (
  <SoDo t={t}>
    <Nv who="you" x={SO_DO.marks.host.x} floor={SO_DO.marks.host.y} pxPerCm={SO_DO.marks.host.k} light={LIGHT.schematic} face="smile" yaw={0.3} facing={1} t={t} />
  </SoDo>
);

const BEP_KEYS: CamKey[] = [[306, WIDE], [316, clampCam(frameOn(BEP.marks.stove, 160, 'full', { side: 1 }), BEP.bounds), 42, 'antic']];
const Kitchen: React.FC<{ f: number }> = ({ f }) => {
  const cam = camTrack(f, BEP_KEYS, BEP.bounds);
  const m = BEP.marks;
  return (
    <Smear v={camVel(f, BEP_KEYS, BEP.bounds)}>
      <Bep cam={cam} t={f} night={0} steam front={<Nv who="mom" x={m.stove.x} floor={m.stove.y} pxPerCm={m.stove.k} zoom={cam.z} light={LIGHT.day} face="smile" yaw={0.5} facing={-1} t={f} />}>
        <Nv who="you" x={m.youSeat.x} floor={m.youSeat.y} pxPerCm={m.youSeat.k} zoom={cam.z} seat={45} body="sitTable" face="neutral" yaw={0.5} facing={1} light={LIGHT.day} t={f} />
      </Bep>
    </Smear>
  );
};

const LatePart: React.FC<{ f: number }> = ({ f }) => {
  if (f < 262) {
    return (
      <g>
        <WhipPan t={f} at={240} len={12} dir="right" a={<Hall cam={hallCam(f)} t={f} focus={hallFocus(f)} />} b={<Living cam={WIDE} t={f} />} />
        {label('whip-pan')}
      </g>
    );
  }
  if (f < 306) {
    return (
      <g>
        <PushThrough t={f} at={262} len={36} cam0={WIDE} hole={TV} flash={0.85} a={(cam) => <Living cam={cam} t={f} />} b={() => <Schema t={f} />} />
        <Dip f={f} at={306} />
        {label('chui qua màn hình')}
      </g>
    );
  }
  return (
    <g>
      <Kitchen f={f} />
      <Dip f={f} at={306} />
      {label(`dip kem · cú đẩy lấy đà · z ${camTrack(f, BEP_KEYS, BEP.bounds).z.toFixed(2)}`)}
    </g>
  );
};

const XemMay25D: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <KitDefs />
        <SetDefs />
        {f < 136 ? <FlightPart f={f} /> : f < 240 ? <HallPart f={f} /> : <LatePart f={f} />}
      </svg>
    </AbsoluteFill>
  );
};
export default XemMay25D;
