"""Billete de diseño ficticio (no copia de ningún billete real): dorado y menta, «100», emblema de torre."""
import sys
from PIL import Image, ImageDraw, ImageFont
W, H = 1024, 436
im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
for x in range(W):   # degradado menta → dorado → menta
    u = abs(x / W - .5) * 2
    c = tuple(int(a * (1 - u) + b * u) for a, b in zip((236, 196, 92), (150, 205, 170)))
    d.line([(x, 0), (x, H)], fill=c)
for i in range(0, W + H, 14):   # guilloché simple
    d.line([(i, 0), (i - H, H)], fill=(214, 172, 80), width=1)
d.rectangle([14, 14, W - 15, H - 15], outline=(120, 82, 30), width=8)
d.rectangle([34, 34, W - 35, H - 35], outline=(170, 120, 45), width=3)
cx, cy = W // 2, H // 2
d.ellipse([cx - 130, cy - 130, cx + 130, cy + 130], fill=(250, 228, 160), outline=(120, 82, 30), width=6)
d.polygon([(cx, cy - 105), (cx + 22, cy + 95), (cx - 22, cy + 95)], fill=(120, 82, 30))   # torre estilizada
d.rectangle([cx - 60, cy + 95, cx + 60, cy + 104], fill=(120, 82, 30))
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 120)
for x, y in ((60, 40), (W - 290, H - 175)):
    d.text((x, y), "100", font=f, fill=(110, 74, 24))
im.save(sys.argv[1])
