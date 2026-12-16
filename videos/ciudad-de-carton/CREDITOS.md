# Créditos y origen de todo lo que sale en «La ciudad de cartón»

## Imagen

- Todo es una maqueta 3D hecha por código en Blender (`blender/taller.py`, `blender/piezas.py` y `blender/tomas.py`): mesa, tapete, edificios, coches, palmeras, tren, mapas, refri, cajas, canicas, letreros y figurita.
- Se renderiza con Cycles, con luz de lámpara, sombras y desenfoque de lente reales.
- Está animada cuadro por cuadro, como stop motion, a 12 cuadros por segundo (`blender/anim.py` y `blender/animadas.py`). La figurita tiene brazos, cabeza, ojos y cuerpo que se mueven, y cada gesto cae en la palabra que dice la voz (`scripts/plan-tomas.ts` saca los tiempos de `src/data/tiempos.json`).
- El grano, la viñeta y los subtítulos se agregan al armar en Remotion.
- Los materiales (cartón con su corrugado, cartulina, madera, plástico, cinta, albanene) son nodos procedurales. El tapete, las calles, los mapas y el anuncio de medio tono se dibujan con Pillow al momento, con semillas fijas.
- No se descargó ningún modelo, imagen, captura ni mapa. No se usó nada de Poly Haven.
- Los mapas son islas inventadas. No copian ningún mapa real ni del juego.
- No hay logos, personajes, música ni tipografía de Rockstar o de PlayStation. «GTA 6», «PS4» y «PS5» solo salen como texto simple en letreros de papel.
- El letrero del final dice «HEX RECORDS», la marca del equipo.

## Sonido

- **Voz:** narración con IA. El guion está en `src/data/guion.ts`.
  - Escena 1: ElevenLabs, modelo `eleven_v4`, voz «Isaac» de su biblioteca, con etiquetas de emoción (`public/audio/eleven/`).
  - Escenas 2 a 10, mientras no haya saldo de ElevenLabs: Kokoro en local (`kokoro-onnx`, voz `em_alex`, español latino `es-419`), con `scripts/voz.py`.
  - Para publicar con fines comerciales, la voz de ElevenLabs debe salir de un plan de pago.
- **Tiempos de cada palabra:** faster-whisper (modelo `small`), en local.
- **Efectos (todos sintetizados por código en `scripts/efectos.py`, semilla fija, sin grabaciones de nadie):**
  - `carton-0..2`: golpe de cartón (ruido filtrado con caída corta).
  - `cinta`: cinta adhesiva que se despega (ruido con chasquidos).
  - `canica-0..2`: canicas que chocan (senos agudos con caída rápida).
  - `chorro`: chorro de canicas (muchos clics al azar sobre ruido).
  - `traqueteo`: tren de madera (golpes periódicos filtrados).
  - `freno`: frenón (ruido que baja de tono).
  - `pop`: aparición de golpe (seno que sube con caída).
  - `zumbido`: motor de la base giratoria (tono grave con armónicos).
  - `engrane`: engrane de madera (clics periódicos).
  - `foco`: foquito que prende (clic con zumbido eléctrico corto).
- **Música:** no lleva. Si se pone `public/audio/musica.mp3` (con permiso de uso), suena sola y baja 12 dB cuando habla la voz.

## Letra

- Baloo 2 ExtraBold, de The Baloo 2 Project Authors, con licencia SIL Open Font License 1.1 (`public/fonts/LICENCIA-Baloo2.txt` y `blender/fuentes/LICENCIA-Baloo2.txt`). Vino del paquete `@fontsource/baloo-2`. Se usa en los subtítulos y en los letreros de la maqueta.
- Orbitron ExtraBold, de The Orbitron Project Authors, con licencia SIL Open Font License 1.1 (`blender/fuentes/LICENCIA-Orbitron.txt`). Vino del paquete `@fontsource/orbitron`. Solo en el letrero «HEX RECORDS».

## Herramientas

- Blender 5.3 (módulo `bpy`) con Cycles, para la maqueta.
- Remotion 4, para armar las tomas, los subtítulos, los efectos y la voz.
- La mezcla final se normaliza con ffmpeg (`loudnorm`) a −14 LUFS y −1 dBTP.

## Datos del guion y sus fuentes

- **Más de 200 GB de descarga.** Las fuentes no coinciden en la cifra exacta (210 a 223 GB), por eso el guion dice «más de doscientos gigas».
  - [TweakTown: tamaño de descarga](https://www.tweaktown.com/news/114341/grand-theft-auto-6-download-size-revealed-and-yes-its-over-200-gb/index.html)
  - [TweakTown: espacio libre en PS5 y Xbox](https://www.tweaktown.com/articles/11710/heres-how-much-free-space-gta-6-needs-on-ps5-and-xbox-series-x-s/index.html)
  - [GTABoom: 210 GB en PS5](https://www.gtaboom.com/gta-6-is-reportedly-a-210-gb-download-on-ps5-4269)
- **PS5: 16 GB de memoria y disco de 5.5 GB/s.**
  - [Tom's Hardware: especificaciones de PS5](https://www.tomshardware.com/news/ps5-specs-revealed-cpu-gpu)
  - [Gematsu: especificaciones técnicas de PS5](https://www.gematsu.com/2020/03/ps5-technical-specifications-announced)
- **Unas 100 veces más rápido que el disco de PS4** («muy aproximadamente», según Mark Cerny).
  - [GamesRadar: Sony habla del SSD de PS5](https://www.gamesradar.com/sony-talks-ps5-ssd)
  - [GameSpot: Sony repite «100 veces más rápido»](https://www.gamespot.com/articles/ps5-will-be-100-times-faster-than-the-ps4-sony-rei/1100-6477620/)
- **El mapa es más o menos el doble que el de GTA 5.**
  - [PC Gamer](https://www.pcgamer.com/games/grand-theft-auto/gta-6-map-is-apparently-3-times-larger-than-red-dead-redemption-2-twice-as-large-as-gta-5/)
  - [IBTimes](https://www.ibtimes.co.uk/gta-6-update-rockstar-confirms-map-twice-size-gta-5-1829061)
- **Unas 30 veces por segundo (30 fps en consola).**
  - [VGC: GTA 6 a 30 fps](https://www.videogameschronicle.com/news/gta-6-is-confirmed-to-be-30-frames-per-second-at-launch-no-performance-mode-at-launch/)
  - [TweakTown: Rockstar dice 30 fps](https://www.tweaktown.com/news/113337/rockstar-says-gta-6-will-run-at-30-fps-and-its-tech-team-is-still-unsure-about-a-60-fps-mode/)
- **Las técnicas** (carga por zonas, quitar lo que no se ve, niveles de detalle y pop-in) son generales de los juegos de mundo abierto. Rockstar no ha explicado aquí su motor.
