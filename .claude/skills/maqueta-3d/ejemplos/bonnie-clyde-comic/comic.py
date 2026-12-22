"""Piezas del estilo cómic: el filtro (bandas de color, trama de puntos, papel), las viñetas 2D
(cartel de «SE BUSCA», mapa, siluetas de las parejas, íconos de los rounds) y las letras de cómic.
Todo es dibujo propio: siluetas genéricas, sin caras ni arte del juego.
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
BANGERS = os.environ.get("BANGERS", os.path.expanduser("~/bc/letras/Bangers-Regular.ttf"))
TINTA = (20, 8, 26)
PAPEL = (250, 240, 222)
ROSA, AQUA, AMARILLO, VIOLETA, NARANJA = (255, 46, 136), (40, 220, 210), (255, 214, 40), (110, 40, 170), (255, 120, 40)


# ---------------- el filtro ----------------
def trama(h, w, paso, angulo=45.0, dx=0.0):
    """Distancia al centro de la celda de una trama de puntos girada (0 en el centro, ~0.7 en la esquina)."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angulo)
    u = (x * math.cos(a) + y * math.sin(a)) / paso + dx
    v = (-x * math.sin(a) + y * math.cos(a)) / paso
    return np.sqrt((u - np.round(u)) ** 2 + (v - np.round(v)) ** 2)


_TRAMAS = {}


def filtro(im, paso=None, bandas=4, sat=1.22, sepia=0.0):
    """Le da cara de cómic impreso a un render: color en bandas, puntos en las sombras y papel."""
    a = np.asarray(im.convert("RGB"), np.float32) / 255.0
    h, w, _ = a.shape
    paso = paso or max(6, w / 110)
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    m = a.mean(2, keepdims=True)
    a = np.clip(m + (a - m) * sat, 0, 1)
    if sepia:
        s = np.stack([L * 1.05 + .05, L * 0.9 + .02, L * 0.68], 2).clip(0, 1)
        a = a * (1 - sepia) + s * sepia
    # bandas: cada pixel toma la luz de su banda (como tinta plana)
    Lq = (np.floor(L * bandas + 0.35) / bandas).clip(0.06, 1.0)
    a = np.clip(a * (Lq / np.maximum(L, 1e-3))[..., None] ** 0.75, 0, 1)
    # trama de puntos donde hay sombra media
    k = (h, w, round(paso, 2))
    if k not in _TRAMAS:
        _TRAMAS[k] = trama(h, w, paso)
    d = _TRAMAS[k]
    oscuro = np.clip((0.62 - L) / 0.5, 0, 1)
    r = 0.52 * np.sqrt(oscuro)
    puntos = (d < r) & (L > 0.05)
    a[puntos] *= 0.55
    # brillos: puntos claros sobre las luces
    claro = np.clip((L - 0.78) / 0.22, 0, 1)
    d2 = _TRAMAS.setdefault(k + ("b",), trama(h, w, paso * 0.8, 15.0, 0.5))
    a[(d2 < 0.34 * np.sqrt(claro))] = a[(d2 < 0.34 * np.sqrt(claro))] * 0.6 + 0.4
    # papel: grano fino y tono cálido
    rnd = np.random.default_rng(3)
    g = rnd.normal(0, 0.018, (h, w, 1)).astype(np.float32)
    a = np.clip(a * np.array([1.0, 0.985, 0.95], np.float32) + g, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8))


# ---------------- letras y globos ----------------
def letra(tam):
    return ImageFont.truetype(BANGERS, int(tam))


def texto_comic(txt, tam, relleno=AMARILLO, borde=TINTA, grosor=None, sombra=True, giro=0.0, degradado=None):
    """Onomatopeya o título: letra de cómic, contorno grueso y sombra dura."""
    f = letra(tam); g = grosor or max(3, int(tam * 0.09))
    l, t, r, b = f.getbbox(txt, stroke_width=g)
    pad = g * 3
    w, h = r - l + pad * 2 + int(tam * .12), b - t + pad * 2 + int(tam * .12)
    lz = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    o = (pad - l, pad - t)
    if sombra:
        d.text((o[0] + int(tam * .07), o[1] + int(tam * .07)), txt, font=f, fill=borde, stroke_width=g, stroke_fill=borde)
    d.text(o, txt, font=f, fill=borde, stroke_width=g, stroke_fill=borde)
    if degradado:
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).text(o, txt, font=f, fill=255)
        y = np.linspace(0, 1, h)[:, None, None]
        c = np.array(degradado[0], float) * (1 - y) + np.array(degradado[1], float) * y
        capa = Image.fromarray(np.broadcast_to(c, (h, w, 3)).astype(np.uint8)).convert("RGBA"); capa.putalpha(m)
        lz.alpha_composite(capa)
    else:
        d.text(o, txt, font=f, fill=relleno)
    if giro:
        lz = lz.rotate(giro, expand=True, resample=Image.BICUBIC)
    return lz


def estrella(w, h, puntas=14, color=AMARILLO, borde=TINTA, semilla=1, grosor=8):
    """Explosión de cómic (detrás de las onomatopeyas)."""
    rnd = random.Random(semilla)
    lz = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    cx, cy = w / 2, h / 2; pts = []
    for i in range(puntas * 2):
        a = i / (puntas * 2) * math.tau
        r = (0.5 if i % 2 == 0 else 0.33) * rnd.uniform(0.85, 1.0)
        pts.append((cx + math.cos(a) * r * w, cy + math.sin(a) * r * h))
    d.polygon(pts, fill=borde)
    pts2 = [(cx + (x - cx) * 0.9, cy + (y - cy) * 0.9) for x, y in pts]
    d.polygon(pts2, fill=color)
    return lz


def caja(txt, tam=54, fondo=AMARILLO, color=TINTA, giro=-2.0, ancho_max=None):
    """Cuadro de narración (rectángulo amarillo con borde negro)."""
    f = letra(tam)
    l, t, r, b = f.getbbox(txt)
    px, py, g = int(tam * .45), int(tam * .25), max(4, int(tam * .09))
    w, h = r - l + px * 2, b - t + py * 2
    lz = Image.new("RGBA", (w + g * 3, h + g * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    d.rectangle([g * 2, g * 2, w + g * 2, h + g * 2], fill=TINTA)
    d.rectangle([0, 0, w, h], fill=TINTA); d.rectangle([g, g, w - g, h - g], fill=fondo)
    d.text((px - l, py - t), txt, font=f, fill=color)
    return lz.rotate(giro, expand=True, resample=Image.BICUBIC) if giro else lz


def globo(txt, tam=70, fondo=(255, 255, 255), cola="abajo", giro=0.0):
    """Globo de diálogo con colita."""
    f = letra(tam)
    l, t, r, b = f.getbbox(txt)
    w, h = int((r - l) * 1.35 + tam), int((b - t) * 1.9 + tam * .5)
    g = max(5, int(tam * .09)); ch = int(tam * .9)
    lz = Image.new("RGBA", (w + g * 2, h + ch + g * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    x0, y0, x1, y1 = g, g, w + g, h + g
    cola_pts = [(x0 + w * .3, y1 - h * .2), (x0 + w * .22, y1 + ch), (x0 + w * .48, y1 - h * .1)]
    d.ellipse([x0 - g, y0 - g, x1 + g, y1 + g], fill=TINTA); d.polygon([(x + (-g if i == 1 else 0), y + (g if i == 1 else 0)) for i, (x, y) in enumerate(cola_pts)], fill=TINTA)
    d.ellipse([x0, y0, x1, y1], fill=fondo); d.polygon(cola_pts, fill=fondo)
    d.text(((x0 + x1) / 2 - (r - l) / 2 - l, (y0 + y1) / 2 - (b - t) / 2 - t), txt, font=f, fill=TINTA)
    return lz.rotate(giro, expand=True, resample=Image.BICUBIC) if giro else lz


# ---------------- siluetas (personajes genéricos, sin caras) ----------------
def silueta(tipo, alto=900, color=(40, 20, 60)):
    """Busto en silueta: «clyde» (sombrero de ala), «bonnie» (boina y melena), «jason» (pelo corto, barba),
    «lucia» (pelo largo y aretes). Solo la forma: es un dibujo genérico."""
    w = int(alto * 0.8)
    lz = Image.new("RGBA", (w, alto), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    cx = w / 2; cab = alto * 0.17; cy = alto * 0.36
    hom = [(cx - w * .48, alto), (cx - w * .44, alto * .74), (cx - w * .2, alto * .62), (cx + w * .2, alto * .62),
           (cx + w * .44, alto * .74), (cx + w * .48, alto)]
    d.polygon(hom, fill=color)
    d.rectangle([cx - cab * .42, cy + cab * .6, cx + cab * .42, alto * .66], fill=color)   # cuello
    if tipo == "lucia":
        d.ellipse([cx - cab * 1.25, cy - cab * 1.05, cx + cab * 1.25, cy + cab * 1.5], fill=color)   # pelo largo
        d.polygon([(cx - cab * 1.2, cy + cab * .3), (cx - cab * 1.5, alto * .7), (cx - cab * .4, alto * .66)], fill=color)
        d.polygon([(cx + cab * 1.2, cy + cab * .3), (cx + cab * 1.5, alto * .7), (cx + cab * .4, alto * .66)], fill=color)
    if tipo == "bonnie":
        d.ellipse([cx - cab * 1.15, cy - cab * .9, cx + cab * 1.15, cy + cab * 1.0], fill=color)     # melena corta
    d.ellipse([cx - cab * .85, cy - cab, cx + cab * .85, cy + cab * 1.05], fill=color)               # cabeza
    if tipo == "clyde":   # sombrero de ala
        d.ellipse([cx - cab * 1.6, cy - cab * .78, cx + cab * 1.6, cy - cab * .3], fill=color)
        d.rounded_rectangle([cx - cab * .9, cy - cab * 1.6, cx + cab * .9, cy - cab * .5], radius=int(cab * .3), fill=color)
        d.polygon([(cx - cab * .7, cy + cab * .3), (cx + cab * .7, cy + cab * .3), (cx, cy + cab * .05)], fill=color)
        d.polygon([(cx - w * .2, alto * .62), (cx, alto * .8), (cx + w * .2, alto * .62)], fill=tuple(min(255, c + 60) for c in color))   # solapas
    if tipo == "bonnie":  # boina ladeada
        d.ellipse([cx - cab * 1.25, cy - cab * 1.35, cx + cab * .95, cy - cab * .55], fill=color)
    if tipo == "jason":
        d.chord([cx - cab * .95, cy - cab * 1.12, cx + cab * .95, cy + cab * .3], 180, 360, fill=color)   # pelo corto
        d.ellipse([cx - cab * .8, cy + cab * .1, cx + cab * .8, cy + cab * 1.2], fill=color)               # barba
    # contorno de tinta y brillo de borde (luz de contorno de color)
    a = lz.getchannel("A")
    borde = a.filter(ImageFilter.MaxFilter(9))
    out = Image.new("RGBA", lz.size, TINTA + (0,)); out.putalpha(borde)
    out.alpha_composite(lz)
    return out


def tarjeta(tipos, titulo, color_fondo, color_sil, w=560, h=760, giro=0.0, nombre_color=AMARILLO):
    """Viñeta-retrato de una pareja: fondo de color con rayos, dos siluetas y su nombre abajo."""
    lz = Image.new("RGBA", (w, h), TINTA + (255,)); d = ImageDraw.Draw(lz)
    g = 12
    fondo = Image.new("RGB", (w - g * 2, h - g * 2), color_fondo); df = ImageDraw.Draw(fondo)
    cx, cy = fondo.width / 2, fondo.height * .4
    for i in range(24):   # rayos
        if i % 2:
            continue
        a0, a1 = i / 24 * math.tau, (i + 1) / 24 * math.tau
        df.polygon([(cx, cy), (cx + math.cos(a0) * 2000, cy + math.sin(a0) * 2000), (cx + math.cos(a1) * 2000, cy + math.sin(a1) * 2000)],
                   fill=tuple(min(255, int(c * 1.18 + 12)) for c in color_fondo))
    fondo = filtro(fondo, paso=9)
    lz.paste(fondo, (g, g))
    s1 = silueta(tipos[0], int(h * .78), color_sil); s2 = silueta(tipos[1], int(h * .72), color_sil)
    lz.alpha_composite(s2, (int(w * .42), h - s2.height - g))
    lz.alpha_composite(s1, (int(w * -.08), h - s1.height - g))
    c = caja(titulo, int(h * .075), fondo=nombre_color, giro=0)
    lz.alpha_composite(c, (int(w / 2 - c.width / 2), int(h - c.height - g * 2.2)))
    return lz.rotate(giro, expand=True, resample=Image.BICUBIC) if giro else lz


# ---------------- viñetas de página completa ----------------
def fondo_rayos(W, H, c1, c2, centro=(.5, .45), n=36):
    im = Image.new("RGB", (W, H), c1); d = ImageDraw.Draw(im)
    cx, cy = W * centro[0], H * centro[1]
    for i in range(0, n, 2):
        a0, a1 = i / n * math.tau, (i + 1) / n * math.tau
        d.polygon([(cx, cy), (cx + math.cos(a0) * 4000, cy + math.sin(a0) * 4000), (cx + math.cos(a1) * 4000, cy + math.sin(a1) * 4000)], fill=c2)
    return im


def cartel_se_busca(W=1080, H=1920):
    """Cartel viejo de «SE BUSCA» con las dos siluetas (dibujo propio)."""
    im = fondo_rayos(W, H, (120, 30, 70), (150, 40, 90))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 150, 300, 930, 1420
    d.rectangle([x0 + 18, y0 + 18, x1 + 18, y1 + 18], fill=TINTA)
    papel = Image.new("RGB", (x1 - x0, y1 - y0), (236, 214, 170)); dp = ImageDraw.Draw(papel)
    rnd = random.Random(2)
    for _ in range(60):   # manchas del papel viejo
        x, y, r = rnd.randrange(papel.width), rnd.randrange(papel.height), rnd.randrange(20, 90)
        dp.ellipse([x - r, y - r, x + r, y + r], fill=(222, 196, 150))
    t = letra(150); dp.text((papel.width / 2, 120), "SE BUSCA", font=t, fill=TINTA, anchor="mm")
    dp.text((papel.width / 2, 225), "VIVOS O MUERTOS", font=letra(56), fill=(120, 20, 30), anchor="mm")
    marco = (70, 300, papel.width - 70, 820)
    dp.rectangle(marco, fill=TINTA); dp.rectangle([marco[0] + 10, marco[1] + 10, marco[2] - 10, marco[3] - 10], fill=(205, 180, 140))
    s1, s2 = silueta("clyde", 460, (60, 40, 40)), silueta("bonnie", 420, (60, 40, 40))
    papel = papel.convert("RGBA")
    papel.alpha_composite(s1, (int(marco[0] + 20), int(marco[3] - s1.height - 10)))
    papel.alpha_composite(s2, (int(marco[2] - s2.width - 20), int(marco[3] - s2.height - 10)))
    dp = ImageDraw.Draw(papel)
    dp.text((papel.width / 2, 900), "BONNIE PARKER Y CLYDE BARROW", font=letra(54), fill=TINTA, anchor="mm")
    for k in range(4):
        dp.rectangle([90, 960 + k * 34, papel.width - 90 - (k % 2) * 120, 974 + k * 34], fill=(170, 140, 110))
    papel = filtro(papel.convert("RGB"), paso=8, sat=1.0, sepia=0.4)
    im.paste(papel.rotate(-2, expand=True, resample=Image.BICUBIC, fillcolor=(120, 30, 70)), (x0 - 10, y0 - 10))
    return filtro(im, paso=10)


def mapa(W=1080, H=1920, marca=(.3, .3)):
    """Mapa de cómic, inventado: una costa, una brújula y la marca al noroeste (no es el mapa del juego)."""
    im = Image.new("RGB", (W, H), (70, 170, 200)); d = ImageDraw.Draw(im)
    for k in range(0, H, 46):   # olas
        for x in range(-40, W, 120):
            d.arc([x + (k % 92), k, x + 60 + (k % 92), k + 30], 200, 340, fill=(110, 200, 225), width=4)
    rnd = random.Random(8)
    pts = []
    for i in range(40):   # una península genérica
        a = i / 40 * math.tau
        r = 360 + rnd.uniform(-40, 40) + (140 if 2.4 < a < 4.2 else 0) - (120 if 5.0 < a < 5.8 else 0)
        pts.append((W * .5 + math.cos(a) * r * 1.0, H * .48 + math.sin(a) * r * 1.6))
    d.polygon([(x + 14, y + 14) for x, y in pts], fill=TINTA)
    d.polygon(pts, fill=(240, 205, 130), outline=TINTA, width=10)
    for _ in range(6):   # manchas de terreno
        x, y = rnd.uniform(W * .3, W * .7), rnd.uniform(H * .25, H * .7)
        r = rnd.uniform(50, 120)
        d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=(200, 165, 100))
    mx, my = W * marca[0] + 60, H * marca[1] + 120
    d.line([(W * .55, H * .62), (mx, my)], fill=ROSA, width=14)
    d.ellipse([mx - 60, my - 60, mx + 60, my + 60], fill=TINTA); d.ellipse([mx - 48, my - 48, mx + 48, my + 48], fill=ROSA)
    d.ellipse([mx - 18, my - 18, mx + 18, my + 18], fill=(255, 255, 255))
    # brújula
    bx, by = W * .78, H * .74
    d.ellipse([bx - 95, by - 95, bx + 95, by + 95], fill=PAPEL, outline=TINTA, width=8)
    d.polygon([(bx, by - 85), (bx - 22, by), (bx + 22, by)], fill=ROSA, outline=TINTA)
    d.polygon([(bx, by + 85), (bx - 22, by), (bx + 22, by)], fill=PAPEL, outline=TINTA)
    d.text((bx, by - 125), "N", font=letra(64), fill=TINTA, anchor="mm")
    return filtro(im, paso=10), (mx / W, my / H)


def icono_banco(tam=420):
    lz = Image.new("RGBA", (tam, tam), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    c = (235, 228, 210); g = 10
    d.polygon([(tam * .08, tam * .32), (tam * .5, tam * .06), (tam * .92, tam * .32)], fill=c, outline=TINTA, width=g)
    for k in range(4):
        x = tam * (.18 + k * .2)
        d.rectangle([x, tam * .36, x + tam * .1, tam * .8], fill=c, outline=TINTA, width=g)
    d.rectangle([tam * .06, tam * .8, tam * .94, tam * .92], fill=c, outline=TINTA, width=g)
    d.text((tam * .5, tam * .22), "$", font=letra(tam * .16), fill=TINTA, anchor="mm")
    return lz


def icono_bomba(tam=420):
    """Bomba de gasolina antigua."""
    lz = Image.new("RGBA", (tam, tam), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    g = 10
    d.rounded_rectangle([tam * .25, tam * .22, tam * .65, tam * .92], radius=30, fill=(230, 50, 50), outline=TINTA, width=g)
    d.ellipse([tam * .27, tam * .02, tam * .63, tam * .3], fill=(255, 240, 200), outline=TINTA, width=g)
    d.rectangle([tam * .32, tam * .4, tam * .58, tam * .58], fill=(255, 240, 200), outline=TINTA, width=g)
    d.line([(tam * .65, tam * .5), (tam * .85, tam * .55), (tam * .85, tam * .85)], fill=TINTA, width=g * 2)
    return lz


def icono_corazon(tam=420, color=ROSA):
    lz = Image.new("RGBA", (tam, tam), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    pts = []
    for i in range(80):
        t = i / 80 * math.tau
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((tam / 2 + x * tam / 36, tam * .46 - y * tam / 36))
    d.polygon([(x + 12, y + 12) for x, y in pts], fill=TINTA)
    d.polygon(pts, fill=color, outline=TINTA, width=10)
    d.ellipse([tam * .3, tam * .25, tam * .4, tam * .33], fill=(255, 220, 235))
    return lz


def icono_volante(tam=420):
    lz = Image.new("RGBA", (tam, tam), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    d.ellipse([tam * .08, tam * .08, tam * .92, tam * .92], outline=TINTA, width=48)
    d.ellipse([tam * .1, tam * .1, tam * .9, tam * .9], outline=(200, 200, 215), width=30)
    for a in (90, 210, 330):
        r = math.radians(a)
        d.line([(tam / 2, tam / 2), (tam / 2 + math.cos(r) * tam * .38, tam / 2 + math.sin(r) * tam * .38)], fill=TINTA, width=30)
    d.ellipse([tam * .38, tam * .38, tam * .62, tam * .62], fill=ROSA, outline=TINTA, width=10)
    return lz


def icono_mano_seguir(tam=300):
    """Botón de seguir (genérico, sin logo de ninguna app)."""
    lz = Image.new("RGBA", (tam * 2, tam), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    d.rounded_rectangle([10, 10, tam * 2 - 10, tam - 10], radius=tam // 2 - 10, fill=TINTA)
    d.rounded_rectangle([0, 0, tam * 2 - 20, tam - 20], radius=tam // 2 - 10, fill=ROSA, outline=TINTA, width=10)
    d.text((tam - 10, tam / 2 - 10), "+ SEGUIR", font=letra(tam * .42), fill=(255, 255, 255), anchor="mm",
           stroke_width=6, stroke_fill=TINTA)
    return lz


def lineas_velocidad(W, H, centro=(.5, .45), n=90, color=(255, 255, 255), semilla=1):
    """Líneas de acción radiales (capa transparente)."""
    rnd = random.Random(semilla)
    lz = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    cx, cy = W * centro[0], H * centro[1]
    for _ in range(n):
        a = rnd.uniform(0, math.tau); r0 = rnd.uniform(.32, .45) * W
        w = rnd.uniform(.01, .03)
        d.polygon([(cx + math.cos(a - w) * 2200, cy + math.sin(a - w) * 2200), (cx + math.cos(a + w) * 2200, cy + math.sin(a + w) * 2200),
                   (cx + math.cos(a) * r0, cy + math.sin(a) * r0)], fill=color + (200,))
    return lz
