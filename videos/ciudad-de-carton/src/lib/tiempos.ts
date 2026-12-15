// Tiempos que salen de la voz (src/data/tiempos.json, lo escribe scripts/voz.py).
import datos from '../data/tiempos.json';

export type Palabra = { w: string; ini: number; fin: number };
export type DatosEscena = {
  id: number;
  nombre: string;
  inicio: number;
  duracion: number;
  audio: string;
  vozSeg: number;
  voz: Palabra[];
  subs: Palabra[];
};

export const TIEMPOS = datos as unknown as { fps: number; total: number; escenas: DatosEscena[] };
export const escena = (id: number) => TIEMPOS.escenas.find((e) => e.id === id)!;

const limpia = (w: string) =>
  w
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]/g, '');

// Cuadro (dentro de la escena) en que empieza la palabra dicha. n = cuál de las repetidas.
export const enPalabra = (id: number, palabra: string, n = 0, finDe = false) => {
  const e = escena(id);
  const objetivo = limpia(palabra);
  const hits = e.voz.filter((p) => limpia(p.w) === objetivo);
  const p = hits[Math.min(n, hits.length - 1)];
  if (!p) throw new Error(`No está la palabra «${palabra}» en la escena ${id}`);
  return Math.round((finDe ? p.fin : p.ini) * TIEMPOS.fps);
};
