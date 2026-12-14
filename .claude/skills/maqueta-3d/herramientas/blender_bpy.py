"""Imita «blender -b [archivo.blend] --python-expr … -P script.py -- args» con el módulo bpy.

Sirve en la nube (Linux sin Blender instalado). La usa blender-nube.sh.
Acepta: -b, --background, --factory-startup, --python-exit-code N,
--python-expr TEXTO (varias), -P/--python SCRIPT, un .blend suelto y «--».
"""
import runpy
import sys
import traceback

args = sys.argv[1:]
blend, pasos, resto, salida = None, [], [], 1
i = 0
while i < len(args):
    a = args[i]
    if a == "--":
        resto = args[i + 1:]
        break
    if a in ("-b", "--background", "--factory-startup", "-noaudio"):
        pass
    elif a == "--python-exit-code":
        salida = int(args[i + 1]); i += 1
    elif a == "--python-expr":
        pasos.append(("expr", args[i + 1])); i += 1
    elif a in ("-P", "--python"):
        pasos.append(("script", args[i + 1])); i += 1
    elif a.endswith(".blend"):
        blend = a
    i += 1

import bpy  # noqa: E402

if blend:
    bpy.ops.wm.open_mainfile(filepath=blend)
try:
    for tipo, valor in pasos:
        if tipo == "expr":
            sys.argv = ["blender", "--"] + resto
            exec(compile(valor, "<python-expr>", "exec"), {"__name__": "__main__"})
        else:
            sys.argv = [valor, "--"] + resto
            runpy.run_path(valor, run_name="__main__")
except SystemExit as e:
    sys.exit(e.code)
except Exception:
    traceback.print_exc()
    sys.exit(salida)
