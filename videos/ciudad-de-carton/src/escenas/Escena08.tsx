// Escena 8 · Lo lejano: un anuncio de carretera impreso en semitono (de lejos se ve liso, de cerca son puntitos)
// y un edificio lejano que es casi un bloque; al acercarte lo quitan y ponen el bueno, con balcones y macetas.
import React, { useMemo } from 'react';
import { useCurrentFrame } from 'remotion';
import * as THREE from 'three';
import { Mundo } from '../componentes/Mundo';
import { Edificio } from '../componentes/Edificio';
import { Palmera, Pieza, Polvo } from '../componentes/Piezas';
import { Calle, Acera, CiudadRepetida, Lote } from '../componentes/Ciudad';
import { matCarton, matCartulina, matPalito } from '../componentes/materiales';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { PALETA, texPuntos, texFachada } from '../lib/texturas';
import { generador } from '../lib/azar';
import { avance, camino, doses, temblor } from '../lib/movimiento';
import { enPalabra } from '../lib/tiempos';

const ID = 8;
type V3 = [number, number, number];
const ANUNCIO: V3 = [0.75, 0, -1.6];
const AW = 1.6;
const AH = 0.8;
const BLOQUE: V3 = [-0.75, 0, -6.2];

// Anuncio de carretera sobre dos postes; la imagen está impresa en puntitos.
const Anuncio: React.FC = () => {
  const mat = useMemo(() => {
    const t = texPuntos(2048, 10).puntos;
    t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    t.anisotropy = 8;
    return new THREE.MeshStandardMaterial({ map: t, roughness: 0.85 });
  }, []);
  const marco = matCarton(AW, AH, 'oscuro');
  return (
    <group position={ANUNCIO} rotation={[0, -0.12, 0]}>
      {[-0.55, 0.55].map((x) => (
        <mesh key={x} position={[x, 0.45, -0.04]} castShadow material={matPalito()}>
          <boxGeometry args={[0.06, 0.9, 0.06]} />
        </mesh>
      ))}
      <mesh position={[0, 0.9 + AH / 2, -0.02]} castShadow receiveShadow material={marco}>
        <boxGeometry args={[AW + 0.08, AH + 0.08, 0.03]} />
      </mesh>
      <mesh position={[0, 0.9 + AH / 2, 0.0]} material={mat}>
        <planeGeometry args={[AW, AH]} />
      </mesh>
    </group>
  );
};

// El bloque de lejos: una caja con ventanas pintadas, sin nada más.
const Bloque: React.FC<{ h: number }> = ({ h }) => {
  const mat = useMemo(() => {
    const t = texFachada('bloque8');
    return new THREE.MeshStandardMaterial({ map: t.map, color: '#b9a88e', roughness: 0.95 });
  }, []);
  const techo = matCarton(1, 1, 'oscuro');
  return (
    <mesh position={[0, h / 2, 0]} castShadow receiveShadow material={[mat, mat, techo, techo, mat, mat]}>
      <boxGeometry args={[0.9, h, 0.8]} />
    </mesh>
  );
};

// El bueno: el mismo edificio, ahora con toldo, balcones, barandal y macetas.
const Bueno: React.FC<{ h: number }> = ({ h }) => {
  const r = generador('bueno8');
  const verde = useMemo(() => new THREE.MeshStandardMaterial({ color: '#5E8F4C', roughness: 0.9 }), []);
  const barro = useMemo(() => new THREE.MeshStandardMaterial({ color: '#B5583A', roughness: 0.8 }), []);
  const balcones: V3[] = [];
  for (let k = 0; k < 3; k++) for (const x of [-0.22, 0.22]) balcones.push([x, 0.55 + k * 0.42, 0.44]);
  return (
    <group>
      <Edificio w={0.9} d={0.8} h={h} color={PALETA.coral} cols={3} filas={5} semilla="bueno8" toldo={PALETA.turquesa} />
      {balcones.map((b, i) => (
        <group key={i} position={b}>
          <mesh position={[0, 0, 0.06]} castShadow receiveShadow material={matCartulina(PALETA.crema, 0.3, 0.12)}>
            <boxGeometry args={[0.3, 0.025, 0.12]} />
          </mesh>
          {[-0.13, -0.065, 0, 0.065, 0.13].map((x) => (
            <mesh key={x} position={[x, 0.05, 0.115]} castShadow material={matPalito()}>
              <boxGeometry args={[0.012, 0.09, 0.012]} />
            </mesh>
          ))}
          <mesh position={[0, 0.095, 0.115]} castShadow material={matPalito()}>
            <boxGeometry args={[0.29, 0.014, 0.014]} />
          </mesh>
          {r() < 0.75 ? (
            <group position={[(r() - 0.5) * 0.12, 0.012, 0.05]}>
              <mesh position={[0, 0.03, 0]} castShadow material={barro}>
                <cylinderGeometry args={[0.03, 0.022, 0.05, 10]} />
              </mesh>
              <mesh position={[0, 0.07, 0]} castShadow material={verde}>
                <sphereGeometry args={[0.04, 10, 8]} />
              </mesh>
            </group>
          ) : null}
        </group>
      ))}
    </group>
  );
};

export const Escena08: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const fAnuncio = enPalabra(ID, 'anuncio');
  const fLejos = enPalabra(ID, 'lejos');
  const fCerca = enPalabra(ID, 'cerca');
  const fEse = enPalabra(ID, 'ese');
  const fAcercas = enPalabra(ID, 'acercas');
  const fCambian = enPalabra(ID, 'cambian');

  const centroA: V3 = [ANUNCIO[0], 0.9 + AH / 2, ANUNCIO[2]];
  const HB = 1.9;
  const cam = camino(frame, [
    { f: 0, pos: [0.15, 1.0, 4.6], mira: [0.0, 0.75, -3.5], fov: 36 },
    { f: fAnuncio - 6, pos: [0.15, 1.05, 4.4], mira: [centroA[0] - 0.2, centroA[1] - 0.15, centroA[2]], fov: 34 },
    { f: fLejos + 18, pos: [0.2, 1.1, 4.0], mira: [centroA[0] - 0.15, centroA[1] - 0.15, centroA[2]], fov: 34 },
    { f: fCerca + 14, pos: [centroA[0] + 0.03, centroA[1] + 0.02, centroA[2] + 0.45], mira: [centroA[0] + 0.06, centroA[1], centroA[2]], fov: 34 },
    { f: fEse - 14, pos: [centroA[0] + 0.03, centroA[1] + 0.02, centroA[2] + 0.38], mira: [centroA[0] + 0.06, centroA[1], centroA[2]], fov: 34 },
    { f: fEse + 12, pos: [-0.25, 1.2, 1.3], mira: [BLOQUE[0], 0.85, BLOQUE[2]], fov: 34 },
    { f: fAcercas - 4, pos: [-0.25, 1.15, 0.9], mira: [BLOQUE[0], 0.85, BLOQUE[2]], fov: 34 },
    { f: fCambian - 6, pos: [-0.3, 1.3, -2.75], mira: [BLOQUE[0], 1.0, BLOQUE[2]], fov: 34 },
    { f: 365, pos: [-0.3, 1.25, -2.55], mira: [BLOQUE[0], 1.0, BLOQUE[2]], fov: 34 },
  ]);

  // el cambio: el bloque sube y se va; el bueno cae en su lugar
  const sube = avance(f, fCambian - 4, fCambian + 6, (t) => t * t);
  const lotes: Lote[] = useMemo(() => {
    const r = generador('lejos8');
    const out: Lote[] = [];
    for (let k = 0; k < 9; k++) {
      const lado = k % 2 ? 1 : -1;
      out.push({ x: lado * (1.0 + r() * 0.6), z: -4.6 - Math.floor(k / 2) * 1.2 - r() * 0.3, w: 0.7 + r() * 0.3, d: 0.7, h: 0.5 + r() * 0.8, v: k % 3 });
    }
    return out.filter((l) => !(l.x < 0 && Math.abs(l.z - BLOQUE[2]) < 0.9));
  }, []);
  const j = temblor('bloque', frame, 0.6);
  const cues: Cue[] = [golpe(fCambian - 2, 0.2), golpe(fCambian + 18, 0.38)];

  return (
    <>
      <Mundo camara={{ ...cam, bokeh: 4 }} objetivo={[0, 0.5, -2.5]} lampara={[-5, 9, 4]}>
        <Calle pos={[0, 0, -3]} largo={13} ancho={1.0} />
        <Acera pos={[-0.72, 0, -3]} largo={13} ancho={0.4} />
        <Acera pos={[0.72, 0, -3]} largo={13} ancho={0.4} />
        <Anuncio />
        <Palmera pos={[1.15, 0.08, -0.6]} alto={1.0} semilla="p8a" />
        <Palmera pos={[0.8, 0.08, -3.4]} alto={1.2} semilla="p8b" />
        <CiudadRepetida lotes={lotes} />
        {sube < 1 ? (
          <group position={[BLOQUE[0] + j.x, sube * 3, BLOQUE[2]]} rotation={[0, 0.04 + sube * 0.4, 0]}>
            <Bloque h={HB} />
          </group>
        ) : null}
        <Pieza id="bueno8" en={fCambian + 6} alto={1.6} pos={[BLOQUE[0], 0, BLOQUE[2]]} giro={0.04} polvo={0.9}>
          <Bueno h={HB} />
        </Pieza>
        <Polvo en={fCambian + 2} pos={[BLOQUE[0], 0, BLOQUE[2]]} radio={0.6} n={10} semilla="sube8" />
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};
