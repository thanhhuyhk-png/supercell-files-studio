import React from 'react';
import * as THREE from 'three';
import { Box } from './sets';
import type { V3 } from './stage';

// Story props for the everyday world: the kept plate under its lid, the spotless pot, a step stool and the top
// shelf, a canteen table with fries, a bicycle, a coat. Simple shapes, readable at a glance.

/** A plate kept for someone, under a dome lid; lift (0..1) raises the lid. */
export const CoveredPlate: React.FC<{ pos: V3; lift?: number; food?: string }> = ({ pos, lift = 0, food = '#e8b04a' }) => (
  <group position={pos}>
    <mesh position={[0, 0.008, 0]} castShadow receiveShadow>
      <cylinderGeometry args={[0.15, 0.12, 0.016, 32]} />
      <meshStandardMaterial color="#f4f1ea" roughness={0.3} />
    </mesh>
    <mesh position={[0, 0.03, 0]} scale={[1, 0.45, 1]}>
      <sphereGeometry args={[0.09, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2]} />
      <meshStandardMaterial color={food} roughness={0.7} />
    </mesh>
    <group position={[0, 0.012 + lift * 0.25, lift * -0.05]} rotation={[-lift * 0.5, 0, 0]}>
      <mesh castShadow>
        <sphereGeometry args={[0.14, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2]} />
        <meshStandardMaterial color="#c9d2d8" roughness={0.18} metalness={0.6} side={THREE.DoubleSide} />
      </mesh>
      <mesh position={[0, 0.145, 0]}>
        <sphereGeometry args={[0.018, 12, 10]} />
        <meshStandardMaterial color="#8d969c" roughness={0.3} metalness={0.6} />
      </mesh>
    </group>
  </group>
);

/** A cooking pot, empty and spotless: its shine is the evidence. */
export const Pot: React.FC<{ pos: V3; c?: string }> = ({ pos, c = '#b9c2c8' }) => (
  <group position={pos}>
    <mesh position={[0, 0.09, 0]} castShadow>
      <cylinderGeometry args={[0.13, 0.12, 0.18, 32, 1, true]} />
      <meshStandardMaterial color={c} roughness={0.15} metalness={0.75} side={THREE.DoubleSide} />
    </mesh>
    <mesh position={[0, 0.003, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <circleGeometry args={[0.12, 32]} />
      <meshStandardMaterial color="#dfe6ea" roughness={0.1} metalness={0.8} />
    </mesh>
    {[-1, 1].map((s) => (
      <mesh key={s} position={[s * 0.15, 0.15, 0]} rotation={[0, 0, Math.PI / 2]}>
        <torusGeometry args={[0.025, 0.007, 6, 12]} />
        <meshStandardMaterial color="#2a2a2e" />
      </mesh>
    ))}
  </group>
);

/** A step stool. */
export const Stool: React.FC<{ pos: V3; c?: string }> = ({ pos, c = '#d9a441' }) => (
  <group position={pos}>
    <Box pos={[0, 0.3, 0]} size={[0.4, 0.05, 0.32]} c={c} r={0.6} />
    <Box pos={[0, 0.15, 0.1]} size={[0.38, 0.04, 0.12]} c={c} r={0.6} />
    {[[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sz]) => (
      <Box key={`${sx}${sz}`} pos={[sx * 0.17, 0.15, sz * 0.13]} size={[0.035, 0.3, 0.035]} c={c} r={0.6} />
    ))}
  </group>
);

/** A wall shelf with jars. */
export const Shelf: React.FC<{ pos: V3; len?: number }> = ({ pos, len = 1.2 }) => (
  <group position={pos}>
    <Box pos={[0, 0, 0]} size={[len, 0.04, 0.26]} c="#8a5a3a" />
    {['#e9c46a', '#f4a261', '#a8dadc', '#e76f51'].map((c, i) => (
      <mesh key={c} position={[-len / 2 + 0.18 + (i * (len - 0.36)) / 3, 0.1, 0]} castShadow>
        <cylinderGeometry args={[0.06, 0.06, 0.16, 16]} />
        <meshStandardMaterial color={c} roughness={0.4} />
      </mesh>
    ))}
  </group>
);

/** A canteen table with benches, trays and a box of fries on the left tray. */
export const LunchTable: React.FC<{ pos: V3; fries?: number }> = ({ pos, fries = 1 }) => (
  <group position={pos}>
    <Box pos={[0, 0.74, 0]} size={[2.2, 0.05, 0.8]} c="#e7e2d6" r={0.5} />
    <Box pos={[0, 0.37, 0]} size={[0.1, 0.74, 0.5]} c="#7a8088" />
    {[-0.62, 0.62].map((z) => (
      <Box key={z} pos={[0, 0.45, z]} size={[2.2, 0.05, 0.32]} c="#3d6fb5" r={0.5} />
    ))}
    {[-0.6, 0.6].map((x) => (
      <group key={x} position={[x, 0.77, 0.1]}>
        <Box pos={[0, 0, 0]} size={[0.44, 0.02, 0.32]} c="#c8463f" r={0.5} />
        {x < 0 ? (
          <group position={[0.1, 0.06, 0]}>
            <Box pos={[0, 0, 0]} size={[0.12, 0.1, 0.07]} c="#d93a2b" r={0.5} />
            {Array.from({ length: Math.round(7 * fries) }, (_, i) => (
              <Box key={i} pos={[-0.04 + i * 0.013, 0.08 + (i % 3) * 0.012, (i % 2) * 0.02 - 0.01]} size={[0.012, 0.09, 0.012]} c="#f2c14e" rot={[0, 0, (i - 3) * 0.08]} cast={false} />
            ))}
          </group>
        ) : null}
      </group>
    ))}
  </group>
);

/** A bicycle on its wheels, facing +x. */
export const Bike: React.FC<{ pos: V3; rotY?: number; c?: string }> = ({ pos, rotY = 0, c = '#2a9d8f' }) => (
  <group position={pos} rotation={[0, THREE.MathUtils.degToRad(rotY), 0]}>
    {[-0.52, 0.52].map((x) => (
      <mesh key={x} position={[x, 0.34, 0]} castShadow>
        <torusGeometry args={[0.32, 0.03, 10, 40]} />
        <meshStandardMaterial color="#1d1f26" roughness={0.7} />
      </mesh>
    ))}
    <Box pos={[0, 0.55, 0]} size={[1.0, 0.04, 0.04]} c={c} r={0.35} rot={[0, 0, 0.25]} />
    <Box pos={[-0.18, 0.5, 0]} size={[0.04, 0.42, 0.04]} c={c} r={0.35} rot={[0, 0, -0.35]} />
    <Box pos={[0.4, 0.72, 0]} size={[0.04, 0.4, 0.04]} c={c} r={0.35} rot={[0, 0, 0.3]} />
    <Box pos={[-0.25, 0.78, 0]} size={[0.22, 0.04, 0.1]} c="#1d1f26" r={0.6} />
    <Box pos={[0.48, 0.93, 0]} size={[0.04, 0.04, 0.46]} c="#1d1f26" r={0.4} />
  </group>
);

/** A coat laid over someone: a soft draped slab. */
export const Coat: React.FC<{ pos: V3; rot?: V3; c?: string }> = ({ pos, rot = [0, 0, 0], c = '#7a4e3a' }) => (
  <mesh position={pos} rotation={rot} castShadow>
    <boxGeometry args={[0.9, 0.06, 0.6]} />
    <meshStandardMaterial color={c} roughness={0.95} />
  </mesh>
);
