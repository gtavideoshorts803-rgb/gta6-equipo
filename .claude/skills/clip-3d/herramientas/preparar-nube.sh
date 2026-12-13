#!/usr/bin/env bash
# Deja listo el kit «diorama-animal» en una sesión de la nube (Linux). Un solo comando, salida corta.
# Uso: source .claude/skills/clip-3d/herramientas/preparar-nube.sh
# Se puede correr varias veces: lo que ya está, lo salta.
SK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CASA="${CLIP3D_CASA:-$HOME/.clip3d}"; mkdir -p "$CASA"
log="$CASA/preparar.log"; : > "$log"
paso(){ echo "· $1"; }
if [ ! -x "$CASA/venv311/bin/python" ]; then
  paso "Python 3.11 y Blender (bpy)…"
  uv venv -q -p 3.11 "$CASA/venv311" >>"$log" 2>&1
fi
if ! "$CASA/venv311/bin/python" -c "import bpy,skia,cv2,faster_whisper,numpy; assert numpy.__version__<'2'" 2>/dev/null; then
  paso "Paquetes de Python…"
  VIRTUAL_ENV="$CASA/venv311" uv pip install -q "bpy>=4.2,<5" skia-python "numpy<2" "opencv-python-headless<4.11" scipy soundfile uharfbuzz imageio-ffmpeg faster-whisper >>"$log" 2>&1 || { echo "Falló pip: $log"; return 1 2>/dev/null || exit 1; }
fi
# Kokoro va aparte: pide numpy 2 y bpy pide numpy menor a 2.
if ! "$CASA/venvvoz/bin/python" -c "import kokoro_onnx,soundfile" 2>/dev/null; then
  paso "Voz (Kokoro)…"
  uv venv -q -p 3.11 "$CASA/venvvoz" >>"$log" 2>&1
  VIRTUAL_ENV="$CASA/venvvoz" uv pip install -q "kokoro-onnx>=0.4" soundfile >>"$log" 2>&1 || echo "Falló Kokoro: $log"
fi
if ! dpkg -s libegl1 libegl-mesa0 espeak-ng >/dev/null 2>&1; then
  paso "Librerías del sistema…"
  (apt-get update -qq && apt-get install -y -qq libegl1 libegl-mesa0 espeak-ng) >>"$log" 2>&1 || echo "Aviso: apt falló, ver $log"
fi
M="$CASA/kokoro"; mkdir -p "$M"
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$M/$f" ] || { paso "Modelo de voz $f…"; curl -sSfL -o "$M/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f" >>"$log" 2>&1 || echo "Falló $f"; }
done
chmod +x "$SK/herramientas/blender-nube.sh"
export PY="$CASA/venv311/bin/python" VOZPY="$CASA/venvvoz/bin/python" BLENDER="$SK/herramientas/blender-nube.sh" KIT="$SK/kit/diorama-animal" KIT_MOTOR="$SK/kit/diorama-animal/motor" KOKORO="$M" HF_HUB_DISABLE_XET=1
mkdir -p "$HOME/.claude/skills"; ln -sfn "$KIT" "$HOME/.claude/skills/diorama-animal"
printf 'export PY=%q VOZPY=%q BLENDER=%q KIT=%q KIT_MOTOR=%q KOKORO=%q HF_HUB_DISABLE_XET=1\n' "$PY" "$VOZPY" "$BLENDER" "$KIT" "$KIT_MOTOR" "$KOKORO" > "$CASA/env.sh"
echo "LISTO. Variables en: source $CASA/env.sh"
