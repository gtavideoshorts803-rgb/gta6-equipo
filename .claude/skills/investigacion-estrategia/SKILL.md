---
name: investigacion-estrategia
description: Investigación de estrategia del canal de GTA 6 con el formato del equipo (docs/investigacion/formato.md). Siempre busca fuentes actuales en la web, cita cada dato con su fecha y su fuente, y entrega un informe en docs/investigacion/ con recomendaciones ordenadas por lo que acerca el cobro. Úsala cuando pidan «investiga…», «haz una ficha», «investigación de estrategia», «qué nos conviene en [red]», «qué pide [red] para pagar», «analiza la estrategia» o «un reporte con recomendaciones y fuentes». No es para editar clips ni para el plan de los martes.
---

# Investigación de estrategia: fuentes de hoy, datos con fecha y recomendaciones

Pedido del dueño de la cuenta (15 de diciembre de 2026). La base es `docs/investigacion/formato.md`: léelo completo antes de empezar, porque sus 15 reglas cortas y lo que aprendimos al usarlo valen aquí tal cual. Esta skill agrega tres cosas:

1. **Siempre se busca en fuentes de hoy**, aunque creas saber la respuesta y aunque el repo ya la tenga.
2. **Cada dato lleva su fecha y su fuente**, con una cita `[F#]` que apunta a la tabla de fuentes.
3. **El informe termina en recomendaciones** concretas, ordenadas por lo que acerca el cobro.

La meta del canal es cobrar lo antes posible, con YouTube primero (`docs/monetizacion.md`). Cada recomendación se mide contra eso.

Archivos de la skill:

| Archivo | Para qué |
|---|---|
| `plantilla.md` | La plantilla del informe. Cópiala tal cual y llénala. |
| `herramientas/revisar.py` | Revisa el informe antes de entregarlo: secciones, fechas, citas, recomendaciones completas y datos personales. Si dice NO SE ENTREGA, no se entrega. |

## Reglas que nunca se rompen

- **La memoria y el repo no son fuentes de hoy.** El repo dice qué sabíamos y cuándo: va en «Qué ya sabemos». Una cifra del repo solo entra a la respuesta o a las recomendaciones si la volviste a encontrar hoy en su fuente. Si no la encontraste, va citada al archivo del repo (nivel `repo`), con la fecha que trae, y su confianza baja a «probable».
- **Nunca inventes una cifra.** Si no está, escribe «sin confirmar». Las cifras de terceros (pagos por cada 1,000 vistas, tamaños de mercado) van con nivel `terceros`.
- **Un informe responde una pregunta de estrategia.** Si para responderla hacen falta varias subpreguntas (hasta 5), cada una va en su apartado de «Lo que encontramos». Si son dos preguntas distintas, son dos informes.
- **No cambies ningún otro archivo**, aunque encuentres algo mal. Va en «Contradice al repo» y en «Qué decide la junta», con archivo, línea, qué dice y qué debería decir.
- **Privacidad** (regla 12 del formato): nunca pongas contraseñas, claves, RFC, CURP, bancos, correos, teléfonos ni ids de Drive, de Metricool o del canal. Solo «listo» o «falta». Las capturas se quedan en Drive: en el informe va el número y su fecha.
- **Sin spoilers** de la historia. **Sin VPN**, ni para ver cómo se ve algo desde otro país. **No se compran** cuentas, vistas ni seguidores, ni «para probar».
- **Rockstar:** pregunta siempre qué dice su política. Si algo paga por promover un producto o vende con tomas del juego, queda fuera, aunque sea fácil.
- **Lo fiscal** (SAT, RFC, régimen, facturas, W-8BEN) lo confirma un contador. El informe solo dice qué preguntarle.
- **Las personas no se asignan.** En el tablero todas las tareas de personas se escogen. En «Quién y cuándo» va el papel del tablero (ej. «La voz del canal») o «el dueño de la cuenta» si es algo de las cuentas.

## Qué cuenta como «actual»

- **La fecha de hoy** sale de `TZ=America/Mexico_City date +%F`, nunca de memoria. Esa es la fecha del informe y la de «Consultada».
- **Requisitos y reglas de una red:** la página oficial, abierta en esta investigación. Si trae fecha de actualización, va en «Fecha del dato»; si no, «sin fecha».
- **Mercado, pagos, tendencias y búsquedas:** de los últimos 12 meses. Si lo más nuevo que encuentras es más viejo, úsalo con la palabra «viejo» en «Fecha del dato» y dilo en «Lo que sigue sin confirmar».
- **Datos propios:** con su periodo exacto (ej. «2026-12-05 a 2026-12-13»). Metricool se consulta en vivo. Studio y TikTok Studio, con la captura más nueva del dueño. Si la más nueva tiene más de 7 días, pide una nueva.
- **Cambios anunciados** (ej. lo que entra el 1 de febrero de 2027): la fecha en que entran y la del anuncio.
- **Busca con el mes y el año** en la consulta (ej. «requisitos Recompensas del Programa de Creadores TikTok diciembre 2026»). Haz también la búsqueda en inglés: las ayudas en inglés suelen actualizarse primero.
- **Si dos fuentes de distinta fecha chocan,** la más nueva pesa más solo si es del mismo nivel o de uno más alto.

## Cómo citar

- Cada dato lleva su cita justo después: «500 suscriptores y 3,000 horas [F1]». Si son varias: `[F1, F4]`.
- **Una cuenta propia** lleva `[cuenta]` y las fuentes de sus números: «faltan 486 suscriptores [cuenta][F1][F5]». La operación completa va una vez en «Lo que encontramos».
- **Una estimación tuya** (horas de trabajo, por ejemplo) lleva `(estimado)`. **Una meta** que propones lleva `(meta)`. Lo que no se encontró dice «sin confirmar».
- Cuando la fecha importa, dila también en la frase: «14 suscriptores al 9 de diciembre [F5]».
- Una fuente que no abrió se anota en la tabla, pero no se cita para sostener nada.

## Herramientas para buscar y abrir

| Para | Usa | Si falla |
|---|---|---|
| Buscar | WebSearch con `mode: "standard"`. Usa `"extended"` para lo nuevo, lo de nicho, precios, o si la estándar sale pobre o vieja. Manda varias búsquedas juntas. | TinyFish `search`, si cargó. |
| Abrir una página | WebFetch. | `support.google.com` no abre con WebFetch: usa TinyFish `fetch_content`. Si TinyFish no cargó, prueba la misma ayuda con `?hl=en` o `?hl=es-419`, u otra página oficial que diga lo mismo. Si nada abre, usa el fragmento de búsqueda: va como «fragmento» y la confianza no pasa de «probable». |
| Números de las redes | El conector de Metricool, solo para leer. `getBrandSettings` da las marcas: usa la del canal de GTA 6 por su nombre. `getAnalyticsAvailableMetrics` dice qué mide cada código, y `getAnalyticsDataByMetrics` trae los números (sus filas vienen sin orden: ordénalas por la fecha). | Si no carga, pídele al dueño la pantalla exacta. Nunca crees, cambies ni programes publicaciones. |
| YouTube Studio y TikTok Studio | No hay conector. Pídele al dueño la pantalla exacta y el número (ej. «Studio > Estadísticas > Audiencia > Países principales, últimos 28 días»). | Nunca pidas contraseñas. Si no llega, el dato queda «sin confirmar». |
| Estado del tablero | `/api/estado`, solo para leer (`docs/automatizacion-claude.md`). | |

**Con agentes:** si tienes la herramienta Agent y hay 3 subpreguntas o más, usa un agente por subpregunta (pasos 3 a 5, devuelve filas de la tabla de fuentes y respuestas con cita) y un verificador aparte que intente tumbar cada cifra (paso 8). Si el usuario pidió un workflow, o la sesión tiene ultracode, hazlo con Workflow con esa misma forma. Los agentes no escriben archivos ni usan herramientas que escriben en Drive, Metricool, Vercel o artifacts.

## Pasos

### 0. Fecha, pregunta y tipo
- Saca la fecha de hoy (arriba).
- Escribe la pregunta en una sola frase que termine en «?». Si el pedido no trae tema, pídelo en una línea y para. Si es vago, decide tú la pregunta más útil para cobrar y escríbela.
- Escoge el tipo: requisito de cobro, tema de video, red, horario, idioma, estrategia u otro. Si es requisito de cobro, el informe lleva la escalera hasta cobrar.
- Pon la fecha de «Revisar de nuevo»: 30 días después, o antes si hay un cambio anunciado.

### 1. Lee el repo
- `CONTEXTO.md`, `docs/monetizacion.md`, `docs/estrategia-redes-paises-idiomas.md`, el bloque `REDES` de `index.html` (sobre todo `REDES.porRed` y `REDES.metasFechas`) y las fichas más nuevas de `docs/investigacion/` (`ls -t docs/investigacion/`).
- Busca las palabras de la pregunta con `grep -n` y escribe «Qué ya sabemos» con archivo y línea.
- Si dos partes del repo dicen cosas distintas, revisa si hablan de lo mismo antes de llamarlo contradicción.

### 2. Hipótesis y plan
- Escribe la hipótesis **antes** de buscar: «Creo que…, porque…».
- Divide en subpreguntas (hasta 5). Para cada una, anota qué página oficial la debería contestar y qué dato propio hace falta.

### 3. Busca y abre
- Primero lo oficial, y la página específica del tema antes que la general: support.google.com/youtube, support.tiktok.com, la Academia de Creadores de TikTok, help.instagram.com, creators.facebook.com, facebook.com/business/help y la política de Rockstar en support.rockstargames.com. Después, guías publicadas y prensa. Al final, foros.
- Anota cada fuente en la tabla **en cuanto la abres**, no al final: nivel, si abrió completa, la fecha del dato y la de hoy.
- Cada cifra que sostiene una recomendación necesita una fuente oficial abierta completa o un dato propio. Si solo hay terceros, la confianza es «probable», y si se contradicen, «sin confirmar».
- Escribe el requisito completo, con todos sus «y» y sus «o». Una meta que solo cumple una parte no abre nada.

### 4. Datos propios
- Trae de Metricool los números que pide la pregunta, con su periodo.
- Lo de Studio pídelo con la pantalla exacta. Si el dueño ya mandó capturas en esta conversación, úsalas con su fecha.

### 5. Contrasta
- Antes de decir «contradicción», revisa si son dos cosas distintas (ej. entrar al programa contra cobrar del fondo de Shorts).
- Si chocan, pesa más: la página abierta sobre el fragmento, la específica sobre la general, la más nueva del mismo nivel, y Studio sobre Metricool para YouTube.
- Si contradice al repo, anótalo en «Contradice al repo» con archivo, línea, qué dice y qué debería decir.

### 6. Recomendaciones
- **Ordénalas** por lo que acerca el cobro antes. A igual efecto, primero la que cuesta menos horas.
- **Hasta 7.** Si salen más, quédate con las que mueven un paso de la escalera.
- **Cada una lleva** todos los campos de la plantilla: qué hacer, por qué (con su cita), qué acerca el cobro, costo en horas a la semana, quién y cuándo, cómo se mide, cuándo funciona, cuándo se revisa, confianza, si la decide la junta y qué archivos cambiarían.
- **Si algo libera horas,** va en «Qué dejar de hacer».
- Ninguna recomendación rompe las reglas de arriba.

### 7. Escribe el informe
- Copia `plantilla.md` en `docs/investigacion/AAAA-MM-DD-tema-corto.md`, con la fecha de hoy y el tema en minúsculas con guiones.
- Llena todas las secciones. Borra las que la plantilla marca como «solo si» y no aplican.
- Escribe en español de México, con frases cortas y con tus palabras. No copies párrafos de una página.

### 8. Revisa y verifica
1. Corre `python3 .claude/skills/investigacion-estrategia/herramientas/revisar.py docs/investigacion/<archivo>.md`. Arregla todo lo que diga hasta que salga LISTO. Lee también los avisos.
2. Verifica como si quisieras tumbarlo: vuelve a abrir la fuente de cada cifra de «Respuesta en 5 líneas» y de «Recomendaciones». Revisa que diga la misma cifra, con las mismas condiciones y la misma fecha. Si no, corrígela o bájala a «sin confirmar». Con agentes, que lo haga un verificador que no escribió el informe.
3. Anota en «Cómo se hizo» cuántas cifras volviste a abrir y qué cambió. Corre `revisar.py` otra vez.

### 9. Guarda y sube
- Haz commit solo del informe, con un mensaje corto en español.
- La rama es la de la sesión. Si no hay, crea `investigacion/AAAA-MM-DD-tema-corto`. Nunca en `main` y sin pull request, salvo que lo pidan.

### 10. Contesta en el chat
En 5 líneas como máximo, sin términos técnicos:
- la respuesta y su nivel (confirmado, probable o sin confirmar);
- las 3 primeras recomendaciones;
- qué pantalla o número le falta mandar al dueño, si falta algo;
- dónde quedó el informe.
