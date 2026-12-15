// Escena 1 · Gancho: avenida en miniatura a ras de calle, figurita de espaldas.
// En «dale la vuelta» la cámara gira 180° y descubre el reverso: cartón crudo, cinta, palitos y mesa vacía.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { Mundo } from '../componentes/Mundo';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { Edificio } from '../componentes/Edificio';
import { Calle, Acera } from '../componentes/Ciudad';
import { Coche, Figurita, Palmera } from '../componentes/Piezas';
import { COLORES_FACHADA } from '../componentes/materiales';
import { PALETA } from '../lib/texturas';
import { generador } from '../lib/azar';
import { avance, doses, mezcla, mezcla3, temblor } from '../lib/movimiento';

import { enPalabra } from '../lib/tiempos';

const ID = 1;

// Fachadas de los dos lados de la avenida (solo el frente, como escenografía).
const fachadas = (() => {
  const r = generador('avenida');
  const out: { x: number; z: number; w: number; h: number; color: string; lado: number; toldo?: string; cols: number }[] = [];
  for (const lado of [-1, 1]) {
    let z = 3.2;
    let k = 0;
    while (z > -9) {
      const w = 1.3 + r() * 0.8;
      const h = 1.9 + Math.pow(r(), 1.3) * 2.8;
      out.push({
        x: lado * 1.55,
        z: z - w / 2,
        w,
        h,
        color: COLORES_FACHADA[(k + (lado > 0 ? 2 : 0)) % COLORES_FACHADA.length],
        lado,
        toldo: r() < 0.5 ? [PALETA.coral, PALETA.turquesa, PALETA.mostaza][Math.floor(r() * 3)] : undefined,
        cols: w > 1.7 ? 4 : 3,
      });
      z -= w + 0.04;
      k++;
    }
  }
  return out;
})();

// Telón de fondo: siluetas de edificios recortadas al final de la avenida.
const telon = (() => {
  const r = generador('telon');
  return Array.from({ length: 9 }, (_, i) => ({ x: (i - 4) * 1.25 + (r() - 0.5) * 0.3, h: 2.5 + r() * 3.5, w: 1.2 + r() * 0.4, c: COLORES_FACHADA[i % 6] }));
})();

export const Escena01: React.FC = () => {
  const frame = useCurrentFrame();
  const fVuelta = enPalabra(ID, 'vuelta') - 4;
  const fFin = enPalabra(ID, 'cartón', 0, true) + 24;
  // Giro de 180° alrededor de la ciudad (como una mesa giratoria): empieza a ras de calle
  // detrás de la figurita y termina detrás del telón de fondo, donde solo hay cartón crudo.
  const C = [0, 0, -3.4];
  const g = avance(frame, fVuelta, fFin);
  const sigue = avance(frame, fFin, fFin + 240, (t) => t);
  const th = Math.PI * g + 0.25 * sigue; // ángulo recorrido
  const R = mezcla(9.0, 15.5, Math.sin((g * Math.PI) / 2)) + 0.8 * sigue;
  const pos = [
    -Math.sin(th) * R + 0.05 * (1 - g),
    mezcla(0.8, 5.2, Math.sin((g * Math.PI) / 2)) + 0.3 * sigue,
    C[2] + Math.cos(th) * R - frame * 0.003 * (1 - g),
  ];
  const mira = mezcla3([0, -0.02, 1.6], [0, 1.0, C[2] - 7.3], g);
  const camara = { pos, mira, fov: mezcla(30, 38, g), bokeh: 5 };
  // la lámpara da la vuelta con la cámara, para que el reverso quede iluminado como el frente
  const lx = -7, lz = 6 - C[2];
  const lampara = [lx * Math.cos(th) - lz * Math.sin(th), 11, C[2] + lx * Math.sin(th) + lz * Math.cos(th)];

  // coche que avanza por la avenida (a doses)
  const fc = doses(frame);
  const zc = -7 + (fc % 240) * 0.045;
  const j = temblor('fig1', frame, 0.6);

  const cues: Cue[] = [{ en: fVuelta, tipo: 'zumbido', vol: 0.2, dura: fFin - fVuelta + 6, repite: true }, golpe(fFin, 0.22)];
  return (
    <>
      <Mundo camara={camara} objetivo={[0, 0, C[2]]} lampara={lampara}>
        <Calle pos={[0, 0, -3]} largo={14} ancho={2.3} />
        <Acera pos={[-1.38, 0, -3]} largo={14} />
        <Acera pos={[1.38, 0, -3]} largo={14} />
        {fachadas.map((f, i) => (
          <Edificio
            key={i}
            modo="fachada"
            pos={[f.x + f.lado * 0.15, 0, f.z]}
            giro={f.lado < 0 ? Math.PI / 2 : -Math.PI / 2}
            w={f.w}
            d={0.3}
            h={f.h}
            color={f.color}
            cols={f.cols}
            filas={Math.max(3, Math.round(f.h * 1.5))}
            toldo={f.toldo}
            semilla={`av-${i}`}
          />
        ))}
        {telon.map((t, i) => (
          <Edificio key={`t${i}`} modo="fachada" pos={[t.x, 0, -10.2 - (i % 2) * 0.6]} w={t.w} d={0.3} h={t.h} color={t.c} cols={3} filas={Math.round(t.h * 1.4)} semilla={`tel-${i}`} />
        ))}
        {[-2.6, -0.4, 1.8, -5].map((z, i) => (
          <Palmera key={i} pos={[(i % 2 ? 1 : -1) * 1.3, 0.08, z]} alto={1.35 + (i % 3) * 0.2} semilla={`a${i}`} giro={i} />
        ))}
        <Coche pos={[-0.5, 0, zc]} giro={-Math.PI / 2} color={PALETA.turquesa} />
        <Coche pos={[0.55, 0, -1.6]} giro={Math.PI / 2} color={PALETA.coral} />
        <Coche pos={[0.55, 0, -4.4]} giro={Math.PI / 2} color={PALETA.mostaza} />
        <Figurita pos={[0.05 + j.x, 0, 2.4 + j.z]} giro={Math.PI + j.giro * 2} escala={1.1} />
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};
