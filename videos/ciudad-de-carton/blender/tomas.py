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
from taller import PALETA as P  # noqa: E402

TOMAS = {}


def toma(*ids):
    def reg(f):
        for i in ids:
            TOMAS[i] = f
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
            hechos.append(e)
        y += w + 0.003
        k += 1
    return hechos


def ciudad_calle(modo="fachada", fondo=True, luz=1.0, coches=True):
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


def ambiente(lampara=(-0.55, -0.45, 0.75), objetivo=(0, 0.05, 0.05), fuerza=1.0, focos=0.55):
    t.mesa()
    t.taller(profundo=1.3, alto_focos=focos)
    t.luces(objetivo=objetivo, fuerza=fuerza, lampara=lampara)


# ---------------------------------------------------------------- escena 1

@toma("01a")
def t01a(s):
    """«Mira esta ciudad. Parece completa, ¿verdad?» (también es la portada)."""
    ambiente(lampara=(-0.6, -0.2, 0.5), objetivo=(0, 0.02, 0.02), focos=1.0)
    ciudad_calle()
    f = t.figurita()
    f.location = (0, 0.0, 0.0006)
    f.rotation_euler = (0, 0, math.radians(-12))
    t.camara(s, (0.003, -0.2, 0.09), (0, 0.0, 0.02), lente=35, foco=0.212, f=11)


@toma("fig")
def tfig(s):
    """Prueba: la figurita de cerca."""
    ambiente(lampara=(-0.6, -0.2, 0.5), objetivo=(0, 0.02, 0.02), focos=1.0)
    ciudad_calle()
    f = t.figurita()
    f.location = (0, 0.0, 0.0006)
    f.rotation_euler = (0, 0, math.radians(-12))
    t.camara(s, (0.006, -0.06, 0.03), (0, 0.0, 0.022), lente=50, foco=0.06, f=8)


# ---------------------------------------------------------------- correr

def main():
    argv = sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--tomas", required=True)
    ap.add_argument("--calidad", default="prueba", choices=["mini", "prueba", "final"])
    ap.add_argument("--salida", default=os.path.join(AQUI, "..", "out", "blender"))
    ap.add_argument("--blend", action="store_true")
    a = ap.parse_args(argv)
    ids = sorted(TOMAS) if a.tomas == "todas" else a.tomas.split(",")
    for i in ids:
        t0 = time.time()
        t._mats.clear()
        s = t.limpia(a.calidad)
        TOMAS[i](s)
        ruta = os.path.abspath(os.path.join(a.salida, a.calidad, f"{i}.png"))
        if a.blend:
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            bpy.ops.wm.save_as_mainfile(filepath=ruta[:-4] + ".blend")
        t.render(s, ruta)
        print(f"TOMA {i} lista en {time.time() - t0:.0f} s -> {ruta}", flush=True)


if __name__ == "__main__":
    main()
