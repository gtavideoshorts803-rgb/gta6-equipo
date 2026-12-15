// Acabado de cámara real: viñeta ligera y grano fino (cambia cada cuadro, siempre igual por cuadro).
import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { azar, generador } from '../lib/azar';

const grano = (() => {
  let url: string | null = null;
  return () => {
    if (url) return url;
    const W = 512;
    const c = document.createElement('canvas');
    c.width = c.height = W;
    const x = c.getContext('2d')!;
    const img = x.createImageData(W, W);
    const r = generador('grano');
    for (let i = 0; i < W * W; i++) {
      const v = 128 + (r() + r() + r() - 1.5) * 90;
      img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = v;
      img.data[i * 4 + 3] = 255;
    }
    x.putImageData(img, 0, 0);
    url = c.toDataURL('image/png');
    return url;
  };
})();

export const Pelicula: React.FC = () => {
  const frame = useCurrentFrame();
  const src = useMemo(() => grano(), []);
  const ox = Math.floor(azar(`gx-${frame}`) * 512);
  const oy = Math.floor(azar(`gy-${frame}`) * 512);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <AbsoluteFill
        style={{
          backgroundImage: `url(${src})`,
          backgroundPosition: `${ox}px ${oy}px`,
          backgroundSize: '512px 512px',
          mixBlendMode: 'overlay',
          opacity: 0.11,
        }}
      />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 75% 62% at 50% 46%, rgba(0,0,0,0) 55%, rgba(20,12,6,0.42) 100%)' }} />
    </AbsoluteFill>
  );
};
