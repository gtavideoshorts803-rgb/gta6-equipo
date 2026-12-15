"""Piezas de cada escena de «La ciudad de cartón»: refri, tabla, caja de zapatos, pasillo, tranvía, engranes,
mapas de papel, trenecito, losetas, manguera, popote, marco, anuncio, bloque y letrero.
Todo a escala de maqueta, en metros. Lo usa tomas.py.
"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import taller as t
from taller import PALETA as P, T


# ---------------------------------------------------------------- utilidades

def malla_plana(nombre, puntos, mats, grueso=T, borde=True):
    """Figura plana de cartón (contorno en XY) con grueso real y canto corrugado."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in puntos]
    bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        if p.normal.z < 0:
            p.flip()
    o = t._obj(nombre, me, mats)
    so = o.modifiers.new("grueso", "SOLIDIFY")
    so.thickness = grueso
    so.offset = -1.0
    so.material_offset = 1
    so.material_offset_rim = 2 if borde else 0
    return o


def mats_carton(frente=None):
    return [frente or t.carton("cara"), t.carton("crudo"), t.canto()]


def pared(nombre, w, h, frente=None, huecos=(), loc=(0, 0, 0), giro=0.0):
    """Pared de cartón (plano XZ, frente hacia -Y) con huecos rectangulares (x0, x1, z0, z1)."""
    xs = sorted({-w / 2, w / 2, *[v for hh in huecos for v in hh[:2]]})
    zs = sorted({0, h, *[v for hh in huecos for v in hh[2:]]})
    bm = bmesh.new()
    vs = [[bm.verts.new((x, 0, z)) for z in zs] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(a < cx < b and c < cz < d for a, b, c, d in huecos):
                continue
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        if p.normal.y > 0:
            p.flip()
    o = t._obj(nombre, me, mats_carton(frente))
    so = o.modifiers.new("grueso", "SOLIDIFY")
    so.thickness = T
    so.offset = 1.0
    so.material_offset = 1
    so.material_offset_rim = 2
    o.location = loc
    o.rotation_euler = (0, 0, giro)
    return o


def vidrio(color="#EEE8DC", tinte=0.0):
    k = f"vidrio-{color}-{tinte}"
    if k in t._mats:
        return t._mats[k]
    m, nt, nodes, links, b = t._nodos(k)
    b.inputs["Base Color"].default_value = t.lin(color)
    b.inputs["Roughness"].default_value = 0.03
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.5
    t._mats[k] = m
    return m


def canica(nombre, r, loc, color, malla=None):
    """Canica de vidrio con un listón de color adentro. Si se da una malla, la comparte (más rápido)."""
    if malla is None:
        o = t.esfera(nombre, r, loc, vidrio(), 3)
        nucleo = t.esfera(nombre + "-nucleo", r * 0.55, loc, t.plastico(color, 0.2), 2, (1, 0.35, 1))
        return [o, nucleo]
    o = bpy.data.objects.new(nombre, malla[0])
    n = bpy.data.objects.new(nombre + "-n", malla[1])
    for x in (o, n):
        bpy.context.scene.collection.objects.link(x)
        x.location = loc
    n.data = malla[1]
    return [o, n]


# ---------------------------------------------------------------- escena 2: refri y tabla

def mini_edificio(nombre, w, d, h, color, luz=1.0):
    return t.edificio(nombre, w=w, d=d, h=h, color=color, ventanas=(2, max(2, round(h / 0.018))), luz=luz,
                      tanque=False)


def refri(nombre="refri", w=0.13, d=0.11, h=0.25, puerta=100, lleno=True, semilla=3, quitar=()):
    """Refri de caja de cartón forrado de crema, abierto, con repisas llenas de pedacitos de ciudad."""
    rng = random.Random(semilla)
    crema = t.cartulina(P["crema"])
    crudo = t.carton("crudo")
    piezas = []
    piezas.append(t.caja(nombre + "-fondo", (w, T, h), (0, d / 2 - T / 2, h / 2), crema))
    for s in (-1, 1):
        piezas.append(t.caja(nombre + f"-lado{s}", (T, d, h), (s * (w / 2 - T / 2), 0, h / 2), crema))
    piezas.append(t.caja(nombre + "-techo", (w, d, T), (0, 0, h - T / 2), crema))
    piezas.append(t.caja(nombre + "-piso", (w, d, T * 3), (0, 0, T * 1.5), crema))
    # adentro va forrado de cartón crudo y lleva una luz fría arriba
    piezas.append(t.caja(nombre + "-forro", (w - 2 * T - 0.001, 0.0008, h - 4 * T), (0, d / 2 - T - 0.0005, h / 2), crudo))
    piezas.append(t.caja(nombre + "-foco", (w * 0.4, d * 0.25, 0.003), (0, d * 0.1, h - T - 0.002),
                         t.luz_calida(5.0, "#E9F3FF")))
    repisas = [0.012, 0.075, 0.135, 0.19]
    for i, z in enumerate(repisas[1:]):
        piezas.append(t.caja(nombre + f"-repisa{i}", (w - 2 * T, d - T, 0.0025), (0, -T / 2, z), vidrio("#DDEFF0")))
    # puerta (gira sobre la orilla izquierda)
    ancho_p = w
    pu = []
    pu.append(t.caja(nombre + "-puerta", (ancho_p, 2 * T, h), (ancho_p / 2, -T, h / 2), crema, bisel=0.001))
    pu.append(t.caja(nombre + "-puerta-dentro", (ancho_p - 0.012, 0.0008, h - 0.012), (ancho_p / 2, 0.0005, h / 2), crudo))
    for k, z in enumerate((0.06, 0.13, 0.2)):
        pu.append(t.caja(nombre + f"-puerta-repisa{k}", (ancho_p - 0.016, 0.018, 0.012), (ancho_p / 2, 0.009, z),
                         t.cartulina(P["crema"])))
    pu.append(t.cilindro(nombre + "-jaladera", 0.002, 0.07, (ancho_p - 0.012, -2.4 * T - 0.004, h * 0.62),
                         t.plastico("#9AA3A8", 0.25), v=16, bisel=0.0005))
    puerta_o = t.padre(pu, nombre + "-puerta-g", loc=(-w / 2, -d / 2, 0), rot=(0, 0, math.radians(-puerta)))
    piezas.append(puerta_o)
    # lo de adentro: edificitos, palmeritas y coches apretados
    if lleno:
        k = 0
        for i, z in enumerate(repisas):
            x = -w / 2 + T + 0.004
            while x < w / 2 - T - 0.02:
                ww = rng.choice([0.018, 0.022, 0.026])
                alto = repisas[i + 1] - z - 0.006 if i + 1 < len(repisas) else 0.045
                hh = alto * rng.uniform(0.75, 0.98)
                nom = f"{nombre}-mini{k}"
                if k not in quitar:
                    tipo = rng.random()
                    if tipo < 0.62:
                        e = mini_edificio(nom, ww, 0.02, hh, rng.choice([P["coral"], P["turquesa"], P["mostaza"], P["crema"]]))
                        e.location = (x + ww / 2, rng.uniform(-0.015, 0.025), z + 0.0012)
                        e.rotation_euler = (0, 0, math.radians(rng.uniform(-8, 8)))
                    elif tipo < 0.82:
                        e = t.palmera(nom, alto=hh * 0.9 / 0.45, hojas=6)
                        e.scale = (0.45, 0.45, 0.45)
                        e.location = (x + ww / 2, rng.uniform(-0.01, 0.02), z + 0.0012)
                    else:
                        e = t.coche(nom, rng.choice([P["coral"], P["mostaza"], P["turquesa"]]), escala=0.38)
                        e.location = (x + ww / 2, rng.uniform(-0.02, 0.02), z + 0.0012)
                        e.rotation_euler = (0, 0, math.radians(rng.uniform(60, 120)))
                    piezas.append(e)
                x += ww + 0.003
                k += 1
    return t.padre(piezas, nombre)


def tabla(nombre="tabla", w=0.11, d=0.07):
    """Tabla de picar de madera clara con agujero para colgar."""
    o = t.caja(nombre, (w, d, 0.009), (0, 0, 0.0045), t.madera("#C89B68", 9, "tabla-madera"), bisel=0.003)
    hueco = t.cilindro(nombre + "-hueco", 0.006, 0.03, (w / 2 - 0.013, 0, 0.0045))
    bo = o.modifiers.new("hueco", "BOOLEAN")
    bo.object = hueco
    bo.operation = "DIFFERENCE"
    hueco.hide_render = True
    o.modifiers.move(o.modifiers.find("hueco"), 0)
    return t.padre([o, hueco], nombre + "-g")


# ---------------------------------------------------------------- escena 3: antes

def caja_zapatos(nombre="zapatos", w=0.16, d=0.1, h=0.09, puerta=0.0, tapa=P["coral"], abierta=False):
    """Caja de zapatos hecha edificio: puerta recortada al frente (gira en grados) y tapa de otro color."""
    frente = t.carton("cara", "#B98A5E")
    pw, ph = 0.026, 0.05
    piezas = [pared(nombre + "-frente", w, h, frente, [(-pw / 2, pw / 2, 0.0, ph)], loc=(0, -d / 2, 0))]
    if not abierta:
        piezas.append(pared(nombre + "-atras", w, h, frente, loc=(0, d / 2, 0), giro=math.pi))
    piezas.append(pared(nombre + "-izq", d, h, frente, loc=(-w / 2, 0, 0), giro=-math.pi / 2))
    piezas.append(pared(nombre + "-der", d, h, frente, loc=(w / 2, 0, 0), giro=math.pi / 2))
    tapa_p = [t.caja(nombre + "-tapa", (w + 0.008, d + 0.008, 0.004), (0, 0, h + 0.002), t.cartulina(tapa), bisel=0.0008)]
    for s in (-1, 1):
        tapa_p.append(t.caja(nombre + f"-tapa-lado{s}", (w + 0.008, 0.002, 0.022), (0, s * (d / 2 + 0.004), h - 0.009),
                             t.cartulina(tapa), bisel=0.0005))
        tapa_p.append(t.caja(nombre + f"-tapa-lado2{s}", (0.002, d + 0.008, 0.022), (s * (w / 2 + 0.004), 0, h - 0.009),
                             t.cartulina(tapa), bisel=0.0005))
    tg = t.padre(tapa_p, nombre + "-tapa-g")
    if abierta:  # la tapa queda recargada a un lado
        tg.location = (w / 2 + 0.095, 0.03, -h + 0.0205)
    piezas.append(tg)
    # etiqueta lisa de la caja (sin letras)
    piezas.append(t.caja(nombre + "-etq", (0.05, 0.0005, 0.018), (0.045, -d / 2 - 0.0003, 0.062), t.cartulina(P["crema"])))
    piezas.append(t.caja(nombre + "-dintel", (pw + 0.01, 0.004, 0.004), (0, -d / 2 - 0.002, ph + 0.002), t.carton("oscuro")))
    hoja = [t.caja(nombre + "-puerta", (pw, 0.0025, ph - 0.001), (pw / 2, 0, ph / 2), t.cartulina(P["turquesa"]), bisel=0.0004),
            t.esfera(nombre + "-perilla", 0.0013, (pw - 0.005, -0.0025, ph * 0.48), t.metal("#D8B46A", 0.3), 2)]
    piezas.append(t.padre(hoja, nombre + "-puerta-g", loc=(-pw / 2, -d / 2 - 0.0013, 0), rot=(0, 0, math.radians(-puerta))))
    if not abierta:
        piezas.append(t.caja(nombre + "-oscuro", (w - 0.01, d - 0.01, h - 0.005), (0, 0.004, h / 2), t.plastico("#120D0A", 0.9, 0)))
    return t.padre(piezas, nombre)


def pasillo_zigzag(nombre="zigzag", tramos=5, largo=0.07, ancho=0.034, alto=0.05):
    """Pasillo en zigzag de paredes de cartón crudo. Empieza en el origen y avanza hacia +Y.
    Devuelve el grupo y el punto donde termina."""
    piezas = []
    p = Vector((0, 0, 0))
    for i in range(tramos):
        ang = math.radians(45 if i % 2 == 0 else -45)
        d = Vector((math.sin(ang), math.cos(ang), 0))
        n = Vector((d.y, -d.x, 0))  # a la derecha
        centro = p + d * (largo / 2)
        vuelta_ini = None if i == 0 else ("R" if i % 2 == 0 else "L")
        vuelta_fin = None if i == tramos - 1 else ("L" if i % 2 == 0 else "R")
        for s_ in (-1, 1):
            def ext(v):
                if v is None:
                    return 0.0
                afuera = (v == "L" and s_ == 1) or (v == "R" and s_ == -1)
                return ancho / 2 if afuera else -ancho / 2
            e0, e1 = ext(vuelta_ini), ext(vuelta_fin)
            c = centro + n * (s_ * ancho / 2) + d * ((e1 - e0) / 2)
            piezas.append(pared(f"{nombre}-{i}{s_}", largo + e0 + e1 + T, alto, t.carton("cara"), loc=tuple(c),
                                giro=math.pi / 2 - ang + (math.pi if s_ < 0 else 0)))
        p = p + d * largo
    return t.padre(piezas, nombre), p


def vias(nombre, largo, loc=(0, 0, 0), giro=0.0, metal=True):
    """Vía de tren: dos rieles de alambre sobre durmientes de palito."""
    piezas = []
    n = int(largo / 0.011)
    for i in range(n):
        piezas.append(t.caja(f"{nombre}-dur{i}", (0.028, 0.005, 0.0025), (0, -largo / 2 + i * 0.011 + 0.005, 0.00125),
                             t.madera("#8C6440", 30, "durmiente")))
    for s in (-1, 1):
        piezas.append(t.caja(f"{nombre}-riel{s}", (0.0018, largo, 0.002), (s * 0.0085, 0, 0.0035),
                             t.metal("#B9B4AA", 0.3)))
    return t.padre(piezas, nombre, loc=loc, rot=(0, 0, giro))


def tranvia(nombre="tranvia", color=None, escala=1.0):
    """Tranvía de cartón pintado con ventanas recortadas, techo, trole de alambre y ruedas."""
    color = color or P["coral"]
    largo, ancho, alto = 0.12, 0.032, 0.036
    cart = t.cartulina(color)
    huecos = [(-largo / 2 + 0.012 + k * 0.02, -largo / 2 + 0.026 + k * 0.02, 0.016, 0.03) for k in range(5)]
    piezas = []
    for s in (-1, 1):
        piezas.append(pared(f"{nombre}-lado{s}", largo, alto, cart, huecos, loc=(0, s * ancho / 2, 0.006),
                            giro=0 if s < 0 else math.pi))
    hf = [(-0.009, 0.009, 0.016, 0.03)]
    for s in (-1, 1):
        piezas.append(pared(f"{nombre}-frente{s}", ancho, alto, cart, hf, loc=(s * largo / 2, 0, 0.006),
                            giro=-s * math.pi / 2))
    piezas.append(t.caja(f"{nombre}-piso", (largo, ancho, T), (0, 0, 0.0075), t.carton("oscuro")))
    piezas.append(t.caja(f"{nombre}-techo", (largo + 0.008, ancho + 0.006, 0.004), (0, 0, 0.006 + alto + 0.002),
                         t.cartulina(P["crema"]), bisel=0.0015))
    piezas.append(t.caja(f"{nombre}-franja", (largo + 0.001, ancho + 0.0012, 0.004), (0, 0, 0.012), t.cartulina(P["crema"])))
    piezas.append(t.caja(f"{nombre}-luz", (largo - 0.02, 0.006, 0.0015), (0, 0, 0.006 + alto - 0.002),
                         t.luz_calida(4.0, "#FFE2B0")))
    piezas.append(t.caja(f"{nombre}-forro", (largo - 0.008, ancho - 0.008, 0.001), (0, 0, 0.006 + alto - 0.0008),
                         t.carton("crudo")))
    # trole
    piezas.append(t.caja(f"{nombre}-trole", (0.0012, 0.0012, 0.026), (-0.01, 0, 0.054), t.plastico("#2B2420", 0.4),
                         rot=(0, math.radians(40), 0)))
    piezas.append(t.caja(f"{nombre}-trole-base", (0.01, 0.008, 0.003), (-0.018, 0, 0.0445), t.plastico("#2B2420", 0.4)))
    for x in (-0.04, 0.04):
        for s in (-1, 1):
            piezas.append(t.cilindro(f"{nombre}-rueda{x}{s}", 0.0045, 0.003, (x, s * 0.0085, 0.0045),
                                     t.plastico("#2B2420", 0.5), v=20, rot=(math.radians(90), 0, 0)))
    return t.padre(piezas, nombre, escala=escala)


def engrane(nombre, r=0.03, dientes=12, loc=(0, 0, 0), giro=0.0, color=None, cara=1):
    """Engrane de cartón recortado (de pie, en el plano XZ) con su eje de palillo."""
    pts = []
    n = dientes * 4
    for i in range(n):
        a = i / n * math.tau + giro
        rr = r if (i % 4) in (1, 2) else r * 0.8
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    frente = t.cartulina(color) if color else t.carton("cara")
    o = malla_plana(nombre, pts, mats_carton(frente))
    hueco = t.cilindro(nombre + "-h", r * 0.12, 0.02, (0, 0, 0))
    bo = o.modifiers.new("hueco", "BOOLEAN")
    bo.object = hueco
    bo.operation = "DIFFERENCE"
    hueco.hide_render = True
    radios = []
    for k in range(4):
        a = k * math.pi / 2 + giro + math.pi / 4
        c = t.cilindro(f"{nombre}-v{k}", r * 0.22, 0.02, (math.cos(a) * r * 0.48, math.sin(a) * r * 0.48, 0))
        c.hide_render = True
        b2 = o.modifiers.new(f"v{k}", "BOOLEAN")
        b2.object = c
        b2.operation = "DIFFERENCE"
        radios.append(c)
    eje = t.cilindro(nombre + "-eje", r * 0.1, 0.03, (0, 0, -0.012), t.madera("#D9B98A", 40), v=12)
    # cara=1: lo pintado mira hacia -Y; cara=-1: hacia +Y
    return t.padre([o, hueco, eje] + radios, nombre + "-g", loc=loc, rot=(math.radians(90 * cara), 0, 0))


def tex_cargando(n=8, activo=0):
    """Ícono de «cargando» en papel: círculo de puntos, uno más oscuro (sin letras)."""
    ruta = os.path.join(t.TEX, f"cargando-{activo}.png")
    if os.path.exists(ruta):
        return ruta
    Image, ImageDraw, ImageFont, ImageFilter = t._pil()
    W = 600
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([10, 10, W - 10, W - 10], fill=(243, 230, 207, 255))
    for k in range(n):
        a = k / n * math.tau - math.pi / 2
        rr = 34 if k == activo else 26
        x, y = W / 2 + math.cos(a) * 190, W / 2 + math.sin(a) * 190
        alfa = 255 if k == activo else 90 + int(120 * ((activo - k) % n) / n)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(43, 36, 32, alfa))
    im.save(ruta)
    return ruta


def disco_cargando(nombre="cargando", r=0.025, activo=0, palillo=0.04):
    m, nt, nodes, links, b = t._nodos(nombre + f"-mat{activo}")
    tx = nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(tex_cargando(8, activo), check_existing=True)
    links.new(tx.outputs["Color"], b.inputs["Base Color"])
    links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.85
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=r)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = t._obj(nombre, me, [m])
    uv = me.uv_layers.new(name="uv")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vv = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (vv.x / (2 * r) + 0.5, vv.y / (2 * r) + 0.5)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.location = (0, 0, palillo + r)
    so = o.modifiers.new("g", "SOLIDIFY")
    so.thickness = 0.0004
    p = t.cilindro(nombre + "-palillo", 0.0011, palillo + r, (0, 0.0012, (palillo + r) / 2), t.madera("#D9B98A", 40), v=10)
    return t.padre([o, p], nombre + "-g")


# ---------------------------------------------------------------- escena 4: mapas de papel

def tex_mapa(nombre, semilla, tierra="#E8D2A6", mar="#7FC4BB", caminos=P["coral"], W=1600, H=1100, islas=1):
    """Mapa inventado pintado en papel: islas de forma libre, caminos y manchas de parque. No es ningún mapa real."""
    ruta = os.path.join(t.TEX, f"mapa-{nombre}.png")
    if os.path.exists(ruta):
        return ruta
    Image, ImageDraw, ImageFont, ImageFilter = t._pil()
    rng = np.random.default_rng(semilla)
    im = Image.new("RGB", (W, H), tuple(int(mar[i:i + 2], 16) for i in (1, 3, 5)))
    d = ImageDraw.Draw(im)
    # olitas del mar
    for _ in range(160):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        d.arc([x, y, x + 40, y + 16], 200, 340, fill=(160, 214, 206), width=3)
    tc = tuple(int(tierra[i:i + 2], 16) for i in (1, 3, 5))
    centros = [(W * 0.48, H * 0.5)] if islas == 1 else [(W * 0.42, H * 0.52), (W * 0.78, H * 0.3)]
    escalas = [1.0] if islas == 1 else [0.85, 0.38]
    for (cx, cy), e in zip(centros, escalas):
        n = 90
        fases = rng.uniform(0, math.tau, 5)
        pts = []
        for i in range(n):
            a = i / n * math.tau
            r = 1 + 0.18 * math.sin(2 * a + fases[0]) + 0.1 * math.sin(3 * a + fases[1]) + 0.06 * math.sin(5 * a + fases[2])
            r += 0.03 * math.sin(11 * a + fases[3])
            pts.append((cx + math.cos(a) * r * W * 0.32 * e, cy + math.sin(a) * r * H * 0.36 * e))
        d.polygon(pts, fill=tc, outline=(120, 96, 70))
        d.line(pts + [pts[0]], fill=(120, 96, 70), width=5)
        # parques
        for _ in range(int(7 * e) + 2):
            px, py = cx + rng.normal(0, W * 0.09 * e), cy + rng.normal(0, H * 0.1 * e)
            rr = rng.uniform(25, 60) * e
            d.ellipse([px - rr, py - rr * 0.7, px + rr, py + rr * 0.7], fill=(146, 186, 120))
        # caminos
        cc = tuple(int(caminos[i:i + 2], 16) for i in (1, 3, 5))
        for _ in range(int(6 * e) + 2):
            x0, y0 = cx + rng.normal(0, W * 0.12 * e), cy + rng.normal(0, H * 0.12 * e)
            ang = rng.uniform(0, math.tau)
            segs = [(x0, y0)]
            for k in range(6):
                ang += rng.normal(0, 0.4)
                x0 += math.cos(ang) * 60 * e
                y0 += math.sin(ang) * 60 * e
                segs.append((x0, y0))
            d.line(segs, fill=cc, width=9, joint="curve")
    # papel: fibras y doblez
    arr = np.asarray(im, np.float32)
    arr += rng.normal(0, 5, arr.shape[:2])[..., None]
    for x in (W // 3, 2 * W // 3):
        arr[:, x - 2:x + 2] *= 0.92
    arr[H // 2 - 2:H // 2 + 2, :] *= 0.92
    Image.fromarray(np.uint8(np.clip(arr, 0, 255))).save(ruta)
    return ruta


def mapa(nombre, w, d, semilla, islas=1, loc=(0, 0, 0), giro=0.0):
    """Hoja de mapa de papel con dobleces suaves, apoyada en la mesa."""
    ruta = tex_mapa(nombre, semilla, islas=islas)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=24, y_segments=16, size=0.5)
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        z = 0.0015 * (abs(math.sin((x + 0.5) * 3 * math.pi)) ** 0.5) + 0.002 * max(0, abs(y) - 0.35)
        v.co = Vector((x * w, y * d, z + 0.0004))
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = t._obj(nombre, me, [t.imagen(nombre, ruta, rugo=0.8)])
    uv = me.uv_layers.new(name="uv")
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            vv = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (vv.x / w + 0.5, vv.y / d + 0.5)
    so = o.modifiers.new("g", "SOLIDIFY")
    so.thickness = 0.0003
    o.location = loc
    o.rotation_euler = (0, 0, giro)
    return o


def puerta_carretera(nombre="puerta-carr", ancho=0.07, alto=0.08):
    """Una puerta de cartón con su marco, plantada a media carretera."""
    piezas = [pared(nombre + "-marco", ancho, alto, t.carton("cara"), [(-ancho / 2 + 0.008, ancho / 2 - 0.008, 0.0, alto - 0.01)])]
    piezas.append(t.caja(nombre + "-hoja", (ancho - 0.016, 0.0025, alto - 0.011), (0, -0.001, (alto - 0.01) / 2),
                         t.cartulina(P["turquesa"]), bisel=0.0005))
    piezas.append(t.esfera(nombre + "-perilla", 0.0018, (ancho / 2 - 0.016, -0.004, alto * 0.45), t.metal("#D8B46A", 0.3), 2))
    for s in (-1, 1):
        piezas.append(t.caja(nombre + f"-pata{s}", (0.006, 0.03, 0.006), (s * ancho / 2, 0.01, 0.003), t.carton("oscuro")))
    return t.padre(piezas, nombre)


# ---------------------------------------------------------------- escena 5: trenecito y losetas

def tramo(nombre, largo=0.075, loc=(0, 0, 0), giro=0.0, alto=0.0):
    """Tramo de vía de madera de juguete, con sus dos canales."""
    base = t.caja(nombre, (0.034, largo, 0.009), (0, 0, 0.0045), t.madera("#D2A877", 7, "via-madera"), bisel=0.0012)
    piezas = [base]
    for s in (-1, 1):
        piezas.append(t.caja(nombre + f"-canal{s}", (0.0035, largo - 0.002, 0.0012), (s * 0.0125, 0, 0.0088),
                             t.madera("#7E5A38", 7, "via-canal")))
    piezas.append(t.cilindro(nombre + "-perno", 0.0035, 0.007, (0, largo / 2 + 0.003, 0.0045), t.madera("#D2A877", 7, "via-madera"),
                             v=16))
    return t.padre(piezas, nombre + "-g", loc=(loc[0], loc[1], loc[2] + alto), rot=(0, 0, giro))


def tren(nombre="tren", vagones=2, loc=(0, 0, 0), giro=0.0, inclina=0.0):
    """Trenecito de madera pintada: locomotora con chimenea y vagones. Avanza hacia +Y."""
    piezas = []
    rueda = t.plastico(P["mostaza"], 0.4)
    def ruedas(pref, y):
        for yy in (y - 0.012, y + 0.012):
            for s in (-1, 1):
                piezas.append(t.cilindro(f"{pref}-r{yy:.3f}{s}", 0.0065, 0.005, (s * 0.0125, yy, 0.0075), rueda, v=24,
                                         rot=(0, math.radians(90), 0), bisel=0.001))
    # locomotora
    y0 = 0.0
    loco = t.plastico(P["coral"], 0.35, 0.5)
    piezas.append(t.caja(nombre + "-chasis", (0.024, 0.05, 0.01), (0, y0, 0.012), t.madera("#5B3A26", 6, "tren-chasis"), bisel=0.0015))
    piezas.append(t.cilindro(nombre + "-caldera", 0.0105, 0.032, (0, y0 + 0.009, 0.0275), loco, v=32, rot=(math.radians(90), 0, 0),
                             bisel=0.002))
    piezas.append(t.caja(nombre + "-cabina", (0.025, 0.02, 0.026), (0, y0 - 0.014, 0.03), loco, bisel=0.002))
    piezas.append(t.caja(nombre + "-techo", (0.029, 0.024, 0.004), (0, y0 - 0.014, 0.045), t.plastico(P["sombra"], 0.4), bisel=0.0012))
    piezas.append(t.cilindro(nombre + "-chimenea", 0.004, 0.014, (0, y0 + 0.019, 0.042), t.plastico(P["sombra"], 0.4), v=20, bisel=0.001))
    piezas.append(t.esfera(nombre + "-faro", 0.003, (0, y0 + 0.0255, 0.0275), t.luz_calida(3, "#FFF1C9"), 2))
    ruedas(nombre + "-loco", y0)
    # vagones
    for k in range(vagones):
        yv = y0 - 0.06 * (k + 1)
        col = [P["turquesa"], P["mostaza"], P["coral"]][k % 3]
        piezas.append(t.caja(f"{nombre}-v{k}", (0.024, 0.048, 0.01), (0, yv, 0.012), t.madera("#5B3A26", 6, "tren-chasis"), bisel=0.0015))
        piezas.append(t.caja(f"{nombre}-v{k}-caja", (0.026, 0.044, 0.018), (0, yv, 0.026), t.plastico(col, 0.35, 0.5), bisel=0.002))
        piezas.append(t.cilindro(f"{nombre}-v{k}-enganche", 0.0015, 0.014, (0, yv + 0.029, 0.012), t.metal("#8A8A84", 0.3), v=10,
                                 rot=(math.radians(90), 0, 0)))
        ruedas(f"{nombre}-v{k}", yv)
    return t.padre(piezas, nombre, loc=loc, rot=(inclina, 0, giro))


def loseta(nombre, lado=0.06, semilla=1, loc=(0, 0, 0), alto=0.0, giro=0.0, contenido=True, color_calle=True):
    """Loseta de ciudad: cuadro de cartón con su pedazo de calle y uno o dos edificitos."""
    rng = random.Random(semilla)
    piezas = [t.caja(nombre, (lado, lado, 0.004), (0, 0, 0.002), t.carton("cara"), bisel=0.0005)]
    if color_calle:
        piezas.append(t.caja(nombre + "-calle", (lado * 0.36, lado, 0.0006), (0, 0, 0.0043), t.cartulina("#4A484C")))
        piezas.append(t.caja(nombre + "-linea", (0.0012, lado * 0.3, 0.0003), (0, 0, 0.0048), t.cartulina(P["crema"])))
    if contenido:
        for s in (-1, 1):
            if rng.random() < 0.85:
                h = rng.uniform(0.03, 0.07)
                ww = lado * 0.3
                e = mini_edificio(f"{nombre}-e{s}", ww, ww, h, rng.choice([P["coral"], P["turquesa"], P["mostaza"], P["crema"]]))
                e.location = (s * lado * 0.33, rng.uniform(-0.01, 0.01), 0.004)
                e.rotation_euler = (0, 0, math.pi / 2 * s)
                piezas.append(e)
            elif rng.random() < 0.9:
                pl = t.palmera(f"{nombre}-p{s}", alto=0.05, hojas=6)
                pl.location = (s * lado * 0.33, 0, 0.004)
                piezas.append(pl)
    return t.padre(piezas, nombre + "-g", loc=(loc[0], loc[1], loc[2] + alto), rot=(0, 0, giro))


# ---------------------------------------------------------------- escena 6: manguera y popote

def manguera(nombre="manguera", chorro=True, n=46, semilla=4):
    """Manguera de bomberos roja enrollada con boquilla de latón y un chorro de canicas."""
    rng = random.Random(semilla)
    cu = bpy.data.curves.new(nombre, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER")
    pts = []
    for i in range(10):
        a = i / 9 * math.tau * 1.4
        r = 0.05 - i * 0.002
        pts.append((math.cos(a) * r - 0.04, math.sin(a) * r + 0.02, 0.006 + i * 0.0006))
    pts += [(0.02, -0.02, 0.008), (0.045, -0.016, 0.02), (0.058, -0.013, 0.044)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, co in zip(sp.bezier_points, pts):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.bevel_depth = 0.0065
    cu.bevel_resolution = 6
    cu.resolution_u = 24
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    o.scale = (1, 1, 1)
    m, nt, nodes, links, b = t._nodos(nombre + "-tela")
    v = t._coord(nodes, links)
    tejido = t._ruido(nodes, links, v, 900.0, 3, 0.6)
    b.inputs["Base Color"].default_value = t.lin("#A3261B")
    b.inputs["Roughness"].default_value = 0.7
    b.inputs["Sheen Weight"].default_value = 0.4
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    links.new(tejido.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    cu.materials.append(m)
    piezas = [o]
    laton = t.metal("#C9A55A", 0.25)
    boca = Vector(pts[-1])
    dirb = (Vector(pts[-1]) - Vector(pts[-2])).normalized()
    q = dirb.to_track_quat("Z", "Y").to_euler()
    for k, (rr, ll, off) in enumerate([(0.0085, 0.012, 0.004), (0.0065, 0.016, 0.016), (0.0045, 0.008, 0.027)]):
        c = t.cilindro(f"{nombre}-boq{k}", rr, ll, tuple(boca + dirb * off), laton, v=32, bisel=0.0008)
        c.rotation_euler = q
        piezas.append(c)
    if chorro:
        sal = boca + dirb * 0.032
        malla = None
        cols = [P["turquesa"], P["coral"], P["mostaza"], P["crema"], "#5E8F4C"]
        for i in range(n):
            u = (i + rng.random() * 0.6) / n
            abre = 0.004 + 0.02 * u
            x = sal.x + dirb.x * 0.45 * u + rng.uniform(-abre, abre)
            y = sal.y + dirb.y * 0.45 * u + rng.uniform(-abre, abre)
            z = sal.z + dirb.z * 0.45 * u - 0.18 * u * u + rng.uniform(-abre, abre)
            ob = canica(f"{nombre}-can{i}", 0.0058, (x, y, z), cols[i % len(cols)])
            piezas += ob
    return t.padre(piezas, nombre + "-g")


def tex_rayas(nombre, a=P["crema"], b=P["coral"], n=6):
    ruta = os.path.join(t.TEX, f"rayas-{nombre}.png")
    if os.path.exists(ruta):
        return ruta
    Image, ImageDraw, ImageFont, ImageFilter = t._pil()
    W, H = 512, 2048
    im = Image.new("RGB", (W, H), tuple(int(a[i:i + 2], 16) for i in (1, 3, 5)))
    d = ImageDraw.Draw(im)
    cb = tuple(int(b[i:i + 2], 16) for i in (1, 3, 5))
    paso = H / (n * 2)
    for k in range(n * 2 + 2):
        y = k * paso
        d.polygon([(0, y), (W, y + paso * 0.9), (W, y + paso * 1.5), (0, y + paso * 0.6)], fill=cb)
    im.save(ruta)
    return ruta


def popote(nombre="popote", largo=0.15, gota=True):
    """Popote de rayas acostado en diagonal, con una sola canica asomándose."""
    c = t.cilindro(nombre, 0.0032, largo, (0, 0, 0), None, v=32)
    m, nt, nodes, links, b = t._nodos(nombre + "-mat")
    v = t._coord(nodes, links)
    ola = nodes.new("ShaderNodeTexWave")
    ola.wave_type = "BANDS"
    ola.bands_direction = "DIAGONAL"
    ola.inputs["Scale"].default_value = 2 * math.pi / (10 * 0.014)
    links.new(v, ola.inputs["Vector"])
    rampa = nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.interpolation = "CONSTANT"
    rampa.color_ramp.elements[0].color = t.lin(P["crema"])
    rampa.color_ramp.elements[1].position = 0.55
    rampa.color_ramp.elements[1].color = t.lin(P["coral"])
    links.new(ola.outputs["Fac"], rampa.inputs["Fac"])
    links.new(rampa.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Coat Weight"].default_value = 0.4
    c.data.materials.append(m)
    hueco = t.cilindro(nombre + "-h", 0.0027, largo + 0.01, (0, 0, 0))
    bo = c.modifiers.new("hueco", "BOOLEAN")
    bo.object = hueco
    bo.operation = "DIFFERENCE"
    hueco.hide_render = True
    piezas = [c, hueco]
    # se acuesta: la punta de salida queda hacia +Y y un poco arriba
    g = t.padre(piezas, nombre + "-tubo", rot=(math.radians(-80), 0, 0))
    g.location = (0, 0, 0.0165)
    salida = Vector((0, largo / 2 * math.sin(math.radians(80)), 0.0165 + largo / 2 * math.cos(math.radians(80))))
    todo = [g]
    if gota:
        todo += canica(nombre + "-can", 0.003, tuple(salida + Vector((0, 0.006, -0.0045))), P["turquesa"])
    soporte = t.caja(nombre + "-soporte", (0.012, 0.006, 0.016), (0, -largo * 0.3, 0.006), t.carton("cara"))
    todo.append(soporte)
    return t.padre(todo, nombre + "-g")


# ---------------------------------------------------------------- escena 7: el marco

def marco(nombre="marco", w=0.07, h=0.05, borde=0.008, pata=0.03, color=None):
    """Ventanita de cartón (marco rectangular) parada en dos patitas: es la cámara."""
    frente = t.cartulina(color) if color else t.carton("cara")
    piezas = [pared(nombre + "-cuadro", w, h, frente, [(-w / 2 + borde, w / 2 - borde, borde, h - borde)], loc=(0, 0, pata))]
    for s in (-1, 1):
        piezas.append(t.caja(nombre + f"-pata{s}", (0.004, 0.004, pata), (s * (w / 2 - 0.006), T / 2, pata / 2), t.madera("#D9B98A", 40)))
        piezas.append(t.caja(nombre + f"-pie{s}", (0.012, 0.018, 0.003), (s * (w / 2 - 0.006), T / 2, 0.0015), t.carton("oscuro")))
    # esquinitas pintadas, como visor de cámara
    for sx in (-1, 1):
        for sz in (0, 1):
            x = sx * (w / 2 - borde - 0.002)
            z = pata + (borde + 0.002 if sz == 0 else h - borde - 0.002)
            piezas.append(t.caja(f"{nombre}-esq{sx}{sz}a", (0.008, 0.0006, 0.0014), (x - sx * 0.003, -0.0004, z), t.cartulina(P["mostaza"])))
            piezas.append(t.caja(f"{nombre}-esq{sx}{sz}b", (0.0014, 0.0006, 0.008), (x, -0.0004, z + (0.003 if sz == 0 else -0.003)),
                                 t.cartulina(P["mostaza"])))
    return t.padre(piezas, nombre)


# ---------------------------------------------------------------- escena 8: anuncio y bloque

def tex_anuncio(puntos=False, W=1800, H=900):
    """Anuncio inventado (sol, mar, palmera, un vaso de agua de coco): sin letras ni marcas.
    puntos=True lo imprime en puntitos de medio tono, como se ve de cerca."""
    ruta = os.path.join(t.TEX, f"anuncio-{'puntos' if puntos else 'liso'}.png")
    if os.path.exists(ruta):
        return ruta
    Image, ImageDraw, ImageFont, ImageFilter = t._pil()
    base = Image.new("RGB", (W, H), (242, 200, 120))
    d = ImageDraw.Draw(base)
    for k in range(10):
        c = (int(242 - k * 4), int(200 - k * 9), int(120 - k * 4))
        d.rectangle([0, k * H * 0.06, W, (k + 1) * H * 0.06], fill=c)
    d.ellipse([W * 0.62, H * 0.12, W * 0.86, H * 0.6], fill=(240, 120, 90))
    d.rectangle([0, H * 0.58, W, H], fill=(63, 167, 160))
    for k in range(9):
        y = H * 0.62 + k * H * 0.045
        d.arc([W * 0.05 + k * 37, y, W * 0.35 + k * 37, y + 30], 200, 340, fill=(160, 220, 212), width=8)
    d.polygon([(W * 0.0, H), (W * 0.55, H), (W * 0.42, H * 0.82), (W * 0.1, H * 0.8)], fill=(243, 230, 207))
    tr = [(W * 0.2, H * 0.92), (W * 0.23, H * 0.5), (W * 0.27, H * 0.3)]
    d.line(tr, fill=(90, 60, 40), width=26)
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.55
        d.ellipse([W * 0.27 + math.cos(a) * 140 - 120, H * 0.3 + math.sin(a) * 50 + 20, W * 0.27 + math.cos(a) * 140 + 120,
                   H * 0.3 + math.sin(a) * 50 + 80], fill=(70, 130, 70))
    # vaso
    d.polygon([(W * 0.48, H * 0.4), (W * 0.58, H * 0.4), (W * 0.565, H * 0.85), (W * 0.495, H * 0.85)], fill=(250, 244, 230))
    d.rectangle([W * 0.483, H * 0.4, W * 0.577, H * 0.47], fill=(232, 176, 74))
    d.line([(W * 0.54, H * 0.4), (W * 0.6, H * 0.18)], fill=(240, 120, 90), width=14)
    if not puntos:
        base.save(ruta)
        return ruta
    # medio tono: cada canal en su retícula de puntos
    paso = 18
    arr = np.asarray(base, np.float32) / 255
    out = Image.new("RGB", (W, H), (250, 246, 236))
    dd = ImageDraw.Draw(out, "RGBA")
    tintas = [((0, 160, 200, 200), 15, 0), ((220, 40, 120, 200), 75, 1), ((250, 210, 0, 200), 0, 2), ((30, 26, 24, 230), 45, None)]
    for color, ang, canal in tintas:
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        for gy in range(-H // paso - 4, (W + H) // paso + 4):
            for gx in range(-H // paso - 4, (W + H) // paso + 4):
                x = gx * paso * ca - gy * paso * sa
                y = gx * paso * sa + gy * paso * ca
                if not (0 <= x < W and 0 <= y < H):
                    continue
                px = arr[int(y), int(x)]
                k_ = 1 - px.max()
                if canal is None:
                    val = k_ * 0.8
                else:
                    val = ((1 - px[canal]) - k_) / max(1e-3, 1 - k_)
                rr = paso * 0.62 * math.sqrt(max(0.0, min(1.0, val)))
                if rr > 0.6:
                    dd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color)
    out.save(ruta)
    return ruta


def anuncio(nombre="anuncio", w=0.12, h=0.06, puntos=False, patas=0.06):
    """Espectacular de carretera: tablero de cartón con su anuncio impreso, sobre dos patas de palito."""
    ruta = tex_anuncio(puntos)
    img = t.imagen(nombre + ("-p" if puntos else "-l"), ruta, rugo=0.7)
    tablero = t.caja(nombre + "-tablero", (w, 0.002, h), (0, 0, patas + h / 2), img)
    uv = tablero.data.uv_layers.new(name="uv")
    for poly in tablero.data.polygons:
        for li in poly.loop_indices:
            vv = tablero.data.vertices[tablero.data.loops[li].vertex_index].co
            uv.data[li].uv = (vv.x / w + 0.5, vv.z / h + 0.5)
    piezas = [tablero, t.caja(nombre + "-respaldo", (w + 0.006, 0.003, h + 0.006), (0, 0.0025, patas + h / 2), t.carton("cara"))]
    for s in (-1, 1):
        piezas.append(t.caja(nombre + f"-pata{s}", (0.004, 0.004, patas + h * 0.5), (s * w * 0.3, 0.005, (patas + h * 0.5) / 2),
                             t.madera("#D9B98A", 40)))
    piezas.append(t.caja(nombre + "-pasillo", (w, 0.012, 0.0015), (0, -0.005, patas - 0.002), t.carton("oscuro")))
    for k in range(3):
        piezas.append(t.esfera(nombre + f"-foco{k}", 0.0022, ((k - 1) * w * 0.33, -0.012, patas + h + 0.004),
                               t.luz_calida(4, "#FFE0A8"), 2))
    return t.padre(piezas, nombre)


def bloque(nombre="bloque", w=0.08, d=0.08, h=0.16):
    """Edificio de lejos: casi un bloque de cartón crudo, sin ventanas."""
    return t.caja(nombre, (w, d, h), (0, 0, h / 2), t.carton("cara"), bisel=0.0015)


# ---------------------------------------------------------------- escena 10: el letrero

def letrero_hex(nombre="hex", ancho=0.2, alto=0.06, focos=True, patas=True):
    """Letrero de cartón pintado con letras recortadas HEX RECORDS y foquitos alrededor."""
    piezas = [t.caja(nombre + "-tablero", (ancho, 0.004, alto), (0, 0, alto / 2), t.cartulina(P["sombra"]), bisel=0.001)]
    piezas.append(t.caja(nombre + "-orilla", (ancho + 0.008, 0.003, alto + 0.008), (0, 0.003, alto / 2), t.carton("oscuro")))
    cu = bpy.data.curves.new(nombre + "-letras", "FONT")
    cu.body = "HEX RECORDS"
    cu.font = bpy.data.fonts.load(t.FUENTE_MARCA, check_existing=True)
    cu.size = alto * 0.36
    cu.extrude = 0.0012
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    letras = bpy.data.objects.new(nombre + "-letras", cu)
    bpy.context.scene.collection.objects.link(letras)
    letras.rotation_euler = (math.radians(90), 0, 0)
    letras.location = (0, -0.0035, alto / 2)
    cu.materials.append(t.luz_calida(3.5, "#7EE8DF"))
    piezas.append(letras)
    if focos:
        n = 16
        for k in range(n):
            u = k / n
            per = 2 * (ancho + alto)
            dist = u * per
            if dist < ancho:
                x, z = -ancho / 2 + dist, alto + 0.0
            elif dist < ancho + alto:
                x, z = ancho / 2, alto - (dist - ancho)
            elif dist < 2 * ancho + alto:
                x, z = ancho / 2 - (dist - ancho - alto), 0
            else:
                x, z = -ancho / 2, dist - 2 * ancho - alto
            piezas.append(t.esfera(f"{nombre}-f{k}", 0.0026, (x, -0.004, z), t.luz_calida(6, "#FFD08A"), 2))
    for s in ((-1, 1) if patas else ()):
        piezas.append(t.caja(nombre + f"-pata{s}", (0.005, 0.005, 0.05), (s * ancho * 0.35, 0.004, -0.025), t.madera("#D9B98A", 40)))
    return t.padre(piezas, nombre)
