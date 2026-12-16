// Efectos de sonido sincronizados con lo que pasa en pantalla (archivos de scripts/efectos.py).
// Van fuera del lienzo 3D: cada escena los pone junto a su <Mundo>.
import React from 'react';
import { Audio, Sequence, staticFile } from 'remotion';

export type Tipo =
  | 'carton-0'
  | 'carton-1'
  | 'carton-2'
  | 'cinta'
  | 'canica-0'
  | 'canica-1'
  | 'canica-2'
  | 'chorro'
  | 'traqueteo'
  | 'freno'
  | 'pop'
  | 'zumbido'
  | 'engrane'
  | 'foco';

export type Cue = { en: number; tipo: Tipo; vol?: number; dura?: number; repite?: boolean };

// Golpe de cartón al azar entre sus tres variantes (siempre el mismo para el mismo cuadro).
export const golpe = (en: number, vol = 0.35): Cue => ({ en, tipo: (['carton-0', 'carton-1', 'carton-2'] as const)[Math.abs(Math.round(en)) % 3], vol });

export const Efectos: React.FC<{ cues: Cue[] }> = ({ cues }) => (
  <>
    {cues
      .filter((c) => c.en >= 0)
      .map((c, i) => (
        <Sequence key={i} from={Math.round(c.en)} durationInFrames={c.dura ?? 90} layout="none">
          <Audio src={staticFile(`audio/efectos/${c.tipo}.wav`)} volume={c.vol ?? 0.35} loop={c.repite} />
        </Sequence>
      ))}
  </>
);
