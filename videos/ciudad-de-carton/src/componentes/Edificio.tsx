// Edificio de cartón corrugado: paredes con canto visible, fachada de cartulina, ventanas recortadas
// con luz cálida detrás, pestañas dobladas, gotas de pegamento y, por detrás, cinta y palitos.
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { texVentanas, PALETA } from '../lib/texturas';
import { generador } from '../lib/azar';
import { matCarton, matCartulina, matCanto, matLuzVentana, matCinta, matPegamento, matPalito } from './materiales';

export type EdificioProps = {
  pos?: [number, number, number];
  giro?: number;
  w?: number;
  d?: number;
  h?: number;
  color?: string; // cartulina de la fachada; sin color = cartón crudo
  cols?: number;
  filas?: number;
  modo?: 'caja' | 'fachada'; // fachada = solo el frente, sostenido con palitos
  semilla?: string;
  toldo?: string;
  luz?: number; // 0 = ventanas apagadas
  pintado?: boolean; // false = sin cartulina ni luz (cartón sin pintar)
  techo?: boolean;
};

const T = 0.06; // grueso del cartón

const Pared: React.FC<{
  w: number;
  h: number;
  frente: THREE.Material;
  dentro: THREE.Material;
  pos: [number, number, number];
  giro: number;
}> = ({ w, h, frente, dentro, pos, giro }) => {
  const mats = useMemo(() => {
    const c = matCarton(T, h, 'cara');
    const canto = matCanto(w);
    // orden de caras de la caja: +x, -x, +y, -y, +z, -z
    return [c, c, canto, c, frente, dentro];
  }, [w, h, frente, dentro]);
  return (
    <mesh position={pos} rotation={[0, giro, 0]} castShadow receiveShadow material={mats}>
      <boxGeometry args={[w, h, T]} />
    </mesh>
  );
};

export const Edificio: React.FC<EdificioProps> = ({
  pos = [0, 0, 0],
  giro = 0,
  w = 1.6,
  d = 1.4,
  h = 3,
  color,
  cols = 3,
  filas = 5,
  modo = 'caja',
  semilla = 'e',
  toldo,
  luz = 1,
  pintado = true,
  techo = true,
}) => {
  const huecosF = texVentanas(cols, filas, semilla);
  const huecosL = texVentanas(Math.max(1, cols - 1), filas, `${semilla}-l`);
  const pinta = pintado && !!color;
  const frente = pinta ? matCartulina(color!, w, h, huecosF) : matCarton(w, h, 'cara', huecosF);
  const dentro = matCarton(w, h, 'crudo', huecosF);
  const lado = pinta ? matCartulina(color!, d, h, huecosL) : matCarton(d, h, 'cara', huecosL);
  const ladoDentro = matCarton(d, h, 'crudo', huecosL);
  const luzF = matLuzVentana(cols, filas, semilla, luz);
  const luzL = matLuzVentana(Math.max(1, cols - 1), filas, `${semilla}-l`, luz);
  const r = generador(`edificio-${semilla}`);
  const tanque = r() < 0.45;
  const tx = (r() - 0.5) * w * 0.4;

  return (
    <group position={pos} rotation={[0, giro, 0]}>
      {/* frente */}
      <Pared w={w} h={h} frente={frente} dentro={dentro} pos={[0, h / 2, d / 2 - T / 2]} giro={0} />
      {luz > 0 && pintado ? (
        <mesh position={[0, h / 2, d / 2 - T - 0.07]} material={luzF}>
          <planeGeometry args={[w * 0.98, h * 0.98]} />
        </mesh>
      ) : null}
      {modo === 'caja' ? (
        <>
          <Pared w={w} h={h} frente={frente} dentro={dentro} pos={[0, h / 2, -d / 2 + T / 2]} giro={Math.PI} />
          <Pared w={d - 2 * T} h={h} frente={lado} dentro={ladoDentro} pos={[w / 2 - T / 2, h / 2, 0]} giro={Math.PI / 2} />
          <Pared w={d - 2 * T} h={h} frente={lado} dentro={ladoDentro} pos={[-w / 2 + T / 2, h / 2, 0]} giro={-Math.PI / 2} />
          {luz > 0 && pintado ? (
            <>
              <mesh position={[0, h / 2, -d / 2 + T + 0.07]} rotation={[0, Math.PI, 0]} material={luzF}>
                <planeGeometry args={[w * 0.98, h * 0.98]} />
              </mesh>
              <mesh position={[w / 2 - T - 0.07, h / 2, 0]} rotation={[0, Math.PI / 2, 0]} material={luzL}>
                <planeGeometry args={[(d - 2 * T) * 0.98, h * 0.98]} />
              </mesh>
              <mesh position={[-w / 2 + T + 0.07, h / 2, 0]} rotation={[0, -Math.PI / 2, 0]} material={luzL}>
                <planeGeometry args={[(d - 2 * T) * 0.98, h * 0.98]} />
              </mesh>
            </>
          ) : null}
          {techo ? (
            <mesh position={[0, h - 0.05, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow castShadow material={matCarton(w, d, 'oscuro')}>
              <planeGeometry args={[w - 2 * T, d - 2 * T]} />
            </mesh>
          ) : null}
          {tanque && techo ? (
            <mesh position={[tx, h + Math.min(0.16, w * 0.13), 0]} castShadow material={matCartulina(PALETA.crema, 0.6, 0.6)}>
              <cylinderGeometry args={[Math.min(0.16, w * 0.13), Math.min(0.16, w * 0.13), Math.min(0.32, w * 0.26), 16]} />
            </mesh>
          ) : null}
        </>
      ) : (
        <>
          {/* por detrás: cinta y palitos de soporte */}
          {[-0.3, 0.3].map((k, i) => (
            <group key={i}>
              <mesh
                position={[k * w, h * 0.31, d / 2 - T - h * 0.22]}
                rotation={[Math.atan2(0.44, 0.62), 0, 0]}
                castShadow
                material={matPalito()}
              >
                <boxGeometry args={[0.07, Math.hypot(h * 0.62, h * 0.44), 0.035]} />
              </mesh>
              <mesh position={[k * w, h * 0.7, d / 2 - T - 0.006]} rotation={[0, Math.PI, 0.05 * (i ? 1 : -1)]} material={matCinta()}>
                <planeGeometry args={[0.32, 0.5]} />
              </mesh>
            </group>
          ))}
          <mesh position={[0, h * 0.32, d / 2 - T - 0.006]} rotation={[0, Math.PI, 0.03]} material={matCinta()}>
            <planeGeometry args={[w * 0.7, 0.18]} />
          </mesh>
        </>
      )}
      {/* pestaña doblada al pie de la fachada y gotas de pegamento */}
      <mesh position={[0, 0.004, d / 2 + 0.07]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={matCarton(w, 0.14, 'oscuro')}>
        <planeGeometry args={[w * 0.96, 0.14]} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * (w / 2 - 0.05), 0.01, d / 2 + 0.04]} scale={[1, 0.3, 1]} material={matPegamento()}>
          <sphereGeometry args={[Math.min(0.03, w * 0.025), 10, 8]} />
        </mesh>
      ))}
      {toldo ? (
        <mesh position={[0, h * 0.17, d / 2 + 0.16]} rotation={[0.35, 0, 0]} castShadow material={matCartulina(toldo, w, 0.4)}>
          <boxGeometry args={[w * 0.8, 0.03, 0.36]} />
        </mesh>
      ) : null}
    </group>
  );
};
