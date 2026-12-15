"""Pasa las imágenes de Blender a public/tomas/<toma>.jpg para Remotion.
Usa la versión final si ya está; si no, la de prueba o la mini (agrandada), para poder ver el armado antes.
Uso: $MAQUETA_PY -I scripts/tomas.py"""
import os
import sys

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ORIGEN = os.path.join(RAIZ, "out", "blender")
DESTINO = os.path.join(RAIZ, "public", "tomas")
os.makedirs(DESTINO, exist_ok=True)
ids = sorted({f[:-4] for c in ("final", "prueba", "mini") if os.path.isdir(os.path.join(ORIGEN, c))
              for f in os.listdir(os.path.join(ORIGEN, c)) if f.endswith(".png")})
cuenta = {"final": 0, "prueba": 0, "mini": 0}
for i in ids:
    for c in ("final", "prueba", "mini"):
        src = os.path.join(ORIGEN, c, i + ".png")
        if os.path.exists(src):
            break
    dst = os.path.join(DESTINO, i + ".jpg")
    marca = dst + "." + c
    if os.path.exists(dst) and os.path.exists(marca) and os.path.getmtime(dst) >= os.path.getmtime(src):
        cuenta[c] += 1
        continue
    im = Image.open(src).convert("RGB")
    if im.size != (1188, 2112):
        im = im.resize((1188, 2112), Image.LANCZOS)
    im.save(dst, quality=94, subsampling=0)
    for v in ("final", "prueba", "mini"):
        if os.path.exists(dst + "." + v):
            os.remove(dst + "." + v)
    open(marca, "w").close()
    cuenta[c] += 1
print("tomas:", len(ids), cuenta)
