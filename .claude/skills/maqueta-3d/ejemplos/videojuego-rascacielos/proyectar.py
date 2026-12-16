"""Dónde cae cada cima en la imagen (fracciones de 0 a 1, desde arriba a la izquierda), para poner los rótulos.
Uso: $MAQUETA_PY proyectar.py <carpeta de .blend> <puntos.json>"""
import sys, json, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, __import__("os").path.dirname(__file__))
ALTO = {"265": 2.65e6 * 0.10922 / 1000, "2000": 20e6 * 0.10922 / 1000}
PUNTOS = {"t06a": {"pila265": (-110, 0, ALTO["265"]), "pila2000": (110, 0, ALTO["2000"])}}
out = {}
for toma, pts in PUNTOS.items():
    bpy.ops.wm.open_mainfile(filepath=f"{sys.argv[1]}/{toma}.blend")
    s = bpy.context.scene
    out[toma] = {k: (lambda v: [round(v.x, 4), round(1 - v.y, 4)])(world_to_camera_view(s, s.camera, Vector(p))) for k, p in pts.items()}
json.dump(out, open(sys.argv[2], "w")); print(out)
