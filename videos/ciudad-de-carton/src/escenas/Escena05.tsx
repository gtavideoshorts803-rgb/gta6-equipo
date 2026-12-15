// Escena 5 · El truco: trenecito de madera con pocas vías; las de atrás saltan hacia adelante.
// En «el mapa» cada tramo se voltea y se vuelve una loseta de ciudad; con la gente y los coches, igual.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { Mundo } from '../componentes/Mundo';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { Via, Tren, LARGO_VIA } from '../componentes/Tren';
import { Loseta } from '../componentes/Ciudad';
import { Coche, Figurita, Polvo } from '../componentes/Piezas';
import { PALETA } from '../lib/texturas';
import { avance, doses, mezcla, mezcla3, temblor } from '../lib/movimiento';
import { tramos } from '../lib/vias';
import { enPalabra } from '../lib/tiempos';

const ID = 5;
const L = LARGO_VIA;
const X0 = 0.9;
const V = 0.022; // unidades por cuadro
const frente = (f: number) => X0 + V * f;
const cruce = (k: number) => (k * L - X0) / V;
const TIPOS = ['calle', 'calle', 'calle', 'calle'] as const;
const COLORES = [PALETA.coral, PALETA.turquesa, PALETA.mostaza, PALETA.crema];

export const Escena05: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const fMapa = enPalabra(ID, 'mapa') - 4;
  const fGente = enPalabra(ID, 'gente') - 6;
  const xt = frente(f); // tren, a doses
  const xc = frente(frame); // la cámara lo sigue fluida

  const ts = tramos(frame, frente, cruce, L, 4, 16);
  const ciudad = avance(frame, fMapa, fMapa + 50);
  const arriba = avance(frame, fMapa - 10, fMapa + 60);
  const camara = {
    // detrás y arriba del tren, mirando hacia adelante: atrás queda abajo del cuadro y adelante arriba
    pos: mezcla3([xc - 4.6, 4.4, 2.0], [xc - 5.6, 6.6, 2.8], arriba),
    mira: [xc - 1.3, 0, -0.1],
    fov: mezcla(34, 38, arriba),
    bokeh: 5,
  };
  const altoBase = mezcla(0.1, 0.14, ciudad);
  const j = temblor('tren5', frame, 0.5);

  const cues: Cue[] = [
    { en: 0, tipo: 'traqueteo', vol: 0.2, dura: 445, repite: true },
    ...[0, 1, 2, 3].map((k) => golpe(fMapa + k * 7 + 14, 0.26)),
    golpe(fGente + 20, 0.2),
    golpe(fGente + 28, 0.2),
  ];
  return (
    <>
      <Mundo camara={camara} objetivo={[xc, 0, 0]} lampara={[xc - 7, 11, 6]}>
        {ts.map((t) => {
          // cada tramo se voltea a su tiempo y queda como loseta
          const fVolteo = fMapa + t.slot * 7;
          const v = (f - fVolteo) / 14;
          const volteando = v >= 0 && v < 1;
          const esLoseta = f >= fVolteo + 7;
          const salto = volteando ? Math.sin(v * Math.PI) * 0.9 : 0;
          const giroX = volteando ? v * Math.PI : 0;
          const semilla = `l5-${t.i}`;
          return (
            <group key={t.slot}>
              <group position={[t.x, t.alto + salto, 0]} rotation={[giroX, 0, t.giro * 0.4]}>
                {esLoseta ? (
                  <group rotation={[esLoseta && volteando ? Math.PI : 0, 0, 0]}>
                    <Loseta tipo={TIPOS[t.i & 3]} tam={L} giro={Math.PI / 2} semilla={semilla} coche={false} pos={[0, -0.04, 0]} alto={[0.55, 1.25]} />
                  </group>
                ) : (
                  <Via pos={[0, 0, 0]} />
                )}
              </group>
              {/* figuritas y coches: brincan detrás de su loseta, un poquito después */}
              {esLoseta ? <Pasajeros t={t} f={f} fGente={fGente} semilla={semilla} /> : null}
              {t.vuelo >= 1 && f - t.aterriza < 26 ? <Polvo en={t.aterriza} pos={[t.x, 0, 0]} radio={0.9} semilla={semilla} /> : null}
              {volteando && v > 0.95 ? <Polvo en={fVolteo + 14} pos={[t.x, 0, 0]} radio={1.2} semilla={`${semilla}-v`} /> : null}
            </group>
          );
        })}
        <Tren pos={[xt - 0.5 + j.x, altoBase, 0]} figurita={<Figurita escala={0.8} giro={Math.PI / 2} />} />
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};

// Gente y coches de cada loseta. Antes de «gente» van montados en su loseta;
// después, cuando la loseta brinca, ellos se quedan un instante y brincan detrás de ella.
const Pasajeros: React.FC<{ t: ReturnType<typeof tramos>[number]; f: number; fGente: number; semilla: string }> = ({ t, f, fGente }) => {
  const RETRASO = 8;
  const J = 16;
  const s0 = t.aterriza - J; // cuando despegó la loseta
  const desde = (t.i - 4 + 0.5) * LARGO_VIA;
  const hasta = (t.i + 0.5) * LARGO_VIA;
  let x = hasta;
  let y = 0;
  if (f < s0 + RETRASO + J && f >= s0) {
    if (s0 < fGente) {
      x = t.x; // montados en la loseta
      y = t.alto;
    } else if (f < s0 + RETRASO) {
      x = desde; // la loseta se fue: se quedan parados en la mesa
      y = -0.14;
    } else {
      const v = (f - s0 - RETRASO) / J;
      x = desde + (hasta - desde) * (v * v * (3 - 2 * v));
      y = Math.sin(v * Math.PI) * 1.8 - 0.14 * (1 - v);
    }
  }
  return (
    <group position={[x, y + 0.14, 0]}>
      <Figurita pos={[-0.55, 0, 0.62]} giro={0.4} escala={0.7} chamarra={COLORES[(t.i + 1) & 3]} gorra={null} />
      <Figurita pos={[0.35, 0, -0.66]} giro={2.8} escala={0.7} chamarra={COLORES[(t.i + 2) & 3]} gorra={null} />
      <Coche pos={[0.6, 0, 0.66]} giro={0} color={COLORES[t.i & 3]} escala={0.8} />
    </group>
  );
};
