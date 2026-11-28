import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import * as THREE from 'three';

// Bài thử 3D (không phải tập phim): một cảnh phòng dựng hoàn toàn từ khối cơ bản bằng Three.js trong Remotion,
// để đo tốc độ render trên máy và thử kiểu hình 3D "khối cơ bản + HUD". Mọi chuyển động là hàm của frame.

const C = {
  wall: '#e9dcc6',
  wallSide: '#d9c7a8',
  floor: '#b07a4f',
  skin: '#20202a',
  hoodie: '#f2c230',
  beanie: '#2f6fe0',
  pants: '#2c3446',
  table: '#7b5236',
  lampShade: '#f4efe4',
  sky: '#9fd3f2',
};

function Box(props: { pos: [number, number, number]; size: [number, number, number]; color: string; emissive?: string; e?: number }) {
  return (
    <mesh position={props.pos} castShadow receiveShadow>
      <boxGeometry args={props.size} />
      <meshStandardMaterial color={props.color} roughness={0.85} emissive={props.emissive ?? '#000'} emissiveIntensity={props.e ?? 0} />
    </mesh>
  );
}

function Limb(props: { from: [number, number, number]; to: [number, number, number]; r: number; color: string }) {
  const a = new THREE.Vector3(...props.from);
  const b = new THREE.Vector3(...props.to);
  const mid = a.clone().add(b).multiplyScalar(0.5);
  const len = a.distanceTo(b);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
  return (
    <mesh position={mid} quaternion={q} castShadow>
      <capsuleGeometry args={[props.r, Math.max(0.001, len - 2 * props.r), 6, 16]} />
      <meshStandardMaterial color={props.color} roughness={0.7} />
    </mesh>
  );
}

function Character({ frame }: { frame: number }) {
  // Thở nhẹ, chớp mắt ở frame 70–74, quay đầu nhìn về phía cửa sổ từ frame 40.
  const breathe = 1 + Math.sin(frame / 14) * 0.012;
  const blink = frame >= 70 && frame <= 74 ? 0.15 : 1;
  const headTurn = interpolate(frame, [40, 58], [0, -0.45], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.3, 0, 0.2, 1.06) });
  const wave = interpolate(frame, [80, 92, 104, 116], [0, 1, 0.6, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const handY = 1.0 + wave * 0.75;
  return (
    <group position={[0.2, 0, 0.6]}>
      {/* chân */}
      <Limb from={[-0.17, 0.05, 0]} to={[-0.17, 0.85, 0]} r={0.11} color={C.pants} />
      <Limb from={[0.17, 0.05, 0]} to={[0.17, 0.85, 0]} r={0.11} color={C.pants} />
      <mesh position={[-0.17, 0.05, 0.08]} castShadow><boxGeometry args={[0.24, 0.1, 0.36]} /><meshStandardMaterial color="#f5f5f5" /></mesh>
      <mesh position={[0.17, 0.05, 0.08]} castShadow><boxGeometry args={[0.24, 0.1, 0.36]} /><meshStandardMaterial color="#f5f5f5" /></mesh>
      {/* thân áo hoodie */}
      <group scale={[1, breathe, 1]} position={[0, 0.85, 0]}>
        <mesh position={[0, 0.45, 0]} castShadow>
          <capsuleGeometry args={[0.34, 0.5, 8, 24]} />
          <meshStandardMaterial color={C.hoodie} roughness={0.8} />
        </mesh>
        <mesh position={[0, 0.85, -0.12]} rotation={[0.3, 0, 0]} castShadow>
          <torusGeometry args={[0.26, 0.09, 12, 24]} />
          <meshStandardMaterial color={C.hoodie} roughness={0.8} />
        </mesh>
      </group>
      {/* tay: tay trái buông, tay phải vẫy */}
      <Limb from={[-0.38, 1.6, 0]} to={[-0.48, 0.95, 0.05]} r={0.09} color={C.hoodie} />
      <mesh position={[-0.49, 0.9, 0.06]} castShadow><sphereGeometry args={[0.1, 20, 20]} /><meshStandardMaterial color={C.skin} /></mesh>
      <Limb from={[0.38, 1.6, 0]} to={[0.55 + wave * 0.1, handY, 0.1]} r={0.09} color={C.hoodie} />
      <mesh position={[0.56 + wave * 0.1, handY - 0.05, 0.11]} castShadow><sphereGeometry args={[0.1, 20, 20]} /><meshStandardMaterial color={C.skin} /></mesh>
      {/* đầu */}
      <group position={[0, 2.15, 0]} rotation={[0, headTurn, 0]}>
        <mesh castShadow>
          <sphereGeometry args={[0.46, 48, 48]} />
          <meshStandardMaterial color={C.skin} roughness={0.35} />
        </mesh>
        {/* mắt: hình phẳng trắng dán lên mặt cầu, chớp bằng co trục Y */}
        {[-0.15, 0.15].map((x) => (
          <mesh key={x} position={[x, 0.04, 0.43]} scale={[1, blink, 1]}>
            <circleGeometry args={[0.075, 32]} />
            <meshBasicMaterial color="#fbf7ee" />
          </mesh>
        ))}
        <mesh position={[0, -0.16, 0.44]}>
          <planeGeometry args={[0.12, 0.025]} />
          <meshBasicMaterial color="#fbf7ee" />
        </mesh>
        {/* mũ len */}
        <mesh position={[0, 0.16, 0]} castShadow>
          <sphereGeometry args={[0.49, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2]} />
          <meshStandardMaterial color={C.beanie} roughness={0.9} />
        </mesh>
        <mesh position={[0, 0.17, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <torusGeometry args={[0.47, 0.08, 16, 48]} />
          <meshStandardMaterial color={C.beanie} roughness={0.9} />
        </mesh>
      </group>
    </group>
  );
}

function Room({ frame }: { frame: number }) {
  const lampSwing = Math.sin(frame / 22) * 0.04;
  return (
    <group>
      {/* sàn, tường sau có cửa sổ, tường trái */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[14, 12]} /><meshStandardMaterial color={C.floor} roughness={0.9} /></mesh>
      <Box pos={[-3.2, 2.2, -2.6]} size={[3.6, 4.4, 0.2]} color={C.wall} />
      <Box pos={[3.2, 2.2, -2.6]} size={[3.6, 4.4, 0.2]} color={C.wall} />
      <Box pos={[0, 0.55, -2.6]} size={[2.8, 1.1, 0.2]} color={C.wall} />
      <Box pos={[0, 3.85, -2.6]} size={[2.8, 1.1, 0.2]} color={C.wall} />
      <mesh position={[0, 2.2, -2.75]}><planeGeometry args={[2.8, 2.2]} /><meshBasicMaterial color={C.sky} /></mesh>
      <Box pos={[0, 2.2, -2.55]} size={[0.06, 2.2, 0.08]} color="#ffffff" />
      <Box pos={[-5, 2.2, 0.5]} size={[0.2, 4.4, 6.4]} color={C.wallSide} />
      {/* bàn, cốc, cây */}
      <Box pos={[-2.3, 0.75, -0.6]} size={[1.8, 0.1, 1.0]} color={C.table} />
      {[[-3.1, -1.0], [-1.5, -1.0], [-3.1, -0.2], [-1.5, -0.2]].map(([x, z]) => (
        <Box key={`${x}${z}`} pos={[x, 0.36, z]} size={[0.08, 0.72, 0.08]} color={C.table} />
      ))}
      <mesh position={[-1.9, 0.92, -0.5]} castShadow><cylinderGeometry args={[0.1, 0.09, 0.22, 24]} /><meshStandardMaterial color="#e2533b" /></mesh>
      <mesh position={[3.4, 0.35, -1.6]} castShadow><cylinderGeometry args={[0.28, 0.22, 0.7, 20]} /><meshStandardMaterial color="#c8643c" /></mesh>
      {[[3.4, 1.15, -1.6, 0.45], [3.15, 1.45, -1.5, 0.32], [3.65, 1.5, -1.7, 0.3]].map(([x, y, z, r]) => (
        <mesh key={`${x}${y}`} position={[x, y, z]} castShadow><sphereGeometry args={[r, 20, 20]} /><meshStandardMaterial color="#4f8f4a" roughness={0.9} /></mesh>
      ))}
      {/* đèn treo đung đưa nhẹ: nguồn sáng ấm nhìn thấy được */}
      <group position={[-2.3, 4.4, -0.6]} rotation={[0, 0, lampSwing]}>
        <mesh position={[0, -0.5, 0]}><cylinderGeometry args={[0.01, 0.01, 1, 6]} /><meshBasicMaterial color="#333" /></mesh>
        <mesh position={[0, -1.1, 0]}><coneGeometry args={[0.35, 0.3, 32, 1, true]} /><meshStandardMaterial color={C.lampShade} side={THREE.DoubleSide} /></mesh>
        <mesh position={[0, -1.2, 0]}><sphereGeometry args={[0.09, 16, 16]} /><meshBasicMaterial color="#fff3c4" /></mesh>
        <pointLight position={[0, -1.3, 0]} intensity={6} distance={6} color="#ffcf87" />
      </group>
    </group>
  );
}

function CameraRig({ frame, total }: { frame: number; total: number }) {
  const { camera } = useThree();
  const t = interpolate(frame, [0, total], [0, 1], { easing: Easing.inOut(Easing.cubic) });
  camera.position.set(interpolate(t, [0, 1], [1.6, 0.6]), interpolate(t, [0, 1], [2.6, 2.3]), interpolate(t, [0, 1], [7.2, 5.6]));
  camera.lookAt(0, 1.6, 0);
  return null;
}

export const Test3D: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const cardIn = interpolate(frame, [18, 30], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.4)) });
  return (
    <AbsoluteFill style={{ backgroundColor: '#1b1b22' }}>
      <ThreeCanvas
        width={width}
        height={height}
        shadows
        camera={{ fov: 38, near: 0.1, far: 60 }}
        gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }}
        onCreated={({ gl }) => { gl.shadowMap.type = THREE.PCFSoftShadowMap; }}
      >
        <CameraRig frame={frame} total={durationInFrames} />
        <color attach="background" args={['#1b1b22']} />
        <hemisphereLight args={['#fff4e0', '#5a3c28', 0.9]} />
        {/* nắng chiều xuyên cửa sổ: nguồn sáng chính, đổ bóng mềm */}
        <directionalLight
          position={[1.5, 5, -6]}
          intensity={2.4}
          color="#ffd9a0"
          castShadow
          shadow-mapSize={[2048, 2048]}
          shadow-camera-left={-6}
          shadow-camera-right={6}
          shadow-camera-top={6}
          shadow-camera-bottom={-6}
          shadow-radius={6}
          shadow-bias={-0.0004}
        />
        <directionalLight position={[4, 4, 6]} intensity={0.55} color="#cfe0ff" />
        <Room frame={frame} />
        <Character frame={frame} />
      </ThreeCanvas>
      {/* HUD kiểu thẻ tên, dựng bằng HTML trên cùng một lần render */}
      <div style={{
        position: 'absolute', left: 120, top: 110, padding: '18px 26px', borderRadius: 16,
        background: 'rgba(20,22,30,0.82)', color: '#fff', fontFamily: 'Be Vietnam Pro, sans-serif',
        transform: `scale(${cardIn})`, transformOrigin: 'left top', boxShadow: '0 10px 30px rgba(0,0,0,0.35)',
      }}>
        <div style={{ fontSize: 44, fontWeight: 800, letterSpacing: 1 }}>MINH</div>
        <div style={{ fontSize: 24, opacity: 0.75, marginTop: 4 }}>17 tuổi · chiều cao 168 cm</div>
      </div>
    </AbsoluteFill>
  );
};
