# ¿En México se pueden recibir regalos en TikTok LIVE, y qué umbral pide la app hoy (seguidores y edad)?

- **Pidió:** el dueño de la cuenta, como prueba de la skill (tema 1 de `docs/investigacion/formato.md`)
- **Hizo:** Claude, con la skill `investigacion-estrategia`
- **Fecha:** 2026-12-14
- **Tipo:** requisito de cobro
- **Revisar de nuevo:** 2027-01-13 (30 días; antes, si la cuenta llega a 1,000 seguidores)
- **Nivel de la respuesta:** sin confirmar (la edad está confirmada; los 1,000 seguidores salen de una ayuda vieja; que México tenga regalos, sin confirmar)

## Respuesta en 5 líneas

1. Para transmitir, TikTok pide 18 años y «el número de seguidores que pida la región» [F1]. La página de 2026 no da el número; una ayuda vieja de TikTok decía 1,000 [F19], y una guía dice lo mismo [F13].
2. Para recibir regalos pide además vivir donde haya regalos, poder transmitir y una cuenta en regla [F2, F3, F7]. No hay un umbral de seguidores aparte.
3. TikTok no publica la lista de países con regalos: solo dice «países seleccionados» [F3, F20]. Que México los tenga sigue sin confirmar. Hay indicios: la prensa (no oficial) reporta regalos en el LIVE de un cantante mexicano en octubre de 2026 [F14].
4. Hoy no aplica: tenemos 7 seguidores al 13 de diciembre [F11]. Faltan 993 para los 1,000 de la ayuda vieja [cuenta][F11][F19].
5. Cobrar regalos con tomas de GTA 6 es ganar dinero con las tomas: choca con la política «no comercial» de Rockstar [F9, F10].

## Recomendaciones

Ordenadas por lo que acerca el cobro antes. A igual efecto, primero la que cuesta menos horas.

1. **Corregir `REDES.metas` para que diga el requisito completo de TikTok LIVE y que el número de seguidores cambia por región.**
   - **Por qué:** hoy dice «unos 1,000 seguidores y 18 años» [F16]. Falta «vivir donde haya regalos» y que el número cambia por región y la página de 2026 no lo da [F1, F2].
   - **Acerca el cobro:** no mueve un paso; evita una meta que solo cumple una parte del requisito [F2].
   - **Costo:** 0.1 h, una sola vez (estimado)
   - **Quién y cuándo:** Claude, en el plan del martes, desde el 2026-12-15
   - **Se mide con:** que `index.html` (`REDES.metas`) diga las tres condiciones
   - **Funciona si:** el texto nuevo trae edad, seguidores de la región y país con regalos (meta)
   - **Se revisa el:** 2026-12-22
   - **Confianza:** confirmado
   - **Decide:** es un dato
   - **Cambiaría:** `index.html` (`REDES.metas`) y `docs/estrategia-redes-paises-idiomas.md`

2. **Que el dueño de la cuenta revise en la app, una sola vez, si la cuenta ya puede transmitir y qué le falta.**
   - **Por qué:** TikTok dice que el número de seguidores cambia por región [F1]; la app es la única que lo dice para nuestra cuenta. Antes de transmitir, la app puede pedir que confirme sus 18 años, en algunos países con identificación y selfies [F21].
   - **Acerca el cobro:** confirma el paso «Números» de la escalera sin esperar a 1,000 seguidores [F1, F19].
   - **Costo:** 0.2 h, una sola vez (estimado)
   - **Quién y cuándo:** el dueño de la cuenta, desde el 2026-12-17 (junta)
   - **Se mide con:** el mensaje de la app al tocar LIVE (captura en Drive, con su fecha)
   - **Funciona si:** la app dice el número exacto o deja transmitir (meta)
   - **Se revisa el:** 2026-12-24
   - **Confianza:** probable
   - **Decide:** es un dato
   - **Cambiaría:** nada en el repo

3. **Llevar TikTok LIVE a la junta como riesgo con Rockstar, junto con la decisión 9 (escribir o no a Take-Two).**
   - **Por qué:** Rockstar solo tolera el uso no comercial: no ganar dinero con las tomas [F9, F10]. Los regalos son dinero por la transmisión [F2].
   - **Acerca el cobro:** no lo acerca; evita que el primer peso de TikTok traiga una baja.
   - **Costo:** 0.25 h en la junta (estimado)
   - **Quién y cuándo:** la junta del 2026-12-17
   - **Se mide con:** el acta de la junta
   - **Funciona si:** la junta deja escrito si los regalos de LIVE entran o no (meta)
   - **Se revisa el:** 2027-02-25
   - **Confianza:** probable
   - **Decide:** junta
   - **Cambiaría:** `docs/monetizacion.md` (decisión 9) e `index.html` (`REDES.reglas`)

4. **No mover los directos de YouTube a TikTok antes de que la app deje transmitir.**
   - **Por qué:** para transmitir en TikTok hay que cumplir el número de seguidores de la región [F1], y tenemos 7 [F11]. El plan del repo ya cuenta con las horas de los directos de YouTube [F17].
   - **Acerca el cobro:** las horas de un directo público y guardado como video cuentan para las 3,000 del nivel de 500 [F22, F23]; uno oculto, borrado o sin guardar no cuenta [F22].
   - **Costo:** 0 h (estimado)
   - **Quién y cuándo:** el dueño de la cuenta, desde el 2026-12-14
   - **Se mide con:** el tablero: los directos de prueba siguen en YouTube, públicos y guardados
   - **Funciona si:** ningún directo se pasa a TikTok antes de que la app lo deje (meta)
   - **Se revisa el:** 2027-01-14
   - **Confianza:** probable
   - **Decide:** es un dato
   - **Cambiaría:** nada en el repo

5. **Agregar «cuenta de pago a nombre del titular» a la lista de papeles del titular.**
   - **Por qué:** los diamantes se pagan en dólares, a PayPal u otro canal de pago, y el nombre tiene que ser igual al de la cuenta [F5]. Solo quien tiene 18 años o más recibe regalos con valor y retira diamantes [F5].
   - **Acerca el cobro:** deja listo el paso «Papeles» para cuando llegue el umbral [F5].
   - **Costo:** 0.1 h (estimado)
   - **Quién y cuándo:** la junta del 2026-12-17, al escoger al titular
   - **Se mide con:** la lista de papeles del titular en `docs/monetizacion.md`
   - **Funciona si:** el titular tiene una cuenta de pago a su nombre (meta)
   - **Se revisa el:** 2027-01-13
   - **Confianza:** probable
   - **Decide:** junta
   - **Cambiaría:** `docs/monetizacion.md` (palanca 8)

## Por qué importa para cobrar

- Palanca o decisión de `docs/monetizacion.md` que mueve: la puerta de 1,000 seguidores de TikTok y la decisión 9 (Take-Two).
- Si la respuesta es sí, cambia: TikTok LIVE se vuelve una forma de cobrar al llegar al umbral, pero con el riesgo de Rockstar. Si es no, cambia: la meta de TikTok se queda solo en Recompensas, que sí está en México y pide 10,000 seguidores [F24].

## Qué ya sabemos (en el repo)

- `index.html:740` (`REDES.metas`): «TikTok LIVE: Regalos con unos 1,000 seguidores y 18 años».
- `docs/investigacion/segunda-investigacion-2026-12-14.md:39` y `:40`: LIVE con 18 años y el número de la región (1,000 en un fragmento); que México reciba regalos, sin confirmar.
- `docs/investigacion/segunda-investigacion-2026-12-14.md:99`: propone la puerta de 1,000 seguidores con duda, y que alguien lo vea en la app antes de mover los directos.
- `docs/monetizacion.md:286`: los regalos de TikTok LIVE no se verificaron el 14 de diciembre. No chocan entre sí: todas dicen 1,000 con duda.

## Hipótesis

Creo que sí: México recibe regalos y la app pide 18 años y 1,000 seguidores, porque la ficha anterior lo vio en un fragmento y los premios de TikTok en México tienen categoría de LIVE.

## Lo que encontramos

### 1. ¿Qué pide TikTok hoy para transmitir en LIVE?

- **Respuesta:** 18 años o la mayoría de edad del país, cumplir las normas y el número de seguidores que pida la región [F1]. La página de 2026 no da el número [F1]. Una ayuda vieja de TikTok decía 1,000 y que cambia por región [F19], una guía dice lo mismo [F13] y un aviso de 2024 dice que TikTok prueba mínimos distintos [F8].
- **Nivel:** probable (la edad está confirmada [F1]; los 1,000 seguidores salen de una ayuda vieja y de una guía)
- **Si las fuentes chocan:** algunas guías dicen 16 años; pesa la página oficial del 29 de septiembre de 2026 [F1].
- **Contradice al repo:** no. `index.html:740` dice 1,000 y 18 años; le falta decir que el número cambia por región [F16].

### 2. ¿Qué pide para recibir regalos?

- **Respuesta:** vivir donde haya regalos, 18 años (19 en Corea del Sur), poder transmitir y una cuenta en regla [F2, F3, F7]. No pueden cuentas de gobierno ni de política [F2]. Solo quien tiene 18 años o más recibe regalos con valor y retira diamantes; de 16 a 18 años, algunos usuarios que TikTok escoge entran al programa con permiso de los padres, pero no cobran [F5].
- **Nivel:** confirmado
- **Si las fuentes chocan:** no chocan.
- **Contradice al repo:** no.

### 3. ¿México tiene regalos de LIVE hoy?

- **Respuesta:** sin confirmar. TikTok no publica la lista: solo dice «países seleccionados» [F2, F3, F20]. Hay indicios. La prensa reporta regalos en el LIVE de un cantante mexicano el 7 de octubre de 2026, pero no dice dónde está registrada la cuenta [F14]. Los premios de TikTok en México de 2026 tuvieron categoría de LIVE, pero la ganó un creador peruano [F15]. Recompensas para Creadores sí llegó a México, pero es otro programa [F24].
- **Nivel:** sin confirmar
- **Si las fuentes chocan:** una guía de terceros ponía a México en la lista, pero hoy no abrió (F12, en «Fuentes»); ninguna fuente oficial lo dice.
- **Contradice al repo:** no: el repo dice «sin confirmar», y sigue sin confirmar.

### 4. ¿Cómo se cobran los diamantes y cuál es el mínimo?

- **Respuesta:** en dólares, a PayPal u otro canal de pago, con el nombre igual al de la cuenta y con límites diarios [F5]. El mínimo no lo dice la política: sin confirmar.
- **Nivel:** probable (la política global es de 2019 [F5]; la de EE. UU. es de 2026 [F6], pero no aplica a México)
- **Si las fuentes chocan:** las guías no coinciden en el mínimo; ninguna es oficial.
- **Contradice al repo:** no.

### 5. ¿Choca con Rockstar?

- **Respuesta:** sí. Rockstar solo tolera el uso no comercial: no ganar dinero con las tomas [F9, F10].
- **Nivel:** probable (hoy la página solo dio fragmento; el repo la abrió completa el 14 de diciembre [F10])
- **Si las fuentes chocan:** no chocan.
- **Contradice al repo:** no.

## Escalera hasta cobrar

### TikTok LIVE (regalos)

| Paso | Qué pide la red | Dónde estamos (fecha y fuente) | Cuánto falta | Ritmo que hace falta |
|---|---|---|---|---|
| Números (todas las condiciones) | 18 años **y** el número de seguidores de la región (1,000 según una ayuda vieja) [F1, F19] | 7 seguidores al 2026-12-13 [F11] | 993 seguidores [cuenta][F11][F19] | unos 12 seguidores al día para llegar el 9 de marzo (meta) [cuenta][F11] |
| Cuenta | vivir donde haya regalos **y** cuenta en regla, sin ser de gobierno ni de política [F2] | México: sin confirmar [F20] | confirmar en la app | una revisión |
| Papeles | titular de 18 años con cuenta de pago a su nombre [F5]; la app puede pedir identificación para confirmar la edad [F21] | falta (titular sin escoger [F18]) | escoger titular | junta del 17 |
| Reglas del contenido | normas de la comunidad y condiciones de servicio [F1] | sin strikes conocidos (sin confirmar) | nada | — |
| Revisión | no hay revisión aparte: se activan en la pantalla LIVE, en ajustes, «LIVE Gifts» [F7] | — | — | — |
| Pago mínimo | sin confirmar: la política no lo dice [F5] | — | — | — |
| Choque con Rockstar | sí: es ganar dinero con las tomas [F9, F10] | riesgo sin decidir | decisión 9 | junta |
| Qué lo puede bloquear | TikTok puede bajar diamantes si la popularidad se infló rompiendo las reglas [F6] | — | — | — |

## Cómo se comprueba

- En la app, al tocar LIVE: si deja transmitir o qué número pide. Si deja, se cumple; si pide 1,000, se confirma la cifra de la ayuda vieja.
- Al poder transmitir: en los ajustes del LIVE, si aparece «LIVE Gifts». Si aparece, México los tiene; si no, no.

## Riesgos

- Que el umbral sea más alto en México que 1,000: TikTok dice que cambia por región [F1].
- Una baja de Take-Two si se cobra con tomas [F9].
- Que TikTok baje diamantes si la popularidad se infló rompiendo las reglas [F6].

## Lo que sigue sin confirmar

- El número exacto de seguidores para transmitir en México: lo dice la app. Pantalla: TikTok, botón «+», pestaña LIVE (lo ve el dueño de la cuenta).
- Si México tiene regalos: se ve en los ajustes del LIVE cuando ya se pueda transmitir.
- El pago mínimo de diamantes: pantalla «Saldo» (Balance) de la app.
- La ayuda vieja de los 1,000 seguidores (F19) y la guía (F13) no traen fecha y solo se vieron en fragmentos: lo confirma la app.
- La guía de terceros F12, que ponía a México con regalos, no trae fecha y hoy no abrió.
- `support.tiktok.com`, `newsroom.tiktok.com`, `support.google.com` y `support.rockstargames.com` no abren en esta red: solo hay fragmentos de búsqueda. Hay que abrirlos donde la red lo deje.

## Qué decide la junta

- Si TikTok LIVE entra como forma de cobrar, con el riesgo de Rockstar (recomendación 3). Archivos que cambiarían: `docs/monetizacion.md` e `index.html` (`REDES`), con `docs/estrategia-redes-paises-idiomas.md`, que siempre cambian juntos.
- Agregar la cuenta de pago a los papeles del titular (recomendación 5).
- Dato que solo se corrige, sin junta: `index.html:740` (`REDES.metas`), con las tres condiciones (recomendación 1).

## Fuentes

| # | Nivel | Fuente | Abrió | Fecha del dato | Consultada | Qué dice |
|---|---|---|---|---|---|---|
| F1 | oficial-específica | https://www.tiktok.com/live/creator-networks/en/blog/how-to-go-live-on-tiktok | sí | 2026-09-29 | 2026-12-14 | Para transmitir: 18 años o la mayoría de edad, normas, y el número de seguidores de la región, sin decir cuántos. |
| F2 | oficial-específica | https://www.tiktok.com/live/creator-networks/en/blog/tiktok-live-gifts-explained | sí | 2026-07-06 | 2026-12-14 | Para recibir regalos: vivir donde haya, 18 años (19 en Corea del Sur), poder transmitir y cuenta en regla. Sin lista de países. |
| F3 | oficial-específica | https://www.tiktok.com/live/creator-networks/en/blog/tiktok-live-monetization-requirements | sí | 2026-06-23 | 2026-12-14 | Los regalos solo están en países y regiones seleccionados, sin lista. Hay que poder transmitir para juntar diamantes. No habla de seguidores. |
| F4 | oficial-específica | https://www.tiktok.com/support/faq_detail?id=7543897462415579704 | fragmento | sin fecha | 2026-12-14 | Solo trajo el título «TikTok Support». No sostiene nada de esta ficha. |
| F5 | oficial-general | https://www.tiktok.com/legal/page/global/virtual-items/en | sí | 2019-12 viejo | 2026-12-14 | Fuera de la UE y de la India: solo con 18 años o más se reciben regalos con valor y se retiran diamantes. De 16 a 18, solo usuarios que TikTok escoge, con permiso de los padres. Pago en dólares a PayPal u otro canal, nombre igual, límites diarios. |
| F6 | oficial-general | https://www.tiktok.com/legal/page/us/virtual-items/en | sí | 2026-01-22 | 2026-12-14 | Versión de EE. UU.: 18 años; TikTok puede bajar diamantes si la popularidad se infló rompiendo las reglas. |
| F7 | oficial-específica | https://support.tiktok.com/en/live-gifts-wallet/tiktok-live/live-gifts-on-tiktok | fragmento | sin fecha | 2026-12-14 | Ayuda «LIVE Gifts on TikTok»: lo mismo que F2. Los regalos se activan en la pantalla LIVE, en ajustes, «LIVE Gifts». |
| F8 | oficial-general | https://newsroom.tiktok.com/en-africa/tiktoklive | fragmento | 2024-05-24 viejo | 2026-12-14 | 18 años y requisito de seguidores; TikTok prueba mínimos distintos. |
| F9 | oficial-específica | https://support.rockstargames.com/en-US/articles/7bNaeoMFTV0iUDGhStTXvz/policy-on-posting-copyrighted-rockstar-games-material | fragmento | 2025-01-10 viejo | 2026-12-14 | Solo uso no comercial: no ganar dinero con las tomas ni promover productos. Take-Two puede bajar el material. La fecha sale de F10. |
| F10 | repo | `docs/investigacion/segunda-investigacion-2026-12-14.md:68` | — | 2026-12-14 | 2026-12-14 | La política de Rockstar, abierta completa ese día, con su fecha. |
| F11 | propio | Metricool, TikTok, Evolución (seguidores y vistas) | — | 2026-12-05 a 2026-12-14 | 2026-12-14 | 7 seguidores al 2026-12-13; 10,755 vistas de 14 videos. |
| F12 | terceros | https://ttcalculator.net/learn/how-to-qualify-for-tiktok-live/ | no abrió | sin fecha | 2026-12-14 | El dominio no resolvió. En la primera vuelta, un fragmento ponía a México con regalos; el mismo sitio dice que México no tiene Recompensas, y eso lo desmiente F24. |
| F13 | guía | https://restream.io/learn/platforms/how-many-followers-do-you-need-to-go-live-on-tiktok/ | fragmento | sin fecha | 2026-12-14 | 1,000 seguidores para transmitir, según la ayuda de TikTok; cambia por región. |
| F14 | prensa | https://centralnoticiastamaulipas.com/2026/10/07/yahir-descubre-durante-un-live-de-tiktok-que-los-regalos-de-la-plataforma-generan-ingresos/ | fragmento | 2026-10-07 | 2026-12-14 | Un cantante mexicano recibe regalos en un LIVE. No dice dónde está registrada la cuenta. |
| F15 | prensa | https://www.elimparcial.com/espectaculos/2026/01/30/tiktok-awards-mexico-2026-lista-completa-de-ganadores-de-la-noche-de-premiacion/ | fragmento | 2026-01-30 | 2026-12-14 | Los premios de TikTok en México tuvieron la categoría «Creador TikTok LIVE del Año»; la ganó un creador peruano. |
| F16 | repo | `index.html:740` | — | 2026-12-04 | 2026-12-14 | `REDES.metas`: regalos con unos 1,000 seguidores y 18 años. |
| F17 | repo | `docs/monetizacion.md:54` | — | 2026-12-14 | 2026-12-14 | Un directo que queda público suma horas en YouTube. |
| F18 | repo | `docs/monetizacion.md:137` | — | 2026-12-14 | 2026-12-14 | El titular del cobro se escoge en la junta del 17. |
| F19 | oficial-específica | https://support.tiktok.com/en/live-gifts-wallet/tiktok-live/what-is-tiktok-live | fragmento | sin fecha | 2026-12-14 | Ayuda vieja «What is TikTok LIVE»: 1,000 seguidores para transmitir (puede cambiar por región) y 18 años. La búsqueda la marca de hace unos cuatro años. |
| F20 | oficial-específica | https://support.tiktok.com/en/live-gifts-wallet/gifts/send-a-gift-during-a-live-on-tiktok | fragmento | sin fecha | 2026-12-14 | Los regalos solo están en «select countries», sin nombrarlos. |
| F21 | oficial-específica | https://support.tiktok.com/en/safety-hc/account-and-user-safety/age-requirements-for-tiktok-live | fragmento | sin fecha | 2026-12-14 | Antes de transmitir, TikTok puede pedir que confirmes tus 18 años; según el país, con identificación oficial y selfies. |
| F22 | oficial-específica | https://support.google.com/youtube/answer/72851 | fragmento | sin fecha | 2026-12-14 | Para las horas del Programa de Socios no cuentan los directos ocultos, borrados o no guardados como video, ni los videos privados u ocultos, los anuncios ni los Shorts. |
| F23 | oficial-específica | https://support.google.com/youtube/answer/13429240 | fragmento | sin fecha | 2026-12-14 | Nivel de 500: 500 suscriptores, 3 subidas públicas válidas en 90 días y 3,000 horas públicas válidas en 12 meses, o 3 millones de vistas de Shorts en 90 días. |
| F24 | oficial-específica | https://newsroom.tiktok.com/es-latam/programa-recompensas-creadores-tiktok-mexico | fragmento | 2025-10-01 viejo | 2026-12-14 | El Programa de Recompensas para Creadores llegó a México: 18 años, 10,000 seguidores, 100,000 vistas en 30 días, cuenta personal y vivir en México. |

## Cómo se hizo

- **Búsquedas:** 12 en la primera vuelta, en español y en inglés, con «diciembre 2026», «noviembre 2026» o «2026» (requisitos de LIVE, regalos en México, política de recompensas, política de Rockstar). En la segunda vuelta, un agente volvió a abrir cada fuente web y buscó una fuente oficial para la recomendación 4.
- **No abrió:** `support.tiktok.com`, `newsroom.tiktok.com`, `support.google.com` y `support.rockstargames.com` no resuelven en esta red: de ellos solo hay fragmentos de búsqueda. Tampoco abrieron ttcalculator.net, restream.io, centralnoticiastamaulipas.com ni elimparcial.com (de los tres últimos, fragmentos). La ayuda en www.tiktok.com/support solo trajo el título [F4].
- **Herramientas:** WebSearch, WebFetch y Metricool (solo lectura). TinyFish no se usó: lo bloquean los permisos de esta sesión.
- **Verificación:** volví a abrir F1, F2, F3, F5 y F6 y volví a buscar F7 a F9 y F12 a F15. F1, F2, F3 y F6 dicen lo mismo. En F5, la primera verificación había quitado dos cosas que sí están: «u otro canal de pago» y «usuarios que TikTok escoge» de 16 a 18 años; las regresé y corregí la sección 2. Cambié la dirección de F7 por la que sí dio fragmento. F12 ya no abrió y F15 no sostiene que México tenga regalos: la pregunta 3 bajó a «sin confirmar». La ayuda vieja F19 sí daba el número, así que quité «TikTok no publica el número». La recomendación 4 ya no se apoya solo en el repo: la sostienen F22 y F23.
