// El taller: lienzo 3D, cámara macro, luz de lámpara cálida, relleno frío, mesa y desenfoque.
import React, { useLayoutEffect, useMemo } from 'react';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { EffectComposer, DepthOfField, BrightnessContrast, HueSaturation } from '@react-three/postprocessing';
import { useVideoConfig } from 'remotion';
import * as THREE from 'three';
import { Mesa, Taller } from './Mesa';

export type Camara = { pos: number[]; mira: number[]; fov?: number; foco?: number; rango?: number; bokeh?: number };

const CamaraMacro: React.FC<{ c: Camara }> = ({ c }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    const cam = camera as THREE.PerspectiveCamera;
    cam.position.set(c.pos[0], c.pos[1], c.pos[2]);
    cam.up.set(0, 1, 0);
    cam.lookAt(c.mira[0], c.mira[1], c.mira[2]);
    cam.fov = c.fov ?? 32;
    cam.near = 0.05;
    cam.far = 120;
    cam.updateProjectionMatrix();
  });
  return null;
};

// Lámpara de escritorio arriba a la izquierda (cálida) y relleno frío suave.
export const Luces: React.FC<{ lampara?: number[]; intensidad?: number; mira?: number[] }> = ({
  lampara = [-7, 11, 6],
  intensidad = 1,
  mira = [0, 0, -1],
}) => {
  const objetivo = useMemo(() => {
    const o = new THREE.Object3D();
    o.position.set(mira[0], mira[1], mira[2]);
    return o;
  }, [mira[0], mira[1], mira[2]]);
  return (
    <>
      <primitive object={objetivo} />
      <spotLight
        position={lampara as [number, number, number]}
        target={objetivo}
        color="#FFD9A8"
        intensity={900 * intensidad}
        angle={0.62}
        penumbra={0.85}
        decay={2}
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
        shadow-radius={6}
      />
      <hemisphereLight args={['#C9DCF2', '#5A4636', 1.1 * intensidad]} />
      <directionalLight position={[6, 4, -5]} color="#A8C4E8" intensity={0.6 * intensidad} />
    </>
  );
};

export const Mundo: React.FC<{
  camara: Camara;
  children: React.ReactNode;
  mesa?: boolean;
  lampara?: number[];
  objetivo?: number[];
  luz?: number;
  fondo?: string;
}> = ({ camara, children, mesa = true, lampara, objetivo, luz = 1, fondo = '#1d1713' }) => {
  const { width, height } = useVideoConfig();
  const dx = camara.pos[0] - camara.mira[0];
  const dy = camara.pos[1] - camara.mira[1];
  const dz = camara.pos[2] - camara.mira[2];
  const foco = camara.foco ?? Math.sqrt(dx * dx + dy * dy + dz * dz);
  const escala = width / 1080; // el desenfoque se ve igual en el borrador chico
  return (
    <ThreeCanvas
      width={width}
      height={height}
      shadows="soft"
      dpr={1}
      gl={{ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }}
      onCreated={({ gl }) => {
        gl.toneMapping = THREE.ACESFilmicToneMapping;
        gl.toneMappingExposure = 1.3;
        gl.outputColorSpace = THREE.SRGBColorSpace;
      }}
      style={{ background: fondo }}
    >
      <color attach="background" args={[fondo]} />
      <fog attach="fog" args={[fondo, 30, 95]} />
      <CamaraMacro c={camara} />
      <Luces lampara={lampara} intensidad={luz} mira={objetivo} />
      {mesa ? <Mesa /> : null}
      <Taller />
      {children}
      <EffectComposer multisampling={4}>
        {/* el foco se cambia en vivo (focusDistance/focusRange); con worldFocus* se rehace el efecto en cada cuadro */}
        <DepthOfField
          focusDistance={foco}
          focusRange={camara.rango ?? foco * 0.14}
          bokehScale={(camara.bokeh ?? 5) * escala}
          resolutionScale={0.5}
        />
        <HueSaturation saturation={0.04} />
        <BrightnessContrast contrast={0.06} />
      </EffectComposer>
    </ThreeCanvas>
  );
};
