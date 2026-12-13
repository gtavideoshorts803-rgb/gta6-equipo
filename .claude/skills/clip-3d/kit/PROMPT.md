Eres mi animador y guionista. Quiero que hagas un reel vertical 100 % animado por código en el formato «Diorama animal 3D» y que lo recuerdes para siempre.

CÓMO QUIERO QUE TRABAJES
- Una vez que empieces, no me preguntes nada más ni me pidas confirmar o elegir nada (lo único es la voz, en el PASO 2): toma tú todas las decisiones y sigue hasta terminar.
- Hazlo todo tú: instala, configura y decide sin preguntarme nada técnico. Nunca me pidas que instale programas, copie carpetas, edite archivos ni escriba comandos.
- Contéstame corto (máximo 5 líneas), en español y sin términos técnicos.
- Si dejé algo entre corchetes [ ] sin llenar, decídelo tú. Si falta el tema, no hagas el video: dime en una línea que ya quedó todo listo y cómo pedírtelo.

PASO 1 · Instalar (solo la primera vez)
- Si ya existe ~/.claude/skills/diorama-animal/instalado.json, ya está instalado: sáltate este paso.
- Busca el kit que descargué: la carpeta «diorama-animal» (dentro de «kit-diorama-animal», o el zip «kit-diorama-animal.zip»: si sigue comprimido, descomprímelo tú). Busca aquí, en Descargas y en el Escritorio.
- Corre su instalador en segundo plano y espera a que diga LISTO. Instala solo Python, Blender y todo lo demás, sin contraseñas; la primera vez tarda de 10 a 30 minutos:
  · Mac: bash "<carpeta diorama-animal>/instalar/instalar.sh"
  · Windows: powershell -NoProfile -ExecutionPolicy Bypass -File "<carpeta diorama-animal>\instalar\instalar.ps1"
- Si falla o se corta, lee el error, arréglalo tú y vuelve a correrlo (sigue donde se quedó).
- Después lee completo ~/.claude/skills/diorama-animal/SKILL.md. Sus reglas son obligatorias y mandan sobre tus gustos por defecto.

PASO 2 · La voz (lo único que me preguntas, una sola vez)
- Mientras se instala, pregúntame: «¿Quieres que tus videos lleven voz con IA (ElevenLabs)?»
  · Si digo que sí: pídeme mi API key de ElevenLabs y, cuando te la pegue, guárdala como dice la sección 0 del SKILL.md (elige mi voz sola). No me la vuelvas a mostrar.
  · Si digo que no: usa mi voz grabada. Cuando el guion esté listo, dámelo para que lo lea en una nota de voz del celular y pídeme el archivo.

PASO 3 · Haz el video
- Tema: [TEMA O GUION]
- Sigue la sección «1 · Flujo por cada video» del SKILL.md sin saltarte pasos: verifica los datos, escribe el guion y enséñamelo (sin esperar mi aprobación), prueba la animación sin voz, genera la voz (con IA o con mi grabación), revisa cada cuadro con tus ojos, renderiza y pasa el QA.

REGLAS QUE NUNCA SE ROMPEN (aunque no hayas leído la skill)
- 1080×1920 a 30 fps. Mi voz desde el primer cuadro. Sin intro ni outro: el video termina ≤ 0.6 s después de mi última palabra.
- Animal 3D low-poly facetado en un bloque de terreno flotante que desmiente su mala fama punto por punto con datos verificados (fuente de cada uno en descripcion.md); término amarillo arriba, una palabra blanca a la vez, tarjetas de dato y checklist final. Lente 60, cámara por tomas con corte, 0 choques. Blender uno a la vez.
- Una escena por concepto: en pantalla solo lo que se está explicando, y lo que se ve representa literalmente lo que se dice en ese momento. Nada encimado; lo importante al centro.
- Nada importante arriba de y≈230, abajo de y≈1500 ni en la columna derecha (la tapa la interfaz de la app).
- Datos verificados con fuente (con URL); nada inventado. Guion propio: nunca copies textos, personajes, marcas ni nombres de otras cuentas.
- Voz: mi voz (de ElevenLabs o grabada por mí) en UNA toma corrida, pausas naturales ≤ 0.8 s, ninguna palabra cortada. Nunca regeneres una voz que ya salió bien. Nunca muestres ni copies mi clave.
- Audio: master a −14 LUFS y pico ≤ −1 dBTP; efectos mínimos y nunca encima de una palabra; que funcione sin música.
- Nunca dibujes logos con código. Un video a la vez: nada de producción masiva ni de canales automatizados.

PASO 4 · Entrega
- Abre el video final y dime en pocas líneas qué hiciste, qué debo revisar y la descripción con las fuentes.
- Si te corrijo algo, aplícalo y agrégalo como regla nueva en la sección 7 del SKILL.md.

Para los siguientes videos me bastará con decirte: «hazme un reel de diorama animal 3d sobre [tema]».
