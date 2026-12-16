"""Pasa las imágenes de Blender a public/tomas/<toma>.jpg para Remotion.
Usa la versión final si ya está; si no, la de prueba o la mini (agrandada), para poder ver el armado antes.
También pasa las tomas animadas (ver abajo).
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

# ---- tomas animadas (blender/animadas.py): cada cuadro a public/anim/<toma>/NNN.jpg, a 1080x1920,
# y src/data/anim.json con cuántos cuadros tiene, a cuántos por segundo y sus efectos de sonido.
import json  # noqa: E402

ORIGEN_A = os.path.join(RAIZ, "out", "anim")
DESTINO_A = os.path.join(RAIZ, "public", "anim")
CALIDADES = ("anim", "anim-mini")
ids_a = sorted({i for c in CALIDADES if os.path.isdir(os.path.join(ORIGEN_A, c))
                for i in os.listdir(os.path.join(ORIGEN_A, c))
                if os.path.exists(os.path.join(ORIGEN_A, c, i, "meta.json"))})
datos = {}
for i in ids_a:
    c = next(c for c in CALIDADES if os.path.exists(os.path.join(ORIGEN_A, c, i, "meta.json")))
    org = os.path.join(ORIGEN_A, c, i)
    meta = json.load(open(os.path.join(org, "meta.json")))
    dst = os.path.join(DESTINO_A, i)
    os.makedirs(dst, exist_ok=True)
    marca = os.path.join(dst, ".calidad")
    previa = open(marca).read().strip() if os.path.exists(marca) else ""
    for k in range(meta["n"]):
        src = os.path.join(org, f"{k:03d}.jpg")
        out = os.path.join(dst, f"{k:03d}.jpg")
        if previa == c and os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
            continue
        im = Image.open(src).convert("RGB")
        if im.size != (1080, 1920):
            im = im.resize((1080, 1920), Image.LANCZOS)
        im.save(out, quality=92)
    for f in os.listdir(dst):  # cuadros que sobran de una versión más larga
        if f.endswith(".jpg") and int(f[:3]) >= meta["n"]:
            os.remove(os.path.join(dst, f))
    open(marca, "w").write(c)
    datos[i] = {"n": meta["n"], "fps": meta["fps"], "eventos": meta["eventos"], "calidad": c}
json.dump(datos, open(os.path.join(RAIZ, "src", "data", "anim.json"), "w"), ensure_ascii=False, indent=1)
print("animadas:", {i: (d["n"], d["calidad"]) for i, d in datos.items()})
