---
name: investigacion-estrategia
description: Investigación de estrategia del canal de GTA 6 con el formato del equipo (docs/investigacion/formato.md) sobre cobro, redes, idiomas, horarios, formatos y qué temas convienen. Siempre busca fuentes actuales en la web, cita cada dato con su fecha y su fuente, y entrega un informe en docs/investigacion/ con recomendaciones ordenadas por lo que acerca el cobro. Úsala cuando pidan «investiga qué nos conviene…», «haz una ficha», «investigación de estrategia», «qué nos conviene en [red]», «qué pide [red] para pagar», «analiza la estrategia» o «un reporte con recomendaciones y fuentes». Para estas preguntas, en este repo va en lugar de una investigación general (deep-research). No es para ubicaciones de clips (LUGARES y docs/lugares.md), ni para los datos de un reel 3D (clip-3d), ni para editar clips, ni para el plan de los martes, ni para la lista de grabación o el informe diario de trucos y secretos, ni para errores del sitio.
---

# Investigación de estrategia: fuentes de hoy, datos con fecha y recomendaciones

Pedido del dueño de la cuenta (15 de diciembre de 2026). La base es `docs/investigacion/formato.md`: léelo completo antes de empezar, porque sus 15 reglas cortas y lo que aprendimos al usarlo valen aquí tal cual. Esta skill agrega tres cosas:

1. **Siempre se busca en fuentes de hoy**, aunque creas saber la respuesta y aunque el repo ya la tenga.
2. **Cada dato lleva su fecha y su fuente**, con una cita `[F#]` que apunta a la tabla de fuentes.
3. **El informe termina en recomendaciones** concretas, ordenadas por lo que acerca el cobro.

La meta del canal es cobrar lo antes posible, con YouTube primero (`docs/monetizacion.md`). Cada recomendación se mide contra eso.

**Esta skill usa su propia `plantilla.md`, no la de la sección 1 de `formato.md`.** Si te pegan el texto de la sección 3 del formato, usa `plantilla.md` y dilo en el chat. «Quién» va en «Pidió» y en «Hizo». «Resultado» va en «Lo que encontramos». «Qué propongo para la junta» va en «Qué decide la junta». Si ese texto pide una rama nueva o 3 líneas al final, sigue los pasos 9 y 10 de esta skill.

Archivos de la skill:

| Archivo | Para qué |
|---|---|
| `plantilla.md` | La plantilla del informe. Cópiala tal cual y llénala. |
| `herramientas/revisar.py` | Revisa el informe antes de entregarlo: secciones, fechas, citas, recomendaciones completas y datos personales. Si dice NO SE ENTREGA, no se entrega. |

## Reglas que nunca se rompen

- **La memoria y el repo no son fuentes de hoy.** El repo dice qué sabíamos y cuándo: va en «Qué ya sabemos». Una cifra del repo solo entra a la Respuesta, a Lo que encontramos o a las Recomendaciones si la volviste a encontrar hoy en su fuente. Si no la volviste a encontrar, va en «Qué ya sabemos» y en «Lo que sigue sin confirmar».
- **Nunca inventes una cifra.** Si no está, escribe «sin confirmar». Las cifras de terceros (pagos por cada 1,000 vistas, tamaños de mercado) van con nivel `terceros` en la tabla y con la marca en el texto: «de 0.35 a 1 dólar por cada mil (terceros) [F6]».
- **Un informe responde una pregunta de estrategia.** Si para responderla hacen falta varias subpreguntas (hasta 5), cada una va en su apartado de «Lo que encontramos». Si son dos preguntas distintas, son dos informes.
- **No cambies ningún otro archivo**, aunque encuentres algo mal. Va en «Contradice al repo» y en «Qué decide la junta», con archivo, línea, qué dice y qué debería decir.
- **Privacidad** (regla 12 del formato): nunca pongas contraseñas, claves, RFC, CURP, bancos, correos, teléfonos ni ids de Drive, de Metricool o del canal. Solo «listo» o «falta». Las capturas se quedan en Drive: en el informe va el número y su fecha.
- **Sin spoilers** de la historia. **Sin VPN**, ni para ver cómo se ve algo desde otro país. **No se compran** cuentas, vistas ni seguidores, ni «para probar».
- **Rockstar:** pregunta siempre qué dice su política. Si algo paga por promover un producto o vende con tomas del juego, queda fuera, aunque sea fácil.
- **Lo fiscal** (SAT, RFC, régimen, facturas, W-8BEN) lo confirma un contador. El informe solo dice qué preguntarle.
- **Las personas no se asignan.** En el tablero todas las tareas de personas se escogen. En «Quién y cuándo» va el papel del tablero (ej. «La voz del canal») o «el dueño de la cuenta» si es algo de las cuentas.
- **Lo que cueste dinero lleva «Decide: junta».** El clip diario y el video del domingo no se tocan: si la investigación dice que conviene cambiarlos, va como decisión de la junta.

## Qué cuenta como «actual»

- **La fecha de hoy** sale de `TZ=America/Mexico_City date +%F`, nunca de memoria. Esa es la fecha del informe y la de «Consultada».
- **Requisitos y reglas de una red:** la página oficial, abierta en esta investigación. Si trae fecha de actualización, va en «Fecha del dato»; si no, «sin fecha». Si la fecha es de hace más de un año y la página sigue en vigor, escribe «vigente» junto a la fecha.
- **Mercado, pagos, tendencias y búsquedas:** de los últimos 12 meses. Si lo más nuevo que encuentras es más viejo, úsalo con la palabra «viejo» en «Fecha del dato» y dilo en «Lo que sigue sin confirmar».
- **Datos propios:** con su periodo exacto (ej. «2026-12-05 a 2026-12-13») o el día de la captura. Metricool se consulta en vivo. Studio y TikTok Studio, con la captura más nueva del dueño (paso 4).
- **Cambios anunciados** (ej. lo que entra el 1 de febrero de 2027): la fecha en que entran y la del anuncio.
- **Busca con el mes y el año** en la consulta (ej. «requisitos Recompensas del Programa de Creadores TikTok diciembre 2026»). Haz también la búsqueda en inglés: las ayudas en inglés suelen actualizarse primero.
- **Si dos fuentes de distinta fecha chocan,** la más nueva pesa más solo si es del mismo nivel o de uno más alto.

## Cómo citar

- Cada dato lleva su cita justo después: «500 suscriptores, 3 subidas públicas en 90 días y 3,000 horas públicas en 12 meses o 3 millones de vistas de Shorts en 90 días [F1]». Si son varias: `[F1, F4]`.
- **Una operación tuya** (una resta, una división) lleva `[cuenta]` y las fuentes de sus números: «faltan 486 suscriptores [cuenta][F1][F5]». La operación completa va una vez en «Lo que encontramos».
- **Una estimación tuya** (horas de trabajo, por ejemplo) lleva `(estimado)`. **Una meta** que propones lleva `(meta)`. Lo que no se encontró dice «sin confirmar».
- Cuando la fecha importa, dila también en la frase: «14 suscriptores al 9 de diciembre [F5]».
- Una fuente que no abrió se anota en la tabla y se nombra en «Cómo se hizo», en «No abrió», pero no se cita para sostener nada.
- **Un fragmento de WebSearch** solo se cita a un enlace si el resultado dice que salió de ahí. Si el resumen dice «una guía dice…» sin enlace, repite la búsqueda con `allowed_domains` en un solo dominio. Si aun así no se puede ligar, no va a la tabla y el dato queda «sin confirmar».
- **La confianza**, igual que en el formato:
  - **confirmado**, solo con una página oficial abierta completa o un dato propio;
  - **probable**, con un fragmento oficial o con dos guías (o prensa) que coinciden y no chocan con nada oficial;
  - **sin confirmar**, con una sola guía, prensa, terceros o foro, o con fuentes que chocan sin que ninguna pese más (paso 5).

## Herramientas para buscar y abrir

- **Buscar:** WebSearch con `mode: "standard"`. Usa `"extended"` para lo nuevo, lo de nicho, precios, o si la estándar sale pobre o vieja. Manda varias búsquedas juntas. El resultado es un resumen: no es el texto de la página. Si falla, TinyFish `search`, si cargó.
- **Abrir una página:** WebFetch. No te da la página, sino la respuesta de un modelo chico. En el `prompt`, pide la cita textual (quote exactly) de cada cifra o condición. Sostén el dato solo con lo que venga en la cita y escríbelo con tus palabras (regla 15 del formato).
  - **Si da `getaddrinfo ENOTFOUND`, «outside the session's allowed network domains» o «no rule allows host»,** la página no tiene la culpa: la red del entorno no deja ese host. En la nube pasa con las ayudas de Google, TikTok, Meta y Rockstar (`support.google.com` no está en la red permitida del entorno del equipo).
  - No pruebes otra versión de esa página (`?hl=`) ni otras páginas del mismo host. Prueba cada host una sola vez. Si dos hosts distintos salen bloqueados, deja de probar los demás.
  - Busca la misma ayuda en un dominio que sí abra. TikTok tiene copias oficiales en `www.tiktok.com/live/creator-networks/…` y `www.tiktok.com/legal/…`; las de `www.tiktok.com/support/faq_detail?id=…` suelen traer solo el título.
  - Si no hay copia, usa TinyFish `fetch_content`, si cargó. Si tampoco, usa el fragmento de búsqueda: va como «fragmento» y la confianza no pasa de «probable».
  - Anota en «Cómo se hizo», en «No abrió», cada dominio que frenó la red. En el chat (paso 10) di qué dominios hay que permitir en la red del entorno. No va en «Lo que sigue sin confirmar».
- **Números de las redes:** el conector de Metricool, solo para leer.
  - `getBrandSettings` da las marcas: usa «Gta VI HUB 777» y su zona horaria. Trae también el correo del dueño y los ids de la marca y de cada red: de ahí solo usas el nombre de la marca, y nada más va al informe.
  - `getAnalyticsAvailableMetrics` dice qué mide cada código. `getAnalyticsDataByMetrics` trae los números: `from` y `to` van en ISO 8601 con el offset de la Ciudad de México (-06:00; por ejemplo, `2026-12-07T00:00:00-06:00`). Sus filas vienen sin orden: ordénalas por la fecha.
  - Si no carga, pídele al dueño la pantalla exacta. Nunca crees, cambies ni programes publicaciones.
- **YouTube Studio y TikTok Studio:** no hay conector. Pídele al dueño la pantalla exacta y el número (ej. «Studio > Estadísticas > Audiencia > Países principales, últimos 28 días»). Nunca pidas contraseñas. Qué hacer mientras no llega: paso 4.
- **Estado del tablero:** `GET https://gta6-equipo-phi.vercel.app/api/estado?formato=texto`, solo para leer (`docs/automatizacion-claude.md`). Si responde 401, este entorno no tiene la clave de Claude: sigue sin el tablero y dilo en «Cómo se hizo». Nunca pidas la clave en el chat.

**Con agentes:** si tienes la herramienta Agent y hay 3 subpreguntas o más, usa un agente por subpregunta (pasos 3 a 5, devuelve filas de la tabla de fuentes y respuestas con cita) y un verificador aparte que intente tumbar cada cifra (paso 8). Si el usuario pidió un workflow, o la sesión tiene ultracode, hazlo con Workflow con esa misma forma. Cada agente numera sus fuentes con su letra (A1, A2…, B1…). Al juntar, tú las renumeras F1, F2…, juntas en una sola fila la misma página aunque la traigan dos agentes, y cambias todas sus citas. Los agentes no escriben archivos ni usan herramientas que escriben en Drive, Metricool, Vercel o artifacts.

## Pasos

### 0. Fecha, pregunta, tipo y archivo
- Saca la fecha de hoy (arriba).
- Escribe la pregunta en una sola frase que termine en «?». Si el pedido no trae tema, pídelo en una línea y para. Si es vago, decide tú la pregunta más útil para cobrar y escríbela.
- Escoge el tipo: requisito de cobro, tema de video, red, horario, idioma, estrategia u otro. Si es requisito de cobro, el informe lleva la escalera hasta cobrar.
- Copia `plantilla.md` en `docs/investigacion/AAAA-MM-DD-tema-corto.md`, con la fecha de hoy y el tema en minúsculas con guiones. Llena el título y los datos de arriba. «Revisar de nuevo» es 30 días después, o antes si hay un cambio anunciado.

### 1. Lee el repo
- `CONTEXTO.md`, `docs/monetizacion.md`, `docs/estrategia-redes-paises-idiomas.md`, el bloque `REDES` de `index.html` (sobre todo `REDES.porRed` y `REDES.metasFechas`) y las fichas más nuevas de `docs/investigacion/`. Para ver cuáles son, del commit más nuevo al más viejo: `git log --name-only --format= -- docs/investigacion/ | awk '!v[$0]++' | head`.
- Busca las palabras de la pregunta con `grep -n` y escribe «Qué ya sabemos» con archivo y línea.
- Si dos partes del repo dicen cosas distintas, revisa si hablan de lo mismo antes de llamarlo contradicción.

### 2. Hipótesis y plan
- Escribe la hipótesis en el informe **antes de la primera búsqueda**: «Creo que…, porque…».
- Divide en subpreguntas (hasta 5). Para cada una, anota qué página oficial la debería contestar y qué dato propio hace falta.

### 3. Busca y abre
- Primero lo oficial, y la página específica del tema antes que la general: support.google.com/youtube, support.tiktok.com, la Academia de Creadores de TikTok, help.instagram.com, creators.facebook.com, facebook.com/business/help y la política de Rockstar en support.rockstargames.com. Después, guías publicadas y prensa. Al final, foros. Si la red frena un host, sigue lo que dice «Abrir una página» (arriba).
- Anota cada fuente en la tabla del informe **en cuanto la abres**, no al final: nivel, si abrió completa, la fecha del dato y la de hoy.
- Con WebFetch, pide la cita textual de cada cifra y sostén el dato solo con ella.
- Cada cifra que sostiene una recomendación necesita una fuente oficial abierta completa o un dato propio para ser «confirmado». Si no, usa las definiciones de confianza de «Cómo citar».
- Escribe el requisito completo, con todos sus «y» y sus «o». Una meta que solo cumple una parte no abre nada.

### 4. Datos propios
- Trae de Metricool los números que pide la pregunta, con su periodo.
- Lo de Studio y TikTok Studio, **sin parar a esperar**. Usa las capturas que el dueño mandó en esta conversación, con su fecha. Si no hay, o si la más nueva tiene más de 7 días, usa el número del último informe del repo (nivel `repo`) en «Qué ya sabemos» y en la escalera, o escribe «sin confirmar». No lo uses para sostener la Respuesta ni una recomendación.
- Pide la pantalla exacta en el paso 10. Si llega el mismo día, agrégala, vuelve a correr `revisar.py` y haz otro commit. Si llega otro día, va en un informe nuevo con esa fecha, que cita a este como fuente del repo.

### 5. Contrasta
- Antes de decir «contradicción», revisa si son dos cosas distintas (ej. entrar al programa contra cobrar del fondo de Shorts).
- Si chocan, pesa más: la página abierta sobre el fragmento, la específica sobre la general, la más nueva del mismo nivel, y Studio sobre Metricool para YouTube.
- Si contradice al repo, anótalo en «Contradice al repo» con archivo, línea, qué dice y qué debería decir.

### 6. Recomendaciones
- **Ordénalas** por lo que acerca el cobro antes. A igual efecto, primero la que cuesta menos horas.
- **Hasta 7.** Si salen más, quédate con las que mueven un paso de la escalera.
- **Cada una lleva** todos los campos de la plantilla: qué hacer, por qué (con su cita), qué acerca el cobro, costo en horas a la semana (y en dinero, si algo se paga), quién y cuándo, cómo se mide, cuándo funciona, cuándo se revisa, confianza, si la decide la junta y qué archivos cambiarían.
- **Si algo libera horas,** va en «Qué dejar de hacer».
- Ninguna recomendación rompe las reglas de arriba.

### 7. Termina el informe
- Llena todas las secciones. Borra las que la plantilla marca como «solo si» y no aplican.
- Pon el «Nivel de la respuesta» de arriba: el de la subpregunta más débil que sostiene la respuesta.
- Escribe en español de México, con frases cortas y con tus palabras. No copies párrafos de una página.

### 8. Revisa y verifica
1. Corre `python3 .claude/skills/investigacion-estrategia/herramientas/revisar.py docs/investigacion/<archivo>.md`. Arregla todo lo que diga hasta que salga LISTO. Lee también los avisos. Para revisar un informe viejo, agrega `--hoy` con la fecha del informe.
2. Verifica como si quisieras tumbarlo: vuelve a abrir la fuente de cada cifra de «Respuesta en 5 líneas», de «Recomendaciones» y de la escalera. Pide otra vez la cita textual, con otra pregunta. Revisa que diga la misma cifra, con las mismas condiciones y la misma fecha. Si no se repite, corrígela o bájala a «sin confirmar». Con agentes, que lo haga un verificador que no escribió el informe.
3. Anota en «Cómo se hizo» cuántas cifras volviste a abrir y qué cambió. Corre `revisar.py` otra vez.

### 9. Guarda y sube
1. Mira la rama con `git branch --show-current`. Si es `main`, crea `investigacion/AAAA-MM-DD-tema-corto` con `git switch -c`. Si es otra (en la nube ya viene una `claude/…`), úsala.
2. `git add docs/investigacion/<archivo>.md` y haz commit solo de ese archivo, con un mensaje corto en español.
3. `git push -u origin <rama>`. Sin pull request, salvo que lo pidan.

### 10. Contesta en el chat
En 5 líneas como máximo, sin términos técnicos:
- la respuesta y su nivel (el «Nivel de la respuesta»: confirmado, probable o sin confirmar);
- las 3 primeras recomendaciones;
- qué pantalla o número le falta mandar al dueño, y qué dominios hay que permitir en la red del entorno, si falta algo;
- el enlace del informe: `https://github.com/<dueño>/<repo>/blob/<rama>/docs/investigacion/<archivo>.md`. El dueño y el repo son las dos últimas partes de la ruta de `git remote get-url origin`, sin `.git`.
