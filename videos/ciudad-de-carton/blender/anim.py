"""Motor de animación de «La ciudad de cartón»: stop motion a 12 cuadros por segundo, al ritmo de la voz.

Cada toma animada arma su escena una vez y registra funciones de pose f(t) (t en segundos desde que empieza
la toma). Para cada cuadro se pone la pose y se renderiza. Para no tardar horas:
- si la cámara no se mueve, se renderiza la escena completa una vez (la «placa») y en cada cuadro solo el
  rectángulo donde se mueve algo (los «actores», con margen para sombras y desenfoque), que se pega encima
  con la orilla difuminada;
- si un cuadro queda igual que el anterior (una pausa), no se vuelve a renderizar.
La semilla del ruido es fija: lo que no se mueve sale idéntico en todos los cuadros.

Los tiempos salen de blender/plan.json (lo escribe scripts/plan-tomas.ts desde la voz).
"""
import hashlib
import json
import math
import os
import shutil
import unicodedata
import re

import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

import taller as t

FPS = 12
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)


# ---------------------------------------------------------------- curvas de tiempo

def tramo(x, a, b):
    """0 antes de a, 1 después de b, y lineal en medio."""
    if b <= a:
        return 1.0 if x >= b else 0.0
    return min(1.0, max(0.0, (x - a) / (b - a)))


def suave(u):
    return 0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, u)))


def sale(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def rebota(u, c=1.9):
    """Llega pasándose un poquito y regresa (como algo que se pone de golpe)."""
    u = min(1.0, max(0.0, u))
    v = u - 1
    return 1 + (c + 1) * v ** 3 + c * v ** 2


def resorte(u, vueltas=2.5, freno=4.5):
    """Llega rebotando como resorte."""
    u = min(1.0, max(0.0, u))
    if u >= 1:
        return 1.0
    return 1 - math.exp(-freno * u) * math.cos(vueltas * 2 * math.pi * u)


def mezcla(a, b, u):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u


def onda(x, periodo, fase=0.0):
    return math.sin(2 * math.pi * (x / periodo + fase))


# ---------------------------------------------------------------- la toma

def _limpia(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


class Toma:
    """Contexto de una toma animada: cuánto dura, cuándo se dice cada palabra y qué se mueve."""

    def __init__(self, id_, datos, extra=0.6):
        self.id = id_
        self.dura = datos["dura"]
        self.palabras = datos["palabras"]
        # unos cuadros de más por si la voz final dura un poco más
        self.n = int(math.ceil((self.dura + extra) * FPS)) + 1
        self.pasos = []
        self.actores = []
        self.completo = False
        self.eventos = []
        self.margen = (0.06, 0.06, 0.06, 0.06)  # izquierda, derecha, abajo, arriba (fracción del cuadro)
        # lo que cambia y no es mover (focos que prenden, materiales): las poses lo anotan aquí
        self.estado = {}

    def p(self, palabra, n=None, fin=False, mas=0.0):
        """Segundo (desde que empieza la toma) en que se dice la palabra. n = cuál de las repetidas
        (contando toda la escena, desde 0). Sin n, la primera que cae dentro de la toma."""
        obj = _limpia(palabra)
        hits = [w for w in self.palabras if _limpia(w["w"]) == obj]
        if not hits:
            raise KeyError(f"No está la palabra «{palabra}» en la toma {self.id}")
        if n is None:
            dentro = [w for w in hits if -0.6 <= w["ini"] <= self.dura + 0.3]
            w = (dentro or hits)[0]
        else:
            w = hits[min(n, len(hits) - 1)]
        return (w["fin"] if fin else w["ini"]) + mas

    def cada(self, f):
        """Registra una función de pose f(t)."""
        self.pasos.append(f)
        return f

    def actor(self, *objs):
        for o in objs:
            if isinstance(o, (list, tuple)):
                self.actor(*o)
            elif o is not None:
                self.actores.append(o)

    def sonido(self, tt, tipo, vol=0.25, dura=None):
        e = {"t": round(tt, 3), "tipo": tipo, "vol": vol}
        if dura:
            e["dura"] = dura
        self.eventos.append(e)

    def pose(self, tt):
        for f in self.pasos:
            f(tt)


def plan():
    return json.load(open(os.path.join(AQUI, "plan.json")))


# ---------------------------------------------------------------- pivotes

def pivote(nombre, loc, padre=None):
    """Vacío para girar piezas alrededor de un punto. loc en coordenadas del mundo (todo en reposo)."""
    e = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(e)
    e.empty_display_size = 0.005
    bpy.context.view_layer.update()
    if padre is not None:
        e.parent = padre
        e.matrix_parent_inverse = padre.matrix_world.inverted()
    e.matrix_world = Matrix.Translation(Vector(loc))
    return e


def colgar(hijos, padre):
    """Cuelga objetos de un pivote sin moverlos de donde están."""
    bpy.context.view_layer.update()
    inv = padre.matrix_world.inverted()
    for h in hijos:
        mw = h.matrix_world.copy()
        h.parent = padre
        h.matrix_parent_inverse = inv
        h.matrix_world = mw


def bisagra(obj, punto, nombre=None):
    """Pone un pivote en el punto (mundo) con la misma orientación del objeto y cuelga el objeto de él:
    girar el pivote en sus ejes locales es doblar el objeto por ahí."""
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    e = bpy.data.objects.new(nombre or obj.name + "-bisagra", None)
    bpy.context.scene.collection.objects.link(e)
    e.empty_display_size = 0.005
    if obj.parent is not None:
        e.parent = obj.parent
        e.matrix_parent_inverse = obj.matrix_parent_inverse.copy()
    rot = mw.to_quaternion().to_matrix().to_4x4()
    e.matrix_world = Matrix.Translation(Vector(punto)) @ rot
    bpy.context.view_layer.update()
    obj.parent = e
    obj.matrix_parent_inverse = e.matrix_world.inverted()
    obj.matrix_world = mw
    e["reposo"] = list(e.rotation_euler)
    return e


def todos(objs):
    """Los objetos y todo lo que cuelga de ellos."""
    vistos, pila = [], list(objs)
    while pila:
        o = pila.pop()
        if o in vistos:
            continue
        vistos.append(o)
        pila += list(o.children)
    return vistos


# ---------------------------------------------------------------- el muñeco articulado

class Muneco:
    """La figurita (gorra mostaza, chamarra turquesa) con articulaciones: cuerpo, cabeza, brazos, codos y ojos.
    Origen al pie, mira hacia -Y. Igual que taller.figurita, pero se puede mover cuadro por cuadro."""

    def __init__(self, nombre="muneco", chamarra=None, gorra=None, escala=1.0):
        P = t.PALETA
        chamarra = chamarra or "#2A8C93"
        gorra = gorra or "#B0860E"
        pl = t.plastico
        piel, jean = pl("#D9A07A", 0.5, 0.2), pl("#3D4A5C", 0.55, 0.15)
        ch, ch_osc = pl(chamarra, 0.42), pl("#1F6A70", 0.45)
        tenis, suela = pl("#F3E6CF", 0.45), pl("#4A4038", 0.6, 0.1)
        oscuro, pelo, g = pl("#1E1A17", 0.3), pl("#3A2A20", 0.6, 0.1), pl(gorra, 0.5, 0.12)
        n = nombre
        self.nombre = n
        self.raiz = pivote(n, (0, 0, 0))
        self.cuerpo = pivote(n + "-p-cuerpo", (0, 0, 0.0022), self.raiz)
        self.pecho = pivote(n + "-p-pecho", (0, 0, 0.0172), self.cuerpo)
        self.cuello = pivote(n + "-p-cuello", (0, 0, 0.0305), self.pecho)

        def cap(nom, r, a, b_, mat):
            o = t.capsula(nom, r, 0, a, b_, mat)
            return [o, bpy.data.objects[nom + "-a"], bpy.data.objects[nom + "-b"]]

        base = t.cilindro(n + "-base", 0.0105, 0.0022, (0, 0, 0.0011), pl("#4A4038", 0.4), v=48, bisel=0.0006)
        colgar([base], self.raiz)
        piernas = []
        for s_ in (-1, 1):
            x = s_ * 0.0028
            piernas.append(t.caja(n + f"-suela{s_}", (0.0047, 0.0079, 0.0012), (x, -0.0009, 0.0028), suela, bisel=0.0005))
            piernas.append(t.caja(n + f"-tenis{s_}", (0.0043, 0.0074, 0.0027), (x, -0.0008, 0.0042), tenis, bisel=0.0012,
                                  segmentos=4))
            piernas += cap(n + f"-pierna{s_}", 0.0022, (x, 0, 0.0055), (x * 0.95, 0, 0.0162), jean)
        piernas.append(t.caja(n + "-cadera", (0.0102, 0.0062, 0.0034), (0, 0, 0.0172), jean, bisel=0.0014, segmentos=4))
        colgar(piernas, self.cuerpo)
        torso = [t.caja(n + "-torso", (0.0118, 0.0074, 0.0118), (0, 0, 0.0238), ch, bisel=0.0034, segmentos=5),
                 t.caja(n + "-resorte", (0.0121, 0.0077, 0.0016), (0, 0, 0.0184), ch_osc, bisel=0.0007),
                 t.caja(n + "-cierre", (0.0006, 0.0004, 0.0108), (0, -0.0037, 0.0238), pl("#F3E6CF", 0.3)),
                 t.cilindro(n + "-cuello-ch", 0.0038, 0.0022, (0, 0, 0.0301), ch_osc, v=32, bisel=0.0008)]
        colgar(torso, self.pecho)
        self.hombro, self.codo = {}, {}
        for s_ in (-1, 1):
            hombro, codo, muneca = (s_ * 0.0064, 0, 0.0278), (s_ * 0.0077, -0.0005, 0.0222), (s_ * 0.0073, -0.0018, 0.0172)
            self.hombro[s_] = pivote(n + f"-p-hombro{s_}", hombro, self.pecho)
            self.codo[s_] = pivote(n + f"-p-codo{s_}", codo, self.hombro[s_])
            colgar(cap(n + f"-brazo{s_}", 0.0021, hombro, codo, ch), self.hombro[s_])
            d = Vector(muneca) - Vector(codo)
            mano = Vector(muneca) + d.normalized() * 0.0014
            colgar(cap(n + f"-antebrazo{s_}", 0.0019, codo, muneca, ch)
                   + [t.esfera(n + f"-mano{s_}", 0.0017, tuple(mano), piel, 2, (0.95, 1, 1.05))], self.codo[s_])
        cabeza = [t.cilindro(n + "-cuello", 0.0022, 0.002, (0, 0, 0.0315), piel, v=24),
                  t.esfera(n + "-cabeza", 0.0047, (0, 0, 0.0352), piel, 3, (1, 0.96, 1.06)),
                  t.esfera(n + "-pelo", 0.0048, (0, 0.0012, 0.0347), pelo, 3, (1.02, 1, 0.86))]
        self.ojos = []
        for s_ in (-1, 1):
            cabeza.append(t.esfera(n + f"-oreja{s_}", 0.0011, (s_ * 0.0046, 0.0003, 0.0347), piel, 2, (0.5, 0.9, 1.1)))
            ojo = t.esfera(n + f"-ojo{s_}", 0.00048, (s_ * 0.0017, -0.0043, 0.0357), oscuro, 2)
            self.ojos.append(ojo)
            cabeza.append(ojo)
            cabeza.append(t.caja(n + f"-ceja{s_}", (0.0014, 0.0004, 0.00035), (s_ * 0.0017, -0.0042, 0.0365), pelo,
                                 rot=(0, s_ * math.radians(-8), 0)))
        cabeza += [t.esfera(n + "-nariz", 0.0007, (0, -0.0047, 0.0347), piel, 2),
                   t.caja(n + "-boca", (0.0017, 0.0004, 0.0003), (0, -0.0043, 0.0334), pl("#8A4636", 0.4)),
                   t.esfera(n + "-gorra", 0.0052, (0, 0.0003, 0.0381), g, 3, (1.0, 1.02, 0.66)),
                   t.caja(n + "-visera", (0.0072, 0.0056, 0.0008), (0, -0.0056, 0.0372), g, bisel=0.00035,
                          rot=(math.radians(-8), 0, 0)),
                   t.esfera(n + "-boton", 0.0006, (0, 0.0003, 0.0415), g, 2)]
        self.boca = bpy.data.objects[n + "-boca"]
        colgar(cabeza, self.cuello)
        self.raiz.scale = (escala, escala, escala)
        self.escala = escala
        self.lugar = (0.0, 0.0, 0.0006)
        self.giro = 0.0
        self.reposo()

    # -- poses (ángulos en grados)
    def reposo(self):
        for p in [self.cuerpo, self.pecho, self.cuello] + list(self.hombro.values()) + list(self.codo.values()):
            p.rotation_euler = (0, 0, 0)
        self.cuerpo.scale = (1, 1, 1)
        for o in self.ojos:
            o.scale = (1, 1, 1)
        self.boca.scale = (1, 1, 1)

    def pon(self, x, y, giro=None, z=0.0006):
        self.lugar = (x, y, z)
        if giro is not None:
            self.giro = giro
        self.raiz.location = self.lugar
        self.raiz.rotation_euler = (0, 0, math.radians(self.giro))

    def brazo(self, s_, alza=0.0, adelante=0.0, codo=0.0, gira=0.0):
        """s_ = -1 izquierdo, 1 derecho. alza: hacia el lado; adelante: hacia el frente; codo: doblar."""
        self.hombro[s_].rotation_euler = (math.radians(-adelante), math.radians(-s_ * alza), math.radians(s_ * gira))
        self.codo[s_].rotation_euler = (math.radians(-codo), 0, 0)

    def cabeza(self, giro=0.0, inclina=0.0, asiente=0.0):
        self.cuello.rotation_euler = (math.radians(asiente), math.radians(inclina), math.radians(giro))

    def tronco(self, adelante=0.0, lado=0.0, giro=0.0):
        self.cuerpo.rotation_euler = (math.radians(-adelante), math.radians(lado), math.radians(giro))

    def aplasta(self, k):
        """k > 0 chaparro y ancho (al caer de un brinco); k < 0 estirado (al despegar)."""
        self.cuerpo.scale = (1 + k * 0.5, 1 + k * 0.5, 1 - k)

    def ojos_(self, abiertos=1.0):
        for o in self.ojos:
            o.scale = (1, 1, max(0.12, abiertos))

    def parpadea(self, tt, cada=2.7, fase=0.3):
        """Parpadeo de un cuadro cada tantos segundos."""
        k = (tt / cada + fase) % 1.0
        self.ojos_(0.12 if k < 0.045 else 1.0)

    def asombro(self, u):
        self.boca.scale = (1 - 0.45 * u, 1, 1 + 4 * u)

    def salto(self, tt, t0, dura=0.33, alto=0.008, desde=None, hasta=None, giro=None):
        """Brinco de juguete movido a mano: se agacha, sube en arco, cae y se aplasta.
        desde/hasta: (x, y) del brinco; giro: (grados al despegar, grados al caer). Fuera del brinco no toca nada,
        salvo el giro (antes queda en giro[0] y después en giro[1])."""
        u = (tt - t0) / dura
        x0, y0 = desde or self.lugar[:2]
        x1, y1 = hasta or (x0, y0)
        z0 = self.lugar[2]
        if giro is not None:
            g = giro[0] if u < 0 else giro[1] if u > 1 else mezcla(giro[0], giro[1], suave(u))
            self.raiz.rotation_euler = (0, 0, math.radians(g))
        if u < -0.25:
            self.raiz.location = (x0, y0, z0)
            return False
        if u < 0:  # se agacha antes de saltar
            self.raiz.location = (x0, y0, z0)
            self.aplasta(0.18 * suave((u + 0.25) / 0.25))
            return False
        if u <= 1:
            x, y = mezcla(x0, x1, suave(u)), mezcla(y0, y1, suave(u))
            self.raiz.location = (x, y, z0 + alto * 4 * u * (1 - u))
            self.aplasta(-0.12 * math.sin(math.pi * u))
            return True
        # cae y se aplasta, luego se recupera
        self.raiz.location = (x1, y1, z0)
        v = (u - 1) * dura / 0.25
        if v < 1.5:
            self.aplasta(0.2 * math.exp(-3 * v) * math.cos(4 * v))
        return False

    def objetos(self):
        return todos([self.raiz])


# ---------------------------------------------------------------- región que cambia

def _caja_pantalla(s, objs):
    cam = s.camera
    xs, ys = [], []
    for o in objs:
        if o.type not in ("MESH", "CURVE", "FONT"):
            continue
        mw = o.matrix_world
        for c in o.bound_box:
            v = world_to_camera_view(s, cam, mw @ Vector(c))
            if v.z <= 0:
                return None  # algo queda detrás de la cámara: mejor el cuadro completo
            xs.append(v.x)
            ys.append(v.y)
    if not xs:
        return (0, 0, 0, 0)
    return min(xs), max(xs), min(ys), max(ys)


def region(s, toma):
    """Rectángulo (fracciones del cuadro) donde se mueve algo durante toda la toma, o None si es casi todo."""
    objs = todos(toma.actores)
    x0 = y0 = 9.0
    x1 = y1 = -9.0
    for i in range(0, toma.n, 2):
        toma.pose(i / FPS)
        bpy.context.view_layer.update()
        c = _caja_pantalla(s, objs)
        if c is None:
            return None
        if c == (0, 0, 0, 0):
            continue
        x0, x1, y0, y1 = min(x0, c[0]), max(x1, c[1]), min(y0, c[2]), max(y1, c[3])
    if x1 < x0:
        return (0.0, 0.0, 0.0, 0.0)
    mi, md, mb, ma = toma.margen
    x0, x1, y0, y1 = max(0, x0 - mi), min(1, x1 + md), max(0, y0 - mb), min(1, y1 + ma)
    if (x1 - x0) * (y1 - y0) > 0.72:
        return None
    return x0, x1, y0, y1


def _huella(s, objs, estado=None):
    h = hashlib.md5()
    h.update(repr(sorted((estado or {}).items())).encode())
    for o in objs + [s.camera]:
        for fila in o.matrix_world:
            h.update(("%.6f,%.6f,%.6f,%.6f" % tuple(fila)).encode())
        h.update(repr((tuple(o.scale), o.hide_render)).encode())
    cd = s.camera.data
    h.update(("%.5f %.3f" % (cd.dof.focus_distance, cd.lens)).encode())
    return h.hexdigest()


def _mascara(w, h, orilla, bordes):
    """Máscara blanca con orilla difuminada, salvo en los lados que tocan el borde del cuadro."""
    from PIL import Image
    import numpy as np
    m = np.ones((h, w), dtype=np.float32)
    izq, der, arr, aba = bordes
    o = max(1, orilla)
    ramp = (np.arange(o, dtype=np.float32) + 0.5) / o
    if not izq:
        m[:, :o] *= ramp[None, :]
    if not der:
        m[:, w - o:] *= ramp[::-1][None, :]
    if not arr:
        m[:o, :] *= ramp[:, None]
    if not aba:
        m[h - o:, :] *= ramp[::-1][:, None]
    return Image.fromarray((m * 255).astype("uint8"), "L")


def rodar(s, toma, carpeta, solo=None):
    """Renderiza los cuadros de la toma en carpeta/NNN.jpg y guarda carpeta/meta.json."""
    from PIL import Image
    os.makedirs(carpeta, exist_ok=True)
    r = s.render
    c = s.cycles
    c.seed = 11
    c.use_animated_seed = False
    r.use_persistent_data = True
    W, H = r.resolution_x, r.resolution_y
    objs = todos(toma.actores)
    reg = None if toma.completo else region(s, toma)
    if reg == (0.0, 0.0, 0.0, 0.0):
        reg = (0.45, 0.55, 0.45, 0.55)
    placa = None
    if reg is not None:
        toma.pose(0.0)
        bpy.context.view_layer.update()
        ruta = os.path.join(carpeta, "placa.png")
        r.use_border = False
        t.render(s, ruta)
        placa = Image.open(ruta).convert("RGB")
        px0, px1 = int(math.floor(reg[0] * W)), int(math.ceil(reg[1] * W))
        py0, py1 = int(math.floor(reg[2] * H)), int(math.ceil(reg[3] * H))
        r.use_border = True
        r.use_crop_to_border = True
        r.border_min_x, r.border_max_x = px0 / W, px1 / W
        r.border_min_y, r.border_max_y = py0 / H, py1 / H
        print(f"REGION {toma.id}: {px1 - px0}x{py1 - py0} de {W}x{H} ({(px1 - px0) * (py1 - py0) / (W * H):.0%})", flush=True)
    else:
        r.use_border = False
        print(f"REGION {toma.id}: cuadro completo", flush=True)
    previa, hechos, mascara = None, 0, None
    crudo = os.path.join(carpeta, "_cuadro.png")
    for i in range(toma.n):
        if solo is not None and i not in solo:
            continue
        tt = i / FPS
        toma.pose(tt)
        bpy.context.view_layer.update()
        destino = os.path.join(carpeta, f"{i:03d}.jpg")
        huella = _huella(s, objs, toma.estado)
        if huella == previa and i > 0 and os.path.exists(os.path.join(carpeta, f"{i - 1:03d}.jpg")):
            shutil.copyfile(os.path.join(carpeta, f"{i - 1:03d}.jpg"), destino)
            continue
        previa = huella
        t.render(s, crudo)
        im = Image.open(crudo).convert("RGB")
        if placa is not None:
            if mascara is None or mascara.size != im.size:
                orilla = max(4, int(0.012 * W))
                mascara = _mascara(im.size[0], im.size[1], orilla,
                                   (px0 <= 0, px1 >= W, py1 >= H, py0 <= 0))
            cuadro = placa.copy()
            cuadro.paste(im, (px0, H - py0 - im.size[1]), mascara)
            im = cuadro
        im.save(destino, quality=93)
        hechos += 1
    if os.path.exists(crudo):
        os.remove(crudo)
    meta = {"id": toma.id, "n": toma.n, "fps": FPS, "eventos": sorted(toma.eventos, key=lambda e: e["t"]),
            "region": reg, "renderizados": hechos}
    json.dump(meta, open(os.path.join(carpeta, "meta.json"), "w"), indent=1)
    r.use_border = False
    return meta
