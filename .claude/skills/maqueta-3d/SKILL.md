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

- `ejemplos/videojuego-rascacielos/`: video largo con guion del dueño (106 s, 10 bloques, 30 imágenes), escala real en metros, subtítulos «Texto», contadores, altímetro, música y efectos sintetizados, portada y un segundo gancho. Todo se rehace con `renderizar.sh`.

- `ejemplos/bonnie-clyde-comic/`: video en **estilo cómic** (83 s), recreando el tema y el orden de un video de otro canal con guion propio. Escenas 3D con tinta (Freestyle) y filtro de cómic (`comic.py`: bandas de color, trama de puntos, papel), viñetas dibujadas en código (cartel, mapa, siluetas genéricas de las parejas), letreros y onomatopeyas con la letra Bangers (OFL), campana de box y efectos sintetizados. Todo se rehace con `renderizar.sh` (unos 25 min).

## Reglas aprendidas
- 16 de diciembre de 2026 (pedido del dueño, video «El videojuego más caro que un rascacielos»): cuando el dueño da su propio guion y sus tomas, se respetan tal cual, aunque duren más de 60 s (este, 106 s) o tengan más de 8 tomas. Ese video lleva subtítulos palabra por palabra (máximo 4 en pantalla) con la tipografía de la referencia «Texto» y cifras en dorado; también lleva los textos en español que pidió en pantalla, música original y efectos en las acciones. En los cortes entre tomas no va ningún sonido.
- Kokoro se come la primera palabra cuando la frase empieza con «A», «Así» o «En». Si la frase empieza con «… » en el texto de la voz, ya no se la come (`voz.py` del ejemplo `videojuego-rascacielos`).
- Las tareas en segundo plano de la nube se cortan a los 30 minutos si no se les da más tiempo: el render de muchas imágenes se lanza con tiempo largo y salta las que ya están.
- Después de codificar el audio en AAC, el pico sube casi 1 dB: limita con sobremuestreo (192 kHz) antes de codificar y mide el MP4, no el WAV.
- 22 de diciembre de 2026 (pedido del dueño: «recrea este video con otro estilo de animación, pero que sea igual»): si el video de referencia es de otro creador, se copia el tema, los pasos y el orden, pero el guion se escribe con palabras propias y el arte es propio. Los personajes del juego van como siluetas genéricas, sin caras. Lo que sea spoiler de la historia (cuántos finales hay, qué pasa en ellos) se quita aunque la referencia lo diga.
- Estilo cómic en la nube: Freestyle funciona con Cycles en `bpy` 5.3 (hay que crear el `linestyle` del lineset a mano); a 1188×2112 con 20 muestras, cada escena tarda de 45 a 95 s.
