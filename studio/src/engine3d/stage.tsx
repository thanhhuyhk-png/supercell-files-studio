import React from 'react';
import * as THREE from 'three';
import { useThree } from '@react-three/fiber';
import { ThreeCanvas } from '@remotion/three';
import { AbsoluteFill, useVideoConfig } from 'remotion';

// One 3D shot: a ThreeCanvas with the camera and the mood's light. Grain and vignette come from the episode's
// Grade layer (shared with the 2D shots); glow comes from Halo sprites around the light sources. The
// @react-three/postprocessing EffectComposer renders blank frames under Remotion's manual frame loop (tested
// 05/11/2026, also remotion-dev/remotion#623), so it isn't used. Light always has a visible source in the set (window, lamp, screen): the mood only sets
// the sky fill, the key's colour and direction, and the exposure.

export type V3 = [number, number, number];
export type Mood = 'day' | 'dusk' | 'night' | 'cold' | 'school';

const MOODS: Record<Mood, { sky: string; ground: string; hemi: number; key: string; keyI: number; keyPos: V3; fill: string; fillI: number; bg: string; exposure: number }> = {
  // late-afternoon sun through a window: the warm default
  dusk: { sky: '#ffe6c7', ground: '#5a3a2a', hemi: 0.75, key: '#ffc98a', keyI: 2.6, keyPos: [3, 5, -6], fill: '#b9c8ff', fillI: 0.35, bg: '#20161c', exposure: 1.05 },
  day: { sky: '#eaf3ff', ground: '#7a6a58', hemi: 1.0, key: '#fff2dc', keyI: 2.3, keyPos: [4, 7, 5], fill: '#cfe0ff', fillI: 0.45, bg: '#9fc7e8', exposure: 1.0 },
  // a school corridor: flat cool ceiling light plus a soft window key
  school: { sky: '#f4f7ff', ground: '#8a8478', hemi: 1.1, key: '#fff6e8', keyI: 1.6, keyPos: [-4, 6, 3], fill: '#dfe8ff', fillI: 0.5, bg: '#cfd8e3', exposure: 1.0 },
  // tension: desaturated blue, low key
  cold: { sky: '#b8c6dc', ground: '#2a3040', hemi: 0.55, key: '#cfe0ff', keyI: 1.3, keyPos: [-3, 5, 4], fill: '#8090b0', fillI: 0.3, bg: '#151a24', exposure: 0.92 },
  // one warm lamp in a dark room: the lamp in the set does the work; the dark around it is navy and violet-black, not
  // brown (the genre's high-view frames are low key and cool with one warm accent: plans/reports/mau-261105-xu-huong-palette.md)
  night: { sky: '#36405a', ground: '#141020', hemi: 0.24, key: '#8fa4ff', keyI: 0.38, keyPos: [-4, 6, -5], fill: '#5a6a9a', fillI: 0.18, bg: '#14101a', exposure: 1.1 },
};

const CameraRig: React.FC<{ pos: V3; at: V3; fov: number; roll?: number }> = ({ pos, at, fov, roll = 0 }) => {
  const { camera } = useThree();
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.set(...pos);
  if (cam.fov !== fov) {
    cam.fov = fov;
    cam.updateProjectionMatrix();
  }
  cam.lookAt(...at);
  if (roll) cam.rotateZ(THREE.MathUtils.degToRad(roll));
  cam.updateMatrixWorld();
  return null;
};

export type StageProps = {
  cam: { pos: V3; at: V3; fov?: number; roll?: number };
  mood?: Mood;
  /** HTML drawn over the frame (cards, labels): positioned in 1920 x 1080 pixels */
  overlay?: React.ReactNode;
  children: React.ReactNode;
};

export const Stage: React.FC<StageProps> = ({ cam, mood = 'dusk', overlay, children }) => {
  const { width, height } = useVideoConfig();
  const m = MOODS[mood];
  return (
    <AbsoluteFill style={{ backgroundColor: m.bg }}>
      <ThreeCanvas
        width={width}
        height={height}
        shadows
        camera={{ fov: cam.fov ?? 35, near: 0.05, far: 120, position: cam.pos }}
        gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: m.exposure, preserveDrawingBuffer: true }}
        onCreated={({ gl }) => {
          gl.shadowMap.type = THREE.PCFSoftShadowMap;
        }}
      >
        <CameraRig pos={cam.pos} at={cam.at} fov={cam.fov ?? 35} roll={cam.roll} />
        <color attach="background" args={[m.bg]} />
        <hemisphereLight args={[m.sky, m.ground, m.hemi]} />
        <directionalLight
          position={m.keyPos}
          intensity={m.keyI}
          color={m.key}
          castShadow
          shadow-mapSize={[2048, 2048]}
          shadow-camera-left={-9}
          shadow-camera-right={9}
          shadow-camera-top={9}
          shadow-camera-bottom={-9}
          shadow-camera-far={40}
          shadow-radius={5}
          shadow-bias={-0.0004}
          shadow-normalBias={0.02}
        />
        <directionalLight position={[-m.keyPos[0], 4, Math.abs(m.keyPos[2]) + 4]} intensity={m.fillI} color={m.fill} />
        {children}
      </ThreeCanvas>
      {overlay ? <AbsoluteFill>{overlay}</AbsoluteFill> : null}
    </AbsoluteFill>
  );
};

/** Camera framings around a subject point: the shot vocabulary of look.md, in 3D. */
export const frame = (size: 'wide' | 'medium' | 'close' | 'insert' | 'high' | 'low' | 'ots', at: V3, yaw = 0, push = 0): { pos: V3; at: V3; fov: number } => {
  const dist = { wide: 7.5, medium: 3.6, close: 1.6, insert: 0.75, high: 5.5, low: 2.6, ots: 2.2 }[size] * (1 - push);
  const h = { wide: 1.9, medium: 1.5, close: 1.62, insert: 0.0, high: 5.2, low: 0.55, ots: 1.7 }[size];
  const fov = { wide: 38, medium: 32, close: 28, insert: 30, high: 40, low: 36, ots: 32 }[size];
  const a = THREE.MathUtils.degToRad(yaw);
  const y = size === 'insert' ? at[1] + 0.35 : h;
  return { pos: [at[0] + Math.sin(a) * dist, y, at[2] + Math.cos(a) * dist], at, fov };
};

export type Cam = { pos: V3; at: V3; fov?: number; roll?: number };
export type CamKey = { f: number; pos: V3; at: V3; fov?: number; roll?: number };

const lerpN = (a: number, b: number, u: number) => a + (b - a) * u;
const lerpV = (a: V3, b: V3, u: number): V3 => [lerpN(a[0], b[0], u), lerpN(a[1], b[1], u), lerpN(a[2], b[2], u)];
const smooth = (u: number) => u * u * (3 - 2 * u);

/**
 * A camera that holds on each key and moves only between two keys (a move with a motive: name it in a comment at the
 * key). Before the first key it holds the first; after the last it holds the last. `ease` shapes every move (smoothstep).
 */
export const camPath = (t: number, keys: CamKey[], ease: (u: number) => number = smooth): Cam => {
  if (!keys.length) throw new Error('camPath needs at least one key');
  if (t <= keys[0].f) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const A = keys[i];
    const B = keys[i + 1];
    if (t <= B.f) {
      const u = ease(Math.min(1, Math.max(0, (t - A.f) / Math.max(1, B.f - A.f))));
      return { pos: lerpV(A.pos, B.pos, u), at: lerpV(A.at, B.at, u), fov: lerpN(A.fov ?? 35, B.fov ?? A.fov ?? 35, u), roll: lerpN(A.roll ?? 0, B.roll ?? 0, u) };
    }
  }
  return keys[keys.length - 1];
};

/** Smooth seeded noise in -1..1 (three detuned sines), deterministic per frame. */
const wobble = (t: number, seed: number, hz: number, fps = 30) => {
  const x = (t / fps) * hz * 2 * Math.PI;
  return (Math.sin(x + seed * 1.3) * 0.5 + Math.sin(x * 1.73 + seed * 2.9) * 0.3 + Math.sin(x * 2.61 + seed * 4.1) * 0.2);
};

/**
 * A held camera breathing in an operator's hands: it only turns (pan, tilt, roll), never slides, by about `deg` degrees.
 * Use for a shot that must feel watched, not for every shot.
 */
export const handheld = (cam: Cam, t: number, seed = 0, deg = 0.25, hz = 0.8): Cam => {
  const d: V3 = [cam.at[0] - cam.pos[0], cam.at[1] - cam.pos[1], cam.at[2] - cam.pos[2]];
  const dist = Math.hypot(d[0], d[1], d[2]);
  const yaw = THREE.MathUtils.degToRad(wobble(t, seed, hz) * deg);
  const pitch = THREE.MathUtils.degToRad(wobble(t, seed + 7, hz * 0.8) * deg * 0.7);
  // the side axis is horizontal and perpendicular to the view; offsets at the target turn the camera by that angle
  const side: V3 = [d[2] / Math.hypot(d[0], d[2]), 0, -d[0] / Math.hypot(d[0], d[2])];
  const at: V3 = [cam.at[0] + side[0] * Math.tan(yaw) * dist, cam.at[1] + Math.tan(pitch) * dist, cam.at[2] + side[2] * Math.tan(yaw) * dist];
  return { ...cam, at, roll: (cam.roll ?? 0) + wobble(t, seed + 13, hz * 0.6) * deg * 0.5 };
};
