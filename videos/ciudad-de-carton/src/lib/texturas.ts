// Texturas hechas por código (canvas), sin imágenes de afuera. Todas salen iguales siempre.
import * as THREE from 'three';
import { generador } from './azar';

export const PALETA = {
  carton: '#C49A6C',
  crema: '#F3E6CF',
  coral: '#F0785A',
  turquesa: '#3FA7A0',
  mostaza: '#E8B04A',
  sombra: '#2B2420',
};

const cache = new Map<string, unknown>();
const guardar = <T,>(k: string, f: () => T): T => {
  if (!cache.has(k)) cache.set(k, f());
  return cache.get(k) as T;
};

type Ctx = CanvasRenderingContext2D;
const lienzo = (w: number, h = w): [HTMLCanvasElement, Ctx] => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return [c, c.getContext('2d')!];
};

const hex = (c: string) => {
  const n = parseInt(c.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};

// Ruido suave (value noise por octavas), de 0 a 1, que se repite en los bordes.
export const ruido = (semilla: string, w: number, h: number, celda: number, octavas = 4) => {
  const r = generador(semilla);
  const out = new Float32Array(w * h);
  let amp = 1;
  let total = 0;
  for (let o = 0; o < octavas; o++) {
    const cw = Math.max(1, Math.round(w / celda));
    const ch = Math.max(1, Math.round(h / celda));
    const g = new Float32Array(cw * ch).map(() => r());
    for (let y = 0; y < h; y++) {
      const gy = (y / h) * ch;
      const y0 = Math.floor(gy) % ch;
      const y1 = (y0 + 1) % ch;
      let fy = gy - Math.floor(gy);
      fy = fy * fy * (3 - 2 * fy);
      for (let x = 0; x < w; x++) {
        const gx = (x / w) * cw;
        const x0 = Math.floor(gx) % cw;
        const x1 = (x0 + 1) % cw;
        let fx = gx - Math.floor(gx);
        fx = fx * fx * (3 - 2 * fx);
        const a = g[y0 * cw + x0] * (1 - fx) + g[y0 * cw + x1] * fx;
        const b = g[y1 * cw + x0] * (1 - fx) + g[y1 * cw + x1] * fx;
        out[y * w + x] += (a * (1 - fy) + b * fy) * amp;
      }
    }
    total += amp;
    amp *= 0.5;
    celda /= 2;
  }
  for (let i = 0; i < out.length; i++) out[i] /= total;
  return out;
};

const aTextura = (c: HTMLCanvasElement, color = true, repetir = true) => {
  const t = new THREE.CanvasTexture(c);
  if (color) t.colorSpace = THREE.SRGBColorSpace;
  if (repetir) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 4;
  t.needsUpdate = true;
  return t;
};

// Pinta pixel por pixel: f devuelve [r, g, b] (0-255) o [r, g, b, a].
const pintar = (ctx: Ctx, w: number, h: number, f: (x: number, y: number, i: number) => number[]) => {
  const img = ctx.createImageData(w, h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = y * w + x;
      const p = f(x, y, i);
      img.data[i * 4] = p[0];
      img.data[i * 4 + 1] = p[1];
      img.data[i * 4 + 2] = p[2];
      img.data[i * 4 + 3] = p[3] ?? 255;
    }
  ctx.putImageData(img, 0, 0);
};

// Cartón corrugado visto de frente: fibras, manchas, el corrugado que se transparenta y motitas.
// Devuelve color y relieve (bump).
export const texCarton = (variante: 'cara' | 'crudo' | 'oscuro' = 'cara') =>
  guardar(`carton-${variante}`, () => {
    const W = 512;
    const base = hex(variante === 'oscuro' ? '#9C7650' : variante === 'crudo' ? '#B98F62' : PALETA.carton);
    const n1 = ruido(`carton-${variante}-m`, W, W, 96);
    const n2 = ruido(`carton-${variante}-f`, W, W, 6, 2);
    const r = generador(`carton-${variante}-p`);
    const [c, ctx] = lienzo(W);
    const [cb, bctx] = lienzo(W);
    const flauta = 10; // separación del corrugado, en pixeles
    const rel: number[] = [];
    pintar(ctx, W, W, (x, y, i) => {
      const ola = 0.5 + 0.5 * Math.cos((x / flauta) * Math.PI * 2);
      const fibra = n2[i] - 0.5;
      const mancha = n1[i] - 0.5;
      const k = 1 + mancha * 0.22 + fibra * 0.12 + (ola - 0.5) * 0.06 + (r() - 0.5) * 0.05;
      rel[i] = 0.5 + (ola - 0.5) * 0.5 + fibra * 0.25;
      return [base[0] * k, base[1] * k, base[2] * k];
    });
    // motitas de fibra oscura y clara
    for (let k = 0; k < 900; k++) {
      ctx.fillStyle = r() < 0.6 ? 'rgba(70,45,20,0.35)' : 'rgba(240,220,180,0.3)';
      const x = r() * W;
      const y = r() * W;
      ctx.fillRect(x, y, 1 + r() * 2.5, 0.6 + r());
    }
    pintar(bctx, W, W, (_x, _y, i) => {
      const v = Math.max(0, Math.min(255, rel[i] * 255));
      return [v, v, v];
    });
    return { map: aTextura(c), bump: aTextura(cb, false) };
  });

// Canto del cartón cortado: dos capas lisas y la ola del corrugado en medio.
export const texCanto = () =>
  guardar('canto', () => {
    const W = 256;
    const H = 64;
    const [c, ctx] = lienzo(W, H);
    ctx.fillStyle = '#6E5234';
    ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = '#D2AE80';
    ctx.fillRect(0, 0, W, 10);
    ctx.fillRect(0, H - 10, W, 10);
    ctx.strokeStyle = '#C9A271';
    ctx.lineWidth = 5;
    ctx.beginPath();
    for (let x = 0; x <= W; x++) {
      const y = H / 2 + Math.sin((x / W) * Math.PI * 2 * 8) * (H / 2 - 12);
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
    return aTextura(c);
  });

// Cartulina (crema u otro color) con fibras finas.
export const texCartulina = (color: string = PALETA.crema) =>
  guardar(`cartulina-${color}`, () => {
    const W = 256;
    const b = hex(color);
    const n = ruido(`cartulina-${color}`, W, W, 4, 2);
    const m = ruido(`cartulina-${color}-m`, W, W, 64, 2);
    const [c, ctx] = lienzo(W);
    pintar(ctx, W, W, (_x, _y, i) => {
      const k = 1 + (n[i] - 0.5) * 0.07 + (m[i] - 0.5) * 0.08;
      return [b[0] * k, b[1] * k, b[2] * k];
    });
    return aTextura(c);
  });

// Lija gris para las calles, con líneas pintadas a mano (opcional).
export const texLija = (lineas = true) =>
  guardar(`lija-${lineas}`, () => {
    const W = 512;
    const r = generador('lija');
    const m = ruido('lija-m', W, W, 80, 3);
    const [c, ctx] = lienzo(W);
    const [cb, bctx] = lienzo(W);
    const rel: number[] = [];
    pintar(ctx, W, W, (_x, _y, i) => {
      const g = r();
      rel[i] = g;
      const v = 92 + (g - 0.5) * 70 + (m[i] - 0.5) * 22;
      return [v, v * 0.99, v * 0.97];
    });
    if (lineas) {
      // línea central discontinua y orillas, con pulso de mano
      ctx.fillStyle = 'rgba(243,230,207,0.92)';
      const wob = generador('lija-linea');
      for (let y = 0; y < W; y += 64) {
        ctx.beginPath();
        const x0 = W / 2 - 5 + (wob() - 0.5) * 3;
        ctx.moveTo(x0, y + 6);
        ctx.lineTo(x0 + 10 + (wob() - 0.5) * 2, y + 6 + (wob() - 0.5) * 2);
        ctx.lineTo(x0 + 9 + (wob() - 0.5) * 3, y + 40);
        ctx.lineTo(x0 + (wob() - 0.5) * 2, y + 41);
        ctx.fill();
      }
      ctx.fillStyle = 'rgba(232,176,74,0.85)';
      for (const x of [26, W - 34]) {
        ctx.beginPath();
        ctx.moveTo(x, 0);
        for (let y = 0; y <= W; y += 32) ctx.lineTo(x + Math.sin(y * 0.03) * 1.5 + (wob() - 0.5) * 1.2, y);
        for (let y = W; y >= 0; y -= 32) ctx.lineTo(x + 8 + Math.sin(y * 0.03) * 1.5 + (wob() - 0.5) * 1.2, y);
        ctx.fill();
      }
    }
    pintar(bctx, W, W, (_x, _y, i) => {
      const v = rel[i] * 255;
      return [v, v, v];
    });
    return { map: aTextura(c), bump: aTextura(cb, false) };
  });

// Aserrín verde (pasto de maqueta): grumos de varios verdes.
export const texAserrin = () =>
  guardar('aserrin', () => {
    const W = 512;
    const r = generador('aserrin');
    const n = ruido('aserrin-n', W, W, 3, 2);
    const m = ruido('aserrin-m', W, W, 60, 3);
    const [c, ctx] = lienzo(W);
    const [cb, bctx] = lienzo(W);
    pintar(ctx, W, W, (_x, _y, i) => {
      const k = 0.75 + n[i] * 0.5 + (m[i] - 0.5) * 0.25;
      return [86 * k, 128 * k, 58 * k];
    });
    for (let k = 0; k < 2500; k++) {
      const t = r();
      ctx.fillStyle = t < 0.4 ? 'rgba(130,160,70,0.8)' : t < 0.7 ? 'rgba(52,86,40,0.8)' : t < 0.9 ? 'rgba(170,175,90,0.6)' : 'rgba(150,110,60,0.5)';
      ctx.fillRect(r() * W, r() * W, 1 + r() * 3, 1 + r() * 2);
    }
    pintar(bctx, W, W, (_x, _y, i) => {
      const v = n[i] * 255;
      return [v, v, v];
    });
    return { map: aTextura(c), bump: aTextura(cb, false) };
  });

// Madera de la mesa: vetas largas.
export const texMadera = (clara = false) =>
  guardar(`madera-${clara}`, () => {
    const W = 1024;
    const H = 512;
    const n = ruido('madera-n', W, H, 200, 4);
    const f = ruido('madera-f', W, H, 8, 2);
    const [c, ctx] = lienzo(W, H);
    const b = clara ? [236, 204, 160] : [150, 98, 60];
    pintar(ctx, W, H, (x, y, i) => {
      const veta = Math.sin((y / H) * Math.PI * 2 * (clara ? 9 : 18) + n[i] * 9 + x * 0.002);
      const k = 0.86 + veta * (clara ? 0.05 : 0.07) + (f[i] - 0.5) * 0.1 + (n[i] - 0.5) * (clara ? 0.12 : 0.2);
      return [b[0] * k, b[1] * k, b[2] * k];
    });
    return aTextura(c);
  });

// Tapete de corte verde con su cuadrícula.
export const texTapete = () =>
  guardar('tapete', () => {
    const W = 1024;
    const [c, ctx] = lienzo(W);
    const n = ruido('tapete', W, W, 128, 3);
    pintar(ctx, W, W, (_x, _y, i) => {
      const k = 1 + (n[i] - 0.5) * 0.08;
      return [38 * k, 92 * k, 70 * k];
    });
    const paso = W / 16;
    for (let i = 0; i <= 16; i++) {
      ctx.strokeStyle = i % 4 === 0 ? 'rgba(230,240,225,0.55)' : 'rgba(210,230,210,0.28)';
      ctx.lineWidth = i % 4 === 0 ? 2.2 : 1.2;
      ctx.beginPath();
      ctx.moveTo(i * paso, 0);
      ctx.lineTo(i * paso, W);
      ctx.moveTo(0, i * paso);
      ctx.lineTo(W, i * paso);
      ctx.stroke();
    }
    // marcas de cúter
    const r = generador('tapete-cortes');
    ctx.strokeStyle = 'rgba(20,50,40,0.5)';
    ctx.lineWidth = 1;
    for (let k = 0; k < 60; k++) {
      const x = r() * W;
      const y = r() * W;
      const a = r() * Math.PI;
      const l = 20 + r() * 120;
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
      ctx.stroke();
    }
    return aTextura(c);
  });

// Resina del mar: normal map de olas fijas.
export const texResina = () =>
  guardar('resina', () => {
    const W = 512;
    const n = ruido('resina', W, W, 64, 4);
    const [c, ctx] = lienzo(W);
    const alto = (x: number, y: number) => {
      const i = ((y + W) % W) * W + ((x + W) % W);
      return n[i] + 0.15 * Math.sin((x / W) * Math.PI * 2 * 9 + n[i] * 6);
    };
    pintar(ctx, W, W, (x, y) => {
      const dx = (alto(x + 1, y) - alto(x - 1, y)) * 6;
      const dy = (alto(x, y + 1) - alto(x, y - 1)) * 6;
      return [128 - dx * 127, 128 - dy * 127, 255];
    });
    return aTextura(c, false);
  });

// Ventanas recortadas: blanco = pared, negro = hueco. Para alphaMap y para la ciudad repetida.
export const texVentanas = (cols: number, filas: number, semilla: string, opciones: { luz?: boolean } = {}) =>
  guardar(`ventanas-${cols}-${filas}-${semilla}-${opciones.luz ?? false}`, () => {
    const W = 256;
    const H = 256;
    const r = generador(semilla); // lugar de cada ventana
    const rl = generador(`${semilla}-luz`); // cuáles están prendidas y de qué tono
    const [c, ctx] = lienzo(W, H);
    ctx.fillStyle = opciones.luz ? '#000' : '#fff';
    ctx.fillRect(0, 0, W, H);
    const mx = W * 0.14;
    const my = H * 0.1;
    const cw = (W - 2 * mx) / cols;
    const ch = (H - 2 * my - H * 0.12) / filas;
    for (let i = 0; i < cols; i++)
      for (let j = 0; j < filas; j++) {
        const x = mx + i * cw + cw * 0.2 + (r() - 0.5) * 2;
        const y = my + j * ch + ch * 0.2 + (r() - 0.5) * 2;
        const ww = cw * 0.6 + (r() - 0.5) * 2;
        const hh = ch * 0.6 + (r() - 0.5) * 2;
        if (opciones.luz) {
          const prendida = rl() < 0.74;
          const k = 0.75 + rl() * 0.25;
          const g = ctx.createLinearGradient(0, y, 0, y + hh);
          if (prendida) {
            g.addColorStop(0, `rgb(${255 * k},${(196 + rl() * 30) * k},${(110 + rl() * 50) * k})`);
            g.addColorStop(1, `rgb(${235 * k},${150 * k},${70 * k})`);
          } else {
            g.addColorStop(0, '#4a3828');
            g.addColorStop(1, '#2e2219');
          }
          ctx.fillStyle = g;
        } else ctx.fillStyle = '#000';
        ctx.fillRect(x, y, ww, hh);
      }
    return aTextura(c, !!opciones.luz, false);
  });

// Fachada para la ciudad repetida (lejos): cartón con ventanas de luz cálida ya pintadas.
// «emisiva» es negra salvo en las ventanas prendidas, para que brillen.
export const texFachada = (semilla: string) =>
  guardar(`fachada-${semilla}`, () => {
    const W = 256;
    const { map } = texCarton('cara');
    const v = texVentanas(4, 6, semilla, { luz: true });
    const [c, ctx] = lienzo(W);
    const [ce, ectx] = lienzo(W);
    ctx.drawImage(map.image as HTMLCanvasElement, 0, 0, W, W);
    ectx.fillStyle = '#000';
    ectx.fillRect(0, 0, W, W);
    const img = (v.image as HTMLCanvasElement).getContext('2d')!.getImageData(0, 0, 256, 256);
    const base = ctx.getImageData(0, 0, W, W);
    const em = ectx.getImageData(0, 0, W, W);
    for (let i = 0; i < W * W; i++) {
      const r = img.data[i * 4];
      if (r > 0) {
        for (let k = 0; k < 3; k++) base.data[i * 4 + k] = img.data[i * 4 + k];
        if (r > 150) for (let k = 0; k < 3; k++) em.data[i * 4 + k] = img.data[i * 4 + k];
      }
    }
    ctx.putImageData(base, 0, 0);
    ectx.putImageData(em, 0, 0);
    return { map: aTextura(c, true, false), emisiva: aTextura(ce, true, false) };
  });

// Pintura de coche de juguete con raspones (color, rugosidad).
export const texMetal = (color: string) =>
  guardar(`metal-${color}`, () => {
    const W = 256;
    const b = hex(color);
    const r = generador(`metal-${color}`);
    const n = ruido(`metal-${color}`, W, W, 40, 3);
    const [c, ctx] = lienzo(W);
    const [cr, rctx] = lienzo(W);
    pintar(ctx, W, W, (_x, _y, i) => {
      const k = 1 + (n[i] - 0.5) * 0.12;
      return [b[0] * k, b[1] * k, b[2] * k];
    });
    rctx.fillStyle = 'rgb(90,90,90)';
    rctx.fillRect(0, 0, W, W);
    for (let k = 0; k < 70; k++) {
      const x = r() * W;
      const y = r() * W;
      const a = r() * Math.PI * 2;
      const l = 3 + r() * 22;
      for (const [cx, col] of [
        [ctx, 'rgba(215,215,210,0.85)'],
        [rctx, 'rgba(200,200,200,1)'],
      ] as [Ctx, string][]) {
        cx.strokeStyle = col;
        cx.lineWidth = 0.6 + r() * 1.4;
        cx.beginPath();
        cx.moveTo(x, y);
        cx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
        cx.stroke();
      }
    }
    return { map: aTextura(c), rough: aTextura(cr, false) };
  });

// Cinta adhesiva café, translúcida.
export const texCinta = () =>
  guardar('cinta', () => {
    const W = 128;
    const n = ruido('cinta', W, W, 16, 2);
    const [c, ctx] = lienzo(W);
    pintar(ctx, W, W, (x, _y, i) => {
      const orilla = x < 3 || x > W - 4 ? 0.6 : 1;
      const k = 1 + (n[i] - 0.5) * 0.15;
      return [222 * k, 196 * k, 150 * k, 200 * orilla];
    });
    return aTextura(c);
  });

// Puntos de impresión de un anuncio (semitono).
export const texPuntos = (W = 1024, paso = 12) =>
  guardar(`puntos-${W}-${paso}`, () => {
    const H = W / 2;
    const [c, ctx] = lienzo(W, H);
    // primero la imagen del anuncio: atardecer simple de playa (inventado)
    const [im, ictx] = lienzo(W, H);
    const g = ictx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, PALETA.turquesa);
    g.addColorStop(0.55, '#9fd5c8');
    g.addColorStop(0.56, PALETA.mostaza);
    g.addColorStop(1, PALETA.coral);
    ictx.fillStyle = g;
    ictx.fillRect(0, 0, W, H);
    ictx.fillStyle = '#F7D58A';
    ictx.beginPath();
    ictx.arc(W * 0.68, H * 0.42, H * 0.18, 0, Math.PI * 2);
    ictx.fill();
    ictx.fillStyle = PALETA.sombra;
    ictx.fillRect(W * 0.18, H * 0.25, W * 0.02, H * 0.45);
    for (let k = 0; k < 6; k++) {
      ictx.beginPath();
      ictx.ellipse(W * 0.19, H * 0.25, W * 0.09, H * 0.025, (k / 6) * Math.PI, 0, Math.PI * 2);
      ictx.fill();
    }
    const src = ictx.getImageData(0, 0, W, H).data;
    ctx.fillStyle = PALETA.crema;
    ctx.fillRect(0, 0, W, H);
    for (let y = paso / 2; y < H; y += paso)
      for (let x = paso / 2; x < W; x += paso) {
        const i = (Math.floor(y) * W + Math.floor(x)) * 4;
        const lum = (src[i] * 0.3 + src[i + 1] * 0.59 + src[i + 2] * 0.11) / 255;
        ctx.fillStyle = `rgb(${src[i]},${src[i + 1]},${src[i + 2]})`;
        ctx.beginPath();
        ctx.arc(x, y, (paso / 2) * (1.15 - lum * 0.5), 0, Math.PI * 2);
        ctx.fill();
      }
    return { puntos: aTextura(c, true, false), imagen: aTextura(im, true, false) };
  });

// Etiqueta de papel con letras a mano (Baloo 2), orillas un poco irregulares.
export const texEtiqueta = (texto: string, opciones: { fondo?: string; tinta?: string; ancho?: number; alto?: number } = {}) =>
  guardar(`etiqueta-${texto}-${JSON.stringify(opciones)}`, () => {
    const W = opciones.ancho ?? 512;
    const H = opciones.alto ?? 256;
    const r = generador(`etiqueta-${texto}`);
    const [c, ctx] = lienzo(W, H);
    ctx.clearRect(0, 0, W, H);
    // papel con orillas rasgadas
    ctx.fillStyle = opciones.fondo ?? PALETA.crema;
    ctx.beginPath();
    const m = 10;
    ctx.moveTo(m, m);
    for (let x = m; x <= W - m; x += 14) ctx.lineTo(x, m + (r() - 0.5) * 6);
    for (let y = m; y <= H - m; y += 14) ctx.lineTo(W - m + (r() - 0.5) * 6, y);
    for (let x = W - m; x >= m; x -= 14) ctx.lineTo(x, H - m + (r() - 0.5) * 6);
    for (let y = H - m; y >= m; y -= 14) ctx.lineTo(m + (r() - 0.5) * 6, y);
    ctx.closePath();
    ctx.fill();
    // fibras
    for (let k = 0; k < 400; k++) {
      ctx.fillStyle = `rgba(120,90,60,${0.05 + r() * 0.08})`;
      ctx.fillRect(m + r() * (W - 2 * m), m + r() * (H - 2 * m), 1 + r() * 3, 1);
    }
    ctx.fillStyle = opciones.tinta ?? PALETA.sombra;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    let px = H * 0.62;
    ctx.font = `800 ${px}px "Baloo 2"`;
    while (ctx.measureText(texto).width > W * 0.84 && px > 10) {
      px -= 4;
      ctx.font = `800 ${px}px "Baloo 2"`;
    }
    ctx.save();
    ctx.translate(W / 2, H / 2 + px * 0.06);
    ctx.rotate((r() - 0.5) * 0.04);
    ctx.fillText(texto, 0, 0);
    ctx.restore();
    return aTextura(c, true, false);
  });

// Tablero perforado del taller (pared del fondo, siempre desenfocada).
export const texTablero = () =>
  guardar('tablero', () => {
    const W = 512;
    const n = ruido('tablero', W, W, 128, 3);
    const [c, ctx] = lienzo(W);
    pintar(ctx, W, W, (_x, _y, i) => {
      const k = 0.8 + (n[i] - 0.5) * 0.3;
      return [96 * k, 70 * k, 48 * k];
    });
    ctx.fillStyle = '#1a120c';
    for (let y = 16; y < W; y += 32)
      for (let x = 16; x < W; x += 32) {
        ctx.beginPath();
        ctx.arc(x, y, 4, 0, Math.PI * 2);
        ctx.fill();
      }
    return aTextura(c);
  });

// Mapa de papel inventado: una isla con silueta al azar (no es ningún mapa real), carreteras y lagos.
export const texMapa = (semilla: string, tierra: string = '#E9D3A6') =>
  guardar(`mapa-${semilla}-${tierra}`, () => {
    const W = 1024;
    const r = generador(`mapa-${semilla}`);
    const [c, ctx] = lienzo(W);
    // papel
    ctx.fillStyle = '#EFE2C6';
    ctx.fillRect(0, 0, W, W);
    // mar con rayitas de lápiz de color
    ctx.fillStyle = '#9CCFC8';
    ctx.fillRect(W * 0.04, W * 0.04, W * 0.92, W * 0.92);
    ctx.strokeStyle = 'rgba(63,167,160,0.35)';
    ctx.lineWidth = 2;
    for (let k = -W; k < W * 2; k += 14) {
      ctx.beginPath();
      ctx.moveTo(k, W * 0.04);
      ctx.lineTo(k - W * 0.5, W * 0.96);
      ctx.stroke();
    }
    // silueta de la isla: radio con armónicos al azar
    const armonicos = Array.from({ length: 6 }, (_, i) => ({ a: (0.12 / (i + 1)) * (0.6 + r()), f: i + 2, fase: r() * 6.28 }));
    const punto = (t: number, escala = 1) => {
      let rr = 0.36;
      for (const h of armonicos) rr += h.a * 0.36 * Math.sin(t * h.f + h.fase);
      return [W / 2 + Math.cos(t) * rr * W * escala, W / 2 + Math.sin(t) * rr * W * escala * 1.08];
    };
    const silueta = (escala: number) => {
      ctx.beginPath();
      for (let i = 0; i <= 240; i++) {
        const [x, y] = punto((i / 240) * Math.PI * 2, escala);
        const temb = (r() - 0.5) * 3;
        if (i === 0) ctx.moveTo(x + temb, y + temb);
        else ctx.lineTo(x + temb, y + temb);
      }
      ctx.closePath();
    };
    silueta(1.04);
    ctx.fillStyle = '#F3E6CF';
    ctx.fill();
    silueta(1);
    ctx.fillStyle = tierra;
    ctx.fill();
    ctx.strokeStyle = PALETA.sombra;
    ctx.lineWidth = 4;
    ctx.stroke();
    // manchas de bosque
    for (let k = 0; k < 7; k++) {
      const [x, y] = punto(r() * 6.28, 0.3 + r() * 0.45);
      ctx.fillStyle = 'rgba(94,143,76,0.55)';
      ctx.beginPath();
      ctx.ellipse(x, y, 30 + r() * 50, 20 + r() * 30, r() * 3, 0, Math.PI * 2);
      ctx.fill();
    }
    // lagos
    for (let k = 0; k < 2; k++) {
      const [x, y] = punto(r() * 6.28, 0.25 + r() * 0.3);
      ctx.fillStyle = '#9CCFC8';
      ctx.beginPath();
      ctx.ellipse(x, y, 22 + r() * 26, 14 + r() * 16, r() * 3, 0, Math.PI * 2);
      ctx.fill();
      ctx.lineWidth = 2.5;
      ctx.stroke();
    }
    // carreteras: curvas de un lado al otro de la isla
    ctx.strokeStyle = PALETA.coral;
    ctx.lineCap = 'round';
    for (let k = 0; k < 4; k++) {
      const t0 = r() * 6.28;
      const [x0, y0] = punto(t0, 0.92);
      const [x1, y1] = punto(t0 + 2.2 + r() * 1.6, 0.92);
      const [cx, cy] = punto(r() * 6.28, r() * 0.4);
      ctx.lineWidth = k === 0 ? 9 : 5;
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo(cx, cy, x1, y1);
      ctx.stroke();
    }
    // ciudades: puntitos mostaza
    for (let k = 0; k < 5; k++) {
      const [x, y] = punto(r() * 6.28, 0.3 + r() * 0.55);
      ctx.fillStyle = PALETA.mostaza;
      ctx.strokeStyle = PALETA.sombra;
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(x, y, 9 + r() * 8, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
    // marco a lápiz
    ctx.strokeStyle = 'rgba(43,36,32,0.6)';
    ctx.lineWidth = 3;
    ctx.strokeRect(W * 0.04, W * 0.04, W * 0.92, W * 0.92);
    return aTextura(c, true, false);
  });
