import React from 'react';
import { useCurrentFrame } from 'remotion';
import { ShotFrame } from './engine/episode';
import { faceTrack, poseTrack, talkAt, walkCmPerFrame, Nv, EXPR, EXPR_VI, POSE, POSE_VI, LIGHT, HeightTag2, tickAt, tagSpot, walkBody, type ExprName, type PoseName, type NvLight, type SymKind, type Body } from './engine/goha-nv';
import { NV, NV_MAIN, NV_EXTRA, type NvName } from './engine/goha-cast';
import { Bep, BEP } from './engine/sets2d/bep';
import { frameOn, type Cam } from './engine/sets2d/cam';

// Test boards for the 2D cast (goha-nv.tsx): lineup to scale, expressions, silhouettes, turns, poses, the height tag,
// and the scene lights. One frame each:
//   npx remotion still src/index.ts XemNvDan out/lie-shrink/2d/nhan-vat/dan.png --frame=0

const FONT = 'Be Vietnam Pro, sans-serif';
const MONO = 'IBM Plex Mono, monospace';

const Paper: React.FC<{ title: string; sub?: string; dark?: boolean; children: React.ReactNode }> = ({ title, sub, dark, children }) => (
  <ShotFrame>
    <defs>
      <linearGradient id="xnBg" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={dark ? '#26284A' : '#FBF1DD'} />
        <stop offset="1" stopColor={dark ? '#3A2F5A' : '#F2DFC2'} />
      </linearGradient>
    </defs>
    <rect width={1920} height={1080} fill="url(#xnBg)" />
    {children}
    <text x={48} y={62} fontFamily={FONT} fontWeight={800} fontSize={38} fill={dark ? '#F4E9D6' : '#2A1A2A'}>{title}</text>
    {sub ? <text x={50} y={98} fontFamily={MONO} fontSize={22} fill={dark ? '#C9BEDD' : '#6A5060'}>{sub}</text> : null}
  </ShotFrame>
);

const Cap: React.FC<{ x: number; y: number; text: string; size?: number; dark?: boolean }> = ({ x, y, text, size = 24, dark }) => (
  <text x={x} y={y} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={size} fill={dark ? '#F4E9D6' : '#3A2434'}>{text}</text>
);

// ---------------------------------------------------------------- lineup to scale
const Lineup: React.FC<{ names: NvName[]; pxPerCm: number; floor: number; title: string; sub: string; gap: number; x0: number; tags?: boolean }> = ({ names, pxPerCm, floor, title, sub, gap, x0, tags = true }) => (
  <Paper title={title} sub={sub}>
    {[0, 50, 100, 150, 200].map((c) => (floor - c * pxPerCm > 110 ? (
      <g key={c}>
        <line x1={40} x2={1880} y1={floor - c * pxPerCm} y2={floor - c * pxPerCm} stroke="#C9A98A" strokeWidth={c === 0 ? 3 : 1.5} strokeDasharray={c === 0 ? undefined : '8 10'} opacity={0.7} />
        <text x={44} y={floor - c * pxPerCm - 8} fontFamily={MONO} fontSize={20} fill="#8A6A5A">{c} cm</text>
      </g>
    ) : null))}
    {names.map((n, i) => {
      const x = x0 + i * gap;
      const L = NV[n];
      const spot = tagSpot({ who: n, x, floor, pxPerCm });
      return (
        <g key={n}>
          <Nv who={n} x={x} floor={floor} pxPerCm={pxPerCm} face={i % 2 ? 'smile' : 'neutral'} body={i === 0 ? 'relaxed' : 'stand'} t={30} alive={0} />
          {tags ? <HeightTag2 {...spot} cm={L.cm} scale={pxPerCm > 3.5 ? 0.7 : 0.55} /> : null}
          <Cap x={x} y={floor + 44} text={L.label} size={pxPerCm > 3.5 ? 26 : 17} />
        </g>
      );
    })}
  </Paper>
);

export const XemNvDan: React.FC = () => <Lineup names={NV_MAIN} pxPerCm={4.2} floor={980} gap={430} x0={330} title="Dàn nhân vật chính, đúng tỉ lệ cm" sub="px = cm × 4,2 · đầu ~60 cm cho mọi người, thân mang phần chênh" />;
export const XemNvVaiPhu: React.FC = () => <Lineup names={NV_EXTRA} pxPerCm={3.0} floor={940} gap={180} x0={150} title="Vai phụ, đúng tỉ lệ cm" sub="px = cm × 3 · mỗi vai một hình bóng tóc hoặc phụ kiện riêng" />;

// ---------------------------------------------------------------- expressions
const ORDER: ExprName[] = ['neutral', 'smile', 'happy', 'laugh', 'smirk', 'fakeSmile', 'shock', 'gasp', 'worried', 'sad', 'cry', 'guilty', 'press', 'angry', 'tired', 'tender', 'doubt', 'proud', 'embarrassed', 'determined', 'brave', 'blank'];
const SYM: Partial<Record<ExprName, SymKind[]>> = { laugh: ['sparkle'], shock: ['bang'], doubt: ['question'], proud: ['sparkle'], tender: ['heart'], tired: ['gloom'], embarrassed: ['sweat'] };

const Faces: React.FC<{ who: NvName; title: string; light?: NvLight; dark?: boolean }> = ({ who, title, light = LIGHT.day, dark }) => {
  const L = NV[who];
  const cols = 6;
  const cw = 300;
  const ch = 238;
  const ox = 60;
  const oy = 130;
  const px = 2.25;
  return (
    <Paper title={title} sub="22 biểu cảm · ký hiệu rời ở vài ô (tim, !, ?, lấp lánh, mây buồn, mồ hôi)" dark={dark}>
      {ORDER.map((e, i) => {
        const cx = ox + (i % cols) * cw + cw / 2;
        const cy = oy + Math.floor(i / cols) * ch + 100;
        const floor = cy + 4 + (L.cm - L.build.head[1] / 2) * px;
        return (
          <g key={e}>
            <rect x={cx - cw / 2 + 8} y={cy - 108} width={cw - 16} height={ch - 14} rx={18} fill={dark ? '#1E2040' : '#FFF8EC'} opacity={0.7} />
            <svg x={cx - cw / 2 + 8} y={cy - 108} width={cw - 16} height={ch - 52} viewBox={`${cx - cw / 2 + 8} ${cy - 108} ${cw - 16} ${ch - 52}`} overflow="hidden">
              <Nv who={who} x={cx} floor={floor} pxPerCm={px} face={EXPR[e]} body={{ headTilt: e === 'sad' || e === 'guilty' ? -5 : e === 'proud' ? 3 : e === 'doubt' ? 6 : 0, nod: e === 'guilty' || e === 'sad' ? 0.3 : e === 'proud' ? -0.4 : 0 }} t={20} alive={0} sym={SYM[e]} symAt={0} light={light} shadow={0} />
            </svg>
            <Cap x={cx} y={cy + ch - 128} text={`${EXPR_VI[e]} · ${e}`} size={21} dark={dark} />
          </g>
        );
      })}
    </Paper>
  );
};
export const XemNvBieuCamYou: React.FC = () => <Faces who="you" title={'Biểu cảm của "you"'} />;
export const XemNvBieuCamMe: React.FC = () => <Faces who="mom" title="Biểu cảm của mẹ" />;
export const XemNvBieuCamMeDem: React.FC = () => <Faces who="mom" title="Biểu cảm của mẹ, đèn bếp đêm (LIGHT.night)" light={LIGHT.night} dark />;

// ---------------------------------------------------------------- silhouettes
export const XemNvBong: React.FC = () => {
  const all: NvName[] = [...NV_MAIN, ...NV_EXTRA];
  return (
    <Paper title="Hình bóng đen: che hết chi tiết vẫn nhận ra ai" sub="hàng trên: 4 vai chính · hàng dưới: vai phụ">
      {NV_MAIN.map((n, i) => (
        <g key={n}>
          <Nv who={n} x={300 + i * 440} floor={600} pxPerCm={2.7} sil="#24182A" body={i === 0 ? 'relaxed' : i === 1 ? 'clasp' : 'stand'} yaw={i === 1 ? 0.5 : 0} t={0} alive={0} />
          <Cap x={300 + i * 440} y={636} text={NV[n].label} />
        </g>
      ))}
      {all.slice(4).map((n, i) => (
        <g key={n}>
          <Nv who={n} x={130 + i * 185} floor={1010} pxPerCm={1.95} sil="#24182A" t={0} alive={0} yaw={i % 3 === 1 ? 0.5 : 0} />
          <Cap x={130 + i * 185} y={1040} text={NV[n].label} size={19} />
        </g>
      ))}
    </Paper>
  );
};

// ---------------------------------------------------------------- turns
export const XemNvHuong: React.FC = () => {
  const dirs: [number, string][] = [[0, 'chính diện'], [0.5, 'ba phần tư'], [1, 'nghiêng']];
  return (
    <Paper title="Ba hướng quay: yaw 0 · 0,5 · 1 (facing -1 lật sang trái)" sub="mặt trượt về phía quay, mắt xa hẹp rồi khuất, búi tóc và mũ ra sau">
      {NV_MAIN.map((n, r) =>
        dirs.map(([yaw, label], c) => {
          const x = 140 + ((r % 2) * 3 + c) * 300 + (r % 2) * 60;
          const floor = r < 2 ? 530 : 1010;
          return (
            <g key={n + c}>
              <Nv who={n} x={x} floor={floor} pxPerCm={2.25} yaw={yaw} face={c === 1 ? 'smile' : 'neutral'} t={10} alive={0} />
              <Cap x={x} y={floor + 30} text={`${NV[n].label} · ${label}`} size={20} />
            </g>
          );
        }),
      )}
    </Paper>
  );
};

// ---------------------------------------------------------------- poses
const POSES_YOU: (PoseName | 'walk')[] = ['stand', 'walk', 'point', 'facepalm', 'armsCrossed', 'handsHips', 'shrug', 'wave', 'thinking', 'cheer', 'sit'];
const POSES_MOM: (PoseName | 'walk')[] = ['relaxed', 'walk', 'clasp', 'hold', 'coverMouth', 'handChest', 'slump', 'hug', 'headScratch', 'reachOut', 'sitSlump'];
const FACE_FOR: Partial<Record<PoseName | 'walk', ExprName>> = { point: 'smirk', facepalm: 'cry', armsCrossed: 'doubt', handsHips: 'determined', shrug: 'fakeSmile', wave: 'happy', thinking: 'doubt', cheer: 'laugh', clasp: 'tender', hold: 'brave', coverMouth: 'gasp', handChest: 'sad', slump: 'tired', hug: 'happy', headScratch: 'embarrassed', reachOut: 'worried' };

export const XemNvTuThe: React.FC = () => {
  const row = (who: NvName, list: (PoseName | 'walk')[], floor: number) =>
    list.map((p, i) => {
      const x = 100 + i * 172;
      const body: PoseName | Partial<Body> = p === 'walk' ? walkBody(1.2) : p;
      return (
        <g key={who + p}>
          <Nv who={who} x={x} floor={floor} pxPerCm={2.3} body={p === 'sit' || p === 'sitSlump' ? { ...POSE[p], sit: 1, yaw: 1 } : body} face={FACE_FOR[p] ?? 'neutral'} t={10} alive={0} />
          <Cap x={x} y={floor + 30} text={p === 'walk' ? 'đi' : POSE_VI[p]} size={20} />
        </g>
      );
    });
  return (
    <Paper title="Tư thế (POSE + walkBody), kèm biểu cảm hợp" sub={'hàng trên "you" · hàng dưới mẹ'}>
      {row('you', POSES_YOU, 540)}
      {row('mom', POSES_MOM, 1020)}
    </Paper>
  );
};

// ---------------------------------------------------------------- the height tag tick
export const XemNvTag: React.FC = () => {
  const lie = 10;
  const frames = [0, 10, 12, 14, 18, 30];
  return (
    <Paper title={'Thẻ chiều cao lúc "Tick.": chuyển san hô, số lăn, người lắng 1 cm'} sub="tickAt(f, 156, [10]) ở khung 0 · 10 · 12 · 14 · 18 · 30">
      {frames.map((f, i) => {
        const s = tickAt(f, 156, [lie]);
        const x = 190 + i * 310;
        const floor = 960;
        const px = 3.6;
        const sp = tagSpot({ who: 'you', x, floor, pxPerCm: px, cm: s.shown });
        return (
          <g key={f}>
            <line x1={x - 140} x2={x + 140} y1={floor - 156 * px} y2={floor - 156 * px} stroke="#C9A98A" strokeDasharray="6 8" strokeWidth={1.5} />
            <Nv who="you" x={x} floor={floor} pxPerCm={px} cm={s.shown} body={{ squash: s.squash }} face={f >= lie ? (f < 16 ? 'shock' : 'worried') : 'smile'} t={f} alive={0} />
            <HeightTag2 {...sp} cm={s.cm} prev={s.prev} hot={s.hot} roll={s.roll} scale={0.62} />
            <Cap x={x} y={floor + 40} text={`khung ${f}`} />
          </g>
        );
      })}
    </Paper>
  );
};

// ---------------------------------------------------------------- lights
const LIGHTS: [keyof typeof LIGHT, string, string, string][] = [
  ['day', 'ngày (trường)', '#F6E2B8', '#EBC98E'],
  ['warm', 'ấm (nhà ăn)', '#F7C98A', '#E59A5C'],
  ['cold', 'lạnh (goes quiet)', '#9FB4D6', '#6E86B8'],
  ['night', 'bếp đêm', '#1F2A55', '#3C3466'],
  ['dusk', 'hoàng hôn', '#E58A7A', '#7A4C9A'],
  ['schematic', 'sơ đồ', '#1C3B7A', '#2A5AA8'],
];
export const XemNvAnhSang: React.FC = () => (
  <Paper title="Ánh sáng cảnh trên nhân vật (prop light)" sub="mắt không chịu bóng · viền sáng tách khỏi nền · LIGHT.night có quầng sau người">
    {LIGHTS.map(([k, label, c1, c2], i) => {
      const x0 = 40 + i * 310;
      return (
        <g key={k}>
          <linearGradient id={`xl${k}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={c1} />
            <stop offset="1" stopColor={c2} />
          </linearGradient>
          <rect x={x0} y={130} width={290} height={880} rx={20} fill={`url(#xl${k})`} />
          <Nv who="you" x={x0 + 85} floor={940} pxPerCm={1.75} face="smile" light={LIGHT[k]} yaw={0.3} t={0} alive={0} />
          <Nv who="mom" x={x0 + 208} floor={940} pxPerCm={1.75} face="tender" light={LIGHT[k]} yaw={0.5} facing={-1} t={0} alive={0} />
          <Cap x={x0 + 145} y={990} text={label} size={22} dark={k === 'night' || k === 'schematic' || k === 'dusk' || k === 'cold'} />
        </g>
      );
    })}
  </Paper>
);

// ---------------------------------------------------------------- in a real set (P2's night kitchen)
const KitchenDemo: React.FC<{ cam?: Cam; zoom?: number }> = ({ cam, zoom = 1 }) => {
  const ys = BEP.marks.youSeat;
  const ms = BEP.marks.momStand;
  const you = { who: 'you' as const, x: ys.x, floor: ys.y, pxPerCm: ys.k, seat: 46, body: { sit: 1, yaw: 0.45, armL: { a: 28, b: -70 }, armR: { a: 28, b: -70 }, nod: 0.1 } };
  const mom = { who: 'mom' as const, x: ms.x, floor: ms.y, pxPerCm: ms.k, cm: 152, yaw: 0.5, facing: -1 as const, body: 'clasp' as const };
  const ty = tagSpot(you);
  const tm = tagSpot(mom);
  return (
    <ShotFrame>
      <Bep cam={cam} t={0} night={1} lamp={1}>
        <Nv {...you} face="guilty" light={LIGHT.night} t={0} alive={0} zoom={zoom} />
        <Nv {...mom} face="brave" light={LIGHT.night} t={0} alive={0} zoom={zoom} />
        <HeightTag2 {...ty} cm={149} scale={0.5 / zoom} />
        <HeightTag2 {...tm} cm={152} scale={0.5 / zoom} />
      </Bep>
    </ShotFrame>
  );
};
export const XemNvCanh: React.FC = () => <KitchenDemo />;
export const XemNvCanhCan: React.FC = () => {
  const c = frameOn(BEP.marks.momStand, 152, 'close', { side: 1 });
  return <KitchenDemo cam={c} zoom={c.z} />;
};

// ---------------------------------------------------------------- motion over frames (faceTrack, poseTrack, walk, talk)
export const XemNvDong: React.FC = () => {
  const t = useCurrentFrame();
  const face = faceTrack(t, [[0, 'smile'], [20, 'shock', 2], [34, 'worried', 4], [50, { gy: 0.5 }, 6]]);
  const body = poseTrack(t, [[0, 'stand'], [20, { squash: 0.05, shrug: 0.6 }, 4], [30, 'facepalm', 8]]);
  const px = 3.4;
  const wx = 300 + t * walkCmPerFrame('mom') * px;
  return (
    <Paper title={`Chuyển động theo khung: t = ${t}`} sub="faceTrack · poseTrack · walkBody · talkAt">
      <Nv who="you" x={1300} floor={960} pxPerCm={px} face={face} body={body} t={t} />
      <Nv who="mom" x={wx} floor={960} pxPerCm={px} body={walkBody(t * 0.3)} face="tender" talk={talkAt(t, [[0, 60]])} t={t} />
    </Paper>
  );
};

// ---------------------------------------------------------------- mid turns (no ghost layers at any yaw)
export const XemNvQuay: React.FC = () => {
  const yaws = [0, 0.3, 0.4, 0.5, 0.7];
  const who: NvName[] = ['copier', 'coach', 'friend', 'mom'];
  return (
    <Paper title="Góc quay giữa: yaw 0 · 0,3 · 0,4 · 0,5 · 0,7" sub="copier, HLV, bạn thân, mẹ · hàng chẵn quay phải, hàng lẻ quay trái">
      {who.map((n, r) =>
        yaws.map((yw, c) => {
          const x = 110 + c * 190 + (r % 2) * 960;
          const floor = r < 2 ? 520 : 1000;
          return <Nv key={n + c} who={n} x={x} floor={floor} pxPerCm={2.25} yaw={yw} facing={r % 2 ? -1 : 1} face="smile" t={0} alive={0} />;
        }),
      )}
    </Paper>
  );
};

export const XEM_NHAN_VAT: { id: string; Component: React.FC }[] = [
  { id: 'XemNvDan', Component: XemNvDan },
  { id: 'XemNvVaiPhu', Component: XemNvVaiPhu },
  { id: 'XemNvBieuCamYou', Component: XemNvBieuCamYou },
  { id: 'XemNvBieuCamMe', Component: XemNvBieuCamMe },
  { id: 'XemNvBieuCamMeDem', Component: XemNvBieuCamMeDem },
  { id: 'XemNvBong', Component: XemNvBong },
  { id: 'XemNvHuong', Component: XemNvHuong },
  { id: 'XemNvTuThe', Component: XemNvTuThe },
  { id: 'XemNvTag', Component: XemNvTag },
  { id: 'XemNvAnhSang', Component: XemNvAnhSang },
  { id: 'XemNvCanh', Component: XemNvCanh },
  { id: 'XemNvDong', Component: XemNvDong },
  { id: 'XemNvQuay', Component: XemNvQuay },
  { id: 'XemNvCanhCan', Component: XemNvCanhCan },
];
