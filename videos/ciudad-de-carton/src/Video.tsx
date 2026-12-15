// El video completo: cada escena dura lo que su voz (más aire), con su voz, sus efectos y sus subtítulos.
// Si existe public/audio/musica.mp3, suena de fondo y baja unos 12 dB mientras habla la voz.
import React from 'react';
import { AbsoluteFill, Audio, Sequence, getStaticFiles, staticFile } from 'remotion';
import { TIEMPOS } from './lib/tiempos';
import { Subtitulos } from './componentes/Subtitulos';
import { Pelicula } from './componentes/Pelicula';
import { Letra } from './componentes/Letra';
import { ESCENAS_3D } from './escenas';

export const Escena: React.FC<{ id: number; subtitulos?: boolean }> = ({ id, subtitulos = true }) => {
  const e = TIEMPOS.escenas.find((x) => x.id === id)!;
  const Comp = ESCENAS_3D[id];
  return (
    <AbsoluteFill style={{ background: '#1d1713' }}>
      {Comp ? <Comp /> : null}
      <Pelicula />
      {subtitulos ? <Subtitulos subs={e.subs} semilla={`sub-${id}`} /> : null}
    </AbsoluteFill>
  );
};

// Volumen de la música cuadro por cuadro: 0.25 sin voz, 12 dB menos con voz, con rampas suaves.
const MUSICA = 0.25;
const CON_VOZ = MUSICA * Math.pow(10, -12 / 20);
const volumenMusica = (() => {
  const fps = TIEMPOS.fps;
  const habla = new Uint8Array(TIEMPOS.total);
  for (const e of TIEMPOS.escenas)
    for (const w of e.voz) {
      const a = Math.max(0, e.inicio + Math.floor(w.ini * fps) - 6);
      const b = Math.min(TIEMPOS.total - 1, e.inicio + Math.ceil(w.fin * fps) + 6);
      for (let k = a; k <= b; k++) habla[k] = 1;
    }
  const v = new Float32Array(TIEMPOS.total);
  let actual = MUSICA;
  for (let k = 0; k < TIEMPOS.total; k++) {
    const meta = habla[k] ? CON_VOZ : MUSICA;
    actual += (meta - actual) * 0.18;
    v[k] = actual;
  }
  // entra y sale despacito
  for (let k = 0; k < 20 && k < TIEMPOS.total; k++) {
    v[k] *= k / 20;
    v[TIEMPOS.total - 1 - k] *= k / 20;
  }
  return v;
})();

export const Video: React.FC = () => {
  const hayMusica = getStaticFiles().some((f) => f.name === 'audio/musica.mp3');
  return (
    <Letra>
      <AbsoluteFill style={{ background: '#1d1713' }}>
        {TIEMPOS.escenas.map((e) => (
          <Sequence key={e.id} from={e.inicio} durationInFrames={e.duracion} name={`${e.id} · ${e.nombre}`}>
            <Escena id={e.id} />
            <Audio src={staticFile(e.audio)} />
          </Sequence>
        ))}
        {hayMusica ? <Audio src={staticFile('audio/musica.mp3')} loop volume={(f) => volumenMusica[Math.min(f, TIEMPOS.total - 1)]} /> : null}
      </AbsoluteFill>
    </Letra>
  );
};
