#!/usr/bin/env bash
# Junta cuadros en una hoja para revisarlos: hoja.sh <salida.jpg> <png...>
source ~/.maqueta3d/env.sh
out="$1"; shift
args=(); for f in "$@"; do args+=(-i "$f"); done
"$FFMPEG" -loglevel error -y "${args[@]}" -filter_complex "hstack=$#,scale=1800:-1" "$out"
