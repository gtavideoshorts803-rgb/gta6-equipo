"""Portada 1080×1920: el control cae junto a la torre, con «¿MÁS CARO QUE ESTO?».
Uso: python portada.py <carpeta de trabajo> <portada.png>"""
import sys
P, OUT = sys.argv[1], sys.argv[2]
sys.argv = ["armar.py", P, "/tmp/x.mp4"]
import armar as A
from PIL import ImageEnhance
im = A.encuadre(A.toma("t01a"), 1.3, .45, .47)
im = ImageEnhance.Contrast(im).enhance(1.08).convert("RGBA")
A.Vineta().dibujar(im, 0)
A.pegar(im, A.sprite("¿MÁS CARO", 150, grad=A.AMARILLO), 540, 470)
A.pegar(im, A.sprite("QUE ESTO?", 150, grad=A.AMARILLO), 540, 640)
A.pegar(im, A.sprite("$2,000 M", 120, grad=A.DORADO), 540, 1250)
A.pegar(im, A.sprite("COSTO ESTIMADO", 44, A.LETRA_MEDIA), 540, 1345)
im.convert("RGB").save(OUT)
print("listo", OUT, im.size)
