// Piezas de la maqueta: coche de metal, palmera de alambre y papel, figurita de plástico,
// pieza que cae y se asienta, polvo de cartón y etiquetas de papel.
import React, { useMemo } from 'react';
import { useCurrentFrame } from 'remotion';
import * as THREE from 'three';
import { texMetal, texEtiqueta, texCartulina, PALETA } from '../lib/texturas';
import { generador } from '../lib/azar';
import { caida, doses, temblor } from '../lib/movimiento';
import { matPlastico, matCarton } from './materiales';

type V3 = [number, number, number];

// ---------- Coche de metal de juguete, con raspones ----------
const matCoche = (color: string) => {
  const t = texMetal(color);
  return new THREE.MeshStandardMaterial({ map: t.map, roughnessMap: t.rough, roughness: 1, metalness: 0.55 });
};
const cacheCoche = new Map<string, THREE.Material>();
const matCocheC = (c: string) => {
  if (!cacheCoche.has(c)) cacheCoche.set(c, matCoche(c));
  return cacheCoche.get(c)!;
};
const llanta = new THREE.MeshStandardMaterial({ color: '#1e1b19', roughness: 0.7 });
const rin = new THREE.MeshStandardMaterial({ color: '#c8c8c4', metalness: 0.9, roughness: 0.3 });
const vidrio = new THREE.MeshStandardMaterial({ color: '#2f3d44', metalness: 0.4, roughness: 0.15 });

export const Coche: React.FC<{ pos?: V3; giro?: number; color?: string; escala?: number }> = ({
  pos = [0, 0, 0],
  giro = 0,
  color = PALETA.coral,
  escala = 1,
}) => {
  const m = matCocheC(color);
  return (
    <group position={pos} rotation={[0, giro, 0]} scale={escala}>
      <mesh position={[0, 0.16, 0]} castShadow receiveShadow material={m}>
        <boxGeometry args={[0.92, 0.17, 0.42]} />
      </mesh>
      <mesh position={[-0.05, 0.3, 0]} castShadow material={m}>
        <boxGeometry args={[0.48, 0.13, 0.38]} />
      </mesh>
      <mesh position={[0.2, 0.3, 0]} rotation={[0, 0, 0.6]} material={vidrio}>
        <boxGeometry args={[0.02, 0.14, 0.34]} />
      </mesh>
      {[-0.29, 0.29].map((x) =>
        [-0.2, 0.2].map((z) => (
          <group key={`${x}${z}`} position={[x, 0.09, z]} rotation={[Math.PI / 2, 0, 0]}>
            <mesh castShadow material={llanta}>
              <cylinderGeometry args={[0.09, 0.09, 0.07, 14]} />
            </mesh>
            <mesh position={[0, z > 0 ? 0.036 : -0.036, 0]} material={rin}>
              <cylinderGeometry args={[0.045, 0.045, 0.01, 10]} />
            </mesh>
          </group>
        )),
      )}
    </group>
  );
};

// ---------- Palmera de alambre y papel ----------
const matTronco = new THREE.MeshStandardMaterial({ color: '#8a6a4a', roughness: 0.9 });
const matHoja = new THREE.MeshStandardMaterial({ color: '#5E8F4C', roughness: 0.75, side: THREE.DoubleSide });
const hojaGeo = (() => {
  const g = new THREE.PlaneGeometry(1, 0.26, 10, 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) + 0.5; // 0..1 a lo largo
    const y = p.getY(i);
    const ancho = Math.sin(Math.min(1, x * 1.15) * Math.PI) * 0.9 + 0.1;
    // orilla recortada en dientes (papel cortado con tijera)
    const diente = Math.abs(y) > 0.05 ? 1 - 0.35 * (Math.floor(x * 14) % 2) : 1;
    p.setXYZ(i, x * 0.9, y * ancho * diente, -x * x * 0.42 + Math.abs(y) * 0.25);
  }
  g.computeVertexNormals();
  return g;
})();

export const Palmera: React.FC<{ pos?: V3; alto?: number; giro?: number; semilla?: string }> = ({
  pos = [0, 0, 0],
  alto = 1.6,
  giro = 0,
  semilla = 'p',
}) => {
  const curva = useMemo(
    () => new THREE.QuadraticBezierCurve3(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0.12, alto * 0.55, 0), new THREE.Vector3(0.22, alto, 0.05)),
    [alto],
  );
  const tronco = useMemo(() => new THREE.TubeGeometry(curva, 16, 0.045, 7, false), [curva]);
  const r = generador(`palmera-${semilla}`);
  const n = 7;
  const tope = curva.getPoint(1);
  return (
    <group position={pos} rotation={[0, giro, 0]}>
      <mesh geometry={tronco} castShadow material={matTronco} />
      {/* anillos de papel enrollado */}
      {[0.15, 0.32, 0.5, 0.68, 0.84].map((t) => {
        const p = curva.getPoint(t);
        return (
          <mesh key={t} position={p} castShadow material={matTronco}>
            <torusGeometry args={[0.048, 0.012, 5, 10]} />
          </mesh>
        );
      })}
      {Array.from({ length: n }, (_, i) => (
        <mesh
          key={i}
          geometry={hojaGeo}
          position={tope}
          rotation={[0, (i / n) * Math.PI * 2 + r() * 0.3, -0.25 + (r() - 0.5) * 0.3]}
          scale={0.75 + r() * 0.25}
          castShadow
          material={matHoja}
        />
      ))}
      <mesh position={[tope.x, tope.y - 0.03, tope.z]} material={matTronco}>
        <sphereGeometry args={[0.07, 8, 6]} />
      </mesh>
      <mesh position={[0, 0.01, 0]} receiveShadow material={matCarton(0.3, 0.3, 'oscuro')}>
        <cylinderGeometry args={[0.13, 0.15, 0.02, 12]} />
      </mesh>
    </group>
  );
};

// ---------- Figurita de plástico de una pieza, con base redonda ----------
// Gorra mostaza, chamarra turquesa, sin cara detallada.
export const Figurita: React.FC<{ pos?: V3; giro?: number; escala?: number; chamarra?: string; gorra?: string | null }> = ({
  pos = [0, 0, 0],
  giro = 0,
  escala = 1,
  chamarra = PALETA.turquesa,
  gorra = PALETA.mostaza,
}) => {
  const piel = matPlastico('#D9A77F');
  const pantalon = matPlastico('#3D4A5C');
  const chamarraM = matPlastico(chamarra);
  const base = matPlastico('#4A4038');
  return (
    <group position={pos} rotation={[0, giro, 0]} scale={escala}>
      <mesh position={[0, 0.012, 0]} castShadow receiveShadow material={base}>
        <cylinderGeometry args={[0.11, 0.115, 0.024, 20]} />
      </mesh>
      {[-0.032, 0.032].map((x) => (
        <mesh key={x} position={[x, 0.11, 0]} castShadow material={pantalon}>
          <capsuleGeometry args={[0.026, 0.15, 4, 8]} />
        </mesh>
      ))}
      <mesh position={[0, 0.27, 0]} castShadow material={chamarraM}>
        <capsuleGeometry args={[0.06, 0.12, 4, 10]} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * 0.075, 0.26, 0.005]} rotation={[0, 0, s * 0.12]} castShadow material={chamarraM}>
          <capsuleGeometry args={[0.022, 0.12, 4, 8]} />
        </mesh>
      ))}
      <mesh position={[0, 0.41, 0]} castShadow material={piel}>
        <sphereGeometry args={[0.052, 14, 12]} />
      </mesh>
      {gorra ? (
        <>
          <mesh position={[0, 0.438, 0]} castShadow material={matPlastico(gorra)}>
            <sphereGeometry args={[0.055, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2]} />
          </mesh>
          <mesh position={[0, 0.44, 0.05]} rotation={[0.15, 0, 0]} castShadow material={matPlastico(gorra)}>
            <boxGeometry args={[0.07, 0.008, 0.06]} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};

// ---------- Polvo de cartón al asentarse una pieza ----------
const matPolvo = new THREE.MeshStandardMaterial({ color: '#cfae82', roughness: 1, transparent: true });
export const Polvo: React.FC<{ en: number; pos?: V3; radio?: number; n?: number; semilla?: string }> = ({
  en,
  pos = [0, 0, 0],
  radio = 0.8,
  n = 14,
  semilla = 'polvo',
}) => {
  const frame = doses(useCurrentFrame());
  const f = frame - en;
  if (f < 0 || f > 26) return null;
  const r = generador(`${semilla}-${en}`);
  const t = f / 26;
  return (
    <group position={pos}>
      {Array.from({ length: n }, (_, i) => {
        const a = (i / n) * Math.PI * 2 + r() * 0.5;
        const v = 0.5 + r() * 0.6;
        const d = radio * (0.4 + t * v);
        const y = 0.02 + Math.sin(Math.min(1, t * 1.6) * Math.PI) * 0.18 * v;
        const s = (0.018 + r() * 0.03) * (1 - t * 0.6);
        return (
          <mesh key={i} position={[Math.cos(a) * d, y, Math.sin(a) * d]} rotation={[r() * 3, r() * 3, r() * 3]} material={matPolvo} scale={s}>
            <boxGeometry args={[1, 0.3, 1]} />
          </mesh>
        );
      })}
    </group>
  );
};

// ---------- Pieza que cae, se asienta con un rebote corto y levanta polvo ----------
export const Pieza: React.FC<{
  id: string;
  en: number; // cuadro (local) en que empieza a caer
  alto?: number;
  pos?: V3;
  giro?: number;
  polvo?: number; // radio del polvo; 0 = sin polvo
  children: React.ReactNode;
  tiembla?: number;
}> = ({ id, en, alto = 1.4, pos = [0, 0, 0], giro = 0, polvo = 0.7, children, tiembla = 1 }) => {
  const frame = useCurrentFrame();
  const c = caida(frame, en, alto);
  if (!c.visible) return null;
  const j = temblor(id, frame, c.tocada ? tiembla : 0);
  return (
    <>
      <group position={[pos[0] + j.x, pos[1] + c.y + j.y, pos[2] + j.z]} rotation={[0, giro + j.giro, 0]} scale={[1 + c.aplasta * 0.5, 1 - c.aplasta, 1 + c.aplasta * 0.5]}>
        {children}
      </group>
      {polvo > 0 ? <Polvo en={en + 12} pos={pos} radio={polvo} semilla={id} /> : null}
    </>
  );
};

// ---------- Etiqueta de papel (con palillo opcional) ----------
export const Etiqueta: React.FC<{
  texto: string;
  pos?: V3;
  giro?: [number, number, number];
  ancho?: number;
  fondo?: string;
  tinta?: string;
  palillo?: number; // alto del palillo; 0 = pegada
}> = ({ texto, pos = [0, 0, 0], giro = [0, 0, 0], ancho = 1.4, fondo, tinta, palillo = 0 }) => {
  const tex = texEtiqueta(texto, { fondo, tinta });
  const mat = useMemo(
    () => new THREE.MeshStandardMaterial({ map: tex, transparent: true, alphaTest: 0.4, roughness: 0.9, side: THREE.DoubleSide }),
    [tex],
  );
  return (
    <group position={pos} rotation={giro}>
      <mesh position={[0, palillo, 0]} castShadow material={mat}>
        <planeGeometry args={[ancho, ancho / 2]} />
      </mesh>
      {palillo > 0 ? (
        <mesh position={[0, palillo / 2, -0.03]} castShadow>
          <cylinderGeometry args={[0.015, 0.015, palillo + ancho / 4, 6]} />
          <meshStandardMaterial color="#D9B98A" roughness={0.8} />
        </mesh>
      ) : null}
    </group>
  );
};

// Hoja de cartulina plana (para cajas, letreros y fondos).
export const Hoja: React.FC<{ pos?: V3; giro?: [number, number, number]; w: number; h: number; color?: string }> = ({
  pos = [0, 0, 0],
  giro = [0, 0, 0],
  w,
  h,
  color = PALETA.crema,
}) => {
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ map: texCartulina(color), roughness: 0.9, side: THREE.DoubleSide }), [color]);
  return (
    <mesh position={pos} rotation={giro} castShadow receiveShadow material={mat}>
      <planeGeometry args={[w, h]} />
    </mesh>
  );
};
