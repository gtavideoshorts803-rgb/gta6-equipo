import { random } from 'remotion';

// Todo el azar sale de random("semilla") de Remotion: el mismo cuadro sale idéntico siempre.
// Para texturas (miles de valores) se siembra un generador rápido con un solo random(semilla).
export const azar = (semilla: string) => random(semilla);

export const generador = (semilla: string) => {
  let a = Math.floor(random(semilla) * 4294967296) >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

// Valor entre a y b.
export const entre = (semilla: string, a: number, b: number) => a + (b - a) * random(semilla);
