// Saca cuadros sueltos en PNG para revisarlos a ojo (empaqueta una sola vez).
// Uso: node scripts/cuadros.mjs <composición> <cuadros separados por coma | cada:N> [escala] [carpeta]
//   node scripts/cuadros.mjs Escena01 0,120,300 0.5 out/pruebas
//   node scripts/cuadros.mjs CiudadDeCarton cada:60 0.5 out/revision
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import { existsSync, mkdirSync } from 'node:fs';
import path from 'node:path';

const [comp = 'CiudadDeCarton', lista = '0', escala = '0.5', carpeta = 'out/pruebas'] = process.argv.slice(2);
const local = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const browserExecutable = existsSync(local) ? local : null;
mkdirSync(carpeta, { recursive: true });

const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const chromiumOptions = { gl: 'swangle' };
const composition = await selectComposition({ serveUrl, id: comp, browserExecutable, chromiumOptions });
const cuadros = lista.startsWith('cada:')
  ? Array.from({ length: Math.ceil(composition.durationInFrames / Number(lista.slice(5))) }, (_, i) => i * Number(lista.slice(5)))
  : lista.split(',').map(Number);

for (const frame of cuadros) {
  const output = path.join(carpeta, `${comp}-${String(frame).padStart(4, '0')}.png`);
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, output, frame, scale: Number(escala), browserExecutable, chromiumOptions, timeoutInMilliseconds: 120000 });
  console.log(output, `${((Date.now() - t0) / 1000).toFixed(1)} s`);
}
