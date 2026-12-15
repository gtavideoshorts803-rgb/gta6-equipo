// Escena 6 · El disco: de la caja «PS5» sale una manguera que avienta un chorro de canicas;
// de la caja «PS4» sale un popote que suelta una canica de vez en cuando. En medio, «~×100».
import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { useCurrentFrame } from 'remotion';
import * as THREE from 'three';
import { Mundo } from '../componentes/Mundo';
import { Etiqueta, Pieza } from '../componentes/Piezas';
import { matCarton, matCartulina, matCanto } from '../componentes/materiales';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { PALETA } from '../lib/texturas';
import { generador } from '../lib/azar';
import { avance, camino, doses, temblor } from '../lib/movimiento';
import { enPalabra } from '../lib/tiempos';

const ID = 6;
type V3 = [number, number, number];
const R = 0.032; // radio de canica
const G = -0.006; // gravedad, por cuadro²

// PS5: manguera, charola grande
const B5: V3 = [-0.8, 0, -0.75];
const BOQUILLA: V3 = [-0.62, 1.25, 0.24];
const V5: V3 = [0.0, -0.01, 0.0165];
const T5: V3 = [-0.62, 0, 0.56];
const T5W = 0.86;
const T5D = 0.66;
const POR_CUADRO = 3.3;

// PS4: popote, vasito
const B4: V3 = [0.72, 0, -0.75];
const PUNTA: V3 = [0.62, 0.52, 0.02];
const VASO: V3 = [0.62, 0, 0.02];
const CADA = 33; // un popote suelta una canica cada 33 cuadros (unas 100 veces menos)

const COLORES = [PALETA.turquesa, PALETA.coral, PALETA.mostaza, PALETA.crema, '#5E8F4C'];
const geoCanica = new THREE.SphereGeometry(R, 14, 10);
const matCanica = new THREE.MeshPhysicalMaterial({ roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.05, metalness: 0 });

// Dónde está cada canica en el cuadro f (ya cayó y quedó en el montón, o va en el aire).
const canica = (i: number, t: number, origen: V3, v: V3, piso: number, centro: V3, w: number, d: number, n: number) => {
  const r = generador(`canica-${origen[0]}-${i}`);
  const jv: V3 = [v[0] + (r() - 0.5) * 0.004, v[1] + (r() - 0.5) * 0.003, v[2] + (r() - 0.5) * 0.004];
  // cuadro en que llega al piso de la charola
  const a = 0.5 * G;
  const b = jv[1];
  const c = origen[1] - piso;
  const tl = (-b - Math.sqrt(b * b - 4 * a * c)) / (2 * a);
  const lx = origen[0] + jv[0] * tl;
  const lz = origen[2] + jv[2] * tl;
  // lugar donde se queda: rueda un poco y se acomoda en el montón
  const rx = Math.max(centro[0] - w / 2 + R, Math.min(centro[0] + w / 2 - R, lx + (r() - 0.5) * 0.5));
  const rz = Math.max(centro[2] - d / 2 + R, Math.min(centro[2] + d / 2 - R, lz + (r() - 0.5) * 0.4));
  const dx = (rx - centro[0]) / (w / 2);
  const dz = (rz - centro[2]) / (d / 2);
  const monton = 0.28 * Math.pow(Math.min(1, i / n), 0.8) * Math.max(0, 1 - (dx * dx + dz * dz) * 0.7);
  const ry = piso + R + monton;
  if (t < tl) return { p: [origen[0] + jv[0] * t, origen[1] + jv[1] * t + a * t * t, origen[2] + jv[2] * t] as V3, color: COLORES[i % COLORES.length] };
  const k = Math.min(1, (t - tl) / 6);
  const e = 1 - (1 - k) * (1 - k);
  const brinco = Math.sin(k * Math.PI) * 0.05 * (1 - k);
  return { p: [lx + (rx - lx) * e, piso + R + (ry - piso - R) * e + brinco, lz + (rz - lz) * e] as V3, color: COLORES[i % COLORES.length] };
};

const Canicas: React.FC<{ lista: { p: V3; color: string }[]; max: number }> = ({ lista, max }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const col = new THREE.Color();
    const mesh = ref.current!;
    lista.forEach((c, i) => {
      m.makeTranslation(c.p[0], c.p[1], c.p[2]);
      mesh.setMatrixAt(i, m);
      mesh.setColorAt(i, col.set(c.color));
    });
    mesh.count = lista.length;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
  });
  return <instancedMesh ref={ref} args={[geoCanica, matCanica, max]} castShadow receiveShadow frustumCulled={false} />;
};

// Charola de cartón (caja baja abierta).
const Charola: React.FC<{ pos: V3; w: number; d: number; alto?: number }> = ({ pos, w, d, alto = 0.12 }) => {
  const T = 0.03;
  const c = matCarton(w, alto, 'cara');
  const k = matCanto(w);
  return (
    <group position={pos}>
      <mesh position={[0, T / 2, 0]} receiveShadow material={matCarton(w, d, 'crudo')}>
        <boxGeometry args={[w + 2 * T, T, d + 2 * T]} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={`z${s}`} position={[0, alto / 2, s * (d / 2 + T / 2)]} castShadow receiveShadow material={[k, k, k, k, c, c]}>
          <boxGeometry args={[w + 2 * T, alto, T]} />
        </mesh>
      ))}
      {[-1, 1].map((s) => (
        <mesh key={`x${s}`} position={[s * (w / 2 + T / 2), alto / 2, 0]} castShadow receiveShadow material={[c, c, k, k, k, k]}>
          <boxGeometry args={[T, alto, d]} />
        </mesh>
      ))}
    </group>
  );
};

// Caja de cartón cerrada («el disco»), con su etiqueta al frente.
const CajaDisco: React.FC<{ pos: V3; w: number; h: number; d: number; color: string }> = ({ pos, w, h, d, color }) => {
  const lado = matCartulina(color, d, h);
  const frente = matCartulina(color, w, h);
  const top = matCarton(w, d, 'cara');
  return (
    <mesh position={[pos[0], h / 2, pos[2]]} castShadow receiveShadow material={[lado, lado, top, top, frente, frente]}>
      <boxGeometry args={[w, h, d]} />
    </mesh>
  );
};

// Manguera de bombero: tubo coral con boquilla de latón.
const Manguera: React.FC<{ sacude: number }> = ({ sacude }) => {
  const geo = useMemo(() => {
    const curva = new THREE.CatmullRomCurve3([
      new THREE.Vector3(B5[0] + 0.05, 0.62, B5[2] + 0.36),
      new THREE.Vector3(B5[0] + 0.1, 1.05, B5[2] + 0.6),
      new THREE.Vector3(-0.7, 1.4, -0.05),
      new THREE.Vector3(BOQUILLA[0] - 0.02, BOQUILLA[1] + 0.12, BOQUILLA[2] - 0.12),
    ]);
    return new THREE.TubeGeometry(curva, 48, 0.055, 12, false);
  }, []);
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ color: '#C8432E', roughness: 0.65 }), []);
  const laton = useMemo(() => new THREE.MeshStandardMaterial({ color: PALETA.mostaza, metalness: 0.7, roughness: 0.3 }), []);
  return (
    <group rotation={[sacude * 0.02, 0, sacude * 0.015]}>
      <mesh geometry={geo} castShadow receiveShadow material={mat} />
      <group position={[BOQUILLA[0] - 0.01, BOQUILLA[1] + 0.07, BOQUILLA[2] - 0.07]} rotation={[0.6, 0, 0]}>
        <mesh castShadow material={laton}>
          <cylinderGeometry args={[0.07, 0.035, 0.2, 14]} />
        </mesh>
      </group>
    </group>
  );
};

// Popote de rayas.
const Popote: React.FC = () => {
  const tex = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 64;
    c.height = 256;
    const x = c.getContext('2d')!;
    x.fillStyle = PALETA.crema;
    x.fillRect(0, 0, 64, 256);
    x.fillStyle = PALETA.coral;
    for (let y = -64; y < 320; y += 40) {
      x.beginPath();
      x.moveTo(0, y);
      x.lineTo(64, y + 24);
      x.lineTo(64, y + 40);
      x.lineTo(0, y + 16);
      x.fill();
    }
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(1, 3);
    return t;
  }, []);
  const z0 = B4[2] + 0.25;
  const largo = PUNTA[2] - z0;
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ map: tex, roughness: 0.4, side: THREE.DoubleSide }), [tex]);
  return (
    <group>
      <mesh position={[PUNTA[0], PUNTA[1] + 0.16, z0 + largo / 2]} rotation={[Math.PI / 2, 0, 0]} castShadow material={mat}>
        <cylinderGeometry args={[0.032, 0.032, largo, 14, 1, true]} />
      </mesh>
      <mesh position={[PUNTA[0], PUNTA[1] + 0.16, PUNTA[2]]} castShadow material={mat}>
        <sphereGeometry args={[0.032, 12, 8]} />
      </mesh>
      <mesh position={[PUNTA[0], PUNTA[1] + 0.08, PUNTA[2]]} castShadow material={mat}>
        <cylinderGeometry args={[0.032, 0.032, 0.16, 14, 1, true]} />
      </mesh>
    </group>
  );
};

// Vasito de papel.
const Vaso: React.FC = () => (
  <mesh position={[VASO[0], 0.09, VASO[2]]} castShadow receiveShadow>
    <cylinderGeometry args={[0.13, 0.1, 0.18, 20, 1, true]} />
    <meshStandardMaterial color={PALETA.crema} roughness={0.85} side={THREE.DoubleSide} />
  </mesh>
);

export const Escena06: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const fPe = enPalabra(ID, 'pe');
  const fLee = enPalabra(ID, 'lee');
  const fCinco = enPalabra(ID, 'cinco', 1);
  const fCien = enPalabra(ID, 'cien');
  const fCuatro = enPalabra(ID, 'cuatro');
  const fEs = enPalabra(ID, 'es', 0, false);
  const fManguera = enPalabra(ID, 'manguera');

  // chorro de la manguera desde «lee»
  const inicio = fLee - 6;
  const N = Math.max(0, Math.floor((f - inicio) * POR_CUADRO));
  const total = Math.floor((300 - inicio) * POR_CUADRO);
  const lista: { p: V3; color: string }[] = [];
  for (let i = 0; i < N; i++) {
    const t = f - inicio - i / POR_CUADRO;
    lista.push(canica(i, t, BOQUILLA, V5, 0.03, T5, T5W, T5D, total));
  }
  // el popote suelta una canica cada tanto (la primera al empezar)
  const gotas: number[] = [];
  for (let s = 8; s < 315; s += CADA) gotas.push(s);
  const cues: Cue[] = [{ en: inicio, tipo: 'chorro', vol: 0.2, dura: 315 - inicio, repite: true }];
  gotas.forEach((s, k) => {
    const t = f - s;
    if (t < 0) return;
    const caer = Math.sqrt((2 * (PUNTA[1] - 0.04 - (0.03 + R + k * 0.018))) / -G);
    const y = t < caer ? PUNTA[1] - 0.03 + 0.5 * G * t * t : 0.03 + R + k * 0.018;
    const g = generador(`gota-${k}`);
    lista.push({ p: [VASO[0] + (t < caer ? 0 : (g() - 0.5) * 0.08), y, VASO[2] + (t < caer ? 0 : (g() - 0.5) * 0.08)], color: COLORES[(k * 2) % COLORES.length] });
    cues.push({ en: s + Math.round(caer), tipo: (['canica-0', 'canica-1', 'canica-2'] as const)[k % 3], vol: 0.5 });
  });

  const fAncho = fEs - 8;
  const cam = camino(frame, [
    { f: 0, pos: [-0.25, 1.45, 3.4], mira: [-0.62, 0.72, 0.1], fov: 36 },
    { f: fCien - 30, pos: [-0.3, 1.4, 3.2], mira: [-0.62, 0.7, 0.1], fov: 36 },
    { f: fCien + 8, pos: [0.75, 1.15, 3.2], mira: [0.4, 0.36, 0], fov: 36 },
    { f: fAncho - 10, pos: [0.8, 1.1, 3.0], mira: [0.42, 0.35, 0], fov: 36 },
    { f: fAncho + 24, pos: [0.0, 1.95, 5.9], mira: [-0.05, 0.4, 0.05], fov: 38 },
    { f: 315, pos: [0.0, 1.95, 5.65], mira: [-0.05, 0.4, 0.05], fov: 38 },
  ]);
  const sacude = f > fManguera - 4 ? Math.sin(f * 0.9) * (1 - avance(f, fManguera, fManguera + 40)) : 0;
  const j = temblor('e6', frame, 0.5);
  cues.push(golpe(fPe + 12, 0.28), golpe(fCinco + 12, 0.28), golpe(fCien + 12, 0.3), golpe(fCuatro + 12, 0.28));

  return (
    <>
      <Mundo camara={{ ...cam, bokeh: 4 }} objetivo={[0, 0.5, 0]} lampara={[-5, 9, 6.5]}>
        <CajaDisco pos={B5} w={0.75} h={0.95} d={0.7} color={PALETA.turquesa} />
        <CajaDisco pos={B4} w={0.55} h={0.6} d={0.7} color={PALETA.mostaza} />
        <Manguera sacude={sacude} />
        <Popote />
        <Vaso />
        <Charola pos={T5} w={T5W} d={T5D} />
        <Canicas lista={lista} max={1400} />
        <Pieza id="ps5" en={fPe} alto={0.9} pos={[B5[0] - 0.1, 0.55, B5[2] + 0.37]} polvo={0}>
          <Etiqueta texto="PS5" giro={[0, 0.05, -0.04]} ancho={0.5} />
        </Pieza>
        <Pieza id="gbs" en={fCinco} alto={1} pos={[B5[0] + 0.36 + j.x, 0.95, B5[2] + 0.12]} polvo={0.2}>
          <Etiqueta texto="5.5 GB/s" giro={[0, -0.1, 0.03]} ancho={0.52} fondo={PALETA.mostaza} palillo={0.28} />
        </Pieza>
        <Pieza id="ps4" en={fCuatro - 6} alto={0.9} pos={[B4[0], 0.34, B4[2] + 0.37]} polvo={0}>
          <Etiqueta texto="PS4" giro={[0, -0.05, 0.04]} ancho={0.42} />
        </Pieza>
        <Pieza id="x100" en={fCien - 4} alto={1.1} pos={[0.14, 0, 0.42]} polvo={0.3}>
          <Etiqueta texto="~×100" giro={[0, 0, -0.04]} ancho={0.52} palillo={0.62} />
        </Pieza>
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};
