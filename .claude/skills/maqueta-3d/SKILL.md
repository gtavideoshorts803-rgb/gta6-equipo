---
name: maqueta-3d
description: Estilo «Maqueta 3D»: video educativo vertical de tema variado, explicado con una maqueta 3D hecha en Blender (escena en miniatura con luz real, hora del día, materiales y render) y narrado con voz de IA. Úsala cuando pidan «hazme una maqueta 3D de [tema]», «maqueta 3D sobre [tema]» o «video educativo en 3D». Usa las habilidades `blender-*` del repo. Es aparte de «Clip 3D» (el diorama low-poly) y de la edición de clips grabados.
---

# Maqueta 3D (videos educativos en Blender)

Estilo aparte de «Clip 3D» y de los clips grabados del juego. Un video corto que **enseña algo** con una maqueta 3D: una escena en miniatura, armada pieza por pieza en Blender, con luz real y una cámara que recorre lo que se explica.

Cómo pedirlo: «hazme una maqueta 3D de [tema]».

Nombre y estilo pedidos por el dueño el 14 de diciembre de 2026: contenido variado, videos educativos.

## Qué temas van
Variados, siempre para aprender algo, con un dato o una idea clara por toma. Sirve para los tres canales:
- **GTA 6:** cómo funciona algo del mundo real que sale en el juego (un huracán en Florida, los Everglades, un puerto, los Cayos), cómo se compara el juego con el lugar real, por qué un lugar es como es. Solo lo que digan guías publicadas.
- **Noticias de IA:** cómo funciona algo por dentro (un centro de datos, un chip, por qué gasta agua o luz).
- **Finanzas personales:** ideas explicadas con objetos (el interés compuesto como una torre que crece, a dónde se va un sueldo).
- Si el tema no es de ningún canal, hazlo igual y dilo en la entrega.

## Cómo quiero que trabajes
- Una vez que empieces, no me preguntes nada: decide tú y sigue hasta terminar.
- Hazlo todo tú: instala, configura y decide sin preguntarme nada técnico.
- Contéstame corto (máximo 5 líneas), en español y sin términos técnicos.
- Si falta el tema, no hagas el video: dime en una línea que ya quedó todo listo y cómo pedírtelo.

## PASO 1 · Preparar (cada sesión nueva)
Primero lee `.claude/skills/blender-core/SKILL.md`. Es la entrada a las 32 habilidades `blender-*` y dice cuál usar para cada cosa.

**En la nube (Linux, sin Blender instalado).** Desde la raíz del repo:
`bash .claude/skills/maqueta-3d/herramientas/preparar-nube.sh && source ~/.maqueta3d/env.sh`
- Instala Python 3.13, Blender 5.3 como módulo (`bpy` 5.3.1 de PyPI), las librerías de gráficos, `espeak-ng` y la voz Kokoro. Deja `MAQUETA_PY`, `BLENDER_EXE` (el `blender` falso: `herramientas/blender-nube.sh` → `blender_bpy.py`), `KOKORO` y `FFMPEG`.
- Las herramientas de las habilidades se corren así: `python3 .claude/skills/blender-core/scripts/run_in_blender.py --blend <archivo> --tool <herramienta> -- <opciones>`. Usa `--list` para verlas y `-- --help` para sus opciones.
- Si algo falla, el detalle está en `~/.maqueta3d/preparar.log`. Arréglalo y vuelve a correrlo: salta lo que ya está.

**En una compu con Blender 5.2 o más nuevo.** Si está MCP for Blender (`ahujasid/mcp-for-blender`), trabaja en el Blender abierto y mira cada paso con capturas. Si no, usa `run_in_blender.py` igual que en la nube; encuentra Blender solo, o con `BLENDER_EXE`.

### Notas de la nube (probado el 14 de diciembre de 2026)
1. blender.org está bloqueado: por eso se usa `bpy` de PyPI. `bpy` 5.x pide Python 3.13; «Clip 3D» sigue con su propio `bpy` 4.5 en Python 3.11 y no se mezclan.
2. Sin `libegl1` y `libegl-mesa0`, el render con ajuste de color se cae («Couldn't open libEGL.so.1»). `preparar-nube.sh` ya las instala. Los avisos de CUDA y Vulkan no importan.
3. Tiempos medidos (CPU, 432×768, 16 muestras): Cycles unos 11 s por imagen y Eevee unos 27 s. Usa **Cycles con `--device CPU`**.
4. Un video animado cuadro por cuadro a 1080×1920 tarda horas aquí. En la nube haz **una imagen fija por toma** a resolución completa y dale movimiento al armar el video (acercamiento lento o paneo con `FFMPEG`). La animación de verdad, cuadro por cuadro, va en una compu con tarjeta de video.
5. Poly Haven no está en la red permitida de la nube: aquí modela tú las piezas y los materiales (`blender-pbr-materials`, `blender-texturing`, `blender-environment-kits`). En la compu, Poly Haven se activa con su casilla en el add-on de MCP for Blender.
6. La nube se borra al terminar la sesión: el video final se sube a Google Drive o se manda al chat antes de cerrar.

## PASO 2 · Haz el video
1. **Datos.** Busca y verifica cada dato en fuentes publicadas. Anota la fuente (con URL) de cada uno en `descripcion.md`. Nada inventado. Lo que no coincida entre fuentes no va como dato.
2. **Guion.** Gancho dicho con voz en los primeros 2 segundos. Una idea por toma, de 5 a 8 tomas, de 30 a 60 segundos en total. Guion propio, en español de México, con frases cortas. Enséñamelo sin esperar mi aprobación.
3. **Maqueta.** Arma la escena de cada toma (`blender-scene-setup`, `blender-hardsurface-modeling`, `blender-environment-kits`, `blender-geometry-nodes`). La luz y la hora del día con `scene_mood` (`blender-time-of-day`); el clima con `blender-weather-fx`; el encuadre vertical con `camera_frame` (`blender-camera-framing`).
4. **Revisa con tus ojos.** Haz una vista previa chica de cada toma (`render_batch --preset preview`), ábrela y corrige antes del render final.
5. **Voz.** Kokoro, voz `em_alex`, `lang="es"`, todo el guion en una sola toma. Puedes usar `.claude/skills/clip-3d/herramientas/voz_kokoro.py` con `MAQUETA_PY`. Kokoro dice «Hasson»: «Jason» se manda como «Yéison».
6. **Render y armado.** Render final de cada toma (`render_batch`). Arma el video con `FFMPEG` (o con `blender-video-editing`): cada toma dura lo que su frase, con movimiento suave de cámara, y la voz encima.
7. **QA.** Revisa el video completo: duración, que lo que se ve sea lo que se dice, audio y zonas seguras.

## Reglas que nunca se rompen
- 1080×1920 a 30 fps. La voz desde el primer cuadro. Sin intro ni outro: el video termina como máximo 0.6 s después de la última palabra.
- Una toma por idea: en pantalla solo lo que se está explicando, y lo que se ve representa lo que se dice en ese momento. Lo importante al centro.
- Nada importante arriba de y≈230, abajo de y≈1500 ni en la columna derecha (la tapa la interfaz de la app).
- Sin texto en español quemado: solo «GTA 6», nombres de lugares y números (regla del canal desde la semana 2). Si el dueño pide subtítulos, se agregan y se anota aquí en «Reglas aprendidas».
- Audio a −14 LUFS y pico ≤ −1 dBTP. Que funcione sin música.
- Modelos propios: nunca copies modelos, texturas ni logos del juego, de Rockstar ni de otras marcas, ni datos de los puntos de GTABase. De afuera solo Poly Haven (CC0).
- Sin spoilers de la historia de GTA 6.
- Nunca pongas claves, tokens, teléfonos ni correos en el repo. Un video a la vez.

## PASO 3 · Entrega
- Abre el video final y dime en pocas líneas qué hiciste, qué debo revisar y la descripción con las fuentes.
- Si te corrijo algo, aplícalo y agrégalo abajo, en «Reglas aprendidas», con fecha (commit y push).

## Herramientas propias (en esta carpeta)
- `herramientas/preparar-nube.sh`: prepara la nube (paso 1).
- `herramientas/blender-nube.sh` y `herramientas/blender_bpy.py`: el `blender` falso de la nube. Imita `blender -b [archivo.blend] --python-expr … -P script.py -- opciones`, que es lo que usa `run_in_blender.py`.

## Ejemplo
- `ejemplos/millonarios-miami/`: el primer video (14 de diciembre de 2026). `lineas.py` (guion), `voz.py` (voz y tiempo de cada frase en `tiempos.json`), `maqueta.py` (las 7 tomas: la maqueta de Miami, pilas de monedas y números en 3D), `armar.py` (acercamiento por toma y voz) y `descripcion.md` (fuentes). Orden: voz → maqueta → `scene_mood` → `render_batch` → armar.
- Lo que se aprendió: la cámara va del lado del mar, con las torres atrás, para que no tapen; los números caben en vertical si las pilas están a ±0.85; una mesa grande abajo tapa la franja negra del horizonte. Render final: de 45 a 85 s por toma a 1080×1920 con 32 muestras.
- Voz: recorta el silencio con margen (umbral 0.004 y 0.1 s antes) o se come la primera sílaba. Kokoro a veces se come un «En» al inicio de frase: si el transcriptor no lo oye, cambia la frase. La sonoridad se ajusta en dos pasadas sobre la voz; con pico de −1.5 dBTP queda cerca de −15 LUFS.

## Reglas aprendidas
Cada corrección del equipo se agrega aquí, con fecha.

- 15 de diciembre de 2026 («La ciudad de cartón»): el dueño rechazó la versión hecha con 3D en el navegador (Remotion con React Three Fiber): «la animación se ve de mala calidad». La imagen siempre sale de Blender con Cycles (luz, sombras y desenfoque reales). Remotion solo arma: tomas, movimiento de cámara, subtítulos, sonido y voz.
- 15 de diciembre de 2026: tampoco le gustó la voz de Kokoro. La voz va con ElevenLabs. Si no hay créditos, se avisa y se arma con Kokoro solo como prueba.
- 15 de diciembre de 2026: el dueño pidió subtítulos. Van palabra por palabra, con 4 palabras como máximo y 2 líneas. El texto es crema, sobre una tira de papel rasgado, y la palabra que suena lleva marcador mostaza. Usan Baloo 2 ExtraBold de 64 px o más, entre el 62 y el 74 % de la altura. Llevan acentos y signos de apertura.
- 15 de diciembre de 2026: la prueba con imágenes fijas y acercamientos «se ve muy sobria» y la voz salió «sin vida». El video va animado de verdad, en stop motion a 12 cuadros por segundo y al ritmo de la voz. La figurita saluda, brinca, señala y reacciona; las cosas brotan, se doblan, giran y caen; la cámara se mueve. Cada movimiento se amarra a una palabra del guion. El motor está en `videos/ciudad-de-carton/blender/anim.py`. La voz de ElevenLabs va con emoción: modelo `eleven_v4` con etiquetas como [excited] o [curious].
- 15 de diciembre de 2026: la descripción de la publicación no menciona ElevenLabs. Solo dice «Narración con voz de IA».
