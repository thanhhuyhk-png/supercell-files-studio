import React from 'react';
import { AbsoluteFill, Composition, Folder, Img, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { BangDiem } from './bang-diem';
import { BangLat } from './bang-lat';
import { BangTen } from './bang-ten';
import { ChiaDoi, ratioAt } from './chia-doi';
import { ChipNghi } from './chip-nghi';
import { ChipSoLieu } from './chip-so-lieu';
import { DauDong, stampShake } from './dau-dong';
import { DongHoKim } from './dong-ho-kim';
import { DEMO_VI } from './du-lieu/vi';
import type { DemoChu } from './du-lieu/kieu';
import { rnd } from './motion';
import { TEX_KINDS, TEX_LOOP, TEX_SHAPES, Texture, type TexKind, type TexShape } from './texture';
import { TheChuong } from './the-chuong';
import { PAIRS, rgba, UI, type Pair } from './theme';

// Preview compositions of the kit: each component alone on a dark backdrop, the same scenes chained into one moving reel,
// and the Blender screen textures. Text comes from du-lieu/<language>.ts, never from the components.
//   npx remotion still src/index.ts GohaUi-BangDiem out.png --frame=70

const T: DemoChu = DEMO_VI;
const A = PAIRS.ham;
const B = PAIRS.tim;
const D = PAIRS.ngoc;

/** a dim room-like backdrop: gradient, two soft lights of the pair, slow dust (all seeded) */
const Canh: React.FC<{ a?: Pair; b?: Pair; children?: React.ReactNode }> = ({ a = A, b = B, children }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `linear-gradient(160deg, #120C1E 0%, #0A0714 60%, #07050E 100%)` }}>
      <div style={{ position: 'absolute', left: -200, top: 120, width: 1100, height: 900, background: `radial-gradient(closest-side, ${rgba(a.main, 0.16)}, transparent)` }} />
      <div style={{ position: 'absolute', right: -240, top: 260, width: 1100, height: 900, background: `radial-gradient(closest-side, ${rgba(b.main, 0.17)}, transparent)` }} />
      {Array.from({ length: 36 }, (_, i) => (
        <span key={i} style={{ position: 'absolute', left: rnd(1, i) * 1920, top: (rnd(2, i) * 1080 - f * (0.2 + rnd(3, i) * 0.3) + 1080) % 1080, width: 3 + rnd(4, i) * 4, height: 3 + rnd(4, i) * 4, borderRadius: 6, background: UI.ink, opacity: 0.08 + rnd(5, i) * 0.12 }} />
      ))}
      {children}
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.5) 100%)' }} />
    </AbsoluteFill>
  );
};

/** a finished frame of one of the Blender worlds (copied into public/goha-ui-nen/), so UI is judged on a real scene */
const Nen: React.FC<{ anh: 'phong-ngu' | 'tram-nao' | 'phong-ngu-cuoi2' | 'tram-nao-cuoi2' }> = ({ anh }) => <Img src={staticFile(`goha-ui-nen/${anh}.png`)} style={{ position: 'absolute', inset: 0, width: 1920, height: 1080 }} />;

export const DemoBangDiem: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Nen anh="phong-ngu" />
      <BangDiem f={f} at={0} a={{ label: T.phe.a, pair: A, steps: [{ at: 22, to: 1 }] }} b={{ label: T.phe.b, pair: B, steps: [{ at: 52, to: 4 }] }} big={[{ at: 44, until: 122 }]} />
    </AbsoluteFill>
  );
};

export const DemoThe: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <TheChuong f={f} at={0} until={78} so={T.the.so} ten={T.the.ten} phu={T.the.phu} pair={A} />
  );
};

export const DemoChip: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Canh a={D} b={A}>
      <ChipSoLieu f={f} at={6} until={78} value={52000} label={T.chip.nhan} pair={D} x={760} y={540} />
      <ChipSoLieu f={f + 0} at={26} until={78} value={6.5} decimals={1} suffix=" GIỜ" from={0} label={T.chip.nhan2} pair={A} x={1380} y={760} size={96} />
    </Canh>
  );
};

export const DemoNghi: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Nen anh="phong-ngu" />
      <ChipNghi
        f={f}
        at={0}
        dau={{ x: 885, y: 490 }}
        nhan={T.nghi.nhan}
        start={82}
        pair={B}
        thanh={{ x: 1750, y: 190, h: 640 }}
        chips={[
          { text: T.nghi.chip[0], at: 24, delta: -28 },
          { text: T.nghi.chip[1], at: 52, delta: -21 },
          { text: T.nghi.chip[2], at: 80, delta: -19, tone: 'red' },
          { text: '…', at: 112, delta: 2, dx: 330, dy: -140 },
        ]}
      />
    </AbsoluteFill>
  );
};

export const DemoTen: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Nen anh="phong-ngu" />
      <BangTen f={f} at={4} ten={T.ten.ten} thoiQuen={T.ten.thoiQuen} pair={A} x={1040} y={470} />
    </AbsoluteFill>
  );
};

export const DemoDau: React.FC = () => {
  const f = useCurrentFrame();
  const s = stampShake(f, 8);
  return (
    <Canh a={A} b={A}>
      <AbsoluteFill style={{ transform: `translate(${s.x}px, ${s.y}px)` }}>
        <DauDong f={f} at={8} text={T.dau.dong} x={760} y={440} />
        <DauDong f={f} at={30} text={T.dau.dong2} x={1180} y={760} tilt={-5} size={110} seed={8} />
      </AbsoluteFill>
    </Canh>
  );
};

export const DemoKim: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Canh a={PAIRS.san} b={B}>
      <DongHoKim f={f} at={4} tieuDe={T.kim.tieuDe} doan={T.kim.doan} value={0.86} nhan={T.kim.nhan} pair={B} w={860} y={600} />
    </Canh>
  );
};

const FLAP_ROWS = (t: string[], t2: string[]) => [
  { text: t[0], then: t[0] === t2[0] ? undefined : [{ at: 96, text: t2[0] }], color: PAIRS.ngoc.soft },
  { text: t[1], then: [{ at: 96, text: t2[1] }], color: A.main },
  { text: t[2], color: B.soft },
];

export const DemoLat: React.FC = () => {
  const f = useCurrentFrame();
  const cols = Math.max(...T.lat.hang.map((r) => r.length), ...T.lat.hangSau.map((r) => r.length)) + 1; // +1: a spare column keeps the last letter off the rim
  return (
    <Canh a={D} b={A}>
      <BangLat f={f} at={4} tieuDe={T.lat.tieuDe} rows={FLAP_ROWS(T.lat.hang, T.lat.hangSau)} cols={cols} pair={D} cellW={56} />
    </Canh>
  );
};

export const DemoChiaDoi: React.FC = () => {
  const f = useCurrentFrame();
  return <ChiaDoi f={f} at={4} a={A} b={B} ratio={ratioAt(f, [[0, 0.5], [46, 0.5], [64, 0.38]])} trai={<Nen anh="phong-ngu-cuoi2" />} phai={<Nen anh="tram-nao-cuoi2" />} />;
};

/** all the scenes chained: what the kit looks like moving */
const REEL: { len: number; C: React.FC }[] = [
  { len: 130, C: DemoBangDiem },
  { len: 78, C: DemoThe },
  { len: 80, C: DemoChip },
  { len: 130, C: DemoNghi },
  { len: 70, C: DemoTen },
  { len: 55, C: DemoDau },
  { len: 90, C: DemoKim },
  { len: 150, C: DemoLat },
  { len: 76, C: DemoChiaDoi },
];
export const REEL_FRAMES = REEL.reduce((n, r) => n + r.len, 0);

export const DemoDong: React.FC = () => {
  let at = 0;
  return (
    <AbsoluteFill style={{ background: UI.night }}>
      {REEL.map(({ len, C }, i) => {
        const from = at;
        at += len;
        return (
          <Sequence key={i} from={from} durationInFrames={len}>
            <C />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

const TexScene: React.FC<{ kind: TexKind; pair: Pair; shape: TexShape }> = ({ kind, pair, shape }) => {
  const f = useCurrentFrame();
  return <Texture kind={kind} f={f} pair={pair} nhan={T.tex.nhan} danh={T.tex.danh} w={TEX_SHAPES[shape].w} h={TEX_SHAPES[shape].h} />;
};

const COMMON = { width: 1920, height: 1080, fps: 30 };
/** one stable component per texture (kind x pair), so Remotion never sees a new component type per render */
const TEX_PAIRS: Pair[] = [A, B];
const SHAPES = Object.keys(TEX_SHAPES) as TexShape[];
const TEX_COMPS: Record<string, React.FC> = Object.fromEntries(TEX_KINDS.flatMap((k) => TEX_PAIRS.flatMap((p) => SHAPES.map((s) => [`${k}-${p.id}${TEX_SHAPES[s].suffix}`, () => <TexScene kind={k} pair={p} shape={s} />]))));

const DEMOS: { id: string; C: React.FC; frames: number }[] = [
  { id: 'BangDiem', C: DemoBangDiem, frames: 130 },
  { id: 'The', C: DemoThe, frames: 78 },
  { id: 'Chip', C: DemoChip, frames: 80 },
  { id: 'Nghi', C: DemoNghi, frames: 130 },
  { id: 'Ten', C: DemoTen, frames: 70 },
  { id: 'Dau', C: DemoDau, frames: 55 },
  { id: 'Kim', C: DemoKim, frames: 90 },
  { id: 'Lat', C: DemoLat, frames: 150 },
  { id: 'ChiaDoi', C: DemoChiaDoi, frames: 76 },
];

/** the one block Root.tsx mounts: every preview composition of the kit */
export const GohaUiFolder: React.FC = () => (
  <Folder name="GohaUi">
    {DEMOS.map((d) => (
      <Composition key={d.id} id={`GohaUi-${d.id}`} component={d.C} durationInFrames={d.frames} {...COMMON} />
    ))}
    <Composition id="GohaUi-Dong" component={DemoDong} durationInFrames={REEL_FRAMES} {...COMMON} />
    <Folder name="GohaUiTex">
      {TEX_KINDS.flatMap((k) =>
        TEX_PAIRS.flatMap((p) =>
          SHAPES.map((s) => {
            const id = `${k}-${p.id}${TEX_SHAPES[s].suffix}`;
            return <Composition key={id} id={`GohaUiTex-${id}`} component={TEX_COMPS[id]} durationInFrames={TEX_LOOP[k]} width={TEX_SHAPES[s].w} height={TEX_SHAPES[s].h} fps={30} />;
          }),
        ),
      )}
    </Folder>
  </Folder>
);
