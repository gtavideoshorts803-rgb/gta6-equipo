// Tiempos que salen de la voz (src/data/tiempos.json, lo escribe scripts/voz.py).
import datos from '../data/tiempos.json';
import { palabraEn } from './plan';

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

// Cuadro (dentro de la escena) en que empieza la palabra dicha. n = cuál de las repetidas.
export const enPalabra = (id: number, palabra: string, n = 0, finDe = false) =>
  palabraEn(escena(id), palabra, TIEMPOS.fps, n, finDe);
