"""Arma el video: imágenes de Blender con movimiento de cámara, subtítulos estilo «Texto»,
contadores, altímetro, rótulos y la mezcla de audio.

Uso: python armar.py <carpeta de trabajo> <salida.mp4> [--borrador] [--gancho-b] [--hasta SEG]
La carpeta tiene tomas/<nombre>.png (renders), voz.wav, tiempos.json, musica.wav, efectos.wav
y puntos.json (dónde cae cada cima en la imagen, de proyectar.py).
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
GANCHO_B = "--gancho-b" in args
HASTA = float(args[args.index("--hasta") + 1]) if "--hasta" in args else None
W, H, FPS = (540, 960, 30) if BORRADOR else (1080, 1920, 30)
K = W / 1080.0
TIEMPOS = json.load(open(f"{P}/tiempos.json"))
FR = TIEMPOS["frases"]
PUNTOS = json.load(open(f"{P}/puntos.json")) if os.path.exists(f"{P}/puntos.json") else {}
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
        im = Image.open(f"{P}/tomas/{nombre}.png").convert("RGB")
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


class Dividido:
    """Pantalla dividida: a la izquierda seis años de obra en timelapse; a la derecha, un amanecer."""

    def __init__(self, t0, t1, izq, der, cada=0.3):
        self.t0, self.t1, self.izq, self.der, self.cada = t0, t1, izq, der, cada

    def cuadro(self, t):
        u = (t - self.t0) / (self.t1 - self.t0)
        i = int((t - self.t0) / self.cada) % len(self.izq)
        a = encuadre(toma(self.izq[i]), 1.25, .5, .45).crop((W // 4, 0, W // 4 + W // 2, H))
        b = encuadre(toma(self.der), 1.15 + 0.08 * u, .55, .5).crop((W // 4, 0, W // 4 + W // 2, H))
        im = Image.new("RGB", (W, H))
        im.paste(a, (0, 0)); im.paste(b, (W // 2, 0))
        ImageDraw.Draw(im).rectangle([W // 2 - int(3 * K), 0, W // 2 + int(3 * K), H], fill=(255, 255, 255))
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
                u = (t - ap + 0.06) / 0.32
                pegar(lz, spr, x, y + rebote(u) * spr.height * 0.55, min(1.0, u / 0.3) * sal)


# ---------------- gráficos ----------------
def miles(n):
    return f"{int(round(n)):,}"


class Rotulo:
    """Texto fijo que entra con rebote y sale con desvanecido."""

    def __init__(self, t0, t1, txt, x, y, tam=110, grad=DORADO, color=(255, 255, 255), letra=LETRA_NEGRA):
        self.t0, self.t1, self.x, self.y = t0, t1, x, y
        self.spr = sprite(txt, tam, letra, grad=grad, color=color)

    def dibujar(self, lz, t):
        if not (self.t0 <= t < self.t1):
            return
        u = (t - self.t0) / 0.35 if self.t0 > 0 else 1.0   # lo que sale en el cuadro 1 ya está completo
        sal = min(1.0, (self.t1 - t) / 0.2)
        esc = 1.0 + 0.25 * (1 - suave(u)) if u < 1 else 1.0
        pegar(lz, self.spr, self.x * K, self.y * K, min(1.0, u * 2) * sal, esc)


class Contador:
    def __init__(self, t0, t1, a, b, fmt, x, y, tam=120, hasta=None, grad=DORADO):
        self.t0, self.t1, self.a, self.b, self.fmt, self.x, self.y, self.tam = t0, t1, a, b, fmt, x, y, tam
        self.hasta = hasta if hasta else t1 - 0.4
        self.grad = grad
        self.cache = {}

    def dibujar(self, lz, t):
        if not (self.t0 <= t < self.t1):
            return
        u = 1 - (1 - min(1.0, (t - self.t0) / max(self.hasta - self.t0, 1e-3))) ** 3
        txt = self.fmt(self.a + (self.b - self.a) * u)
        if txt not in self.cache:
            self.cache = {txt: sprite(txt, self.tam, grad=self.grad)}
        sal = min(1.0, (self.t1 - t) / 0.2)
        golpe = 1.0 + (0.12 * math.exp(-(t - self.hasta) * 9) if t >= self.hasta else 0)
        pegar(lz, self.cache[txt], self.x * K, self.y * K, min(1.0, (t - self.t0) / 0.15) * sal, golpe)


class Altimetro:
    """Regla a la izquierda con la altura de la pila; marca la Torre Eiffel y el edificio más alto."""

    def __init__(self, t0, t1, claves, tope=2400, marcas=((330, "TORRE EIFFEL"), (828, "BURJ KHALIFA"))):
        self.t0, self.t1, self.claves, self.tope, self.marcas = t0, t1, claves, tope, marcas
        self.f = ImageFont.truetype(LETRA_MEDIA, int(34 * K))
        self.cache = {}

    def valor(self, t):
        c = self.claves
        if t <= c[0][0]:
            return c[0][1]
        for (ta, va), (tb, vb) in zip(c, c[1:]):
            if t <= tb:
                return va + (vb - va) * suave((t - ta) / max(tb - ta, 1e-3))
        return c[-1][1]

    def dibujar(self, lz, t):
        if not (self.t0 <= t < self.t1):
            return
        a = min(1.0, (t - self.t0) / 0.3, (self.t1 - t) / 0.25)
        y_base, y_tope, x = 1400 * K, 330 * K, 92 * K
        capa = Image.new("RGBA", (int(330 * K), H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
        d.line([(x, y_tope), (x, y_base)], fill=(255, 255, 255, 150), width=max(1, int(4 * K)))
        for m in range(0, self.tope + 1, 250):
            y = y_base - (y_base - y_tope) * m / self.tope
            d.line([(x - 12 * K, y), (x, y)], fill=(255, 255, 255, 160), width=max(1, int(2 * K)))
        for h_, nombre in self.marcas:
            y = y_base - (y_base - y_tope) * h_ / self.tope
            d.line([(x - 18 * K, y), (x + 18 * K, y)], fill=(126, 232, 223, 255), width=max(1, int(4 * K)))
            d.text((x + 24 * K, y - 15 * K), f"{nombre} · {h_} m", font=self.f, fill=(126, 232, 223, 255),
                   stroke_width=max(1, int(3 * K)), stroke_fill=(18, 10, 24, 255))
        v = self.valor(t)
        y = y_base - (y_base - y_tope) * min(v, self.tope) / self.tope
        d.rectangle([x - 6 * K, y, x + 6 * K, y_base], fill=(255, 196, 60, 230))
        d.polygon([(x + 10 * K, y), (x + 34 * K, y - 14 * K), (x + 34 * K, y + 14 * K)], fill=(255, 196, 60, 255))
        capa.putalpha(capa.getchannel("A").point(lambda q: int(q * a)))
        lz.alpha_composite(capa, dest=(0, 0))
        txt = f"{miles(v)} m"
        if txt not in self.cache:
            self.cache = {txt: sprite(txt, 64, grad=DORADO)}
        spr = self.cache[txt]
        pegar(lz, spr, min(x + 40 * K + spr.width / 2, 900 * K - spr.width / 2), y, a)


class Billetes2D:
    """Billetes que vuelan hacia la cámara (o con el viento)."""

    def __init__(self, t0, t1, n, modo="hacia", semilla=3):
        rnd = random.Random(semilla)
        base = Image.open(TEX).convert("RGBA")
        base = base.resize((int(220 * K), int(94 * K)), Image.BILINEAR)
        self.vari = [base.rotate(a, expand=True, resample=Image.BILINEAR) for a in range(0, 360, 15)]
        self.t0, self.t1, self.modo = t0, t1, modo
        self.p = [(rnd.uniform(0, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.randrange(24), rnd.uniform(-8, 8)) for _ in range(n)]

    def dibujar(self, lz, t):
        if not (self.t0 <= t < self.t1):
            return
        for fase, ax, ay, r0, giro in self.p:
            u = ((t - self.t0) / 1.6 + fase) % 1.0
            if self.modo == "hacia":
                if (t - self.t0) / 1.6 < fase:   # cada billete sale a su tiempo
                    continue
                esc = 0.15 + 2.6 * u ** 2
                x = W / 2 + ax * W * 0.55 * u ** 1.3
                y = H * 0.42 + ay * H * 0.45 * u ** 1.3 + u * 120 * K
                alfa = min(1.0, u * 4) * min(1.0, (1 - u) * 6)
            else:
                esc = 0.5 + 0.3 * (ay + 1)
                x = (ax * 0.5 + 0.5) * W + (u - 0.5) * W * 1.4
                y = (fase * 0.6 + 0.2) * H + math.sin(u * 9 + fase * 7) * 60 * K
                alfa = 0.9 * min(1.0, (t - self.t0) / 0.4, (self.t1 - t) / 0.3)
            spr = self.vari[int(r0 + giro * u * 10) % 24]
            pegar(lz, spr, x, y, alfa, esc)


class Vineta:
    def __init__(self):
        y, x = np.mgrid[0:H, 0:W]
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 * 0.8 + ((y - H / 2) / (H / 2)) ** 2)
        a = (np.clip(d - 0.75, 0, 1) * 150).clip(0, 120).astype(np.uint8)
        self.img = Image.new("RGBA", (W, H), (10, 4, 18, 0)); self.img.putalpha(Image.fromarray(a))

    def dibujar(self, lz, t):
        lz.alpha_composite(self.img)


# ---------------- la línea de tiempo ----------------
TEX = os.environ.get("BILLETE_TEX", "/home/user/trabajo/tex/billete.png")


def linea():
    pl, gr, ocultas = [], [], []
    ti = 0.0
    # B1 · gancho
    b2 = T("Este es el Burj")
    if GANCHO_B:
        t_reb = T("y rebasó")
        pl += [Plano(0, t_reb, "t05b", (1.0, 1.1), (.5, .55), (.5, .45)),
               Plano(t_reb, b2, "t05c", (1.0, 1.12), (.45, .5), (.42, .45))]
        gr.append(Billetes2D(t_reb, b2, 10, "viento", 5))
    else:
        t_imp = T("construyes")
        t_din = T("Y te sobra")
        pl += [Plano(0, t_imp, "t01a", (1.25, 1.6), (.47, .45), (.38, .43), curva="lineal"),
               Plano(t_imp, t_din, "t01b", (1.06, 1.14), (.5, .5), temblor=(t_imp, 2.2)),
               Plano(t_din, b2, "t01c", (1.0, 1.18), (.5, .5), (.48, .46), curva="sale")]
        gr.append(Billetes2D(t_din, b2 + 0.2, 26, "hacia", 3))
    gr.append(Rotulo(0, min(2.6, b2), "¿MÁS CARO", 540, 400, 128, grad=AMARILLO))
    gr.append(Rotulo(0, min(2.6, b2), "QUE ESTO?", 540, 540, 128, grad=AMARILLO))
    # B2 · el gigante
    t_och, t_cie, t_cas, t_doce = T("Ochocientos"), T("Ciento"), T("Casi seis"), T("Casi seis", "doce")
    t_cue, t_uno, b3 = T("¿La cuenta?"), T("Unos mil"), T("Ahora mira")
    pl += [Plano(b2, t_och, "t02a", (1.0, 1.1), (.55, .7), (.45, .4)),
           Plano(t_och, t_cie, "t02b", (1.0, 1.1), (.45, .7), (.55, .4)),
           Plano(t_cie, t_cas, "t02c", (1.0, 1.1), (.55, .7), (.45, .4)),
           Plano(t_cas, t_doce, "t02d", (1.05, 1.15), (.5, .6), (.5, .4)),
           Plano(t_doce, t_cue, "t02e", (1.15, 1.0), (.5, .45)),
           Plano(t_cue, t_uno, "t02d", (1.2, 1.3), (.5, .35)),
           Plano(t_uno, b3, "t02e", (1.0, 1.1), (.5, .5), (.5, .45))]
    gr += [Contador(b2 + 0.3, t_cie, 0, 828, lambda v: f"{miles(v)} m", 540, 360, 120, hasta=T("Ochocientos", fin=True)),
           Contador(t_cie, t_cas, 0, 163, lambda v: f"{miles(v)} PISOS", 540, 360, 110, hasta=T("Ciento", fin=True)),
           Contador(t_uno, b3, 0, 1500, lambda v: f"${miles(v)} M", 540, 360, 130, hasta=T("Unos mil", fin=True))]
    ocultas += [(b2, t_cas, {"828 m", "163"}), (t_uno, b3, {"$1,500 M"})]
    # B3 · el rival
    t_gta, t_cem, t_ace, t_toc, t_aun = T("GTA seis"), T("No tiene cemento"), T("No tiene acero"), T("No lo puedes"), T("Y aun así")
    t_dos, b4 = T("Y aun así", "dos"), T("Ojo: Rockstar")
    pl += [Plano(b3, t_gta, "t03a", (1.0, 1.08), (.5, .55), desde_negro=0.35),
           Plano(t_gta, t_cem, "t03b", (1.0, 1.14), (.5, .6), (.5, .5)),
           Plano(t_cem, t_ace, "t03c", (1.0, 1.1), (.45, .5), (.55, .48), temblor=(t_cem + 0.15, 1.0)),
           Plano(t_ace, t_toc, "t03d", (1.0, 1.1), (.45, .5), (.55, .48), temblor=(t_ace + 0.15, 1.0)),
           Plano(t_toc, t_aun, "t03e", (1.0, 1.1), (.5, .55)),
           Plano(t_aun, t_dos, "t03b", (1.15, 1.05), (.5, .5)),
           Plano(t_dos, b4, "t03f", (1.0, 1.1), (.5, .55), (.5, .5))]
    gr.append(Rotulo(t_gta, t_cem, "GTA VI", 540, 420, 150, grad=AMARILLO)); ocultas.append((t_gta, t_cem, {"GTA VI"}))
    # B4 · el reto (todo se congela)
    t_mil, t_pero, t_api, b5 = T("Ojo: Rockstar", "mil"), T("Pero quédate"), T("apilarla"), T("Billetes de cien")
    mitad = (b4 + t_mil) / 2
    pl += [Plano(b4, mitad, "t03f", (1.1, 1.12), (.5, .5), gris=True),
           Plano(mitad, t_pero, "t03e", (1.0, 1.03), (.5, .5), gris=True),
           Plano(t_pero, t_api, "t03f", (1.0, 1.15), (.5, .5), (.5, .44), gris=True),
           Plano(t_api, b5, "t04b", (1.0, 1.06), (.5, .42), (.5, .5), curva="lineal")]
    gr += [Rotulo(t_mil, t_api, "$1,000 M", 300, 430, 96, grad=((235, 235, 235), (170, 170, 170))),
           Rotulo(b4 + 0.4, t_api, "$2,000 M", 680, 560, 112),
           Rotulo(b4 + 0.4, t_api, "ESTIMADO", 680, 650, 46, grad=None, letra=LETRA_MEDIA)]
    ocultas += [(b4, t_api, {"$1,000 M", "$2,000 M"})]
    # B5 · la pila
    t_330, t_828, t_pila, t_km, t_kmm, t_mas, b6 = (T("A los trescientos"), T("A los ochocientos"), T("Y la pila"),
                                                     T("Un kilómetro"), T("Kilómetro y medio"), T("Más de dos"), T("Para que te"))
    pl += [Plano(b5, t_330, "t05a", (1.0, 1.12), (.5, .65), (.5, .42)),
           Plano(t_330, t_828, "t05b", (1.0, 1.1), (.5, .7), (.5, .42)),
           Plano(t_828, t_pila, "t05c", (1.0, 1.05), (.5, .55), (.5, .48), curva="lineal"),   # cámara lenta
           Plano(t_pila, t_km, "t05d", (1.0, 1.12), (.5, .7), (.5, .4)),
           Plano(t_km, t_kmm, "t05d", (1.12, 1.2), (.5, .4), (.5, .3)),
           Plano(t_kmm, t_mas, "t05e", (1.0, 1.12), (.5, .65), (.5, .38)),
           Plano(t_mas, b6, "t05f", (1.0, 1.1), (.5, .6), (.5, .45))]
    alt = [(b5, 0), (t_330 - 0.3, 160), (T("A los trescientos", "Torre"), 330), (t_828 - 0.2, 600), (T("A los ochocientos", "rebasamos"), 836),
           (t_pila + 0.5, 900), (T("Un kilómetro", fin=True), 1000), (T("Kilómetro y medio", fin=True), 1500), (T("Más de dos", "dinero"), 2184)]
    gr.append(Altimetro(b5 + 0.2, b6, alt))
    gr.append(Rotulo(b5 + 0.6, b6, "Altura real, grosor ampliado", 540, 1430, 30, grad=None, letra=LETRA_MEDIA))
    gr.append(Billetes2D(b5, t_330, 8, "viento", 7))
    ocultas += [(b5, b6, {"330 m", "828 m", "1 km", "1.5 km", "2 km"})]
    # B6 · comparación
    t_265, t_este, b7 = T("Para que te", "doscientos"), T("Este pudo"), T("¿Una locura?")
    pl += [Plano(b6, t_265, "t06b", (1.0, 1.12), (.5, .65), (.5, .45)),
           Plano(t_265, b7, "t06a", (1.0, 1.06), (.5, .5))]
    pa, pb = PUNTOS.get("t06a", {}).get("pila265", [0.42, 0.78]), PUNTOS.get("t06a", {}).get("pila2000", [0.58, 0.3])
    gr += [Rotulo(t_265, b7, "$265 M", pa[0] * 1080, pa[1] * 1920 - 75, 70),
           Rotulo(t_este, b7, "$2,000 M", min(pb[0] * 1080 + 230, 830), max(pb[1] * 1920 + 60, 380), 80),
           Rotulo(t_265 + 0.4, b7, "Altura real, grosor ampliado", 540, 1430, 30, grad=None, letra=LETRA_MEDIA)]
    ocultas += [(t_265, b7, {"$265 M"})]
    # B7 · giro: la ciudad se apaga y cae el calendario
    t_esp, t_19, b8 = T("Espera a ver"), T("Espera a ver", "diecinueve"), T("En su primer")
    ocultas.append((t_19 - 0.4, b8, {"19 NOV"}))
    pl += [Plano(b7, t_esp + 0.4, "t03f", (1.0, 1.05), (.5, .5), mezcla=("t07a", b7 + 0.1, b7 + 0.9)),
           Plano(t_esp + 0.4, t_19 - 0.35, "t07a", (1.05, 1.1), (.5, .5)),
           Plano(t_19 - 0.35, b8, "t07b", (1.0, 1.04), (.5, .5), cae=(t_19 - 0.05, -0.35), temblor=(t_19 - 0.05, 1.5))]
    # B8 · explosión
    t_ven, t_may, t_vue, t_cin, b9 = T("En su primer", "vendió"), T("El mayor"), T("Vuelve a apilar"), T("Casi cinco"), T("Y ojo, eso")
    m8 = (b8 + t_may) / 2 + 0.3
    pl += [Plano(b8, m8, "t08a", (1.0, 1.2), (.5, .6), (.5, .4), temblor=(b8 + 0.05, 2.6), curva="sale"),
           Plano(m8, t_may, "t05f", (1.0, 1.1), (.5, .55), (.5, .4)),
           Plano(t_may, t_vue, "t08b", (1.0, 1.1), (.5, .6), (.5, .45)),
           Plano(t_vue, t_cin, "t08b", (1.1, 1.0), (.5, .3), (.5, .6)),
           Plano(t_cin, b9, "t08c", (1.0, 1.1), (.5, .5), (.5, .45))]
    gr += [Contador(t_ven, t_may + 0.6, 0, 3_790_000_000, lambda v: f"${miles(v)}", 540, 400, 92,
                    hasta=T("En su primer", fin=True)),
           Altimetro(t_vue, b9, [(t_vue, 2184), (T("Vuelve a apilar", "kilómetros", fin=True), 4139)], tope=4500,
                     marcas=((828, "BURJ KHALIFA"), (4140, "5 × BURJ KHALIFA"))),
           Rotulo(t_vue + 0.3, b9, "Altura real, grosor ampliado", 540, 1430, 30, grad=None, letra=LETRA_MEDIA)]
    ocultas += [(t_ven, t_may + 0.6, {"$3,790 M"}), (t_vue, b9, {"4 km"})]
    # B9 · remate
    t_pie, t_jue, t_sol, b10 = T("Pero piénsalo"), T("El juego vendió"), T("en un solo"), T("Así que dime")
    pl += [Plano(b9, t_pie, "t08c", (1.1, 1.18), (.5, .45), gris=True),
           Dividido(t_pie, t_sol, ["t02a", "t02b", "t02c", "t02d", "t02e"], "t09r", cada=0.28),
           Plano(t_sol, b10, "t09r", (1.0, 1.1), (.5, .5))]
    gr += [Rotulo(b9 + 0.3, t_pie, "VENTAS,", 540, 560, 120, grad=AMARILLO),
           Rotulo(b9 + 0.5, t_pie, "NO GANANCIA", 540, 690, 120, grad=((255, 214, 236), (255, 72, 120))),
           Rotulo(t_pie + 0.3, t_sol, "6 AÑOS", 270, 420, 84, grad=((214, 255, 250), (60, 214, 200))),
           Rotulo(t_pie + 0.3, t_sol, "1 DÍA", 810, 420, 84, grad=AMARILLO),
           Rotulo(t_jue, t_sol, "$1,500 M", 270, 540, 64),
           Rotulo(t_jue, t_sol, "$3,790 M", 810, 540, 64)]
    ocultas += [(b9, t_pie, {"ventas", "no", "ganancia"}), (t_pie, t_sol, {"6 años"})]
    # B10 · pregunta y vuelta al inicio (loop)
    t_edi, t_vid = T("¿El edificio"), T("¿El edificio", "videojuego")
    pl += [Plano(b10, t_edi, "t10a", (1.0, 1.1), (.5, .55), (.5, .45)),
           Plano(t_edi, t_vid - 0.25, "t02d", (1.1, 1.0), (.5, .45)),
           Plano(t_vid - 0.25, FIN + 1 / FPS, "t01a", (1.4, 1.25), (.42, .45), (.47, .45))]   # termina igual que el cuadro 1
    gr += [Rotulo(FIN - 0.45, FIN + 1, "¿MÁS CARO", 540, 400, 128, grad=AMARILLO),
           Rotulo(FIN - 0.45, FIN + 1, "QUE ESTO?", 540, 540, 128, grad=AMARILLO)]
    return pl, gr, ocultas


def main():
    pl, gr, ocultas = linea()
    subs = Subtitulos(ocultas)
    vin = Vineta()
    os.makedirs(os.path.dirname(os.path.abspath(SALIDA)), exist_ok=True)
    tmp = SALIDA + ".video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if BORRADOR else "medium",
                           "-crf", "26" if BORRADOR else "17", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for n in range(NF):
        t = n / FPS
        p = next((x for x in pl if x.t0 <= t < x.t1), pl[-1])
        lz = p.cuadro(t).convert("RGBA")
        vin.dibujar(lz, t)
        for g in gr:
            g.dibujar(lz, t)
        subs.dibujar(lz, t)
        ff.stdin.write(lz.convert("RGB").tobytes())
        if n % 300 == 0:
            print(f"{t:6.1f}s", flush=True)
    ff.stdin.close(); ff.wait()
    mezcla = f"{P}/mezcla_b.wav" if GANCHO_B else f"{P}/mezcla.wav"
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
