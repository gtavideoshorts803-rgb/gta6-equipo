// Mesa de madera con tapete de corte verde, regla, cúter, lápiz, botes de pintura y tornillos.
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { texMadera, texTapete, texCartulina, texTablero, PALETA } from '../lib/texturas';
import { generador } from '../lib/azar';

export const Regla: React.FC<{ pos: [number, number, number]; giro?: number; largo?: number }> = ({ pos, giro = 0, largo = 12 }) => {
  const tex = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 1024;
    c.height = 64;
    const x = c.getContext('2d')!;
    x.fillStyle = '#E9DFC6';
    x.fillRect(0, 0, 1024, 64);
    x.fillStyle = '#2B2420';
    for (let i = 0; i <= 120; i++) {
      const l = i % 10 === 0 ? 26 : i % 5 === 0 ? 18 : 10;
      x.fillRect(4 + i * 8.45, 0, 1.6, l);
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }, []);
  return (
    <mesh position={pos} rotation={[0, giro, 0]} castShadow receiveShadow>
      <boxGeometry args={[largo, 0.05, 0.9]} />
      <meshStandardMaterial map={tex} roughness={0.45} metalness={0.05} />
    </mesh>
  );
};

const Cuter: React.FC<{ pos: [number, number, number]; giro?: number }> = ({ pos, giro = 0 }) => (
  <group position={pos} rotation={[0, giro, 0]}>
    <mesh castShadow position={[0, 0.18, 0]}>
      <boxGeometry args={[4, 0.36, 0.7]} />
      <meshPhysicalMaterial color={PALETA.mostaza} roughness={0.35} clearcoat={0.6} />
    </mesh>
    <mesh castShadow position={[2.4, 0.16, 0]}>
      <boxGeometry args={[1, 0.06, 0.5]} />
      <meshStandardMaterial color="#c9ccd0" metalness={0.9} roughness={0.25} />
    </mesh>
    <mesh castShadow position={[0.8, 0.38, 0]}>
      <boxGeometry args={[0.6, 0.1, 0.4]} />
      <meshStandardMaterial color="#3b3b3b" roughness={0.6} />
    </mesh>
  </group>
);

const Lapiz: React.FC<{ pos: [number, number, number]; giro?: number }> = ({ pos, giro = 0 }) => (
  <group position={pos} rotation={[0, giro, Math.PI / 2]}>
    <mesh castShadow>
      <cylinderGeometry args={[0.18, 0.18, 6, 6]} />
      <meshStandardMaterial color="#E8B04A" roughness={0.5} />
    </mesh>
    <mesh castShadow position={[0, 3.35, 0]}>
      <coneGeometry args={[0.18, 0.7, 6]} />
      <meshStandardMaterial color="#e3c9a0" roughness={0.8} />
    </mesh>
    <mesh position={[0, 3.62, 0]}>
      <coneGeometry args={[0.05, 0.16, 6]} />
      <meshStandardMaterial color="#333" roughness={0.4} />
    </mesh>
    <mesh castShadow position={[0, -3.15, 0]}>
      <cylinderGeometry args={[0.19, 0.19, 0.4, 12]} />
      <meshStandardMaterial color="#F0785A" roughness={0.6} />
    </mesh>
  </group>
);

const Bote: React.FC<{ pos: [number, number, number]; color: string }> = ({ pos, color }) => (
  <group position={pos}>
    <mesh castShadow receiveShadow position={[0, 0.9, 0]}>
      <cylinderGeometry args={[0.85, 0.85, 1.8, 28]} />
      <meshPhysicalMaterial color="#e8e2d6" roughness={0.15} transmission={0} clearcoat={0.8} />
    </mesh>
    <mesh castShadow position={[0, 1.9, 0]}>
      <cylinderGeometry args={[0.88, 0.88, 0.25, 28]} />
      <meshStandardMaterial color={color} roughness={0.4} />
    </mesh>
    <mesh position={[0, 0.7, 0]}>
      <cylinderGeometry args={[0.86, 0.86, 1.1, 28, 1, true]} />
      <meshStandardMaterial color={color} roughness={0.5} />
    </mesh>
  </group>
);

const Tornillos: React.FC<{ centro: [number, number]; n?: number }> = ({ centro, n = 7 }) => {
  const r = generador(`tornillos-${centro.join(',')}`);
  return (
    <group>
      {Array.from({ length: n }, (_, i) => {
        const x = centro[0] + (r() - 0.5) * 2.4;
        const z = centro[1] + (r() - 0.5) * 2.4;
        return (
          <group key={i} position={[x, 0.08, z]} rotation={[0, r() * Math.PI, Math.PI / 2]}>
            <mesh castShadow>
              <cylinderGeometry args={[0.06, 0.06, 0.8, 8]} />
              <meshStandardMaterial color="#b9b9b5" metalness={0.95} roughness={0.3} />
            </mesh>
            <mesh castShadow position={[0, 0.42, 0]}>
              <cylinderGeometry args={[0.16, 0.16, 0.08, 12]} />
              <meshStandardMaterial color="#c9c9c5" metalness={0.95} roughness={0.28} />
            </mesh>
          </group>
        );
      })}
    </group>
  );
};

export const Mesa: React.FC<{ tapete?: boolean; utiles?: boolean }> = ({ tapete = true, utiles = true }) => {
  const madera = texMadera();
  const tap = texTapete();
  const mad = useMemo(() => {
    const t = madera.clone();
    t.repeat.set(3, 3);
    t.needsUpdate = true;
    return t;
  }, [madera]);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]} receiveShadow>
        <planeGeometry args={[90, 90]} />
        <meshStandardMaterial map={mad} roughness={0.62} color="#ffffff" />
      </mesh>
      {tapete ? (
        <mesh rotation={[-Math.PI / 2, 0, 0.04]} position={[0, -0.005, 0]} receiveShadow>
          <planeGeometry args={[26, 26]} />
          <meshStandardMaterial map={tap} roughness={0.85} />
        </mesh>
      ) : null}
      {utiles ? (
        <>
          <Regla pos={[2, 0.025, 11.8]} giro={0.04} largo={16} />
          <Cuter pos={[-11.5, 0, 9]} giro={0.6} />
          <Lapiz pos={[12, 0.18, 7]} giro={-0.9} />
          <Bote pos={[-13, 0, -9]} color={PALETA.coral} />
          <Bote pos={[-10.6, 0, -11.5]} color={PALETA.turquesa} />
          <Bote pos={[13.5, 0, -10]} color={PALETA.mostaza} />
          <Tornillos centro={[11, 11]} />
          <mesh rotation={[-Math.PI / 2, 0, 0.3]} position={[-9, 0.01, 12.5]} receiveShadow>
            <planeGeometry args={[4, 3]} />
            <meshStandardMaterial map={texCartulina(PALETA.crema)} roughness={0.9} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};

// El taller alrededor de la mesa: pared de tablero perforado y foquitos cálidos (salen como bokeh).
export const Taller: React.FC = () => {
  const mat = useMemo(() => {
    const t = texTablero().clone();
    t.repeat.set(14, 4);
    t.needsUpdate = true;
    return new THREE.MeshStandardMaterial({ map: t, roughness: 0.9, side: THREE.BackSide });
  }, []);
  const foco = useMemo(() => new THREE.MeshBasicMaterial({ color: '#FFC27A' }), []);
  const estante = useMemo(() => new THREE.MeshStandardMaterial({ color: '#6b4a30', roughness: 0.8 }), []);
  const r = generador('taller');
  return (
    <group>
      <mesh position={[0, 12, 0]} material={mat}>
        <cylinderGeometry args={[40, 40, 30, 48, 1, true]} />
      </mesh>
      {Array.from({ length: 30 }, (_, i) => {
        const a = (i / 30) * Math.PI * 2 + r() * 0.1;
        const y = 9 + Math.sin(i * 1.7) * 1.6 + r() * 1.5;
        return (
          <mesh key={i} position={[Math.cos(a) * 38.5, y, Math.sin(a) * 38.5]} material={foco}>
            <sphereGeometry args={[0.28, 10, 8]} />
          </mesh>
        );
      })}
      {Array.from({ length: 8 }, (_, i) => {
        const a = (i / 8) * Math.PI * 2 + 0.3;
        return (
          <group key={i} position={[Math.cos(a) * 37.5, 5 + (i % 3), Math.sin(a) * 37.5]} rotation={[0, -a + Math.PI / 2, 0]}>
            <mesh material={estante}>
              <boxGeometry args={[7, 0.25, 1.6]} />
            </mesh>
            {[-2.4, -0.8, 1.2, 2.6].map((x, k) => (
              <mesh key={k} position={[x, 0.9, 0]} material={estante}>
                <boxGeometry args={[0.9 + (k % 2) * 0.6, 1.6 + k * 0.3, 1]} />
              </mesh>
            ))}
          </group>
        );
      })}
    </group>
  );
};
