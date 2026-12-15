// Escena 3 · Antes: tres dioramas en cajas de zapatos apiladas (puerta, pasillo en zigzag, tranvía).
// La cámara sube de una caja a otra. Al final se abre la parte de atrás de la última
// y se ve un engrane de madera que dice «cargando».
import React, { useMemo } from 'react';
import { useCurrentFrame } from 'remotion';
import * as THREE from 'three';
import { Mundo } from '../componentes/Mundo';
import { Etiqueta, Pieza } from '../componentes/Piezas';
import { matCarton, matCartulina, matCanto } from '../componentes/materiales';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { PALETA, texMadera } from '../lib/texturas';
import { avance, camino, doses, temblor } from '../lib/movimiento';
import { enPalabra } from '../lib/tiempos';

const ID = 3;
const CW = 1.7;
const CH = 1.1;
const CD = 1.3;
const T = 0.05;
const ALTOS = [0, CH + 0.02, 2 * CH + 0.04];

// Caja de zapatos acostada: abierta del frente; la parte de atrás puede abrirse (bisagra abajo).
const Caja: React.FC<{ y: number; giro: number; color: string; fondo: string; atras?: number; children?: React.ReactNode }> = ({
  y,
  giro,
  color,
  fondo,
  atras = 0,
  children,
}) => {
  const fuera = matCartulina(color, CW, CH);
  const dentro = matCarton(CW, CH, 'crudo');
  const pared = (w: number) => {
    const c = matCanto(w);
    return [c, c, c, c, dentro, fuera];
  };
  return (
    <group position={[0, y, 0]} rotation={[0, giro, 0]}>
      {/* piso y techo */}
      {[T / 2, CH - T / 2].map((yy, i) => (
        <mesh key={i} position={[0, yy, 0]} castShadow receiveShadow material={i ? fuera : matCarton(CW, CD, 'cara')}>
          <boxGeometry args={[CW, T, CD]} />
        </mesh>
      ))}
      {/* lados */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * (CW / 2 - T / 2), CH / 2, 0]} rotation={[0, (s * Math.PI) / 2, 0]} castShadow receiveShadow material={pared(CD)}>
          <boxGeometry args={[CD, CH - 2 * T, T]} />
        </mesh>
      ))}
      {/* atrás: telón pintado; se abre como cochera, con bisagra arriba */}
      <group position={[0, CH - T, -CD / 2 + T / 2]} rotation={[atras * 1.35, 0, 0]}>
        <mesh position={[0, -(CH - 2 * T) / 2, 0]} castShadow receiveShadow material={[matCanto(CW), matCanto(CW), matCanto(CW), matCanto(CW), matCartulina(fondo, CW, CH), fuera]}>
          <boxGeometry args={[CW - 2 * T, CH - 2 * T, T]} />
        </mesh>
      </group>
      {children}
    </group>
  );
};

// Puerta de cartón con su perilla, abriéndose lentísimo.
const Puerta: React.FC<{ abre: number; pos: [number, number, number]; escala?: number }> = ({ abre, pos, escala = 1 }) => (
  <group position={pos} scale={escala}>
    <mesh position={[-0.33, 0.47, -0.02]} material={matCarton(0.7, 0.95, 'oscuro')}>
      <boxGeometry args={[0.74, 0.96, 0.03]} />
    </mesh>
    <group position={[-0.3, 0, 0]} rotation={[0, abre, 0]}>
      <mesh position={[0.3, 0.46, 0]} castShadow material={matCartulina(PALETA.coral, 0.6, 0.92)}>
        <boxGeometry args={[0.6, 0.92, 0.04]} />
      </mesh>
      <mesh position={[0.52, 0.45, 0.04]} castShadow material={matCartulina(PALETA.mostaza, 0.1, 0.1)}>
        <sphereGeometry args={[0.035, 10, 8]} />
      </mesh>
    </group>
  </group>
);

// Engrane de madera.
const Engrane: React.FC<{ r: number; dientes: number; giro: number; pos: [number, number, number] }> = ({ r, dientes, giro, pos }) => {
  const geo = useMemo(() => {
    const s = new THREE.Shape();
    const n = dientes * 4;
    for (let i = 0; i <= n; i++) {
      const a = (i / n) * Math.PI * 2;
      const fase = i % 4;
      const rr = fase === 1 || fase === 2 ? r : r * 0.8;
      if (i === 0) s.moveTo(Math.cos(a) * rr, Math.sin(a) * rr);
      else s.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
    }
    const h = new THREE.Path();
    h.absarc(0, 0, r * 0.18, 0, Math.PI * 2, true);
    s.holes.push(h);
    for (let k = 0; k < 4; k++) {
      const v = new THREE.Path();
      const a = (k / 4) * Math.PI * 2 + 0.4;
      v.absarc(Math.cos(a) * r * 0.5, Math.sin(a) * r * 0.5, r * 0.14, 0, Math.PI * 2, true);
      s.holes.push(v);
    }
    return new THREE.ExtrudeGeometry(s, { depth: 0.1, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 1 });
  }, [r, dientes]);
  const mat = useMemo(() => {
    const t = texMadera(true).clone();
    t.repeat.set(0.5, 0.5);
    t.needsUpdate = true;
    return new THREE.MeshStandardMaterial({ map: t, color: '#F6CB94', roughness: 0.55 });
  }, []);
  return <mesh position={pos} rotation={[0, 0, giro]} geometry={geo} castShadow receiveShadow material={mat} />;
};

export const Escena03: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const fPuertas = enPalabra(ID, 'puertas');
  const fPasillos = enPalabra(ID, 'pasillos');
  const fTranvia = enPalabra(ID, 'tranvía');
  const fDisco = enPalabra(ID, 'disco');
  const fCargando = enPalabra(ID, 'cargando');

  const y0 = ALTOS[0] + CH * 0.45;
  const y1 = ALTOS[1] + CH * 0.45;
  const y2 = ALTOS[2] + CH * 0.45;
  const cam = camino(frame, [
    { f: 0, pos: [0.3, 2.0, 7.4], mira: [0, 1.65, 0], fov: 34 },
    { f: fPuertas - 20, pos: [0.25, 1.9, 6.8], mira: [0, 1.6, 0], fov: 34 },
    { f: fPuertas + 6, pos: [0.4, y0 + 0.75, 4.4], mira: [0, y0 - 0.05, -0.2], fov: 34 },
    { f: fPasillos - 14, pos: [0.3, y0 + 0.7, 4.1], mira: [0, y0 - 0.05, -0.2], fov: 34 },
    { f: fPasillos + 8, pos: [-0.45, y1 + 0.95, 4.3], mira: [0, y1 - 0.1, -0.15], fov: 34 },
    { f: fTranvia - 14, pos: [-0.35, y1 + 0.9, 4.0], mira: [0, y1 - 0.1, -0.15], fov: 34 },
    { f: fTranvia + 8, pos: [0.3, y2 + 0.7, 4.4], mira: [0, y2 - 0.05, -0.2], fov: 34 },
    { f: fDisco - 14, pos: [0.2, y2 + 0.65, 4.1], mira: [0, y2 - 0.05, -0.3], fov: 34 },
    { f: fDisco + 20, pos: [-0.15, y2 + 0.5, 2.2], mira: [0, y2, -1.3], fov: 34 },
    { f: fDisco + 70, pos: [-0.15, y2 + 0.48, 1.9], mira: [0, y2, -1.4], fov: 34 },
  ]);

  // puerta lentísima, tranvía que avanza poquito, la caja de arriba se abre por detrás
  const abre = 0.05 + avance(f, fPuertas - 10, fPasillos + 40, (t) => t) * 0.35;
  const xt = -0.5 + avance(f, fTranvia - 20, fDisco - 10, (t) => t) * 0.85;
  const atras = avance(f, fDisco - 18, fDisco + 6);
  const giro = -f * 0.035;
  const j = temblor('caja3', frame, 0.5);
  const cues: Cue[] = [
    golpe(fCargando + 2, 0.3),
    { en: fDisco - 18, tipo: 'cinta', vol: 0.18 },
    { en: fDisco - 4, tipo: 'engrane', vol: 0.22, dura: 120, repite: true },
  ];

  return (
    <>
      <Mundo camara={{ ...cam, bokeh: 4 }} objetivo={[0, 1.8, 0]} lampara={[-5, 9, 7]}>
        {/* abajo: la puerta lentísima */}
        <Caja y={ALTOS[0]} giro={0.02} color={PALETA.turquesa} fondo="#3a2e28">
          <Puerta abre={abre} pos={[0.05, T, -0.3]} escala={0.85} />
          <mesh position={[0, T + 0.001, 0]} rotation={[-Math.PI / 2, 0, 0]} material={matCartulina('#cdb99a', CW, CD)}>
            <planeGeometry args={[CW - 0.12, CD - 0.1]} />
          </mesh>
        </Caja>
        {/* en medio: pasillo en zigzag */}
        <Caja y={ALTOS[1]} giro={-0.05} color={PALETA.mostaza} fondo="#4a3a30">
          {/* paredes en zigzag y el caminito pintado en el piso */}
          {[0, 1, 2, 3].map((k) => (
            <mesh
              key={k}
              position={[(k % 2 ? 0.2 : -0.2) + j.x * 0.4, T + 0.26, 0.38 - k * 0.27]}
              rotation={[0, k % 2 ? 0.55 : -0.55, 0]}
              castShadow
              receiveShadow
              material={matCarton(0.95, 0.52, 'cara')}
            >
              <boxGeometry args={[0.95, 0.52, 0.04]} />
            </mesh>
          ))}
          {[0, 1, 2, 3, 4].map((k) => (
            <mesh key={`l${k}`} position={[k % 2 ? 0.34 : -0.34, T + 0.003, 0.52 - k * 0.27]} rotation={[-Math.PI / 2, 0, k % 2 ? 0.5 : -0.5]} material={matCartulina(PALETA.coral, 0.3, 0.05)}>
              <planeGeometry args={[0.3, 0.04]} />
            </mesh>
          ))}
        </Caja>
        {/* arriba: tranvía donde no pasa nada */}
        <Caja y={ALTOS[2]} giro={0.04} color={PALETA.coral} fondo="#6c8a96" atras={atras}>
          <mesh position={[0, T + 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]} material={matCarton(CW, 0.3, 'oscuro')}>
            <planeGeometry args={[CW - 0.12, 0.3]} />
          </mesh>
          <group position={[xt, T + 0.04, 0]}>
            <mesh position={[0, 0.2, 0]} castShadow material={matCartulina(PALETA.mostaza, 0.7, 0.4)}>
              <boxGeometry args={[0.66, 0.3, 0.28]} />
            </mesh>
            {[-0.2, 0, 0.2].map((x) => (
              <mesh key={x} position={[x, 0.25, 0.142]} material={matCartulina('#FFE3B0', 0.2, 0.14)}>
                <planeGeometry args={[0.14, 0.11]} />
              </mesh>
            ))}
            <mesh position={[0, 0.42, 0]} castShadow material={matCarton(0.6, 0.1, 'oscuro')}>
              <boxGeometry args={[0.03, 0.16, 0.03]} />
            </mesh>
          </group>
        </Caja>
        {/* detrás de la caja de arriba: el engrane que carga a escondidas */}
        <group position={[0, ALTOS[2], -1.42]}>
          <mesh position={[0, -0.02, 0]} castShadow receiveShadow material={matCarton(1.2, 0.8, 'cara')}>
            <boxGeometry args={[1.4, 0.04, 0.9]} />
          </mesh>
          <Engrane r={0.4} dientes={12} giro={giro} pos={[-0.15, 0.48, -0.12]} />
          <Engrane r={0.25} dientes={8} giro={-giro * 1.6 + 0.2} pos={[0.44, 0.31, -0.06]} />
          <Pieza id="cargando" en={fCargando - 10} alto={0.7} pos={[0.1, 0, 0.28]} polvo={0.3}>
            <Etiqueta texto="cargando" giro={[0, 0, 0.04]} ancho={0.62} palillo={0.48} />
          </Pieza>
        </group>
        {/* la base del engrane: otra caja vieja, detrás de la torre */}
        <mesh position={[0, ALTOS[2] / 2 - 0.02, -1.42]} castShadow receiveShadow material={matCarton(1.4, ALTOS[2], 'oscuro')}>
          <boxGeometry args={[1.4, ALTOS[2] - 0.04, 0.9]} />
        </mesh>
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};
