# Cómo Claude ve y marca los clips de GTA 6

Última actualización: 14 de diciembre de 2026 (estado real y textos de las tareas programadas). Este archivo no se publica (`docs/` está en `.vercelignore`).

## La idea

La página y Claude leen el mismo estado. Lo que el equipo marca en la página (grabado, en Drive, en cada red) lo ve Claude. Lo que Claude marca sale en la página con su nombre ("Claude"). Nada se borra: cada marca es un registro nuevo.

## Cómo está hoy (14 de diciembre de 2026)

- El conector de Vercel de Claude ya ve el proyecto `gta6-equipo` y su dominio. Todavía no existe `CLAUDE_CLAVE`: `/api/estado` responde 401 a Claude.
- En la nube de esta cuenta no hay tareas recurrentes de Claude (solo 7 recordatorios ya disparados). Falta que Fernando confirme si las 3 de `CONTEXTO.md` (lista diaria, plan del martes e informe) siguen vivas y dónde. Probablemente viven en claude.ai o en la app de escritorio, sin el repo, y por eso no pueden hacer push ni el plan del martes 8 llegó a `main` (no comprobado).
- Las tareas nuevas deben correr en Claude Code en la nube, en el entorno `gta6-equipo`, con el repo y los conectores de Google Drive y Metricool. Así la clave viaja como secreto de la red y nunca va en el texto.

## Paso 1: crear la clave de Claude en Vercel (lo hace Fernando, una sola vez)

1. En Vercel, abre el proyecto de esta página: Settings, Environment Variables.
2. Agrega `CLAUDE_CLAVE` con una clave larga y al azar (mínimo 16 caracteres; mejor 32 o más). Debe ser distinta de la del equipo.
3. Guarda y vuelve a desplegar (Deployments, el último, "Redeploy").

No la pegues en el chat, en el código ni en una tarea programada.

## Paso 2: darle la clave a Claude sin escribirla

En una sesión de Claude Code en la nube, pide: "Guarda la clave de Claude para gta6-equipo-phi.vercel.app". Claude abre un formulario seguro. Ahí se pega la clave, y la red de la sesión la manda sola en cada llamada a la página. Claude nunca la ve.

Si las tareas programadas corren en otro lado (la app de escritorio o claude.ai), no les pongas la clave en el texto. Primero hay que ver si ese lugar tiene una forma segura de guardar claves.

## Paso 3: qué hace cada tarea programada

- **Lista diaria (7 a.m.):** leer `GET https://gta6-equipo-phi.vercel.app/api/estado?formato=texto`. Decir qué clips van atrasados, qué redes faltan y qué tareas siguen sin dueño. Con eso, armar la lista del día.
- **Revisión de Drive (cuando se apruebe):** si el clip vertical del día ya está en "2 Clips verticales listos", marcarlo:
  `POST /api/estado` con `{"accion":"clip","id":"d-AAAA-MM-DD","valor":"drive-si"}`.
- **Plan del martes:** leer el estado para ver qué clips no se subieron y moverlos a la semana nueva o a reserva.

## Lo que Claude prepara por la estrategia (desde el 4 de diciembre de 2026)

La estrategia completa está en `docs/estrategia-redes-paises-idiomas.md`. A Claude le toca:

- **Martes (plan de la semana):** escoger los temas por lo que se busca en México y en EE. UU. (Google Trends por país, sin la sesión del canal y sin VPN). Agregar 3 cortos nuevos a `CORTOS` (el banco de 15 se acaba el 8 de enero). Del 12 de diciembre al 2 de enero, el guion del jueves y el del sábado trae dos frases más (61 a 70 segundos) para la versión de TikTok de más de 1 minuto.
- **Sábado temprano (guion del video largo; propuesta del 14 de diciembre, hoy el tablero dice viernes):** de 8 a 10 minutos, con capítulos. En `VIDEO_LARGO.traducciones`: título, descripción y capítulos en inglés y portugués. La portada va sin palabras en español.
- **Guía de búsqueda, cada 15 días desde enero:** el guion va en `GUIAS` (id `v-AAAA-MM-DD`, con la fecha del miércoles en que se sube, y ruta `guia`) en el plan del martes de la semana anterior: 5 y 19 de enero, 2 y 16 de febrero. La narración se graba el sábado siguiente.
- **Enero, prueba de TikTok en inglés:** los textos en inglés de 5 cortos por semana, antes del domingo en que se programan (10, 17 y 24 de enero). *14 de diciembre de 2026:* la propuesta de `docs/monetizacion.md` la pospone; lo decide la junta del 17.
- **Competencia por idioma (k):** cuando el equipo pase sus datos (semana del 14 de diciembre y semana del 22 de febrero), sacar k: la mediana de vistas por día de los canales chicos en inglés entre la de los canales chicos en español. Claude se lo da a quien llevó los datos, y esa persona lo anota en Registro como Decisión (Claude no puede escribir en Registro). Claude también lo agrega al historial de `CONTEXTO.md`.
- **Al leer el estado:** desde el 5 de diciembre de 2026, que "Publicar" esté terminada no quiere decir que el clip esté en TikTok. TikTok no tiene permisos: lo sube el dueño de la cuenta y solo cuenta con su propia marca.
- **Nunca:** abrir o manejar cuentas con VPN, ni sugerir comprar cuentas, vistas o seguidores.

## Comprobar qué versión está publicada

`GET /api/version` no pide sesión ni clave y responde `{ "commit": "<7 letras>", "entorno": "production" }`. Después de cada push a `main`, ese commit debe ser el mismo de `main`. Si no, el dominio sigue en un despliegue viejo: en Vercel, Deployments, se promueve a producción el del último commit.

## Lo que puede y no puede hacer Claude

- Puede leer todo el estado de GTA 6.
- Puede marcar etapas de clips (`<etapa>-si` o `<etapa>-no`). Etapas: grabado, drive, shorts, tiktok, reels, facebook, youtube.
- Ve el enlace exacto de GTABase de cada clip que ya lo tiene (`mapas` en el JSON; "Ubicación exacta en GTABase" en el texto). No lo puede poner ni cambiar: lo pega el equipo en la tarjeta del clip. El estado no trae la lista de clips del plan (esa está en la página), así que solo puede revisar los que sabe por su id: el clip del día es `d-AAAA-MM-DD`; si no sale en `mapas`, todavía no tiene su enlace.
- No puede tomar ni soltar tareas de personas, ni cambiar el Registro.
- Si la clave se filtra, se cambia en Vercel y deja de servir al instante.

## Textos de las tareas programadas (para crearlas cuando Fernando lo apruebe)

Se crean en Claude Code, en el entorno `gta6-equipo`, con una sesión nueva en cada disparo. Ningún texto lleva claves, ids ni correos. Todas son en hora de Ciudad de México.

- **Plan semanal** (martes, 6:35): «En el repo gta6-equipo, sigue el paso "Cada martes" de CLAUDE.md para la semana que empieza mañana: PLAN, STEPS, SEMANA, CLIPS, RESERVA, VIDEO_LARGO, LUGARES y CORTOS (o lo que haya aprobado la junta en docs/monetizacion.md), las dudas en docs/lugares.md, el PDF en docs/ y el historial en CONTEXTO.md. Haz commit y push. Al final, compara /api/version con el último commit de main y avisa si no coinciden.» Ojo: una sesión programada trabaja en una rama `claude/…`; pasar a `main` pide el permiso del dueño, así que el aviso debe decir qué rama quedó lista.
- **Guion del video largo** (sábado, 7:10, antes de la narración de mediodía; el viernes todavía faltan las tomas de la tarde): «En el repo gta6-equipo, busca en Google Drive las tomas de las pruebas de esta semana y lee en su nombre el veredicto de cada una (por ejemplo "sí salió" o "no salió"). Escribe en VIDEO_LARGO el guion final de "Lo comprobamos" con esos veredictos, sus capítulos y las traducciones al inglés y al portugués. Si a una prueba le falta su veredicto, no lo inventes: márcala "falta veredicto". Commit y push, y avisa qué rama quedó lista.» Necesita el conector de Google Drive. `/api/estado` no guarda veredictos. Que el veredicto vaya en el nombre del archivo lo decide la junta del 17.
- **Números del lunes** (lunes, 7:05, solo lectura): «Con el conector de Metricool, marca "Gta VI HUB 777", saca de la semana pasada las vistas por formato, la retención de Instagram y las altas de seguidores por red. Revisa en lo publicado las reglas de publicación (aviso de spoiler, IA declarada, nada ajeno y horas: el clip del día a las 8 p. m., los cortos a las 2 p. m. y el largo el domingo a la 1 p. m.). Aplica las reglas de decisión de docs/monetizacion.md y deja un reporte corto en español para la junta. No cambies nada.»
- **Agente de edición:** el texto y los horarios están en `.claude/skills/editar-clips/SKILL.md` («Tarea programada»). Va en modo borrador.
