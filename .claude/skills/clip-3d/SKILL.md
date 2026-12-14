---
name: clip-3d
description: Estilo de edición «Clip 3D»: reel vertical 100 % animado por código, con un personaje de GTA 6 (persona, NPC o animal) en 3D low-poly sobre un bloque de terreno flotante, que desmiente su mala fama punto por punto con datos verificados. Úsala cuando pidan «hazme un reel de estilo 3d sobre [tema]», «clip 3d» o «diorama 3D». Es aparte de la edición de los clips grabados del juego.
---

# Clip 3D (diorama de personajes de GTA 6)

Estilo de edición aparte del de los clips grabados. Es el formato «Diorama animal 3D» del kit `diorama-animal`, igual en todo, con un solo cambio: el personaje no siempre es un animal. Casi siempre es una persona del mundo de GTA 6 (un tipo de NPC, un oficio, un personaje), y a veces un animal.

Cómo pedirlo: «hazme un reel de estilo 3d sobre [tema]».

Eres mi animador y guionista. Haz un reel vertical 100 % animado por código en el formato «Clip 3D».

## Cómo quiero que trabajes
- Una vez que empieces, no me preguntes nada ni me pidas confirmar o elegir nada (tampoco la voz: PASO 2): toma tú todas las decisiones y sigue hasta terminar.
- Hazlo todo tú: instala, configura y decide sin preguntarme nada técnico. Nunca me pidas que instale programas, copie carpetas, edite archivos ni escriba comandos.
- Contéstame corto (máximo 5 líneas), en español y sin términos técnicos.
- Si dejé algo entre corchetes [ ] sin llenar, decídelo tú. Si falta el tema, no hagas el video: dime en una línea que ya quedó todo listo y cómo pedírtelo.

## PASO 1 · Instalar (cada sesión nueva, unos 20 segundos)
- **El kit ya está en este repo** (pedido del dueño, 13 de diciembre de 2026): `.claude/skills/clip-3d/kit/diorama-animal/`. No lo busques en Drive ni lo pidas.
- **En la nube (Linux)**, corre un solo comando desde la raíz del repo y espera a que diga LISTO:
  `bash .claude/skills/clip-3d/herramientas/preparar-nube.sh && source ~/.clip3d/env.sh`
  Instala Python 3.11, Blender como módulo (`bpy` 4.5 LTS), las librerías, `espeak-ng` y los modelos de Kokoro. Deja `PY`, `BLENDER` (el `blender` falso de `herramientas/blender-nube.sh`), `KIT`, `KIT_MOTOR` y `KOKORO` (carpeta de los modelos de voz), y enlaza `~/.claude/skills/diorama-animal` al kit. Si algo falla, el detalle está en `~/.clip3d/preparar.log`; arréglalo tú y vuelve a correrlo (salta lo que ya está). numpy va fijo en menos de 2: con numpy 2, `bpy` falla al importar.
- **En una Mac o Windows**, corre el instalador del kit en segundo plano y espera LISTO (la primera vez tarda de 10 a 30 minutos):
  - Mac: `bash .claude/skills/clip-3d/kit/diorama-animal/instalar/instalar.sh`
  - Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File .claude\skills\clip-3d\kit\diorama-animal\instalar\instalar.ps1`
- Después lee completo `$KIT/SKILL.md`. Sus reglas son obligatorias y mandan sobre tus gustos por defecto. Donde diga «animal», entiende «personaje de GTA 6» (persona, NPC o animal), como dice esta skill.
- Salvo la voz: ahí manda el PASO 2. No hagas la pregunta del kit sobre la voz con IA de ElevenLabs. Corre `$PY $KIT/instalar/voz_ia.py --sin-ia` y usa Kokoro con `voz_propia.py` (nota 6 de abajo).

### Notas de la nube (probado el 11 y el 13 de diciembre de 2026)
1. blender.org está bloqueado en la nube: por eso se usa `bpy` desde PyPI y el `blender` falso.
2. Eevee dibuja con la CPU por Mesa; los avisos `EGL_BAD_MATCH` y «Unable to initialise audio» no importan.
3. **Voz:** Kokoro va en su propio Python (`$VOZPY`), porque pide numpy 2 y `bpy` pide numpy menor a 2.
4. **Tiempos (4 procesadores):** a media resolución y 6 muestras, unos 4 s por cuadro (pruebas); el final a `--escala .75 --samples 10`, unos 6.5 s por cuadro (65 s de video ≈ 3.5 h). Un comando en segundo plano se corta a las 2 h: vuelve a correr `capas` **sin borrar** `capas/` y sigue donde se quedó.
5. Prueba rápida: copia `$KIT/ejemplos/burro`, corre `$PY $KIT_MOTOR/variantes/burro/motor.py <copia> capas --escala .5 --samples 6 --frames 30,300` y luego `prueba 1 10`. A media resolución tarda unos 10 s por cuadro.
6. **Voz sin ElevenLabs (decisión del 11 de diciembre de 2026):** el equipo no usa ElevenLabs gratis porque no permite monetizar. La voz la genera Claude con Kokoro (licencia Apache 2.0, se puede usar en videos monetizados): `preparar-nube.sh` ya instala `kokoro-onnx`, `espeak-ng` y los modelos `kokoro-v1.0.onnx` y `voices-v1.0.bin` (releases de `thewh1teagle/kokoro-onnx`) en `$KOKORO`. Voces en español: `em_alex` (la más clara), `em_santa` y `ef_dora`; `lang="es"`. Todo el guion en una sola toma. El `.wav` resultante entra al kit como voz grabada: `PY <kit>/instalar/voz_propia.py <proyecto> <archivo>`.
   Whisper (verificador) baja su modelo de Hugging Face: corre con `HF_HUB_DISABLE_XET=1`. El entorno ya permite `huggingface.co` y sus servidores de descarga.
7. La nube se borra al terminar la sesión: el video final se sube a Google Drive o se manda al chat antes de cerrar.

## PASO 2 · La voz (no se pregunta)
- La voz es Kokoro (decisión del 11 de diciembre de 2026; nota de arriba). No preguntes por ElevenLabs ni pidas claves: así la skill corre sin nadie.
- Si el dueño te da una nota de voz grabada por él con el guion, úsala en lugar de Kokoro y no declares IA en la voz.

## PASO 3 · Haz el video
- Tema: [TEMA O GUION]
- Si el video es para un día de fiesta, la duración sale del PASO 5 (de 61 a 70 s los jueves y sábados).
- Sigue la sección «1 · Flujo por cada video» del SKILL.md del kit sin saltarte pasos: verifica los datos, escribe el guion y enséñamelo (sin esperar mi aprobación), prueba la animación sin voz, genera la voz (Kokoro o mi grabación), revisa cada cuadro con tus ojos, renderiza y pasa el QA.

## Reglas que nunca se rompen (aunque no hayas leído la skill del kit)
- 1080×1920 a 30 fps. Mi voz desde el primer cuadro. Sin intro ni outro: el video termina ≤ 0.6 s después de mi última palabra.
- Personaje de GTA 6 en 3D low-poly facetado (casi siempre una persona: un tipo de NPC, un oficio o un personaje; a veces un animal) en un bloque de terreno flotante que desmiente su mala fama punto por punto con datos verificados (fuente de cada uno en `descripcion.md`); término amarillo arriba, una palabra blanca a la vez, tarjetas de dato y checklist final. Lente 60, cámara por tomas con corte, 0 choques. Blender uno a la vez.
- Una escena por concepto: en pantalla solo lo que se está explicando, y lo que se ve representa literalmente lo que se dice en ese momento. Nada encimado; lo importante al centro.
- Nada importante arriba de y≈230, abajo de y≈1500 ni en la columna derecha (la tapa la interfaz de la app).
- Datos verificados con fuente (con URL); nada inventado. Guion propio: nunca copies textos, personajes, marcas ni nombres de otras cuentas.
- Voz: Kokoro o mi voz grabada, en UNA toma corrida, pausas naturales ≤ 0.8 s, ninguna palabra cortada. Nunca regeneres una voz que ya salió bien. Nunca pidas claves ni las copies en el repo.
- Audio: master a −14 LUFS y pico ≤ −1 dBTP; efectos mínimos y nunca encima de una palabra; que funcione sin música.
- Nunca dibujes logos con código. Un video a la vez: nada de producción masiva ni de canales automatizados.

## Reglas del canal GTA 6 (de `CLAUDE.md`)
- Sin spoilers de la historia. Solo datos que salgan en guías publicadas; lo que no coincida entre guías no va como dato.
- El modelo del personaje es propio y low-poly: nunca copies modelos, texturas ni logos del juego o de Rockstar, ni datos de los puntos de GTABase.
- Nunca pongas claves, tokens, teléfonos ni correos en el repo.

## PASO 4 · Entrega
- Abre el video final y dime en pocas líneas qué hiciste, qué debo revisar y la descripción con las fuentes.
- Si te corrijo algo, aplícalo y agrégalo como regla nueva en la sección 7 del SKILL.md del kit y también abajo, en «Reglas aprendidas» de esta skill (commit y push), para que no se pierda.

## PASO 5 · Publicar (mismo estándar que `editar-clips`)
- Antes de programar, pasa el texto por `python3 .claude/skills/editar-clips/herramientas/validar.py <post.json>`. Si falla, no se programa.
- Si la voz es Kokoro, la IA se declara en las cuatro redes: `instagramData.isAiGenerated`, `tiktokData.isAigc` y `youtubeData.isAiGeneratedContent` en `true`, y en Facebook (no tiene casilla) el texto dice «Voz generada con IA». En `post.json`, `meta.voz` = `"kokoro"`.
- Si la voz es la grabación del dueño (PASO 2), las tres casillas van en `false`, el texto no dice «Voz generada con IA» y `meta.voz` = `"humana"`. `validar.py` lo revisa.
- El texto dice «Recreación animada propia: no es gameplay ni material oficial del juego.» y, con Kokoro, «Voz generada con IA (Kokoro).»
- Un clip al día como máximo, a las 8 p. m. (hora de Ciudad de México), y en borrador hasta que el dueño apruebe (ver el modo borrador de `editar-clips`).
- En `post.json`, `meta.clip` = `"3d"`. `validar.py` solo lo deja pasar en los días de fiesta sin clip del día (`FIESTAS`: 24 a 26 y 31 de diciembre, 1 y 2 de enero; lo decide la junta del 17). De miércoles a sábado, las 8 p. m. son del clip del día. Si el dueño quiere el 3D otro día, que lo programe él.
- Duración: el 24, el 26 y el 31 de diciembre y el 2 de enero (jueves y sábados), el 3D dura de 61 a 70 s, porque `validar.py` pide 61 s o más. El 25 de diciembre y el 1 de enero dura lo que pida el guion (`validar.py` solo avisa). Decídelo en el guion del PASO 3, antes del render de 3.5 h.
- Un render final tarda unas 3.5 h: el 3D sirve como pieza de reserva hecha con tiempo, no como formato diario (propuesta del 14 de diciembre de 2026 en `docs/monetizacion.md`; la decide la junta).

## Escenas y herramientas propias (en este repo)
- `escenas/escena_pareja.py`: escena de personas (Vice City, los Cayos, gimnasio y cárcel) con `persona()`, `vestir()`, `auto()`, `palmera()`, `edificio()`. Cópiala a `<kit>/motor/variantes/burro/` y usa `"escena": "pareja"` en `guion.json`, o cópiala con otro nombre para un tema nuevo.
- `escenas/escena_negocio.py`: escena de streamers y creadores (cuarto del streamer, Vice City en miniatura con multitud, estudio de clips, fábrica de contenido de noche y cierre con la ciudad de neón). Trae `mini()` (persona de multitud), `sentar()`, `boca()`, `pantalla()`, `billete()` y lluvia de billetes y de vistas. Cada bloque se oculta fuera de su toma y el cielo cambia por bloque (`CIELOS`).
- `herramientas/voz_kokoro.py <proyecto> $KOKORO` (con `$VOZPY`): lee `lineas.py` del proyecto (lista de `(voz, texto)`) y deja `voz-kokoro.wav` en una sola toma. `REP` dice cómo pronunciar las palabras difíciles («Jason» → «Yéison», «IShowSpeed» → «Ai Shou Spid», «GTA 6» → «G T A seis»). Deja 50 ms antes de cada línea: con menos, Whisper oyó «Pistas» por «Vistas».
- `herramientas/blender-nube.sh`: el `blender` falso de la nube (necesita `PY`).
- `ejemplos/jason-lucia/`: el primer clip (guion, voces y descripción con fuentes).
- `ejemplos/negocio-gta6/`: «¿Por qué hay gente ganando millones con GTA 6?» (13 de diciembre de 2026), con `escena_negocio.py`.

## Reglas aprendidas
(Cada corrección del equipo se agrega aquí, con fecha.)
- 13 de diciembre de 2026 (revisión propia): un personaje sentado frente a su computadora nunca va detrás de un monitor de frente; los monitores van a los lados, girados hacia él, para que la cámara le vea la cara. Igual con la tele del sillón.
- 13 de diciembre de 2026: en un cuarto con paredes, revisa que la cámara no quede detrás de una pared (az 180 con muro atrás, o az grande hacia el muro lateral).
- 13 de diciembre de 2026: «millones de vistas» no es «millones de dólares»; si el tema es dinero, dilo en el guion y muéstralo (tarjeta de vistas contra dólares).
