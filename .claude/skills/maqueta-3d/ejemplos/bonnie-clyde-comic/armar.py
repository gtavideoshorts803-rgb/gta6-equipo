"""Arma el video «Bonnie y Clyde en GTA VI» en estilo cómic: renders de Blender con filtro de cómic,
viñetas dibujadas en código, letreros que entran de golpe, subtítulos «Texto» y la mezcla de audio.

Uso: python armar.py <carpeta de trabajo> <salida.mp4> [--borrador] [--hasta SEG]
La carpeta tiene tomas/<escena>.png (de escenas.py), voz.wav, tiempos.json y mezcla.wav (de audio.py).
"""
import sys, os, json, math, re, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "../../../editar-clips/herramientas"))
from comun import normal  # noqa: E402
from lineas import CIFRAS  # noqa: E402

args = sys.argv[1:]
P, SALIDA = args[0], args[1]
BORRADOR = "--borrador" in args
HASTA = float(args[args.index("--hasta") + 1]) if "--hasta" in args else None
W, H, FPS = (540, 960, 30) if BORRADOR else (1080, 1920, 30)
K = W / 1080.0
TIEMPOS = json.load(open(f"{P}/tiempos.json"))
FR = TIEMPOS["frases"]
LETRA_NEGRA = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
LETRA_FINA = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
LETRA_MEDIA = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
DORADO = ((255, 236, 160), (255, 176, 20))      # cifras (degradado más fuerte en las puntas)
AMARILLO = ((255, 246, 176), (255, 190, 0))     # palabra clave («Texto»)


# ---------------- tiempos de la voz ----------------
def frase(sub):
    for f in FR:
        if f["texto"].startswith(sub):
            return f
    raise KeyError(sub)


def T(sub, palabra=None, fin=False):
    """Segundo en que empieza (o termina) una palabra de la frase que empieza con `sub`."""
    f = frase(sub)
    if palabra is None:
        return f["fin"] if fin else f["ini"]
    for p in f["palabras"]:
        if normal(p["w"]).startswith(normal(palabra)):
            return p["fin"] if fin else p["ini"]
    raise KeyError(palabra)


FIN_VOZ = FR[-1]["fin"]
FIN = FIN_VOZ + 0.5
if HASTA:
    FIN = min(FIN, HASTA)
NF = int(round(FIN * FPS))


# ---------------- imágenes ----------------
CACHE = {}


def toma(nombre, gris=False):
    k = (nombre, gris)
    if k not in CACHE:
        im = imagen(nombre)
        if BORRADOR:
            im = im.resize((im.width // 2, im.height // 2), Image.BILINEAR)
        if gris:
            im = ImageEnhance.Color(im).enhance(0.18)
            im = ImageEnhance.Brightness(im).enhance(0.8)
        CACHE[k] = im
    return CACHE[k]


def suave(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def encuadre(im, z, cx, cy):
    """Recorta la imagen (más grande que el cuadro) con zoom z y centro (cx, cy) en fracciones."""
    base = min(im.width / W, im.height / H) / 1.0
    cw, ch = W * base / z, H * base / z
    x0 = min(max(cx * im.width - cw / 2, 0), im.width - cw)
    y0 = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


class Plano:
    def __init__(self, t0, t1, img, z=(1.0, 1.1), c0=(.5, .5), c1=None, gris=False, temblor=None,
                 cae=None, desde_negro=0.0, mezcla=None, curva="suave"):
        self.t0, self.t1, self.img, self.z, self.c0, self.c1 = t0, t1, img, z, c0, c1 or c0
        self.gris, self.temblor, self.cae, self.desde_negro, self.mezcla, self.curva = gris, temblor, cae, desde_negro, mezcla, curva

    def cuadro(self, t):
        u = (t - self.t0) / max(self.t1 - self.t0, 1e-3)
        v = suave(u) if self.curva == "suave" else (u if self.curva == "lineal" else 1 - (1 - u) ** 2.2)
        z = self.z[0] + (self.z[1] - self.z[0]) * v
        cx = self.c0[0] + (self.c1[0] - self.c0[0]) * v
        cy = self.c0[1] + (self.c1[1] - self.c0[1]) * v
        if self.cae:   # el objeto cae desde arriba y rebota (se mueve el encuadre)
            t_imp, alto = self.cae
            if t < t_imp:
                cy += alto * (1 - ((t - self.t0) / max(t_imp - self.t0, 1e-3)) ** 2)
        if self.temblor:
            t_imp, fuerza = self.temblor
            if t >= t_imp:
                a = fuerza * math.exp(-(t - t_imp) * 5.5)
                cx += a * math.sin(t * 91.0) * 0.012
                cy += a * math.sin(t * 73.0 + 1.3) * 0.012
        im = encuadre(toma(self.img, self.gris), z, cx, cy)
        if self.mezcla:   # se funde con otra imagen (por ejemplo, la ciudad que se apaga)
            otra, ta, tb = self.mezcla
            a = suave((t - ta) / max(tb - ta, 1e-3))
            if a > 0:
                im = Image.blend(im, encuadre(toma(otra), z, cx, cy), a)
        if self.desde_negro and t - self.t0 < self.desde_negro:
            im = ImageEnhance.Brightness(im).enhance((t - self.t0) / self.desde_negro)
        return im


# ---------------- sprites de texto ----------------
def degradado(w, h, centro, puntas):
    x = np.abs(np.linspace(-1, 1, w)) ** 1.6
    c = np.array(centro, float)[None, :] * (1 - x[:, None]) + np.array(puntas, float)[None, :] * x[:, None]
    y = np.linspace(0, 1, h)[:, None, None]
    img = c[None, :, :] * (1 - 0.12 * y)
    return Image.fromarray(np.concatenate([img, np.full((h, w, 1), 255.0)], 2).clip(0, 255).astype(np.uint8), "RGBA")


def sprite(txt, tam, letra=LETRA_NEGRA, grad=None, color=(255, 255, 255), contorno=0.07, sombra=0.8):
    """Texto con contorno oscuro y sombra suave alrededor (estilo «Texto»)."""
    f = ImageFont.truetype(letra, max(8, int(tam * K)))
    sw = max(1, int(tam * K * contorno))
    pad = int(tam * K * 0.35) + sw
    l, t, r, b = f.getbbox(txt, stroke_width=sw)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    mt = Image.new("L", (w, h), 0); ImageDraw.Draw(mt).text((pad - l, pad - t), txt, font=f, fill=255)
    ms = Image.new("L", (w, h), 0); ImageDraw.Draw(ms).text((pad - l, pad - t), txt, font=f, fill=255, stroke_width=sw)
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if sombra:
        sm = ms.filter(ImageFilter.GaussianBlur(max(2, tam * K * 0.12))).point(lambda v: int(v * sombra))
        negra = Image.new("RGBA", (w, h), (0, 0, 0, 0)); negra.putalpha(sm)
        capa.alpha_composite(negra, dest=(0, int(tam * K * 0.04)), source=(0, 0, w, h - int(tam * K * 0.04)))
    borde = Image.new("RGBA", (w, h), (18, 10, 24, 0)); borde.putalpha(ms); capa.alpha_composite(borde)
    rel = degradado(w, h, *grad) if grad else Image.new("RGBA", (w, h), color + (255,))
    rel.putalpha(mt); capa.alpha_composite(rel)
    return capa


def pegar(lienzo, spr, cx, cy, alfa=1.0, escala=1.0):
    if escala != 1.0:
        spr = spr.resize((max(1, int(spr.width * escala)), max(1, int(spr.height * escala))), Image.BILINEAR)
    if alfa < 1.0:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v, a=alfa: int(v * a)))
    lienzo.alpha_composite(spr, dest=(int(cx - spr.width / 2), int(cy - spr.height / 2)))


REBOTE = [(0.0, -1.0), (0.55, 0.16), (0.78, -0.05), (1.0, 0.0)]


def rebote(u):
    if u <= 0:
        return -1.0
    if u >= 1:
        return 0.0
    for (u0, v0), (u1, v1) in zip(REBOTE, REBOTE[1:]):
        if u <= u1:
            s = suave((u - u0) / (u1 - u0))
            return v0 + (v1 - v0) * s
    return 0.0


# ---------------- subtítulos: palabra por palabra, máximo 4 en pantalla ----------------
def fichas():
    """Palabras de la voz, con las cifras juntas («ochocientos veintiocho metros» → «828 m»)."""
    tabla = sorted([(c.split(), d) for c, d in CIFRAS], key=lambda x: -len(x[0]))
    out = []
    for fi, f in enumerate(FR):
        ps = f["palabras"]; i = 0
        while i < len(ps):
            hecho = False
            for pat, disp in tabla:
                n = len(pat)
                if [normal(p["w"]) for p in ps[i:i + n]] == pat:
                    fin_punt = re.search(r"[.,;:…?!]+$", ps[i + n - 1]["w"])
                    out.append({"w": disp, "ini": ps[i]["ini"], "fin": ps[i + n - 1]["fin"], "cifra": True,
                                "frase": fi, "corte": bool(fin_punt)})
                    i += n; hecho = True; break
            if not hecho:
                w = ps[i]["w"]
                out.append({"w": re.sub(r"[.,;:…]+$", "", w).strip("¿?¡!"), "ini": ps[i]["ini"], "fin": ps[i]["fin"],
                            "cifra": bool(re.search(r"\d", w)), "frase": fi, "corte": bool(re.search(r"[.,;:…?!]$", w))})
                i += 1
    return out


def tarjetas(ocultas):
    fs = [f for f in fichas() if f["w"]]
    grupos, g = [], []
    for f in fs:
        if g and (len(g) == 4 or f["frase"] != g[-1]["frase"] or g[-1]["corte"] and len(g) >= 2
                  or f["cifra"] and any(x["cifra"] for x in g)):
            grupos.append(g); g = []
        g.append(f)
    if g:
        grupos.append(g)
    out = []
    for j, g in enumerate(grupos):
        ini = g[0]["ini"] - 0.06
        sig = grupos[j + 1][0]["ini"] - 0.08 if j + 1 < len(grupos) else FIN_VOZ + 0.25
        fin = min(sig, g[-1]["fin"] + 0.5, FIN - 0.35)
        # una cifra que ya está en pantalla (contador, rótulo) no se repite en el subtítulo
        g = [x for x in g if not any(a <= x["ini"] <= b and x["w"] in s for a, b, s in ocultas)]
        if not g:
            continue
        cifras = [i for i, x in enumerate(g) if x["cifra"]]
        k = cifras[0] if cifras else max(range(len(g)), key=lambda i: len(normal(g[i]["w"])))
        out.append({"ini": ini, "fin": fin, "pal": g, "k": k})
    return out


class Subtitulos:
    Y = 1290   # centro: abajo de la acción y arriba del 25 % inferior

    def __init__(self, ocultas):
        self.tj = tarjetas(ocultas)
        self.cache = {}

    def armar(self, tj):
        g, k = tj["pal"], tj["k"]
        arriba, grande, abajo = g[:k], g[k], g[k + 1:]
        tam = 150 if grande["cifra"] else 124
        while True:
            spr = sprite(grande["w"].upper() if not grande["cifra"] else grande["w"], tam,
                         grad=DORADO if grande["cifra"] else AMARILLO)
            if spr.width <= 900 * K or tam < 70:
                break
            tam -= 8
        piezas = []
        chica = lambda w: sprite(w, 66, LETRA_MEDIA, contorno=0.09, sombra=0.85)
        fila_a = [chica(p["w"]) for p in arriba]
        fila_b = [chica(p["w"]) for p in abajo]
        ha = max([s.height for s in fila_a], default=0) * 0.72
        hb = max([s.height for s in fila_b], default=0) * 0.72
        hg = spr.height * 0.78
        y0 = self.Y * K - (ha + hg + hb) / 2

        def fila(sprs, pals, y):
            pad = int(66 * K * 0.35) + max(1, int(66 * K * 0.09))   # margen que trae cada sprite
            esp = 66 * K * 0.3
            anchos = [s.width - 2 * pad for s in sprs]
            x = W / 2 - (sum(anchos) + esp * (len(sprs) - 1)) / 2
            for s, a, p in zip(sprs, anchos, pals):
                piezas.append((s, x + a / 2, y, p["ini"]))
                x += a + esp

        if fila_a:
            fila(fila_a, arriba, y0 + ha / 2)
        piezas.append((spr, W / 2, y0 + ha + hg / 2, grande["ini"]))
        if fila_b:
            fila(fila_b, abajo, y0 + ha + hg + hb / 2)
        return piezas

    def dibujar(self, lz, t):
        for i, tj in enumerate(self.tj):
            if not (tj["ini"] <= t < tj["fin"]):
                continue
            if i not in self.cache:
                self.cache[i] = self.armar(tj)
            sal = min(1.0, (tj["fin"] - t) / 0.12)
            for spr, x, y, ap in self.cache[i]:
                if t < ap - 0.06:
                    continue
                u = (t - ap + 0.06) / 0.32 if ap > 0.05 else 1.0   # la primera palabra ya está completa en el cuadro 1
                pegar(lz, spr, x, y + rebote(u) * spr.height * 0.55, min(1.0, u / 0.3) * sal)


class Vineta:
    def __init__(self):
        y, x = np.mgrid[0:H, 0:W]
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 * 0.8 + ((y - H / 2) / (H / 2)) ** 2)
        a = (np.clip(d - 0.75, 0, 1) * 150).clip(0, 120).astype(np.uint8)
        self.img = Image.new("RGBA", (W, H), (10, 4, 18, 0)); self.img.putalpha(Image.fromarray(a))

    def dibujar(self, lz, t):
        lz.alpha_composite(self.img)




# ---------------- cómic: imágenes, marco y piezas que entran con golpe ----------------
sys.path.insert(0, AQUI)
import comic as C  # noqa: E402

FILTRADAS = f"{P}/tomas_comic"
os.makedirs(FILTRADAS, exist_ok=True)
SEPIA = {"emboscada": 0.55}
DOS_D = {}


def imagen(nombre):
    """Render de Blender con el filtro de cómic (se guarda la primera vez), o una viñeta 2D."""
    if nombre in DOS_D:
        return DOS_D[nombre]
    f = f"{FILTRADAS}/{nombre}.png"
    if not os.path.exists(f):
        C.filtro(Image.open(f"{P}/tomas/{nombre}.png"), sepia=SEPIA.get(nombre, 0.0)).save(f)
    return Image.open(f).convert("RGB")


def viñetas_2d():
    """Las páginas dibujadas a mano (en código): cartel, mapa y fondos de rayos."""
    base = (1188, 2112)
    def guarda(n, im):
        DOS_D[n] = im.resize(base, Image.BICUBIC) if im.size != base else im
    guarda("cartel", C.cartel_se_busca(1080, 1920))
    m, marca = C.mapa(1080, 1920)
    guarda("mapa", m)
    guarda("rayos_violeta", C.filtro(C.fondo_rayos(1080, 1920, (70, 24, 110), (96, 36, 140)), paso=10))
    guarda("rayos_rosa", C.filtro(C.fondo_rayos(1080, 1920, (200, 30, 110), (235, 60, 140)), paso=10))
    guarda("rayos_naranja", C.filtro(C.fondo_rayos(1080, 1920, (220, 110, 30), (245, 150, 50)), paso=10))
    guarda("rayos_sepia", C.filtro(C.fondo_rayos(1080, 1920, (120, 90, 60), (145, 112, 78)), paso=10, sepia=0.4))
    return marca


class Marco:
    """El borde de la viñeta: canal de papel y línea de tinta gruesa."""

    def __init__(self):
        g, b = int(20 * K), int(9 * K)
        self.img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(self.img)
        d.rectangle([0, 0, W, H], outline=C.PAPEL + (255,), width=g)
        d.rectangle([g, g, W - g, H - g], outline=C.TINTA + (255,), width=b)

    def dibujar(self, lz, t):
        lz.alpha_composite(self.img)


MARCO = None


def escalar(spr, k):
    return spr.resize((max(1, int(spr.width * k)), max(1, int(spr.height * k))), Image.BICUBIC)


class Pieza:
    """Una imagen (letrero, globo, tarjeta) que entra de golpe con rebote y sale rápido.
    x, y en pixeles de 1080×1920 (centro). mueve=(dx, dy) por segundo; late = pulso."""

    def __init__(self, t0, t1, spr, x, y, entra="golpe", mueve=(0, 0), late=0.0, giro_entrada=0.0, escala=1.0):
        self.t0, self.t1, self.x, self.y, self.entra, self.mueve, self.late = t0, t1, x, y, entra, mueve, late
        self.spr = escalar(spr, K * escala) if K * escala != 1 else spr
        self.giro = giro_entrada

    def dibujar(self, lz, t):
        if not (self.t0 <= t < self.t1):
            return
        u = (t - self.t0) / 0.28 if self.t0 > 0.02 else 1.0
        sal = min(1.0, (self.t1 - t) / 0.12)
        if self.entra == "golpe":   # entra grande y se asienta (como un sello)
            esc = 1.0 + 0.45 * (1 - suave(min(u, 1))) - (0.06 * math.sin(min(u, 1) * math.pi) if u < 1 else 0)
            dy = 0
        elif self.entra == "cae":
            esc = 1.0; dy = rebote(u) * 260 * K
        else:
            esc = 1.0; dy = 0
        if self.late:
            esc *= 1 + self.late * (0.5 + 0.5 * math.sin((t - self.t0) * 7.0))
        x = self.x * K + self.mueve[0] * (t - self.t0) * K
        y = self.y * K + self.mueve[1] * (t - self.t0) * K + dy
        spr = self.spr
        if self.giro and u < 1:
            spr = spr.rotate(self.giro * (1 - suave(u)), expand=True, resample=Image.BILINEAR)
        pegar(lz, spr, x, y, min(1.0, u * 3) * sal, esc)


class Capa:
    """Capa de pantalla completa (líneas de acción, oscurecer) con aparición suave."""

    def __init__(self, t0, t1, img, alfa=1.0, gira=0.0):
        self.t0, self.t1, self.img, self.alfa, self.gira = t0, t1, img, alfa, gira

    def dibujar(self, lz, t):
        if not (self.t0 <= t < self.t1):
            return
        a = self.alfa * min(1.0, (t - self.t0) / 0.15, (self.t1 - t) / 0.15)
        im = self.img
        if self.gira:
            im = im.rotate(self.gira * (t - self.t0), resample=Image.BILINEAR)
        pegar(lz, im, W / 2, H / 2, a)


def oscuro(alfa=150):
    return Image.new("RGBA", (W, H), (20, 8, 26, alfa))


def lineas(centro=(.5, .45), color=(255, 255, 255), semilla=1):
    return C.lineas_velocidad(W, H, centro, 90, color, semilla)


def flecha(largo=300, color=C.AMARILLO, giro=0.0):
    lz = Image.new("RGBA", (largo + 40, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    pts = [(10, 55), (largo - 60, 55), (largo - 60, 15), (largo + 20, 80), (largo - 60, 145), (largo - 60, 105), (10, 105)]
    d.polygon([(x + 8, y + 8) for x, y in pts], fill=C.TINTA); d.polygon(pts, fill=color, outline=C.TINTA, width=8)
    return lz.rotate(giro, expand=True, resample=Image.BICUBIC) if giro else lz


def sello_txt(txt, tam=130, color=(220, 30, 40), giro=-12):
    """Sello de tinta roja (como en los expedientes)."""
    f = C.letra(tam)
    l, t, r, b = f.getbbox(txt)
    w, h = r - l + int(tam * .7), b - t + int(tam * .5)
    lz = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lz)
    g = int(tam * .08)
    d.rectangle([g, g, w - g, h - g], outline=color + (255,), width=g)
    d.text((w / 2, h / 2), txt, font=f, fill=color + (255,), anchor="mm")
    rnd = np.random.default_rng(4)   # tinta gastada
    a = np.asarray(lz.getchannel("A"), np.float32) * (rnd.uniform(0.55, 1.0, (h, w)) > 0.18)
    lz.putalpha(Image.fromarray(a.astype(np.uint8)))
    return lz.rotate(giro, expand=True, resample=Image.BICUBIC)


# ---------------- la línea de tiempo ----------------
def linea():
    global MARCO
    MARCO = Marco()
    marca = viñetas_2d()
    pl, gr, ocultas = [], [], []
    BC = C.tarjeta(("clyde", "bonnie"), "BONNIE Y CLYDE", (240, 150, 50), (50, 24, 40), w=470, h=640, giro=-4)
    JL = C.tarjeta(("jason", "lucia"), "JASON Y LUCÍA", (245, 70, 150), (40, 18, 70), w=470, h=640, giro=4)
    VS = C.estrella(520, 430, semilla=3); VS.alpha_composite(C.texto_comic("VS", 200, relleno=C.ROSA), (110, 70))
    tx = lambda s, tam=120, **k: C.texto_comic(s, tam, **k)

    # B1 · gancho: las dos parejas frente a frente
    f1, f2, b2 = T("y se pueden"), T("Te digo"), T("Fueron")
    pl += [Plano(0, f2, "duelo", (1.12, 1.2), (.46, .5), (.5, .48), curva="lineal"),
           Plano(f2, b2, "duelo_cerca", (1.0, 1.15), (.5, .5), (.52, .46))]
    gr += [Pieza(0, f2, escalar(BC, .85), 300, 600),
           Pieza(T("y se pueden", "Jason") - 0.05, f2, escalar(JL, .85), 770, 790),
           Pieza(T("y se pueden", "enfrentar"), f2, VS, 540, 900, late=0.03),
           Pieza(0, f1, C.caja("EN GTA VI", 66, giro=-3), 740, 360),
           Capa(f2, b2, lineas((.5, .46)), 0.55)]
    ocultas.append((0, f1, {"GTA VI"}))
    # B2 · quiénes fueron
    f4, f5, b3 = T("En el juego se"), T("Y dejaron"), T("Lleva a Jason")
    pl += [Plano(b2, f5, "cartel", (1.0, 1.08), (.5, .45), (.5, .42)),
           Plano(f5, b3, "duelo_cerca", (1.15, 1.3), (.42, .55), (.4, .52))]
    gr += [Pieza(T("Fueron", "ladrones"), f4, sello_txt("LADRONES", 140), 560, 1060),
           Pieza(T("En el juego se", "Martha"), f5, C.caja("MARTHA", 70, fondo=C.ROSA, color=(255, 255, 255), giro=-4), 380, 820),
           Pieza(T("En el juego se", "Lyle"), f5, C.caja("LYLE", 70, fondo=C.AQUA, giro=3), 720, 860),
           Pieza(T("Y dejaron", "pistolas"), b3, C.caja("2 PISTOLAS", 64, giro=-3), 330, 420),
           Pieza(T("Y dejaron", "carro"), b3, C.caja("CARRO DE ESCAPE", 60, fondo=C.ROSA, color=(255, 255, 255), giro=2), 560, 1050)]
    ocultas.append((f5, b3, {"2"}))
    # B3 · dónde están
    t_pue, f7, f8, f9, f10, f11, f12, b4 = (T("Lleva a Jason", "pueblo"), T("Busca el garaje"), T("Ahí está"), T("Abre la cajuela"),
                                           T("Justo al este"), T("Revisa la chimenea"), T("Lleva el carro"), T("Antes del duelo"))
    mx, my = marca
    pl += [Plano(b3, t_pue, "mapa", (1.0, 1.35), (.5, .5), (mx, my + .03)),
           Plano(t_pue, f7, "pueblo", (1.0, 1.12), (.5, .5), (.5, .46))]
    gr += [Pieza(T("Lleva a Jason", "noroeste"), t_pue, C.caja("NOROESTE", 70, fondo=C.ROSA, color=(255, 255, 255), giro=-3), 540, 560),
           Pieza(t_pue + 0.2, f7, C.caja("BONANZA", 80, giro=-3), 540, 420),
           Pieza(t_pue + 0.5, f7, C.caja("PUEBLO FANTASMA", 46, fondo=C.PAPEL, giro=2), 560, 540)]
    t_pta = T("Busca el garaje", "puerta")
    pl += [Plano(f7, t_pta, "garaje_ext", (1.0, 1.06), (.5, .5), (.5, .48)),
           Plano(t_pta, f8, "garaje_ext", (1.06, 1.45), (.5, .48), (.66, .56))]
    gr += [Pieza(T("Busca el garaje", "garaje"), t_pta, C.caja("GARAJE VIEJO", 70, giro=-3), 470, 420),
           Pieza(t_pta + 0.1, f8, flecha(260, giro=-20), 450, 860, mueve=(18, -6))]
    pl.append(Plano(f8, f9, "garaje_int", (1.0, 1.12), (.5, .55), (.5, .5)))
    gr.append(Pieza(T("Ahí está", "oxidado"), f9, sello_txt("OXIDADO", 120, (190, 80, 20), giro=8), 560, 520))
    pl.append(Plano(f9, f10, "cajuela", (1.15, 1.0), (.5, .5), temblor=(f9 + 0.05, 1.2)))
    gr += [Pieza(f9 + 0.02, f9 + 1.2, C.estrella(460, 330, semilla=6, color=C.AQUA), 330, 400),
           Pieza(f9 + 0.02, f9 + 1.2, tx("¡CLAC!", 130, relleno=(255, 255, 255)), 330, 400, giro_entrada=-15),
           Pieza(T("Abre la cajuela", "revólver"), f10, C.caja("REVÓLVER DE CLYDE", 58, giro=-2), 540, 1030)]
    t_sot = T("Justo al este", "sótano")
    pl += [Plano(f10, t_sot - 0.25, "casa", (1.0, 1.06), (.5, .5)),
           Plano(t_sot - 0.25, f11, "casa", (1.06, 1.4), (.5, .5), (.38, .6))]
    gr += [Pieza(T("Justo al este", "casa"), t_sot - 0.25, C.caja("CASA ABANDONADA", 60, giro=-3), 520, 400),
           Pieza(t_sot, f11, C.caja("SÓTANO", 76, fondo=C.ROSA, color=(255, 255, 255), giro=3), 560, 520)]
    t_cae = T("Revisa la chimenea", "cae")
    pl += [Plano(f11, t_cae, "chimenea", (1.0, 1.06), (.5, .42), (.5, .4)),
           Plano(t_cae, f12, "chimenea", (1.06, 1.16), (.5, .4), (.5, .47), cae=(t_cae + 0.35, -0.12), temblor=(t_cae + 0.35, 1.4))]
    gr += [Pieza(t_cae, t_cae + 1.1, C.estrella(480, 340, semilla=9), 330, 400),
           Pieza(t_cae, t_cae + 1.1, tx("¡CRAC!", 140, relleno=C.ROSA), 330, 400, giro_entrada=12),
           Pieza(T("Revisa la chimenea", "pistola"), f12, C.caja("PISTOLA DE BONNIE", 58, fondo=C.ROSA, color=(255, 255, 255), giro=-2), 540, 1030)]
    t_tuyo = T("Lleva el carro", "tuyo")
    pl.append(Plano(f12, b4, "taller", (1.0, 1.12), (.5, .52), (.5, .5)))
    gr += [Pieza(T("Lleva el carro", "Pay"), b4, C.caja("PAY 'N' SPRAY", 70, giro=-3), 470, 360),
           Pieza(t_tuyo - 0.1, b4, C.globo("¡ES TUYO!", 90, giro=4), 640, 620)]
    # B4 · seguir (pausa del duelo)
    t_sig, t_gra, b5 = T("Antes del duelo", "sígueme"), T("Antes del duelo", "gratis"), T("Rockstar")
    pl.append(Plano(b4, b5, "rayos_rosa", (1.0, 1.06), (.5, .5)))
    gr += [Pieza(b4, b5, C.caja("PAUSA DEL DUELO", 56, fondo=C.PAPEL, giro=-2), 540, 330),
           Pieza(b4 + 0.2, b5, escalar(BC, 0.75), 330, 690), Pieza(b4 + 0.4, b5, escalar(JL, 0.75), 750, 720),
           Pieza(t_sig - 0.05, b5, C.icono_mano_seguir(170), 540, 1040, late=0.04),
           Pieza(t_gra, b5, sello_txt("GRATIS", 110, (30, 160, 150), giro=-8), 790, 900)]
    ocultas.append((b4, b5, {"GTA VI"}))
    # B5 · la inspiración y frente a frente
    t_jas, f15, r1 = T("Rockstar", "Jason"), T("¡Frente"), T("Primer round")
    pl += [Plano(b5, f15, "rayos_naranja", (1.0, 1.05), (.5, .5)),
           Plano(f15, r1, "duelo", (1.2, 1.35), (.5, .48), temblor=(f15 + 0.03, 1.6))]
    gr += [Pieza(b5 + 0.05, f15, escalar(BC, 0.9), 290, 640),
           Pieza(T("Rockstar", "inspiró"), f15, flecha(220), 540, 900),
           Pieza(t_jas, f15, escalar(JL, 0.9), 790, 760),
           Pieza(T("Rockstar", "inspiró") + 0.2, f15, C.caja("SE INSPIRÓ EN ELLOS", 50, fondo=C.PAPEL, giro=-2), 540, 330),
           Capa(f15, r1, lineas((.5, .5)), 0.6),
           Pieza(f15, r1, BC, 300, 600), Pieza(f15, r1, JL, 780, 760), Pieza(f15 + 0.05, r1, VS, 540, 960, late=0.04)]
    # Rounds: título grande, luego cada pareja con su ícono
    def round_(n, tema, t0, t1, color):
        gr.append(Capa(t0, t1, oscuro(110)))
        gr.append(Pieza(t0, t1, tx(f"ROUND {n}", 190, degradado=((255, 248, 190), (255, 170, 20))), 540, 640, giro_entrada=-8))
        gr.append(Pieza(t0 + 0.45, t1, C.caja(tema, 80, fondo=color, color=(255, 255, 255) if color != C.AMARILLO else C.TINTA, giro=-3), 540, 860))
        ocultas.append((t0, t1, {str(n)}))

    f17, f18, r2 = T("Bonnie y Clyde asaltaban"), T("Jason y Lucía van"), T("Segundo round")
    pl += [Plano(r1, f17, "duelo", (1.0, 1.06), (.5, .5)),
           Plano(f17, f18, "rayos_naranja", (1.0, 1.05), (.5, .5)),
           Plano(f18, r2, "rayos_rosa", (1.0, 1.05), (.5, .5))]
    round_(1, "LOS ROBOS", r1, f17, C.ROSA)
    gr += [Pieza(f17, f18, BC, 330, 560),
           Pieza(T("Bonnie y Clyde asaltaban", "bancos"), f18, C.icono_banco(300), 760, 470),
           Pieza(T("Bonnie y Clyde asaltaban", "gasolineras"), f18, C.icono_bomba(300), 760, 830),
           Pieza(f18, r2, JL, 350, 600),
           Pieza(T("Jason y Lucía van", "golpes"), r2, C.estrella(420, 360, semilla=12, color=C.AQUA), 760, 760),
           Pieza(T("Jason y Lucía van", "golpes"), r2, tx("$$$", 120, relleno=C.AMARILLO), 760, 760),
           Pieza(T("Jason y Lucía van", "golpes") + 0.2, r2, C.caja("GOLPES COMPLETOS", 54, giro=3), 560, 1060)]
    f20, f21, r3 = T("En el juego, Martha"), T("Y Jason conoció"), T("Tercer round")
    pl += [Plano(r2, f20, "duelo", (1.06, 1.12), (.5, .5)),
           Plano(f20, f21, "rayos_naranja", (1.0, 1.05), (.5, .5)),
           Plano(f21, r3, "rayos_rosa", (1.0, 1.05), (.5, .5))]
    round_(2, "EL AMOR", r2, f20, C.ROSA)
    gr += [Pieza(r2 + 0.6, f20, C.icono_corazon(260), 540, 1050, late=0.06),
           Pieza(f20, f21, BC, 330, 640),
           Pieza(T("En el juego, Martha", "apuntándole"), f21, C.globo("¡ARRIBA LAS MANOS!", 54, giro=-3), 640, 360),
           Pieza(T("En el juego, Martha", "carro"), f21, C.caja("ASÍ SE CONOCIERON", 50, fondo=C.PAPEL, giro=2), 560, 1060),
           Pieza(f21, r3, JL, 750, 640),
           Pieza(T("Y Jason conoció", "robarle"), r3, C.icono_volante(260), 290, 520),
           Pieza(T("Y Jason conoció", "robarle") + 0.15, r3, C.caja("ROBO DE CARRO", 58, giro=-3), 470, 1060)]
    f23, f24, f25, b6 = T("En mil"), T("Su carro"), T("¿Y el final"), T("¿Quién gana")
    t_emb = T("En mil", "emboscó")
    pl += [Plano(r3, f23, "emboscada", (1.0, 1.05), (.5, .5)),
           Plano(f23, f24, "emboscada", (1.05, 1.15), (.5, .5), (.48, .52), temblor=(t_emb + 0.45, 1.8)),
           Plano(f24, f25, "emboscada", (1.2, 1.5), (.45, .55), (.42, .58), curva="lineal"),
           Plano(f25, b6, "rayos_violeta", (1.0, 1.05), (.5, .5))]
    round_(3, "EL FINAL", r3, f23, C.VIOLETA)
    gr += [Pieza(T("En mil", "policía"), f24, C.caja("1934", 90, fondo=C.PAPEL, giro=-3), 300, 360),
           Pieza(t_emb + 0.45, f24, C.estrella(520, 380, semilla=14), 640, 560),
           Pieza(t_emb + 0.45, f24, tx("¡BANG!", 130, relleno=C.ROSA), 640, 560, giro_entrada=10),
           Pieza(t_emb + 0.9, f24, tx("¡BANG!", 96, relleno=C.AMARILLO, giro=-8), 360, 760),
           Pieza(T("Su carro", "balazos"), f25, C.caja("+100 BALAZOS", 70, fondo=(220, 30, 40), color=(255, 255, 255), giro=-3), 540, 420),
           Pieza(f25, b6, JL, 540, 640),
           Pieza(T("¿Y el final", "Ese"), b6, sello_txt("SIN SPOILERS", 96, (220, 30, 40), giro=-10), 540, 760),
           Pieza(T("¿Y el final", "decides"), b6, C.caja("LO DECIDES TÚ", 62, giro=2), 540, 1060)]
    ocultas += [(f23, f24, {"1934"}), (f24, f25, {"100"})]
    # B6 · ¿quién gana? (termina como empieza: el duelo)
    pl.append(Plano(b6, FIN + 1 / FPS, "duelo", (1.2, 1.12), (.5, .48), (.46, .5)))
    gr += [Capa(b6, FIN + 1, lineas((.5, .46), semilla=3), 0.45),
           Pieza(b6, FIN + 1, escalar(BC, .85), 300, 600), Pieza(b6 + 0.1, FIN + 1, escalar(JL, .85), 770, 790),
           Pieza(b6 + 0.2, FIN + 1, VS, 540, 900, late=0.03),
           Pieza(T("Te leo"), FIN + 1, C.globo("¿QUIÉN GANA?", 70, giro=-3), 600, 300)]
    return pl, gr, ocultas


def main():
    pl, gr, ocultas = linea()
    subs = Subtitulos(ocultas)
    vin = Vineta()
    os.makedirs(os.path.dirname(os.path.abspath(SALIDA)), exist_ok=True)
    tmp = SALIDA + ".video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if BORRADOR else "medium",
                           "-crf", "26" if BORRADOR else "22", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for n in range(NF):
        t = n / FPS
        p = next((x for x in pl if x.t0 <= t < x.t1), pl[-1])
        lz = p.cuadro(t).convert("RGBA")
        vin.dibujar(lz, t)
        for g in gr:
            g.dibujar(lz, t)
        MARCO.dibujar(lz, t)
        subs.dibujar(lz, t)
        ff.stdin.write(lz.convert("RGB").tobytes())
        if n % 300 == 0:
            print(f"{t:6.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    mezcla = f"{P}/mezcla.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", mezcla, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "aresample=192000,alimiter=limit=0.76:attack=0.3:release=60:level=false,aresample=48000",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{FIN:.3f}", SALIDA], check=True)   # pico ≤ −1 dBTP ya en AAC
    os.remove(tmp)
    # subtítulos .srt (lo mismo que se ve)
    srt = []
    for i, tj in enumerate(tarjetas([]), 1):   # el .srt lleva todas las palabras
        f = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
        srt.append(f"{i}\n{f(max(tj['ini'], 0))} --> {f(tj['fin'])}\n{' '.join(p['w'] for p in tj['pal'])}\n")
    open(os.path.splitext(SALIDA)[0] + ".srt", "w").write("\n".join(srt))
    print("listo", SALIDA, round(FIN, 2), "s")


if __name__ == "__main__":
    main()
