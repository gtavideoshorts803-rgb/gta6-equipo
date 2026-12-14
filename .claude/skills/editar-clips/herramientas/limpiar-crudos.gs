/**
 * Limpia "clips crudos" en Google Drive (Apps Script).
 *
 * Por qué existe: el conector de Drive de Claude solo puede borrar archivos que él mismo
 * creó. Los crudos los suben ustedes, así que este script, que corre con tu cuenta, los
 * manda a la papelera cuando ya hay un video editado de ellos en "Editados".
 *
 * Cómo sabe:
 *   - Cada video que Claude sube a "Editados" lleva en su descripción
 *     "crudo:<id del archivo crudo>" (uno por cada crudo que usó).
 *   - La carpeta "usados", dentro de "Editados", tiene un archivo chico por crudo. Solo cuenta su
 *     nombre: "crudo-<id> usado.txt" manda el crudo a la papelera y "crudo-<id> saltar.txt" lo
 *     protege (Claude no lo edita y este script nunca lo toca, aunque un editado lo nombre).
 *     Claude escribe un archivo por crudo porque el conector de Drive no puede cambiar el
 *     contenido de un archivo que ya existe.
 *   - Para que un crudo "saltar" se limpie, cambia "saltar" por "usado" en el nombre de su archivo.
 *     Para que Claude lo edite otra vez, manda su archivo de "usados" a la papelera.
 *   - En "usados" también van las marcas de estado de cada clip ("clip-<id> editado.txt",
 *     "clip-<id> sale <fecha>.txt" y "clip-<id> no-programado.txt"). Son del agente: este script no las usa.
 *
 * Instalar (una sola vez, en una computadora, con la cuenta dueña de las carpetas):
 *   1. Abre https://script.google.com/home/projects/create (crea un proyecto nuevo).
 *   2. Borra lo que trae, pega todo este archivo y guarda (Ctrl+S). Nómbralo "Limpiar clips crudos".
 *   3. Arriba, en la lista de funciones, escoge "instalar" y dale Ejecutar.
 *   4. Google pide permisos: Revisar permisos, tu cuenta, "Configuración avanzada",
 *      "Ir a Limpiar clips crudos (no seguro)" y Permitir. Dice "no seguro" solo porque el
 *      script es tuyo y Google no lo revisó; nadie más lo usa.
 *   5. Abajo debe salir "Nada que limpiar." (o los crudos que mandó a la papelera).
 *   Desde ahí revisa cada 15 minutos. Claude no lo puede instalar por ti: el conector de
 *   Drive no crea proyectos de Apps Script (se probó el 11 de diciembre de 2026).
 *
 * Seguridad: solo toca archivos que están directo en "clips crudos" y cuyo id aparece en
 * un video de "Editados" que pesa más de 500 KB, o en un archivo "usado" de "usados", y que no
 * tienen un archivo "saltar". Los manda a la papelera (30 días para recuperarlos), nunca los
 * borra para siempre.
 *
 * Si ya lo tenías instalado: pega otra vez todo el archivo, guarda y vuelve a Ejecutar
 * "instalar" (quita el disparador viejo y pone uno nuevo).
 */
const CARPETA_CRUDOS = 'clips crudos';
const CARPETA_EDITADOS = 'Editados';
const CARPETA_USADOS = 'usados';   // dentro de "Editados"
const MARCA = /^crudo-([A-Za-z0-9_-]{20,}) (usado|saltar)(\.txt)?$/;

function carpeta_(nombre) {
  const it = DriveApp.getFoldersByName(nombre);
  const halladas = [];
  while (it.hasNext()) {
    const f = it.next();
    if (!f.isTrashed()) halladas.push(f);
  }
  if (halladas.length !== 1) {
    throw new Error('Debe haber una sola carpeta llamada "' + nombre + '" y hay ' + halladas.length + '.');
  }
  return halladas[0];
}

function idsEditados_() {
  const ids = new Set();
  const pila = [carpeta_(CARPETA_EDITADOS)];
  while (pila.length) {
    const f = pila.pop();
    const archivos = f.getFiles();
    while (archivos.hasNext()) {
      const a = archivos.next();
      if (a.isTrashed() || a.getMimeType().indexOf('video/') !== 0 || a.getSize() < 500 * 1024) continue;
      const desc = a.getDescription() || '';
      const re = /crudo:([A-Za-z0-9_-]{20,})/g;
      let m;
      while ((m = re.exec(desc)) !== null) ids.add(m[1]);
    }
    const sub = f.getFolders();
    while (sub.hasNext()) pila.push(sub.next());
  }
  return ids;
}

function marcas_() {
  const usado = new Set(), saltar = new Set();
  const carpetas = carpeta_(CARPETA_EDITADOS).getFoldersByName(CARPETA_USADOS);
  while (carpetas.hasNext()) {
    const c = carpetas.next();
    if (c.isTrashed()) continue;
    const it = c.getFiles();
    while (it.hasNext()) {
      const a = it.next();
      if (a.isTrashed()) continue;
      const m = MARCA.exec(a.getName());
      if (m) (m[2] === 'saltar' ? saltar : usado).add(m[1]);
    }
  }
  return { usado: usado, saltar: saltar };
}

function limpiarCrudos() {
  const mk = marcas_();
  const ids = idsEditados_();
  mk.usado.forEach(function (id) { ids.add(id); });
  mk.saltar.forEach(function (id) { ids.delete(id); });   // "saltar" manda: nunca se limpia
  const crudos = carpeta_(CARPETA_CRUDOS).getFiles();
  let n = 0;
  while (crudos.hasNext()) {
    const c = crudos.next();
    if (!c.isTrashed() && ids.has(c.getId())) {
      try {
        c.setTrashed(true);
        n++;
        console.log('A la papelera: ' + c.getName() + ' (' + c.getId() + ')');
      } catch (e) {
        // Pasa si el archivo es de otra cuenta: solo su dueño lo puede mandar a la papelera.
        console.log('No se pudo mandar a la papelera ' + c.getName() + ': ' + e.message);
      }
    }
  }
  console.log(n ? n + ' crudo(s) a la papelera.' : 'Nada que limpiar.');
}

function instalar() {
  ScriptApp.getProjectTriggers()
    .filter(function (t) { return t.getHandlerFunction() === 'limpiarCrudos'; })
    .forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('limpiarCrudos').timeBased().everyMinutes(15).create();
  limpiarCrudos();
}
