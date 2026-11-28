import React from 'react';
import { useLoader } from '@react-three/fiber';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { staticFile } from 'remotion';
import type { V3 } from './stage';

// A mesh made in Blender (cloth, organic shapes the simple-shape kit can't do), exported as GLB into
// public/models/ and placed in a 3D shot. The studio still owns the light, camera and tags. ThreeCanvas wraps
// its children in Suspense, so the frame waits until the file has loaded.

export const Model: React.FC<{ file: string; pos?: V3; rot?: V3; scale?: number; shadows?: boolean }> = ({ file, pos = [0, 0, 0], rot = [0, 0, 0], scale = 1, shadows = true }) => {
  const gltf = useLoader(GLTFLoader, staticFile(file));
  const scene = React.useMemo(() => {
    const s = gltf.scene.clone(true);
    s.traverse((o) => {
      o.castShadow = shadows;
      o.receiveShadow = shadows;
    });
    return s;
  }, [gltf, shadows]);
  return <primitive object={scene} position={pos} rotation={rot} scale={[scale, scale, scale]} />;
};
