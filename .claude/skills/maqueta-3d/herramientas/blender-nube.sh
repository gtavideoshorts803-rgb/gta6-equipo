#!/usr/bin/env bash
# El «blender» de la nube: pasa todo a blender_bpy.py con el Python que tiene bpy 5.3.
exec "${MAQUETA_PY:?corre primero preparar-nube.sh y source ~/.maqueta3d/env.sh}" "$(dirname "$0")/blender_bpy.py" "$@"
