// Escena 4 · El mapa nuevo: dos mapas de papel inventados (el chico encima del grande) y una regla.
// Luego la cámara baja a una carretera del mapa grande, donde una puerta de cartón le cierra el paso a un coche.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import * as THREE from 'three';
import { Mundo } from '../componentes/Mundo';
import { Regla } from '../componentes/Mesa';
import { Coche, Etiqueta, Pieza } from '../componentes/Piezas';
import { Calle } from '../componentes/Ciudad';
import { matCarton, matCartulina } from '../componentes/materiales';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { PALETA, texMapa } from '../lib/texturas';
import { avance, camino, doses, salida, temblor } from '../lib/movimiento';
import { enPalabra } from '../lib/tiempos';

const ID = 4;
const GRANDE = 2.3; // lado del mapa nuevo
const CHICO = GRANDE / Math.SQRT2; // la mitad de superficie
const CZ = -0.9; // centro del mapa grande
const ZC = 0.02; // carretera, cerca de la orilla de abajo del mapa grande

const matMapa = new Map<string, THREE.MeshStandardMaterial>();
const mapa = (semilla: string, tierra: string) => {
  const k = `${semilla}-${tierra}`;
  if (!matMapa.has(k)) matMapa.set(k, new THREE.MeshStandardMaterial({ map: texMapa(semilla, tierra), roughness: 0.85 }));
  return matMapa.get(k)!;
};

// Hoja de papel acostada, con una esquina un poco levantada.
const Papel: React.FC<{ lado: number; semilla: string; tierra: string; pos: [number, number, number]; giro?: number }> = ({ lado, semilla, tierra, pos, giro = 0 }) => {
  const geo = React.useMemo(() => {
    const g = new THREE.PlaneGeometry(lado, lado, 16, 16);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i) / lado + 0.5;
      const y = p.getY(i) / lado + 0.5;
      const esquina = Math.max(0, x + y - 1.55) ** 2 * 0.25;
      p.setZ(i, esquina * lado);
    }
    g.computeVertexNormals();
    return g;
  }, [lado]);
  return (
    <mesh position={pos} rotation={[-Math.PI / 2, 0, giro]} geometry={geo} receiveShadow castShadow material={mapa(semilla, tierra)} />
  );
};

// Puerta de cartón con marco, parada en medio de la carretera.
const PuertaCarretera: React.FC<{ abre: number }> = ({ abre }) => (
  <group>
    {[-0.24, 0.24].map((x) => (
      <mesh key={x} position={[x, 0.34, 0]} castShadow material={matCarton(0.06, 0.7, 'oscuro')}>
        <boxGeometry args={[0.05, 0.68, 0.06]} />
      </mesh>
    ))}
    <mesh position={[0, 0.7, 0]} castShadow material={matCarton(0.6, 0.06, 'oscuro')}>
      <boxGeometry args={[0.56, 0.05, 0.06]} />
    </mesh>
    <group position={[-0.21, 0, 0]} rotation={[0, abre, 0]}>
      <mesh position={[0.21, 0.34, 0]} castShadow material={matCartulina(PALETA.coral, 0.42, 0.66)}>
        <boxGeometry args={[0.42, 0.66, 0.025]} />
      </mesh>
      <mesh position={[0.37, 0.33, 0.025]} material={matCartulina(PALETA.mostaza, 0.1, 0.1)}>
        <sphereGeometry args={[0.022, 10, 8]} />
      </mesh>
    </group>
  </group>
);

export const Escena04: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const fMas = enPalabra(ID, 'más');
  const fDoble = enPalabra(ID, 'doble');
  const fGe = enPalabra(ID, 'ge');
  const fCarretera = enPalabra(ID, 'carretera');
  const fPuerta = enPalabra(ID, 'puerta');
  const fLenta = enPalabra(ID, 'lenta');

  // el coche avanza por la carretera, frena contra la puerta y rebota tantito
  const PX = 0.22; // donde está la puerta
  const choque = fLenta + 2;
  const recorrido = avance(f, fCarretera - 30, choque, (t) => t);
  let xc = -1.25 + recorrido * (PX - 0.36 + 1.25);
  if (f > choque) xc -= Math.sin(Math.min(1, (f - choque) / 8) * Math.PI) * 0.05;
  const sacude = f > choque && f < choque + 8 ? temblor('choque', frame, 1.6) : { x: 0, y: 0, z: 0, giro: 0 };
  const abre = 0.04 + avance(f, choque + 6, choque + 60, (t) => t) * 0.25;

  const cam = camino(frame, [
    { f: 0, pos: [0.15, 7.2, 2.0], mira: [0, 0, CZ + 0.1], fov: 34 },
    { f: fGe + 6, pos: [0.2, 6.8, 1.9], mira: [0, 0, CZ + 0.05], fov: 34 },
    { f: fCarretera + 6, pos: [0.95, 0.62, 1.55], mira: [0.0, -0.02, ZC + 0.2], fov: 36 },
    { f: fLenta + 30, pos: [0.9, 0.56, 1.4], mira: [0.08, -0.01, ZC + 0.2], fov: 35 },
  ]);

  const jR = temblor('regla4', frame, 0.6);
  // antes de bajar a la carretera, una mano invisible quita las etiquetas (suben y se van)
  const quita = avance(f, fCarretera - 26, fCarretera - 8, (t) => t * t);
  const etiquetas = quita < 1;
  const xr = 3.2 - avance(f, fMas - 8, fMas + 20, salida) * (3.2 - 0.05);
  const cues: Cue[] = [
    { en: fMas - 8, tipo: 'cinta', vol: 0.14 },
    golpe(fDoble + 4, 0.3),
    golpe(fDoble + 20, 0.24),
    golpe(fGe + 10, 0.22),
    golpe(fPuerta + 4, 0.34),
    { en: choque, tipo: 'freno', vol: 0.3 },
    golpe(choque, 0.4),
  ];

  return (
    <>
      <Mundo camara={{ ...cam, bokeh: 4.5 }} objetivo={[0, 0, CZ]} lampara={[-6, 10, 5]}>
        {/* mapa nuevo, grande */}
        <Papel lado={GRANDE} semilla="isla-nueva" tierra="#E8CF9A" pos={[0, 0.004, CZ]} giro={0.03} />
        {etiquetas ? (
          <group position={[0, quita * 3, 0]}>
            <Etiqueta texto="GTA 6" pos={[0.62, 0.02, CZ - 0.5]} giro={[-0.35, -0.15, 0.05]} ancho={0.62} palillo={0.34} />
            <Pieza id="et5" en={fGe - 4} alto={0.9} pos={[-0.5, 0.02, CZ - 0.7]} polvo={0.25}>
              <Etiqueta texto="GTA 5" giro={[-0.35, 0.12, -0.04]} ancho={0.62} palillo={0.34} />
            </Pieza>
            <Pieza id="x2" en={fDoble + 8} alto={1.1} pos={[0.5, 0.02, CZ + 0.62]} polvo={0.3}>
              <Etiqueta texto="~×2" giro={[-0.5, -0.1, 0.06]} ancho={0.7} fondo={PALETA.mostaza} palillo={0.3} />
            </Pieza>
          </group>
        ) : null}
        {/* mapa de antes, chico: cae encima de la esquina */}
        <Pieza id="mapa5" en={fDoble - 10} alto={0.9} pos={[-(GRANDE - CHICO) / 2 - 0.02, 0.012, CZ - (GRANDE - CHICO) / 2 - 0.02]} giro={-0.06} polvo={0.9}>
          <Papel lado={CHICO} semilla="isla-vieja" tierra="#E3C08E" pos={[0, 0, 0]} />
        </Pieza>
        {/* la regla entra deslizándose por la orilla de arriba */}
        <group position={[xr + jR.x, 0, CZ - GRANDE / 2 - 0.22]}>
          <group scale={[1, 1, 0.32]}>
            <Regla pos={[0, 0.025, 0]} largo={5} />
          </group>
        </group>
        {/* la carretera del mapa, ya en 3D */}
        <Calle pos={[-0.15, 0.006, ZC]} giro={Math.PI / 2} largo={2.2} ancho={0.32} />
        <group position={[xc + sacude.x, 0.018, ZC + 0.02]} rotation={[0, sacude.giro * 0.4, 0]}>
          <Coche escala={0.34} color={PALETA.turquesa} />
        </group>
        <Pieza id="puerta4" en={fPuerta - 12} alto={1} pos={[PX, 0.018, ZC]} giro={-Math.PI / 2} polvo={0.35}>
          <group scale={0.55}>
            <PuertaCarretera abre={abre} />
          </group>
        </Pieza>
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};
