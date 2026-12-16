#!/usr/bin/env bash
# Vuelve a hacer todo el video desde cero. Uso, desde la raíz del repo:
#   bash .claude/skills/maqueta-3d/ejemplos/videojuego-rascacielos/renderizar.sh [carpeta de trabajo]
# Tarda unas 2 horas en la nube (CPU): ~45 min de render de las 30 imágenes, el resto voz, audio y armado.
set -euo pipefail
R="$(cd "$(dirname "$0")/../../../../.." && pwd)"; A="$(cd "$(dirname "$0")" && pwd)"
W="${1:-$HOME/trabajo}"; mkdir -p "$W"/{tex,blend,tomas} "$W/b"
bash "$R/.claude/skills/maqueta-3d/herramientas/preparar-nube.sh" && source ~/.maqueta3d/env.sh
bash "$R/.claude/skills/editar-clips/herramientas/instalar.sh"          # faster-whisper y letras Inter
PY=~/.cache/editar-clips/venv/bin/python; export HF_HUB_DISABLE_XET=1 BILLETE_TEX="$W/tex/billete.png"
python3 "$A/billete.py" "$W/tex/billete.png"                             # billete ficticio
$PY "$A/voz.py" "$W"; $PY "$A/voz.py" "$W/b" --gancho-b                  # voz y tiempos de cada palabra
$MAQUETA_PY "$A/maqueta.py" "$W/blend" "$W/tex/billete.png"              # 30 escenas .blend
$MAQUETA_PY "$A/proyectar.py" "$W/blend" "$W/puntos.json"
cd "$R"
for b in "$W"/blend/*.blend; do n=$(basename "$b" .blend); [ -s "$W/tomas/$n.png" ] && continue
  $MAQUETA_PY .claude/skills/blender-core/scripts/run_in_blender.py --blend "$b" --tool render_batch -- --preset final \
    --engine CYCLES --device CPU --res 1188 2112 --percent 100 --samples 24 --out "$W/tomas/$n" --format PNG
  mv "$W/tomas/${n}0001.png" "$W/tomas/$n.png"; done
ln -sfn "$W/tomas" "$W/b/tomas"; ln -sf "$W/puntos.json" "$W/b/"
$PY "$A/audio.py" "$W"; $PY "$A/audio.py" "$W/b" --gancho-b              # música, efectos y mezcla a −14 LUFS
$PY "$A/armar.py" "$W" "$W/final.mp4"; $PY "$A/armar.py" "$W/b" "$W/gancho_b.mp4" --gancho-b
$PY "$A/portada.py" "$W" "$W/portada.png"
echo "Listo: $W/final.mp4, $W/final.srt, $W/gancho_b.mp4, $W/portada.png"
