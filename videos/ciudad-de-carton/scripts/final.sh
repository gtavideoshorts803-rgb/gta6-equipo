#!/usr/bin/env bash
# Video final por partes: cada escena se renderiza aparte (out/partes/escena-XX.mp4) y al final se juntan.
# Si una escena ya existe, no se vuelve a hacer; para rehacerla, bórrala o pásala: final.sh 3 7
# Al juntar: imagen en H.264 (CRF 18 con tope de 12 Mbps, yuv420p, BT.709) y audio normalizado a -14 LUFS y -1 dBTP (dos pasadas de loudnorm).
set -euo pipefail
cd "$(dirname "$0")/.."
source ~/.maqueta3d/env.sh
FFPROBE="${FFPROBE:-ffprobe}"
mkdir -p out/partes

for n in "$@"; do rm -f "out/partes/escena-$(printf %02d "$n").mp4"; done

mapfile -t RANGOS < <(node -e '
const t = require("./src/data/tiempos.json");
for (const e of t.escenas) console.log(`${String(e.id).padStart(2, "0")} ${e.inicio} ${e.inicio + e.duracion - 1}`);
')

for r in "${RANGOS[@]}"; do
  read -r id a b <<<"$r"
  salida="out/partes/escena-$id.mp4"
  [ -f "$salida" ] && continue
  echo "== escena $id (cuadros $a-$b)"
  npx remotion render CiudadDeCarton "$salida.tmp.mp4" --frames="$a-$b" --gl=swangle --concurrency=4 --log=error
  mv "$salida.tmp.mp4" "$salida"
done

# imagen: cada parte se decodifica y se juntan con el filtro concat (sin recomprimir se perdían
# cuadros en las uniones). Sale en yuv420p de rango normal y BT.709, como lo esperan las apps.
vargs=(); vfil=""; k=0
for r in "${RANGOS[@]}"; do read -r id _ _ <<<"$r"; vargs+=(-i "out/partes/escena-$id.mp4"); vfil+="[$k:v]"; k=$((k + 1)); done
"$FFMPEG" -loglevel error -y "${vargs[@]}" \
  -filter_complex "${vfil}concat=n=$k:v=1:a=0,scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -preset medium -crf 18 -maxrate 12M -bufsize 24M -profile:v high -r 30 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv out/partes/imagen.mp4
esperados=$(node -e 'const t = require("./src/data/tiempos.json"); console.log(t.escenas.reduce((s, e) => s + e.duracion, 0))')
salen=$("$FFPROBE" -v error -select_streams v -count_frames -show_entries stream=nb_read_frames -of csv=p=0 out/partes/imagen.mp4 | tr -d ',')
[ "$salen" = "$esperados" ] || { echo "Error: la imagen tiene $salen cuadros y debían ser $esperados"; exit 1; }

# audio: cada parte a wav, recortada a su duración exacta, y luego juntas
args=()
for r in "${RANGOS[@]}"; do
  read -r id a b <<<"$r"
  dur=$(node -e "console.log(($b - $a + 1) / 30)")
  "$FFMPEG" -loglevel error -y -i "out/partes/escena-$id.mp4" -vn -ac 2 -ar 48000 -af "apad" -t "$dur" "out/partes/audio-$id.wav"
  args+=(-i "out/partes/audio-$id.wav")
done
"$FFMPEG" -loglevel error -y "${args[@]}" -filter_complex "concat=n=${#RANGOS[@]}:v=0:a=1" out/partes/audio.wav

# loudnorm en dos pasadas
medida=$("$FFMPEG" -hide_banner -nostats -i out/partes/audio.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
val() { echo "$medida" | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.parse(s)['$1']))"; }
filtro="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(val input_i):measured_TP=$(val input_tp):measured_LRA=$(val input_lra):measured_thresh=$(val input_thresh):offset=$(val target_offset):linear=true"
"$FFMPEG" -loglevel error -y -i out/partes/audio.wav -af "$filtro,aresample=48000" out/partes/audio-norm.wav

"$FFMPEG" -loglevel error -y -i out/partes/imagen.mp4 -i out/partes/audio-norm.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest out/ciudad-de-carton.mp4
echo "LISTO out/ciudad-de-carton.mp4"
