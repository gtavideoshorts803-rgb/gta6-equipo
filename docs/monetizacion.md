# Cómo cobrar con el canal GTA 6, con lo que ya corre

Análisis del 14 de diciembre de 2026. Lo hicieron 10 agentes de Claude:
- 4 juntaron datos: Metricool, el repo, las automatizaciones y las reglas de cada red.
- 3 propusieron estrategias distintas.
- 1 las juzgó.
- 2 trataron de desmentir el resultado. Sus correcciones ya están aplicadas aquí.

Es una **propuesta**. Lo que cambia reglas del repo (`REDES`, `api/_plan.js`, `CLAUDE.md`) lo aprueba la junta del jueves 17 de diciembre. Cuando se apruebe, cambian juntos `REDES` y `docs/estrategia-redes-paises-idiomas.md`.

## En corto

1. **En estas 12 semanas ninguna red va a pagar.** Hay 14 suscriptores en YouTube, 7 seguidores en TikTok y 0.0 de ingresos. Los umbrales están lejos.
2. **Lo que sí se gana ahora es el derecho a cobrar después.** YouTube revisa el canal entero antes de aceptarlo. Hoy hay cosas publicadas que pueden hacer que lo rechace.
3. **El video largo es la única ruta a las horas que cobran.** La serie del domingo «Lo comprobamos» es el formato que la ayuda de YouTube dice que *puede* cobrar: gameplay con comentario paso a paso. No es garantía: depende también de que Take-Two lo tolere.
4. **Se rehace con tomas propias lo que ya ganó:** la lista de guiños y el explicativo «¿Por qué…?».
5. **Se cierra la automatización con candados** para que no vuelva a pasar lo del 13 y el 14 de diciembre: lista de usados, `validar.py` y modo borrador.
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
| Los 2 posts de hoy en Metricool: «¿Llegarán a tiempo por Lori?» (10:00) y «Saltó a la lancha enemiga» (18:00) | Pasarlos a borrador. Siguen en PENDING para las 4 redes, sin aviso de spoiler. El de las 10:00 cita diálogo de la trama. Serían el quinto y el sexto pedazo seguido de la misma misión. | Hoy, antes de las 9:30 a. m. |
| «El trato más turbio» y «Huida en helicóptero» (13 de diciembre) | «AVISO DE SPOILER: misión Empantanado» al inicio del título y del texto. Si una red no deja editar el texto, se oculta. Si tienen más de 3 s seguidos de cinemática o diálogo de la trama, se ocultan en YouTube. | Martes 15 |
| «Empantanado» (largo sin voz) | Hoy, ver en Studio sus números y la pestaña «Derechos de autor». Después, **decidir ya**: lo privado no suma horas válidas, y YouTube pide no juntar interacción en algo que no cumple para luego ocultarlo. Recomendación: pasarlo a privado ahora. Sus números se siguen viendo en Studio. No se repite el formato sin voz. | Esta semana |
| «7 guiños», versión 1 (imágenes de otra cuenta) | Se oculta el día que salga la versión 2 con tomas propias (sábado 19). Nunca más «Imágenes vía @…». | Sábado 19 |
| «Misión HULK» | Se oculta en todas las redes donde esté. Va contra el pedido del dueño y tiene el peor gancho. Antes, Fernando confirma en qué redes está. | Martes 15 |
| Voz de IA | Marcar la casilla de IA en YouTube en «Rockstar tardó» y en «Jason y Lucia», y poner «Voz generada con IA» en el texto de Facebook. YouTube dice que declararla no quita alcance ni dinero. En los 2 posts de hoy solo hace falta si llevan voz de Kokoro. | Martes 15 |
| Voz de ElevenLabs gratis | La cuenta de ElevenLabs que ve Claude es gratis y gastó 8,601 de 10,000 letras en este periodo. Si algún video publicado lleva esa voz, su licencia no deja cobrar: se rehace la voz o se oculta antes de solicitar. | Antes de la limpieza |
| Pantano | Revisar los primeros 15 s (la anaconda). Si se ve algo gráfico, se oculta en YouTube. | Martes 15 |

**Cómo se oculta en cada red:** en YouTube, Privado; en TikTok, Solo yo; en Instagram, Archivar; en Facebook, ocultar o lo que deje la página. Nada se borra.

Se quedan igual: el huevo, el oso, los clips del 5 de diciembre y los dos 3D.

## La estrategia: 10 palancas

### 1. Contención (arriba)
La hace Fernando, porque es el único con las cuentas. Claude cambia los posts de Metricool solo si él se lo pide. Unas 1.5 h, una sola vez.

### 2. «Lo comprobamos» cada domingo
- Desde el **20 de diciembre**, cada domingo a la 1 p. m. Son 12 episodios hasta el 7 de marzo.
- De 8 a 10 minutos. 8 pruebas con tomas propias, veredicto real y «no lo logramos» si una no sale.
- Narración humana y capítulos. Título, descripción y capítulos en inglés y portugués (`VIDEO_LARGO.traducciones`). Portada sin palabras en español y nada de texto quemado en español, para que sirva el doblaje.
- Cinemáticas de 3 s seguidos como máximo, nada gráfico en los primeros 15 s y la música del juego en 0.
- Se sube en YouTube Studio. Al día siguiente se revisa «Derechos de autor».
- **De dónde salen las 8 pruebas:** se graban de miércoles a viernes. 5 salen de «Grabar tomas» (2 el miércoles, 1 el jueves y 2 el viernes) y 3 de la tarea `cortos`, con su título y su texto cambiados a «Grabar las pruebas extra del domingo». Se queda el mismo id y no se le pone `hasta`. Cada prueba lleva su propio id (`k-…`), su entrada en `LUGARES` y su lugar en `VIDEO_LARGO.partes`. Si no salen 8, el episodio va con 6.
- El sábado no se graban pruebas: así el guion final y la narración del sábado ya tienen todos los veredictos.
- Fiestas: las pruebas del #2 (27 de diciembre) se graban con tomas dobles del 16 al 23. Las del #3 (3 de enero), el 28 y el 29. Si no alcanza, esos dos salen más cortos.
- **Quién:** Claude escribe las pruebas y su lugar (martes), el guion final (viernes) y las traducciones. Graban quienes tomen «Grabar tomas» y «cortos». Fernando narra el sábado y sube el domingo. Arma quien tome «Armar el video largo». La portada, quien tome «Hacer la portada».
- **Reglas del repo para cada episodio a 28 días:** con 1,500 vistas o más y 35% de retención, se acelera. Con menos de 800 vistas o menos de 30%, se arregla el formato.

### 3. Voz humana donde se cobra, y una prueba de voz
- YouTube no paga lo hecho con IA en plantilla que parece producido en masa. Pero el video con mejor retención fue con Kokoro: no hay datos de que la voz humana retenga más. Por eso la voz humana va por elegibilidad, y se mide.
- Fernando graba la narración del largo, el explicativo del jueves y la lista del sábado. Unas 2 h por semana.
- Kokoro, siempre declarada en las 4 redes, va en los clips de 30 a 40 s y en un explicativo del lunes que hace solo Claude con el banco de tomas. El explicativo del lunes rompe el «lunes de descanso»: lo aprueba la junta.
- **Regla de la voz: jueves 21 de enero.** Se comparan los explicativos de Kokoro (21 y 28 de diciembre, 4 y 11 de enero) con los de Fernando (17 de diciembre, 7 y 14 de enero, más las listas del sábado). Si la voz humana queda a 5 puntos o menos, o arriba, se queda en todo lo de más de 1 minuto. Si Kokoro gana por más de 10 puntos, el lunes sigue con Kokoro y el largo con voz humana. Entre 5 y 10 puntos, sigue la prueba 2 semanas más.
- Kokoro tiene licencia Apache: deja cobrar.
- Según `CONTEXTO.md`, Fernando ya tiene su voz profesional en ElevenLabs. La cuenta que ve Claude es gratis y sin voces. Falta confirmar en qué cuenta está su voz y si tiene plan comercial. Si Fernando falta, hoy no hay voz humana de respaldo: pagar un plan es decisión del dueño.

### 4. Rehacer con tomas propias lo que ganó
- **Jueves:** explicativo «¿Por qué…?» sobre el mundo del juego, con fuentes publicadas, tomas propias y la voz de Fernando. De 61 a 75 s.
- **Sábado:** lista «7 secretos de…» con tomas propias, de un solo lugar o una sola zona (por ejemplo, «7 secretos de Port Gellhorn»), porque `LUGARES` guarda un lugar por clip. De 61 a 75 s.
- La primera lista es «7 guiños a los GTA clásicos», versión 2, el sábado 19 de diciembre. Nada de nombres de otras marcas en el título.
- Material ya escrito en la rama `trusting-einstein` (sin unir): temas de Pennywise, Mario, las Tortugas Ninja y Marbelle; las reservas `r-estamina` y `r-scarface`, y los cortos `k-flamencos`, `k-radios` y `k-dinero`. Se revisan otra vez sin spoilers.
- **Regla, sábado 26 de diciembre (7 días):** con 1,900 vistas o más en TikTok, la lista queda cada sábado. De 950 a 1,900, se queda y cambia el tema. Con menos de 950, lo que jalaba era lo ajeno, y la lista pasa a cada 15 días.

### 5. Serie numerada y de los Shorts al largo
- TikTok da 0.65 seguidores por cada 1,000 vistas y YouTube 1.3. El 1.3 es el promedio de México (Dynamoi), no un logro.
- Todo lleva número: «Lo comprobamos #N · prueba 3 de 8». Los clips cierran con voz: «las otras, el domingo».
- Cada domingo, en Studio, el largo nuevo va como «Video relacionado» de los Shorts de la semana. Los Shorts sacados de los propios largos probablemente no pierden alcance (Android Authority).
- Se fijan 3 videos por perfil. La bio dice «Probamos los mitos de GTA 6. Episodio nuevo cada domingo».
- El mismo nombre en las 4 redes.
- Un post al día como máximo, a las 8 p. m. Del 9 al 14 de diciembre se publicó en 9 horas distintas del reloj.
- **Meta propia al 7 de enero:** 2 seguidores por cada 1,000 vistas en TikTok y 2.5 en YouTube.

### 6. Los 4 directos del repo, también como sesión de grabación
- Ya están en `api/_plan.js`: 20 y 27 de diciembre y 3 y 10 de enero, de 7 a 9 p. m.
- Hoy: Fernando activa los directos (tardan 24 h), verifica el canal y da permisos en Studio a Emiliano y a Hugo, sin contraseñas (`u-directos`).
- En mundo abierto, sin misiones, con la música y la radio en 0 y «sin spoilers» en el título.
- Quien transmite guarda los buenos momentos con el botón Crear y los sube como banco de tomas (extra: el explicativo del lunes no depende de eso).
- **Regla:** el 3 de enero solo se pueden medir los directos del 20 y del 27 (el del 3 no cumple sus 7 días hasta el 10). La decisión final es el **domingo 10 de enero**: con 15 h o más en promedio por directo, se suma un segundo directo por semana. Si no, se acaba la prueba.
- Un strike de copyright en un directo quita los directos 7 días (14 con el segundo). Uno por Normas, 14 días. Con un strike activo de Normas no se puede solicitar el Programa de Socios.

### 7. El agente de punta a punta, con candados
Ver «Automatización» abajo. Lo que quedó hecho hoy en el repo y lo que falta.

### 8. Papeles del cobro, listos antes de los números
- Esta semana: revisar que la cuenta de TikTok sea personal y de México, mandar el formulario de interés de Facebook (panel profesional, Monetización) y revisar en Studio qué doblaje tiene el canal (`u-revisar`).
- Junta del jueves 17: escoger al titular del cobro (mayor de 18 años, con RFC, e.firma y banco a su nombre; de preferencia quien ya es dueño de las cuentas, para no pasarlas) y firmar el acuerdo entre los tres (`u-cobra`, sin registro visible). También `DUENO_TIKTOK`.
- TikTok solo paga a una cuenta personal del titular, y los seguidores no se pasan de una cuenta a otra.

### 9. Recortar lo que no cobra y sí arriesga (lo aprueba la junta)
- **Sin Shorts de la historia hasta el 25 de febrero**, aunque lleven aviso. Hoy el SKILL de `editar-clips` los permite con la pastilla de spoiler.
- **El 3D queda como reserva** para las fiestas (24 a 26 y 31 de diciembre y 1 de enero), con la IA declarada. Cada render tarda unas 3.5 h: se hace uno por día en segundo plano del 16 al 22, o la reserva queda mixta (2 piezas 3D y clips grabados antes).
- **TikTok en inglés se pospone** con `hasta` (`en-programa` y `en-numeros` hasta el 9 de enero; `u-tiktok-en` hasta el 3 de enero). Cambian también `REDES.lista`, `horarios`, `decision` y `etapas`, y `docs/estrategia-redes-paises-idiomas.md`.
- **Los cortos de solo texto cambian por el explicativo del lunes.** De los 15 no se publicó ninguno.
- **Tablero sin trabajo fantasma:** a `clip` y `publica` no se les pone `hasta`, porque mueven el estado del clip. Solo cambian su título y su texto: «Revisar el clip que armó Claude» y «Aprobar el borrador en Metricool y marcar las redes». Las tareas que ya salieron y no aplican se cierran con «No aplica».
- **Fiestas:** las tareas del 24 al 26 y del 31 de diciembre al 2 de enero se cierran con «No aplica» en la junta del 23, para que no disparen en falso la regla del 20%.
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
- **4 de marzo:** con 500 suscriptores, se prepara el nivel de 500. De 300 a 499, sigue igual. Con menos de 300, se rehace el formato sin agregar horas.

## Semana tipo (desde el 16 de diciembre)

- **Lunes:** Claude lee los números a las 7:05. Fernando pega los 5 datos de Studio. A las 8 p. m., el explicativo de Claude con Kokoro (si lo aprueba la junta).
- **Martes:** Claude sube el plan: pruebas con su lugar, guiones, `VIDEO_LARGO` con inglés y portugués, `LUGARES` y PDF. Fernando lo aprueba. No hay post.
- **Miércoles:** tomas del día (2 pruebas), antes de las 3:30 p. m. El agente edita el clip de 30 a 40 s con Kokoro y lo deja en borrador. Fernando lo aprueba. Sale a las 8 p. m.
- **Jueves:** tomas del día (el explicativo y 1 prueba). Fernando graba la voz del explicativo antes de la 1 p. m. Junta de 45 minutos. A las 8 p. m., el explicativo de 61 a 75 s.
- **Viernes:** tomas del día (2 pruebas) y las 3 pruebas extra. Claude escribe el guion final del largo con los veredictos. El clip de 30 a 40 s sale a las 8 p. m.
- **Sábado:** toma de la lista. Fernando narra el largo y graba la voz de la lista. Se arma el largo (unas 4 h) y la portada (1 h). La lista sale a las 8 p. m.
- **Domingo:** a la 1 p. m., Fernando sube «Lo comprobamos #N» en Studio, con capítulos, idiomas y «Video relacionado». A las 8 p. m., la versión de TikTok de más de 1 minuto, sacada del largo. Los 4 domingos de prueba, directo de 7 a 9 p. m.

**Carga estimada, no medida:** de 20 a 24 h por semana entre los tres, con los directos y los números. El plan de hoy estima de 34 a 36 h. Esta semana Fernando queda al límite: unas 4.5 h fijas y unas 5 h de trámites.

## Calendario

- **Lun 14 dic:** contención. Fernando activa los directos y da permisos en Studio, revisa el plan de Metricool, revisa que TikTok sea personal, manda el formulario de Facebook y ve los números de «Empantanado».
- **Mar 15 dic:** plan de la semana 3 en `main` (en una sesión abierta a mano: no hay tarea programada). Avisos en los 2 Shorts del 13. Crudos usados fuera.
- **Mié 16 dic:** primer clip con el estándar nuevo, en borrador. Prueba de subida de unos 40 MB a «Editados», con el sí de Fernando. Prueba de `draft: true` en un post de prueba a futuro.
- **Jue 17 dic:** explicativo con la voz de Fernando. Junta: titular y acuerdo, `DUENO_TIKTOK`, reglas nuevas, tablero, metas y plan de Metricool.
- **Vie 18 dic:** `CLAUDE_CLAVE` en Vercel. Tarea programada del agente en modo borrador. Tareas fijas de Claude en el entorno `gta6-equipo`.
- **Sáb 19 dic:** «7 guiños» versión 2. La versión 1 se oculta.
- **Dom 20 dic:** «Lo comprobamos #1» a la 1 p. m. Directo 1. TikTok de más de 1 minuto a las 8 p. m.
- **Lun 21 dic:** primer informe del lunes. Primer explicativo de Kokoro. Revisión de derechos de autor del #1.
- **Mar 22 dic:** plan de la semana 4 (adelanta las fiestas).
- **Mié 23 dic:** junta, en lugar del jueves 24. Se cierran con «No aplica» las tareas de las fiestas.
- **Sáb 26 dic:** medición de «guiños» versión 2.
- **Dom 27 dic:** #2 y directo 2. **Mié 30 dic:** junta. **Dom 3 ene:** #3 y directo 3.
- **Lun 4 ene:** si van 10 posts seguidos aprobados sin cambios, el agente programa solo.
- **Jue 7 ene:** regla de duración del repo y regla de conversión. **Vie 8 ene:** primera puerta de metas.
- **Dom 10 ene:** #4 y último directo de la prueba. Decisión de los directos.
- **Mié 13 ene:** primera guía de búsqueda, narrada (la escribe Claude el martes 5).
- **Jue 21 ene:** regla de la voz.
- **Lun 1 feb:** entra la regla de las 8,000 h. **Jue 4 feb:** revisión del canal como la haría YouTube: los 10 más vistos, los 10 más nuevos y el de más tiempo visto. Lo que no sea propio y narrado se oculta.
- **Dom 7 feb:** segunda puerta. **Jue 25 feb:** reglas del largo; se decide si vuelve el 3D, si se levanta la pausa de Shorts de la historia y si se escribe a Take-Two.
- **Dom 7 mar:** episodio #12. **Mar 9 mar:** puerta final y plan del siguiente trimestre.

## Automatización: qué se cerró hoy y qué falta

### Hecho hoy en el repo (rama `claude/zen-allen-vkzy30`, falta pasarlo a `main`)
- **`validar.py`** (`editar-clips/herramientas/`): revisa el post antes de programarlo. Aviso de spoiler al inicio, nada de material de otras cuentas, IA declarada en las 4 redes, 61 s o más los jueves y sábados del 12 de diciembre al 2 de enero, título de 100 letras o menos, de 3 a 5 hashtags, sin nombres de otras marcas, a las 8 p. m., un post por día y modo borrador. Si falla, no se programa.
- **Lista de usados** (`usados.txt` en «Editados»): el agente y `limpiar-crudos.gs` la leen. En la primera corrida el agente no edita nada: anota como «saltar» los crudos que ya están en la carpeta, para no volver a publicar la misma misión. Los «saltar» no van a la papelera; los «usado» sí.
- **El día de publicación se escoge antes del guion**, porque de ese día depende la duración.
- **Fuera el plan B que bajaba los crudos grandes en base64.** Si el enlace no sirve, se reporta.
- **El id del clip sale del nombre del crudo** (por ejemplo «d-2026-12-16 toma 1.mp4»), y una grabación de voz con el mismo id reemplaza a Kokoro (`voz.py --audio`).
- **Modo borrador** hasta 10 posts seguidos aprobados sin cambios.
- **Arreglos en `render.py`:** las flechas en el encuadre «completo» (el mapa) y los crudos verticales, que se aplastaban.
- **Versiones fijas** en `instalar.sh`.
- **`clip-3d`:** se unió la rama `quirky-allen` (la escena del reel «Negocio», ya publicado) y se quitó la pregunta de ElevenLabs que frenaba una corrida sin nadie. Tiene paso «Publicar» con la IA en las 4 redes.
- `CONTEXTO.md` ya no guarda el id de la carpeta «Canal GTA 6». Ojo: el repo es público y el id sigue en el historial de git. Fernando revisa que esa carpeta no esté compartida con «cualquiera que tenga el enlace».

### Lo que falta, en orden

| # | Qué | Quién | Cuándo |
|---|---|---|---|
| 1 | Los 2 posts de hoy a borrador | Fernando, o Claude si él lo pide | Hoy, antes de las 9:30 a. m. |
| 2 | Ver qué plan de Metricool tienen. Metricool cuenta cada red como una publicación: en diciembre van unas 34. El gratis da 20 al mes, así que probablemente ya es de pago o de prueba. El plan nuevo pide unas 90 al mes: el gratis no alcanza para ningún ritmo. Starter cuesta 20 dólares al mes en pago anual o 25 en mensual, sin IVA. | Fernando | Miércoles 16 |
| 3 | Pasar esta rama a `main` | Fernando aprueba | Cuanto antes |
| 4 | Sacar a mano de «clips crudos» los 5 crudos ya usados (el conector no puede). O, después de la primera corrida, cambiar sus líneas de `usados.txt` de «saltar» a «usado» e instalar la versión nueva de `limpiar-crudos.gs`, que los manda a la papelera. | Fernando | Martes 15 |
| 5 | Prueba de subida de unos 40 MB a «Editados» y prueba de `draft: true` | Fernando autoriza; Claude prueba | Miércoles 16 |
| 6 | `CLAUDE_CLAVE` en Vercel y en el formulario seguro | Fernando | Viernes 18 |
| 7 | Tarea programada de `editar-clips`, en modo borrador | Fernando la pide; Claude la crea | Viernes 18 |
| 8 | Tareas de Claude en el entorno `gta6-equipo`: plan del martes, guion del viernes y números del lunes. Fernando confirma dónde viven las 3 viejas y apaga la duplicada de las 6:43. | Fernando aprueba; Claude crea | Viernes 18 |
| 9 | Script de preparación del entorno (`instalar.sh` de las dos skills) | Claude propone; Fernando aprueba | Semana del 21 |
| 10 | Modo largo de `editar-clips` (video horizontal del domingo). Es un experimento: el armado a mano sigue siendo la base al menos hasta el 31 de enero. | Claude | Del 21 al 31 de diciembre |
| 11 | Que el agente marque en `/api/estado` lo que Metricool ya publicó. Falta que el dueño diga si Claude puede marcar TikTok cuando lo publicó Metricool. | Dueño decide | Junta del 17 |
| 12 | Borrar las ramas que ya no sirven: `great-meitner` y `affectionate-wright` (las superó `main`) y las que no tienen nada fuera de `main`. De `trusting-einstein` solo se rescata contenido. | Fernando aprueba | Martes 22 |

## Decisiones para la junta del jueves 17

1. Titular del cobro y acuerdo escrito entre los tres.
2. `DUENO_TIKTOK`: que sea quien maneja Metricool.
3. Sin Shorts de la historia hasta el 25 de febrero.
4. Voz: Fernando en el largo y en lo de más de 1 minuto; Kokoro en los clips cortos y el explicativo del lunes. Regla el 21 de enero.
5. Recortes: TikTok en inglés pospuesto, cortos de solo texto por el explicativo del lunes y el 3D solo como reserva.
6. Metas como puertas.
7. Plan de Metricool.
8. «Nunca imágenes ni clips de otros creadores, aunque lleven crédito» pasa a `REDES.regla`.
9. Si se escribe a Take-Two antes de cobrar: se decide con 400 suscriptores o el 25 de febrero, lo que pase primero.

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
- El límite de subida del conector de Drive: todo lo que subió pesa menos de 7 MB. «Empantanado» (unos 400 MB) sí se programó en Metricool con un enlace de descarga de Drive.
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
