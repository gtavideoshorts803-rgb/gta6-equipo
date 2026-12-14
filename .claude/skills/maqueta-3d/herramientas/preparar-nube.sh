#!/usr/bin/env bash
# Deja lista la «Maqueta 3D» en una sesión de la nube (Linux): Blender 5.3 como módulo, voz y ffmpeg.
# Uso: bash .claude/skills/maqueta-3d/herramientas/preparar-nube.sh && source ~/.maqueta3d/env.sh
# Se puede correr varias veces: lo que ya está, lo salta.
H="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CASA="${MAQUETA_CASA:-$HOME/.maqueta3d}"; mkdir -p "$CASA"
log="$CASA/preparar.log"; : > "$log"
paso(){ echo "· $1"; }
command -v uv >/dev/null || pip install -q uv >>"$log" 2>&1
if [ ! -x "$CASA/venv313/bin/python" ]; then
  paso "Python 3.13…"
  uv venv -q -p 3.13 "$CASA/venv313" >>"$log" 2>&1
fi
if ! "$CASA/venv313/bin/python" -c "import bpy,numpy,soundfile,imageio_ffmpeg,kokoro_onnx; assert bpy.app.version>=(5,2,0)" 2>/dev/null; then
  paso "Blender 5.3 (bpy) y paquetes…"
  VIRTUAL_ENV="$CASA/venv313" uv pip install -q "bpy==5.3.1" numpy soundfile imageio-ffmpeg kokoro-onnx >>"$log" 2>&1 || { echo "Falló pip: $log"; exit 1; }
fi
if ! dpkg -s libegl1 libegl-mesa0 espeak-ng >/dev/null 2>&1; then
  paso "Librerías del sistema…"
  (apt-get update -qq && apt-get install -y -qq libegl1 libegl-mesa0 espeak-ng) >>"$log" 2>&1 || echo "Aviso: apt falló, ver $log"
fi
M="${KOKORO:-$HOME/.clip3d/kokoro}"; [ -s "$M/voices-v1.0.bin" ] || M="$CASA/kokoro"; mkdir -p "$M"
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$M/$f" ] || { paso "Modelo de voz $f…"; curl -sSfL -o "$M/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f" >>"$log" 2>&1 || echo "Falló $f"; }
done
chmod +x "$H/blender-nube.sh"
FF="$("$CASA/venv313/bin/python" -c 'import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')"
printf 'export MAQUETA_PY=%q BLENDER_EXE=%q KOKORO=%q FFMPEG=%q\n' "$CASA/venv313/bin/python" "$H/blender-nube.sh" "$M" "$FF" > "$CASA/env.sh"
. "$CASA/env.sh"
"$BLENDER_EXE" -b --python-expr "import bpy;print('Blender', bpy.app.version_string)" 2>/dev/null | grep -q Blender || { echo "Blender no arrancó: $log"; exit 1; }
echo "LISTO. Variables en: source $CASA/env.sh"
