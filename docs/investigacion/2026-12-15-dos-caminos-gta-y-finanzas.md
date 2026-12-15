# ¿Nos conviene correr a la vez GTA 6 y un canal de finanzas personales, como prueba de dos caminos, y cómo sabemos cuál gana?

- **Pidió:** el dueño de la cuenta
- **Hizo:** Claude, con la skill `investigacion-estrategia`
- **Fecha:** 2026-12-15
- **Tipo:** estrategia
- **Revisar de nuevo:** 2027-01-14 (30 días, antes del cambio de YouTube del 1 de febrero de 2027)
- **Nivel de la respuesta:** probable

## Respuesta en 5 líneas

1. Sí conviene probar los dos caminos, y conviene empezar ya. Este informe cambia la recomendación 2 del informe anterior, que decía esperar al 25 de febrero [F3]. Los dos canales empiezan casi en cero y YouTube les pide lo mismo para pagar [F18][F19], y el canal de GTA lleva solo una semana [F1].
2. El dueño tiene razón en que el furor de GTA 6 baja rápido. En 9 días, la gente viendo directos a la vez bajó cerca de 88% (prensa) [F4]. Pero GTA dura años: en 2025, 12 años después de salir, GTA V fue el segundo juego más visto en directos (terceros) [F6][F7]. El bache es de aquí a la versión de PC y al modo en línea, que la prensa pone en 2027, sin confirmar [F10][F11][F12].
3. También tiene razón en el formato. La gente busca respuestas exactas [F25][F26]. Un video horizontal es video largo aunque dure 2 minutos y suma horas para cobrar; un Short no [F15][F16][F17].
4. Finanzas es de todo el año y tiene picos fijos que llegan ahora: el aguinaldo (20 de diciembre) y la cuesta de enero (prensa) [F27][F29]. Pero hecho con plantilla y voz de IA, corre el riesgo de no cobrar nunca (fragmentos oficiales, prensa y terceros) [F36][F37][F39].
5. Para que la prueba sea justa: mismas piezas por semana, comparación video por video a la misma edad, del 4 de enero al 28 de febrero de 2027, y decisión el 8 de marzo (meta).

## Recomendaciones

Ordenadas por lo que acerca el cobro antes. A igual efecto, primero la que cuesta menos horas.

1. **Abrir ya el canal de finanzas como segundo camino, chico y con tope de horas, para que salga en la temporada de aguinaldo y cuesta de enero.**
   - **Por qué:** el interés en finanzas se repite cada año. Las búsquedas de aguinaldo suben antes del 20 de diciembre (prensa) [F27], y lo cobran unos 26.5 millones de trabajadores (prensa, datos de 2025) [F28]. La cuesta de enero pegó a 6 de cada 10 mexicanos en enero de 2026 (prensa) [F29]. Al 30 de abril de 2026 se presentaron 10,783,158 declaraciones anuales (prensa) [F30]. Esperar al 25 de febrero deja pasar diciembre y enero.
   - **Acerca el cobro:** pone una segunda oportunidad de llegar a las 8,000 horas y los 1,000 suscriptores [F19]. Los dos canales empiezan casi en cero, y ninguno entra al programa antes del 1 de febrero de 2027 [F19][F1].
   - **Costo:** de 4 a 6 horas por semana con guiones de Claude (estimado). Puede costar el plan Starter de Metricool, unos 20 dólares al mes con pago anual (terceros) [F46][F48].
   - **Quién y cuándo:** el dueño de la cuenta abre el canal y las cuentas. Luego, los papeles de `api/_plan-finanzas.js`, desde el 2026-12-21.
   - **Se mide con:** vistas por video a 7 días y suscriptores por cada 1,000 vistas, en Studio del canal de finanzas
   - **Funciona si:** el canal sale antes del 28 de diciembre con al menos 3 Shorts y 1 video largo (meta)
   - **Se revisa el:** 2026-12-28
   - **Confianza:** probable (que las reglas son las mismas, fragmentos oficiales); sin confirmar (que finanzas crezca más que GTA)
   - **Decide:** junta
   - **Cambiaría:** `index.html:955` (`VISIBLES`) y `api/_plan-finanzas.js` (`INICIO` y el ritmo de la línea 2)

2. **Medir los dos caminos igual: mismas piezas por semana, comparación video por video a la misma edad, del 4 de enero al 28 de febrero de 2027.**
   - **Por qué:** YouTube revisa cada canal por separado, y los 14 suscriptores de GTA no le sirven a finanzas [F36][F1]. Un canal nuevo típico saca unas 1,362 vistas en su primer Short y unas 180 en su primer video largo, a 30 días (terceros) [F51]. Nuestros Shorts promedian 1,075 vistas [F1][cuenta]. Por eso se comparan videos de la misma edad, no los totales del canal: GTA lleva una semana de ventaja.
   - **Acerca el cobro:** decide a qué canal van las horas desde marzo, con datos y no con corazonadas.
   - **Costo:** 1 hora por semana para anotar los números (estimado)
   - **Quién y cuándo:** el papel «Llevar los números» de cada canal, desde el 2027-01-04
   - **Se mide con:** la mediana de vistas por Short a 7 días de las semanas 5 a 8; los suscriptores por cada 1,000 vistas; y, en los videos largos, vistas y horas a 28 días. Todo en Studio, con la misma pantalla para los dos.
   - **Funciona si:** al 8 de marzo un canal saca 1.5 veces la mediana del otro, sin menos suscriptores por cada 1,000 vistas (meta). Si ninguno llega, sigue el de más horas válidas, porque desde febrero se piden 8,000 horas [F19]. En la revisión del 31 de enero, si la mediana de un canal baja de 300 vistas, se cambia el formato y no se cierra el canal (meta).
   - **Se revisa el:** 2027-03-08
   - **Confianza:** sin confirmar (diseño propio, con datos de terceros)
   - **Decide:** junta
   - **Cambiaría:** nada en el repo hasta la junta. Después, `CONTEXTO.md` (historial de decisiones)

3. **En GTA, que el video largo sean guías horizontales cortas y exactas, de 2 a 5 minutos (meta), con una sola pregunta por video. El Short del mismo tema lleva a su guía.**
   - **Por qué:** un Short es vertical o cuadrado y dura hasta 3 minutos. Un video horizontal es video largo aunque dure menos [F15][F16]. Las horas de los Shorts nunca cuentan [F17]. Las respuestas exactas tienen menos competencia: «gta 6 map» trae unas 430,000 búsquedas al mes y «gta 6 cars» unas 154,000 (guía, en inglés) [F25]. Los trucos de GTA 6 se buscaron mucho al salir el juego (prensa) [F26]. «Video relacionado» lleva de un Short a su guía [F24].
   - **Acerca el cobro:** cada guía suma horas válidas, que es lo que falta: 0 de 8,000 [F1][F19].
   - **Costo:** el mismo que el video del domingo, partido en dos guías cortas (estimado)
   - **Quién y cuándo:** el papel «Armar el video largo», desde el 2026-12-27
   - **Se mide con:** horas válidas por cada hora de trabajo y vistas desde la búsqueda de YouTube, en Studio, Contenido
   - **Funciona si:** a 28 días, cada guía suma más horas que un «Lo comprobamos» de 8 a 10 minutos (meta)
   - **Se revisa el:** 2027-01-31
   - **Confianza:** probable (que suma horas: fragmentos oficiales); sin confirmar (la duración ideal, porque las fuentes de terceros chocan [F22][F23])
   - **Decide:** junta (cambia el video del domingo)
   - **Cambiaría:** `CLAUDE.md:37` (8 a 10 minutos), `docs/monetizacion.md:86`, `VIDEO_LARGO` en `index.html` y las tareas de `api/_plan.js`

4. **Hacer finanzas sin plantilla y con una persona real: voz humana, cifras con fuente oficial en pantalla, temas generales y nada de consejos personales de inversión.**
   - **Por qué:** YouTube no paga a personajes de IA que se presentan como expertos humanos en dinero (fragmento oficial) [F36]. Esa regla entró el 16 de julio de 2026 (prensa) [F37]. El contenido hecho en serie o con plantilla no cobra desde el 15 de julio de 2025 [F36]. Del 16 al 23 de noviembre de 2026, creadores reportaron que muchos canales de IA sin cara dejaron de cobrar (terceros) [F39]. En México, el asesor en inversiones que da recomendaciones individuales, de forma habitual y profesional, necesita registro ante la CNBV [F40][F41].
   - **Acerca el cobro:** evita que el canal llegue a los números y lo rechacen en la revisión [F36].
   - **Costo:** de 1 a 2 horas por semana de voz humana (estimado)
   - **Quién y cuándo:** el papel «La voz del canal» y el papel «Revisar datos y cifras» de finanzas, desde el 2026-12-21
   - **Se mide con:** que cada video tenga su fuente en pantalla y en la descripción, en Registro del canal de finanzas
   - **Funciona si:** ningún video sale igual a otro, ni sin fuente (meta)
   - **Se revisa el:** 2027-01-31
   - **Confianza:** probable (fragmentos oficiales)
   - **Decide:** junta
   - **Cambiaría:** `CONTEXTO.md:135` (ElevenLabs para finanzas) y la tarea `voz` de `api/_plan-finanzas.js`

5. **Abrir finanzas con las mismas cuentas de pago, pero con TikTok aparte y revisando el uso de Claude cada semana.**
   - **Por qué:** una cuenta de Google maneja hasta 100 canales [F43]. Varios canales cobran con la misma cuenta de AdSense, pero solo puede haber una por titular; una segunda apaga el cobro (fragmento oficial) [F44]. En TikTok, la segunda cuenta necesita otro correo u otro teléfono (sin confirmar: la ayuda solo abrió con su título). Recompensas va por cuenta: 10,000 seguidores, 100,000 vistas en 30 días y videos de al menos 1 minuto [F45]. Metricool gratis da 1 marca y 20 publicaciones al mes [F46]. Max da 5 veces el uso de Pro, con un límite cada 5 horas y otro semanal, y Anthropic no publica cuántos guiones caben [F49][F50].
   - **Acerca el cobro:** evita que una segunda cuenta de AdSense apague el cobro de GTA [F44].
   - **Costo:** 2 horas, una sola vez (estimado). Metricool Starter, unos 20 dólares al mes si el plan de hoy no alcanza (terceros) [F48].
   - **Quién y cuándo:** el dueño de la cuenta, desde el 2026-12-16
   - **Se mide con:** la pantalla Ajustes > Uso de Claude, cada lunes, y las marcas de Metricool
   - **Funciona si:** el límite semanal de Claude no se acaba antes del domingo (meta)
   - **Se revisa el:** 2027-01-11
   - **Confianza:** probable (fragmentos oficiales y páginas de Anthropic abiertas)
   - **Decide:** junta (Metricool cuesta dinero)
   - **Cambiaría:** nada en el repo

6. **No decidir por lo que paga cada tema: decidir por crecimiento y anotar el pago aparte.**
   - **Por qué:** lo que paga finanzas no se puede confirmar. Con público de México, unas fuentes dan de 3 a 5 dólares por cada 1,000 vistas en finanzas (terceros) [F34], y otras, unos 0.26 en cualquier tema (terceros) [F3]. En Shorts, una guía dice que finanzas paga de 4 a 10 veces más que juegos, pero en centavos (terceros) [F35].
   - **Acerca el cobro:** evita escoger un canal por una cifra que no se sostiene.
   - **Costo:** 0 horas por semana (estimado)
   - **Quién y cuándo:** la junta, el 2027-03-08
   - **Se mide con:** el criterio de la recomendación 2
   - **Funciona si:** la decisión del 8 de marzo usa vistas, suscriptores y horas, y el pago solo como nota (meta)
   - **Se revisa el:** 2027-03-08
   - **Confianza:** sin confirmar (terceros que chocan)
   - **Decide:** es un dato
   - **Cambiaría:** nada en el repo

## Por qué importa para cobrar

- Palanca o decisión de `docs/monetizacion.md` que mueve: palanca 2 («Lo comprobamos» cada domingo, `docs/monetizacion.md:86`) y la idea del canal de finanzas, escondida desde el 4 de diciembre (`CONTEXTO.md:182`).
- Si la respuesta es sí (dos caminos): se reparten unas horas, pero si uno no pega, el otro ya lleva dos meses. Si es no (solo GTA): todo el esfuerzo va a un juego que, hasta 2027, solo tiene modo historia [F11][F12].

## Qué ya sabemos (en el repo)

- `docs/investigacion/2026-12-15-gta-o-finanzas.md:34`: la recomendación 2 dice no abrir finanzas y volver a decidirlo el 25 de febrero de 2027. Este informe la cambia.
- `docs/monetizacion.md:86` y `CLAUDE.md:37`: el video largo dura de 8 a 10 minutos y es «Lo comprobamos», cada domingo desde el 20 de diciembre (`docs/monetizacion.md:85`).
- `api/_plan-finanzas.js:2`: el plan de finanzas ya existe. Son tres clips a la semana y un largo cada sábado, con inicio el 7 de diciembre (`api/_plan-finanzas.js:5`), escondido con `VISIBLES` (`index.html:955`).
- `CONTEXTO.md:135`: ElevenLabs se pensó para la voz de IA y de finanzas. `CONTEXTO.md:143`: finanzas llevaría 2 minutos de clips y 4 del largo a la semana en ElevenLabs.
- `docs/investigacion/2026-12-15-gta-o-finanzas.md:36`: el equipo tiene unas 20 horas a la semana (estimado).

## Hipótesis

Antes de buscar, creía que GTA es de los juegos que duran años y que el problema era el formato, no el juego. También creía que finanzas hecho con IA tiene frenos que lo hacen más lento de lo que parece.

## Lo que encontramos

**Las cuentas de este informe** [cuenta]: vistas al día en YouTube, 10,775 / 7 = 1,539 [F2]; TikTok, 10,755 / 14 = 768 vistas por video y 7 / 10,755 × 1,000 = 0.65 seguidores por cada 1,000 vistas [F2]; YouTube, 14 / 12,901 × 1,000 = 1.09 suscriptores por cada 1,000 vistas de Shorts [F1]; Instagram, 4,678 / 12 = 390 vistas por reel [F2]; horas, 8,000 / 365 = 21.9 al día, o 1,315 minutos [F19]; con una guía que retiene 1.5 minutos (estimado), 1,315 / 1.5 = 877 vistas al día, y con un largo que retiene 3 minutos (estimado), 1,315 / 3 = 438 [F19]; Metricool, 1 clip al día × 4 redes × 31 días = 124 publicaciones al mes [F46]; nuestros Shorts, unos 30 clips y 4 largos al mes: 30 / 34 = 88% (estimado).

**Nuestros números de hoy** (Metricool, del 5 al 15 de diciembre de 2026) [F2]: YouTube, 14 videos y 10,775 vistas del 5 al 11 de diciembre, con 14 suscriptores al 14 de diciembre [F1]. TikTok, 14 videos con 10,755 vistas y 7 seguidores al 13 de diciembre [F2]. Instagram, 12 reels con 4,678 vistas y 1 seguidor [F2]. TikTok ya trae casi las mismas vistas que YouTube, pero casi nadie sigue la cuenta: 0.65 seguidores por cada 1,000 vistas [cuenta][F2].

### 1. ¿Cuánto dura el interés en GTA después de que sale, y qué contenido de GTA sigue trayendo vistas?

- **Respuesta:** el furor de los directos ya bajó, como en todo juego grande. En 9 días, el máximo de gente viendo a la vez bajó de unos 7.1 millones a unos 863 mil, cerca de 88% (prensa) [F4]. En esos mismos días, los canales que transmitían GTA 6 subieron de 26,970 a 47,614: más competencia por menos público (terceros) [F5]. A Hogwarts Legacy le quedó 2.4% de las horas de su primera semana un mes después (terceros, viejo) [F13]. Pero GTA es la excepción: en 2025, GTA V fue el segundo juego más visto en directos, con unos 1,900 millones de horas (terceros) [F6][F7], y llegó a casi 235 millones de copias al 30 de septiembre de 2026 (prensa) [F8]. Lo que lo hizo durar fue lo de en línea en PC: en 2019 sus horas en Twitch subieron 277% con los servidores de rol (prensa, viejo) [F9]. GTA 6 todavía no tiene versión de PC ni modo en línea. La prensa dice PC en el primer trimestre de 2027 y en línea en 2027, quizá en verano o después, sin confirmar por Rockstar [F10][F11][F12]. El interés de fondo sigue enorme: más de 3,500 millones de vistas en YouTube el día de salida, en videos con GTA VI en el título [F14].
- **Nivel:** probable
- **Si las fuentes chocan:** casi todo mide directos, no vistas de videos subidos ni búsquedas en México. Pesa la historia de GTA V, pero no se encontró cuánto bajaron las búsquedas de GTA 6 en diciembre (sin confirmar).
- **Contradice al repo:** no

### 2. ¿La gente de GTA quiere trucos cortos y exactos, y un video horizontal corto suma horas para cobrar?

- **Respuesta:** sí suma. Un Short es vertical o cuadrado y dura hasta 3 minutos; un horizontal es video largo dure lo que dure [F15][F16]. Las horas solo salen de videos largos públicos y directos archivados; las de los Shorts no cuentan nunca [F17]. Que una guía horizontal corta sume horas se deduce de esas dos reglas: ningún texto oficial lo dice tal cual. Desde el 1 de febrero de 2027, los Shorts solo pagan con 10 millones de vistas en 90 días [F18]. La gente busca respuestas exactas: «gta 6 map» unas 430,000 veces al mes (guía, en inglés) [F25], y en Google Trends, «trucos gta 6 ps5» subió 300% en un día al salir el juego (prensa) [F26]. No hay cifras de frases en español en México (sin confirmar). La guía corta pide más vistas para llegar a las horas: unas 877 vistas al día contra 438 de un largo que retiene más (estimado) [cuenta][F19].
- **Nivel:** probable
- **Si las fuentes chocan:** la duración ideal choca. Un estudio de AIR dice que en juegos la interacción sube con la duración (terceros) [F22], y otra página de AIR dice que ganan los de 3 a 10 minutos (terceros) [F23]. Miden cosas distintas: ninguna pesa más.
- **Contradice al repo:** sí. `CLAUDE.md:37` y `docs/monetizacion.md:86` piden de 8 a 10 minutos. Es una decisión de la junta (recomendación 3), no un error.

### 3. ¿Finanzas personales en México es tema de siempre, qué tan llena está la competencia y qué lo frena si se hace con IA?

- **Respuesta:** es de todo el año, con picos fijos: aguinaldo en diciembre [F27][F28], cuesta de enero [F29] y declaración anual en abril [F30] (prensa). Tiene muchas ramas: «Pensión» quedó en 2.º lugar de lo más buscado de Google México en 2026 (prensa) [F31], y Cetesdirecto pasó de 3 millones de clientes en noviembre de 2026 (prensa) [F32]. La competencia es grande y vieja: Moris Dieck tenía unos 946 mil suscriptores el 16 de noviembre de 2026 (terceros) [F33]. Los frenos son tres. YouTube no paga a personajes de IA como expertos en dinero [F36][F37]. No paga lo hecho en serie o con plantilla [F36], y en noviembre muchos canales de IA sin cara dejaron de cobrar (terceros) [F39]. Y quien da recomendaciones individuales de inversión necesita registro ante la CNBV [F40][F41]. Lo sintético realista se declara en Studio, y declararlo no quita el cobro [F38]. La CONDUSEF alertó en noviembre de anuncios falsos de cursos de inversión: un canal sin cara compite con esa desconfianza [F42].
- **Nivel:** probable (las reglas); sin confirmar (la temporada y la competencia, prensa y terceros)
- **Si las fuentes chocan:** lo que paga finanzas choca entre fuentes [F34][F35][F3]. Ninguna pesa más: todas son de terceros.
- **Contradice al repo:** sí. `CONTEXTO.md:135` pone ElevenLabs para finanzas. Con la regla de personajes de IA [F36], conviene voz humana o una persona real que se presente (recomendación 4).

### 4. ¿Qué piden las redes para manejar dos canales, y cómo se compara bien?

- **Respuesta:** las cuentas aguantan. Una cuenta de Google maneja hasta 100 canales [F43]. Todos cobran con una sola cuenta de AdSense por titular [F44]. Cada canal pasa su revisión por separado [F36]. TikTok pide otro correo u otro teléfono (sin confirmar), y Recompensas va por cuenta [F45]. Metricool gratis da 1 marca y 20 publicaciones al mes [F46]; más marcas piden Starter [F47][F48]. Max no dice cuántos guiones caben [F49][F50]. Para comparar: un canal nuevo típico saca unas 1,362 vistas en su primer Short y unas 180 en su primer largo, a 30 días, y solo el 30.2% de los primeros largos pasa de 1,000 vistas (terceros) [F51]. Las guías dicen que un segundo canal pide casi el mismo trabajo y divide las horas (guía) [F52].
- **Nivel:** probable
- **Si las fuentes chocan:** no chocan
- **Contradice al repo:** no

## Cómo se comprueba

- En Studio de cada canal, cada lunes: la mediana de vistas por Short a 7 días y los suscriptores por cada 1,000 vistas. El 31 de enero, si un canal baja de 300 vistas medianas, se cambia su formato (meta).
- El 8 de marzo, con 8 semanas de datos: gana el canal con 1.5 veces la mediana del otro, sin menos suscriptores por cada 1,000 vistas. Si nadie llega, gana el de más horas válidas (meta).
- En GTA, a 28 días de cada guía corta: si suma más horas que un «Lo comprobamos», se queda el formato corto (meta).

## Riesgos

- Repartir las horas puede hacer que los dos caminos avancen lento [F52]. El tope de 4 a 6 horas por semana para finanzas es para eso (estimado).
- Si Claude escribe los dos canales con la misma plantilla, los dos pueden caer en «contenido no auténtico» [F36].
- En GTA, la política de Rockstar solo cubre el uso no comercial (ver el informe anterior) [F3]. En finanzas no hay ese riesgo, pero sí el de parecer consejo de inversión (ley citada por terceros y fragmento oficial) [F40][F41].
- Hasta 2027, GTA 6 es solo modo historia, el tipo de juego que pierde vistas más rápido (prensa y terceros) [F11][F13].
- Hoy subimos unos 30 Shorts y 4 largos al mes: 88% Shorts (estimado). AIR dice que en juegos los Shorts deberían ser menos de 20% de lo que se sube (terceros, correlación) [F20]. Metricool dice que con 35 o más Shorts al mes se pierde la ventaja para el largo (terceros) [F21].

## Lo que sigue sin confirmar

- Cuánto bajaron en diciembre las búsquedas de GTA 6 en México y en YouTube. Se puede ver en Google Trends desde el teléfono del dueño de la cuenta.
- Cuánto paga finanzas contra juegos con público de México.
- Si una voz narradora de IA, sin cara y sin imitar a nadie, tiene que declararse en Studio.
- Cuántos guiones y ediciones caben en la semana de Max. Se ve en Ajustes > Uso.
- Si menos Shorts y más guías cortas traerían más suscriptores en un canal de juegos en español. Solo hay correlaciones de terceros en inglés [F20][F21].
- El texto oficial completo de las ayudas de YouTube: se leyeron solo fragmentos.
- La fecha del texto de la ley que cita mley.mx [F40]: es una copia de terceros, sin fecha.

## Qué decide la junta

- Abrir finanzas ya como segundo camino, con tope de horas (recomendaciones 1 y 4). Archivos que cambiarían: `index.html:955` (`VISIBLES`), `api/_plan-finanzas.js` y `CONTEXTO.md:135`.
- La prueba de dos caminos del 4 de enero al 28 de febrero de 2027, con decisión el 8 de marzo (recomendación 2). Archivos que cambiarían: `CONTEXTO.md` (historial).
- Que el video largo de GTA pase a guías horizontales de 2 a 5 minutos (recomendación 3). Archivos que cambiarían: `CLAUDE.md:37`, `docs/monetizacion.md:86`, `VIDEO_LARGO` en `index.html` y `api/_plan.js`.
- Pagar Metricool Starter si el plan de hoy no alcanza (recomendación 5).

## Fuentes

| # | Nivel | Fuente | Abrió | Fecha del dato | Consultada | Qué dice |
|---|---|---|---|---|---|---|
| F1 | propio | Capturas de YouTube Studio del dueño de la cuenta | — | 2026-12-14 | 2026-12-15 | 14 suscriptores; 12 Shorts con 12,901 vistas en total; un largo sin voz con 22 vistas en 4 días; 0 horas válidas. |
| F2 | propio | Metricool, YouTube, TikTok e Instagram | — | 2026-12-05 a 2026-12-15 | 2026-12-15 | YouTube: 14 videos y 10,775 vistas del 5 al 11. TikTok: 14 videos, 10,755 vistas y 7 seguidores. Instagram: 12 reels, 4,678 vistas y 1 seguidor. |
| F3 | repo | `docs/investigacion/2026-12-15-gta-o-finanzas.md:34` | — | 2026-12-15 | 2026-12-15 | Informe anterior: no abrir finanzas hasta el 25 de febrero; pagos por tema de terceros; política de Rockstar. |
| F4 | prensa | https://www.noobfeed.com/articles/gta-6-viewership-drops-88-percent | fragmento | 2026-11-28 | 2026-12-15 | El máximo de gente viendo GTA 6 a la vez bajó de unos 7.1 millones a unos 863 mil en 9 días, cerca de 88%. |
| F5 | terceros | https://cut.pro/en/blog/gta-6-streams-viewership-drops-88-percent-2026 | fragmento | 2026-11-28 | 2026-12-15 | Los canales que transmitían GTA 6 subieron de 26,970 a 47,614 en 9 días. |
| F6 | prensa | https://rockstarintel.com/gta-v-2nd-most-watched-game-2025/ | fragmento | 2026-01-30 | 2026-12-15 | GTA V, segundo juego más visto en directos en 2025. |
| F7 | terceros | https://streamhatchet.com/blog/top-games-on-live-streaming-for-2025/ | fragmento | 2026-01 | 2026-12-15 | Unos 1,900 millones de horas vistas de GTA V en 2025. |
| F8 | prensa | https://www.vgchartz.com/article/469605/gta-series-sales-near-480m-rdr-series-tops-118m-gta5-nears-235m/ | fragmento | 2026-11 | 2026-12-15 | GTA V cerca de 235 millones de copias al 30 de septiembre de 2026. |
| F9 | prensa | https://www.pcgamesn.com/grand-theft-auto-v/twitch-viewership-2019 | fragmento | 2019-12, viejo | 2026-12-15 | GTA V sumó unos 523 millones de horas en Twitch en 2019, 277% más que en 2018, por el rol en PC. |
| F10 | prensa | https://gamesbeat.com/grand-theft-auto-vis-pc-release-is-slated-for-q1-2027/ | fragmento | 2026-10-13 | 2026-12-15 | Versión de PC en el primer trimestre de 2027, según cuatro fuentes anónimas; Rockstar no respondió. |
| F11 | prensa | https://www.vice.com/en/article/gta-6-online-release-window-bloomberg/ | fragmento | 2026-10-14 | 2026-12-15 | Bloomberg: el modo en línea se espera en 2027, sin confirmar. |
| F12 | prensa | https://www.forbes.com/sites/paultassi/2026/12/10/the-gta-6-online-release-date-is-further-than-you-think-says | fragmento | 2026-12-10 | 2026-12-15 | El modo en línea podría llegar en el verano de 2027 o más tarde. |
| F13 | terceros | https://streamscharts.com/news/magic-over-how-hogwarts-legacys-popularity-changed-twitch-month-after-games-rel | fragmento | 2023-03, viejo | 2026-12-15 | Hogwarts Legacy: de 53 millones de horas en su primera semana a 1.28 millones un mes después. |
| F14 | oficial-general | https://blog.youtube/news-and-events/youtube-rockstar-games-gta-vi-launch/ | fragmento | 2026-11-24 | 2026-12-15 | Más de 3,500 millones de vistas el 19 de noviembre en videos con GTA VI en el título. |
| F15 | oficial-específica | https://support.google.com/youtube/answer/15424877 | fragmento | sin fecha, vigente | 2026-12-15 | Un Short es vertical o cuadrado y dura hasta 3 minutos. |
| F16 | oficial-general | https://blog.youtube/news-and-events/tall-updates-coming-to-shorts/ | fragmento | 2024-10 vigente | 2026-12-15 | Desde el 15 de octubre de 2024, los Shorts llegan a 3 minutos; lo horizontal es video normal. |
| F17 | oficial-específica | https://support.google.com/youtube/answer/72851 | fragmento | sin fecha, vigente | 2026-12-15 | Las horas válidas salen de videos largos públicos y directos archivados; las de los Shorts no cuentan. |
| F18 | oficial-general | https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/ | fragmento | 2026-08 | 2026-12-15 | Desde el 1 de febrero de 2027, los Shorts solo pagan con 10 millones de vistas en 90 días. |
| F19 | oficial-específica | https://support.google.com/youtube/answer/12843009 | fragmento | 2026-08-10 | 2026-12-15 | Desde el 1 de febrero de 2027, quien entra nuevo necesita 1,000 suscriptores y 8,000 horas en 365 días o 20 millones de vistas de Shorts en 90 días. |
| F20 | terceros | https://air.io/en/audience-growth/do-youtube-shorts-help-your-long-form-videos-grow-data-from-18000-channels | fragmento | 2026 | 2026-12-15 | En juegos, los canales de puro largo tienen 85% más suscriptores; los Shorts, menos de 20% de lo que se sube. Correlación. |
| F21 | terceros | https://metricool.com/youtube-study/ | fragmento | 2026 | 2026-12-15 | Con unos 5 Shorts al mes, el largo saca 46% más vistas; con 35 o más, la ventaja se pierde. |
| F22 | terceros | https://air.io/en/audience-growth/ideal-youtube-video-length-by-niche-data-from-18000-channels | fragmento | 2026 | 2026-12-15 | En juegos, la interacción sube con la duración; los de 5 a 10 minutos tienen la peor. |
| F23 | terceros | https://air.io/en/air-data-findings/best-day-and-time-to-post-on-youtube-by-niche-2026-data | fragmento | 2026 | 2026-12-15 | En juegos ganan los de 3 a 10 minutos y las guías rápidas, en vistas medianas. |
| F24 | oficial-general | https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/ | fragmento | sin fecha | 2026-12-15 | «Video relacionado» lleva de un Short a un video largo del canal. |
| F25 | guía | https://vidiq.com/blog/post/gta-6-youtube-channel/ | fragmento | 2026-11-13 | 2026-12-15 | «gta 6 map» unas 430,000 búsquedas al mes y «gta 6 cars» unas 154,000. |
| F26 | prensa | https://revistamercado.do/technology/devices/trucos-gta-6-ps5-xbox-codigos-como-desbloquear/ | fragmento | 2026-11 | 2026-12-15 | «trucos gta 6 ps5» subió 300% en un día en Google Trends, cerca del lanzamiento. |
| F27 | prensa | https://www.debate.com.mx/viral/las-8-cosas-que-los-mexicanos-mas-buscan-en-google-cada-diciembre-tradiciones- | fragmento | 2026-12-05 | 2026-12-15 | En diciembre suben las búsquedas de aguinaldo: cuánto me toca y cómo calcularlo. |
| F28 | prensa | https://elceo.com/actualidad/aguinaldo-2025-13-6-millones-de-trabajadores-se-quedaran-sin-esta-prestacion-en-m | fragmento | 2025-12 | 2026-12-15 | Con datos del Inegi, unos 26.5 millones de asalariados cobran aguinaldo. |
| F29 | prensa | https://elcongresista.mx/economia/seis-de-cada-10-mexicanos-enfrentan-la-cuesta-de-enero-en-2026-gastos-decemb | fragmento | 2026-01 | 2026-12-15 | La cuesta de enero pegó a 6 de cada 10 mexicanos. |
| F30 | prensa | https://amp.milenio.com/negocios/declaraciones-anuales-caen-13-6-2026 | fragmento | 2026-05 | 2026-12-15 | Al 30 de abril de 2026 se presentaron 10,783,158 declaraciones anuales. |
| F31 | prensa | https://www.milenio.com/virales/que-buscaron-mexicanos-google-trends-personas-virales-preguntas | fragmento | 2026-12 | 2026-12-15 | Google México 2026: «Pensión» en 2.º lugar de lo que más creció. |
| F32 | prensa | https://expansion.mx/finanzas-personales/2026/11/26/cetesdirecto-cumple-16-anos-con-3-millones-clientes | fragmento | 2026-11-26 | 2026-12-15 | Cetesdirecto con más de 3 millones de clientes. |
| F33 | terceros | https://www.nexlev.io/youtube-stats/@morisdieck | fragmento | 2026-11-16 | 2026-12-15 | Moris Dieck, unos 946 mil suscriptores. |
| F34 | terceros | https://tubetools.online/cpm-youtube-por-nicho.html | fragmento | 2026 | 2026-12-15 | Finanzas en México, de 3 a 5 dólares por cada 1,000 vistas. |
| F35 | terceros | https://fluxnote.io/guides/youtube-shorts-niche-selection-income-2026 | fragmento | 2026 | 2026-12-15 | Shorts de finanzas, de 0.08 a 0.35 dólares por cada 1,000 vistas; juegos, de 0.02 a 0.08. |
| F36 | oficial-específica | https://support.google.com/youtube/answer/1311392 | fragmento | sin fecha, vigente | 2026-12-15 | Revisión de todo el canal; no cobra el contenido no auténtico ni los personajes de IA como expertos en dinero. |
| F37 | prensa | https://techrepublic.com/article/news-youtube-ai-video-monetization-rules | fragmento | 2026-07 | 2026-12-15 | Desde el 16 de julio de 2026, tres categorías: genérico o con plantilla, manipulación emocional y personajes de IA en temas sensibles. |
| F38 | oficial-específica | https://support.google.com/youtube/answer/14328491 | fragmento | sin fecha, vigente | 2026-12-15 | Lo sintético realista se declara en Studio; declararlo no quita el cobro. |
| F39 | terceros | https://sloptvnews.com/youtube-demonetization-wave-ai-faceless-channels/ | fragmento | 2026-11-24 | 2026-12-15 | Del 16 al 23 de noviembre, creadores reportaron canales de IA sin cara sin cobro. |
| F40 | terceros | https://mley.mx/LMV/articulo/225/ | fragmento | sin fecha, vigente | 2026-12-15 | Ley del Mercado de Valores, artículo 225: asesor en inversiones es quien da recomendaciones individuales de forma habitual y profesional. |
| F41 | oficial-específica | https://cnbv.gob.mx/SECTORES-SUPERVISADOS/ASESORES_EN_INVERSIONES/Paginas/PreguntasFrecuentes.aspx | fragmento | sin fecha | 2026-12-15 | El asesor en inversiones debe registrarse ante la CNBV. |
| F42 | oficial-específica | https://www.condusef.gob.mx/documentos/prensa/Comunicado%20135.pdf | fragmento | 2026-11-03 | 2026-12-15 | Alerta por anuncios falsos de cursos de inversión en Facebook. |
| F43 | oficial-específica | https://support.google.com/youtube/answer/3046356 | fragmento | sin fecha | 2026-12-15 | Una cuenta de Google puede manejar hasta 100 canales. |
| F44 | oficial-específica | https://support.google.com/youtube/answer/9914702 | fragmento | sin fecha | 2026-12-15 | Varios canales con una sola cuenta de AdSense; una segunda por titular se rechaza. |
| F45 | oficial-específica | https://www.tiktok.com/legal/page/global/creator-rewards-program-mx/en | sí | 2025-08 vigente | 2026-12-15 | Recompensas en México: 18 años, 10,000 seguidores, 100,000 vistas en 30 días y videos de al menos 1 minuto. |
| F46 | oficial-específica | https://help.metricool.com/main-differences-between-free-and-paid-plans-bl0v9 | fragmento | sin fecha | 2026-12-15 | Plan gratis: 1 marca y 20 publicaciones al mes. |
| F47 | oficial-específica | https://help.metricool.com/plans-add-ons-and-api-access-explained-xux1u | fragmento | sin fecha | 2026-12-15 | Starter trae 5 o 10 marcas; Advanced, hasta 50. |
| F48 | terceros | https://contentstudio.io/blog/metricool-pricing | fragmento | 2026 | 2026-12-15 | Starter de 5 marcas, unos 20 dólares al mes con pago anual o 25 con pago mensual. |
| F49 | oficial-específica | https://support.claude.com/en/articles/11049741-what-is-the-max-plan | sí | 2026-10-30 | 2026-12-15 | Max: 100 dólares al mes y 5 veces el uso de Pro, con límite cada 5 horas y semanal. |
| F50 | oficial-específica | https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work | sí | 2026-12 | 2026-12-15 | El chat y Claude Code gastan del mismo límite; no se publica cuántos mensajes caben. |
| F51 | terceros | https://vidiq.com/research/youtube-first-10-videos-study/ | fragmento | 2026-07 | 2026-12-15 | Canal nuevo típico: primer Short unas 1,362 vistas y primer largo unas 180, a 30 días; solo el 30.2% de los largos pasa de 1,000. |
| F52 | guía | https://fluxnote.io/guides/run-multiple-youtube-channels-usa | fragmento | 2026 | 2026-12-15 | Un segundo canal empieza de cero, pide casi el mismo trabajo y divide las horas. |

## Cómo se hizo

- **Búsquedas:** unas 265 llamadas a herramientas, en cuatro agentes y cuatro verificadores. Las principales: «GTA V most watched game 2025», «GTA 6 viewership drop November 2026», «GTA 6 PC release 2027», «YouTube Shorts 3 minutes horizontal video watch hours», «aguinaldo búsquedas diciembre 2026», «YouTube inauthentic content AI personas July 2026», «AdSense multiple YouTube channels», «Metricool precios 2026» y «Claude Max usage limits».
- **No abrió:** support.google.com, blog.youtube, blog.google, streamhatchet.com, streamscharts.com, www.sec.gov, gamesbeat.com, tech.yahoo.com, air.io, metricool.com, help.metricool.com, vidiq.com, techcrunch.com, cnbv.gob.mx, condusef.gob.mx, expansion.mx, revistamercado.do y otros no resolvieron en la red del entorno. Se usaron fragmentos de búsqueda (el pedazo de texto que muestra el buscador, sin abrir la página). Solo abrieron completas las páginas de TikTok y de Anthropic.
- **Herramientas:** WebSearch, WebFetch, Metricool (solo lectura) y las capturas del dueño.
- **Verificación:** cada verificador volvió a buscar las cifras de su agente: 32 se sostuvieron y 21 se corrigieron. Cambió esto: las copias de GTA V llegan a casi 235 millones, no 230; el modo en línea se «espera» en 2027, sin fecha confirmada; la regla de personajes de IA tiene fecha (16 de julio de 2026) y fragmento oficial; las declaraciones de abril fueron 10,783,158, no la meta de 11.4 millones; y se quitaron las cifras de un canal de finanzas que no se repitieron.
