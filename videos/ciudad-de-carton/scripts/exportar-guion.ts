// Pasa el guion a JSON para que lo lean los scripts de voz y mezcla (Python).
// Uso: node --experimental-strip-types scripts/exportar-guion.ts
import { writeFileSync, mkdirSync } from 'node:fs';
import { ESCENAS, VOZ, MARCA, piezas, textoVoz } from '../src/data/guion.ts';

mkdirSync('src/data', { recursive: true });
const datos = {
  marca: MARCA,
  voz: VOZ,
  escenas: ESCENAS.map((e) => ({ ...e, piezas: piezas(e.texto), voz: textoVoz(e.texto) })),
};
writeFileSync('src/data/guion.json', JSON.stringify(datos, null, 2));
console.log('guion.json:', datos.escenas.length, 'escenas');
