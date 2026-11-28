import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Grade } from './engine/episode';
import { Stage, frame, Person, pose3At, basePose, walk, blinkAt, headTop, HeightTag, heightAt, Room, PendantLamp, Table, Chair, Kitchen, Fridge, Plant, Mug, Bowl, Phone, Lockers, Frame, Dust, RulesCard, Chip, TitleCard, CAST3D, CoveredPlate, Pot, Stool, Shelf, Sofa, Model } from './engine3d';
import type { Pose3, Limb3, V3 } from './engine3d';

// Style tests for the 3D kit (not an episode): the cast sheet and three moods. Render a still of each, or a
// few seconds, before building an episode on the kit.

/** The episode's finishing (grain, vignette) over a test shot, so the stills read like the film. */
const Graded: React.FC<{ f: number; children: React.ReactNode }> = ({ f, children }) => (
  <AbsoluteFill>
    {children}
    <Grade f={f} grain vignette />
  </AbsoluteFill>
);

export const Cast3D: React.FC = () => {
  const f = useCurrentFrame();
  const names = ['you', 'mom', 'friend', 'classmate', 'teacher', 'stranger'] as const;
  return (
    <Graded f={f}>
    <Stage cam={{ pos: [0, 1.5, 9.2], at: [0, 1.0, 0], fov: 30 }} mood="day">
      <Room w={14} d={6} wall="#E9DFCF" floor="#C8B49A" floorKind="plain" />
      {names.map((n, i) => {
        const c = CAST3D[n];
        const x = (i - 2.5) * 1.55;
        const p: Pose3 = { ...basePose, x, z: 0.6, rotY: (i - 2.5) * -4, face: { eyes: 'open', mouth: i % 2 ? 'smile' : 'line', brow: 'flat' } };
        return (
          <React.Fragment key={n}>
            <Person look={c.look} pose={p} base={c.base} blink={blinkAt(f, i)} />
            <HeightTag at={headTop(p, c.base)} cm={c.cm} />
          </React.Fragment>
        );
      })}
    </Stage>
    </Graded>
  );
};

/** Dusk kitchen: Mum at the hob, you at the table; her tag drops on a lie. */
export const Test3DKitchen: React.FC = () => {
  const f = useCurrentFrame();
  const mumC = CAST3D.mom;
  const youC = CAST3D.you;
  const lie = heightAt(f, mumC.cm, [40]);
  const mum = pose3At(f, [
    { f: 0, p: { x: 0.9, z: -1.2, rotY: 160, armL: [40, 10, 60], armR: [30, 12, 70], face: { eyes: 'open', mouth: 'smile', brow: 'flat' } } },
    { f: 30, p: { rotY: 200, headYaw: 10 } },
    { f: 36, p: { talk: 0, face: { eyes: 'happy', mouth: 'smile', brow: 'up' } } },
    { f: 40, p: { height: lie.scale } },
  ]);
  const mumNow = { ...mum, height: lie.scale, talk: f > 28 && f < 40 ? 0.5 + 0.5 * Math.abs(Math.sin(f)) : 0 };
  const you = pose3At(f, [{ f: 0, p: { x: -0.7, z: 0.4, rotY: 30, sit: 1, armL: [70, 6, 60], armR: [72, 6, 66], headYaw: 20, face: { eyes: 'open', mouth: 'line', brow: 'flat' } } }]);
  const cam = frame('medium', [0.1, 1.15, -0.4], 18, f / 900);
  return (
    <Graded f={f}>
    <Stage cam={cam} mood="dusk" overlay={<Chip f={f} at={8} title="MUM" sub="160 cm · 6:40 PM" />}>
      <Room w={7} d={5.5} wall="#E8D3B4" wallSide="#D9BE98" floor="#9C6B48" win={{ x: -1.3, w: 1.5, h: 1.3, sill: 1.0, sky: '#ffcf96' }} />
      <Kitchen x={1.0} z={-2.4} len={2.8} />
      <Fridge pos={[2.95, 0, -2.3]} />
      <PendantLamp pos={[-0.7, 3, 0.1]} sway={Math.sin(f / 26) * 0.03} power={5} />
      <Table pos={[-0.7, 0, 0.1]} size={[1.2, 0.8]} cloth="#d8c7a8" />
      <Chair pos={[-1.15, 0, 0.55]} rotY={150} />
      <Bowl pos={[-0.45, 0.785, 0.15]} full={1} />
      <Bowl pos={[-0.95, 0.785, -0.05]} full={0} />
      <Mug pos={[-0.3, 0.785, -0.12]} />
      <Phone pos={[-0.8, 0.795, 0.3]} />
      <Plant pos={[-3.0, 0, -2.2]} s={1.1} />
      <Frame pos={[0.2, 1.8, -2.68]} art="#7fa3c8" />
      <Dust f={f} center={[-1.0, 1.4, -1.4]} />
      <Person look={youC.look} pose={you} base={youC.base} blink={blinkAt(f, 1)} />
      <Person look={mumC.look} pose={mumNow} base={mumC.base} blink={blinkAt(f, 2)} />
      <HeightTag at={headTop(mumNow, mumC.base)} cm={lie.cm} hot={lie.hot} />
    </Stage>
    </Graded>
  );
};

/** School corridor, flat cool light, a crowd walking; the rules card lands over it. */
export const Test3DHall: React.FC = () => {
  const f = useCurrentFrame();
  const walkers = [
    { c: CAST3D.friend, x: -1.2, z: 1.5, rot: 0, seed: 1 },
    { c: CAST3D.classmate, x: 0.6, z: -0.6, rot: 180, seed: 2 },
    { c: CAST3D.teacher, x: 1.6, z: 0.8, rot: 0, seed: 3 },
    { c: CAST3D.stranger, x: -0.3, z: -2.4, rot: 180, seed: 4 },
  ];
  const cam = { pos: [-0.2 + f * 0.004, 1.7, 7.8] as [number, number, number], at: [0.3, 1.25, -1] as [number, number, number], fov: 34 };
  return (
    <Graded f={f}>
    <Stage cam={cam} mood="school" overlay={<RulesCard f={f} rules={['Only you can see it.', 'Every lie told to you: 1 cm.', 'It never grows back.']} at={[16, 30, 44]} />}>
      <Room w={6} d={14} wall="#E6E9EE" wallSide="#DADFE6" floor="#B8B2A6" floorKind="tiles" ceiling={false} />
      <Lockers pos={[-2.7, 0, -6]} n={14} rotY={90} />
      <Lockers pos={[2.7, 0, 0]} n={12} rotY={-90} c="#C8463F" />
      {walkers.map((w, i) => {
        const dir = w.rot === 0 ? 1 : -1;
        const p = walk({ ...basePose, x: w.x, z: w.z + dir * f * 0.025, rotY: w.rot }, f + w.seed * 7);
        return (
          <React.Fragment key={i}>
            <Person look={w.c.look} pose={p} base={w.c.base} blink={blinkAt(f, w.seed)} />
            <HeightTag at={headTop(p, w.c.base)} cm={w.c.cm} scale={0.9} />
          </React.Fragment>
        );
      })}
    </Stage>
    </Graded>
  );
};

/** Night ten: one warm lamp, the kept plate under its lid, the spotless pot; Mum looks up at you now. */
export const Test3DNight: React.FC = () => {
  const f = useCurrentFrame();
  const mumC = CAST3D.mom;
  const youC = CAST3D.you;
  const mumH = (mumC.cm - 10) / mumC.cm;
  const mum = { ...basePose, x: 0.55, z: -0.55, rotY: -35, height: mumH, armL: [20, 6, 40] as Limb3, armR: [18, 6, 36] as Limb3, headPitch: -14, headYaw: -10, face: { eyes: 'open' as const, mouth: 'smile' as const, brow: 'up' as const } };
  const you = { ...basePose, x: -0.55, z: 0.35, rotY: 145, armR: [52, 10, 40] as Limb3, headPitch: 10, face: { eyes: 'open' as const, mouth: 'line' as const, brow: 'sad' as const } };
  const cam = { pos: [0.15 + f * 0.002, 1.35, 2.7 - f * 0.004] as V3, at: [0.05, 1.05, -0.25] as V3, fov: 30 };
  return (
    <Graded f={f}>
    <Stage cam={cam} mood="night" overlay={<TitleCard f={f} at={30} lines={['WHAT IF EVERYONE SHRANK 1 CM', 'EVERY TIME THEY LIED TO YOU?']} accent="LIED" />}>
      <Room w={7} d={5.5} wall="#6a5a50" wallSide="#584a42" floor="#4a3428" win={{ x: -1.7, w: 1.3, h: 1.2, sill: 1.0, sky: '#1d2a4a' }} />
      <Kitchen x={1.1} z={-2.4} len={2.6} c="#5f8a80" />
      <Pot pos={[0.75, 0.92, -2.35]} />
      <Shelf pos={[1.1, 2.45, -2.55]} />
      <PendantLamp pos={[0.05, 3, -0.15]} power={9} sway={Math.sin(f / 30) * 0.015} />
      <Table pos={[0.05, 0, -0.15]} size={[1.2, 0.8]} cloth="#cdb894" />
      <CoveredPlate pos={[-0.1, 0.785, 0.05]} />
      <Phone pos={[-0.4, 0.795, 0.12]} on={false} />
      <Stool pos={[1.9, 0, -1.9]} />
      <Person look={youC.look} pose={you} base={youC.base} blink={blinkAt(f, 1)} />
      <HeightTag at={headTop(you, youC.base)} cm={youC.cm} scale={0.8} />
      <Person look={mumC.look} pose={mum} base={mumC.base} blink={blinkAt(f, 2)} />
      <HeightTag at={headTop(mum, mumC.base)} cm={mumC.cm - 10} scale={0.8} />
    </Stage>
    </Graded>
  );
};

/** Mixing Blender in: Mom's coat, draped by a cloth simulation in Blender (tools/blender/ao-khoac-phu.py), over you asleep on the sofa. */
export const Test3DSofa: React.FC = () => {
  const f = useCurrentFrame();
  const youC = CAST3D.you;
  const mumC = CAST3D.mom;
  const you = { ...basePose, x: 0, z: 0.02, y: 0.12, sit: 1, lean: -10, headRoll: 16, headPitch: 8, armL: [28, 12, 62] as Limb3, armR: [30, 12, 64] as Limb3, face: { eyes: 'closed' as const, mouth: 'line' as const, brow: 'flat' as const } };
  const mum = { ...basePose, x: 1.35, z: 0.55, rotY: -62, height: 152 / 160, headPitch: 12, armL: [10, 6, 30] as Limb3, armR: [12, 6, 34] as Limb3, face: { eyes: 'open' as const, mouth: 'smile' as const, brow: 'sad' as const } };
  const cam = { pos: [0.55 - f * 0.002, 1.35, 3.6 - f * 0.004] as V3, at: [0.45, 0.95, 0.1] as V3, fov: 34 };
  return (
    <Graded f={f}>
    <Stage cam={cam} mood="night">
      <Room w={7} d={5} wall="#6a5a50" wallSide="#584a42" floor="#4a3428" win={{ x: -1.8, w: 1.2, h: 1.2, sill: 1.0, sky: '#1d2a4a' }} />
      <Sofa pos={[0, 0, 0.0]} c="#5c5a8a" />
      <PendantLamp pos={[0.9, 3, 0.6]} power={7} />
      <Model file="models/coat-drape.glb" />
      <Person look={youC.look} pose={you} base={youC.base} />
      <Person look={mumC.look} pose={mum} base={mumC.base} blink={blinkAt(f, 2)} />
      <HeightTag at={headTop(mum, mumC.base)} cm={152} scale={0.8} />
    </Stage>
    </Graded>
  );
};

/** Rig check for the acting channels: rest, folded arms, hand on chest, shrug, a glance aside, held breath. */
export const Cast3DPoses: React.FC = () => {
  const f = useCurrentFrame();
  const c = CAST3D.mom;
  const poses: Partial<Pose3>[] = [
    {},
    { armL: [38, 14, 112], armR: [38, 14, 112], rollL: 62, rollR: 62 },
    { armR: [30, 6, 120], rollR: 55, headPitch: 8 },
    { shrug: 1, armL: [0, 12, 30], armR: [0, 12, 30], headRoll: 6 },
    { gaze: [20, 0], face: { eyes: 'open', mouth: 'line', brow: 'flat' } },
    { gaze: [-12, -10], headPitch: 10, breath: 1 },
    { weight: 1, armR: [55, 8, 20], handR: 'point', face: { eyes: 'open', mouth: 'smile', brow: 'flat', smileSide: 1, browR: 1 } },
    { weight: -0.8, armL: [20, 10, 30], handL: 'flat', face: { eyes: 'open', mouth: 'press', brow: 'flat', lid: 0.45 } },
    { rotY: 180 },
    { rotY: 140, headPitch: 12 },
  ];
  return (
    <Graded f={f}>
      <Stage cam={{ pos: [0, 1.45, 9.4], at: [0, 1.15, 0], fov: 30 }} mood="day">
        <Room w={14} d={6} wall="#E9DFCF" floor="#C8B49A" floorKind="plain" />
        {poses.map((q, i) => {
          const p: Pose3 = { ...basePose, x: (i - 4.5) * 1.0, z: 0.6, ...q };
          return <Person key={i} look={c.look} pose={p} base={c.base} />;
        })}
      </Stage>
    </Graded>
  );
};
