// Qué imagen de Blender (blender/tomas.py) sale en cada momento y cómo se mueve la cámara.
// Cada toma empieza en una palabra de la voz (la palabra como se dice, ver guion.json → voz).
// Si la toma tiene varios cuadros, es stop motion: cada cuadro empieza en su propia palabra.
// Para otro video: cambia guion.ts, las tomas de blender/tomas.py y esta lista.

// nada: la cámara ya se mueve en Blender (toma animada)
export type Movimiento = 'acerca' | 'aleja' | 'izq' | 'der' | 'sube' | 'baja' | 'fijo' | 'nada';

// En qué momento: una palabra (y cuál de las repetidas) más unos cuadros de ajuste.
export type Ancla = { p: string; n?: number; mas?: number } | 0;

export type Cuadro = { img: string; en: Ancla };

export type Toma = {
  cuadros: Cuadro[];
  mov: Movimiento;
  // punto que queda fijo al acercar o alejar (fracción de la imagen)
  foco?: [number, number];
  // efectos de sonido: en (cuadros desde que empieza la toma) o enCuadro (cuando sale ese cuadro del stop motion);
  // cadaCuadro: un golpe de cartón cada vez que cambia el cuadro. «carton» elige una de sus tres variantes.
  sonidos?: { tipo: string; en?: number; enCuadro?: number; vol?: number; dura?: number; repite?: boolean; cadaCuadro?: boolean }[];
};

const una = (img: string, en: Ancla, mov: Movimiento, extra: Partial<Toma> = {}): Toma => ({ cuadros: [{ img, en }], mov, ...extra });

export const TOMAS: Record<number, Toma[]> = {
  1: [
    una('01a', 0, 'acerca', { foco: [0.5, 0.5] }),
    una('01b', { p: 'Pues' }, 'nada', { sonidos: [{ tipo: 'zumbido', vol: 0.14, dura: 55 }, { tipo: 'cinta', en: 58, vol: 0.12 }] }),
    una('01c', { p: 'Ge' }, 'aleja', { foco: [0.45, 0.45] }),
  ],
  2: [
    una('02a', 0, 'sube'),
    una('02b', { p: 'La' }, 'acerca', { foco: [0.5, 0.42] }),
    una('02c', { p: 'como' }, 'aleja', { foco: [0.5, 0.45] }),
  ],
  3: [
    una('03a', 0, 'acerca', { foco: [0.45, 0.5] }),
    una('03b', { p: 'Pasillos' }, 'sube'),
    una('03c', { p: 'Un' }, 'izq', { sonidos: [{ tipo: 'traqueteo', en: 0, vol: 0.16, dura: 75 }] }),
    una('03d', { p: 'No', n: 1 }, 'acerca', { foco: [0.45, 0.42], sonidos: [{ tipo: 'engrane', en: 0, vol: 0.22, dura: 120, repite: true }] }),
  ],
  4: [
    una('04a', 0, 'aleja', { foco: [0.45, 0.4] }),
    una('04b', { p: 'Y' }, 'acerca', { foco: [0.48, 0.45] }),
  ],
  5: [
    una('05a', 0, 'der', { sonidos: [{ tipo: 'traqueteo', en: 0, vol: 0.18, dura: 80, repite: true }] }),
    una('05b', { p: 'Quitas' }, 'fijo', { sonidos: [{ tipo: 'traqueteo', en: 0, vol: 0.12, dura: 110, repite: true }] }),
    una('05c', { p: 'El' }, 'aleja', { foco: [0.5, 0.5] }),
    una('05d', { p: 'Con', n: 1 }, 'acerca', { foco: [0.5, 0.5] }),
  ],
  6: [
    una('06a', 0, 'sube', { sonidos: [{ tipo: 'chorro', en: 0, vol: 0.22, dura: 150, repite: true }, { tipo: 'canica-0', en: 12, vol: 0.4 }, { tipo: 'canica-2', en: 30, vol: 0.35 }] }),
    una('06b', { p: 'unas' }, 'acerca', { foco: [0.6, 0.45] }),
    una('06c', { p: 'Es' }, 'aleja', { foco: [0.5, 0.5] }),
  ],
  7: [
    una('07a', 0, 'acerca', { foco: [0.5, 0.42] }),
    una('07b', { p: 'Lo' }, 'aleja', { foco: [0.5, 0.4] }),
    una('07c', { p: 'Lo', n: 1 }, 'der'),
    una('07d', { p: 'Y', n: 1 }, 'fijo'),
  ],
  8: [
    una('08a', 0, 'acerca', { foco: [0.32, 0.4] }),
    una('08b', { p: 'de', n: 2 }, 'nada'),
    una('08c', { p: 'Ese' }, 'acerca', { foco: [0.48, 0.42] }),
    una('08d', { p: 'Te' }, 'nada'),
  ],
  9: [
    una('09a', 0, 'fijo'),
    una('09b', { p: 'El' }, 'izq', { sonidos: [{ tipo: 'traqueteo', en: 0, vol: 0.26, dura: 30 }] }),
    una('09c', { p: 'Eso' }, 'aleja', { foco: [0.5, 0.5] }),
  ],
  10: [
    una('10a', 0, 'sube'),
    una('10b', { p: 'Sigueme' }, 'acerca', { foco: [0.5, 0.42] }),
  ],
};
