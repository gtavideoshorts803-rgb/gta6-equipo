"""Hoja de contacto de las tomas, para revisarlas de un vistazo.
Uso: $MAQUETA_PY -I blender/hoja.py <carpeta> <salida.png> [toma,toma,...]"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

carpeta, salida = sys.argv[1], sys.argv[2]
ids = sys.argv[3].split(",") if len(sys.argv) > 3 else sorted(f[:-4] for f in os.listdir(carpeta) if f.endswith(".png"))
ims = [(i, Image.open(os.path.join(carpeta, i + ".png")).convert("RGB")) for i in ids if os.path.exists(os.path.join(carpeta, i + ".png"))]
w = 240
h = int(w * 16 / 9)
cols = min(6, len(ims))
filas = (len(ims) + cols - 1) // cols
hoja = Image.new("RGB", (cols * (w + 6), filas * (h + 26)), (20, 16, 14))
d = ImageDraw.Draw(hoja)
f = ImageFont.truetype(os.path.join(os.path.dirname(__file__), "fuentes", "Baloo2-ExtraBold.ttf"), 18)
for n, (i, im) in enumerate(ims):
    x, y = (n % cols) * (w + 6), (n // cols) * (h + 26)
    hoja.paste(im.resize((w, h)), (x, y + 24))
    d.text((x + 4, y), i, font=f, fill=(243, 230, 207))
hoja.save(salida)
