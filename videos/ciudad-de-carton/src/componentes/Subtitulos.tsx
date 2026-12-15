// Subtítulos palabra por palabra: texto crema sobre tira de papel rasgado color sombra,
// la palabra activa marcada con plumón mostaza. Máximo 4 palabras por bloque y 2 líneas.
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { PALETA } from '../lib/texturas';
import { generador } from '../lib/azar';
import type { Palabra } from '../lib/tiempos';

const MAX = 4;

// Bloques de hasta 4 palabras; corta también en punto, coma, dos puntos o signo de cierre.
// Un número y su unidad («200 GB», «GTA 6») nunca se separan.
const pegada = (p: Palabra, sig?: Palabra) => !!sig && /^(\d+(\.\d+)?|GTA|PS\d)$/.test(p.w) && /^(GB|\d+)[.,:;?!]?$/.test(sig.w);

export const bloques = (subs: Palabra[]) => {
  const out: Palabra[][] = [];
  let b: Palabra[] = [];
  subs.forEach((p, i) => {
    const sig = subs[i + 1];
    const pega = pegada(p, sig);
    if (pega && b.length >= MAX - 1) {
      out.push(b);
      b = [];
    }
    b.push(p);
    if (pega) return;
    const corte = /[.,:;?!]$/.test(p.w);
    const pausa = sig ? sig.ini - p.fin > 0.35 : true;
    if (b.length >= MAX || corte || pausa || !sig) {
      out.push(b);
      b = [];
    }
  });
  // une bloques de una sola palabra corta con el siguiente si caben
  const unidos: Palabra[][] = [];
  for (const blq of out) {
    const prev = unidos[unidos.length - 1];
    if (prev && prev.length === 1 && prev.length + blq.length <= MAX && !/[.?!]$/.test(prev[0].w)) {
      prev.push(...blq);
    } else unidos.push([...blq]);
  }
  return unidos;
};

const TiraRasgada: React.FC<{ semilla: string }> = ({ semilla }) => {
  const r = generador(semilla);
  const pts: string[] = [];
  const n = 26;
  for (let i = 0; i <= n; i++) pts.push(`${(i / n) * 100},${2 + r() * 5}`);
  for (let i = n; i >= 0; i--) pts.push(`${(i / n) * 100},${93 + r() * 5}`);
  return (
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: 'absolute', inset: '-14% -6%', width: '112%', height: '128%', zIndex: 0 }}>
      <polygon points={pts.join(' ')} fill={PALETA.sombra} opacity={0.94} />
    </svg>
  );
};

export const Subtitulos: React.FC<{ subs: Palabra[]; semilla: string }> = ({ subs, semilla }) => {
  const frame = useCurrentFrame();
  const { fps, height, width } = useVideoConfig();
  const t = frame / fps;
  const bs = bloques(subs);
  const i = bs.findIndex((b, k) => t >= b[0].ini - 0.04 && (k === bs.length - 1 ? t <= b[b.length - 1].fin + 0.5 : t < bs[k + 1][0].ini - 0.04));
  if (i < 0) return null;
  const b = bs[i];
  const s = width / 1080;
  // entra fluido a 30 fps; si la voz arranca en el primer cuadro, el bloque ya está puesto
  const entra = b[0].ini < 0.12 ? 1 : Math.min(1, (t - (b[0].ini - 0.04)) / 0.12);
  return (
    <div
      style={{
        position: 'absolute',
        left: 90 * s,
        right: 0.14 * width + 20 * s,
        top: 0.62 * height,
        height: 0.12 * height,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div
        style={{
          position: 'relative',
          padding: `${14 * s}px ${30 * s}px`,
          transform: `translateY(${(1 - entra) * 18 * s}px) rotate(${(generador(`${semilla}-${i}`)() - 0.5) * 2.4}deg)`,
          opacity: entra,
          maxWidth: '100%',
        }}
      >
        <TiraRasgada semilla={`${semilla}-${i}`} />
        <div
          style={{
            position: 'relative',
            zIndex: 1,
            fontFamily: '"Baloo 2"',
            fontWeight: 800,
            fontSize: 72 * s,
            lineHeight: 1.08,
            color: PALETA.crema,
            textAlign: 'center',
            display: '-webkit-box',
            WebkitLineClamp: 2,
            WebkitBoxOrient: 'vertical',
            overflow: 'hidden',
          }}
        >
          {b.map((p, k) => {
            const activa = t >= p.ini - 0.03 && t < (b[k + 1]?.ini ?? p.fin + 0.5) - 0.03;
            return (
              <React.Fragment key={k}>
                <span style={{ position: 'relative', display: 'inline-block', whiteSpace: 'nowrap' }}>
                  {activa ? (
                    <span
                      style={{
                        position: 'absolute',
                        left: -6 * s,
                        right: -6 * s,
                        // cubre la línea completa: el acento y la tilde no se pierden contra la tira
                        top: '-2%',
                        bottom: '-2%',
                        background: PALETA.mostaza,
                        borderRadius: `${10 * s}px ${4 * s}px ${12 * s}px ${5 * s}px`,
                        transform: `skewX(-6deg) rotate(${(generador(`${semilla}-${i}-${k}`)() - 0.5) * 3}deg)`,
                        opacity: 0.95,
                        zIndex: -1,
                      }}
                    />
                  ) : null}
                  <span style={{ color: activa ? PALETA.sombra : PALETA.crema }}>{p.w}</span>
                </span>
                {k < b.length - 1 ? ' ' : null}
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </div>
  );
};
