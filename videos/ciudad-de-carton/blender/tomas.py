"""Las tomas de «La ciudad de cartón»: una imagen por idea del guion (y unos cuadros de stop motion).

Uso:
  source ~/.maqueta3d/env.sh
  $MAQUETA_PY -I blender/tomas.py --tomas 01a,01b --calidad prueba|final [--salida out/blender] [--blend]

Cada toma arma su escena desde cero con las piezas de taller.py y guarda <salida>/<calidad>/<toma>.png.
"""
import argparse
import math
import os
import random
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import taller as t  # noqa: E402
import piezas as pz  # noqa: E402
from taller import PALETA as P  # noqa: E402

TOMAS = {}


def toma(*ids):
    """Registra una toma. Si lleva varios ids, son cuadros de stop motion: la función recibe el número de cuadro."""
    def reg(f):
        for k, i in enumerate(ids):
            TOMAS[i] = (f, k)
        return f
    return reg


# ---------------------------------------------------------------- la ciudad

COLORES = [P["coral"], P["turquesa"], P["mostaza"], P["crema"], None, P["coral"], P["crema"], P["turquesa"], None,
           P["mostaza"]]


def fila_edificios(lado, y0, y1, frente_x=0.073, modo="fachada", semilla=1, alto=(0.13, 0.30), luz=1.0,
                   pintado=True, saltar=()):
    """Edificios en fila a un lado de la calle (lado -1 izquierda, 1 derecha), de y0 a y1, con el frente a la calle."""
    rng = random.Random(semilla)
    y = y0
    k = 0
    hechos = []
    while y < y1 - 0.04:
        w = rng.choice([0.06, 0.07, 0.08, 0.09, 0.1])
        w = min(w, y1 - y)
        d = rng.choice([0.07, 0.08, 0.1])
        h = rng.uniform(*alto)
        col = COLORES[(k * 3 + semilla) % len(COLORES)]
        cols = max(2, round(w / 0.03))
        filas = max(3, round(h / 0.036))
        nombre = f"ed{'I' if lado < 0 else 'D'}{semilla}-{k}"
        if k not in saltar:
            e = t.edificio(nombre, w=w, d=d, h=h, color=col, ventanas=(cols, filas), luz=luz * rng.uniform(0.7, 1.2),
                           modo=modo, pintado=pintado and col is not None,
                           toldo=rng.choice([None, None, P["coral"], P["turquesa"]]) if h < 0.2 else None)
            # pegado a mano: nunca queda perfecto
            e.location = (lado * (frente_x + d / 2 + rng.uniform(0, 0.003)), y + w / 2, 0)
            e.rotation_euler = (math.radians(rng.uniform(-0.5, 0.5)), math.radians(rng.uniform(-0.6, 0.6)),
                                (math.pi / 2 if lado < 0 else -math.pi / 2) + math.radians(rng.uniform(-1.5, 1.5)))
            e["w"], e["d"], e["h"] = w, d, h  # para doblarlo en las tomas animadas
            hechos.append(e)
        y += w + 0.003
        k += 1
    return hechos


def ciudad_calle(modo="fachada", fondo=True, luz=1.0, coches=True, palmeras_lejos=True, palmeras=True):
    """La calle principal con edificios a los dos lados, palmeras, un coche y un edificio que cierra la calle."""
    t.calle("calle", largo=0.52, ancho=0.09, loc=(0, 0.06, 0), cruce=(0.6,))
    # a la izquierda se abre una calle que cruza: por ahí entra la luz de la lámpara
    izq = fila_edificios(-1, 0.055, 0.30, modo=modo, semilla=1, luz=luz)
    t.calle("cruce", largo=0.3, ancho=0.09, loc=(-0.22, 0.0, -0.0001), giro=math.pi / 2, cruce=())
    der = fila_edificios(1, -0.06, 0.30, modo=modo, semilla=2, luz=luz)
    if fondo:
        e = t.edificio("cierre", w=0.2, d=0.1, h=0.33, color=P["turquesa"], ventanas=(6, 9), luz=luz, modo="completo",
                       tanque=True)
        e.location = (0, 0.38, 0)
        e2 = t.edificio("cierre2", w=0.12, d=0.09, h=0.24, color=P["mostaza"], ventanas=(3, 6), luz=luz, modo="completo")
        e2.location = (-0.17, 0.36, 0)
        e3 = t.edificio("cierre3", w=0.12, d=0.09, h=0.27, color=P["coral"], ventanas=(3, 7), luz=luz, modo="completo")
        e3.location = (0.17, 0.37, 0)
    for i, (x, y) in enumerate([(-0.058, 0.09), (0.058, 0.13), (-0.058, 0.21), (0.058, 0.26)]):
        if (y > 0.15 and not palmeras_lejos) or not palmeras:
            continue
        p = t.palmera(f"palmera{i}", alto=0.1 + 0.02 * (i % 2), giro=i * 0.7)
        p.location = (x, y, 0.0045)
        p.rotation_euler = (0, 0, 0 if x < 0 else math.pi)
    for i, (x, y) in enumerate([(-0.062, 0.0), (0.062, 0.06), (-0.062, 0.14), (0.062, 0.2), (-0.062, 0.27)]):
        f = t.farol(f"farol{i}", alto=0.062)
        f.location = (x, y, 0.0045)
        f.rotation_euler = (0, 0, 0 if x < 0 else math.pi)
    sem = t.semaforo("semaforo")
    sem.location = (0.06, 0.02, 0.0045)
    sem.rotation_euler = (0, 0, math.radians(8))
    if coches:
        c = t.coche("coche1", P["coral"])
        c.location = (0.02, 0.13, 0.0006)
        c.rotation_euler = (0, 0, math.radians(90))
        c2 = t.coche("coche2", P["mostaza"])
        c2.location = (-0.022, 0.24, 0.0006)
        c2.rotation_euler = (0, 0, math.radians(-90))
    return izq, der


def ambiente(lampara=(-0.55, -0.45, 0.75), objetivo=(0, 0.05, 0.05), fuerza=1.0, focos=0.55, utiles=True):
    t.mesa(utiles=utiles)
    t.taller(profundo=1.3, alto_focos=focos)
    t.luces(objetivo=objetivo, fuerza=fuerza, lampara=lampara)


LAMPARA_CALLE = dict(lampara=(-0.6, -0.2, 0.5), objetivo=(0, 0.02, 0.02), focos=1.0)


def ciudad_fondo(y=0.36, semilla=5, x0=-0.32, x1=0.32, alto=(0.12, 0.26)):
    """Una fila de edificios completos al fondo de la mesa: sale borrosa detrás de lo que se explica."""
    rng = random.Random(semilla)
    x = x0
    k = 0
    while x < x1:
        w = rng.choice([0.07, 0.08, 0.1, 0.12])
        h = rng.uniform(*alto)
        e = t.edificio(f"fondo{semilla}-{k}", w=w, d=0.08, h=h, color=COLORES[(k * 7 + semilla) % len(COLORES)] or P["crema"],
                       ventanas=(max(2, round(w / 0.03)), max(3, round(h / 0.036))), modo="completo",
                       luz=rng.uniform(0.8, 1.2))
        e.location = (x + w / 2, y + rng.uniform(-0.02, 0.02), 0)
        e.rotation_euler = (0, 0, math.radians(rng.uniform(-3, 3)))
        x += w + 0.004
        k += 1
    for i in range(3):
        pl = t.palmera(f"fondo-palmera{semilla}{i}", alto=0.11, giro=i)
        pl.location = (x0 + 0.12 + i * 0.22, y - 0.07, 0)


def figura(x, y, giro=0.0, pose="quieto", nombre="figurita", escala=1.0, **kw):
    f = t.figurita(nombre, pose=pose, escala=escala, **kw)
    f.location = (x, y, 0.0006)
    f.rotation_euler = (0, 0, math.radians(giro))
    return f


def letrero(texto, x, y, z=0.0, ancho=0.05, palillo=0.03, giro=0.0, inclina=0.0, fondo=None, tinta=None, plano=False):
    """Etiqueta de papel con palillo clavado en una bolita de plastilina (o acostada, si plano)."""
    e = t.etiqueta(texto, ancho=ancho, palillo=0.0 if plano else palillo, fondo=fondo, tinta=tinta)
    if plano:
        e.location = (x, y, z + 0.0006)
        e.rotation_euler = (math.radians(-90), 0, math.radians(giro))
        return e
    e.location = (x, y, z + 0.003)
    e.rotation_euler = (math.radians(inclina), 0, math.radians(giro))
    t.esfera(f"plastilina-{texto}", 0.0045, (x, y + 0.0012, z + 0.002), t.plastico(P["coral"], 0.7, 0), 2, (1, 1, 0.6))
    return e


# ---------------------------------------------------------------- escena 1: la ciudad de cartón

@toma("01a")
def t01a(s, k):
    """«Mira esta ciudad. Parece completa, ¿verdad?» (también es la portada)."""
    ambiente(**LAMPARA_CALLE)
    ciudad_calle()
    figura(0, 0.0, -12)
    t.camara(s, (0.003, -0.2, 0.09), (0, 0.0, 0.02), lente=35, foco=0.212, f=11)


@toma("01b")
def t01b(s, k):
    """«Pues dale la vuelta: puro cartón.» Por detrás de las fachadas: cartón crudo, palitos y cinta."""
    ambiente(utiles=False, **LAMPARA_CALLE)
    ciudad_calle()
    figura(0, 0.0, -12)
    t.camara(s, (-0.42, 0.4, 0.19), (-0.07, 0.14, 0.07), lente=33, foco=0.42, f=10)


@toma("01c")
def t01c(s, k):
    """«GTA 6 hace algo parecido: lo que no estás viendo, tu consola no lo dibuja.»"""
    ambiente(**LAMPARA_CALLE)
    ciudad_calle()
    figura(0, 0.0, -12)
    letrero("GTA 6", -0.055, 0.025, ancho=0.09, palillo=0.07, giro=-63)
    t.camara(s, (-0.3, -0.2, 0.33), (-0.03, 0.06, 0.03), lente=32, foco=0.47, f=11)


# ---------------------------------------------------------------- escena 2: el refri y la tabla

def cocina(k_quitar=(), con_tabla=True, en_tabla=0):
    ambiente(lampara=(-0.55, -0.35, 0.6), objetivo=(0, 0.04, 0.08), focos=0.7)
    ciudad_fondo()
    r = pz.refri(quitar=k_quitar)
    r.location = (-0.07, 0.07, 0)
    r.rotation_euler = (0, 0, math.radians(12))
    if con_tabla:
        tb = pz.tabla()
        tb.location = (0.085, -0.03, 0)
        tb.rotation_euler = (0, 0, math.radians(-14))
        # lo que ya se sacó del refri
        for i in range(en_tabla):
            e = pz.mini_edificio(f"en-tabla{i}", 0.022, 0.02, 0.04 + 0.01 * i, [P["coral"], P["turquesa"], P["mostaza"]][i % 3])
            e.location = (0.065 + i * 0.03, -0.035 + i * 0.008, 0.009)
            e.rotation_euler = (0, 0, math.radians(-14 + 6 * i))
    return r


@toma("02a")
def t02a(s, k):
    """«El juego pide más de 200 GB.» El refri lleno de pedacitos de ciudad."""
    cocina(con_tabla=False)
    letrero("+200 GB", 0.0, -0.04, ancho=0.065, palillo=0.1, giro=-8)
    t.camara(s, (0.0, -0.34, 0.15), (-0.045, 0.05, 0.115), lente=35, foco=0.38, f=8)


@toma("02b")
def t02b(s, k):
    """«La memoria de una PS5 es de 16 GB.» Una tabla de picar chiquita."""
    cocina(en_tabla=0)
    letrero("16 GB", 0.095, -0.025, z=0.009, ancho=0.05, palillo=0.03, giro=-12)
    letrero("PS5", 0.055, -0.045, z=0.009, ancho=0.03, palillo=0.012, giro=-20, fondo=P["turquesa"], tinta=P["crema"])
    t.camara(s, (0.11, -0.23, 0.12), (0.08, -0.025, 0.025), lente=40, foco=0.25, f=8)


@toma("02c-1", "02c-2", "02c-3")
def t02c(s, k):
    """«Es como un refri lleno y una tabla de picar chiquita: solo sacas lo que vas a cocinar.»
    Stop motion: la figurita saca un edificito del refri y lo pone en la tabla."""
    cocina(k_quitar=(1,), en_tabla=1 if k < 2 else 2)
    pasos = [(-0.03, -0.04, 30), (0.02, -0.06, 80), (0.06, -0.07, 120)]
    x, y, g = pasos[k]
    figura(x, y, g, pose="carga" if k < 2 else "quieto")
    if k < 2:
        e = pz.mini_edificio("cargado", 0.022, 0.02, 0.045, P["turquesa"])
        e.location = (x, y - 0.001, 0.043)
        e.rotation_euler = (0, 0, math.radians(g))
    t.camara(s, (0.04, -0.3, 0.14), (0.01, -0.01, 0.05), lente=35, foco=0.3, f=9)


# ---------------------------------------------------------------- escena 3: las trampas de antes

@toma("03a-1", "03a-2", "03a-3", "03a-4")
def t03a(s, k):
    """«Antes, los juegos hacían trampa. Puertas lentísimas.» La puerta se abre poquito a poquito."""
    ambiente(lampara=(-0.5, -0.4, 0.55), objetivo=(0, 0.05, 0.04), focos=0.6)
    ciudad_fondo(y=0.4)
    z = pz.caja_zapatos(puerta=[0, 14, 32, 55][k])
    z.location = (0, 0.06, 0)
    figura(0.034, -0.012, 150)
    t.camara(s, (0.09, -0.19, 0.06), (0.005, 0.03, 0.035), lente=38, foco=0.2, f=8)


@toma("03b")
def t03b(s, k):
    """«Pasillos en zigzag.»"""
    ambiente(lampara=(-0.5, -0.3, 0.6), objetivo=(0, 0.1, 0.0), focos=0.6)
    g, fin = pz.pasillo_zigzag(tramos=5)
    g.location = (0, -0.06, 0)
    figura(0.0, -0.075, 180)
    t.camara(s, (0.02, -0.25, 0.27), (0.0, 0.07, 0.0), lente=33, foco=0.36, f=9)


@toma("03c")
def t03c(s, k):
    """«Un tranvía donde no pasaba nada.» Tranvía en una mesa vacía; adentro, la figurita esperando."""
    ambiente(lampara=(-0.5, -0.45, 0.55), objetivo=(0, 0.0, 0.03), focos=0.6)
    pz.vias("vias", 0.6, loc=(0, 0.02, 0), giro=math.radians(90))
    tr = pz.tranvia(escala=1.4)
    tr.location = (0.0, 0.02, 0.005)
    f = figura(0.012, 0.02, -30, escala=0.8)
    f.location = (0.012, 0.022, 0.005 + 0.0075 * 1.4 + 0.0021)
    t.camara(s, (0.07, -0.2, 0.06), (0.0, 0.02, 0.035), lente=40, foco=0.21, f=8)


@toma("03d-1", "03d-2")
def t03d(s, k):
    """«No era suspenso: era el disco, cargando a escondidas.» Detrás de la puerta: engranes y el «cargando»."""
    ambiente(lampara=(0.5, 0.75, 0.7), objetivo=(0, 0.06, 0.04), focos=0.6, fuerza=0.7)
    z = pz.caja_zapatos(puerta=12, abierta=True)
    z.location = (0, 0.06, 0)
    giro = k * math.radians(15)
    pz.engrane("eng1", r=0.026, dientes=12, loc=(-0.035, 0.07, 0.045), giro=giro, color=P["mostaza"], cara=-1)
    pz.engrane("eng2", r=0.018, dientes=8, loc=(0.0065, 0.072, 0.034), giro=-giro * 1.5 + 0.2, color=P["turquesa"], cara=-1)
    pz.engrane("eng3", r=0.014, dientes=6, loc=(0.03, 0.074, 0.06), giro=giro * 2, color=P["coral"], cara=-1)
    d = pz.disco_cargando(r=0.016, activo=k * 2, palillo=0.025)
    d.location = (0.045, 0.07, 0.0)
    d.rotation_euler = (0, 0, math.radians(180))
    figura(0.016, -0.02, 165)
    t.camara(s, (0.1, 0.33, 0.13), (0.0, 0.06, 0.04), lente=38, foco=0.3, f=8)


# ---------------------------------------------------------------- escena 4: un mapa del doble

@toma("04a")
def t04a(s, k):
    """«Pero este mapa es más o menos el doble que el de GTA 5.» Dos mapas inventados de papel."""
    ambiente(lampara=(-0.5, -0.3, 0.8), objetivo=(0, 0.03, 0.0), focos=0.6)
    pz.mapa("mapa6", 0.2, 0.14, semilla=61, islas=2, loc=(-0.012, 0.115, 0), giro=math.radians(4))
    pz.mapa("mapa5", 0.141, 0.099, semilla=52, islas=1, loc=(0.02, -0.025, 0.0004), giro=math.radians(-6))
    letrero("GTA 6", -0.06, 0.062, z=0.0015, ancho=0.07, plano=True, giro=4, fondo=P["sombra"], tinta=P["crema"])
    letrero("GTA 5", 0.0, -0.05, z=0.0042, ancho=0.06, plano=True, giro=-6, fondo=P["sombra"], tinta=P["crema"])
    letrero("~×2", -0.07, -0.005, z=0.0002, ancho=0.065, plano=True, giro=8, fondo=P["mostaza"], tinta=P["sombra"])
    f = figura(-0.085, -0.075, 200)
    t.camara(s, (0.0, -0.09, 0.42), (0.0, 0.035, 0.0), lente=35, foco=0.44, f=10)


@toma("04b")
def t04b(s, k):
    """«Y en plena carretera no puedes poner una puerta lenta.»"""
    ambiente(lampara=(-0.6, -0.1, 0.5), objetivo=(0, 0.08, 0.02), focos=0.9)
    t.calle("carretera", largo=0.5, ancho=0.09, loc=(0, 0.1, 0), cruce=())
    for i, y in enumerate([0.05, 0.16, 0.27]):
        pl = t.palmera(f"pc{i}", alto=0.1, giro=i)
        pl.location = (-0.065 if i % 2 == 0 else 0.065, y, 0.0045)
    pu = pz.puerta_carretera()
    pu.location = (0, 0.1, 0.0006)
    c = t.coche("coche", P["coral"])
    c.location = (0.012, 0.03, 0.0006)
    c.rotation_euler = (0, 0, math.radians(92))
    ciudad_fondo(y=0.42)
    t.camara(s, (0.03, -0.1, 0.035), (0.0, 0.1, 0.035), lente=35, foco=0.18, f=11)


# ---------------------------------------------------------------- escena 5: el trenecito

def via_corta(adelante=None, alto=0.0, giro=0.0):
    """Tres tramos de vía; el de atrás se puede mover (adelante=(y, z, giro))."""
    tramos = []
    for i, y in enumerate([-0.075, 0.0, 0.075]):
        if i == 0 and adelante is not None:
            yy, zz, gg = adelante
            tramos.append(pz.tramo(f"tramo{i}", loc=(0, yy, zz), giro=math.radians(gg)))
        else:
            tramos.append(pz.tramo(f"tramo{i}", loc=(0, y, 0)))
    return tramos


@toma("05a")
def t05a(s, k):
    """«Piensa en un trenecito con pocas vías.»"""
    ambiente(lampara=(-0.55, -0.3, 0.6), objetivo=(0, 0.02, 0.0), focos=0.7)
    ciudad_fondo(y=0.4)
    via_corta()
    pz.tren(loc=(0, 0.05, 0.0082))
    t.camara(s, (0.2, -0.2, 0.17), (0.0, 0.05, 0.01), lente=35, foco=0.33, f=10)


@toma("05b-1", "05b-2", "05b-3", "05b-4")
def t05b(s, k):
    """«Quitas las de atrás y las pones adelante, antes de que llegue.» Stop motion del tramo."""
    ambiente(lampara=(-0.55, -0.3, 0.6), objetivo=(0, 0.02, 0.0), focos=0.7)
    ciudad_fondo(y=0.4)
    pos = [(-0.075, 0.025, 8), (0.0, 0.085, 40), (0.1, 0.05, 80), (0.15, 0.0, 0)][k]
    via_corta(adelante=pos)
    pz.tren(loc=(0, 0.05 + 0.008 * k, 0.0082))
    t.camara(s, (0.2, -0.2, 0.17), (0.0, 0.05, 0.02), lente=35, foco=0.33, f=10)


def losetas_cerca(n=1, con_gente=False):
    """Las losetas puestas alrededor de la figurita; más allá, tapete vacío."""
    k = 0
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            pz.loseta(f"los{k}", lado=0.06, semilla=k * 3 + 1, loc=(i * 0.062, j * 0.062, 0), contenido=(i, j) != (0, 0))
            k += 1
    if con_gente:
        for q, (x, y, g, c) in enumerate([(0.03, 0.06, 200, P["coral"]), (-0.075, -0.02, 120, P["mostaza"]),
                                           (0.07, -0.05, 250, P["crema"])]):
            figura(x, y, g, nombre=f"gente{q}", escala=0.85, chamarra=c, gorra=P["turquesa"]).location.z = 0.0046
        for q, (x, y, g, c) in enumerate([(-0.0, 0.065, 90, P["turquesa"]), (0.0, -0.068, 90, P["mostaza"])]):
            co = t.coche(f"auto{q}", c, escala=0.7)
            co.location = (x, y, 0.0046)
            co.rotation_euler = (0, 0, math.radians(g))


@toma("05c")
def t05c(s, k):
    """«El mapa funciona igual: solo están puestos los pedazos que tienes cerca.»"""
    ambiente(lampara=(-0.5, -0.35, 0.7), objetivo=(0, 0.0, 0.0), focos=0.6)
    losetas_cerca(1)
    figura(0, 0, -10).location.z = 0.0046
    # losetas que esperan su turno, apiladas en la orilla
    for q in range(4):
        pz.loseta(f"pila{q}", lado=0.06, semilla=40 + q, loc=(0.2, 0.2, q * 0.0042), contenido=False, giro=math.radians(q * 7))
    t.camara(s, (0.0, -0.27, 0.33), (0.0, 0.02, 0.0), lente=32, foco=0.43, f=10)


@toma("05d")
def t05d(s, k):
    """«Con la gente y los coches, lo mismo.»"""
    ambiente(lampara=(-0.5, -0.35, 0.7), objetivo=(0, 0.0, 0.0), focos=0.6)
    losetas_cerca(1, con_gente=True)
    figura(0, 0, -10).location.z = 0.0046
    t.camara(s, (0.0, -0.22, 0.08), (0.0, 0.03, 0.012), lente=35, foco=0.23, f=11)


# ---------------------------------------------------------------- escena 6: popote contra manguera

@toma("06a")
def t06a(s, k):
    """«El disco de una PS5 lee 5.5 GB por segundo,» La manguera de bomberos echando canicas."""
    ambiente(lampara=(-0.55, -0.35, 0.6), objetivo=(0.05, 0.12, 0.05), focos=0.7)
    ciudad_fondo(y=0.45)
    m = pz.manguera()
    m.location = (-0.02, 0.0, 0)
    letrero("PS5", -0.015, -0.075, ancho=0.042, palillo=0.03, giro=8, fondo=P["turquesa"], tinta=P["crema"])
    letrero("5.5 GB/s", -0.01, 0.03, ancho=0.075, palillo=0.13, giro=4)
    t.camara(s, (0.03, -0.34, 0.13), (0.04, 0.0, 0.13), lente=30, foco=0.34, f=9)


@toma("06b")
def t06b(s, k):
    """«unas 100 veces más que el de PS4.» El popote con una sola canica."""
    ambiente(lampara=(-0.55, -0.35, 0.6), objetivo=(0, 0.02, 0.02), focos=0.7)
    ciudad_fondo(y=0.45)
    pp = pz.popote()
    pp.location = (0, -0.01, 0)
    pp.rotation_euler = (0, 0, math.radians(-20))
    letrero("PS4", -0.008, -0.03, ancho=0.04, palillo=0.025, giro=12, fondo=P["sombra"], tinta=P["crema"])
    letrero("~×100", 0.012, 0.045, ancho=0.06, palillo=0.05, giro=-10, fondo=P["mostaza"], tinta=P["sombra"])
    t.camara(s, (0.06, -0.2, 0.08), (0.005, 0.02, 0.03), lente=40, foco=0.22, f=9)


@toma("06c")
def t06c(s, k):
    """«Es pasar de un popote a una manguera de bomberos.» Los dos juntos."""
    ambiente(lampara=(-0.55, -0.35, 0.6), objetivo=(0.05, 0.1, 0.03), focos=0.7)
    ciudad_fondo(y=0.5)
    pp = pz.popote(largo=0.12)
    pp.location = (-0.025, -0.075, 0)
    pp.rotation_euler = (0, 0, math.radians(-10))
    m = pz.manguera()
    m.location = (0.03, 0.02, 0)
    t.camara(s, (0.02, -0.36, 0.15), (0.04, 0.0, 0.11), lente=30, foco=0.36, f=10)


# ---------------------------------------------------------------- escena 7: la ventanita es la cámara

def ciudad_rejilla(direccion=0.0, semi=26.0, origen=(0.0, -0.05), ocultos=True):
    """Manzanas de edificios frente al marco. Solo se pinta lo que cae dentro de lo que ve el marco
    y no queda tapado por el edificio alto; lo demás se queda de cartón crudo y apagado."""
    o = Vector(origen)
    alto_x, alto_y, alto_h = 0.0, 0.05, 0.2
    ang_alto = 0.0
    rng = random.Random(9)
    k = 0
    for y in (0.05, 0.13, 0.21, 0.29):
        for x in (-0.225, -0.15, -0.075, 0.0, 0.075, 0.15, 0.225):
            rel = Vector((x, y)) - o
            ang = math.degrees(math.atan2(rel.x, rel.y))
            dentro = abs(ang - direccion) < semi
            es_alto = (x, y) == (alto_x, alto_y)
            h = alto_h if es_alto else rng.uniform(0.06, 0.12)
            tapado = ocultos and not es_alto and abs(ang - ang_alto) < 9 and rel.length > 0.1 and dentro
            pinta = dentro and not tapado
            # solo coral y turquesa: la mostaza se confunde con el cartón crudo bajo la lámpara
            col = P["coral"] if es_alto else [P["coral"], P["turquesa"]][k % 2]
            e = t.edificio(f"rej{k}", w=0.052, d=0.052, h=h, color=col, ventanas=(2, max(3, round(h / 0.03))),
                           modo="completo", pintado=pinta, luz=1.0 if pinta else 0.0, tanque=False, techo_pintado=True)
            e.location = (x + rng.uniform(-0.004, 0.004), y, 0)
            e.rotation_euler = (0, 0, math.radians(rng.uniform(-3, 3)))
            k += 1
    for y in (0.01, 0.09, 0.17, 0.25):
        t.caja(f"calleH{y}", (0.5, 0.026, 0.0006), (0, y, 0.0003), t.cartulina("#4A484C"))
    for x in (-0.1875, -0.1125, -0.0375, 0.0375, 0.1125, 0.1875):
        t.caja(f"calleV{x}", (0.022, 0.32, 0.0006), (x, 0.17, 0.0003), t.cartulina("#4A484C"))


def marco_y_figura(direccion=0.0, origen=(0.0, -0.05)):
    m = pz.marco()
    m.location = (origen[0], origen[1], 0)
    m.rotation_euler = (0, 0, math.radians(-direccion))
    d = math.radians(direccion)
    figura(origen[0] - math.sin(d) * 0.03, origen[1] - math.cos(d) * 0.03, 180 - direccion)
    return m


LAMPARA_REJILLA = dict(lampara=(-0.55, -0.25, 0.6), objetivo=(0, 0.12, 0.03), focos=0.8)


@toma("07a")
def t07a(s, k):
    """«Y tampoco se dibuja todo. Asómate por una ventanita de cartón: esa es tu cámara.»"""
    ambiente(**LAMPARA_REJILLA)
    ciudad_rejilla()
    marco_y_figura()
    t.camara(s, (0.012, -0.15, 0.078), (0.0, 0.15, 0.045), lente=35, foco=0.1, f=8)


@toma("07b")
def t07b(s, k):
    """«Lo que queda fuera, no se pinta.» Desde arriba: pintado lo que ve el marco, crudo lo demás."""
    ambiente(**LAMPARA_REJILLA)
    ciudad_rejilla()
    marco_y_figura()
    t.camara(s, (0.0, -0.1, 0.6), (0.0, 0.11, 0.0), lente=30, foco=0.62, f=11)


@toma("07c")
def t07c(s, k):
    """«Lo que tapa un edificio, tampoco.» El edificio alto tapa a los de atrás: esos quedan crudos."""
    ambiente(**LAMPARA_REJILLA)
    ciudad_rejilla()
    marco_y_figura()
    t.camara(s, (0.17, -0.14, 0.33), (0.0, 0.15, 0.03), lente=33, foco=0.45, f=11)


@toma("07d-1", "07d-2", "07d-3")
def t07d(s, k):
    """«Y se recalcula unas 30 veces por segundo.» Gira el marco y cambia lo pintado."""
    direccion = [-20, 0, 20][k]
    ambiente(**LAMPARA_REJILLA)
    ciudad_rejilla(direccion=direccion, ocultos=direccion == 0)
    marco_y_figura(direccion)
    letrero("30/s", -0.075, -0.075, ancho=0.07, palillo=0.05, giro=0, fondo=P["mostaza"], tinta=P["sombra"])
    t.camara(s, (0.0, -0.1, 0.6), (0.0, 0.11, 0.0), lente=30, foco=0.62, f=11)


# ---------------------------------------------------------------- escena 8: lo lejano

def carretera_lejana(bloque_o_bueno="bloque", cerca=True, anuncio=False):
    t.calle("carretera", largo=0.62, ancho=0.09, loc=(0, 0.1, 0), cruce=())
    for i, y in enumerate([-0.05, 0.06, 0.17, 0.28]):
        pl = t.palmera(f"pc{i}", alto=0.1, giro=i)
        pl.location = (-0.066 if i % 2 == 0 else 0.066, y, 0.0045)
    if anuncio:
        a = pz.anuncio()
        a.location = (-0.095, 0.3, 0)
        a.rotation_euler = (0, 0, math.radians(14))
    if bloque_o_bueno == "bloque":
        pz.bloque("lejos", w=0.09, d=0.09, h=0.19).location = (0.0, 0.47, 0)
    elif bloque_o_bueno == "bueno":
        e = t.edificio("lejos", w=0.09, d=0.09, h=0.19, color=P["turquesa"], ventanas=(3, 6), modo="completo", tanque=True)
        e.location = (0.0, 0.47, 0)
    # cerca: edificios con todo su detalle
    for i, (x, y, c) in enumerate([(-0.12, 0.0, P["coral"]), (0.12, 0.04, P["mostaza"]), (-0.12, 0.12, P["crema"]),
                                    (0.12, 0.16, P["coral"])] if cerca else []):
        e = t.edificio(f"cerca{i}", w=0.08, d=0.08, h=0.14 + 0.03 * (i % 2), color=c, ventanas=(3, 4), modo="completo")
        e.location = (x, y, 0)
        e.rotation_euler = (0, 0, math.pi / 2 if x < 0 else -math.pi / 2)


@toma("08a")
def t08a(s, k):
    """«¿Y lo lejano? Es como un anuncio de carretera: de lejos, perfecto;»"""
    ambiente(lampara=(-0.6, -0.1, 0.5), objetivo=(0, 0.2, 0.03), focos=0.9)
    carretera_lejana(None, cerca=False, anuncio=True)
    figura(0.012, -0.05, 190)
    t.camara(s, (0.02, -0.17, 0.035), (-0.05, 0.3, 0.075), lente=50, foco=0.48, f=11)


@toma("08b")
def t08b(s, k):
    """«de cerca, puros puntitos.» El anuncio de cerquita: son puntos de tinta."""
    ambiente(lampara=(-0.5, -0.4, 0.5), objetivo=(0, 0.0, 0.08), focos=0.9)
    a = pz.anuncio(puntos=True)
    a.location = (0, 0, 0)
    t.camara(s, (0.012, -0.05, 0.088), (0.012, 0.0, 0.088), lente=50, foco=0.05, f=8)


@toma("08c")
def t08c(s, k):
    """«Ese edificio es casi un bloque.»"""
    ambiente(lampara=(-0.6, -0.1, 0.5), objetivo=(0, 0.2, 0.03), focos=0.9)
    carretera_lejana("bloque")
    figura(0.012, -0.05, 172, pose="senala")
    t.camara(s, (0.02, -0.16, 0.04), (0.0, 0.4, 0.08), lente=45, foco=0.6, f=11)


@toma("08d-1", "08d-2")
def t08d(s, k):
    """«Te acercas, y lo cambian por el bueno.» Primero el bloque de cerca; luego, el edificio bueno."""
    ambiente(lampara=(-0.6, -0.1, 0.5), objetivo=(0, 0.3, 0.05), focos=0.9)
    carretera_lejana("bloque" if k == 0 else "bueno")
    figura(0.012, 0.25, 175)
    t.camara(s, (0.03, 0.15, 0.045), (0.0, 0.45, 0.09), lente=35, foco=0.31, f=11)


# ---------------------------------------------------------------- escena 9: cuando falla

def palmera_pop(escala, x=0.058, y=0.03):
    if escala is None:
        return None
    p = t.palmera("pop", alto=0.11, giro=0.4)
    p.location = (x, y, 0.0045)
    p.rotation_euler = (0, 0, math.pi)
    p.scale = escala
    return p


@toma("09a-1", "09a-2", "09a-3", "09a-4")
def t09a(s, k):
    """«¿Y si un árbol sale de la nada?» Stop motion: la palmera aparece de golpe junto a la figurita."""
    ambiente(**LAMPARA_CALLE)
    ciudad_calle(coches=False)
    palmera_pop([None, (1.35, 1.35, 0.5), (0.85, 0.85, 1.18), (1, 1, 1)][k])
    figura(0.018, 0.012, -40 if k < 2 else -70, pose="quieto" if k < 2 else "sorpresa")
    t.camara(s, (-0.03, -0.14, 0.05), (0.03, 0.02, 0.045), lente=35, foco=0.15, f=10)


@toma("09b")
def t09b(s, k):
    """«El tren alcanzó al que ponía las vías.» La locomotora se pasa del último tramo."""
    ambiente(lampara=(-0.55, -0.3, 0.6), objetivo=(0, 0.05, 0.0), focos=0.7)
    ciudad_fondo(y=0.42)
    for i, y in enumerate([-0.075, 0.0, 0.075]):
        pz.tramo(f"tramo{i}", loc=(0, y, 0))
    pz.tramo("tramo-tarde", loc=(0.01, 0.17, 0.06), giro=math.radians(25))
    pz.tren(loc=(0, 0.118, 0.0062), inclina=math.radians(-12))
    t.camara(s, (0.2, -0.12, 0.14), (0.0, 0.08, 0.02), lente=36, foco=0.27, f=10)


@toma("09c")
def t09c(s, k):
    """«Eso es el pop-in.» La palmera a medio aparecer y la figurita sorprendida."""
    ambiente(**LAMPARA_CALLE)
    ciudad_calle(coches=False)
    palmera_pop((0.55, 0.55, 0.75), x=0.045, y=0.0)
    figura(0.005, 0.0, -60, pose="sorpresa")
    t.camara(s, (-0.01, -0.13, 0.06), (0.025, 0.01, 0.03), lente=35, foco=0.13, f=11)


# ---------------------------------------------------------------- escena 10: cierre

@toma("10a-1", "10a-2", "10a-3")
def t10a(s, k):
    """«Así que no recorres una ciudad terminada: te la arman enfrente, pieza por pieza.»"""
    ambiente(lampara=(-0.5, -0.35, 0.7), objetivo=(0, 0.05, 0.0), focos=0.6)
    filas = [-0.124, -0.062, 0.0, 0.062, 0.124, 0.186, 0.248]
    puestas = 3 + k
    q = 0
    for r, y in enumerate(filas):
        if r < puestas:
            z = 0.0
        elif r == puestas:
            z = 0.03
        elif r == puestas + 1:
            z = 0.075
        else:
            continue
        for i in (-1, 0, 1):
            g = math.radians((i * 7 + r * 5) % 11 - 5) if z > 0 else 0.0
            pz.loseta(f"l10-{q}", lado=0.06, semilla=q * 5 + 2, loc=(i * 0.062, y, 0), alto=z, giro=g,
                      contenido=i != 0)
            q += 1
    figura(0.0, filas[1] + 0.03 * k, 180).location.z = 0.0046
    t.camara(s, (0.1, -0.33, 0.36), (0.0, 0.04, 0.0), lente=32, foco=0.5, f=11)


@toma("10b")
def t10b(s, k):
    """«Sígueme, y te enseño el siguiente truco.» El letrero prendido y la figurita saludando."""
    ambiente(**LAMPARA_CALLE)
    ciudad_calle(coches=False, palmeras=False)
    h = pz.letrero_hex(ancho=0.17, alto=0.05)
    h.location = (0, 0.31, 0.05)
    figura(0, 0.05, -8, pose="saluda")
    t.camara(s, (0.003, -0.2, 0.075), (0.0, 0.05, 0.022), lente=35, foco=0.25, f=11)


# ---------------------------------------------------------------- correr

def main():
    argv = sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--tomas", required=True)
    ap.add_argument("--calidad", default="prueba", choices=["mini", "prueba", "final"])
    ap.add_argument("--salida", default=os.path.join(AQUI, "..", "out", "blender"))
    ap.add_argument("--blend", action="store_true")
    ap.add_argument("--sin", default="", help="ids que no se renderizan (ya están bien)")
    a = ap.parse_args(argv)
    ids = sorted(TOMAS) if a.tomas == "todas" else a.tomas.split(",")
    ids = [i for i in ids if i not in a.sin.split(",")]
    for i in ids:
        t0 = time.time()
        t._mats.clear()
        s = t.limpia(a.calidad)
        f, k = TOMAS[i]
        f(s, k)
        ruta = os.path.abspath(os.path.join(a.salida, a.calidad, f"{i}.png"))
        if a.blend:
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            bpy.ops.wm.save_as_mainfile(filepath=ruta[:-4] + ".blend")
        t.render(s, ruta)
        print(f"TOMA {i} lista en {time.time() - t0:.0f} s -> {ruta}", flush=True)


if __name__ == "__main__":
    main()
