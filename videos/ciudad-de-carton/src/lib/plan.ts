// Dónde empieza y termina cada toma, sin React ni JSON: lo usan el video (Video.tsx) y
// scripts/plan-tomas.ts, que se lo pasa a Blender (blender/plan.json) para animar al ritmo de la voz.
import type { Ancla, Toma } from '../data/tomas';

export type PalabraPlan = { w: string; ini: number; fin: number };
export type EscenaPlan = { id: number; duracion: number; voz: PalabraPlan[] };

// el corte entra un poquito antes de la palabra, para que la imagen ya esté cuando se dice
export const ANTES = 2;

export const limpiaPalabra = (w: string) =>
  w
    .toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[^a-z0-9]/g, '');

// Cuadro (dentro de la escena) en que empieza la palabra dicha. n = cuál de las repetidas.
export const palabraEn = (e: EscenaPlan, palabra: string, fps: number, n = 0, finDe = false) => {
  const objetivo = limpiaPalabra(palabra);
  const hits = e.voz.filter((p) => limpiaPalabra(p.w) === objetivo);
  const p = hits[Math.min(n, hits.length - 1)];
  if (!p) throw new Error(`No está la palabra «${palabra}» en la escena ${e.id}`);
  return Math.round((finDe ? p.fin : p.ini) * fps);
};

const cuadroDe = (e: EscenaPlan, a: Ancla, fps: number) => (a === 0 ? 0 : palabraEn(e, a.p, fps, a.n ?? 0) + (a.mas ?? 0));

// Cada toma de una escena: desde qué cuadro, cuántos dura y dónde empieza cada cuadro de su stop motion.
export const planCon = (e: EscenaPlan, tomas: Toma[], fps: number) => {
  const inicios = tomas.map((t, i) => (i === 0 ? 0 : Math.max(0, cuadroDe(e, t.cuadros[0].en, fps) - ANTES)));
  return tomas.map((t, i) => {
    const desde = inicios[i];
    const hasta = i + 1 < tomas.length ? inicios[i + 1] : e.duracion;
    const cuadros = t.cuadros.map((c, k) => (k === 0 ? 0 : Math.max(1, cuadroDe(e, c.en, fps) - desde)));
    return { toma: t, desde, dura: Math.max(1, hasta - desde), cuadros };
  });
};
