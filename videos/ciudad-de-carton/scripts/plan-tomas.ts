// Le pasa a Blender cuánto dura cada toma y cuándo se dice cada palabra dentro de ella (blender/plan.json),
// para que la animación caiga en la palabra. Correr después de scripts/voz.py:
//   node --experimental-strip-types scripts/plan-tomas.ts
import { readFileSync, writeFileSync } from 'node:fs';
import { TOMAS } from '../src/data/tomas.ts';
import { planCon, type EscenaPlan } from '../src/lib/plan.ts';

const t = JSON.parse(readFileSync('src/data/tiempos.json', 'utf8')) as { fps: number; escenas: EscenaPlan[] };
const salida: Record<string, unknown> = {};
for (const e of t.escenas) {
  for (const p of planCon(e, TOMAS[e.id], t.fps)) {
    const id = p.toma.cuadros[0].img;
    const t0 = p.desde / t.fps;
    salida[id] = {
      escena: e.id,
      desde: p.desde,
      cuadros: p.dura,
      dura: +(p.dura / t.fps).toFixed(3),
      palabras: e.voz.map((w) => ({ w: w.w, ini: +(w.ini - t0).toFixed(3), fin: +(w.fin - t0).toFixed(3) })),
    };
  }
}
writeFileSync('blender/plan.json', JSON.stringify(salida, null, 1));
console.log(`plan: ${Object.keys(salida).length} tomas -> blender/plan.json`);
