// Escena 9 · El pop-in: una palmera aparece de golpe en el pasto vacío; el tren llega al final de la vía,
// frena en seco y el tramo que faltaba cae tarde. Al final, la etiqueta «POP-IN».
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { Mundo } from '../componentes/Mundo';
import { Palmera, Pieza, Etiqueta, Polvo } from '../componentes/Piezas';
import { Pasto } from '../componentes/Ciudad';
import { Edificio } from '../componentes/Edificio';
import { Via, Tren, LARGO_VIA } from '../componentes/Tren';
import { Efectos, golpe, Cue } from '../componentes/Sonido';
import { PALETA } from '../lib/texturas';
import { avance, camino, doses, mezcla, temblor } from '../lib/movimiento';
import { enPalabra } from '../lib/tiempos';

const ID = 9;
const FIN_VIA = 1.2; // donde se acaba la vía puesta
const PALMA: [number, number, number] = [1.75, 0, -1.25];

// Rebote de «pop»: aparece más grande, se encoge y se asienta (a dobles).
const pop = (t: number) => (t < 0 ? 0 : 1 + 0.32 * Math.exp(-t / 5) * Math.cos(t * 0.95));

export const Escena09: React.FC = () => {
  const frame = useCurrentFrame();
  const f = doses(frame);
  const fNada = enPalabra(ID, 'nada');
  const fTren = enPalabra(ID, 'tren');
  const fAlcanzo = enPalabra(ID, 'alcanzó');
  const fVias = enPalabra(ID, 'vías');
  const fEso = enPalabra(ID, 'eso');
  const fPop = enPalabra(ID, 'pop');

  // el tren llega rápido y frena justo donde se acaba la vía
  const llega = fAlcanzo + 18;
  const ta = avance(f, fTren - 14, llega, (t) => 1 - (1 - t) * (1 - t) * (1 - t));
  const sigue = avance(f, fEso + 8, 217, (t) => t * t) * 1.3;
  const frente = mezcla(-5.4, FIN_VIA - 0.08, ta) + sigue;
  const sacudon = f > llega - 2 ? Math.sin((f - llega) * 0.8) * Math.exp(-(f - llega) / 6) * 0.07 : 0;
  const jt = temblor('tren9', frame, ta < 1 && ta > 0 ? 1.4 : 0.3);
  // el tramo que faltaba cae tarde, cuando el tren ya está parado
  const cae = fVias + 4;

  const cam = camino(frame, [
    { f: 0, pos: [PALMA[0] - 0.1, 1.1, PALMA[2] + 4.3], mira: [PALMA[0], 0.7, PALMA[2]], fov: 34 },
    { f: fNada + 18, pos: [PALMA[0] - 0.15, 1.1, PALMA[2] + 4.1], mira: [PALMA[0], 0.72, PALMA[2]], fov: 34 },
    { f: fTren + 2, pos: [0.5, 1.9, 5.6], mira: [0.6, 0.2, -0.1], fov: 36 },
    { f: fVias + 20, pos: [0.9, 1.85, 5.2], mira: [1.1, 0.2, -0.1], fov: 36 },
    { f: fPop - 6, pos: [1.1, 2.2, 5.6], mira: [1.15, 0.4, -0.45], fov: 36 },
    { f: 217, pos: [1.1, 2.25, 5.8], mira: [1.15, 0.4, -0.45], fov: 36 },
  ]);

  const s = pop(f - fNada);
  const cues: Cue[] = [
    { en: fNada, tipo: 'pop', vol: 0.5 },
    { en: fTren - 14, tipo: 'traqueteo', vol: 0.32, dura: llega - fTren + 14 },
    { en: llega - 8, tipo: 'freno', vol: 0.4 },
    golpe(llega, 0.28),
    golpe(cae + 12, 0.4),
    { en: fEso + 8, tipo: 'traqueteo', vol: 0.22, dura: 217 - fEso - 8 },
    golpe(fPop + 6, 0.32),
  ];

  return (
    <>
      <Mundo camara={{ ...cam, bokeh: 4.5 }} objetivo={[0.8, 0.3, -0.5]} lampara={[-5, 9, 5]}>
        <Pasto pos={[1.7, 0, -1.25]} w={1.8} d={1.3} />
        {s > 0 ? (
          <group position={PALMA} scale={[s, s, s]}>
            <Palmera alto={1.15} semilla="pop9" />
          </group>
        ) : null}
        <Polvo en={fNada} pos={PALMA} radio={0.35} n={8} semilla="pop9" />
        <Edificio pos={[-0.6, 0, -1.6]} w={0.9} d={0.8} h={1.5} color={PALETA.turquesa} cols={3} filas={4} semilla="e9a" />
        <Edificio pos={[-1.9, 0, -1.7]} w={0.8} d={0.8} h={1.0} color={PALETA.mostaza} cols={2} filas={3} semilla="e9b" />
        {/* vías puestas */}
        {[0, 1, 2].map((k) => (
          <Via key={k} pos={[FIN_VIA - LARGO_VIA / 2 - k * LARGO_VIA, 0, 0]} />
        ))}
        {/* el tramo que llega tarde */}
        <Pieza id="via9" en={cae} alto={1.3} pos={[FIN_VIA + LARGO_VIA / 2 + 0.02, 0, 0]} polvo={0.7}>
          <Via />
        </Pieza>
        <group position={[frente - 0.5 + jt.x, 0.1, 0]} rotation={[0, 0, -sacudon]}>
          <Tren />
        </group>
        <Pieza id="popin" en={fPop - 8} alto={1.3} pos={[0.75, 0, -0.75]} polvo={0.3}>
          <Etiqueta texto="POP-IN" giro={[0, 0.05, 0.03]} ancho={0.8} fondo={PALETA.mostaza} palillo={0.95} />
        </Pieza>
      </Mundo>
      <Efectos cues={cues} />
    </>
  );
};
