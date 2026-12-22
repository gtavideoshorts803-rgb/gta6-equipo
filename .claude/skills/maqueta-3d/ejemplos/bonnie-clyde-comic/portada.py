"""Portada: el duelo con las dos parejas y «¿QUIÉN GANA?». Uso: python portada.py <carpeta> <salida.png>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import comic as C
P, OUT = sys.argv[1], sys.argv[2]
f = f"{P}/tomas_comic/duelo.png"
im = (Image.open(f) if os.path.exists(f) else C.filtro(Image.open(f"{P}/tomas/duelo.png"))).convert("RGB").resize((1080, 1920)).convert("RGBA")
BC = C.tarjeta(("clyde", "bonnie"), "BONNIE Y CLYDE", (240, 150, 50), (50, 24, 40), w=470, h=640, giro=-4)
JL = C.tarjeta(("jason", "lucia"), "JASON Y LUCÍA", (245, 70, 150), (40, 18, 70), w=470, h=640, giro=4)
im.alpha_composite(BC, (40, 560)); im.alpha_composite(JL, (540, 760))
vs = C.estrella(520, 430, semilla=3); vs.alpha_composite(C.texto_comic("VS", 200, relleno=C.ROSA), (110, 70))
im.alpha_composite(vs, (280, 900))
for txt, y, tam in (("BONNIE Y CLYDE", 250, 120), ("EN GTA VI", 380, 140)):
    t = C.texto_comic(txt, tam, degradado=((255, 248, 190), (255, 170, 20)))
    im.alpha_composite(t, (540 - t.width // 2, y - t.height // 2))
g = C.globo("¿QUIÉN GANA?", 80, giro=-3); im.alpha_composite(g, (520 - g.width // 2, 1380))
im.convert("RGB").save(OUT); print("portada", OUT)
