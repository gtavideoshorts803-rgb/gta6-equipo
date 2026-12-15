// Trenecito de madera de juguete y sus vías.
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { texMadera, PALETA } from '../lib/texturas';
import { matPlastico } from './materiales';

type V3 = [number, number, number];

const cache = new Map<string, THREE.Material>();
const madera = (tono: string) => {
  if (!cache.has(tono)) {
    const t = texMadera(true).clone();
    t.repeat.set(0.6, 0.6);
    t.needsUpdate = true;
    cache.set(tono, new THREE.MeshStandardMaterial({ map: t, color: tono, roughness: 0.55 }));
  }
  return cache.get(tono)!;
};
const pintada = (c: string) => {
  if (!cache.has(`p-${c}`)) cache.set(`p-${c}`, new THREE.MeshPhysicalMaterial({ color: c, roughness: 0.42, clearcoat: 0.4 }));
  return cache.get(`p-${c}`)!;
};

export const LARGO_VIA = 2.4;

// Tramo de vía de madera: tabla clara con dos ranuras y su conector.
export const Via: React.FC<{ pos?: V3; giro?: number; largo?: number }> = ({ pos = [0, 0, 0], giro = 0, largo = LARGO_VIA }) => {
  const clara = madera('#ffffff');
  const ranura = useMemo(() => new THREE.MeshStandardMaterial({ color: '#7a5634', roughness: 0.8 }), []);
  return (
    <group position={pos} rotation={[0, giro, 0]}>
      <mesh position={[0, 0.05, 0]} castShadow receiveShadow material={clara}>
        <boxGeometry args={[largo - 0.04, 0.1, 0.62]} />
      </mesh>
      {[-0.14, 0.14].map((z) => (
        <mesh key={z} position={[0, 0.101, z]} rotation={[-Math.PI / 2, 0, 0]} material={ranura}>
          <planeGeometry args={[largo - 0.06, 0.05]} />
        </mesh>
      ))}
      <mesh position={[largo / 2 + 0.06, 0.05, 0]} castShadow material={clara}>
        <cylinderGeometry args={[0.07, 0.07, 0.1, 14]} />
      </mesh>
    </group>
  );
};

const Ruedas: React.FC<{ largo: number; color?: string }> = ({ largo, color = PALETA.mostaza }) => (
  <>
    {[-largo * 0.32, largo * 0.32].map((x) =>
      [-0.2, 0.2].map((z) => (
        <mesh key={`${x}${z}`} position={[x, 0.13, z]} rotation={[Math.PI / 2, 0, 0]} castShadow material={pintada(color)}>
          <cylinderGeometry args={[0.12, 0.12, 0.06, 18]} />
        </mesh>
      )),
    )}
  </>
);

export const Locomotora: React.FC<{ pos?: V3 }> = ({ pos = [0, 0, 0] }) => (
  <group position={pos}>
    <mesh position={[0, 0.26, 0]} castShadow receiveShadow material={madera('#ffffff')}>
      <boxGeometry args={[0.95, 0.16, 0.4]} />
    </mesh>
    <mesh position={[0.15, 0.48, 0]} rotation={[0, 0, Math.PI / 2]} castShadow material={pintada(PALETA.coral)}>
      <cylinderGeometry args={[0.17, 0.17, 0.62, 20]} />
    </mesh>
    <mesh position={[-0.28, 0.56, 0]} castShadow material={pintada(PALETA.turquesa)}>
      <boxGeometry args={[0.34, 0.44, 0.42]} />
    </mesh>
    <mesh position={[-0.28, 0.81, 0]} castShadow material={madera('#E2C59A')}>
      <boxGeometry args={[0.42, 0.06, 0.48]} />
    </mesh>
    <mesh position={[0.34, 0.74, 0]} castShadow material={pintada(PALETA.mostaza)}>
      <cylinderGeometry args={[0.06, 0.08, 0.22, 14]} />
    </mesh>
    <Ruedas largo={0.95} />
  </group>
);

export const Vagon: React.FC<{ pos?: V3; color?: string; carga?: boolean }> = ({ pos = [0, 0, 0], color = PALETA.turquesa, carga = true }) => (
  <group position={pos}>
    <mesh position={[0, 0.26, 0]} castShadow receiveShadow material={madera('#ffffff')}>
      <boxGeometry args={[0.7, 0.16, 0.4]} />
    </mesh>
    {carga ? (
      <>
        <mesh position={[-0.13, 0.46, 0]} castShadow material={pintada(color)}>
          <boxGeometry args={[0.26, 0.24, 0.3]} />
        </mesh>
        <mesh position={[0.15, 0.43, 0.02]} rotation={[0, 0.3, 0]} castShadow material={pintada(PALETA.crema)}>
          <boxGeometry args={[0.2, 0.18, 0.2]} />
        </mesh>
      </>
    ) : null}
    <Ruedas largo={0.7} color={PALETA.coral} />
  </group>
);

export const Tren: React.FC<{ pos?: V3; figurita?: React.ReactNode }> = ({ pos = [0, 0, 0], figurita }) => (
  <group position={pos}>
    <Locomotora pos={[0, 0.02, 0]} />
    <Vagon pos={[-0.9, 0.02, 0]} color={PALETA.turquesa} carga={!figurita} />
    {figurita ? <group position={[-0.9, 0.36, 0]}>{figurita}</group> : null}
    <Vagon pos={[-1.68, 0.02, 0]} color={PALETA.mostaza} />
    {[-0.47, -1.27].map((x) => (
      <mesh key={x} position={[x, 0.26, 0]} castShadow material={matPlastico('#2b2420')}>
        <boxGeometry args={[0.14, 0.05, 0.08]} />
      </mesh>
    ))}
  </group>
);
export const LARGO_TREN = 2.15; // del frente de la locomotora al final del último vagón
