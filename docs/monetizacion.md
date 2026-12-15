# Cómo cobrar con el canal GTA 6, con lo que ya corre

Análisis del 14 de diciembre de 2026. Lo hicieron 10 agentes de Claude:
- 4 juntaron datos: Metricool, el repo, las automatizaciones y las reglas de cada red.
- 3 propusieron estrategias distintas.
- 1 las juzgó.
- 2 trataron de desmentir el resultado. Sus correcciones ya están aplicadas aquí.

Es una **propuesta**. Lo que cambia reglas del repo (`REDES`, `api/_plan.js`, `CLAUDE.md`) lo aprueba la junta del jueves 17 de diciembre. Cuando se apruebe, cambian juntos `REDES` y `docs/estrategia-redes-paises-idiomas.md`.

**Segunda investigación (14 de diciembre):** `docs/investigacion/segunda-investigacion-2026-12-14.md`. La hicieron agentes que no vieron este documento. Trae todo lo que pide cada red para cobrar y corrige este plan en varios puntos: el nivel de 500 de YouTube pide también 3,000 horas o 3 millones de Shorts, los Shorts de más de 1 minuto con reclamo se bloquean en todo el mundo, y la puerta de TikTok pide 3 veces el ritmo. Para investigar cada quien: `docs/investigacion/formato.md`.

**Idiomas, redes y duraciones (15 de diciembre):** `docs/investigacion/idiomas-redes-duraciones-2026-12-15.md`, con los números de YouTube Studio.

## En corto

1. **En estas 12 semanas ninguna red va a pagar.** Hay 14 suscriptores en YouTube, 7 seguidores en TikTok y 0.0 de ingresos. Los umbrales están lejos.
2. **Lo que sí se gana ahora es el derecho a cobrar después.** YouTube revisa el canal entero antes de aceptarlo. Hoy hay cosas publicadas que pueden hacer que lo rechace.
3. **El video largo es la única ruta a las horas que cobran.** La serie del domingo «Lo comprobamos» es el formato que la ayuda de YouTube dice que *puede* cobrar: gameplay con comentario paso a paso. No es garantía: depende también de que Take-Two lo tolere.
4. **Se rehace con tomas propias lo que ya ganó:** la lista de guiños y el explicativo «¿Por qué…?».
5. **Se cierra la automatización con candados** para que no vuelva a pasar lo del 13 y el 14 de diciembre: marcas de usados, `validar.py` y modo borrador.
6. **Meta al 9 de marzo:** de 300 (mínimo) a 500 (meta buena) suscriptores, 12 episodios limpios y el titular del cobro listo.

## Dónde estamos (Metricool, del 5 al 13 de diciembre)

| Red | Seguidores | Vistas | Notas |
|---|---|---|---|
| TikTok | 7 | 10,755 en 14 videos (mediana de unos 542) | 0.65 seguidores por cada 1,000 vistas. Probablemente es cuenta personal (ningún video reporta guardados), pero no está comprobado. |
| YouTube | 14 | 10,775 del canal (solo del 5 al 11) | 1.3 suscriptores por cada 1,000 vistas, unos 12 netos por semana. Metricool da nulo en cada video: no se sabe cuál funcionó ni cómo va «Empantanado». |
| Instagram | 1 (dato poco confiable) | 4,678 de reels | Es la única red con retención. Unas 32 h vistas. |
| Facebook | 0 o 1 | 2,626 de contenido de página | Sin datos por publicación. |

**Lo que más jaló no es gameplay propio:**
- «7 guiños a los GTA clásicos», con imágenes de otra cuenta: 3,786 vistas en TikTok y 1,818 en Instagram.
- «¿Por qué Rockstar tardó?», explicativo con voz de IA: 1,367 en TikTok y 1,629 en Instagram. Es el de mejor retención: 48.1 s de promedio en un video de 63 s.
- Entre los dos traen el 48% de las vistas de TikTok, el 74% de las de Instagram y el 89% del tiempo visto en Instagram.

**Lo demás:**
- Los secretos propios y los pedazos de misión rondan las 820 a 850 vistas por video en TikTok. Ojo: los pedazos tenían menos de 1 día de datos y los secretos de 4 a 5. En su primer día los pedazos ya igualan a los secretos. La razón para quitarlos es el riesgo, no el rendimiento.
- El mejor secreto propio es el huevo de la torre: 1,314 vistas en TikTok.
- El 3D queda abajo: 519 vistas en TikTok y de 16% a 22% de retención en Instagram.
- «Misión HULK» tiene el peor gancho del canal: solo 18.6% pasa de 3 segundos.

## Por qué hoy no se puede cobrar

| Programa | Qué pide | Dónde estamos |
|---|---|---|
| YouTube, nivel de 500 (Super Thanks, membresías y Shopping con Mercado Libre) | 500 suscriptores, 3 videos en 90 días y 3,000 h en 12 meses, o 3 millones de vistas de Shorts en 90 días | 14 suscriptores. Al ritmo de hoy se llega a 500 hacia septiembre de 2027. Para el 7 de marzo hacen falta 5.9 al día, unas 3.4 veces el ritmo de hoy. |
| YouTube con anuncios, desde el 1 de febrero de 2027 | 1,000 suscriptores y 8,000 h en 365 días (unas 22 h al día), o 20 millones de vistas de Shorts | La ventana vieja (4,000 h hasta el 31 de enero) pide 83 h al día durante 48 días: queda descartada. |
| TikTok Recompensas (México) | Cuenta personal, 18 años, 10,000 seguidores, 100,000 vistas en 30 días y videos de **más de 1 minuto** (61 s o más) | 7 seguidores. Solo cuentan las vistas de 8 países, México y EE. UU. incluidos. |
| Facebook | Solo por invitación | El formulario de interés es gratis: se manda esta semana. |
| Instagram | Regalos desde 500 seguidores, a 0.01 dólares por estrella | 1 seguidor. |

- Las horas de Shorts no cuentan. Un directo que queda público sí suma horas. La revisión de YouTube tarda cerca de 1 mes.
- Con público de México el anuncio paga poco: unos 0.24 dólares por cada 1,000 vistas, contra 4.77 en EE. UU. (Dynamoi, confianza baja). Por eso importa el doblaje automático de YouTube (del español al inglés, al portugués y al árabe). Un reclamo de música quita el doblaje, y el video sin voz no se dobla.
- Nada de afiliados ni patrocinios antes de 500 suscriptores, y nunca encima de tomas del juego: para Rockstar es uso comercial.

**Lo honesto: 0 pesos de plataformas antes del 7 de marzo.** Las metas son de suscriptores, horas y retención, no de dinero.

## Qué parar ya

YouTube revisa lo más visto, lo más nuevo y lo que más horas junta. Rockstar baja las combinaciones editadas de cinemáticas o diálogo de la trama.

| Qué | Qué hacer | Cuándo |
|---|---|---|
| Los 2 posts de hoy en Metricool: «¿Llegarán a tiempo por Lori?» (10:00) y «Saltó a la lancha enemiga» (18:00) | Pasarlos a borrador. Siguen en PENDING para las 4 redes, sin aviso de spoiler. El de las 10:00 cita diálogo de la trama. Serían el tercer y el cuarto Short seguidos de la misma misión (con el largo, la cuarta y la quinta pieza). | Hoy, antes de las 9:30 a. m. |
| «El trato más turbio» y «Huida en helicóptero» (13 de diciembre) | «AVISO DE SPOILER: misión Empantanado» al inicio del título y del texto. Si una red no deja editar el texto, se oculta. Si tienen más de 3 s seguidos de cinemática o diálogo de la trama, se ocultan en YouTube. | Martes 15 |
| «Empantanado» (largo sin voz) | Hoy, ver en Studio sus números y la pestaña «Derechos de autor». Después, **decidir ya**: lo privado no suma horas válidas, y YouTube pide no juntar interacción en algo que no cumple para luego ocultarlo. Recomendación: pasarlo a privado ahora. Sus números se siguen viendo en Studio. No se repite el formato sin voz. | Esta semana |
| «7 guiños», versión 1 (imágenes de otra cuenta) | Se oculta el día que salga la versión 2 con tomas propias (sábado 19). Nunca más «Imágenes vía @…». | Sábado 19 |
| «Misión HULK» | Se oculta en todas las redes donde esté. Va contra el pedido del dueño y tiene el peor gancho. Antes, Fernando confirma en qué redes está. | Martes 15 |
| Voz de IA | Marcar la casilla de IA en YouTube en «Rockstar tardó» y en «Jason y Lucia», y poner «Voz generada con IA» en el texto de Facebook. YouTube dice que declararla no quita alcance ni dinero. En los 2 posts de hoy solo hace falta si llevan voz de Kokoro. | Martes 15 |
| Voz de ElevenLabs gratis | La cuenta de ElevenLabs que ve Claude es gratis y gastó 8,601 de 10,000 letras en este periodo. Si algún video publicado lleva esa voz, su licencia no deja cobrar: se rehace la voz o se oculta antes de solicitar. | Antes de la limpieza |
| Pantano | Revisar los primeros 15 s (la anaconda). Si se ve algo gráfico, se oculta en YouTube. | Martes 15 |

**Cómo se oculta en cada red:** en YouTube, Privado; en TikTok, Solo yo; en Instagram, Archivar; en Facebook, ocultar o lo que deje la página. Nada se borra.

Se quedan igual: el huevo, el oso, los clips del 5 de diciembre (salvo «Misión HULK») y los dos 3D.

## La estrategia: 10 palancas

### 1. Contención (arriba)
La hace Fernando, porque es el único con las cuentas. Claude cambia los posts de Metricool solo si él se lo pide. Unas 1.5 h, una sola vez.

### 2. «Lo comprobamos» cada domingo
- Desde el **20 de diciembre**, cada domingo a la 1 p. m. Son 12 episodios hasta el 7 de marzo.
- De 8 a 10 minutos. De 5 a 8 pruebas con tomas propias, veredicto real y «no lo logramos» si una no sale.
- Narración humana y capítulos. Título, descripción y capítulos en inglés y portugués (`VIDEO_LARGO.traducciones`). Portada sin palabras en español y nada de texto quemado en español, para que sirva el doblaje.
- Cinemáticas de 3 s seguidos como máximo, nada gráfico en los primeros 15 s y la música del juego en 0.
- Se sube en YouTube Studio. Al día siguiente se revisa «Derechos de autor».
- **De dónde salen las pruebas:** se graban de miércoles a viernes. Se arranca con 5 por episodio:
  - 2 son los clips del día del miércoles y del viernes (`d-…`). Cada clip es una prueba: su toma 2 es contexto de la misma prueba, porque el tablero ata las dos tomas al clip del día.
  - 3 salen de la tarea `cortos`, con su título y su texto cambiados a «Grabar las pruebas extra del domingo». Se queda el mismo id y no se le pone `hasta`. Cada una lleva su propio id (`k-…`), su entrada en `LUGARES` y su lugar en `VIDEO_LARGO.partes`.
  - El jueves es el explicativo, no una prueba. Si una semana sobra tiempo, `cortos` da hasta 6 y el episodio llega a 8.
- El sábado no se graban pruebas: así el guion final y la narración del sábado ya tienen todos los veredictos.
- Fiestas: las pruebas del #2 (27 de diciembre) se graban con tomas dobles del 16 al 23. Las del #3 (3 de enero), el 28 y el 29. Si no alcanza, esos dos salen más cortos.
- **Quién:** Claude escribe las pruebas y su lugar (martes), el guion final (sábado temprano, cuando ya están todas las tomas) y las traducciones. Quien graba pone el veredicto en el nombre del archivo (por ejemplo «18 dic toma 1 Hugo sí salió»): así la tarea del guion lo lee en Drive, porque `/api/estado` no guarda veredictos. Graban quienes tomen «Grabar tomas» y «cortos». Fernando narra el sábado y sube el domingo. Arma quien tome «Armar el video largo». La portada, quien tome «Hacer la portada».
- **Regla del repo (`REDES.decision`), jueves 25 de febrero:** si los largos *promedian* 1,500 vistas o más a 28 días, retienen 35% o más y el equipo cumplió sus horas 4 semanas seguidas, se acelera (la guía pasa a cada semana y los clips bajan de 4 a 3). Con menos de 800 vistas o menos de 30% de retención, no se agrega nada: se arregla el formato.

### 3. Voz humana donde se cobra, y una prueba de voz
- YouTube no paga lo hecho con IA en plantilla que parece producido en masa. Pero el video con mejor retención fue con Kokoro: no hay datos de que la voz humana retenga más. Por eso la voz humana va por elegibilidad, y se mide.
- Fernando graba la narración del largo, el explicativo del jueves y la lista del sábado. Unas 2 h por semana.
- Kokoro, siempre declarada en las 4 redes, va en los clips de 30 a 40 s y en un explicativo del lunes que hace solo Claude con el banco de tomas. El explicativo del lunes rompe el «lunes de descanso»: lo aprueba la junta.
- **Regla de la voz: jueves 21 de enero.** Se comparan los explicativos de Kokoro (21 y 28 de diciembre, 4 y 11 de enero) con los de Fernando (17 de diciembre, 7 y 14 de enero, más las listas del sábado). Si la voz humana queda a 5 puntos o menos, o arriba, se queda en todo lo de más de 1 minuto. Si Kokoro gana por más de 10 puntos, el lunes sigue con Kokoro y el largo con voz humana. Entre 5 y 10 puntos, sigue la prueba 2 semanas más.
- Kokoro tiene licencia Apache: deja cobrar.
- Según `CONTEXTO.md`, Fernando ya tiene su voz profesional en ElevenLabs. La cuenta que ve Claude es gratis y sin voces. Falta confirmar en qué cuenta está su voz y si tiene plan comercial. Si Fernando falta, hoy no hay voz humana de respaldo: pagar un plan es decisión del dueño.

### 4. Rehacer con tomas propias lo que ganó
- **Jueves:** explicativo «¿Por qué…?» sobre el mundo del juego, con fuentes publicadas, tomas propias y la voz de Fernando. De 61 a 70 s.
- **Sábado:** lista «7 secretos de…» con tomas propias, de un solo lugar o una sola zona (por ejemplo, «7 secretos de Port Gellhorn»), porque `LUGARES` guarda un lugar por clip. De 61 a 70 s.
- Ojo: el repo pide más de 1 minuto los jueves y sábados solo hasta el 2 de enero. Para seguir después (la regla de la voz cuenta los jueves 7 y 14 de enero), la junta aprueba extender a la vez `regla61` (`index.html`), `LARGO_HASTA` de `validar.py`, la línea de duración del SKILL de `editar-clips` y las descripciones de `voz` y `tiktok75` en `api/_plan.js`.
- La primera lista es «7 guiños a los GTA clásicos», versión 2, el sábado 19 de diciembre. Nada de nombres de otras marcas en el título.
- Material ya escrito en la rama `trusting-einstein` (sin unir): temas de Pennywise, Mario, las Tortugas Ninja y Marbelle; las reservas `r-estamina` y `r-scarface`, y los cortos `k-flamencos`, `k-radios` y `k-dinero`. Se revisan otra vez sin spoilers.
- **Regla, sábado 26 de diciembre (7 días):** con 1,900 vistas o más en TikTok, la lista queda cada sábado. De 950 a 1,900, se queda y cambia el tema. Con menos de 950, lo que jalaba era lo ajeno, y la lista pasa a cada 15 días.

### 5. Serie numerada y de los Shorts al largo
- TikTok da 0.65 seguidores por cada 1,000 vistas y YouTube 1.3. El 1.3 es el promedio de México (Dynamoi), no un logro.
- Todo lleva número: «Lo comprobamos #N · prueba 3 de 5». Los clips cierran con voz: «las otras, el domingo».
- Cada domingo, en Studio, el largo nuevo va como «Video relacionado» de los Shorts de la semana. Los Shorts sacados de los propios largos probablemente no pierden alcance (Android Authority).
- Se fijan 3 videos por perfil. La bio dice «Probamos los mitos de GTA 6. Episodio nuevo cada domingo».
- El mismo nombre en las 4 redes.
- Un clip al día como máximo, a las 8 p. m. Del 9 al 14 de diciembre se publicó en 9 horas distintas del reloj. Los 3 cortos de la semana siguen a las 2 p. m. mientras la junta no los cambie (palanca 9).
- **Meta propia al 7 de enero:** 2 seguidores por cada 1,000 vistas en TikTok y 2.5 en YouTube.

### 6. Los 4 directos del repo, también como sesión de grabación
- Ya están en `api/_plan.js`: 20 y 27 de diciembre y 3 y 10 de enero, de 7 a 9 p. m.
- Hoy: Fernando activa los directos (tardan 24 h), verifica el canal y da permisos en Studio a Emiliano y a Hugo, sin contraseñas (`u-directos`).
- En mundo abierto, sin misiones, con la música y la radio en 0 y «sin spoilers» en el título.
- Quien transmite guarda los buenos momentos con el botón Crear y los sube como banco de tomas (extra: el explicativo del lunes no depende de eso).
- **Regla del repo (`REDES.decision`):** el domingo 3 de enero, si el contador de horas de «Ganar dinero» no subió con los dos primeros directos (20 y 27), se acaba la prueba. El **jueves 14 de enero**, cada directo se queda si suma 15 h o más (en vivo y repetición a 7 días); de 8 a 15 h, cada 15 días; con menos de 8, se acaban. El del 3 de enero cumple sus 7 días el 10.
- Un strike de copyright en un directo quita los directos 7 días (14 con el segundo). Uno por Normas, 14 días. Con un strike activo de Normas no se puede solicitar el Programa de Socios.

### 7. El agente de punta a punta, con candados
Ver «Automatización» abajo. Lo que quedó hecho hoy en el repo y lo que falta.

### 8. Papeles del cobro, listos antes de los números
- Esta semana: revisar que la cuenta de TikTok sea personal y de México, mandar el formulario de interés de Facebook (panel profesional, Monetización) y revisar en Studio qué doblaje tiene el canal (`u-revisar`).
- Junta del jueves 17: escoger al titular del cobro (mayor de 18 años, con RFC, e.firma y banco a su nombre; de preferencia quien ya es dueño de las cuentas, para no pasarlas) y firmar el acuerdo entre los tres (`u-cobra`, sin registro visible). También `DUENO_TIKTOK`.
- TikTok solo paga a una cuenta personal del titular, y los seguidores no se pasan de una cuenta a otra.

### 9. Recortar lo que no cobra y sí arriesga (lo aprueba la junta)
- **Sin Shorts de la historia hasta el 25 de febrero**, aunque lleven aviso. Hoy el SKILL de `editar-clips` los permite con la pastilla de spoiler.
- **El 3D queda como reserva** para las fiestas (24 a 26 y 31 de diciembre, 1 y 2 de enero), con la IA declarada. Los jueves y sábados dura de 61 a 70 s. Cada render tarda unas 3.5 h: se hace uno por día en segundo plano del 16 al 22, o la reserva queda mixta (2 piezas 3D y clips grabados antes).
- **TikTok en inglés se pospone** con `hasta` (`en-programa` y `en-numeros` hasta el 9 de enero; `u-tiktok-en` hasta el 3 de enero). Cambian también `REDES.lista`, `horarios`, `decision` y `etapas`, y `docs/estrategia-redes-paises-idiomas.md`.
- **Los cortos de solo texto cambian por el explicativo del lunes.** De los 15 no se publicó ninguno. `pcortos` («Programar los 3 cortos», cada sábado) lleva `hasta` el día antes del sábado en que ya no haya cortos que programar (por ejemplo, `hasta: '2026-12-18'` si ya no salen desde el domingo 20): si no, sigue saliendo sin nada que programar.
- **Tablero sin trabajo fantasma:** a `clip` y `publica` no se les pone `hasta`, porque mueven el estado del clip. Solo cambian su título y su texto: «Revisar el clip que armó Claude» y «Aprobar el borrador en Metricool y marcar las redes». `publica` sale de miércoles a sábado: para el explicativo del lunes y el TikTok del domingo se agrega una tarea nueva, `aprueba`, solo para lunes y domingo, con `desde`. Las tareas que ya salieron y no aplican se cierran con «No aplica».
- **Fiestas** (24 a 26 y 31 de diciembre a 2 de enero): no hay clip del día. Se cierran con «No aplica» el día que salen (el tablero solo crea las tareas hasta hoy, así que no se pueden cerrar antes):
  - Las del clip diario: `reparte`, `toma`, `voz`, `clip`, `tiktok75` y `publica`.
  - `cortos` del 25 de diciembre y del 1 de enero: las pruebas del #2 y del #3 se graban del 16 al 23 y el 28 y 29.
  - `pcortos` del 26 y del 2, si todavía no tiene `hasta`: esos días no hay cortos que programar.
  - `numeros` e `idea` de los jueves 24 y 31 pasan a la junta del miércoles 23 y 30; si no, «No aplica».
  - Así no disparan en falso la regla del 20% (son unas 24 de 37 tareas por semana). La narración, el armado, la portada y «Escoger las tomas» del 25 y 26 de diciembre y del 1 y 2 de enero sí se hacen: son del #2 y del #3.
- **Orden nuevo de recortes** (va en `REDES.reglas` y en el paso 2 del martes de `CLAUDE.md`): directos, guía y lista del sábado. El clip diario y el largo no se tocan. No se recorta algo que hace solo Claude, porque la regla del 20% mide tareas de personas.

### 10. Números cada lunes
- Una tarea de Claude de solo lectura (lunes 7:05) saca de Metricool las vistas por formato, la retención de Instagram y las altas de seguidores, y revisa las reglas de publicación en lo que salió.
- Fernando pega en el Registro 5 datos de Studio: suscriptores, horas de largo y de directo a 7 días, vistas y duración media del último largo, el % que llega desde Shorts y si hay reclamos. Unos 15 minutos.
- La tarea `numeros` del jueves se queda solo para la junta, sin duplicar la captura.

## Metas como puertas (en las fechas de `REDES.metasFechas`)

Las metas de hoy en `REDES` (500 suscriptores y 600 h el 8 de enero) piden unas 11 veces el ritmo de hoy en YouTube y unas 96 veces en TikTok. Cada jueves dirían «fallamos». Se proponen puertas: un mínimo (2 veces el ritmo de hoy) y una meta buena (3.4 veces).

| Fecha | YouTube, mínimo y meta buena | TikTok, mínimo y meta buena |
|---|---|---|
| 8 de enero | 100 y 160 | 70 y 110 |
| 7 de febrero | 200 y 330 | 150 y 240 |
| 9 de marzo | 300 y 500 | 220 y 370 |

- Abajo del mínimo, la junta cambia el tema y el gancho, no las horas humanas.
- **Horas:** 400 h o más de largo público acumulado el 7 de marzo. Si no, se rehace el formato del domingo.
- **Junta del jueves 4 de marzo** (antes de la puerta final del 9): con 500 suscriptores, se prepara el nivel de 500. De 300 a 499, sigue igual. Con menos de 300, se rehace el formato sin agregar horas.

## Semana tipo (desde el 16 de diciembre)

- **Lunes:** Claude lee los números a las 7:05. Fernando pega los 5 datos de Studio. A las 8 p. m., el explicativo de Claude con Kokoro (si lo aprueba la junta).
- **Martes:** Claude sube el plan: pruebas con su lugar, guiones, `VIDEO_LARGO` con inglés y portugués, `LUGARES` y PDF. Fernando lo aprueba. No hay post (la decisión 17 propone que a las 8 p. m. salga lo que el agente editó fuera del clip del día).
- **Miércoles:** tomas del día (la prueba 1: toma 1 y toma 2), antes de las 3:30 p. m. El agente edita el clip de 30 a 40 s con Kokoro y lo deja en borrador. Fernando lo aprueba. Sale a las 8 p. m.
- **Jueves:** tomas del día (el explicativo). Fernando graba la voz del explicativo antes de las 10 a. m., como pide el tablero. Junta de 45 minutos. A las 8 p. m., el explicativo de 61 a 70 s.
- **Viernes:** tomas del día (la prueba 2) y las 3 pruebas extra (`cortos`). El clip de 30 a 40 s sale a las 8 p. m.
- **Sábado:** temprano, Claude escribe el guion final del largo con los veredictos. Toma de la lista. Fernando narra el largo y graba la voz de la lista. Se arma el largo (unas 4 h) y la portada (1 h). La lista sale a las 8 p. m.
- **Domingo:** a la 1 p. m., Fernando sube «Lo comprobamos #N» en Studio, con capítulos, idiomas y «Video relacionado». A las 8 p. m., la versión de TikTok de más de 1 minuto, sacada del largo. Los 4 domingos de prueba, directo de 7 a 9 p. m.

**Carga estimada, no medida:** de 20 a 24 h por semana entre los tres, con los directos y los números. El plan de hoy estima de 34 a 36 h. Esta semana Fernando queda al límite: unas 4.5 h fijas y unas 5 h de trámites.

## Calendario

- **Lun 14 dic:** contención. Fernando activa los directos y da permisos en Studio, revisa que TikTok sea personal, manda el formulario de Facebook y ve los números de «Empantanado».
- **Mar 15 dic:** plan de la semana 3 en `main` (en una sesión abierta a mano: no hay tarea programada). Avisos en los 2 Shorts del 13. Crudos usados fuera.
- **Mié 16 dic:** primer clip con el estándar nuevo, en borrador (el agente corre en una sesión abierta a mano). Fernando revisa qué plan de Metricool tienen. Prueba de subida de unos 40 MB a «Editados», con el sí de Fernando. Prueba de `draft: true` en un post de prueba a futuro.
- **Jue 17 dic:** explicativo con la voz de Fernando (el agente, otra vez en una sesión abierta a mano). Junta: titular y acuerdo, `DUENO_TIKTOK`, reglas nuevas, tablero, metas y plan de Metricool.
- **Vie 18 dic:** `CLAUDE_CLAVE` en Vercel. Tarea programada del agente en modo borrador. Tareas fijas de Claude en el entorno `gta6-equipo`.
- **Sáb 19 dic:** «7 guiños» versión 2. La versión 1 se oculta.
- **Dom 20 dic:** «Lo comprobamos #1» a la 1 p. m. Directo 1. TikTok de más de 1 minuto a las 8 p. m.
- **Lun 21 dic:** primer informe del lunes. Primer explicativo de Kokoro. Revisión de derechos de autor del #1.
- **Mar 22 dic:** plan de la semana 4 (adelanta las fiestas).
- **Mié 23 dic:** junta, en lugar del jueves 24. Se reparte quién cierra cada día de fiesta sus tareas con «No aplica» (palanca 9).
- **Sáb 26 dic:** medición de «guiños» versión 2.
- **Dom 27 dic:** #2 y directo 2. **Mié 30 dic:** junta. **Dom 3 ene:** #3 y directo 3. Regla de los dos primeros directos (palanca 6).
- **Lun 4 ene:** si van 10 posts seguidos aprobados sin cambios y el dueño lo aprueba por escrito, el agente programa solo.
- **Jue 7 ene:** regla de duración del repo y regla de conversión. **Vie 8 ene:** primera puerta de metas.
- **Dom 10 ene:** #4 y último directo de la prueba.
- **Mié 13 ene:** primera guía de búsqueda, narrada (la escribe Claude el martes 5).
- **Jue 14 ene:** decisión de los directos (regla del repo).
- **Jue 21 ene:** regla de la voz.
- **Lun 1 feb:** entra la regla de las 8,000 h. **Jue 4 feb:** revisión del canal como la haría YouTube: los 10 más vistos, los 10 más nuevos y el de más tiempo visto. Lo que no sea propio y narrado se oculta.
- **Dom 7 feb:** segunda puerta. **Jue 25 feb:** reglas del largo; se decide si vuelve el 3D, si se levanta la pausa de Shorts de la historia y si se escribe a Take-Two.
- **Jue 4 mar:** junta antes de la puerta final (nivel de 500). **Dom 7 mar:** episodio #12. **Mar 9 mar:** puerta final y plan del siguiente trimestre.

## Automatización: qué se cerró hoy y qué falta

### Hecho hoy en el repo (rama `claude/zen-allen-vkzy30`, falta pasarlo a `main`)
- **`validar.py`** (`editar-clips/herramientas/`): revisa el post antes de programarlo. Aviso de spoiler al inicio (y obliga a decir si es de la historia cuando el texto dice «misión»), ninguna @cuenta ajena, IA declarada en las 4 redes con voz de IA (y no declarada con voz humana), 61 s o más los jueves y sábados del 12 de diciembre al 2 de enero, título de 100 letras o menos, de 3 a 5 hashtags, sin nombres de otras marcas, a las 8 p. m. según la fecha que de verdad manda a Metricool, un clip por día (solo el clip del día en su día, y el 3D en las fiestas) y modo borrador. Si falla, no se programa. Se manda a Metricool exactamente lo que revisó. Se probó con 67 casos.
- **Marcas de usados** (carpeta «usados» dentro de «Editados»): un archivo chico por crudo, «crudo-<id> usado.txt» o «crudo-<id> saltar.txt». Es un archivo por crudo porque el conector de Drive no puede cambiar el contenido de un archivo. El agente y `limpiar-crudos.gs` leen los nombres. En la primera corrida el agente no edita nada: marca «usado» lo que ya tiene editado y «saltar» lo demás, para no volver a publicar la misma misión. Trabaja en «usados (preparando)» y la renombra al final, así una corrida cortada no deja crudos viejos sin marca. «Saltar» nunca va a la papelera; «usado» sí.
- **Lo ya publicado sale de la analítica de Metricool** (`getScheduledPosts` solo da lo que falta por salir). Cada corrida, aunque no haya crudos, marca en `/api/estado` las redes del clip que salió ayer y tienen prueba. Cada corrida es una sesión nueva y no recuerda nada: por eso el estado de cada clip va en marcas con nombre en «usados» («clip-<id> editado», «… sale <fecha>» y «… no-programado»). Con ellas, una corrida que se cortó se reporta o se retoma, sin programar dos veces. TikTok sigue esperando a `DUENO_TIKTOK`.
- **El día de publicación se escoge antes del guion**, porque de ese día depende la duración. Solo se programa el clip del día en su día (`validar.py` lo revisa con `meta.clip`). Lo demás que edite el agente queda en «Editados» y se reporta, hasta que la junta decida (decisión 17). Los crudos de cortos y del largo no los edita: los reporta.
- **Fuera el plan B que bajaba los crudos grandes en base64.** Si el enlace no sirve, se reporta.
- **El clip sale del nombre del crudo**, con el id («d-2026-12-16 toma 1.mp4») o con el nombre que da el tablero («16 dic toma 1 Hugo»). La voz del equipo («16 dic voz», en «4 Voces e idiomas») reemplaza a Kokoro (`voz.py --audio`). Si la grabación no sigue el guion, `voz.py` para sin tocar la voz que ya había.
- **Modo borrador** hasta 10 posts seguidos aprobados sin cambios y el sí escrito del dueño.
- **Tarea `publica`:** su texto ya dice que lo que armó el agente no se sube a mano: el dueño aprueba el borrador en Metricool, y cuando ya salió (después de las 8 p. m.) se toca «Ya está hecha»; TikTok lo marca su dueño.
- **Arreglos en `render.py`:** las flechas en el encuadre «completo» (el mapa), los crudos verticales, que se aplastaban, y el zoom, que crecía desde la esquina y alejaba las flechas de su punto (hasta 150 px; ahora de 0 a 3).
- **Versiones fijas** en `instalar.sh`.
- **`clip-3d`:** se unió la rama `quirky-allen` (la escena del reel «Negocio», ya publicado) y se quitó la pregunta de ElevenLabs que frenaba una corrida sin nadie. Tiene paso «Publicar» con la IA en las 4 redes.
- `CONTEXTO.md` ya no guarda el id de la carpeta «Canal GTA 6». Ojo: el repo es público y el id sigue en el historial de git. Fernando revisa que esa carpeta no esté compartida con «cualquiera que tenga el enlace».

### Lo que falta, en orden

| # | Qué | Quién | Cuándo |
|---|---|---|---|
| 1 | Los 2 posts de hoy a borrador | Fernando, o Claude si él lo pide | Hoy, antes de las 9:30 a. m. |
| 2 | Ver qué plan de Metricool tienen. Metricool cuenta cada red como una publicación: en diciembre van unas 34. El gratis da 20 al mes, así que probablemente ya es de pago o de prueba. El plan nuevo pide unas 90 al mes: el gratis no alcanza para ningún ritmo. Starter cuesta 20 dólares al mes en pago anual o 25 en mensual, sin IVA. | Fernando | Miércoles 16 |
| 3 | Pasar esta rama a `main` | Fernando aprueba | Cuanto antes |
| 4 | Sacar a mano de «clips crudos» los 5 crudos ya usados (el conector no puede). O instalar la versión nueva de `limpiar-crudos.gs`: en la primera corrida, los que ya tienen editado quedan marcados «usado» y el script los manda a la papelera. | Fernando | Martes 15 |
| 5 | Prueba de subida de unos 40 MB a «Editados» y prueba de `draft: true` | Fernando autoriza; Claude prueba | Miércoles 16 |
| 6 | `CLAUDE_CLAVE` en Vercel y en el formulario seguro | Fernando | Viernes 18 |
| 7 | Tarea programada de `editar-clips`, en modo borrador | Fernando la pide; Claude la crea | Viernes 18 |
| 8 | Tareas de Claude en el entorno `gta6-equipo`: plan del martes, guion del sábado y números del lunes. Fernando confirma dónde viven las 3 viejas y apaga la duplicada de las 6:43. | Fernando aprueba; Claude crea | Viernes 18 |
| 9 | Script de preparación del entorno (`instalar.sh` de `editar-clips` y `preparar-nube.sh` de `clip-3d`) | Claude propone; Fernando aprueba | Semana del 21 |
| 10 | Modo largo de `editar-clips` (video horizontal del domingo). Es un experimento: el armado a mano sigue siendo la base al menos hasta el 31 de enero. | Claude | Del 21 al 31 de diciembre |
| 11 | Quién marca TikTok en el tablero cuando lo publica Metricool. Con `DUENO_TIKTOK` vacío, cada clip del agente sale «Atrasado» al día siguiente hasta que alguien use «Yo la subí». Lo demás ya lo marca el agente (paso 0.2). | Dueño decide | Junta del 17 |
| 12 | Quién copia la toma del día a «clips crudos» si el agente va a editar el clip del día: el tablero pide subirla a «1 Clips grabados». | Junta decide | Junta del 17 |
| 13 | Borrar las ramas que ya no sirven: `great-meitner` y `affectionate-wright` (las superó `main`) y las que no tienen nada fuera de `main`. De `trusting-einstein` solo se rescata contenido. | Fernando aprueba | Martes 22 |

## Decisiones para la junta del jueves 17

1. Titular del cobro y acuerdo escrito entre los tres.
2. `DUENO_TIKTOK`: que sea quien maneja Metricool.
3. Sin Shorts de la historia hasta el 25 de febrero.
4. Voz: Fernando en el largo y en lo de más de 1 minuto; Kokoro en los clips cortos y el explicativo del lunes. Regla el 21 de enero.
5. Recortes: TikTok en inglés pospuesto, cortos de solo texto por el explicativo del lunes y el 3D solo como reserva. Si se aprueba el explicativo, `validar.py` acepta `meta.clip` = `"explicativo"` solo en lunes (hoy lo para), y cambian juntos `REDES.horarios`, `docs/estrategia-redes-paises-idiomas.md`, los pasos 0.2, 0.3, 3.6, 6.3 y 8.2 del SKILL de `editar-clips`, `validar.py` y `docs/publicar-en-redes.md`.
6. Metas como puertas.
7. Plan de Metricool.
8. «Nunca imágenes ni clips de otros creadores, aunque lleven crédito» pasa a `REDES.regla`.
9. Si se escribe a Take-Two antes de cobrar: se decide con 400 suscriptores o el 25 de febrero, lo que pase primero.
10. Si lo de más de 1 minuto (jueves y sábado) sigue después del 2 de enero: se cambian juntos `regla61`, `validar.py`, el SKILL y `api/_plan.js` (palanca 4).
11. Si el agente edita el clip del día: quién copia la toma a «clips crudos», y que el veredicto de cada prueba vaya en el nombre del archivo (palanca 2).
12. Días largos con el agente: el mismo video de 61 a 70 s en las cuatro redes, sin el corte de 35 s (ya quedó así en el SKILL y en las tareas `tiktok75` y `publica`; la junta lo confirma).
13. El guion final del largo pasa al sábado a las 7:10, cuando ya están todos los veredictos (hoy el tablero dice viernes). Si se aprueba, cambian juntos la tarea `narracion` de `api/_plan.js`, los pasos de Fernando y la semana de `index.html`, `CONTEXTO.md` y la semana tipo de `docs/estrategia-redes-paises-idiomas.md`.
14. De 5 a 8 pruebas por episodio (palanca 2). Si se aprueba, cambian juntos `REDES.largo` (títulos con el número real o sin número fijo, partes con pruebas más largas para llegar a 8 minutos, portada) y `docs/estrategia-redes-paises-idiomas.md`.
15. Las tomas, antes de las 3:30 p. m. los días que edita el agente (hoy el tablero dice 4 p. m.): así la corrida de las 3:41 p. m. deja el borrador con tiempo. Si se aprueba, cambia la hora de `toma` en `api/_plan.js`, en `index.html` (`PARTES`, los pasos de grabar y el flujo del día), en `CONTEXTO.md` y en `docs/estrategia-redes-paises-idiomas.md`.
16. Tablero (palanca 9): títulos nuevos de `clip` y `publica`, la tarea nueva `aprueba`, `cortos` como pruebas extra, `hasta` en `pcortos`, lo que se cierra en las fiestas y el orden nuevo de recortes en `REDES.reglas` y en `CLAUDE.md`.
17. Lo que el agente edite fuera del clip del día (un `d-` atrasado, una reserva, una misión) sale el martes a las 8 p. m.; el lunes queda para el explicativo. Si se aprueba, cambian juntos `REDES.horarios`, `docs/estrategia-redes-paises-idiomas.md`, los pasos 0.2, 0.3, 3.6, 6.3 y 8.2 del SKILL de `editar-clips`, `validar.py` y `docs/publicar-en-redes.md`. Mientras, no se programa: queda en «Editados» y se reporta.

## Riesgos

- Rockstar y Take-Two solo permiten el uso no comercial (política del 10 de enero de 2025). Cobrar con tomas de GTA 6 depende de una tolerancia que no está por escrito.
- Hay reclamos de Content ID por la música del menú aun con el ajuste en silencio (Warner y Atlantic, según GTABoom). Un Short de más de 1 minuto con reclamo se bloquea.
- Todo pasa por Fernando: cuentas, voz, aprobaciones y Studio. Los permisos en Studio cubren parte; Metricool y la voz no.
- El agente nunca ha corrido de punta a punta. `validar.py` ve palabras, no imágenes: por eso sigue la aprobación humana.
- Hay pocos datos: una semana de seguidores, 1 explicativo y 0 datos del largo. Una regla puede decidir mal.
- Hay meses con 0 pesos: el equipo se puede desanimar.

## Lo que no está verificado

- Nadie vio los videos: las cinemáticas, la voz de los pedazos de misión y la anaconda se juzgan por los textos.
- No hay ningún número de «Empantanado» ni se sabe cuál es lo más visto en YouTube.
- El plan real de Metricool y si los borradores cuentan contra el tope.
- Qué hace `draft: true` en Metricool. El plan B es `autoPublish: false`, que avisa en la app para publicar a mano.
- El límite de subida del conector de Drive: todo lo que subió pesa menos de 7 MB. Según un recordatorio del 11 de diciembre (hora de México), «Empantanado» (unos 400 MB) se programó en Metricool con un enlace de descarga de Drive; no está comprobado.
- Qué métrica de Metricool confirma que un Short de YouTube ya salió.
- Qué da Apps Script al leer los nombres de la carpeta «usados» con la cuenta del dueño: se probó con una simulación, no en Drive.
- Si TikTok deja editar el texto de un video ya publicado.
- Si la cuenta de TikTok es personal, y si cambiarla afecta a Metricool.
- Cuántos espectadores tendrá un directo con 14 suscriptores, y si la PS5 guarda clips con Crear mientras transmite.
- Las horas por persona son estimaciones.
- Lo de solicitar antes de las 23:59 UTC del 31 de enero sale de un socio de YouTube (AIR), no de YouTube.
- AdSense con 100 dólares, los regalos de TikTok LIVE y el pago de TikTok por cada 1,000 vistas no se verificaron hoy.

## Fuentes

- Ayudas de YouTube: 13429240 (nivel de 500), 13376398 (Shopping en México), 72851 (requisitos y aviso del 1 de febrero de 2027), 12504220 (Shorts), 138161 (gameplay sin voz), 1311392 (contenido reutilizado e IA en plantilla), 14328491 (declarar la IA), 15569972 (doblaje automático), 2814000 y 2474026 (directos y strikes).
- Blog de YouTube del 18 de junio de 2026 (Shopping desde 500 suscriptores).
- Rockstar: política de videos del 10 de enero de 2025.
- TikTok: Academia de Creadores (10 de septiembre de 2026) y artículo de vistas válidas (18 de agosto de 2026). Expansión, 5 de octubre de 2026.
- Facebook: creators.facebook.com (solo por invitación). Instagram: help.instagram.com/738469380549477 (regalos).
- Metricool: metricool.com/pricing y su ayuda (cada red cuenta como una publicación).
- Dynamoi (pago por país, datos del 23 de noviembre de 2025 al 22 de noviembre de 2026). GTABoom (22 de noviembre de 2026). Android Authority (2 de octubre de 2026). AIR.
- Kokoro-82M: licencia Apache.
