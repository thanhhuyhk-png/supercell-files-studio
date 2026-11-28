import React from 'react';
import * as THREE from 'three';
import { lerp, easeInOut } from '../engine/anim';

// The 3D cast: one rig built from simple shapes (sphere head, capsule torso and limbs), dressed per character by a
// Look3D. Every pose is a pure function of the frame, like the 2D rig: poseAt-style keys, no Math.random.
// Original Goha characters only: a round light head with dot eyes, never a channel's own hero.

export type Hair = 'short' | 'bob' | 'bun' | 'curly' | 'buzz' | 'long' | 'none';
export type Look3D = {
  skin: string;
  top: string;
  sleeve?: string; // defaults to top
  bottom: string;
  shoe: string;
  hair: Hair;
  hairColor: string;
  /** a second colour on the top: a stripe across the chest */
  stripe?: string;
  apron?: string;
  specs?: boolean;
  blush?: boolean;
};

/** [forward swing, outward raise, elbow bend] in degrees; legs: [forward swing, outward, knee bend]. */
export type Limb3 = [number, number, number];
export type Mouth = 'line' | 'smile' | 'grin' | 'frown' | 'o' | 'flat' | 'wobble' | 'press';
export type Brow = 'flat' | 'up' | 'down' | 'sad' | 'none';
export type Face3 = {
  eyes: 'open' | 'wide' | 'happy' | 'half' | 'closed';
  mouth: Mouth;
  brow: Brow;
  look?: [number, number];
  /** 0..1 upper lid lowered, continuous (0.45 = soft eyes, 0.55 = 'half'); it blends between keys, the rest of the face snaps */
  lid?: number;
  /** -1..1 one brow raised (+) or lowered (-) on its own: the character's left / right */
  browL?: number;
  browR?: number;
  /** -1..1 a smile or a line pulled to one side (+ = the character's right): a smile that does not believe itself */
  smileSide?: number;
};
export type Hand = 'fist' | 'flat' | 'point';

export type Pose3 = {
  x: number;
  z: number;
  y: number; // extra lift (sitting on a chair: negative legs handled by sit)
  rotY: number; // degrees, 0 faces +z (toward a camera on +z)
  height: number; // body scale: 1 = the character's own height; shrinking lowers it
  lean: number; // torso forward lean, degrees
  tilt: number; // torso side tilt, degrees
  headYaw: number;
  headPitch: number;
  headRoll: number;
  armL: Limb3;
  armR: Limb3;
  legL: Limb3;
  legR: Limb3;
  sit: number; // 0 standing, 1 seated (hips at chair height, thighs forward)
  talk: number; // 0..1 mouth open, driven by the voice
  face: Face3;
  /** 0..1 both shoulders up (a shrug, a flinch, held breath) */
  shrug?: number;
  /** upper-arm roll in degrees about its own axis: + turns the bent forearm in across the body (folded arms, hand on chest) */
  rollL?: number;
  rollR?: number;
  /** -1..1 chest in/out; Actor drives it with a slow breath */
  breath?: number;
  /** [yaw, pitch] of the eyes in degrees, independent of the head. Yaw turns the same way as rotY and headYaw (+ = toward +x
   *  when facing +z: the character's own right, screen-right when facing the camera); pitch + = up. Eyes slide over the head. */
  gaze?: [number, number];
  /** -1..1 weight on one leg (+ = the character's right): hips slide over the standing foot, the free knee softens */
  weight?: number;
  /** hand shapes (default a closed round hand) */
  handL?: Hand;
  handR?: Hand;
};

export const basePose: Pose3 = {
  x: 0, z: 0, y: 0, rotY: 0, height: 1, lean: 0, tilt: 0, headYaw: 0, headPitch: 0, headRoll: 0,
  armL: [0, 8, 10], armR: [0, 8, 10], legL: [0, 2, 0], legR: [0, 2, 0], sit: 0, talk: 0,
  face: { eyes: 'open', mouth: 'line', brow: 'flat' },
};

const D = THREE.MathUtils.degToRad;
type Key3 = { f: number; p: Partial<Pose3>; ease?: (t: number) => number };

const lerpLimb = (a: Limb3, b: Limb3, t: number): Limb3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const opt = (a: number | undefined, b: number | undefined, t: number) => (a === undefined && b === undefined ? undefined : lerp(a ?? 0, b ?? 0, t));
const mixPose = (a: Pose3, b: Pose3, t: number): Pose3 => ({
  ...a,
  x: lerp(a.x, b.x, t), z: lerp(a.z, b.z, t), y: lerp(a.y, b.y, t), rotY: lerp(a.rotY, b.rotY, t),
  height: lerp(a.height, b.height, t), lean: lerp(a.lean, b.lean, t), tilt: lerp(a.tilt, b.tilt, t),
  headYaw: lerp(a.headYaw, b.headYaw, t), headPitch: lerp(a.headPitch, b.headPitch, t), headRoll: lerp(a.headRoll, b.headRoll, t),
  armL: lerpLimb(a.armL, b.armL, t), armR: lerpLimb(a.armR, b.armR, t), legL: lerpLimb(a.legL, b.legL, t), legR: lerpLimb(a.legR, b.legR, t),
  sit: lerp(a.sit, b.sit, t), talk: lerp(a.talk, b.talk, t),
  // optional channels stay unset unless a key names them, so Actor's own breath keeps running
  shrug: opt(a.shrug, b.shrug, t), rollL: opt(a.rollL, b.rollL, t), rollR: opt(a.rollR, b.rollR, t), breath: opt(a.breath, b.breath, t),
  gaze: a.gaze || b.gaze ? [lerp(a.gaze?.[0] ?? 0, b.gaze?.[0] ?? 0, t), lerp(a.gaze?.[1] ?? 0, b.gaze?.[1] ?? 0, t)] : undefined,
  // expressions snap (a blink covers the change), they never morph; only the lid blends
  face: { ...(t < 0.5 ? a.face : b.face), lid: opt(a.face.lid, b.face.lid, t) },
  weight: opt(a.weight, b.weight, t),
});

/** Keys carry forward like the 2D poseAt: each key only names what changes. */
export const pose3At = (f: number, keys: Key3[], from: Pose3 = basePose): Pose3 => {
  const full: { f: number; p: Pose3; ease?: (t: number) => number }[] = [];
  let cur = from;
  for (const k of keys) {
    cur = { ...cur, ...k.p, face: { ...cur.face, ...(k.p.face ?? {}) } };
    full.push({ f: k.f, p: cur, ease: k.ease });
  }
  if (!full.length) return from;
  if (f <= full[0].f) return full[0].p;
  for (let i = 0; i < full.length - 1; i++) {
    const A = full[i];
    const B = full[i + 1];
    if (f <= B.f) return mixPose(A.p, B.p, (B.ease ?? easeInOut)((f - A.f) / Math.max(1, B.f - A.f)));
  }
  return full[full.length - 1].p;
};

/** A walk cycle layered on a pose: steps per second, stride in degrees. Feet plant, arms counter-swing, body bobs. */
export const walk = (p: Pose3, t: number, fps = 30, steps = 1.8, stride = 26): Pose3 => {
  const ph = (t / fps) * steps * Math.PI;
  const s = Math.sin(ph);
  const knee = (v: number) => Math.max(0, v) * 38 + 6;
  return {
    ...p,
    y: p.y + Math.abs(Math.cos(ph)) * 0.025,
    legL: [s * stride, 2, knee(-Math.cos(ph))],
    legR: [-s * stride, 2, knee(Math.cos(ph))],
    armL: [-s * stride * 0.8, 8, 18],
    armR: [s * stride * 0.8, 8, 18],
  };
};

/** Lip flap from the voice: open amount 0..1 at frame f, given the spoken word spans [start, end] in frames. */
export const talkAt = (f: number, spans: [number, number][]): number => {
  for (const [a, b] of spans) if (f >= a && f <= b) return 0.35 + 0.65 * Math.abs(Math.sin((f - a) * 0.9));
  return 0;
};

/** Blink every few seconds on a fixed rhythm (seeded by the character so a crowd doesn't blink together). */
export const blinkAt = (f: number, seed = 0) => ((f + seed * 37) % 97) < 3;

/** A blink placed on purpose (a thought changing, a decision): true for 4 frames from each key, on top of the rhythm. */
export const blinkOn = (f: number, keys: number[] = []) => keys.some((k) => f >= k && f < k + 4);

/** A slow breath, -1..1: about one cycle every 3.6 s at rest (shorter when `rate` > 1, for fear or effort). */
export const breathAt = (f: number, seed = 0, rate = 1, fps = 30) => Math.sin(((f / fps) * rate * 2 * Math.PI) / 3.6 + seed * 1.7);

// ---- geometry -------------------------------------------------------------------------------------------

/** Whether this character's meshes cast shadows: a person can be kept off a wall (a shadow that reads as a stranger)
 *  while still lit and receiving shadows. Set through Person's `shadow` prop. */
const CastCtx = React.createContext(true);

const Mat: React.FC<{ c: string; r?: number }> = ({ c, r = 0.75 }) => <meshStandardMaterial color={c} roughness={r} />;

const Capsule: React.FC<{ r: number; len: number; c: string; y?: number }> = ({ r, len, c, y = -len / 2 }) => (
  <mesh position={[0, y, 0]} castShadow={React.useContext(CastCtx)} receiveShadow>
    <capsuleGeometry args={[r, Math.max(0.001, len - 2 * r), 6, 18]} />
    <Mat c={c} />
  </mesh>
);

const HEAD_R = 0.2;
const INK = '#1B1D2A';

/** Turns the eyes over the head surface (the pivot is the head centre), so a glance never lifts an eye off the face. */
const Gaze: React.FC<{ g?: [number, number]; children: React.ReactNode }> = ({ g, children }) =>
  g && (g[0] || g[1]) ? <group rotation={[D(-Math.max(-14, Math.min(14, g[1]))), D(Math.max(-22, Math.min(22, g[0]))), 0]}>{children}</group> : <>{children}</>;

const Eye: React.FC<{ x: number; f: Face3; blink: boolean }> = ({ x, f, blink }) => {
  const closed = blink || f.eyes === 'closed';
  const [lx, ly] = f.look ?? [0, 0];
  if (closed || f.eyes === 'happy') {
    // a closed eye is a short dark arc; a happy eye is the same arc turned up
    return (
      <mesh position={[x, 0.025, HEAD_R - 0.004]} rotation={[0, 0, f.eyes === 'happy' && !blink ? 0 : Math.PI]}>
        <torusGeometry args={[0.024, 0.006, 6, 16, Math.PI]} />
        <meshBasicMaterial color={INK} />
      </mesh>
    );
  }
  const lid = f.lid ?? 0;
  if (lid >= 0.95) {
    return (
      <mesh position={[x, 0.025, HEAD_R - 0.004]} rotation={[0, 0, Math.PI]}>
        <torusGeometry args={[0.024, 0.006, 6, 16, Math.PI]} />
        <meshBasicMaterial color={INK} />
      </mesh>
    );
  }
  const sy = (f.eyes === 'half' ? 0.55 : f.eyes === 'wide' ? 1.25 : 1) * (1 - lid * 0.8);
  const sx = f.eyes === 'wide' ? 1.15 : 1;
  return (
    <group position={[x + lx * 0.012, 0.025 + ly * 0.012 - lid * 0.008, HEAD_R - 0.006]} scale={[sx, sy, 1]}>
      <mesh>
        <sphereGeometry args={[0.022, 18, 18]} />
        <meshBasicMaterial color={INK} />
      </mesh>
      <mesh position={[0.007, 0.008, 0.019]}>
        <sphereGeometry args={[0.006, 10, 10]} />
        <meshBasicMaterial color="#ffffff" />
      </mesh>
    </group>
  );
};

const Brows: React.FC<{ f: Face3 }> = ({ f }) => {
  if (f.brow === 'none') return null;
  const ang = { flat: 0, up: 0.18, down: -0.32, sad: 0.32 }[f.brow];
  const lift = f.brow === 'up' ? 0.012 : 0;
  return (
    <>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * 0.07, 0.085 + lift + (s < 0 ? f.browL ?? 0 : f.browR ?? 0) * 0.016, HEAD_R - 0.012]} rotation={[0, 0, s * ang * (f.brow === 'sad' ? -1 : 1) + s * (s < 0 ? f.browL ?? 0 : f.browR ?? 0) * 0.18]}>
          <boxGeometry args={[0.05, 0.009, 0.01]} />
          <meshBasicMaterial color={INK} />
        </mesh>
      ))}
    </>
  );
};

const MouthMesh: React.FC<{ m: Mouth; talk: number; side?: number }> = ({ m, talk, side = 0 }) => {
  if (side && talk <= 0.05) {
    // pulled to one side: the whole mouth slides and tips toward that cheek
    return (
      <group position={[side * 0.014, side * side * 0.004, 0]} rotation={[0, 0, side * 0.32]}>
        <MouthMesh m={m} talk={talk} />
      </group>
    );
  }
  const y = -0.075;
  const z = HEAD_R - 0.012;
  if (talk > 0.05) {
    return (
      <mesh position={[0, y, z]} scale={[1, 0.35 + talk * 0.9, 1]}>
        <circleGeometry args={[0.028, 24]} />
        <meshBasicMaterial color="#3A1E24" side={THREE.DoubleSide} />
      </mesh>
    );
  }
  switch (m) {
    case 'smile':
    case 'grin':
      return (
        <mesh position={[0, y + 0.012, z]} rotation={[0, 0, Math.PI]}>
          <torusGeometry args={[m === 'grin' ? 0.04 : 0.03, 0.007, 6, 20, Math.PI]} />
          <meshBasicMaterial color={INK} />
        </mesh>
      );
    case 'frown':
      return (
        <mesh position={[0, y - 0.012, z]}>
          <torusGeometry args={[0.026, 0.007, 6, 20, Math.PI]} />
          <meshBasicMaterial color={INK} />
        </mesh>
      );
    case 'o':
      return (
        <mesh position={[0, y, z]}>
          <torusGeometry args={[0.018, 0.007, 8, 20]} />
          <meshBasicMaterial color={INK} />
        </mesh>
      );
    case 'press':
      return (
        <mesh position={[0, y, z]}>
          <boxGeometry args={[0.035, 0.011, 0.012]} />
          <meshBasicMaterial color={INK} />
        </mesh>
      );
    case 'wobble':
      return (
        <mesh position={[0, y, z]} rotation={[0, 0, 0.12]}>
          <boxGeometry args={[0.05, 0.008, 0.01]} />
          <meshBasicMaterial color={INK} />
        </mesh>
      );
    default:
      return (
        <mesh position={[0, y, z]}>
          <boxGeometry args={[m === 'flat' ? 0.06 : 0.04, 0.008, 0.01]} />
          <meshBasicMaterial color={INK} />
        </mesh>
      );
  }
};

const HairMesh: React.FC<{ h: Hair; c: string }> = ({ h, c }) => {
  const cast = React.useContext(CastCtx);
  if (h === 'none') return null;
  const cap = (s = 1.06, cut = 0.55) => (
    <mesh scale={[s, s, s]} rotation={[-0.25, 0, 0]} castShadow={cast}>
      <sphereGeometry args={[HEAD_R, 32, 18, 0, Math.PI * 2, 0, Math.PI * cut]} />
      <Mat c={c} r={0.9} />
    </mesh>
  );
  switch (h) {
    case 'buzz':
      return cap(1.02, 0.45);
    case 'short':
      return (
        <>
          {/* the rim stays above the brows, so the eyes read from a high camera too */}
          {cap(1.07, 0.44)}
        </>
      );
    case 'bob':
      return (
        <>
          {cap(1.09, 0.55)}
          {[-1, 1].map((s) => (
            <mesh key={s} position={[s * 0.17, -0.04, -0.02]} scale={[0.55, 1.05, 0.9]} castShadow={cast}>
              <sphereGeometry args={[0.13, 20, 16]} />
              <Mat c={c} r={0.9} />
            </mesh>
          ))}
        </>
      );
    case 'bun':
      return (
        <>
          {cap(1.07, 0.46)}
          {/* hair over the back of the head down to the nape, back half only, so a view from behind never shows a bare
              skin oval that reads as a face without features */}
          <mesh position={[0, -0.005, -0.012]} castShadow={cast}>
            <sphereGeometry args={[HEAD_R * 1.05, 28, 18, Math.PI, Math.PI, 0.25 * Math.PI, 0.55 * Math.PI]} />
            <Mat c={c} r={0.9} />
          </mesh>
          <mesh position={[0, 0.2, -0.1]} castShadow={cast}>
            <sphereGeometry args={[0.08, 20, 16]} />
            <Mat c={c} r={0.9} />
          </mesh>
        </>
      );
    case 'long':
      return (
        <>
          {cap(1.09, 0.56)}
          <mesh position={[0, -0.12, -0.1]} scale={[1.15, 1.6, 0.6]} castShadow={cast}>
            <sphereGeometry args={[0.16, 20, 16]} />
            <Mat c={c} r={0.9} />
          </mesh>
        </>
      );
    case 'curly':
      return (
        <>
          {Array.from({ length: 14 }, (_, i) => {
            const a = (i / 14) * Math.PI * 2;
            const ring = i % 2 ? 0.75 : 0.45;
            return (
              <mesh key={i} position={[Math.cos(a) * HEAD_R * ring, 0.12 + (i % 3) * 0.025, Math.sin(a) * HEAD_R * ring - 0.03]} castShadow={cast}>
                <sphereGeometry args={[0.07, 14, 12]} />
                <Mat c={c} r={0.95} />
              </mesh>
            );
          })}
        </>
      );
  }
};

/** An arm hanging from the shoulder: swing forward (x), raise outward (z), bend at the elbow. */
const HandMesh: React.FC<{ hand: Hand; side: 1 | -1; skin: string }> = ({ hand, side, skin }) => {
  const cast = React.useContext(CastCtx);
  if (hand === 'flat') {
    // an open hand, palm turned in toward the body
    return (
      <mesh position={[0, -0.285, 0]} scale={[0.5, 1.35, 1.05]} castShadow={cast}>
        <sphereGeometry args={[0.058, 16, 14]} />
        <Mat c={skin} />
      </mesh>
    );
  }
  return (
    <>
      <mesh position={[0, -0.27, 0]} castShadow={cast}>
        <sphereGeometry args={[0.058, 16, 14]} />
        <Mat c={skin} />
      </mesh>
      {hand === 'point' ? (
        <mesh position={[side * -0.012, -0.365, 0.012]} castShadow={cast}>
          <capsuleGeometry args={[0.017, 0.1, 4, 10]} />
          <Mat c={skin} />
        </mesh>
      ) : null}
    </>
  );
};

const Arm: React.FC<{ side: 1 | -1; limb: Limb3; look: Look3D; roll?: number; lift?: number; hand?: Hand }> = ({ side, limb, look, roll = 0, lift = 0, hand = 'fist' }) => {
  const [fwd, out, elbow] = limb;
  const sleeve = look.sleeve ?? look.top;
  return (
    <group position={[side * 0.2, 1.36 + lift, 0]} rotation={[D(-fwd), 0, D(side * out)]}>
      <group rotation={[0, D(-side * roll), 0]}>
      <Capsule r={0.052} len={0.3} c={sleeve} />
      <group position={[0, -0.28, 0]} rotation={[D(-elbow), 0, 0]}>
        <Capsule r={0.045} len={0.26} c={sleeve} />
        <HandMesh hand={hand} side={side} skin={look.skin} />
      </group>
      </group>
    </group>
  );
};

/** How far the hips slide over the standing foot at full weight, and the leg lean that keeps both feet planted. */
export const WEIGHT_SHIFT = 0.035;
const WEIGHT_LEAN = 2.3;

const Leg: React.FC<{ side: 1 | -1; limb: Limb3; look: Look3D; weight?: number }> = ({ side, limb, look, weight = 0 }) => {
  const cast = React.useContext(CastCtx);
  const [fwd, out, k] = limb;
  // the free leg (opposite the weight) softens at the knee
  const knee = k + (Math.sign(weight) === -side ? Math.abs(weight) * 8 : 0);
  return (
    <group position={[side * 0.1 + weight * WEIGHT_SHIFT, 0.86, 0]} rotation={[D(-fwd), 0, D(side * out - weight * WEIGHT_LEAN)]}>
      <Capsule r={0.068} len={0.43} c={look.bottom} />
      <group position={[0, -0.41, 0]} rotation={[D(knee), 0, 0]}>
        <Capsule r={0.06} len={0.42} c={look.bottom} />
        <mesh position={[0, -0.41, 0.05]} castShadow={cast}>
          <boxGeometry args={[0.12, 0.08, 0.22]} />
          <Mat c={look.shoe} r={0.5} />
        </mesh>
      </group>
    </group>
  );
};

export type PersonProps = {
  look: Look3D;
  pose: Pose3;
  blink?: boolean;
  base?: number;
  /** false keeps this person's shadow off the set (it still receives light and shadow) */
  shadow?: boolean;
};

/**
 * One character, feet on the floor at (x, 0, z). `base` is the character's own scale (a child about 0.75);
 * pose.height shrinks the whole body from the feet, which is how a lie reads on screen.
 */
export const Person: React.FC<PersonProps> = ({ look, pose: p, blink = false, base = 1, shadow = true }) => {
  const s = base * p.height;
  const sitDrop = p.sit * 0.42;
  const legSit: Limb3 = [90, 2, 90];
  const legL = p.sit > 0 ? lerpLimb(p.legL, legSit, p.sit) : p.legL;
  const legR = p.sit > 0 ? lerpLimb(p.legR, legSit, p.sit) : p.legR;
  return (
    <CastCtx.Provider value={shadow}>
    <group position={[p.x, p.y, p.z]} rotation={[0, D(p.rotY), 0]} scale={[s, s, s]}>
      <group position={[0, -sitDrop, 0]}>
        <Leg side={-1} limb={legL} look={look} weight={p.weight} />
        <Leg side={1} limb={legR} look={look} weight={p.weight} />
        {/* torso pivots at the hips; weight slides the hips and tips the shoulders back the other way */}
        <group position={[(p.weight ?? 0) * WEIGHT_SHIFT, 0.86, 0]} rotation={[D(p.lean), 0, D(-p.tilt + (p.weight ?? 0) * 1.5)]}>
          <group position={[0, -0.86, 0]}>
            <mesh position={[0, 0.93, 0]} scale={[1.05, 0.7, 0.8]} castShadow={shadow}>
              <sphereGeometry args={[0.17, 24, 18]} />
              <Mat c={look.bottom} />
            </mesh>
            <mesh position={[0, 1.18, 0]} scale={[1 + (p.breath ?? 0) * 0.012, 1 + (p.breath ?? 0) * 0.008, 0.78 * (1 + (p.breath ?? 0) * 0.03)]} castShadow={shadow} receiveShadow>
              <capsuleGeometry args={[0.19, 0.28, 8, 24]} />
              <Mat c={look.top} />
            </mesh>
            {look.stripe ? (
              <mesh position={[0, 1.22, 0]} scale={[1.01, 1, 0.79]}>
                <cylinderGeometry args={[0.192, 0.192, 0.06, 24, 1, true]} />
                <Mat c={look.stripe} />
              </mesh>
            ) : null}
            {look.apron ? (
              <mesh position={[0, 0.84, 0.02]} rotation={[0.08, 0, 0]} castShadow={shadow}>
                {/* a waist apron: an open front panel wrapped around the hips, waist to mid-thigh */}
                <cylinderGeometry args={[0.16, 0.2, 0.36, 24, 1, true, -Math.PI / 2.8, Math.PI / 1.4]} />
                <meshStandardMaterial color={look.apron} roughness={0.85} side={THREE.DoubleSide} />
              </mesh>
            ) : null}
            <Arm side={-1} limb={p.armL} look={look} roll={p.rollL} hand={p.handL} lift={(p.shrug ?? 0) * 0.06 + (p.breath ?? 0) * 0.004} />
            <Arm side={1} limb={p.armR} look={look} roll={p.rollR} hand={p.handR} lift={(p.shrug ?? 0) * 0.06 + (p.breath ?? 0) * 0.004} />
            <mesh position={[0, 1.45, 0]} castShadow={shadow}>
              <cylinderGeometry args={[0.05, 0.055, 0.08, 14]} />
              <Mat c={look.skin} />
            </mesh>
            {/* head */}
            <group position={[0, 1.64, 0]} rotation={[D(p.headPitch), D(p.headYaw), D(-p.headRoll)]}>
              <mesh castShadow={shadow}>
                <sphereGeometry args={[HEAD_R, 40, 32]} />
                <Mat c={look.skin} r={0.6} />
              </mesh>
              <Gaze g={p.gaze}>
                <Eye x={-0.07} f={p.face} blink={blink} />
                <Eye x={0.07} f={p.face} blink={blink} />
              </Gaze>
              <Brows f={p.face} />
              <MouthMesh m={p.face.mouth} talk={p.talk} side={p.face.smileSide} />
              {look.blush ? (
                [-1, 1].map((sd) => (
                  <mesh key={sd} position={[sd * 0.11, -0.04, HEAD_R - 0.03]} rotation={[0, sd * 0.5, 0]}>
                    <circleGeometry args={[0.026, 18]} />
                    <meshBasicMaterial color="#F2A0A0" transparent opacity={0.55} />
                  </mesh>
                ))
              ) : null}
              {look.specs ? (
                [-1, 1].map((sd) => (
                  <mesh key={sd} position={[sd * 0.07, 0.025, HEAD_R + 0.005]}>
                    <torusGeometry args={[0.04, 0.005, 8, 24]} />
                    <meshStandardMaterial color="#2A2A30" roughness={0.3} />
                  </mesh>
                ))
              ) : null}
              <HairMesh h={look.hair} c={look.hairColor} />
            </group>
          </group>
        </group>
      </group>
    </group>
    </CastCtx.Provider>
  );
};

/** World-space point just above a character's head, for the height tag. */
export const headTop = (p: Pose3, base = 1): [number, number, number] => [p.x, p.y + (1.9 - p.sit * 0.42) * base * p.height, p.z];
