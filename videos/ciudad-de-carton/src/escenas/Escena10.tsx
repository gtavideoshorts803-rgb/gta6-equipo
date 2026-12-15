// Escena 10 · Cierre: la figurita camina en una sola loseta; alrededor caen las demás, una por una,
// y la cámara sube a vista aérea. La última pieza es el letrero de la marca, que prende su foquito.
import React, { useMemo } from 'react';
import { useCurrentFrame } from 'remotion';
import * as THREE from 'three';
import { Mundo } from '../componentes/Mundo';
import { Loseta, TipoLoseta } from '../componentes/Ciudad';
import { Figurita, Pieza } from '../componentes/Piezas';
import { matCarton, matCanto, matPalito } from '../componentes/materiales';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { PALETA, texEtiqueta } from '../lib/texturas';
import { avance, camino, doses, temblor } from '../lib/movimiento';
import { enPalabra } from '../lib/tiempos';
import { MARCA } from '../data/guion';

const ID = 10;
const TAM = 1.6;
const G = 0.14; // grueso de la loseta
const ALTO: [number, number] = [0.5, 1.25];

// Orden en que caen las losetas alrededor (en espiral) y qué tiene cada una.
const LOSETAS: { i: number; j: number; tipo: TipoLoseta; giro: number }[] = [
  { i: 0, j: -1, tipo: 'vacia', giro: 0 },
  { i: 1, j: -1, tipo: 'parque', giro: 0 },
  { i: 1, j: 0, tipo: 'calle', giro: Math.PI / 2 },
  { i: 1, j: 1, tipo: 'cruce', giro: 0 },
  { i: 0, j: 1, tipo: 'calle', giro: 0 },
  { i: -1, j: 1, tipo: 'parque', giro: 0 },
  { i: -1, j: 0, tipo: 'calle', giro: Math.PI / 2 },
  { i: -1, j: -1, tipo: 'cruce', giro: 0 },
];
const LETRERO: [number, number, number] = [0, G, -TAM - 0.05];

// Letrero de cartón con la marca y un foquito arriba.
const Letrero: React.FC<{ prendido: boolean }> = ({ prendido }) => {
  const W = 1.25;
  const H = 0.42;
  const cara = useMemo(() => {
    const t = texEtiqueta(MARCA, { fondo: PALETA.crema, tinta: PALETA.sombra, ancho: 1024, alto: 340 });
    return new THREE.MeshStandardMaterial({ map: t, transparent: true, alphaTest: 0.4, roughness: 0.9 });
  }, []);
  const foco = useMemo(
    () => new THREE.MeshStandardMaterial({ color: '#FFF1D0', emissive: '#FFC870', emissiveIntensity: 0, roughness: 0.3 }),
    [],
  );
  foco.emissiveIntensity = prendido ? 3.2 : 0;
  const y0 = 0.62;
  return (
    <group>
      {[-0.42, 0.42].map((x) => (
        <mesh key={x} position={[x, y0 / 2, -0.03]} castShadow material={matPalito()}>
          <boxGeometry args={[0.05, y0, 0.05]} />
        </mesh>
      ))}
      <mesh position={[0, y0 + H / 2, -0.035]} castShadow receiveShadow material={[matCanto(W), matCanto(W), matCanto(W), matCanto(W), matCarton(W, H, 'cara'), matCarton(W, H, 'cara')]}>
        <boxGeometry args={[W + 0.06, H + 0.06, 0.03]} />
      </mesh>
      <mesh position={[0, y0 + H / 2, -0.015]} material={cara}>
        <planeGeometry args={[W, H]} />
      </mesh>
      {/* foquito con su alambre */}
      <mesh position={[0, y0 + H + 0.08, -0.03]} material={matPalito()}>
        <boxGeometry args={[0.015, 0.12, 0.015]} />
      </mesh>
      <mesh position={[0, y0 + H + 0.16, 0.0]} material={foco}>
        <sphereGeometry args={[0.055, 14, 12]} />
      </mesh>
      {prendido ? <pointLight position={[0, y0 + H + 0.16, 0.12]} intensity={2.6} distance={2.4} decay={2} color="#FFD58A" /> : null}
    </group>
  );
};

export const Escena10: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const fArman = enPalabra(ID, 'arman');
  const fPieza = enPalabra(ID, 'pieza', 1);
  const fSigueme = enPalabra(ID, 'sígueme');

  const cae0 = fArman - 10;
  const paso = 6;
  const finLosetas = cae0 + LOSETAS.length * paso;
  const fLetrero = Math.max(finLosetas + 6, fSigueme - 6);
  const fFoco = fLetrero + 16;
  const prendido = f >= fFoco && !(f >= fFoco + 2 && f < fFoco + 4);

  const cam = camino(frame, [
    { f: 0, pos: [0.5, 2.0, 3.0], mira: [0, 0.2, -0.45], fov: 34 },
    { f: cae0, pos: [0.45, 2.1, 2.9], mira: [0, 0.2, -0.45], fov: 34 },
    { f: fPieza + 22, pos: [0.4, 7.4, 4.8], mira: [0, 0, -0.35], fov: 36 },
    { f: fLetrero + 4, pos: [0.25, 6.6, 4.6], mira: [0, 0.1, -0.5], fov: 36 },
    { f: fFoco + 18, pos: [0, 3.0, 3.6], mira: [0, 0.55, -0.9], fov: 36 },
    { f: 249, pos: [0, 2.85, 3.35], mira: [0, 0.58, -0.95], fov: 36 },
  ]);

  // la figurita camina tantito hacia la cámara; con «Sígueme» se da la vuelta y va hacia el letrero
  const fVa = fSigueme + 6;
  const ida = avance(f, fVa + 6, fVa + 56, (t) => t);
  const zf = -0.62 + avance(f, 0, cae0, (t) => t) * 0.32 - ida * 0.72;
  const camina = f < cae0 || (ida > 0 && ida < 1);
  const bob = Math.abs(Math.sin(f * 0.5)) * 0.015 * (camina ? 1 : 0);
  const giroF = 0.15 + avance(f, fVa, fVa + 8) * (Math.PI - 0.15);
  const j = temblor('fig10', frame, 0.4);

  const cues: Cue[] = LOSETAS.map((_, k) => golpe(cae0 + k * paso + 12, 0.3 + (k % 3) * 0.04));
  cues.push(golpe(fLetrero + 12, 0.36), { en: fFoco, tipo: 'foco', vol: 0.5 });

  return (
    <>
      <Mundo camara={{ ...cam, bokeh: 4 }} objetivo={[0, 0, -0.4]} lampara={[-6, 11, 6]}>
        <Loseta tipo="cruce" tam={TAM} semilla="c10" alto={[0.4, 0.95]} />
        {LOSETAS.map((l, k) => (
          <Pieza key={k} id={`l10-${k}`} en={cae0 + k * paso} alto={2.2} pos={[l.i * (TAM + 0.03), 0, l.j * (TAM + 0.03)]} polvo={1.0} tiembla={0.4}>
            <Loseta tipo={l.tipo} giro={l.giro} tam={TAM} semilla={`l10-${k}`} alto={ALTO} coche={false} />
          </Pieza>
        ))}
        <Figurita pos={[j.x * 0.3, G + bob, zf]} giro={giroF} escala={0.85} />
        <Pieza id="letrero" en={fLetrero} alto={1.8} pos={LETRERO} polvo={0.6}>
          <Letrero prendido={prendido} />
        </Pieza>
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};
