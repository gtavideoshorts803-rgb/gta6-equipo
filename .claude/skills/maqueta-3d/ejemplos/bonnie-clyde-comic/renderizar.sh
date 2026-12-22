#!/usr/bin/env bash
# Vuelve a hacer todo el video desde cero. Uso, desde la raíz del repo:
#   bash .claude/skills/maqueta-3d/ejemplos/bonnie-clyde-comic/renderizar.sh [carpeta de trabajo]
# Tarda unos 25 minutos en la nube (CPU): ~12 min de render de las 10 escenas, el resto voz, audio y armado.
set -euo pipefail
R="$(cd "$(dirname "$0")/../../../../.." && pwd)"; A="$(cd "$(dirname "$0")" && pwd)"
W="${1:-$HOME/bc}"; mkdir -p "$W/tomas" "$W/letras"
bash "$R/.claude/skills/maqueta-3d/herramientas/preparar-nube.sh" && source ~/.maqueta3d/env.sh
bash "$R/.claude/skills/editar-clips/herramientas/instalar.sh"          # faster-whisper y letras Inter
PY=~/.cache/editar-clips/venv/bin/python; export HF_HUB_DISABLE_XET=1 BANGERS="$W/letras/Bangers-Regular.ttf"
[ -s "$BANGERS" ] || curl -sSfL -o "$BANGERS" https://raw.githubusercontent.com/google/fonts/main/ofl/bangers/Bangers-Regular.ttf   # letra de cómic (OFL)
$PY "$A/voz.py" "$W"                                                     # voz y tiempo de cada palabra
$MAQUETA_PY "$A/escenas.py" "$W/tomas"                                   # 10 escenas 3D con tinta
$PY "$A/audio.py" "$W"                                                   # música, efectos y mezcla a −14 LUFS
$PY "$A/armar.py" "$W" "$W/final.mp4"
$PY "$A/portada.py" "$W" "$W/portada.png"
echo "Listo: $W/final.mp4, $W/final.srt, $W/portada.png"
