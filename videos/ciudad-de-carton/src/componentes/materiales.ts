// Materiales compartidos (se crean una vez por medida y color).
import * as THREE from 'three';
import { texCarton, texCanto, texCartulina, texVentanas, texCinta, PALETA } from '../lib/texturas';

const cache = new Map<string, THREE.Material>();
const guardar = <T extends THREE.Material>(k: string, f: () => T): T => {
  if (!cache.has(k)) cache.set(k, f());
  return cache.get(k) as T;
};

const repetida = (t: THREE.Texture, rx: number, ry: number) => {
  const c = t.clone();
  c.repeat.set(rx, ry);
  c.needsUpdate = true;
  return c;
};

const r1 = (v: number) => Math.max(0.25, Math.round(v * 4) / 4);

// Cartón corrugado: escala la textura según el tamaño real de la cara (unos 2.5 unidades por repetición).
export const matCarton = (ancho: number, alto: number, variante: 'cara' | 'crudo' | 'oscuro' = 'cara', alpha?: THREE.Texture) => {
  const rx = r1(ancho / 2.5);
  const ry = r1(alto / 2.5);
  return guardar(`carton-${variante}-${rx}-${ry}-${alpha?.uuid ?? ''}`, () => {
    const t = texCarton(variante);
    return new THREE.MeshStandardMaterial({
      map: repetida(t.map, rx, ry),
      bumpMap: repetida(t.bump, rx, ry),
      bumpScale: 1.6,
      roughness: 0.92,
      ...(alpha ? { alphaMap: alpha, alphaTest: 0.5 } : {}),
      side: alpha ? THREE.DoubleSide : THREE.FrontSide,
    });
  });
};

// Cartulina pintada (fachadas de color) sobre el cartón, con ventanas recortadas opcionales.
export const matCartulina = (color: string, ancho: number, alto: number, alpha?: THREE.Texture) => {
  const rx = r1(ancho / 2.5);
  const ry = r1(alto / 2.5);
  return guardar(`cartulina-${color}-${rx}-${ry}-${alpha?.uuid ?? ''}`, () => {
    const t = texCarton('cara');
    return new THREE.MeshStandardMaterial({
      map: repetida(texCartulina(color), rx, ry),
      bumpMap: repetida(t.bump, rx, ry),
      bumpScale: 0.7,
      roughness: 0.88,
      ...(alpha ? { alphaMap: alpha, alphaTest: 0.5 } : {}),
      side: alpha ? THREE.DoubleSide : THREE.FrontSide,
    });
  });
};

export const matCanto = (largo: number) => {
  const rx = r1(largo / 1.2);
  return guardar(`canto-${rx}`, () => new THREE.MeshStandardMaterial({ map: repetida(texCanto(), rx, 1), roughness: 0.95 }));
};

// Papel albanene con luz cálida detrás de las ventanas: brilla solo donde hay ventana.
export const matLuzVentana = (cols: number, filas: number, semilla: string, fuerza = 1) =>
  guardar(`luz-${cols}-${filas}-${semilla}-${fuerza}`, () => {
    const huecos = texVentanas(cols, filas, semilla);
    const luz = texVentanas(cols, filas, semilla, { luz: true });
    // invertimos en un lienzo nuevo (no se toca la textura de los huecos): blanco donde hay ventana
    const c = document.createElement('canvas');
    c.width = c.height = 256;
    const x = c.getContext('2d')!;
    x.filter = 'invert(1)';
    x.drawImage(huecos.image as HTMLCanvasElement, 0, 0);
    const inv = new THREE.CanvasTexture(c);
    return new THREE.MeshStandardMaterial({
      color: '#ffffff',
      map: luz,
      emissive: '#ffffff',
      emissiveMap: luz,
      emissiveIntensity: 1.15 * fuerza,
      roughness: 1,
      alphaMap: inv,
      alphaTest: 0.5,
      side: THREE.DoubleSide,
    });
  });

export const matCinta = () =>
  guardar('cinta', () => new THREE.MeshStandardMaterial({ map: texCinta(), transparent: true, roughness: 0.35, depthWrite: false }));

export const matPegamento = () =>
  guardar('pegamento', () => new THREE.MeshPhysicalMaterial({ color: '#d9cba8', roughness: 0.15, clearcoat: 1, transmission: 0.55, thickness: 0.05 }));

export const matPalito = () => guardar('palito', () => new THREE.MeshStandardMaterial({ color: '#D9B98A', roughness: 0.8 }));

export const matPlastico = (color: string) =>
  guardar(`plastico-${color}`, () => new THREE.MeshPhysicalMaterial({ color, roughness: 0.38, clearcoat: 0.5, clearcoatRoughness: 0.3 }));

export const COLORES_FACHADA = [PALETA.coral, PALETA.turquesa, PALETA.mostaza, PALETA.crema, '#E9C9A0', '#D9886A'];
