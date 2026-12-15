// Qué imagen de Blender (blender/tomas.py) sale en cada momento y cómo se mueve la cámara.
// Cada toma empieza en una palabra de la voz (la palabra como se dice, ver guion.json → voz).
// Si la toma tiene varios cuadros, es stop motion: cada cuadro empieza en su propia palabra.
// Para otro video: cambia guion.ts, las tomas de blender/tomas.py y esta lista.

export type Movimiento = 'acerca' | 'aleja' | 'izq' | 'der' | 'sube' | 'baja' | 'fijo';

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
    una('01a', 0, 'acerca', { foco: [0.5, 0.48] }),
    una('01b', { p: 'Pues' }, 'der', { sonidos: [{ tipo: 'zumbido', vol: 0.14, dura: 50 }, { tipo: 'cinta', en: 6, vol: 0.12 }] }),
    una('01c', { p: 'Ge' }, 'aleja', { foco: [0.45, 0.45], sonidos: [{ tipo: 'carton-1', en: 4, vol: 0.2 }] }),
  ],
  2: [
    una('02a', 0, 'sube', { sonidos: [{ tipo: 'foco', en: 0, vol: 0.16 }] }),
    una('02b', { p: 'La' }, 'acerca', { foco: [0.5, 0.42], sonidos: [{ tipo: 'carton-0', en: 3, vol: 0.22 }] }),
    {
      cuadros: [
        { img: '02c-1', en: { p: 'como' } },
        { img: '02c-2', en: { p: 'solo' } },
        { img: '02c-3', en: { p: 'vas' } },
      ],
      mov: 'aleja',
      foco: [0.5, 0.45],
      sonidos: [{ tipo: 'carton', cadaCuadro: true, vol: 0.26 }],
    },
  ],
  3: [
    {
      cuadros: [
        { img: '03a-1', en: 0 },
        { img: '03a-2', en: { p: 'Puertas' } },
        { img: '03a-3', en: { p: 'lentisimas' } },
        { img: '03a-4', en: { p: 'lentisimas', mas: 18 } },
      ],
      mov: 'acerca',
      foco: [0.45, 0.5],
      sonidos: [{ tipo: 'engrane', en: 0, vol: 0.06 }, { tipo: 'carton', cadaCuadro: true, vol: 0.12 }],
    },
    una('03b', { p: 'Pasillos' }, 'sube', { sonidos: [{ tipo: 'carton-2', en: 2, vol: 0.2 }] }),
    una('03c', { p: 'Un' }, 'izq', { sonidos: [{ tipo: 'traqueteo', en: 0, vol: 0.16, dura: 75 }] }),
    {
      cuadros: [
        { img: '03d-1', en: { p: 'No', n: 1 } },
        { img: '03d-2', en: { p: 'cargando' } },
      ],
      mov: 'acerca',
      foco: [0.45, 0.42],
      sonidos: [{ tipo: 'engrane', en: 0, vol: 0.22, dura: 120, repite: true }],
    },
  ],
  4: [
    una('04a', 0, 'aleja', { foco: [0.45, 0.4], sonidos: [{ tipo: 'cinta', en: 4, vol: 0.12 }, { tipo: 'carton-0', en: 24, vol: 0.2 }] }),
    una('04b', { p: 'Y' }, 'acerca', { foco: [0.48, 0.45], sonidos: [{ tipo: 'freno', en: 50, vol: 0.28 }] }),
  ],
  5: [
    una('05a', 0, 'der', { sonidos: [{ tipo: 'traqueteo', en: 0, vol: 0.18, dura: 80, repite: true }] }),
    {
      cuadros: [
        { img: '05b-1', en: { p: 'Quitas' } },
        { img: '05b-2', en: { p: 'atras' } },
        { img: '05b-3', en: { p: 'pones' } },
        { img: '05b-4', en: { p: 'antes' } },
      ],
      mov: 'fijo',
      sonidos: [{ tipo: 'carton', cadaCuadro: true, vol: 0.24 }],
    },
    una('05c', { p: 'El' }, 'aleja', { foco: [0.5, 0.5], sonidos: [{ tipo: 'carton-1', en: 10, vol: 0.2 }, { tipo: 'carton-2', en: 18, vol: 0.18 }] }),
    una('05d', { p: 'Con', n: 1 }, 'acerca', { foco: [0.5, 0.5] }),
  ],
  6: [
    una('06a', 0, 'sube', { sonidos: [{ tipo: 'chorro', en: 0, vol: 0.22, dura: 150, repite: true }, { tipo: 'canica-0', en: 12, vol: 0.4 }, { tipo: 'canica-2', en: 30, vol: 0.35 }] }),
    una('06b', { p: 'unas' }, 'acerca', { foco: [0.6, 0.45], sonidos: [{ tipo: 'canica-1', en: 20, vol: 0.4 }] }),
    una('06c', { p: 'Es' }, 'aleja', { foco: [0.5, 0.5], sonidos: [{ tipo: 'chorro', en: 0, vol: 0.18, dura: 90 }] }),
  ],
  7: [
    una('07a', 0, 'acerca', { foco: [0.5, 0.42], sonidos: [{ tipo: 'carton-0', en: 30, vol: 0.18 }] }),
    una('07b', { p: 'Lo' }, 'aleja', { foco: [0.5, 0.4] }),
    una('07c', { p: 'Lo', n: 1 }, 'der', { sonidos: [{ tipo: 'carton-2', en: 6, vol: 0.2 }] }),
    {
      cuadros: [
        { img: '07d-1', en: { p: 'Y', n: 1 } },
        { img: '07d-2', en: { p: 'unas' } },
        { img: '07d-3', en: { p: 'veces' } },
      ],
      mov: 'fijo',
      sonidos: [{ tipo: 'carton', cadaCuadro: true, vol: 0.2 }],
    },
  ],
  8: [
    una('08a', 0, 'acerca', { foco: [0.32, 0.4] }),
    una('08b', { p: 'de', n: 2 }, 'acerca', { foco: [0.5, 0.5], sonidos: [{ tipo: 'cinta', en: 0, vol: 0.1 }] }),
    una('08c', { p: 'Ese' }, 'acerca', { foco: [0.48, 0.42] }),
    {
      cuadros: [
        { img: '08d-1', en: { p: 'Te' } },
        { img: '08d-2', en: { p: 'cambian' } },
      ],
      mov: 'acerca',
      foco: [0.4, 0.4],
      sonidos: [{ tipo: 'carton', cadaCuadro: true, vol: 0.34 }],
    },
  ],
  9: [
    {
      cuadros: [
        { img: '09a-1', en: 0 },
        { img: '09a-2', en: { p: 'nada' } },
        { img: '09a-3', en: { p: 'nada', mas: 3 } },
        { img: '09a-4', en: { p: 'nada', mas: 6 } },
      ],
      mov: 'fijo',
      sonidos: [{ tipo: 'pop', enCuadro: 1, vol: 0.5 }],
    },
    una('09b', { p: 'El' }, 'izq', { sonidos: [{ tipo: 'traqueteo', en: 0, vol: 0.26, dura: 30 }, { tipo: 'freno', en: 26, vol: 0.34 }, { tipo: 'carton-1', en: 34, vol: 0.3 }] }),
    una('09c', { p: 'Eso' }, 'aleja', { foco: [0.5, 0.5], sonidos: [{ tipo: 'pop', en: 4, vol: 0.3 }] }),
  ],
  10: [
    {
      cuadros: [
        { img: '10a-1', en: 0 },
        { img: '10a-2', en: { p: 'pieza' } },
        { img: '10a-3', en: { p: 'pieza', n: 1 } },
      ],
      mov: 'sube',
      sonidos: [{ tipo: 'carton', cadaCuadro: true, vol: 0.28 }],
    },
    una('10b', { p: 'Sigueme' }, 'acerca', { foco: [0.5, 0.42], sonidos: [{ tipo: 'foco', en: 0, vol: 0.2 }] }),
  ],
};
