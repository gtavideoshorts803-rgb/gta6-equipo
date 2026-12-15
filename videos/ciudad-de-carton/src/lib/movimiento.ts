import { Easing, interpolate } from 'remotion';
import { azar } from './azar';

export const FPS = 30;

// Stop motion «a doses»: los objetos cambian de posición cada 2 cuadros (15 por segundo).
export const doses = (frame: number) => Math.floor(frame / 2) * 2;

// Temblor mínimo de posición y giro, distinto por objeto y por pose.
export const temblor = (id: string, frame: number, fuerza = 1) => {
  const f = doses(frame);
  const r = (k: string) => (azar(`${id}-${k}-${f}`) - 0.5) * 2;
  return {
    x: r('x') * 0.004 * fuerza,
    y: r('y') * 0.002 * fuerza,
    z: r('z') * 0.004 * fuerza,
    giro: r('g') * 0.006 * fuerza,
  };
};

export const suave = Easing.bezier(0.45, 0, 0.25, 1); // arranque y frenado suaves
export const salida = Easing.bezier(0.2, 0.7, 0.3, 1);

// De 0 a 1 entre dos cuadros, con arranque y frenado suaves.
export const avance = (frame: number, a: number, b: number, easing = suave) =>
  b <= a ? (frame >= a ? 1 : 0) : interpolate(frame, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing });

export const mezcla = (a: number, b: number, t: number) => a + (b - a) * t;
export const mezcla3 = (a: number[], b: number[], t: number) => a.map((v, i) => v + (b[i] - v) * t);

// Una pieza que cae desde «alto» y se asienta con un rebote corto.
// Devuelve la altura sobre su lugar (0 = asentada) y cuánto se aplasta al tocar.
export const caida = (frame: number, inicio: number, alto = 1.2, duracion = 12) => {
  const f = doses(frame) - inicio;
  if (f < 0) return { y: alto, visible: false, aplasta: 0, tocada: false };
  const t = f / duracion;
  if (t < 1) return { y: alto * (1 - t * t), visible: true, aplasta: 0, tocada: false };
  const r = f - duracion; // rebote: dos golpecitos que se apagan
  const rebote = Math.max(0, Math.sin((r / 6) * Math.PI)) * alto * 0.06 * Math.exp(-r / 6);
  const aplasta = r < 4 ? (1 - r / 4) * 0.08 : 0;
  return { y: r < 12 ? rebote : 0, visible: true, aplasta, tocada: true };
};

// Cuadro en que la pieza toca la mesa (para el polvo y el sonido).
export const toque = (inicio: number, duracion = 12) => inicio + duracion;

// Camino de cámara por puntos clave, fluido a 30 fps.
export type Toma = { f: number; pos: number[]; mira: number[]; fov?: number };
export const camino = (frame: number, tomas: Toma[]) => {
  if (frame <= tomas[0].f) return { ...tomas[0], fov: tomas[0].fov ?? 32 };
  for (let i = 0; i < tomas.length - 1; i++) {
    const a = tomas[i];
    const b = tomas[i + 1];
    if (frame <= b.f) {
      const t = avance(frame, a.f, b.f);
      return { f: frame, pos: mezcla3(a.pos, b.pos, t), mira: mezcla3(a.mira, b.mira, t), fov: mezcla(a.fov ?? 32, b.fov ?? 32, t) };
    }
  }
  const z = tomas[tomas.length - 1];
  return { ...z, fov: z.fov ?? 32 };
};
