import React from 'react';
import * as THREE from 'three';
import type { V3 } from './stage';

// The 3D set kit: a room built from boxes with real openings, and the furniture of everyday life, all simple
// shapes. Every light-giving thing (window, pendant lamp, screen) is an object you can see, with its own light.

type BoxP = { pos: V3; size: V3; c: string; r?: number; rot?: V3; cast?: boolean; emissive?: string; e?: number };
export const Box: React.FC<BoxP> = ({ pos, size, c, r = 0.85, rot = [0, 0, 0], cast = true, emissive, e = 0 }) => (
  <mesh position={pos} rotation={rot} castShadow={cast} receiveShadow>
    <boxGeometry args={size} />
    <meshStandardMaterial color={c} roughness={r} emissive={emissive ?? '#000000'} emissiveIntensity={e} />
  </mesh>
);

export type RoomProps = {
  w: number; // x extent
  d: number; // z extent (the back wall sits at -d/2)
  h?: number;
  wall: string;
  wallSide?: string;
  floor: string;
  /** a window in the back wall: centre x, width, height, sill height, sky colour */
  win?: { x: number; w: number; h: number; sill: number; sky?: string };
  /** a door in the left wall: centre z, width */
  door?: { z: number; w: number };
  /** floor boards or tiles */
  floorKind?: 'boards' | 'tiles' | 'plain';
  ceiling?: boolean;
};

/** A three-walled room open toward the camera (+z). The back wall is cut around its window. */
export const Room: React.FC<RoomProps> = ({ w, d, h = 3, wall, wallSide, floor, win, door, floorKind = 'boards', ceiling = false }) => {
  const back = -d / 2;
  const t = 0.12;
  const side = wallSide ?? wall;
  const pieces: React.ReactNode[] = [];
  if (win) {
    const L = win.x - win.w / 2;
    const R = win.x + win.w / 2;
    const top = win.sill + win.h;
    pieces.push(<Box key="bl" pos={[(-w / 2 + L) / 2, h / 2, back]} size={[L + w / 2, h, t]} c={wall} />);
    pieces.push(<Box key="br" pos={[(R + w / 2) / 2, h / 2, back]} size={[w / 2 - R, h, t]} c={wall} />);
    pieces.push(<Box key="bb" pos={[win.x, win.sill / 2, back]} size={[win.w, win.sill, t]} c={wall} />);
    pieces.push(<Box key="bt" pos={[win.x, (top + h) / 2, back]} size={[win.w, h - top, t]} c={wall} />);
    // the sky behind the glass glows: it is the source of the key light
    pieces.push(
      <mesh key="sky" position={[win.x, win.sill + win.h / 2, back - 0.4]}>
        <planeGeometry args={[win.w * 1.6, win.h * 1.6]} />
        <meshBasicMaterial color={win.sky ?? '#ffd9a8'} toneMapped={false} />
      </mesh>,
    );
    pieces.push(<Box key="mx" pos={[win.x, win.sill + win.h / 2, back + 0.02]} size={[0.05, win.h, 0.06]} c="#f4efe6" />);
    pieces.push(<Box key="my" pos={[win.x, win.sill + win.h / 2, back + 0.02]} size={[win.w, 0.05, 0.06]} c="#f4efe6" />);
    pieces.push(<Box key="sl" pos={[win.x, win.sill, back + 0.1]} size={[win.w + 0.2, 0.05, 0.22]} c="#f4efe6" />);
  } else {
    pieces.push(<Box key="b" pos={[0, h / 2, back]} size={[w, h, t]} c={wall} />);
  }
  if (door) {
    const zf = d / 2;
    const a = door.z - door.w / 2;
    const b = door.z + door.w / 2;
    pieces.push(<Box key="dl1" pos={[-w / 2, h / 2, (back + a) / 2]} size={[t, h, a - back]} c={side} />);
    pieces.push(<Box key="dl2" pos={[-w / 2, h / 2, (b + zf) / 2]} size={[t, h, zf - b]} c={side} />);
    pieces.push(<Box key="dl3" pos={[-w / 2, (2.1 + h) / 2, door.z]} size={[t, h - 2.1, door.w]} c={side} />);
  } else {
    pieces.push(<Box key="l" pos={[-w / 2, h / 2, 0]} size={[t, h, d]} c={side} />);
  }
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[w, d]} />
        <meshStandardMaterial color={floor} roughness={0.8} />
      </mesh>
      {floorKind !== 'plain'
        ? Array.from({ length: Math.floor((floorKind === 'tiles' ? w : d) / (floorKind === 'tiles' ? 0.6 : 0.25)) }, (_, i) =>
            floorKind === 'boards' ? (
              <mesh key={i} position={[0, 0.002, -d / 2 + i * 0.25]} rotation={[-Math.PI / 2, 0, 0]}>
                <planeGeometry args={[w, 0.008]} />
                <meshBasicMaterial color="#000000" transparent opacity={0.12} />
              </mesh>
            ) : (
              <mesh key={i} position={[-w / 2 + i * 0.6, 0.002, 0]} rotation={[-Math.PI / 2, 0, 0]}>
                <planeGeometry args={[0.01, d]} />
                <meshBasicMaterial color="#000000" transparent opacity={0.1} />
              </mesh>
            ),
          )
        : null}
      {pieces}
      <Box pos={[0, 0.06, back + 0.07]} size={[w, 0.12, 0.03]} c="#f4efe6" />
      <Box pos={[w / 2, h / 2, 0]} size={[t, h, d]} c={side} />
      {ceiling ? <Box pos={[0, h + 0.06, 0]} size={[w, 0.12, d]} c="#e9e3d8" /> : null}
    </group>
  );
};

/** A pendant lamp that actually lights the room; it can sway on its cord. */
export const PendantLamp: React.FC<{ pos: V3; sway?: number; color?: string; power?: number; cord?: number }> = ({ pos, sway = 0, color = '#ffcf87', power = 7, cord = 0.9 }) => (
  <group position={pos} rotation={[0, 0, sway]}>
    <mesh position={[0, -cord / 2, 0]}>
      <cylinderGeometry args={[0.008, 0.008, cord, 6]} />
      <meshBasicMaterial color="#2a2a2a" />
    </mesh>
    <mesh position={[0, -cord - 0.12, 0]} castShadow>
      <coneGeometry args={[0.3, 0.26, 32, 1, true]} />
      <meshStandardMaterial color="#2f3a44" side={THREE.DoubleSide} roughness={0.5} />
    </mesh>
    <mesh position={[0, -cord - 0.22, 0]}>
      <sphereGeometry args={[0.07, 16, 16]} />
      <meshBasicMaterial color="#fff4d6" toneMapped={false} />
    </mesh>
    <Halo pos={[0, -cord - 0.24, 0]} size={0.9} color={color} o={0.55} />
    <pointLight position={[0, -cord - 0.3, 0]} intensity={power} distance={7} decay={1.6} color={color} castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.002} />
  </group>
);

export const Table: React.FC<{ pos: V3; size?: [number, number]; h?: number; c?: string; cloth?: string }> = ({ pos, size = [1.4, 0.8], h = 0.76, c = '#8a5a3a', cloth }) => (
  <group position={pos}>
    <Box pos={[0, h, 0]} size={[size[0], 0.05, size[1]]} c={cloth ?? c} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sz]) => (
      <Box key={`${sx}${sz}`} pos={[sx * (size[0] / 2 - 0.06), h / 2, sz * (size[1] / 2 - 0.06)]} size={[0.06, h, 0.06]} c={c} />
    ))}
  </group>
);

export const Chair: React.FC<{ pos: V3; rotY?: number; c?: string }> = ({ pos, rotY = 0, c = '#6e4a32' }) => (
  <group position={pos} rotation={[0, THREE.MathUtils.degToRad(rotY), 0]}>
    <Box pos={[0, 0.45, 0]} size={[0.44, 0.05, 0.42]} c={c} />
    <Box pos={[0, 0.72, -0.2]} size={[0.44, 0.5, 0.04]} c={c} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sz]) => (
      <Box key={`${sx}${sz}`} pos={[sx * 0.19, 0.22, sz * 0.18]} size={[0.04, 0.45, 0.04]} c={c} />
    ))}
  </group>
);

/** Kitchen run: base cabinets with a worktop, wall cabinets, a hob and a sink, against the back wall. */
export const Kitchen: React.FC<{ x: number; z: number; len?: number; c?: string; top?: string }> = ({ x, z, len = 2.6, c = '#7fa89a', top = '#e8e1d4' }) => (
  <group position={[x, 0, z]}>
    <Box pos={[0, 0.44, 0]} size={[len, 0.88, 0.6]} c={c} />
    <Box pos={[0, 0.9, 0.02]} size={[len + 0.04, 0.04, 0.64]} c={top} r={0.4} />
    <Box pos={[0, 1.9, -0.12]} size={[len, 0.7, 0.36]} c={c} />
    {Array.from({ length: Math.round(len / 0.65) }, (_, i) => (
      <Box key={i} pos={[-len / 2 + 0.325 + i * 0.65, 0.5, 0.305]} size={[0.6, 0.7, 0.01]} c="#ffffff" r={0.6} cast={false} />
    ))}
    <Box pos={[-len / 4, 0.93, 0.05]} size={[0.5, 0.02, 0.4]} c="#2b2b30" r={0.3} />
    {[-0.12, 0.12].map((dx) => (
      <mesh key={dx} position={[-len / 4 + dx, 0.945, 0.05]} rotation={[-Math.PI / 2, 0, 0]}>
        <torusGeometry args={[0.07, 0.008, 6, 20]} />
        <meshStandardMaterial color="#555" />
      </mesh>
    ))}
    <Box pos={[len / 4, 0.92, 0.05]} size={[0.5, 0.03, 0.38]} c="#c9d0d6" r={0.25} />
  </group>
);

export const Fridge: React.FC<{ pos: V3; c?: string }> = ({ pos, c = '#eef0f0' }) => (
  <group position={pos}>
    <Box pos={[0, 0.9, 0]} size={[0.7, 1.8, 0.66]} c={c} r={0.35} />
    <Box pos={[0.28, 1.2, 0.34]} size={[0.03, 0.35, 0.03]} c="#9aa3a8" r={0.3} />
    <Box pos={[0, 1.15, 0.335]} size={[0.68, 0.01, 0.01]} c="#cfd3d4" cast={false} />
  </group>
);

export const Plant: React.FC<{ pos: V3; s?: number }> = ({ pos, s = 1 }) => (
  <group position={pos} scale={[s, s, s]}>
    <mesh position={[0, 0.2, 0]} castShadow>
      <cylinderGeometry args={[0.16, 0.12, 0.4, 20]} />
      <meshStandardMaterial color="#c8643c" roughness={0.8} />
    </mesh>
    {[[0, 0.62, 0, 0.26], [-0.14, 0.78, 0.04, 0.18], [0.15, 0.8, -0.03, 0.17], [0.02, 0.92, 0.02, 0.15]].map(([x, y, z, r]) => (
      <mesh key={`${x}${y}`} position={[x, y, z]} castShadow>
        <sphereGeometry args={[r, 18, 16]} />
        <meshStandardMaterial color="#4f8f4a" roughness={0.9} />
      </mesh>
    ))}
  </group>
);

export const Mug: React.FC<{ pos: V3; c?: string; steam?: number }> = ({ pos, c = '#e2533b' }) => (
  <group position={pos}>
    <mesh position={[0, 0.06, 0]} castShadow>
      <cylinderGeometry args={[0.045, 0.04, 0.12, 20]} />
      <meshStandardMaterial color={c} roughness={0.4} />
    </mesh>
    <mesh position={[0.05, 0.065, 0]} rotation={[0, 0, Math.PI / 2]}>
      <torusGeometry args={[0.025, 0.007, 8, 16]} />
      <meshStandardMaterial color={c} roughness={0.4} />
    </mesh>
  </group>
);

/** A bowl with food in it, or empty: the everyday object of the family beat. */
export const Bowl: React.FC<{ pos: V3; full?: number; c?: string; food?: string }> = ({ pos, full = 1, c = '#f2f0ea', food = '#e8b04a' }) => (
  <group position={pos}>
    <mesh position={[0, 0.045, 0]} castShadow>
      <sphereGeometry args={[0.1, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} />
      <meshStandardMaterial color={c} roughness={0.35} side={THREE.DoubleSide} />
    </mesh>
    {full > 0 ? (
      <mesh position={[0, 0.045 - 0.035 * (1 - full), 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.092 * (0.6 + 0.4 * full), 24]} />
        <meshStandardMaterial color={food} roughness={0.7} />
      </mesh>
    ) : null}
  </group>
);

/** A phone lying on a surface or held: its screen glows. */
export const Phone: React.FC<{ pos: V3; rot?: V3; screen?: string; on?: boolean }> = ({ pos, rot = [-Math.PI / 2, 0, 0], screen = '#9fd0ff', on = true }) => (
  <group position={pos} rotation={rot}>
    <Box pos={[0, 0, 0]} size={[0.075, 0.15, 0.008]} c="#1d1f26" r={0.3} />
    <mesh position={[0, 0, 0.0045]}>
      <planeGeometry args={[0.066, 0.138]} />
      <meshBasicMaterial color={on ? screen : '#0b0c10'} toneMapped={!on} />
    </mesh>
  </group>
);

/** A row of school lockers along x. */
export const Lockers: React.FC<{ pos: V3; n?: number; c?: string; rotY?: number }> = ({ pos, n = 8, c = '#3d6fb5', rotY = 0 }) => (
  <group position={pos} rotation={[0, THREE.MathUtils.degToRad(rotY), 0]}>
    {Array.from({ length: n }, (_, i) => (
      <group key={i} position={[i * 0.42, 0, 0]}>
        <Box pos={[0, 0.95, 0]} size={[0.4, 1.9, 0.45]} c={c} r={0.45} />
        {[0.55, 0.62, 0.69].map((y) => (
          <Box key={y} pos={[0, 1.6 + y - 0.62, 0.226]} size={[0.22, 0.015, 0.005]} c="#24477a" cast={false} />
        ))}
        <Box pos={[0.14, 1.0, 0.23]} size={[0.03, 0.12, 0.02]} c="#c8ccd2" r={0.3} />
      </group>
    ))}
  </group>
);

/** A sofa facing +z. */
export const Sofa: React.FC<{ pos: V3; c?: string; rotY?: number }> = ({ pos, c = '#6b5d8f', rotY = 0 }) => (
  <group position={pos} rotation={[0, THREE.MathUtils.degToRad(rotY), 0]}>
    <Box pos={[0, 0.25, 0]} size={[1.9, 0.4, 0.85]} c={c} />
    <Box pos={[0, 0.65, -0.35]} size={[1.9, 0.55, 0.2]} c={c} />
    <Box pos={[-0.88, 0.5, 0]} size={[0.16, 0.35, 0.85]} c={c} />
    <Box pos={[0.88, 0.5, 0]} size={[0.16, 0.35, 0.85]} c={c} />
    <Box pos={[-0.42, 0.5, 0.03]} size={[0.8, 0.12, 0.7]} c={c} r={0.95} />
    <Box pos={[0.42, 0.5, 0.03]} size={[0.8, 0.12, 0.7]} c={c} r={0.95} />
  </group>
);

/** A framed picture on a wall. */
export const Frame: React.FC<{ pos: V3; size?: [number, number]; c?: string; art?: string }> = ({ pos, size = [0.5, 0.4], c = '#3b2f2a', art = '#e9c46a' }) => (
  <group position={pos}>
    <Box pos={[0, 0, 0]} size={[size[0], size[1], 0.03]} c={c} />
    <mesh position={[0, 0, 0.016]}>
      <planeGeometry args={[size[0] * 0.82, size[1] * 0.8]} />
      <meshStandardMaterial color={art} roughness={0.9} />
    </mesh>
  </group>
);

/** Dust in a light beam: drifting specks, a pure function of the frame. */
export const Dust: React.FC<{ f: number; center: V3; size?: V3; n?: number }> = ({ f, center, size = [1.6, 1.6, 1.2], n = 40 }) => (
  <group position={center}>
    {Array.from({ length: n }, (_, i) => {
      const r1 = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1;
      const r2 = Math.abs(Math.sin(i * 78.233) * 12345.678) % 1;
      const r3 = Math.abs(Math.sin(i * 39.425) * 24634.634) % 1;
      const x = (r1 - 0.5) * size[0] + Math.sin(f / 60 + i) * 0.05;
      const y = (((r2 + f / 900) % 1) - 0.5) * size[1];
      const z = (r3 - 0.5) * size[2];
      return (
        <mesh key={i} position={[x, y, z]}>
          <sphereGeometry args={[0.006, 6, 6]} />
          <meshBasicMaterial color="#fff2d0" transparent opacity={0.55} toneMapped={false} />
        </mesh>
      );
    })}
  </group>
);

const haloTex = (() => {
  let t: THREE.CanvasTexture | null = null;
  return () => {
    if (t) return t;
    const c = document.createElement('canvas');
    c.width = c.height = 256;
    const g = c.getContext('2d') as CanvasRenderingContext2D;
    const grd = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    grd.addColorStop(0, 'rgba(255,255,255,1)');
    grd.addColorStop(0.25, 'rgba(255,255,255,0.45)');
    grd.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = grd;
    g.fillRect(0, 0, 256, 256);
    t = new THREE.CanvasTexture(c);
    return t;
  };
})();

/** A soft glow around a light source (lamp bulb, window, screen): the bloom, as a camera-facing sprite. */
export const Halo: React.FC<{ pos: V3; size?: number; color?: string; o?: number }> = ({ pos, size = 1, color = '#ffd9a0', o = 0.6 }) => (
  <sprite position={pos} scale={[size, size, 1]} renderOrder={5}>
    <spriteMaterial map={haloTex()} color={color} transparent opacity={o} blending={THREE.AdditiveBlending} depthWrite={false} toneMapped={false} />
  </sprite>
);
