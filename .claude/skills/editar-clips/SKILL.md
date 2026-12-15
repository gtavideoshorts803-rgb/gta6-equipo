---
name: editar-clips
description: Agente de edición de clips de GTA 6. Revisa la carpeta "clips crudos" de Google Drive, edita cada video nuevo (subtítulos con la tipografía de la referencia "Texto", animaciones de la referencia "Misiones", corrección de color, velocidad, cortes de pausas y acciones largas, y narración con voz de IA), lo sube a "Editados", deja el crudo listo para la papelera y lo programa en Metricool en todas las redes conectadas. Úsala cuando pidan «edita los clips crudos», «revisa clips crudos» o cuando la dispare su tarea programada.
---

# Agente de edición: de "clips crudos" a "Editados" y a las redes

Pedido del dueño de la cuenta (11 de diciembre de 2026): cuando el equipo sube clips a la carpeta de Drive "clips crudos", Claude los edita, los pasa ya editados a "Editados", quita el crudo de "clips crudos" y los publica con Metricool en todas las redes posibles.

**Editado quiere decir las seis cosas:** subtitulado, con corrección de color, con la velocidad ajustada, sin pausas ni acciones muy largas, narrado y con las animaciones de la referencia.

## Reglas que nunca se rompen

Del dueño de la cuenta:
- Nada del estilo del Reel "Misión HULK" ni de la edición "del tigre": sin stickers, sin textos de grito o de cómic ("¡SMASH!", "¡MISIÓN CUMPLIDA!"), sin bip, sin música, sin personajes de otras marcas en los títulos. Nunca uses ese Reel, su proyecto ni su storyboard.
- Lo que sí pidió (11 de diciembre de 2026): subtítulos con la tipografía de "Texto", cortes de pausas y acciones largas, y las animaciones de "Misiones". Solo eso; nada más de la lista de arriba.
- Si dudas si algo entra en ese estilo, no lo pongas.

Del canal (`CLAUDE.md` y `CONTEXTO.md`):
- Sin música del juego ni de fuera. El audio del juego va bajito debajo de la voz y se calla en lo acelerado.
- Sin spoilers sin aviso. Si el clip muestra la historia (misiones, cinemáticas, nombres de personajes de la historia), va `"spoiler": true` (pastilla "SPOILER DE LA HISTORIA" arriba), y el texto de la publicación y el título de YouTube empiezan con «AVISO DE SPOILER: <misión o tema>». Propuesta del 14 de diciembre de 2026 (`docs/monetizacion.md`, la decide la junta del 17): no hacer Shorts de la historia hasta el 25 de febrero, aunque lleven aviso.
- Nunca imágenes ni clips de otras cuentas, aunque lleven crédito («Imágenes vía @…»). Solo tomas del equipo.
- Cinemáticas: solo pedazos cortos, de 3 segundos seguidos como máximo y no más de una quinta parte del video.
- Nada gráfico ni groserías fuertes en los primeros 15 segundos (quitan anuncios). Sangre de cerca, cuerpos o animales comiéndose algo: se cortan.
- El gancho se dice con voz en los primeros 2 segundos.
- Nada de logos (ni el de GTA VI ni el de Rockstar): arriba va el texto "GTA 6".
- Nunca uses un video con la marca de agua de otra app (TikTok, CapCut…). Si un crudo la trae, no lo edites y avísalo.
- Solo datos que se ven en el clip o que salen en guías publicadas. Nada inventado.
- Nunca pongas en el repo ids de Drive, de Metricool, claves, correos ni teléfonos: el repo es público. Las carpetas se buscan por nombre cada vez.

## Las referencias (carpeta "Referencias" de Drive)

- **"Texto" → tipografía de los subtítulos.** La palabra importante va grande, gruesa y sin remates (Inter Display Black), con degradado más fuerte en las puntas (amarillo por omisión). El resto va chiquito y en letra fina (Inter Regular), pegado arriba y abajo de la palabra grande. Sombra oscura suave alrededor, para que se lea sobre cualquier fondo. Cada palabra cae desde arriba, se pasa un poquito y regresa a su lugar como pelota, justo cuando la voz la dice.
  - **Tamaño (15 de diciembre de 2026, pedido del dueño):** medianos, no gigantes. Un subtítulo enorme se ve de baja calidad. En el cuadro de 1080 de ancho, la palabra grande mide 88 px (se achica hasta 56 si no cabe) y el resto, 40 px. Cada tarjeta lleva 6 palabras como máximo. No subas `tam_grande` ni `tam_chica` en `plan.json` salvo que el dueño lo pida.
- **"Misiones" → animaciones y armado.** El juego llena casi toda la pantalla vertical (caja de 1080×1420, de y=250 a y=1670) y arriba y abajo va el mismo video borroso. Cortes rápidos (cada 1.5 a 4 segundos). Empuje lento de cámara en cada tramo. Lo largo se acelera con estela de movimiento. Flechas rojas que caen y rebotan sobre el lugar al que hay que ir. Acercamiento al mapa cuando se ve el mapa del juego. Narración en segunda persona que te lleva paso a paso ("sales de aquí, hablas con este señor, sigues hasta…").

Todo eso ya lo hace `herramientas/render.py`; tú solo decides qué tramos, qué frases y dónde van las flechas.

## Herramientas (en `herramientas/`)

| Archivo | Qué hace |
|---|---|
| `instalar.sh` | Prepara la nube: Kokoro (voz), faster-whisper (tiempos), espeak-ng y letras Inter. Se puede correr siempre. |
| `analizar.py <video> <carpeta>` | Cortes de escena, partes quietas, pantallas negras, tramos largos y hojas de cuadros con su segundo. |
| `voz.py <carpeta> [--audio <grabación>]` | Narración con Kokoro en una sola toma (`voz.wav`) y el tiempo de cada palabra (`tiempos.json`). Con `--audio`, usa la grabación de voz humana en lugar de Kokoro. |
| `render.py <carpeta> [--prueba N]` | Arma el video vertical final (`final.mp4`) y la hoja `revision.jpg` para revisarlo a ojo. |
| `validar.py <post.json>` | Revisa la publicación antes de programarla (aviso de spoiler, nada ajeno, IA declarada, duración, hora, un clip por día, hashtags y modo borrador). Solo revisa el clip de las 8 p. m. Si falla, no se programa. |
| `limpiar-crudos.gs` | Apps Script que manda los crudos ya editados a la papelera (ver paso 7). Lee las marcas de la carpeta "usados". |

`PY=~/.cache/editar-clips/venv/bin/python` y `H=<repo>/.claude/skills/editar-clips/herramientas`. Trabaja en una carpeta nueva del scratchpad por cada video.

## Flujo, por cada corrida

### 0. Preparar
1. `bash $H/instalar.sh` (tarda poco si ya está). Si falla, lee el error y arréglalo tú.
2. **Lo de ayer (siempre, aunque no haya crudos nuevos).** Si la clave de Claude está guardada para el sitio, marca en `/api/estado` las redes del clip que salió ayer.
   - Primero `getBrandSettings`: el `blogId` de la marca y su zona horaria (los pide la analítica).
   - Qué clip salió ayer: busca las carpetas "Editados" y "usados" como en los pasos 1.1 y 1.3, y lista todos los archivos de "usados" (`parentId = '<id de usados>'`, con todas las páginas; la misma lista sirve para el 0.3 y el 1.3). Busca por nombre, en esa lista, la marca de estado `clip-<id> sale <ayer, AAAA-MM-DD>.txt` (paso 8.4): marca ese id, que debe ser `d-<ayer>` (paso 8.2). Si no hay marca, ayer no salió nada del agente: no marques nada. Si hay `clip-d-<ayer> editado.txt` sin su `sale` ni `no-programado`, lo resuelve el paso 0.3. Si "usados" no existe todavía (primera corrida), salta los pasos 0.2 y 0.3.
   - `getScheduledPosts` solo da lo que todavía no sale, así que la prueba sale de la analítica: `getAnalyticsDataByMetrics` desde el día 1 del mes hasta hoy, o desde ayer si hoy es día 1 (la misma sirve para contar lo publicado en el mes, paso 8.2), con los conectores de publicaciones de cada red (`reels` en Instagram y Facebook, `posts` en TikTok; los códigos salen de `getAnalyticsAvailableMetrics`). Si sale un video de ayer cerca de las 8 p. m. con el título o el texto del editado, marca esa red: `reels-si`, `facebook-si`. YouTube: Metricool no da datos de cada Short; marca `shorts-si` solo si una métrica de videos publicados muestra uno ese día. Sin prueba, no marques: dilo en el reporte.
   - TikTok lo marca el dueño de la cuenta (`DUENO_TIKTOK`). Mientras esté vacío, el clip sale «Atrasado» al día siguiente hasta que alguien use «Yo la subí». Dilo en el reporte; la junta decide quién lo marca (`docs/monetizacion.md`).
3. **Corridas cortadas (siempre, aunque no haya crudos nuevos).** En la lista completa de "usados" (la del paso 0.2; si no la hiciste, hazla igual), toma las marcas de estado (las que empiezan con `clip-`). Cada clip que se va a programar tiene `clip-<id> editado.txt` (paso 6.3). Si a uno le falta `clip-<id> sale <fecha>.txt` y `clip-<id> no-programado.txt`, una corrida se cortó entre los pasos 6 y 8:
   - Lee el texto de esa marca (`read_file_content`): trae lo que se usó (paso 6.3).
   - Si a alguno de sus `crudos` le falta la marca `usado`, la corrida se cortó antes del paso 6.5, así que nunca llegó a Metricool (el 8.4 va después). Ponle al editado su descripción (paso 6.4, `update_file`: lo creó el conector) y crea las marcas `usado` (paso 6.5). Así el crudo no se edita otra vez. Luego, si su día no ha pasado y, si es hoy, faltan más de 60 minutos para las 8 p. m., retoma el paso 8 con lo que guarda la marca, aunque falte confirmar lo de los borradores. Si no, crea `clip-<id> no-programado.txt` y repórtalo.
   - Si todos tienen su marca `usado`, la corrida se cortó entre los pasos 6.5 y 8.4:
     - ¿Salió o está en Metricool? Si su día ya pasó, búscalo en la analítica (paso 0.2): un video de ese día cerca de las 8 p. m. con su `titulo_youtube`. Si su día no ha pasado, búscalo en `getScheduledPosts` a las 8 p. m. de ese día: el `youtubeData.title` igual a su `titulo_youtube`, o el `media` con el id de Drive del editado. Si lo encuentras, crea la marca `sale` de ese día (y, si ya salió, marca sus redes como en el paso 0.2) y no lo programes otra vez.
     - Si no lo encuentras y no está confirmado que `getScheduledPosts` muestra los borradores («Lo que falta confirmar»), no lo retomes: crea `clip-<id> no-programado.txt` y repórtalo, para que el dueño revise Metricool. Así no sale dos veces.
     - Ya confirmado: si su día no ha pasado y, si es hoy, faltan más de 60 minutos para las 8 p. m., retoma el paso 8 con lo que guarda la marca (`voz`, `duracion_s`, `spoiler`, `titulo_youtube` y `texto`). No los rehagas: la voz que cuenta es la que usó el editado.
     - Si no, crea `clip-<id> no-programado.txt` con el motivo y repórtalo una vez. Esa marca evita que se repita.

### 1. Buscar crudos nuevos
1. Con el conector de Google Drive, busca las carpetas por nombre: `mimeType = 'application/vnd.google-apps.folder' and title contains 'crudos'` y `title contains 'Editados'`. Usa la que se llama exactamente "clips crudos" y "Editados". Busca también las carpetas `title = '4 Voces e idiomas'` (hay una por semana, dentro de la carpeta de cada semana): ahí está la voz humana del paso 1.7.
2. Lista los videos de "clips crudos" (`parentId = '<id>' and mimeType contains 'video/'`), con todas sus páginas. Lista también los audios (`mimeType contains 'audio/'`): son grabaciones de voz.
3. **Marcas de usados.** Dentro de "Editados" está la carpeta "usados" (`parentId = '<id de Editados>' and title = 'usados'`). Tiene un archivo chico por crudo, y lo que cuenta es su nombre: `crudo-<id> usado.txt` (ya se editó) o `crudo-<id> saltar.txt` (no se edita). Lista todos sus archivos (`parentId = '<id de usados>'`, con todas las páginas). Un crudo con marca, de cualquiera de las dos, se salta. En la misma carpeta van las marcas de estado de cada clip (`clip-<id> …`, pasos 0.3, 6.3 y 8.4): no son de crudos.
   - El conector no puede cambiar el contenido de un archivo que ya existe (`update_file` solo cambia título, descripción y carpeta). Por eso cada marca es un archivo nuevo: `create_file` con `title` = `crudo-<id> usado.txt` (o `saltar`), `parentId` de "usados", `textContent` = `<nombre del crudo> · <fecha> · <para qué o por qué>`, `contentMimeType: text/plain` y `disableConversionToGoogleType: true`. Nunca borres ni renombres marcas.
   - **Primera corrida** (si "usados" no existe): no edites nada. Crea la carpeta "usados (preparando)" (`create_file` con `contentMimeType: application/vnd.google-apps.folder` y `parentId` de "Editados"); si ya existe, es una primera corrida que se cortó: sigue en ella, no repitas las marcas que ya tiene y marca solo los crudos con `createdTime` anterior al de esa carpeta (los que subieron después del corte son nuevos: se quedan sin marca). Ahí, por cada crudo que ya estaba en "clips crudos", una marca: `usado` si un video de "Editados" ya lo nombra (paso 1.4), y `saltar` («ya estaba antes de la primera corrida») si no. Cuando todos tengan su marca, renombra la carpeta a "usados" con `update_file` (`title`). Dilo en el reporte. Así no se vuelve a publicar lo que el equipo ya editó a mano, aunque la corrida se corte a la mitad. Si el dueño quiere que uno se edite, manda su marca a la papelera.
4. Un crudo también está editado si algún video de "Editados" lo nombra: `'<id de Editados>' in ancestors and mimeType contains 'video/' and fullText contains '<id del crudo>'` (con `video/`, para no contar las marcas de "usados"). Esos se saltan.
5. Si no hay nada nuevo, termina sin editar (los pasos 0.2 y 0.3 ya corrieron). Lo pendiente del paso 0.2 (una red sin prueba, TikTok sin marcar) se avisa solo en la primera corrida del día (antes de las 12:30 p. m., hora de Ciudad de México): hay 4 corridas al día y diría lo mismo 4 veces. Si no hay nada que avisar, termina sin avisar.
6. Máximo 3 videos por corrida, los más viejos primero. Lo demás queda para la siguiente.
7. **De qué clip es.** Por el nombre del crudo, de una de dos formas:
   - Con el id del clip (por ejemplo «d-2026-12-16 toma 1.mp4» o «r-…»): `\b(d|v)-\d{4}-\d{2}-\d{2}\b` o `\b(r|k)-[a-z0-9-]+\b`.
   - Con el nombre que da el tablero: «17 dic toma 1 Hugo», aunque lleve algo antes, como «Copia de» (`(?<!\d)(\d{1,2}) (ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic) toma (1|2)\b`). Es el clip `d-AAAA-MM-DD` de ese día; el año es el que deja la fecha más cerca de hoy.
   - Un crudo `k-` (corto de solo texto: de 10 a 30 s, con texto en pantalla, a las 2 p. m.) o `v-` (video largo: horizontal, domingo a la 1 p. m.) no lo edita el agente: tienen otro formato. Créale su marca `saltar` con el motivo y dilo en el reporte.
   - Si el id está en `SEMANA`, `CLIPS`, `RESERVA` o `CORTOS` de `index.html`, ese es su clip.
   - **Voz humana del clip:** un audio de "clips crudos" con el mismo id («d-2026-12-17 voz.m4a») o, para los clips del día, el que el tablero pide en "4 Voces e idiomas" con el nombre «17 dic voz»: búscalo en cada carpeta del paso 1.1 (`parentId = '<id de cada una>' and title contains '17 dic voz'`). Si hay, se usa esa voz y no Kokoro.
   - Ojo: el tablero le pide al equipo subir las tomas a "1 Clips grabados", no a "clips crudos". El agente solo edita lo que está en "clips crudos" (`CLAUDE.md`). Si el dueño quiere que edite el clip del día, alguien copia ahí la toma; quién lo hace lo decide la junta.

### 2. Bajar
- Si el crudo se comparte por enlace: `curl -sSL -o crudo-1.mp4 "https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t"` y revisa con `ffprobe` que sea video.
- Si no baja así y pesa menos de 20 MB: `download_file_content` del conector (regresa el archivo dentro de la respuesta, por eso solo sirve para archivos chicos).
- Si pesa más de 20 MB y no baja con `curl`, no lo edites: dilo en el reporte. No lo intentes con `download_file_content`.
- Si hay voz humana del clip (paso 1.7), bájala aquí también, igual que el crudo, y mide su duración con `ffprobe`: la pide el paso 3.6.

### 3. Mirar y entender
1. `$PY $H/analizar.py crudo-1.mp4 an-1` y lee todas las hojas (`hoja-01.jpg`…) con tus ojos.
2. Entiende qué pasa: misión o lugar, qué hace el jugador, qué se ve que valga la pena, dónde hay pausas, menús, cargas, pantallas de "Moriste", caminatas o vuelos largos y cinemáticas.
3. **Juntar o separar:** crudos subidos juntos que son partes seguidas de lo mismo (misma misión, nombres 1, 2, 3…) van en un solo video. Lo que no tiene que ver va en videos separados.
4. Revisa si es el clip de algún día del plan (el id del nombre, paso 1.7, o `SEMANA` y `CLIPS` en `index.html`). Si sí, usa su guion de voz y su lugar.
5. Si un crudo no sirve (solo menús, se ve otra app, nada que contar), no lo edites: avísalo en el reporte, crea su marca `crudo-<id> saltar.txt` con el motivo (paso 1.3; así no se reporta en cada corrida) y no lo borres.
6. **Escoge ya si se programa y qué día** (paso 8.2): de eso depende la duración del paso 4.
   - Solo se programa el `d-` de miércoles a sábado de hoy o de un día que no ha pasado, en su día, y una sola vez: si en "usados" ya hay una marca `clip-<id> …` (editado, sale o no-programado), un video nuevo de ese clip no se programa. Dura de 61 a 70 s si su día es jueves o sábado del 12 de diciembre al 2 de enero, y de 30 a 40 s los demás días.
   - Con voz humana, la duración la pone la grabación (paso 2). Si su día es jueves o sábado de esas fechas y dura menos de 61 s, `validar.py` no la deja pasar: no se programa.
   - Todo lo demás (un `d-` que no se programa, un `r-`, una misión) se edita de 30 a 40 s (o lo que dure su voz humana), se sube a "Editados" sin marca `editado` (paso 6.3) y se reporta para que el dueño escoja el día.

### 4. Escribir el plan (`plan.json`)
Copia `ejemplo-plan.json` y llénalo:

- `fuentes`: los crudos, en el orden de la historia. `crudos`: sus ids y nombres en Drive.
- `frases`: la narración. Frases cortas (8 palabras o menos), cada una con su `clave`: la palabra que sale grande. Español de México, en segunda persona, al estilo de "Misiones". La primera frase es el gancho (se dice en los primeros 2 s).
  - Duración: de 30 a 40 segundos. Del 12 de diciembre al 2 de enero, si se publica en jueves o sábado, de 61 a 70 (TikTok paga lo de más de 1 minuto: 60 justos no cuentan). Lo que pasa del minuto es contenido real, nunca relleno.
  - Kokoro pronuncia mal algunos nombres: `pronuncia` los cambia solo en el audio (ya vienen "Jason" → "Yéison" y "GTA" → "ge te a").
- `tramos`: qué se queda, de qué crudo (`f`) y de qué segundo a qué segundo.
  - **Pausas fuera:** menús, cargas, negros, "Moriste", el jugador quieto, diálogos largos sin acción.
  - **Velocidad:** lo largo que sí sirve (manejar, volar, caminar al lugar) va con `vel` de 2 a 4; nunca más de 4 s seguidos de lo mismo a velocidad normal, salvo acción fuerte.
  - `foco` (0 a 1): dónde está la acción a lo ancho del crudo (la caja vertical toma una franja). `zoom`: `[1.0, 1.05]` por omisión; `[1.0, 1.25]` para acercarse al mapa. `"encuadre": "completo"` muestra el cuadro entero (sirve para el mapa). `"mudo": true` calla el juego en ese tramo.
  - La suma de los tramos (cada uno entre su `vel`) debe cubrir la voz. Si falta, `render.py` lo dice.
- `flechas`: donde la voz dice "aquí", "esta puerta", "este señor". Márcalas en el crudo: `{"fuente": {"f": 0, "t": 32.0, "x": 0.58, "y": 0.42}, "dur": 1.6, "angulo": 70}` (x, y del cuadro del crudo, de 0 a 1; `angulo` es hacia dónde apunta: 90 abajo, 0 derecha).
- `etiqueta`: la línea chica de arriba ("Misión · …" o el lugar). `spoiler`: ver reglas.
- `color`: corrección suave por omisión (contraste 1.08, saturación 1.16, un poco de nitidez). Súbela o bájala si el crudo es muy oscuro o muy lavado.
- `crf`: calidad del video (22 por omisión; más alto pesa menos). Solo se cambia en el paso 6.6.
- `publicacion`: el texto para las redes (con «AVISO DE SPOILER: …» al inicio si aplica, «Voz generada con IA» si la voz es Kokoro y de 3 a 5 hashtags), el título de YouTube (máximo 100 letras, con el mismo aviso al inicio si aplica y sin nombres de otras marcas) y sus etiquetas.

### 5. Voz, armado y revisión
1. `$PY $H/voz.py <carpeta>`. Escucha los tiempos que imprime. Nunca regeneres una voz que salió bien; solo si cambiaste el texto.
   - Si hay voz humana del clip (paso 1.7, ya bajada en el paso 2): corre `$PY $H/voz.py <carpeta> --audio <archivo>`. Si dice que la grabación no sigue el guion, no cambió nada: ajusta las frases a lo que se oye (sin cambiar el sentido) y vuelve a correrlo, o repórtalo. Con voz humana, el post no declara IA en la voz.
2. `$PY $H/render.py <carpeta> --prueba 8` para ver el arranque; luego `$PY $H/render.py <carpeta>`.
3. Lee `revision.jpg` con tus ojos y revisa:
   - El gancho se oye y se ve desde el primer segundo; ningún cuadro negro.
   - Los subtítulos se leen, no tapan lo importante ni la flecha, y no hay subtítulos ni minimapa del juego (si se ven, sube `recorte_abajo`).
   - Las flechas caen sobre el lugar correcto.
   - Nada gráfico en los primeros 15 segundos.
   - Termina 0.6 s o menos después de la última palabra.
   - Volumen cerca de −14 LUFS y pico de −1 dBFS o menos (lo imprime `render.py`).
4. Si algo falla, corrige el plan y vuelve a armar (máximo 3 veces). Si no queda bien, no lo subas: repórtalo.

### 6. Subir a "Editados"
1. Dentro de "Editados", busca la carpeta del día (`AAAA-MM-DD`, hora de Ciudad de México). Si no existe, créala con `create_file` (`contentMimeType: application/vnd.google-apps.folder`, `parentId` de "Editados").
2. `sha256sum final.mp4` y súbelo con `create_file`: `title` = `titulo_archivo` (`AAAA-MM-DD Tema corto.mp4`), `parentId` = carpeta del día, `contentMimeType: video/mp4`, `disableConversionToGoogleType: true` y `base64Content: "sha256:<hash>:<ruta absoluta de final.mp4>"`.
3. Revisa con `get_file_metadata` que pese lo mismo que `final.mp4`. Si no, manda a la papelera el archivo subido (`trash_file`: lo creó el conector) y vuelve a armarlo con `crf` 26 y luego 28 (como en el 6.6). Si sigue sin pesar lo mismo, no le pongas descripción ni marca `usado`: crea la marca `saltar` del crudo con el motivo y repórtalo una vez.
   - Si pesa lo mismo y se va a programar (paso 3.6), crea ya, antes de la descripción, la marca `clip-<id> editado.txt` en "usados". Su texto, en JSON: el id de Drive del editado, su título, `crudos` (los ids y nombres de los crudos que usó), `voz`, `duracion_s` (la que imprimió `render.py`), `spoiler`, `titulo_youtube` y `texto` (los de `publicacion` en `plan.json`). Si la corrida se corta después, el paso 0.3 lo ve.
4. Ponle la descripción con `update_file`: `crudo:<id1> crudo:<id2> clip:<id del clip> · <nombres de los crudos> · editado por Claude el <fecha>`. `clip:` va solo si es un clip del plan (paso 1.7). **Sin esa descripción ni la marca `usado`, el crudo nunca se limpia.** Lo que pasa después (si se programó o no) no va aquí: va en las marcas de estado de "usados" (pasos 6.3 y 8.4), porque su nombre sí se busca bien.
5. Por cada crudo que usó, crea su marca `crudo-<id> usado.txt` en "usados" (paso 1.3), con el título del editado en el texto.
6. Ojo: no está comprobado cuánto deja subir el conector (todo lo que ha subido pesa menos de 7 MB). Si rechaza el archivo, sube `crf` en `plan.json` (26, luego 28), vuelve a correr `render.py` y súbelo otra vez. Dilo en el reporte (paso 9), para que se agregue a «Reglas aprendidas».

### 7. Quitar el crudo de "clips crudos"
- El conector de Drive solo puede borrar lo que él creó; los crudos los sube el equipo. Si `canTrash` es verdadero, usa `trash_file`. Si no, lo hace `limpiar-crudos.gs` cada 15 minutos con la cuenta del dueño (la señal es la descripción del paso 6 o la marca `usado`).
- Nunca mandes un crudo a la papelera antes de que su video editado esté completo en "Editados". Un crudo con marca `saltar` nunca va a la papelera, aunque un editado lo nombre: `saltar` manda.
- Si en una corrida ves un crudo que ya tiene su editado desde hace más de una hora y sigue en "clips crudos", el script no está instalado o falló: dilo en el reporte con los pasos de instalación (están arriba del archivo `.gs`).

### 8. Publicar con Metricool
**Modo borrador** (desde el 14 de diciembre de 2026): nada sale solo. Cada post se crea con `draft: true` y el dueño lo aprueba en Metricool. La primera vez, revisa en `getScheduledPosts` cómo quedó: si `draft: true` no lo deja como borrador para aprobar, usa `autoPublish: false` (Metricool avisa en su app para publicar a mano) y dilo en el reporte (paso 9), para que se agregue a «Reglas aprendidas». Se sale del modo borrador solo cuando el dueño lo diga por escrito (en `CONTEXTO.md`), después de 10 posts seguidos aprobados sin cambios. Con una falla de reglas, vuelve 2 semanas.

1. `getBrandSettings`: la marca del canal (la que tiene TikTok, Instagram, Facebook y YouTube). Toma su `blogId` y su zona horaria.
2. `getScheduledPosts` de los próximos 10 días. Va **un clip por día, a las 8 p. m.** (hora de la marca). Los cortos de las 2 p. m. no cuentan como clip.
   - De miércoles a sábado, las 8 p. m. son del clip del día: el tablero crea «Publicar» esos cuatro días, aunque `SEMANA` todavía no traiga el clip. Solo el `d-` de ese día puede salir ahí, si faltan más de 60 minutos y no hay otro clip a las 8 en Metricool.
   - El domingo a las 8 sale el TikTok del video largo. El lunes y el martes no llevan clip (`REDES.horarios`).
   - Por eso todo lo demás (un `d-` cuyo día ya pasó, un `r-`, una misión) no se programa todavía: queda editado en "Editados" y se reporta. La propuesta es el martes a las 8 p. m. (`docs/monetizacion.md`, decisión 17). Si la junta la aprueba, cambian juntos `REDES.horarios`, `docs/estrategia-redes-paises-idiomas.md`, los pasos 0.2, 0.3, 3.6, 6.3 y 8.2 de este SKILL, `validar.py` y `docs/publicar-en-redes.md`.
   - Cuenta también las publicaciones del mes: Metricool cuenta cada red como una. `getScheduledPosts` solo da lo que falta por salir; lo que ya salió en el mes sale de la analítica del paso 0.2, que va desde el día 1. Si `CONTEXTO.md` dice el tope del plan («Plan de Metricool») y ya no alcanza, no programes: dilo en el reporte.
3. El video tiene que tener un enlace público: prueba `curl -sI "https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t"` (debe dar 200 y `video/mp4`). Si no, usa el enlace de Drive (`viewUrl`), que Metricool sube solo si Drive está conectado en Metricool.
4. `createScheduledPost` con todas las redes conectadas de la marca, en una sola publicación. En los días largos (jueves y sábado, del 12 de diciembre al 2 de enero) va el mismo video de 61 a 70 s en las cuatro redes: el corte de 35 s de la tarea «Versión de TikTok de 61 a 75 segundos» es para los clips que se editan a mano.
   - `providers`: `instagram`, `facebook`, `tiktok` y `youtube` (las que tenga conectadas la marca).
   - `text`: `publicacion.texto`. `media`: el enlace del paso 3. `draft: true` (modo borrador, arriba).
   - `instagramData`: `{"type": "REEL", "showReelOnFeed": true, "isAiGenerated": true}`.
   - `facebookData`: `{"type": "REEL", "title": <título>}`.
   - `tiktokData`: `{"privacyOption": "PUBLIC_TO_EVERYONE", "autoAddMusic": false, "isAigc": true}` (sin música: regla del canal).
   - `youtubeData`: `{"title": <titulo_youtube>, "type": "short", "privacy": "public", "madeForKids": false, "category": "GAMING", "isAiGeneratedContent": true, "tags": [...]}`.
   - La voz es de IA: se declara en las cuatro redes (regla del equipo para voces sintéticas). Facebook no tiene casilla: el texto dice «Voz generada con IA». Con voz humana, las tres casillas van en `false`.
   - `publicationDate`: `{"dateTime": "AAAA-MM-DDT20:00:00", "timezone": "America/Mexico_City"}`, y `date` = lo mismo con `-06:00`.
   - **Antes de mandarlo:** guarda `{"meta": {...}, "date": "...", "post": {...}}` en `post.json` (ver el inicio de `validar.py`; `meta.clip` es el id del clip y `ya_programados` son los posts del paso 8.2) y corre `python3 $H/validar.py post.json`. Si dice NO SE PROGRAMA, corrige y vuelve a correrlo. Si no se puede corregir, no lo programes: repórtalo.
   - Manda exactamente lo validado: `date` = `post.json["date"]`, `info` = el texto JSON de `post.json["post"]` y el `blogId` del paso 8.1. No cambies nada después de validar; si hace falta un cambio, vuelve a correr `validar.py`.
   - Cuando Metricool lo acepte, crea en "usados" la marca `clip-<id> sale <AAAA-MM-DD>.txt` (el día del post), con el título del editado en el texto. Solo entonces: esa marca quiere decir «programado».
5. Si Metricool da error, no lo repitas a ciegas: léelo, corrige lo que diga y prueba una sola vez más. Si sigue, repórtalo con el error tal cual. Si al final no se programa (por esto, por `validar.py` o por el tope), crea la marca `clip-<id> no-programado.txt` con el motivo (si tiene marca `editado`) y dilo en el reporte: el video queda listo en "Editados" para subirlo a mano.
6. Si el crudo es el clip del día del plan y la clave de Claude ya está guardada para el sitio, marca `drive-si` en `/api/estado` (ver `docs/automatizacion-claude.md`). Si responde 401, no insistas. Las redes se marcan cuando ya salieron (paso 0.2 de la corrida siguiente).

### 9. Reporte (corto, en español)
Por cada video: nombre, duración, enlace en "Editados", qué crudos usó, cuándo sale y en qué redes (con el enlace del planificador de Metricool), y que está en borrador esperando aprobación. Si no se programó (paso 3.6), dilo y por qué. Luego, lo que no se pudo y por qué (crudo sin servir, `validar.py` en rojo, error de Metricool, script de limpieza sin instalar). Nada técnico.

Si aprendiste algo que la siguiente corrida debe saber (qué hace `draft: true`, cuánto deja subir Drive), dilo al final, con fecha. Cada corrida es una sesión nueva que no guarda nada: alguien lo agrega a «Reglas aprendidas» en `main`. La tarea programada nunca hace commits.

## Tarea programada (no está creada)

El 11 de diciembre de 2026 el dueño pidió dejar guardado el agente sin editar todavía. Cuando diga que se active:
- Antes, esta carpeta (`.claude/skills/editar-clips/`) tiene que estar en `main`: las sesiones programadas clonan `main`.
- Antes, también: la prueba de subida de unos 40 MB a "Editados" y la prueba de `draft: true` en un post de prueba a futuro, las dos con el sí del dueño. La primera corrida solo crea la carpeta de marcas ("usados (preparando)", que al final pasa a "usados") y sus marcas (paso 1.3).
- Crear una tarea programada que abra una sesión nueva en cada disparo, con los conectores **Google Drive** y **Metricool**, de lunes a domingo a las 11:41, 13:41, 15:41 y 17:41 de Ciudad de México (`CRON_TZ=America/Mexico_City 41 11,13,15,17 * * *`): así lo subido antes de las 3:30 p. m. sale a las 8 p. m.
- En los días que edita el agente, las tomas se suben antes de las 3:30 p. m. Si no, la corrida de las 17:41 no alcanza a dejar el borrador con tiempo para aprobarlo.
- Texto de la tarea: «Corre la skill editar-clips del repo gta6-equipo: revisa la carpeta "clips crudos" de Google Drive y sigue `.claude/skills/editar-clips/SKILL.md` de punta a punta (marcas de usados, editar, subir a "Editados", dejar el crudo para limpiar, revisar con validar.py y dejarlo en borrador en Metricool para las 8 p. m.). Si no hay crudos nuevos, haz solo los pasos 0.2 (lo de ayer) y 0.3 (corridas cortadas), y avisa lo pendiente solo en la primera corrida del día. Al final, un reporte corto en español.» Sin claves, ids ni correos en el texto.
- Instalar `limpiar-crudos.gs` en script.google.com con la cuenta dueña de las carpetas.

## Lo que falta confirmar
- Que Metricool tome el video desde el enlace de Drive (la primera publicación lo dice). Según un recordatorio del 11 de diciembre (hora de México), «Empantanado» (unos 400 MB) se programó con un enlace de descarga de Drive; no está comprobado qué archivo tomó Metricool.
- Qué plan de Metricool tienen. El gratis da 20 publicaciones al mes y cuenta cada red como una; en diciembre ya van unas 34, así que probablemente ya es de pago o de prueba.
- Qué hace `draft: true` (modo borrador, paso 8), y si los borradores salen en `getScheduledPosts` (lo pide el paso 0.3).
- Cuánto deja subir el conector de Drive (paso 6).
- Que el script de limpieza quede instalado, con la versión que lee la carpeta "usados".
- Qué métrica de Metricool confirma que un Short de YouTube ya salió (paso 0.2).
- Que la búsqueda `fullText` del conector de Drive encuentre el `crudo:` de la descripción (paso 1.4). Ningún editado tiene descripción todavía. Si no lo encuentra, el paso 1.4 se queda con las marcas `usado`, que bastan. `limpiar-crudos.gs` lee la descripción con la cuenta del dueño, sin buscar.

## Reglas aprendidas
(Cada corrección del equipo se agrega aquí, con fecha, en `main` y desde una sesión con el dueño.)
- 14 de diciembre de 2026 (revisión del agente): `update_file` del conector de Drive no cambia el contenido de un archivo, y `getScheduledPosts` no da lo ya publicado. Por eso las marcas de "usados" son un archivo por crudo y lo publicado sale de la analítica.
- 14 de diciembre de 2026 (revisión de lo publicado): 4 Shorts seguidos de la misma misión salieron sin aviso de spoiler, «7 guiños» salió con «Imágenes vía @…» y la IA no se declaró en YouTube en «Rockstar tardó» ni en «Jason y Lucia». Por eso existen `validar.py` y el modo borrador.
