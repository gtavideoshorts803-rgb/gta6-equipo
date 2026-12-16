// El video completo: las imágenes de la maqueta (Blender) con su movimiento de cámara, el stop motion,
// la voz, los efectos y los subtítulos. Cada escena dura lo que su voz; cada toma empieza en su palabra.
// Si existe public/audio/musica.mp3, suena de fondo y baja unos 12 dB mientras habla la voz.
import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, Sequence, getStaticFiles, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { TIEMPOS, escena } from './lib/tiempos';
import { planCon } from './lib/plan';
import { TOMAS, type Toma } from './data/tomas';
import { Subtitulos } from './componentes/Subtitulos';
import { Pelicula } from './componentes/Pelicula';
import { Letra } from './componentes/Letra';
import { Efectos, golpe, type Cue, type Tipo } from './componentes/Sonido';
import { azar } from './lib/azar';
import ANIMADAS from './data/anim.json';

// Tomas animadas en Blender (stop motion): cuántos cuadros tienen, a cuántos por segundo y sus efectos.
type Animada = { n: number; fps: number; eventos: { t: number; tipo: string; vol?: number; dura?: number }[] };
const ANIM = ANIMADAS as unknown as Record<string, Animada>;

const W = 1080;
const H = 1920;
// Dónde empieza y termina cada toma de una escena, y dónde cada cuadro de su stop motion (en cuadros de la escena).
export const planEscena = (id: number) => planCon(escena(id), TOMAS[id], TIEMPOS.fps);

const suave = Easing.inOut(Easing.sin);

// Una toma: la imagen fija (o el cuadro de stop motion que toca) con un movimiento lento de cámara.
export const VistaToma: React.FC<{ toma: Toma; dura: number; cuadros: number[] }> = ({ toma, dura, cuadros }) => {
  const f = useCurrentFrame();
  let k = 0;
  cuadros.forEach((c, i) => {
    if (f >= c) k = i;
  });
  const img = toma.cuadros[k].img;
  const anim = ANIM[img];
  // en una toma animada, el cuadro de Blender que toca (a 12 por segundo, como stop motion)
  const ka = anim ? Math.min(anim.n - 1, Math.floor((f / 30) * anim.fps)) : 0;
  const src = anim ? `anim/${img}/${String(ka).padStart(3, '0')}.jpg` : `tomas/${img}.jpg`;
  const t = suave(interpolate(f, [0, Math.max(1, dura - 1)], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const [fx, fy] = toma.foco ?? [0.5, 0.5];
  let z = 1;
  let tx = 0;
  let ty = 0;
  const m = toma.mov;
  if (m === 'acerca') z = 1 + 0.075 * t;
  if (m === 'aleja') z = 1.075 - 0.075 * t;
  if (m === 'fijo') z = 1.02 + 0.015 * t;
  if (m === 'nada') z = 1;
  if (m === 'izq' || m === 'der' || m === 'sube' || m === 'baja') {
    z = 1.075;
    const ax = ((z - 1) * W) / 2 * 0.9;
    const ay = ((z - 1) * H) / 2 * 0.9;
    if (m === 'izq') tx = interpolate(t, [0, 1], [-ax, ax]);
    if (m === 'der') tx = interpolate(t, [0, 1], [ax, -ax]);
    if (m === 'sube') ty = interpolate(t, [0, 1], [-ay, ay]);
    if (m === 'baja') ty = interpolate(t, [0, 1], [ay, -ay]);
  }
  // al entrar la toma, un empujoncito de cámara: el corte se siente
  z *= 1 + 0.03 * (1 - Easing.out(Easing.cubic)(Math.min(1, f / 9)));
  // el stop motion de verdad parpadea un poquito entre foto y foto
  const brillo =
    toma.cuadros.length > 1 ? 1 + (azar(`parpadeo-${img}`) - 0.5) * 0.03 : anim ? 1 + (azar(`parpadeo-${img}-${ka}`) - 0.5) * 0.016 : 1;
  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: '#1d1713' }}>
      <Img
        src={staticFile(src)}
        style={{
          width: W,
          height: H,
          transform: `translate(${tx}px, ${ty}px) scale(${z})`,
          transformOrigin: `${fx * 100}% ${fy * 100}%`,
          filter: brillo !== 1 ? `brightness(${brillo})` : undefined,
        }}
      />
    </AbsoluteFill>
  );
};

const CARTON: Tipo[] = ['carton-0', 'carton-1', 'carton-2'];

// Los efectos de sonido de una escena, sacados de sus tomas.
const sonidosEscena = (id: number): Cue[] => {
  const cues: Cue[] = [];
  for (const p of planEscena(id)) {
    // los de la animación caen justo en lo que pasa (blender/animadas.py)
    for (const ev of ANIM[p.toma.cuadros[0].img]?.eventos ?? []) {
      const en = p.desde + Math.round(ev.t * 30);
      if (en < p.desde + p.dura) cues.push({ en, tipo: ev.tipo as Tipo, vol: ev.vol, dura: ev.dura });
    }
    for (const s of p.toma.sonidos ?? []) {
      if (s.cadaCuadro) {
        p.cuadros.slice(1).forEach((c) => cues.push(golpe(p.desde + c, s.vol ?? 0.25)));
        continue;
      }
      const en = p.desde + (s.enCuadro !== undefined ? p.cuadros[s.enCuadro] : s.en ?? 0);
      const tipo = (s.tipo === 'carton' ? CARTON[Math.abs(en) % 3] : s.tipo) as Tipo;
      cues.push({ en, tipo, vol: s.vol, dura: s.dura, repite: s.repite });
    }
  }
  return cues;
};

export const Escena: React.FC<{ id: number; subtitulos?: boolean }> = ({ id, subtitulos = true }) => {
  const e = escena(id);
  return (
    <AbsoluteFill style={{ background: '#1d1713' }}>
      {planEscena(id).map((p, i) => (
        <Sequence key={i} from={p.desde} durationInFrames={p.dura} name={p.toma.cuadros.map((c) => c.img).join(' ')}>
          <VistaToma toma={p.toma} dura={p.dura} cuadros={p.cuadros} />
        </Sequence>
      ))}
      <Pelicula />
      {subtitulos ? <Subtitulos subs={e.subs} semilla={`sub-${id}`} /> : null}
      <Efectos cues={sonidosEscena(id)} />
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
