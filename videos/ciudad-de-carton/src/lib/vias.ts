// Las vías de atrás saltan hacia adelante antes de que llegue el tren.
// Hay «cuantas» piezas; cuando el frente del tren entra a una pieza nueva, la de más atrás
// brinca en arco hasta quedar adelante. Todo en cuadros enteros: sale igual siempre.
import { doses } from './movimiento';

export type Tramo = { slot: number; i: number; x: number; alto: number; giro: number; vuelo: number; aterriza: number };

export const tramos = (
  frame: number,
  frente: (f: number) => number, // posición del frente del tren en el cuadro f
  cruce: (k: number) => number, // cuadro en que el frente pasa por k * largo
  largo: number,
  cuantas = 4,
  J = 16,
  atras = 1,
): Tramo[] => {
  const f = doses(frame);
  const n = Math.floor(frente(f) / largo);
  const out: Tramo[] = [];
  for (let s = 0; s < cuantas; s++) {
    const base = n - atras;
    const i = base + ((((s - base) % cuantas) + cuantas) % cuantas);
    // entró a la ventana cuando el frente pasó por (i - cuantas + atras + 1) * largo
    const entra = Math.round(cruce(i - cuantas + atras + 1));
    const t = (f - entra) / J;
    if (t >= 0 && t < 1) {
      const x0 = (i - cuantas + 0.5) * largo;
      const x1 = (i + 0.5) * largo;
      const e = t * t * (3 - 2 * t);
      out.push({ slot: s, i, x: x0 + (x1 - x0) * e, alto: Math.sin(t * Math.PI) * 1.4, giro: Math.sin(t * Math.PI) * 0.5, vuelo: t, aterriza: entra + J });
    } else out.push({ slot: s, i, x: (i + 0.5) * largo, alto: 0, giro: 0, vuelo: 1, aterriza: entra + J });
  }
  return out;
};
