// Escena 2 · El problema: refri de cartón repleto de ciudad junto a una tabla de picar diminuta.
// Etiquetas «+200 GB» y «16 GB». Las piezas intentan caber en la tabla y se caen; quedan tres.
import React, { useMemo } from 'react';
import { useCurrentFrame } from 'remotion';
import * as THREE from 'three';
import { Mundo } from '../componentes/Mundo';
import { Edificio } from '../componentes/Edificio';
import { Coche, Palmera, Pieza, Etiqueta, Polvo } from '../componentes/Piezas';
import { matCartulina, matCarton, matCanto } from '../componentes/materiales';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { PALETA, texMadera } from '../lib/texturas';
import { generador } from '../lib/azar';
import { avance, camino, doses, temblor } from '../lib/movimiento';
import { enPalabra } from '../lib/tiempos';

const ID = 2;
type V3 = [number, number, number];
const RX = -1.2; // refri
const CX = 0.6; // barra con la tabla
const CZ = 0.55;
const BARRA = 1.0; // alto de la barra
const TX = CX;

// Refri de cartón: caja de cartulina crema con repisas y la puerta abierta.
const Refri: React.FC = () => {
  const W = 1.8;
  const H = 3.0;
  const D = 1.2;
  const T = 0.06;
  const crema = matCartulina(PALETA.crema, W, H);
  const lado = matCartulina(PALETA.crema, D, H);
  const dentro = matCarton(W, H, 'crudo');
  const mats = (frente: THREE.Material, l: number) => {
    const c = matCanto(l);
    return [c, c, c, c, frente, dentro];
  };
  return (
    <group position={[RX, 0, 0]}>
      {/* fondo, lados, techo, piso */}
      <mesh position={[0, H / 2, -D / 2 + T / 2]} castShadow receiveShadow material={mats(crema, W)}>
        <boxGeometry args={[W, H, T]} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * (W / 2 - T / 2), H / 2, 0]} rotation={[0, s * Math.PI / 2, 0]} castShadow receiveShadow material={mats(lado, D)}>
          <boxGeometry args={[D, H, T]} />
        </mesh>
      ))}
      {[H - T / 2, 0.16, 1.1, 2.05].map((y, i) => (
        <mesh key={i} position={[0, y, 0.02]} castShadow receiveShadow material={i === 0 ? matCartulina(PALETA.crema, W, D) : matCarton(W, D, 'cara')}>
          <boxGeometry args={[W - 2 * T, T, D - 0.1]} />
        </mesh>
      ))}
      {/* patitas */}
      {[-0.8, 0.8].map((x) => (
        <mesh key={x} position={[x, 0.06, 0.4]} castShadow material={matCarton(0.2, 0.2, 'oscuro')}>
          <boxGeometry args={[0.18, 0.12, 0.18]} />
        </mesh>
      ))}
      {/* puerta abierta hacia la izquierda, con repisitas por dentro y su jaladera */}
      <group position={[-W / 2, 0, D / 2]} rotation={[0, -2.05, 0]}>
        <mesh position={[W / 2, H / 2 + 0.04, 0.03]} castShadow receiveShadow material={mats(crema, W)}>
          <boxGeometry args={[W, H - 0.04, T]} />
        </mesh>
        {[0.7, 1.55, 2.4].map((y) => (
          <mesh key={y} position={[W / 2, y, -0.1]} castShadow receiveShadow material={matCartulina(PALETA.turquesa, W, 0.2)}>
            <boxGeometry args={[W * 0.8, 0.16, 0.16]} />
          </mesh>
        ))}
        <mesh position={[W - 0.2, H * 0.6, 0.1]} castShadow material={matCartulina(PALETA.mostaza, 0.2, 1)}>
          <boxGeometry args={[0.07, 0.8, 0.07]} />
        </mesh>
      </group>
      {/* foquito del refri */}
      <mesh position={[0, H - 0.2, -D / 2 + 0.2]}>
        <sphereGeometry args={[0.07, 12, 10]} />
        <meshStandardMaterial color="#FFE7B8" emissive="#FFD58A" emissiveIntensity={2.2} />
      </mesh>
      <pointLight position={[0, H - 0.35, 0]} intensity={2.2} distance={3.2} decay={2} color="#FFE1B0" />
    </group>
  );
};

// Tabla de picar chiquita, de madera clara con su agujero.
const Tabla: React.FC = () => {
  const geo = useMemo(() => {
    const s = new THREE.Shape();
    const w = 1.15;
    const d = 0.7;
    const r = 0.12;
    s.moveTo(-w / 2 + r, -d / 2);
    s.lineTo(w / 2 - r, -d / 2);
    s.quadraticCurveTo(w / 2, -d / 2, w / 2, -d / 2 + r);
    s.lineTo(w / 2, d / 2 - r);
    s.quadraticCurveTo(w / 2, d / 2, w / 2 - r, d / 2);
    s.lineTo(-w / 2 + r, d / 2);
    s.quadraticCurveTo(-w / 2, d / 2, -w / 2, d / 2 - r);
    s.lineTo(-w / 2, -d / 2 + r);
    s.quadraticCurveTo(-w / 2, -d / 2, -w / 2 + r, -d / 2);
    const h = new THREE.Path();
    h.absarc(w / 2 - 0.16, 0, 0.06, 0, Math.PI * 2, true);
    s.holes.push(h);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.07, bevelEnabled: true, bevelSize: 0.015, bevelThickness: 0.015, bevelSegments: 2 });
    g.rotateX(-Math.PI / 2);
    return g;
  }, []);
  const mat = useMemo(() => {
    const t = texMadera(true).clone();
    t.repeat.set(0.4, 0.4);
    t.needsUpdate = true;
    return new THREE.MeshStandardMaterial({ map: t, roughness: 0.6 });
  }, []);
  return <mesh position={[TX, BARRA + 0.015, CZ]} geometry={geo} castShadow receiveShadow material={mat} />;
};

// Barra de cartón donde está la tabla.
const Barra: React.FC = () => {
  const w = 1.4;
  const d = 1.0;
  const c = matCanto(w);
  const cara = matCartulina(PALETA.coral, w, BARRA);
  const lado = matCartulina(PALETA.coral, d, BARRA);
  const top = matCarton(w, d, 'cara');
  return (
    <mesh position={[CX, BARRA / 2, CZ]} castShadow receiveShadow material={[lado, lado, top, c, cara, cara]}>
      <boxGeometry args={[w, BARRA, d]} />
    </mesh>
  );
};

// Lo que hay en el refri: edificios, coches y palmeras chiquitos.
type Cosa = { tipo: 'edificio' | 'coche' | 'palmera'; desde: V3; color: string; h: number };
const COSAS: Cosa[] = (() => {
  const r = generador('refri');
  const colores = [PALETA.coral, PALETA.turquesa, PALETA.mostaza, PALETA.crema];
  const out: Cosa[] = [];
  const repisas = [0.22, 1.16, 2.11];
  for (const [k, y] of repisas.entries())
    for (let i = 0; i < 5; i++) {
      const tipo = (['edificio', 'coche', 'edificio', 'palmera', 'edificio'] as const)[(i + k) % 5];
      out.push({ tipo, desde: [RX - 0.64 + i * 0.32, y, 0.05 + (r() - 0.5) * 0.3], color: colores[Math.floor(r() * 4)], h: 0.4 + r() * 0.38 });
    }
  return out;
})();
// Las tres que se quedan en la tabla (índices) y su lugar.
// (un edificio, un coche y una palmera)
const QUEDAN: Record<number, V3> = { 2: [TX - 0.28, BARRA + 0.1, CZ - 0.05], 5: [TX + 0.16, BARRA + 0.1, CZ + 0.16], 7: [TX + 0.12, BARRA + 0.1, CZ - 0.16] };

const Miniatura: React.FC<{ c: Cosa; semilla: string }> = ({ c, semilla }) =>
  c.tipo === 'edificio' ? (
    <Edificio w={0.3} d={0.3} h={c.h} color={c.color} cols={2} filas={3} semilla={semilla} />
  ) : c.tipo === 'coche' ? (
    <Coche escala={0.36} color={c.color} giro={0.3} />
  ) : (
    <group scale={0.62}>
      <Palmera alto={0.75} semilla={semilla} />
    </group>
  );

export const Escena02: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const f200 = enPalabra(ID, 'doscientos');
  const f16 = enPalabra(ID, 'dieciséis');
  const fRefri = enPalabra(ID, 'refri');
  const fSolo = enPalabra(ID, 'solo');

  const cam = camino(frame, [
    { f: 0, pos: [RX + 0.5, 1.85, 6.0], mira: [RX, 1.6, 0], fov: 36 },
    { f: 80, pos: [RX + 0.4, 1.8, 5.6], mira: [RX, 1.6, 0], fov: 36 },
    { f: f16 - 4, pos: [CX + 0.95, 2.6, 5.2], mira: [CX - 0.25, 1.25, CZ - 0.1], fov: 36 },
    { f: fRefri - 26, pos: [CX + 0.9, 2.55, 5.0], mira: [CX - 0.25, 1.25, CZ - 0.1], fov: 36 },
    { f: fRefri - 2, pos: [3.2, 3.0, 8.8], mira: [-0.4, 1.3, 0.1], fov: 38 },
    { f: fSolo - 6, pos: [3.3, 3.1, 9.0], mira: [-0.35, 1.25, 0.1], fov: 38 },
    { f: fSolo + 28, pos: [CX + 0.45, 2.9, 5.3], mira: [CX, 1.0, CZ], fov: 32 },
    { f: fSolo + 80, pos: [CX + 0.5, 2.8, 5.1], mira: [CX, 1.0, CZ], fov: 32 },
  ]);

  const cues: Cue[] = [golpe(f200 + 12, 0.3), golpe(f16 + 12, 0.3)];
  // cada cosa brinca del refri a la tabla, una tras otra; las que no caben se caen de la orilla
  const salen = fRefri - 6;
  const piezas = COSAS.map((c, i) => {
    const s = salen + i * 5;
    const v = (f - s) / 14;
    const queda = QUEDAN[i];
    const pila: V3 = queda ?? [TX + ((i % 4) - 1.5) * 0.2, BARRA + 0.1 + Math.floor(i / 4) * 0.2, CZ + ((i % 3) - 1) * 0.14];
    const r = generador(`cae-${i}`);
    const lado = r() < 0.5 ? -1 : 1;
    const suelo: V3 = [CX + lado * (0.95 + r() * 0.5), 0, CZ + (r() - 0.3) * 1.2];
    let pos: V3 = c.desde;
    let giro: [number, number, number] = [0, 0, 0];
    if (v >= 0 && v < 1) {
      const e = v * v * (3 - 2 * v);
      pos = [c.desde[0] + (pila[0] - c.desde[0]) * e, c.desde[1] + (pila[1] - c.desde[1]) * e + Math.sin(v * Math.PI) * 1.4, c.desde[2] + (pila[2] - c.desde[2]) * e];
    } else if (v >= 1) {
      pos = pila;
      if (!queda) {
        // se resbala y se cae de la tabla
        const c2 = (f - (s + 14 + 4)) / 12;
        if (c2 >= 0) {
          const e = Math.min(1, c2);
          pos = [pila[0] + (suelo[0] - pila[0]) * e, Math.max(0, pila[1] + Math.sin(e * Math.PI) * 0.35 - pila[1] * e * e), pila[2] + (suelo[2] - pila[2]) * e];
          giro = [e * (r() - 0.5) * 2.6, e * r() * 2, e * (r() < 0.5 ? 1.45 : -1.45)];
        }
      }
    }
    return { c, i, pos, giro, s, queda };
  });
  for (const p of piezas) {
    cues.push(golpe(p.s + 14, 0.18));
    if (!p.queda) cues.push(golpe(p.s + 30, 0.22));
  }
  const j = temblor('etq2', frame, 1);

  return (
    <>
      <Mundo camara={{ ...cam, bokeh: 4.5 }} objetivo={[-0.2, 1, 0.2]} lampara={[-4.5, 9, 7]}>
        <Refri />
        <Barra />
        <Tabla />
        {piezas.map((p) => {
          const jj = temblor(`m${p.i}`, frame, 0.6);
          return (
            <group key={p.i} position={[p.pos[0] + jj.x, p.pos[1], p.pos[2] + jj.z]} rotation={p.giro}>
              <Miniatura c={p.c} semilla={`r2-${p.i}`} />
            </group>
          );
        })}
        {piezas
          .filter((p) => !p.queda)
          .map((p) => (
            <Polvo key={`p${p.i}`} en={p.s + 30} pos={[p.pos[0], 0, p.pos[2]]} radio={0.35} n={8} semilla={`p2-${p.i}`} />
          ))}
        {/* etiqueta colgada del borde de arriba del refri */}
        <Pieza id="e200" en={f200 - 6} alto={0.8} pos={[RX + 0.05, 2.5, 0.66]} polvo={0}>
          <Etiqueta texto="+200 GB" pos={[j.x, 0, 0]} giro={[0, 0.08, 0.03]} ancho={1.15} />
        </Pieza>
        <Pieza id="e16" en={f16 - 6} alto={1} pos={[CX - 0.42, BARRA, CZ + 0.36]} polvo={0.25}>
          <Etiqueta texto="16 GB" giro={[0, 0.15, 0.02]} ancho={0.62} palillo={0.36} />
        </Pieza>
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};
