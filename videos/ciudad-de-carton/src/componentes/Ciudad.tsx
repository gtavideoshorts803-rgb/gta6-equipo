// Ciudad repetida (InstancedMesh), calles de lija, aceras, mar de resina y losetas de ciudad.
import React, { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { texFachada, texLija, texAserrin, texResina, texCartulina, PALETA } from '../lib/texturas';
import { generador } from '../lib/azar';
import { matCarton, matCanto } from './materiales';
import { Edificio } from './Edificio';
import { Palmera, Coche } from './Piezas';

type V3 = [number, number, number];

export type Lote = { x: number; z: number; w: number; d: number; h: number; v?: number };

// Muchos edificios iguales de lejos: una sola malla repetida por variante de fachada.
const matsFachada = new Map<number, THREE.Material[]>();
const fachadaMats = (v: number) => {
  if (!matsFachada.has(v)) {
    const t = texFachada(`f${v}`);
    const lado = new THREE.MeshStandardMaterial({
      map: t.map,
      emissiveMap: t.emisiva,
      emissive: new THREE.Color('#ffb060'),
      emissiveIntensity: 0.9,
      roughness: 0.92,
    });
    const techo = matCarton(1, 1, 'oscuro');
    matsFachada.set(v, [lado, lado, techo, techo, lado, lado]);
  }
  return matsFachada.get(v)!;
};
const caja = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);

export const CiudadRepetida: React.FC<{ lotes: Lote[]; pos?: V3; variantes?: number }> = ({ lotes, pos = [0, 0, 0], variantes = 3 }) => {
  const grupos = useMemo(() => {
    const g: Lote[][] = Array.from({ length: variantes }, () => []);
    lotes.forEach((l, i) => g[(l.v ?? i) % variantes].push(l));
    return g;
  }, [lotes, variantes]);
  return (
    <group position={pos}>
      {grupos.map((ls, v) => (
        <Repetidos key={v} lotes={ls} mats={fachadaMats(v)} />
      ))}
    </group>
  );
};

const Repetidos: React.FC<{ lotes: Lote[]; mats: THREE.Material[] }> = ({ lotes, mats }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    lotes.forEach((l, i) => {
      m.compose(new THREE.Vector3(l.x, 0, l.z), new THREE.Quaternion(), new THREE.Vector3(l.w, l.h, l.d));
      ref.current!.setMatrixAt(i, m);
    });
    ref.current!.instanceMatrix.needsUpdate = true;
    ref.current!.computeBoundingSphere();
  });
  if (!lotes.length) return null;
  return <instancedMesh ref={ref} args={[caja, mats, lotes.length]} castShadow receiveShadow />;
};

// Cuadrícula de lotes al azar (con semilla), dejando libres las calles.
export const lotesCiudad = (semilla: string, nx: number, nz: number, paso = 1.6, alto: [number, number] = [0.8, 3.2]) => {
  const r = generador(semilla);
  const out: Lote[] = [];
  for (let i = 0; i < nx; i++)
    for (let j = 0; j < nz; j++) {
      if (i % 4 === 3 || j % 3 === 2) continue; // calles
      out.push({
        x: (i - nx / 2) * paso + (r() - 0.5) * 0.1,
        z: (j - nz / 2) * paso + (r() - 0.5) * 0.1,
        w: paso * (0.72 + r() * 0.15),
        d: paso * (0.72 + r() * 0.15),
        h: alto[0] + Math.pow(r(), 1.6) * (alto[1] - alto[0]),
        v: Math.floor(r() * 3),
      });
    }
  return out;
};

// Calle de lija con líneas pintadas a mano.
const matsLija = new Map<string, THREE.Material>();
export const matLija = (largo: number, ancho: number, lineas = true) => {
  const k = `${Math.round(largo)}-${Math.round(ancho * 4)}-${lineas}`;
  if (!matsLija.has(k)) {
    const t = texLija(lineas);
    const map = t.map.clone();
    const bump = t.bump.clone();
    const ry = Math.max(1, Math.round(largo / ancho));
    map.repeat.set(1, ry);
    bump.repeat.set(1, ry * 3);
    map.needsUpdate = bump.needsUpdate = true;
    matsLija.set(k, new THREE.MeshStandardMaterial({ map, bumpMap: bump, bumpScale: 2.2, roughness: 0.98 }));
  }
  return matsLija.get(k)!;
};

export const Calle: React.FC<{ pos?: V3; giro?: number; largo: number; ancho?: number; lineas?: boolean }> = ({
  pos = [0, 0, 0],
  giro = 0,
  largo,
  ancho = 1.6,
  lineas = true,
}) => (
  <mesh position={[pos[0], pos[1] + 0.012, pos[2]]} rotation={[-Math.PI / 2, 0, giro]} receiveShadow material={matLija(largo, ancho, lineas)}>
    <planeGeometry args={[ancho, largo]} />
  </mesh>
);

// Acera de cartulina crema, con su canto.
export const Acera: React.FC<{ pos?: V3; giro?: number; largo: number; ancho?: number }> = ({ pos = [0, 0, 0], giro = 0, largo, ancho = 0.45 }) => {
  const mats = useMemo(() => {
    const top = new THREE.MeshStandardMaterial({ map: texCartulina('#E6D6B8'), roughness: 0.9 });
    const c = matCanto(largo);
    return [c, c, top, top, c, c];
  }, [largo]);
  return (
    <mesh position={[pos[0], pos[1] + 0.04, pos[2]]} rotation={[0, giro, 0]} castShadow receiveShadow material={mats}>
      <boxGeometry args={[ancho, 0.08, largo]} />
    </mesh>
  );
};

// Pasto de aserrín.
const matPasto = (() => {
  let m: THREE.Material | null = null;
  return () => {
    if (!m) {
      const t = texAserrin();
      m = new THREE.MeshStandardMaterial({ map: t.map, bumpMap: t.bump, bumpScale: 3, roughness: 1 });
    }
    return m;
  };
})();
export const Pasto: React.FC<{ pos?: V3; w: number; d: number }> = ({ pos = [0, 0, 0], w, d }) => (
  <mesh position={[pos[0], pos[1] + 0.008, pos[2]]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={matPasto()}>
    <planeGeometry args={[w, d]} />
  </mesh>
);

// Mar de resina azul con ondas fijas.
const matMar = (() => {
  let m: THREE.Material | null = null;
  return () => {
    if (!m) {
      const n = texResina();
      n.repeat.set(3, 3);
      m = new THREE.MeshPhysicalMaterial({
        color: '#2F8FA0',
        roughness: 0.08,
        metalness: 0,
        clearcoat: 1,
        clearcoatRoughness: 0.05,
        normalMap: n,
        normalScale: new THREE.Vector2(0.6, 0.6),
      });
    }
    return m;
  };
})();
export const Mar: React.FC<{ pos?: V3; w: number; d: number }> = ({ pos = [0, 0, 0], w, d }) => (
  <mesh position={[pos[0], pos[1] + 0.02, pos[2]]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={matMar()}>
    <planeGeometry args={[w, d]} />
  </mesh>
);

// Loseta de ciudad: cuadro de cartón grueso con calle, pasto, edificios y palmeras.
export type TipoLoseta = 'calle' | 'cruce' | 'parque' | 'playa' | 'vacia';
export const Loseta: React.FC<{ pos?: V3; giro?: number; tipo?: TipoLoseta; tam?: number; semilla?: string; detalle?: boolean; coche?: boolean; alto?: [number, number] }> = ({
  pos = [0, 0, 0],
  giro = 0,
  tipo = 'calle',
  tam = 4,
  semilla = 'l',
  detalle = true,
  coche = true,
  alto = [1, 2.8],
}) => {
  const r = generador(`loseta-${semilla}`);
  const g = 0.14; // grueso de la loseta
  const base = useMemo(() => {
    const c = matCanto(tam);
    const top = matCarton(tam, tam, 'cara');
    return [c, c, top, top, c, c];
  }, [tam]);
  const colores = [PALETA.coral, PALETA.turquesa, PALETA.mostaza, PALETA.crema];
  const edificios: React.ReactNode[] = [];
  if (detalle && (tipo === 'calle' || tipo === 'cruce')) {
    const lados = tipo === 'calle' ? [-1, 1] : [];
    for (const s of lados)
      for (let k = 0; k < 2; k++) {
        const h = alto[0] + r() * (alto[1] - alto[0]);
        edificios.push(
          <Edificio
            key={`${s}${k}`}
            pos={[s * tam * 0.31, g, (k - 0.5) * tam * 0.48]}
            giro={s > 0 ? -Math.PI / 2 : Math.PI / 2}
            w={tam * 0.42}
            d={tam * 0.28}
            h={h}
            cols={2}
            filas={Math.max(2, Math.round(h * 1.6))}
            color={colores[Math.floor(r() * 4)]}
            semilla={`${semilla}-${s}-${k}`}
          />,
        );
      }
    if (tipo === 'cruce')
      [
        [-1, -1],
        [1, -1],
        [-1, 1],
        [1, 1],
      ].forEach(([a, b], k) => {
        const h = alto[0] + r() * (alto[1] - alto[0]) * 0.8;
        edificios.push(
          <Edificio
            key={`c${k}`}
            pos={[a * tam * 0.31, g, b * tam * 0.31]}
            w={tam * 0.3}
            d={tam * 0.3}
            h={h}
            cols={2}
            filas={Math.max(2, Math.round(h * 1.6))}
            color={colores[k % 4]}
            semilla={`${semilla}-c${k}`}
          />,
        );
      });
  }
  return (
    <group position={pos} rotation={[0, giro, 0]}>
      <mesh position={[0, g / 2, 0]} castShadow receiveShadow material={base}>
        <boxGeometry args={[tam, g, tam]} />
      </mesh>
      {tipo === 'calle' || tipo === 'cruce' ? <Calle pos={[0, g, 0]} largo={tam} ancho={tam * 0.3} /> : null}
      {tipo === 'cruce' ? <Calle pos={[0, g + 0.002, 0]} largo={tam} ancho={tam * 0.3} giro={Math.PI / 2} lineas={false} /> : null}
      {tipo === 'calle' ? (
        <>
          <Pasto pos={[-tam * 0.31, g, 0]} w={tam * 0.38} d={tam} />
          <Pasto pos={[tam * 0.31, g, 0]} w={tam * 0.38} d={tam} />
        </>
      ) : null}
      {tipo === 'cruce' ? <Pasto pos={[0, g - 0.004, 0]} w={tam} d={tam} /> : null}
      {tipo === 'parque' ? (
        <>
          <Pasto pos={[0, g, 0]} w={tam} d={tam} />
          {detalle
            ? [0, 1, 2, 3, 4].map((k) => (
                <Palmera key={k} pos={[(r() - 0.5) * tam * 0.7, g, (r() - 0.5) * tam * 0.7]} alto={1 + r() * 0.8} semilla={`${semilla}${k}`} giro={r() * 6} />
              ))
            : null}
        </>
      ) : null}
      {tipo === 'playa' ? (
        <>
          <mesh position={[0, g + 0.006, tam * 0.2]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[tam, tam * 0.6]} />
            <meshStandardMaterial map={texCartulina('#E8CF9C')} roughness={1} />
          </mesh>
          <Mar pos={[0, g, -tam * 0.3]} w={tam} d={tam * 0.4} />
          {detalle ? <Palmera pos={[tam * 0.25, g, tam * 0.15]} alto={1.5} semilla={`${semilla}p`} /> : null}
        </>
      ) : null}
      {edificios}
      {coche && detalle && tipo === 'calle' && r() < 0.7 ? <Coche pos={[tam * 0.07, g, (r() - 0.5) * tam * 0.6]} giro={Math.PI / 2} color={colores[Math.floor(r() * 3)]} /> : null}
    </group>
  );
};
