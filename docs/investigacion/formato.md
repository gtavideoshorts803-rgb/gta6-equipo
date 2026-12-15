# Formato de investigación del equipo (ficha de una pregunta)

Versión del 14 de diciembre de 2026, ajustada con lo que salió en la segunda investigación del plan para cobrar. Una ficha responde una sola pregunta y termina en una propuesta para la junta.

## Lo que aprendimos al usarlo (por qué cambió)

- **Busca en la página específica, no en la general.** La ayuda 72851 de YouTube no trae las cifras de febrero de 2027; la 12843009 sí (8,000 horas o 20 millones de Shorts para entrar). Una ficha casi dijo "sin confirmar" por mirar la página equivocada.
- **Antes de decir "contradicción", revisa si son dos cosas distintas.** "10 millones" y "20 millones" no chocan: uno es para cobrar del fondo de Shorts y el otro para entrar al programa.
- **Un fragmento de búsqueda no es la página.** Varios datos (TikTok LIVE, regalos en México) solo salieron en fragmentos. Van con confianza media.
- **Todo requisito tiene dos condiciones o más.** "500 suscriptores" sin "y 3,000 horas" lleva a metas que no abren nada. Escribe siempre la escalera completa.
- **Revisa también qué dice Rockstar.** Un programa fácil (Shopping, TikTok Shop) puede chocar con su política.
- **`support.google.com` no está en la red permitida del entorno del equipo en la nube.** Por eso WebFetch no lo abre. Con TinyFish `fetch_content` sí abre.

## 1. Plantilla para copiar

Guárdala como `docs/investigacion/AAAA-MM-DD-tema-corto.md`. Ejemplo: `2026-12-15-tiktok-live-mexico.md`.

```markdown
# [La pregunta, en una sola frase que termine en «?»]

- **Quién:** Emiliano / Fernando / Hugo (y Claude, si ayudó)
- **Fecha:** AAAA-MM-DD
- **Tipo:** requisito de cobro / tema de video / red / horario / otro

## Por qué importa para cobrar
- Palanca o decisión de `docs/monetizacion.md` que mueve: [ej. «Decisión 12: el mismo video de 61 a 70 s en las cuatro redes»]
- Si la respuesta es sí, cambia: [qué]. Si es no, cambia: [qué].

## Qué ya sabemos (en el repo)
- [Lo que dice el repo, con archivo, sección y línea. Ej.: `index.html`, `REDES.porRed`, línea 866]
- [Si dos partes del repo dicen cosas distintas, ponlas aquí. Antes de llamarlo contradicción, revisa si hablan de lo mismo.]

## Hipótesis
Creo que [respuesta], porque [razón].

## Fuentes (de más a menos confiable)
| # | Nivel | Fuente (enlace) | ¿Abrió completa? | Fecha de la página o del dato | Qué dice (con tus palabras) |
|---|---|---|---|---|---|
| 1 | Oficial, página específica del tema | support.google.com/youtube/answer/... | sí / solo fragmento / no abrió | AAAA-MM-DD o «sin fecha, consultada AAAA-MM-DD» | |
| 2 | Oficial, página general | | | | |
| 3 | Datos propios | YouTube Studio / TikTok Studio / Metricool (pantalla y periodo) | — | | |
| 4 | Guía publicada | | | | |
| 5 | Foro o video | | | | |
Si una página no abrió, ponlo: «No abrió: [enlace]» y qué usaste en su lugar.

## Cómo se comprueba
- [Qué vas a mirar o probar, y dónde. Ej.: «Studio > Ganar dinero: horas públicas y vistas de Shorts en 90 días»]
- [Qué resultado diría que sí y cuál diría que no.]

## Resultado
- **Respuesta:** [una o dos frases]
- **Nivel:** confirmado (página oficial abierta completa o dato propio) / probable (fragmento oficial, o dos guías que coinciden) / sin confirmar
- **Si las fuentes chocan:** cuál pesa más y por qué (página abierta sobre fragmento; página específica sobre general; la más nueva; Studio sobre Metricool para YouTube)
- **Contradice al repo:** no / sí: [archivo, línea, qué dice y qué debería decir]

## Solo si es un requisito de cobro: escalera hasta cobrar
Escribe **todas** las condiciones. Si hay un «y además» o un «o», va en filas separadas.
| Paso | Qué pide la red | Dónde estamos (fecha y fuente) | Cuánto falta | Ritmo que hace falta (al día o a la semana) |
|---|---|---|---|---|
| Números (todas las condiciones) | ej. 500 suscriptores **y** 3,000 h **o** 3 millones de Shorts en 90 días | | | |
| Cuenta | ej. personal o de empresa, país, edad, verificación en 2 pasos | | | |
| Papeles | ej. titular mayor de 18, cuenta de pago, datos fiscales (W-8BEN) | (nunca pongas los datos, solo «listo» o «falta») | | |
| Reglas del contenido | ej. original, 1 minuto o más, sin reclamos | | | |
| Revisión | cuánto tarda, qué revisan y qué pasa si rechazan | | | |
| Pago mínimo | ej. 1,200 pesos en AdSense, 50 dólares en TikTok | | | |
| Choque con Rockstar | ¿se gana dinero con las tomas o se promueve un producto? | | | |
| Qué lo puede bloquear | ej. strikes, reclamos de Content ID, contenido de plantilla | | | |

## Qué propongo para la junta
- [Una decisión concreta. Ej.: «Un corte de 60 s o menos solo para YouTube Shorts».]
- ¿Lo decide la junta o es solo un dato que se corrige? [junta / dato]
- Archivos que cambiarían si se aprueba: [ej. `index.html` (REDES) y `docs/estrategia-redes-paises-idiomas.md`, que siempre cambian juntos]
```

## 2. Reglas cortas

1. **Una sola pregunta por ficha.** Si te salen dos, haz dos fichas.
2. **Cada fuente lleva fecha:** la de la página o, si no trae, «consultada el AAAA-MM-DD». Los datos propios llevan su periodo (por ejemplo, «Metricool, del 5 al 13 de diciembre»).
3. **Oficial primero, y la página específica antes que la general.** Orden: ayuda de YouTube, TikTok, Instagram o Facebook, y la política de Rockstar; luego Studio y Metricool; luego guías publicadas; los foros al final.
4. **Di si la página abrió completa.** Un fragmento de búsqueda vale menos: nivel «probable», nunca «confirmado».
5. **Nunca inventes una cifra.** Si no la encontraste, escribe «sin confirmar». Las cifras de terceros (cuánto paga cada 1,000 vistas) se marcan «terceros».
6. **Escribe el requisito completo**, con todos sus «y» y sus «o». Una meta que solo cumple una parte no abre nada.
7. **Revisa si dos datos hablan de lo mismo** antes de llamarlos contradicción.
8. **Pregunta siempre qué dice Rockstar.** Si el programa paga por promover un producto o vende algo con tomas del juego, queda fuera.
9. **Si contradice al repo, dilo claro:** archivo, línea, qué dice y qué debería decir. No lo corrijas tú: lo decide la junta.
10. **Sin spoilers** de la historia, ni en la pregunta ni en los ejemplos.
11. **Nada de VPN**, ni para ver cómo se ve algo desde otro país. Tampoco se compran cuentas, vistas ni seguidores, ni «para probar».
12. **Nunca datos personales en el repo:** ni contraseñas, claves, RFC, CURP, banco, teléfonos, correos, ni ids de Drive o Metricool. Escribe solo «listo» o «falta».
13. **Las capturas de Studio o Metricool** se quedan en Drive. En la ficha va el número y su fecha.
14. **Lo fiscal (SAT, RFC, RESICO, facturas) lo confirma un contador.** La ficha solo dice qué preguntarle.
15. **Corto y con tus palabras.** No copies párrafos enteros de una página.

## 3. Texto para pegarle a Claude en una sesión nueva

En este repo ya no hace falta pegarlo: di «investiga [pregunta]» y Claude usa la skill `investigacion-estrategia` (`.claude/skills/investigacion-estrategia/`). Esa skill parte de este formato, con su propia plantilla y un revisor que frena el informe si falta una cita o una fecha. El texto de abajo sirve fuera del repo.

```text
Soy [Emiliano / Fernando / Hugo], del canal de GTA 6. Quiero investigar UNA pregunta con el formato del equipo:

PREGUNTA: [escríbela aquí]

Antes de buscar, lee CONTEXTO.md, docs/monetizacion.md, docs/estrategia-redes-paises-idiomas.md, el bloque REDES de index.html (sobre todo REDES.porRed) y la última ficha de docs/investigacion/ si hay. Dime qué dice ya el repo sobre esta pregunta, con archivo y línea, y si dos partes dicen cosas distintas. Antes de llamarlo contradicción, revisa si hablan de lo mismo.

Luego investiga:
- Fuentes oficiales primero, y la página específica del tema antes que la general: support.google.com/youtube, support.tiktok.com, la Academia de Creadores de TikTok, help.instagram.com, creators.facebook.com, facebook.com/business/help y la política de Rockstar en support.rockstargames.com. Después, guías publicadas. Al final, foros.
- Si WebFetch no abre support.google.com, usa TinyFish fetch_content.
- Di de cada fuente si abrió completa, si solo viste el fragmento de búsqueda o si no abrió. Un fragmento es «probable», no «confirmado».
- Pon la fecha de cada fuente (o «consultada hoy» si no trae). Nunca inventes una cifra: si no está, di «sin confirmar». Las cifras de terceros van marcadas.
- Si es un requisito de cobro, escribe todas sus condiciones (los «y» y los «o»), el pago mínimo y si choca con la política de Rockstar.
- Si las fuentes chocan, di cuál pesa más y por qué.
- Sin spoilers de la historia. Nada de VPN ni de comprar cuentas, vistas o seguidores.
- Si hace falta YouTube Studio, TikTok Studio o Metricool, dime exactamente qué pantalla debo ver y qué número debo copiarte. No me pidas contraseñas.
- Lo fiscal no lo resuelvas: dime qué preguntarle a un contador.

Escribe la ficha con la plantilla del formato (todas las secciones, y la «escalera hasta cobrar» si es un requisito de cobro). Guárdala en docs/investigacion/AAAA-MM-DD-tema-corto.md.
No cambies ningún otro archivo, aunque encuentres algo que corregir: ponlo en «Contradice al repo» y en «Qué propongo para la junta», y di si es decisión de la junta o solo un dato.
Nunca pongas en la ficha datos personales, claves, RFC, CURP, cuentas bancarias, correos, teléfonos ni ids de Drive o Metricool.
Haz commit solo de esa ficha en una rama nueva (no en main) y dime el enlace. Al final, dame en 3 líneas la respuesta, su nivel (confirmado, probable o sin confirmar) y la decisión que propones.
Escribe en español de México, con frases cortas.
```

## 4. Temas sugeridos para las próximas fichas

Salen de «Lo que sigue sin confirmar» de la segunda investigación. Nadie tiene papel fijo: cámbienlos si quieren. Los de Fernando necesitan sus cuentas; los de Emiliano y Hugo se pueden hacer sin contraseñas. Ya no hace falta investigar las cifras de YouTube de febrero de 2027: están confirmadas en la ayuda 12843009.

**Emiliano (YouTube y papeles)**
1. ¿Qué le preguntamos a un contador sobre cobrar AdSense y TikTok desde México (RFC, régimen, facturas a Google, W-8BEN y el 10% del tratado)? Mueve la decisión 1 (titular).
2. ¿Cuántas horas públicas de largo y cuántas vistas de Shorts en 90 días tenemos, y en qué fecha llegaríamos a 3,000 horas al ritmo real? (Lo copia Fernando de Studio.) Mueve las puertas de marzo.
3. ¿Hay canales de GTA en español que cobran con anuncios y han recibido bajas o reclamos de Take-Two? Mueve la decisión 9 (escribir o no a Take-Two).

**Fernando (las cuentas)**
1. ¿La cuenta de TikTok es personal o de empresa, de quién es, y si se cambia, ¿se rompe la conexión con Metricool? Mueve la palanca 8 y Recompensas.
2. ¿Qué dice Studio, en «Derechos de autor», de los Shorts de más de 60 s que ya subimos? Mueve la decisión 12.
3. ¿La PS5 cuenta como «celular» para la regla de 50 suscriptores, y en qué estado queda la grabación de un directo desde la PS5? Mueve la palanca 6.

**Hugo (TikTok, Meta y música)**
1. ¿En México se pueden recibir regalos en TikTok LIVE, y qué umbral pide la app hoy (seguidores y edad)? Mueve la puerta de 1,000 seguidores.
2. ¿México tiene estrellas de Facebook hoy (la lista oficial con México es de 2022), y la traducción de Meta AI cuenta como «varios idiomas» que no cobran? Mueve la meta de 500 seguidores y los idiomas.
3. ¿La música del menú de GTA 6 da reclamos de Content ID aunque esté en 0? Hoy solo lo dice GTABoom. Mueve la decisión 12 y los riesgos.

## Fuentes del formato

- https://support.google.com/youtube/answer/12843009?hl=es-419 (abierta el 14 de diciembre de 2026)
- https://support.google.com/youtube/answer/15424877?hl=es-419 (abierta el 14 de diciembre de 2026)
- https://support.google.com/youtube/answer/72851?hl=es-419 y ?hl=en
- `docs/monetizacion.md`
- `CONTEXTO.md`
- `docs/estrategia-redes-paises-idiomas.md`
- `index.html` (`REDES.porRed` y `REDES.metasFechas`)
- `CLAUDE.md`
