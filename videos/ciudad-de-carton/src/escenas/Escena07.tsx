// Escena 7 · La cámara: un cartón con ventanita frente a la ciudad. Lo que se ve por la ventanita
// tiene color y luz; lo de fuera queda cartón sin pintar. Al moverla, la pintura la sigue.
// Un edificio grande tapa a los de atrás; se levanta y detrás solo hay huecos.
import React, { useMemo } from 'react';
import { useCurrentFrame } from 'remotion';
import * as THREE from 'three';
import { Mundo } from '../componentes/Mundo';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { Edificio } from '../componentes/Edificio';
import { Figurita, Polvo, Etiqueta } from '../componentes/Piezas';
import { matCarton } from '../componentes/materiales';
import { COLORES_FACHADA } from '../componentes/materiales';
import { generador } from '../lib/azar';
import { avance, caida, doses, mezcla, mezcla3, temblor } from '../lib/movimiento';
import { enPalabra } from '../lib/tiempos';

const ID = 7;
const ZV = 0.7; // plano del cartón con ventanita
const VW = 0.46; // ancho de la ventanita
const VH = 0.34; // alto de la ventanita
const VY = 0.52; // altura del centro de la ventanita
const OJO_Z = 1.55;

type B = { x: number; z: number; w: number; d: number; h: number; color: string; cols: number; filas: number };
const CIUDAD: B[] = (() => {
  const r = generador('ciudad7');
  const out: B[] = [];
  for (let i = 0; i < 5; i++)
    for (let j = 0; j < 3; j++) {
      const h = 1.2 + Math.pow(r(), 1.4) * 2.6;
      out.push({
        x: (i - 2) * 1.35 + (r() - 0.5) * 0.15,
        z: -2.1 - j * 1.5 + (r() - 0.5) * 0.15,
        w: 0.9 + r() * 0.25,
        d: 0.9 + r() * 0.2,
        h,
        color: COLORES_FACHADA[Math.floor(r() * 6)],
        cols: 2,
        filas: Math.max(2, Math.round(h * 1.5)),
      });
    }
  return out;
})();
// el edificio grande que tapa
const GRANDE: B = { x: 0.35, z: -1.0, w: 1.3, d: 0.8, h: 3.6, color: '#E9C9A0', cols: 3, filas: 6 };

// ¿Se ve el punto p desde el ojo, a través de la ventanita?
const porVentanita = (ojo: number[], vx: number, p: number[]) => {
  const t = (ZV - ojo[2]) / (p[2] - ojo[2]);
  if (t <= 0) return false;
  const x = ojo[0] + (p[0] - ojo[0]) * t;
  const y = ojo[1] + (p[1] - ojo[1]) * t;
  return Math.abs(x - vx) < VW / 2 && Math.abs(y - VY) < VH / 2;
};
const muestras = (b: B) => {
  const out: number[][] = [];
  for (const fx of [-0.45, 0, 0.45]) for (const fy of [0.05, 0.5, 0.95]) out.push([b.x + fx * b.w, fy * b.h, b.z + b.d / 2]);
  return out;
};
// ¿Lo tapa el edificio grande? (todas sus muestras caen detrás de la silueta del grande)
const tapado = (ojo: number[], b: B) => {
  const g = GRANDE;
  const zf = g.z + g.d / 2;
  return muestras(b).every((p) => {
    const t = (zf - ojo[2]) / (p[2] - ojo[2]);
    const x = ojo[0] + (p[0] - ojo[0]) * t;
    const y = ojo[1] + (p[1] - ojo[1]) * t;
    return Math.abs(x - g.x) < g.w / 2 && y < g.h && y > 0;
  });
};

// Hueco: el contorno a lápiz donde iría un edificio que no se dibujó.
const Hueco: React.FC<{ b: B }> = ({ b }) => {
  const geo = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(-b.w / 2, -b.d / 2);
    s.lineTo(b.w / 2, -b.d / 2);
    s.lineTo(b.w / 2, b.d / 2);
    s.lineTo(-b.w / 2, b.d / 2);
    s.lineTo(-b.w / 2, -b.d / 2);
    const h = new THREE.Path();
    const k = 0.035;
    h.moveTo(-b.w / 2 + k, -b.d / 2 + k);
    h.lineTo(-b.w / 2 + k, b.d / 2 - k);
    h.lineTo(b.w / 2 - k, b.d / 2 - k);
    h.lineTo(b.w / 2 - k, -b.d / 2 + k);
    s.holes.push(h);
    return new THREE.ShapeGeometry(s);
  }, [b.w, b.d]);
  return (
    <group position={[b.x, 0.01, b.z]}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} geometry={geo}>
        <meshStandardMaterial color="#3a3a3a" roughness={0.9} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.002, 0]} material={matCarton(b.w, b.d, 'crudo')}>
        <planeGeometry args={[b.w, b.d]} />
      </mesh>
    </group>
  );
};

export const Escena07: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const fVentana = enPalabra(ID, 'ventanita') - 30;
  const fFuera = enPalabra(ID, 'queda');
  const fTapa = enPalabra(ID, 'tapa') - 8;
  const fLevanta = enPalabra(ID, 'tampoco', 1);
  const fTreinta = enPalabra(ID, 'recalcula');

  // la ventanita: se asoma, luego se desliza a un lado y al otro; al final va y viene rápido
  const lento = avance(f, fFuera - 6, fFuera + 34) - avance(f, fFuera + 40, fTapa - 4);
  const rapido = f > fTreinta ? Math.sin(((f - fTreinta) / 14) * Math.PI) * avance(f, fTreinta, fTreinta + 10) : 0;
  const vx = -0.75 * lento + 0.45 * rapido;
  const sube = caida(frame, fVentana, 1.2);
  const ojo = [vx, VY + 0.02, OJO_Z];

  // el grande cae en «tapa», y en el segundo «tampoco» se levanta
  const cae = caida(frame, fTapa, 1.6);
  const levanta = avance(f, fLevanta - 4, fLevanta + 26);
  const yGrande = cae.visible ? cae.y + levanta * 3.2 : 99;
  const grandeTapa = cae.tocada || (cae.visible && cae.y < 0.3);

  // grúa: arranca baja frente a la ciudad y sube para ver la ventanita, la figurita y la ciudad
  const g = avance(frame, 0, fVentana + 50);
  const camara = {
    pos: mezcla3([0.6, 3.2, 7.5], [0.9, 8.6, 10.8], g),
    mira: mezcla3([0, 0.9, -2.4], [0, 0.2, -0.2], g),
    fov: mezcla(36, 42, g),
    bokeh: 3.5,
  };
  const j = temblor('visor', frame, 0.7);

  const cues: Cue[] = [golpe(fVentana + 12, 0.24), golpe(fTapa + 12, 0.42), { en: fLevanta - 4, tipo: 'cinta', vol: 0.16 }, golpe(fTreinta, 0.2)];
  return (
    <>
      <Mundo camara={camara} objetivo={[0, 0, -3]}>
        {CIUDAD.map((b, i) => {
          const pintado = sube.tocada && muestras(b).some((p) => porVentanita(ojo, vx, p));
          const oculto = grandeTapa && f >= fTapa && tapado(ojo, b);
          if (oculto) return <Hueco key={i} b={b} />;
          return (
            <Edificio
              key={i}
              pos={[b.x, 0, b.z]}
              w={b.w}
              d={b.d}
              h={b.h}
              color={b.color}
              cols={b.cols}
              filas={b.filas}
              semilla={`c7-${i}`}
              pintado={!sube.tocada || pintado}
              luz={!sube.tocada || pintado ? 1 : 0}
            />
          );
        })}
        {cae.visible ? (
          <group position={[GRANDE.x, yGrande, GRANDE.z]} rotation={[0, levanta * 0.15, levanta * 0.05]}>
            <Edificio w={GRANDE.w} d={GRANDE.d} h={GRANDE.h} color={GRANDE.color} cols={GRANDE.cols} filas={GRANDE.filas} semilla="grande7" />
          </group>
        ) : null}
        {cae.visible ? <Polvo en={fTapa + 12} pos={[GRANDE.x, 0, GRANDE.z]} radio={1.1} semilla="grande7" /> : null}
        {/* el cartón con ventanita, sobre dos patitas dobladas */}
        {sube.visible ? (
          <group position={[vx + j.x, sube.y, ZV]} rotation={[0, j.giro, 0]}>
            <Visor />
          </group>
        ) : null}
        <Figurita pos={[vx * 0.98, 0, OJO_Z + 0.05]} giro={Math.PI} escala={1.15} />
        {f >= fTreinta ? <Etiqueta texto="30 / s" pos={[1.4, 0, -0.2]} giro={[-0.5, -0.2, 0]} ancho={1.1} palillo={0.6} /> : null}
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};

const Visor: React.FC = () => {
  const geo = useMemo(() => {
    const W = 1.5;
    const H = 1.05;
    const s = new THREE.Shape();
    s.moveTo(-W / 2, 0.05);
    s.lineTo(W / 2, 0.05);
    s.lineTo(W / 2, H);
    s.lineTo(-W / 2, H);
    s.lineTo(-W / 2, 0.05);
    const h = new THREE.Path();
    h.moveTo(-VW / 2, VY - VH / 2);
    h.lineTo(-VW / 2, VY + VH / 2);
    h.lineTo(VW / 2, VY + VH / 2);
    h.lineTo(VW / 2, VY - VH / 2);
    s.holes.push(h);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.05, bevelEnabled: false });
    // UV en metros para que la textura del cartón no se estire
    const uv = g.attributes.uv;
    const p = g.attributes.position;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, (p.getX(i) + W / 2) / W, p.getY(i) / H);
    return g;
  }, []);
  return (
    <group>
      <mesh geometry={geo} castShadow receiveShadow material={matCarton(1.5, 1.05, 'cara')} />
      {[-0.55, 0.55].map((x) => (
        <mesh key={x} position={[x, 0.02, -0.18]} rotation={[-Math.PI / 2, 0, 0]} castShadow material={matCarton(0.3, 0.35, 'oscuro')}>
          <planeGeometry args={[0.3, 0.36]} />
        </mesh>
      ))}
    </group>
  );
};
