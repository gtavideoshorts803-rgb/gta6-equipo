"""Las tomas animadas de «La ciudad de cartón» (stop motion a 12 cuadros por segundo, al ritmo de la voz).

Uso:
  source ~/.maqueta3d/env.sh
  node --experimental-strip-types scripts/plan-tomas.ts      # tiempos de la voz -> blender/plan.json
  $MAQUETA_PY -I blender/animadas.py --tomas 01a,01b --calidad anim-mini|anim [--cuadros 0,10,20]

Cada toma arma su escena con las piezas de taller.py, piezas.py y tomas.py, registra cómo se mueve cada cosa
(funciones de t, en segundos desde que empieza la toma) y anim.rodar() la renderiza cuadro por cuadro en
out/anim/<calidad>/<toma>/NNN.jpg. Las palabras se piden por nombre (a.p("cartón")): si cambia la voz,
la animación se recorre sola.
"""
import argparse
import math
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import taller as t  # noqa: E402
import tomas as T  # noqa: E402
import piezas as pz  # noqa: E402
import anim as A  # noqa: E402
from anim import tramo, suave, sale, rebota, resorte, mezcla, onda  # noqa: E402
from taller import PALETA as P  # noqa: E402

ANIMADAS = {}


def animada(id_):
    def reg(f):
        ANIMADAS[id_] = f
        return f
    return reg


def muneco(a, x, y, giro, z=0.0006, nombre="muneco", **kw):
    m = A.Muneco(nombre, **kw)
    m.pon(x, y, giro, z)
    a.actor(m.raiz)
    return m


def ver(obj, si):
    """Muestra u oculta en el render un objeto y todo lo que cuelga de él."""
    for o in A.todos([obj]):
        o.hide_render = not si


def etq(texto):
    return bpy.data.objects["etq-" + "".join(c if c.isalnum() else "_" for c in texto) + "-g"]


def brinquito(tt, t0, dura=0.22):
    """0 → 1 → 0 en un brinquito que empieza en t0."""
    v = tramo(tt, t0, t0 + dura)
    return 4 * v * (1 - v)


def brota(a, obj, t0, dura=0.55, tumba=-50.0, eje=0, sonido="pop", vol=0.18, vueltas=2.0, freno=5.0):
    """El objeto brota de golpe en t0: crece como resorte y se endereza. Antes no está."""
    base_s = tuple(obj.scale)
    base_r = tuple(obj.rotation_euler)
    a.actor(obj)

    @a.cada
    def _(tt):
        ver(obj, tt >= t0 - 0.05)
        k = resorte(tramo(tt, t0 - 0.05, t0 - 0.05 + dura), vueltas, freno)
        e = max(0.02, k)
        obj.scale = tuple(b_ * e for b_ in base_s)
        r = list(base_r)
        r[eje] += math.radians(tumba * (1 - k))
        obj.rotation_euler = r
    if sonido:
        a.sonido(t0, sonido, vol)


def brincos(m, tt, puntos, tiempos, dura=0.3, alto=0.006, giros=None, z=0.0006):
    """La figurita brinca de un punto al siguiente; el brinco k empieza en tiempos[k]. Devuelve cuántos lleva."""
    k = -1
    for i, t0 in enumerate(tiempos):
        if tt >= t0 - 0.08:
            k = i
    if k < 0:
        m.pon(puntos[0][0], puntos[0][1], giros[0] if giros else None, z)
        return 0
    m.pon(puntos[k][0], puntos[k][1], giros[k] if giros else None, z)
    m.salto(tt, tiempos[k], dura, alto, desde=puntos[k], hasta=puntos[k + 1],
            giro=(giros[k], giros[k + 1]) if giros else None)
    return k + 1


def carga(m, obj, alto=0.044, giro=0.0):
    """Pone obj encima de la cabeza de la figurita (lo lleva cargando)."""
    x, y, z = m.raiz.location
    obj.location = (x, y, z + alto * m.escala * m.cuerpo.scale.z)
    obj.rotation_euler = (0, 0, m.raiz.rotation_euler.z + math.radians(giro))


def brazos_arriba(m, u=1.0, codo=18.0):
    for s_ in (-1, 1):
        m.brazo(s_, adelante=168 * u, alza=14 * u, codo=codo * u)


def tada(m, u):
    for s_ in (-1, 1):
        m.brazo(s_, alza=130 * u, adelante=10 * u, codo=12 * u)


def hombros(m, u):
    """Se encoge de hombros."""
    for s_ in (-1, 1):
        m.brazo(s_, alza=38 * u, adelante=12 * u, codo=75 * u)


def humo(a, tren, salida, cada=0.42, vida=1.3, desde=0.0, n=4, nombre="humo"):
    """Bolitas de algodón que salen de la chimenea, suben, crecen y se deshacen."""
    mat = t.plastico(P["crema"], 0.95, 0.0)
    bolas = [t.esfera(f"{nombre}{k}", 0.0042, (0, 0, -1), mat, 2, (1, 1, 0.85)) for k in range(n)]
    a.actor(bolas)

    @a.cada
    def _(tt):
        bpy.context.view_layer.update()
        base = tren.matrix_world @ Vector(salida)
        for k, b_ in enumerate(bolas):
            # cada bolita nace cada n·cada segundos
            edad = (tt - desde - k * cada) % (n * cada)
            if tt - desde - k * cada < 0 or edad > vida:
                b_.hide_render = True
                continue
            b_.hide_render = False
            u = edad / vida
            b_.location = base + Vector((0.004 * math.sin(3 * u + k), -0.012 * u, 0.004 + 0.03 * u))
            e = (0.5 + 1.3 * u) * (1 - suave(tramo(u, 0.7, 1.0)))
            b_.scale = (e, e, e * 0.85)


def coche_que_avanza(a, nombre, y0, y1, desde=0.0, hasta=None):
    """Mueve un coche de la calle en línea recta, a saltitos de stop motion."""
    c = bpy.data.objects[nombre]
    x, _, z = c.location
    hasta = a.dura if hasta is None else hasta

    @a.cada
    def _(tt):
        u = tramo(tt, desde, hasta)
        c.location = (x, mezcla(y0, y1, u), z + 0.0004 * abs(onda(tt, 0.5)))
    a.actor(c)
    return c


# ---------------------------------------------------------------- escena 1

@animada("01a")
def a01a(s, a):
    """«Mira esta ciudad. Parece completa, ¿verdad?» Saluda, presume la ciudad, asiente y se encoge de hombros.
    El cuadro 0 es la portada: ciudad a color y él al centro, saludando."""
    T.ambiente(**T.LAMPARA_CALLE)
    T.ciudad_calle()
    m = muneco(a, 0, 0.0, -12)
    t.camara(s, (0.003, -0.17, 0.08), (0, 0.0, 0.022), lente=35, foco=0.18, f=11)
    coche_que_avanza(a, "coche1", 0.13, 0.27)
    coche_que_avanza(a, "coche2", 0.26, 0.15)
    t_ciudad, t_parece, t_completa, t_verdad = a.p("ciudad"), a.p("Parece"), a.p("completa"), a.p("verdad")

    @a.cada
    def _(tt):
        m.reposo()
        m.pon(0, 0.0, -12)
        e = suave(tramo(tt, t_verdad - 0.1, t_verdad + 0.15))  # «¿verdad?»
        m.tronco(adelante=1.5 * onda(tt, 1.7), lado=-3 * e)
        # saluda hasta «ciudad», luego abre el brazo para presumirla
        ola = 1 - tramo(tt, t_ciudad + 0.1, t_ciudad + 0.45)
        abre = suave(tramo(tt, t_ciudad + 0.1, t_ciudad + 0.45)) * (1 - suave(tramo(tt, t_parece, t_parece + 0.3)))
        m.brazo(1, alza=mezcla(25, 150, ola) * (1 - abre) + 95 * abre, adelante=-15 * abre,
                codo=(25 + 28 * onda(tt, 0.38)) * ola + 10 * abre)
        # voltea a ver la ciudad mientras la presume, asiente en «completa» y ladea la cabeza en «¿verdad?»
        u = tramo(tt, t_completa, t_completa + 0.4)
        m.cabeza(giro=40 * abre, inclina=-6 * ola * onda(tt, 0.76) + 16 * e,
                 asiente=14 * math.sin(math.pi * u) - 6 * e)
        if e > 0:  # se encoge de hombros
            for s_ in (-1, 1):
                m.brazo(s_, alza=38 * e, adelante=12 * e, codo=75 * e)
        m.salto(tt, t_verdad + 0.15, dura=0.3, alto=0.005)
        m.parpadea(tt, cada=2.3, fase=0.2)

    a.sonido(t_verdad + 0.45, "carton-0", 0.16)


@animada("01b")
def a01b(s, a):
    """«Pues dale la vuelta: puro cartón.» La cámara le da la vuelta a la fila de edificios: por delante
    pintados, por detrás cartón crudo con palitos y cinta."""
    T.ambiente(utiles=False, **T.LAMPARA_CALLE)
    T.ciudad_calle()
    m = muneco(a, 0, 0.0, -12)
    cam = t.camara(s, (0.07, -0.144, 0.12), (-0.10, 0.15, 0.09), lente=33, foco=0.34, f=10)
    a.completo = True
    t0, t1 = a.p("Pues"), a.p("puro")

    @a.cada
    def _(tt):
        u = suave(tramo(tt, t0, t1 + 0.05))
        mira = Vector(mezcla((-0.10, 0.15, 0.09), (-0.07, 0.14, 0.07), u))
        ang = math.radians(mezcla(-60, -217, u))
        r = mezcla(0.34, 0.44, u) * mezcla(1.0, 0.88, sale(tramo(tt, t1, a.dura)))  # al final se acerca
        pos = mira + Vector((r * math.cos(ang), r * math.sin(ang), 0))
        pos.z = mezcla(0.12, 0.19, u)
        cam.location = pos
        cam.rotation_euler = (mira - pos).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = (mira - pos).length
        # la figurita sigue la cámara con la mirada
        m.reposo()
        m.pon(0, 0.0, -12)
        m.cabeza(giro=-50 * u)
        m.parpadea(tt, cada=2.1)

    a.sonido(a.p("cartón") + 0.05, "carton-1", 0.2)


@animada("01c")
def a01c(s, a):
    """«GTA 6 hace algo parecido: lo que no estás viendo, tu consola no lo dibuja en pantalla.»
    El letrero brota; la figurita voltea hacia él y los edificios que le quedan atrás se doblan al piso;
    en «pantalla» voltea otra vez y se levantan de golpe."""
    T.ambiente(**T.LAMPARA_CALLE)
    izq, der = T.ciudad_calle()
    m = muneco(a, 0, 0.0, -12)
    T.letrero("GTA 6", -0.055, 0.025, ancho=0.09, palillo=0.07, giro=-63)
    letrero = bpy.data.objects["etq-GTA_6-g"]
    a.actor(letrero)
    t.camara(s, (-0.3, -0.2, 0.33), (-0.03, 0.06, 0.03), lente=32, foco=0.47, f=11)
    t_gta, t_hace, t_no, t_pantalla = a.p("Ge"), a.p("hace"), a.p("no"), a.p("pantalla")
    # bisagra en la orilla de atrás, al pie: doblar es girar la bisagra en su eje X
    bis = []
    for k, e in enumerate(sorted(der, key=lambda o: o.location.y)):
        d = e.get("d", 0.08)
        bpy.context.view_layer.update()
        punto = e.matrix_world @ Vector((0, -d / 2, 0))  # el pliegue al pie del frente, como solapa
        b = A.bisagra(e, punto)
        bis.append((b, k))
        a.actor(e)

    @a.cada
    def _(tt):
        # el letrero brota de su bolita de plastilina como resorte
        u = tramo(tt, t_gta - 0.1, t_gta + 0.6)
        k = resorte(u, 2.0, 5.0)
        letrero.rotation_euler = (math.radians(-55 * (1 - k)), 0, math.radians(-63))
        e_ = max(0.02, k)
        letrero.scale = (e_, e_, e_)
        # la figurita voltea hacia el letrero en dos brinquitos y luego hacia los edificios
        m.reposo()
        m.pon(0, 0, -12)
        m.tronco(adelante=1.2 * onda(tt, 1.5))
        g1, g2, g3, g4 = -12, -70, -114, 55
        if tt < t_hace + 0.42:
            m.salto(tt, t_hace, dura=0.3, alto=0.005, giro=(g1, g2))
        elif tt < t_pantalla - 0.4:
            m.salto(tt, t_hace + 0.45, dura=0.3, alto=0.005, giro=(g2, g3))
            # señala el letrero
            sen = suave(tramo(tt, t_hace + 0.9, t_hace + 1.2)) * (1 - suave(tramo(tt, t_no + 1.3, t_no + 1.6)))
            m.brazo(1, adelante=80 * sen, alza=10 * sen, codo=10 * sen)
        else:
            m.salto(tt, t_pantalla - 0.1, dura=0.35, alto=0.007, giro=(g3, g4))
            sor = suave(tramo(tt, t_pantalla + 0.3, t_pantalla + 0.55))
            for s_ in (-1, 1):
                m.brazo(s_, alza=60 * sor, codo=40 * sor)
            m.asombro(sor)
        m.parpadea(tt, cada=2.5, fase=0.6)
        # los edificios que no ve se doblan al piso, uno tras otro, y se levantan en «pantalla»
        for b, k in bis:
            baja = sale(tramo(tt, t_no + 0.08 * k, t_no + 0.08 * k + 0.32))
            sube = tramo(tt, t_pantalla + 0.05 + 0.06 * k, t_pantalla + 0.05 + 0.06 * k + 0.55)
            ang = 89 * baja * (1 - resorte(sube, 1.5, 4.0)) if sube > 0 else 89 * baja
            # al caer rebota un poquito contra el tapete
            if 0.85 < baja < 1 or (baja == 1 and sube == 0):
                ang -= 3 * math.exp(-8 * max(0, tt - (t_no + 0.08 * k + 0.32))) * abs(math.sin(14 * max(0, tt - (t_no + 0.08 * k + 0.32))))
            rx, ry, rz = b["reposo"]
            b.rotation_euler = (rx - math.radians(ang), ry, rz)

    a.sonido(t_gta, "pop", 0.22)
    for b, k in bis:
        a.sonido(t_no + 0.08 * k + 0.32, "carton-%d" % (k % 3), 0.14)
    a.sonido(t_pantalla + 0.1, "pop", 0.2)


# ---------------------------------------------------------------- escena 2: el refri y la tabla

@animada("02a")
def a02a(s, a):
    """«El juego pide más de doscientos gigas.» La puerta del refri se abre de golpe: está retacado de ciudad.
    El letrero brota en «doscientos» y la figurita brinca del susto."""
    T.cocina(con_tabla=False)
    T.letrero("+200 GB", -0.012, -0.04, ancho=0.065, palillo=0.145, giro=-8)
    t.camara(s, (0.0, -0.36, 0.17), (-0.045, 0.05, 0.16), lente=35, foco=0.4, f=8)
    refri = bpy.data.objects["refri"]
    puerta = bpy.data.objects["refri-puerta-g"]
    minis = sorted([o for o in refri.children if o.name.startswith("refri-mini")], key=lambda o: o.name)
    base = {o.name: (tuple(o.location), tuple(o.rotation_euler)) for o in minis}
    a.actor(puerta, minis)
    # arriba del refri, en la orilla de enfrente
    xa, ya, za = -0.0638, 0.0407, 0.2506
    m = muneco(a, xa, ya, 10, z=za)
    t_abre, t_200 = a.p("juego"), a.p("doscientos")
    brota(a, etq("+200 GB"), t_200, dura=0.6, vol=0.22)
    rx, ry, _ = puerta.rotation_euler

    @a.cada
    def _(tt):
        ang = 100 * resorte(tramo(tt, t_abre - 0.05, t_abre + 0.6), 1.3, 4.0)
        puerta.rotation_euler = (rx, ry, -math.radians(ang))
        # lo de adentro brinca al abrirse la puerta y otra vez en «doscientos»
        for j, o in enumerate(minis):
            (x, y, z), (ax, ay, az) = base[o.name]
            h = brinquito(tt, t_abre + 0.25 + 0.025 * ((j * 7) % 11)) + 0.7 * brinquito(tt, t_200 + 0.05 + 0.02 * ((j * 5) % 9))
            o.location = (x, y, z + 0.004 * h)
            o.rotation_euler = (ax, ay, az + math.radians(7 * h * (1 if j % 2 else -1)))
        m.reposo()
        m.pon(xa, ya, 10, za)
        sus = suave(tramo(tt, t_200 + 0.02, t_200 + 0.25))
        mira = suave(tramo(tt, t_abre + 0.2, t_abre + 0.5)) * (1 - sus)
        # se asoma hacia abajo a ver la puerta abierta y en «doscientos» brinca con los brazos arriba
        m.tronco(adelante=1.2 * onda(tt, 1.6) + 14 * mira - 5 * sus, lado=-3 * mira)
        m.salto(tt, t_200, dura=0.32, alto=0.009)
        for s_ in (-1, 1):
            m.brazo(s_, alza=mezcla(6, 150, sus), adelante=10 * sus, codo=mezcla(8, 30, sus))
        m.cabeza(giro=-30 * mira, asiente=22 * mira - 8 * sus, inclina=8 * mira)
        m.asombro(sus)
        m.parpadea(tt, cada=2.2)

    a.sonido(t_abre, "carton-1", 0.22)
    a.sonido(t_abre + 0.35, "cinta", 0.08)


@animada("02b")
def a02b(s, a):
    """«La memoria de una pe ese cinco es de dieciséis.» Brotan los letreros en la tabla chiquita; la figurita,
    detrás, la mide con las manos: así de chiquita."""
    T.cocina(en_tabla=0)
    T.letrero("16 GB", 0.083, -0.025, z=0.009, ancho=0.05, palillo=0.03, giro=-12)
    T.letrero("PS5", 0.055, -0.045, z=0.009, ancho=0.03, palillo=0.012, giro=-20, fondo=P["turquesa"], tinta=P["crema"])
    t.camara(s, (0.11, -0.23, 0.12), (0.08, -0.025, 0.025), lente=40, foco=0.25, f=8)
    brota(a, etq("PS5"), a.p("pe"), dura=0.5, vol=0.16)
    brota(a, etq("16 GB"), a.p("dieciseis"), dura=0.6, vol=0.22)
    m = muneco(a, 0.045, 0.015, 15)
    t_la, t_pe, t_16 = a.p("La"), a.p("pe"), a.p("dieciseis")

    @a.cada
    def _(tt):
        m.reposo()
        brincos(m, tt, [(0.03, 0.045), (0.045, 0.015)], [t_la], dura=0.3, alto=0.006, giros=[40, 15])
        # mira la tabla, señala la PS5 y luego mide: «así de chiquita»
        sen = suave(tramo(tt, t_pe - 0.15, t_pe + 0.15)) * (1 - suave(tramo(tt, t_16 - 0.5, t_16 - 0.2)))
        mide = suave(tramo(tt, t_16 - 0.1, t_16 + 0.2))
        enc = suave(tramo(tt, t_16 + 0.85, t_16 + 1.1))
        m.tronco(adelante=1.2 * onda(tt, 1.5) + 5 * mide * (1 - enc))
        m.brazo(1, adelante=75 * sen, alza=-10 * sen, codo=10 * sen)
        if mide > 0:
            for s_ in (-1, 1):
                m.brazo(s_, adelante=mezcla(75 * sen if s_ == 1 else 0, 70, mide) * (1 - enc), alza=-12 * mide * (1 - enc),
                        codo=35 * mide * (1 - enc), gira=-18 * mide * (1 - enc))
        if enc > 0:
            hombros(m, enc)
        m.cabeza(asiente=12 * (1 - enc) - 4 * enc, inclina=14 * enc, giro=-10 * sen)
        m.parpadea(tt, cada=2.4, fase=0.5)

    a.sonido(t_la + 0.3, "carton-0", 0.12)


@animada("02c")
def a02c(s, a):
    """«Es como un refri lleno y una tabla de picar chiquita: solo sacas lo que vas a cocinar.»
    La figurita carga un edificito sacado del refri, cruza a brincos y lo pone en la tabla."""
    T.cocina(k_quitar=(1,), en_tabla=1)
    t.camara(s, (0.065, -0.3, 0.14), (0.035, -0.01, 0.05), lente=35, foco=0.3, f=9)
    e = pz.mini_edificio("cargado", 0.016, 0.014, 0.03, P["turquesa"])
    a.actor(e)
    pts = [(-0.012, -0.045), (0.008, -0.054), (0.028, -0.061), (0.048, -0.066), (0.066, -0.068)]
    giros = [30, 70, 95, 120, 145]
    t_refri, t_tabla, t_chiq = a.p("refri"), a.p("tabla"), a.p("chiquita")
    t_solo, t_vas, t_cocinar = a.p("solo"), a.p("vas"), a.p("cocinar")
    saltos = [t_solo, t_solo + 0.31, t_solo + 0.62, t_solo + 0.93]
    destino = Vector((0.095, -0.027, 0.009))
    m = muneco(a, *pts[0], giros[0])
    t_baja0 = max(saltos[-1] + 0.3, t_vas - 0.05)
    t_baja1 = t_baja0 + 0.3

    @a.cada
    def _(tt):
        m.reposo()
        brincos(m, tt, pts, saltos, dura=0.28, alto=0.006, giros=giros)
        # pesa: se tambalea con el edificio encima
        tamb = (1 - tramo(tt, t_solo - 0.1, t_solo)) * onda(tt, 0.9)
        baja = suave(tramo(tt, t_baja0, t_baja1))
        ta = suave(tramo(tt, t_cocinar - 0.05, t_cocinar + 0.2))
        m.tronco(adelante=1.2 * onda(tt, 1.4) + 8 * baja * (1 - ta), lado=4 * tamb)
        mira = (-35 * suave(tramo(tt, t_refri, t_refri + 0.25)) * (1 - suave(tramo(tt, t_tabla - 0.2, t_tabla + 0.05)))
                + 40 * suave(tramo(tt, t_tabla - 0.2, t_tabla + 0.05)) * (1 - suave(tramo(tt, t_solo - 0.3, t_solo))))
        m.cabeza(giro=mira, inclina=10 * suave(tramo(tt, t_chiq, t_chiq + 0.2)) * (1 - tramo(tt, t_solo - 0.3, t_solo)),
                 asiente=-8 * (1 - baja) + 10 * baja * (1 - ta))
        if ta > 0:
            tada(m, ta)
            m.salto(tt, t_cocinar, dura=0.3, alto=0.006, desde=pts[-1], hasta=pts[-1])
        else:
            for s_ in (-1, 1):
                m.brazo(s_, adelante=mezcla(168, 85, baja), alza=14 * (1 - baja), codo=18 * (1 - baja))
        # el edificito: arriba de la cabeza, luego a la tabla con un aplastón
        bpy.context.view_layer.update()
        if baja <= 0:
            carga(m, e, giro=6 * tamb)
        else:
            x, y, z = m.raiz.location
            arriba = Vector((x, y, z + 0.044))
            p = arriba.lerp(destino, baja)
            p.z += 0.012 * math.sin(math.pi * baja)
            e.location = p
            e.rotation_euler = (0, 0, mezcla(m.raiz.rotation_euler.z, math.radians(-8), baja))
        cae = tramo(tt, t_baja1, t_baja1 + 0.3)
        k = 0.12 * math.exp(-5 * cae) * math.cos(9 * cae) if cae > 0 else 0.0
        e.scale = (1 + k * 0.5, 1 + k * 0.5, 1 - k)
        m.parpadea(tt, cada=2.6, fase=0.1)

    for k, t0 in enumerate(saltos):
        a.sonido(t0 + 0.28, "carton-%d" % (k % 3), 0.12)
    a.sonido(t_baja1, "carton-2", 0.26)


# ---------------------------------------------------------------- escena 3: las trampas de antes

@animada("03a")
def a03a(s, a):
    """«Antes, los juegos hacían trampa. Puertas lentísimas.» Toca la puerta, voltea con cara de pícaro y la
    puerta se abre de a poquito mientras él mira su reloj, desesperado."""
    T.ambiente(lampara=(-0.5, -0.4, 0.55), objetivo=(0, 0.05, 0.04), focos=0.6)
    T.ciudad_fondo(y=0.4)
    z = pz.caja_zapatos(puerta=0)
    z.location = (0, 0.06, 0)
    puerta = bpy.data.objects["zapatos-puerta-g"]
    a.actor(puerta)
    t.camara(s, (0.09, -0.19, 0.06), (0.005, 0.03, 0.035), lente=38, foco=0.2, f=8)
    x0, y0 = 0.034, -0.012
    g_puerta, g_camara, g_espera = -75, 15, -55
    m = muneco(a, x0, y0, g_puerta)
    t_trampa, t_puertas, t_lent = a.p("trampa"), a.p("Puertas"), a.p("lentisimas")
    toques = [0.18, 0.4, 0.62]
    rx, ry, rz = puerta.rotation_euler

    @a.cada
    def _(tt):
        # la puerta: de a poquito, a saltitos (cada 3 cuadros)
        u = tramo(tt, t_puertas + 0.1, a.dura + 0.3)
        paso = math.floor(u * 9) / 9
        puerta.rotation_euler = (rx, ry, rz - math.radians(55 * suave(paso) ** 1.3))
        m.reposo()
        m.pon(x0, y0, g_puerta)
        # voltea a la cámara para «trampa» y regresa a la puerta en «Puertas»
        m.salto(tt, t_trampa - 0.45, dura=0.28, alto=0.004, giro=(g_puerta, g_camara))
        if tt > t_puertas - 0.3:
            m.salto(tt, t_puertas - 0.2, dura=0.28, alto=0.004, giro=(g_camara, g_espera))
        toca = 1 - suave(tramo(tt, 0.75, 0.95))
        golpe = sum(brinquito(tt, t0 - 0.06, 0.16) for t0 in toques)
        picaro = suave(tramo(tt, t_trampa - 0.15, t_trampa + 0.1)) * (1 - suave(tramo(tt, t_puertas - 0.35, t_puertas - 0.15)))
        espera = suave(tramo(tt, t_puertas + 0.15, t_puertas + 0.45))
        reloj = espera * (1 - suave(tramo(tt, t_lent + 0.55, t_lent + 0.75)))
        harto = suave(tramo(tt, t_lent + 0.6, t_lent + 0.85))
        # golpea el pie (se sube y se baja) mientras espera
        pie = espera * abs(onda(tt, 0.7))
        m.tronco(adelante=1.0 * onda(tt, 1.5) + 2 * pie, lado=-4 * picaro)
        if pie > 0:
            m.aplasta(0.05 * pie)
        m.brazo(1, adelante=mezcla(0, 80, toca) * (1 if tt < 1.0 else 0), codo=(55 + 35 * golpe) * toca * (1 if tt < 1.0 else 0))
        if picaro > 0:
            hombros(m, picaro * 0.7)
        if reloj > 0:
            m.brazo(1, adelante=78 * reloj, codo=95 * reloj, gira=25 * reloj)
        if harto > 0:
            for s_ in (-1, 1):
                m.brazo(s_, alza=10 * harto, codo=5 * harto)
        m.cabeza(giro=22 * reloj + 55 * harto, inclina=14 * picaro - 8 * harto,
                 asiente=22 * reloj - 4 * harto)
        m.ojos_(mezcla(1.0, 0.55, max(picaro, harto)))
        if picaro < 0.5 and harto < 0.5:
            m.parpadea(tt, cada=2.3, fase=0.4)

    for t0 in toques:
        a.sonido(t0, "carton-%d" % int(t0 * 10 % 3), 0.14)
    a.sonido(t_puertas + 0.1, "engrane", 0.06, dura=int((a.dura - t_puertas) * 30))


@animada("03b")
def a03b(s, a):
    """«Pasillos en zigzag.» La figurita los recorre a brincos, dando vuelta en cada esquina."""
    T.ambiente(lampara=(-0.5, -0.3, 0.6), objetivo=(0, 0.1, 0.0), focos=0.6)
    g, fin = pz.pasillo_zigzag(tramos=5)
    g.location = (0, -0.06, 0)
    t.camara(s, (0.02, -0.25, 0.27), (0.0, 0.07, 0.0), lente=33, foco=0.36, f=9)
    pts = [(0.0, -0.085), (0.0, -0.06), (0.025, -0.035), (0.0495, -0.0105), (0.025, 0.0143), (0.0, 0.039),
           (0.025, 0.064)]
    giros = [180, 180, 135, 135, 225, 225, 135]
    saltos = [0.05 + 0.28 * k for k in range(len(pts) - 1)]
    m = muneco(a, *pts[0], 180)

    @a.cada
    def _(tt):
        m.reposo()
        k = brincos(m, tt, pts, saltos, dura=0.26, alto=0.006, giros=giros)
        m.tronco(adelante=4)
        for s_ in (-1, 1):
            m.brazo(s_, adelante=30 * onda(tt, 0.56, 0.25 * s_), codo=30)
        m.cabeza(giro=12 * onda(tt, 1.1))
        m.parpadea(tt, cada=2.0)

    for k, t0 in enumerate(saltos):
        a.sonido(t0 + 0.26, "carton-%d" % (k % 3), 0.1)


@animada("03c")
def a03c(s, a):
    """«Un tranvía donde no pasaba nada.» El tranvía avanza despacito, traqueteando; adentro la figurita
    cabecea de aburrimiento y bosteza en «nada»."""
    T.ambiente(lampara=(-0.5, -0.45, 0.55), objetivo=(0, 0.0, 0.03), focos=0.6)
    pz.vias("vias", 0.6, loc=(0, 0.02, 0), giro=math.radians(90))
    tr = pz.tranvia(escala=1.4)
    tr.location = (0.0, 0.02, 0.005)
    a.actor(tr)
    t.camara(s, (0.07, -0.2, 0.06), (0.0, 0.02, 0.035), lente=40, foco=0.21, f=8)
    zf = 0.005 + 0.0075 * 1.4 + 0.0021
    m = muneco(a, 0.012, 0.022, -30, z=zf, escala=0.8)
    t_nada = a.p("nada")

    @a.cada
    def _(tt):
        dx = mezcla(0.018, -0.016, tramo(tt, 0, a.dura + 0.6))
        bote = 0.0005 * abs(onda(tt, 0.33))
        tr.location = (dx, 0.02, 0.005 + bote)
        tr.rotation_euler = (math.radians(0.8 * onda(tt, 0.66)), 0, 0)
        m.reposo()
        m.pon(0.012 + dx, 0.022, -30, zf + bote)
        bost = suave(tramo(tt, t_nada - 0.1, t_nada + 0.25)) * (1 - suave(tramo(tt, t_nada + 0.8, t_nada + 1.1)))
        cabecea = suave(tramo(tt, 0.2, t_nada - 0.2)) * (1 - bost)
        m.tronco(adelante=-3 * bost + 3 * cabecea, lado=1.5 * onda(tt, 0.66))
        m.cabeza(asiente=24 * cabecea * (0.7 + 0.3 * onda(tt, 1.3)) - 18 * bost, inclina=10 * cabecea)
        for s_ in (-1, 1):
            m.brazo(s_, adelante=150 * bost, alza=25 * bost, codo=60 * bost)
        m.asombro(bost)
        m.ojos_(mezcla(0.45, 0.12, bost) if cabecea + bost > 0.3 else 1.0)


@animada("03d")
def a03d(s, a):
    """«No era suspenso: era el disco, cargando a escondidas.» Detrás de la puerta giran los engranes y el
    «cargando»; la figurita se asoma, niega, se espanta y pide silencio."""
    T.ambiente(lampara=(0.5, 0.75, 0.7), objetivo=(0, 0.06, 0.04), focos=0.6, fuerza=0.7)
    # la caja más alta: así la pared llena la parte de arriba del cuadro y no queda negro
    z = pz.caja_zapatos(puerta=12, abierta=True, h=0.14)
    z.location = (0, 0.06, 0)
    engs = [pz.engrane("eng1", r=0.026, dientes=12, loc=(-0.035, 0.07, 0.045), color=P["mostaza"], cara=-1),
            pz.engrane("eng2", r=0.018, dientes=8, loc=(0.0065, 0.072, 0.034), giro=0.2, color=P["turquesa"], cara=-1),
            pz.engrane("eng3", r=0.014, dientes=6, loc=(0.03, 0.074, 0.06), color=P["coral"], cara=-1)]
    d = pz.disco_cargando(r=0.016, activo=0, palillo=0.025)
    d.location = (0.045, 0.07, 0.0)
    d.rotation_euler = (0, 0, math.radians(180))
    disco = bpy.data.objects["cargando"]
    for e in engs + [disco]:
        e.rotation_mode = "ZYX"
    rel = [1.0, -1.5, 2.0]
    a.actor(engs, d)
    t.camara(s, (0.085, 0.24, 0.085), (0.02, 0.06, 0.042), lente=32, foco=0.19, f=8)
    # adentro de la caja, junto al «cargando», de cara a la cámara
    xf, yf, gf = 0.064, 0.036, 200
    m = muneco(a, xf, yf, gf)
    t_sus, t_disco, t_carg, t_esc = a.p("suspenso"), a.p("disco"), a.p("cargando"), a.p("escondidas")

    @a.cada
    def _(tt):
        # giran más rápido desde «cargando»
        vuelta = 2.4 * tt + 2.4 * max(0.0, tt - t_carg)
        for e, r_ in zip(engs, rel):
            e.rotation_euler = (math.radians(-90), 0, vuelta * r_ + 0.004 * onda(tt, 0.25))
        disco.rotation_euler = (math.radians(90), 0, -math.radians(45) * math.floor(tt * 6))
        m.reposo()
        m.pon(xf, yf, gf)
        niega = (1 - tramo(tt, t_sus + 0.5, t_sus + 0.7)) * tramo(tt, 0.0, 0.1)
        susto = suave(tramo(tt, t_disco - 0.05, t_disco + 0.15)) * (1 - suave(tramo(tt, t_esc - 0.25, t_esc)))
        shh = suave(tramo(tt, t_esc - 0.2, t_esc + 0.1))
        m.salto(tt, t_disco - 0.05, dura=0.3, alto=0.008)
        m.tronco(adelante=1.2 * onda(tt, 1.5) - 6 * susto + 5 * shh)
        m.cabeza(giro=28 * onda(tt, 0.42) * niega, asiente=-8 * susto + 6 * shh)
        if susto > 0:
            for s_ in (-1, 1):
                m.brazo(s_, alza=70 * susto, adelante=20 * susto, codo=45 * susto)
        if shh > 0:
            m.brazo(1, adelante=105 * shh, alza=-12 * shh, codo=125 * shh)
        m.asombro(susto)
        m.parpadea(tt, cada=2.0, fase=0.3)

    a.sonido(t_disco, "pop", 0.12)


# ---------------------------------------------------------------- escena 4: un mapa del doble

@animada("04a")
def a04a(s, a):
    """«Pero este mapa es más o menos el doble que el de ge te a cinco.» Brota la etiqueta del mapa grande,
    la figurita abre los brazos en «doble» y el mapa chico entra deslizándose."""
    T.ambiente(lampara=(-0.5, -0.3, 0.8), objetivo=(0, 0.03, 0.0), focos=0.6)
    pz.mapa("mapa6", 0.2, 0.14, semilla=61, islas=2, loc=(-0.012, 0.13, 0), giro=math.radians(4))
    m5 = pz.mapa("mapa5", 0.141, 0.099, semilla=52, islas=1, loc=(0.035, 0.07, 0.0018), giro=math.radians(-6))
    T.letrero("GTA 6", -0.072, 0.178, z=0.004, ancho=0.07, plano=True, giro=4, fondo=P["sombra"], tinta=P["crema"])
    T.letrero("GTA 5", 0.015, 0.045, z=0.0056, ancho=0.06, plano=True, giro=-6, fondo=P["sombra"], tinta=P["crema"])
    T.letrero("~×2", -0.075, 0.03, z=0.0002, ancho=0.065, plano=True, giro=8, fondo=P["mostaza"], tinta=P["sombra"])
    e5 = etq("GTA 5")
    t.camara(s, (0.0, -0.065, 0.42), (0.0, 0.06, 0.0), lente=35, foco=0.44, f=10)
    brota(a, etq("GTA 6"), a.p("mapa"), dura=0.5, tumba=0, vol=0.14)
    brota(a, etq("~×2"), a.p("doble"), dura=0.6, tumba=0, vol=0.22)
    a.actor(m5, e5)
    b5, be = tuple(m5.location), tuple(e5.location)
    t_que, t_cinco, t_doble, t_mapa = a.p("que"), a.p("cinco"), a.p("doble"), a.p("mapa")
    m = muneco(a, -0.09, 0.008, 200)

    @a.cada
    def _(tt):
        u = tramo(tt, t_que - 0.1, t_cinco - 0.1)
        dy = -0.2 * (1 - rebota(u, 1.4))
        gz = math.radians(-6 + 9 * (1 - u) * onda(tt, 0.5))
        m5.location = (b5[0] + 0.03 * (1 - u), b5[1] + dy, b5[2])
        m5.rotation_euler = (0, 0, gz)
        e5.location = (be[0] + 0.03 * (1 - u), be[1] + dy, be[2])
        e5.rotation_euler = (math.radians(-90), 0, gz)
        m.reposo()
        m.pon(-0.09, 0.008, 200)
        voltea = suave(tramo(tt, t_cinco - 0.2, t_cinco + 0.05))
        m.salto(tt, t_cinco - 0.3, dura=0.3, alto=0.005, giro=(200, 120))
        sen = suave(tramo(tt, t_mapa - 0.1, t_mapa + 0.2)) * (1 - suave(tramo(tt, t_doble - 0.4, t_doble - 0.15)))
        abre = suave(tramo(tt, t_doble - 0.15, t_doble + 0.1)) * (1 - suave(tramo(tt, t_que + 0.3, t_que + 0.6)))
        chico = suave(tramo(tt, t_cinco + 0.05, t_cinco + 0.3))
        m.salto(tt, t_doble - 0.1, dura=0.3, alto=0.007) if tt < t_cinco - 0.4 else None
        m.tronco(adelante=1.2 * onda(tt, 1.5))
        m.brazo(1, adelante=85 * sen, alza=8 * sen, codo=8 * sen)
        if abre > 0:
            for s_ in (-1, 1):
                m.brazo(s_, alza=95 * abre, codo=10 * abre)
        if chico > 0:
            for s_ in (-1, 1):
                m.brazo(s_, adelante=70 * chico, alza=-10 * chico, codo=40 * chico, gira=-18 * chico)
        m.cabeza(asiente=10 * sen - 10 * abre + 12 * chico, inclina=10 * chico)
        m.parpadea(tt, cada=2.5, fase=0.2)

    a.sonido(t_cinco - 0.1, "carton-1", 0.2)


@animada("04b")
def a04b(s, a):
    """«Y en plena carretera no puedes poner una puerta lenta.» El coche llega, frena en seco frente a la
    puerta y espera temblando mientras la puerta se abre de a poquito."""
    T.ambiente(lampara=(-0.6, -0.1, 0.5), objetivo=(0, 0.08, 0.02), focos=0.9)
    t.calle("carretera", largo=0.5, ancho=0.09, loc=(0, 0.1, 0), cruce=())
    for i, y in enumerate([0.05, 0.16, 0.27]):
        pl = t.palmera(f"pc{i}", alto=0.1, giro=i)
        pl.location = (-0.065 if i % 2 == 0 else 0.065, y, 0.0045)
    pu = pz.puerta_carretera()
    pu.location = (0, 0.1, 0.0006)
    c = t.coche("coche", P["coral"])
    c.location = (0.012, 0.0, 0.0006)
    c.rotation_euler = (0, 0, math.radians(92))
    T.ciudad_fondo(y=0.42)
    t.camara(s, (0.03, -0.1, 0.035), (0.0, 0.1, 0.035), lente=35, foco=0.18, f=11)
    hoja = bpy.data.objects["puerta-carr-hoja"]
    perilla = bpy.data.objects["puerta-carr-perilla"]
    bis = A.bisagra(hoja, (-0.027, 0.099, 0.0006))
    A.colgar([perilla], bis)
    a.actor(c, bis)
    t_y, t_no, t_puerta = a.p("Y"), a.p("no"), a.p("puerta")
    t_frena = t_no + 0.05
    y0, y1 = -0.01, 0.062

    @a.cada
    def _(tt):
        u = tramo(tt, t_y, t_frena)
        y = mezcla(y0, y1, u ** 1.6)
        # frenón: se clava de trompa y rebota
        f = tramo(tt, t_frena, t_frena + 0.5)
        cab = 5 * math.exp(-6 * f) * math.sin(math.pi * min(1, f * 3)) if f > 0 else 0.0
        tiembla = 0.0004 * onda(tt, 0.17) * tramo(tt, t_frena + 0.4, t_frena + 0.6)
        if f > 0:
            y = y1 - 0.002 * math.sin(math.pi * min(1, f * 2.5)) * math.exp(-3 * f)
        c.location = (0.012 + tiembla, y, 0.0006 + 0.0003 * abs(onda(tt, 0.2)) * (1 - f))
        c.rotation_euler = (0, math.radians(cab), math.radians(92 + 0.6 * onda(tt, 0.23) * tramo(tt, t_frena + 0.4, t_frena + 0.6)))
        # la puerta se abre lentííísimo, a saltitos
        v = tramo(tt, t_puerta - 0.1, a.dura + 0.5)
        ang = 22 * math.floor(v * 7) / 7
        rx, ry, rz = bis["reposo"]
        bis.rotation_euler = (rx, ry, rz + math.radians(ang))

    a.sonido(t_frena - 0.05, "freno", 0.3)


# ---------------------------------------------------------------- escena 5: el trenecito

def tren_que_avanza(a, y0, y1, desde=0.0, hasta=None, vagones=1):
    tr = pz.tren(loc=(0, y0, 0.0082), vagones=vagones)
    a.actor(tr)
    hasta = a.dura + 0.6 if hasta is None else hasta

    @a.cada
    def _(tt):
        y = mezcla(y0, y1, tramo(tt, desde, hasta))
        tr.location = (0, y, 0.0082 + 0.0005 * abs(onda(tt, 0.32)))
        tr.rotation_euler = (math.radians(0.7 * onda(tt, 0.32, 0.25)), 0, 0)
    humo(a, tr, (0, 0.019, 0.05))
    return tr


@animada("05a")
def a05a(s, a):
    """«Piensa en un trenecito con pocas vías.» El tren avanza echando humo de algodón; junto a la vía de atrás,
    la figurita cuenta los tramos."""
    T.ambiente(lampara=(-0.55, -0.3, 0.6), objetivo=(0, 0.02, 0.0), focos=0.7)
    T.ciudad_fondo(y=0.4)
    T.via_corta()
    tren_que_avanza(a, 0.03, 0.05)
    t.camara(s, (0.2, -0.2, 0.17), (0.0, 0.05, 0.01), lente=35, foco=0.33, f=10)
    m = muneco(a, 0.042, -0.07, 40)
    t_pocas, t_vias = a.p("pocas"), a.p("vias")
    cuenta = [t_pocas, t_pocas + 0.25, t_vias]

    @a.cada
    def _(tt):
        m.reposo()
        m.pon(0.042, -0.07, 40)
        sal = (1 - suave(tramo(tt, 0.9, 1.2))) * tramo(tt, 0, 0.1)
        sen = suave(tramo(tt, t_pocas - 0.25, t_pocas))
        m.tronco(adelante=1.2 * onda(tt, 1.5) + 6 * sen)
        m.brazo(1, alza=mezcla(25, 150, sal) * (1 - sen), codo=(25 + 28 * onda(tt, 0.38)) * sal)
        if sen > 0:
            # señala un tramo en cada golpe de la cuenta
            k = sum(1 for t0 in cuenta if tt >= t0)
            m.brazo(-1, adelante=55 * sen, alza=-10 + 14 * k, codo=8)
            m.cabeza(giro=-45 * sen + 12 * k, asiente=18 * sen + 6 * sum(brinquito(tt, t0, 0.16) for t0 in cuenta))
        m.parpadea(tt, cada=2.2)


@animada("05b")
def a05b(s, a):
    """«Quitas las de atrás y las pones adelante, antes de que llegue.» La figurita levanta el tramo de atrás,
    lo lleva cargando a brincos y lo azota adelante, antes de que llegue el tren."""
    T.ambiente(lampara=(-0.55, -0.3, 0.6), objetivo=(0, 0.02, 0.0), focos=0.7)
    T.ciudad_fondo(y=0.4)
    tramos = T.via_corta()
    pieza = tramos[0]
    a.actor(pieza)
    tren_que_avanza(a, 0.05, 0.085)
    t.camara(s, (0.2, -0.2, 0.17), (0.0, 0.05, 0.02), lente=35, foco=0.33, f=10)
    t_quitas, t_atras, t_pones, t_antes, t_llegue = a.p("Quitas"), a.p("atras"), a.p("pones"), a.p("antes"), a.p("llegue")
    xf = 0.03
    pts = [(xf, -0.075 + k * 0.045) for k in range(6)]
    saltos = [t_atras + 0.15 + k * 0.3 for k in range(5)]
    giros = [180] * 6
    t_levanta0, t_levanta1 = t_quitas, t_atras - 0.05
    t_baja0 = max(saltos[-1] + 0.33, t_antes - 0.15)
    t_baja1 = t_baja0 + 0.28
    m = muneco(a, xf, -0.075, -90)

    @a.cada
    def _(tt):
        m.reposo()
        brincos(m, tt, pts, saltos, dura=0.27, alto=0.006, giros=giros)
        # voltea hacia el tramo para levantarlo y hacia adelante para llevarlo
        if tt < saltos[0] - 0.08:
            g = mezcla(-90, 180, suave(tramo(tt, t_levanta1, saltos[0] - 0.08)))
            m.raiz.rotation_euler = (0, 0, math.radians(g))
        if tt > t_baja0 - 0.2:
            g = mezcla(180, 270, suave(tramo(tt, t_baja0 - 0.2, t_baja0)))
            m.raiz.rotation_euler = (0, 0, math.radians(g))
        lev = suave(tramo(tt, t_levanta0, t_levanta1))
        baja = suave(tramo(tt, t_baja0, t_baja1))
        limpia = suave(tramo(tt, t_baja1 + 0.15, t_baja1 + 0.4))
        m.tronco(adelante=1.2 * onda(tt, 1.4) + 18 * math.sin(math.pi * lev) + 14 * baja * (1 - limpia))
        if limpia > 0:
            m.brazo(1, adelante=130 * limpia, codo=120 * limpia, gira=20 * limpia)
            m.brazo(-1, alza=20 * limpia)
            m.cabeza(inclina=-12 * limpia, asiente=-6 * limpia)
        else:
            for s_ in (-1, 1):
                u = lev * (1 - baja)
                m.brazo(s_, adelante=mezcla(40 + 128 * lev, 60, baja), alza=14 * u, codo=18 * u)
        bpy.context.view_layer.update()
        x, y, z = m.raiz.location
        arriba = Vector((x, y, z + 0.044 * m.cuerpo.scale.z))
        suelo0, suelo1 = Vector((0, -0.075, 0)), Vector((0, 0.15, 0))
        if lev < 1:
            p = suelo0.lerp(arriba, lev)
            p.z += 0.01 * math.sin(math.pi * lev)
            pieza.location = p
            pieza.rotation_euler = (0, 0, math.radians(8 * math.sin(math.pi * lev)))
        elif baja <= 0:
            pieza.location = arriba
            pieza.rotation_euler = (0, 0, math.radians(3 * onda(tt, 0.6)))
        else:
            p = arriba.lerp(suelo1, baja)
            p.z += 0.008 * math.sin(math.pi * baja)
            pieza.location = p
            pieza.rotation_euler = (0, 0, 0)
        m.parpadea(tt, cada=2.4, fase=0.3)

    for k, t0 in enumerate(saltos):
        a.sonido(t0 + 0.27, "carton-%d" % (k % 3), 0.1)
    a.sonido(t_baja1, "carton-1", 0.28)


@animada("05c")
def a05c(s, a):
    """«El mapa funciona igual: solo están puestos los pedazos que tienes cerca.» La figurita avanza un cuadro;
    las losetas de atrás vuelan por encima y caen adelante."""
    T.ambiente(lampara=(-0.5, -0.35, 0.7), objetivo=(0, 0.0, 0.0), focos=0.6)
    T.losetas_cerca(1)
    t.camara(s, (0.0, -0.2, 0.26), (0.0, 0.04, 0.0), lente=32, foco=0.33, f=10)
    atras = [bpy.data.objects[f"los{k}-g"] for k in (0, 3, 6)]
    a.actor(atras)
    t_func, t_igual, t_solo, t_puestos, t_cerca = a.p("funciona"), a.p("igual"), a.p("solo"), a.p("puestos"), a.p("cerca")
    vuelos = [t_igual + 0.25 + 0.22 * k for k in range(3)]
    zf = 0.0046
    pts = [(0, 0), (0, 0.031), (0, 0.062)]
    m = muneco(a, 0, 0, -10, z=zf)

    @a.cada
    def _(tt):
        for k, lo in enumerate(atras):
            x0 = (k - 1) * 0.062
            u = tramo(tt, vuelos[k], vuelos[k] + 0.6)
            y = mezcla(-0.062, 0.124, suave(u))
            z = 0.1 * math.sin(math.pi * u)
            lo.location = (x0, y, z)
            lo.rotation_euler = (math.radians(-25 * math.sin(math.pi * u)), math.radians(12 * math.sin(2 * math.pi * u)),
                                 math.radians(180 * suave(u)))
            # al caer rebota
            v = tramo(tt, vuelos[k] + 0.6, vuelos[k] + 0.9)
            if 0 < v < 1:
                lo.location = (x0, 0.124, 0.006 * abs(math.sin(math.pi * v * 2)) * (1 - v))
        m.reposo()
        brincos(m, tt, pts, [t_func, t_func + 0.33], dura=0.28, alto=0.006, giros=[-10, 180, 180], z=zf)
        # mira volar las losetas y al final presume lo que tiene cerca
        mira = suave(tramo(tt, vuelos[0] - 0.1, vuelos[0] + 0.2)) * (1 - suave(tramo(tt, vuelos[-1] + 0.7, vuelos[-1] + 1.0)))
        abre = suave(tramo(tt, t_cerca - 0.2, t_cerca + 0.1))
        m.tronco(adelante=1.2 * onda(tt, 1.5) - 5 * mira)
        m.cabeza(asiente=-20 * mira + 14 * mira * onda(tt, 1.2), giro=20 * mira * onda(tt, 0.9))
        if tt > t_cerca - 0.3:
            m.salto(tt, t_cerca - 0.1, dura=0.4, alto=0.008, desde=pts[-1], hasta=pts[-1], giro=(180, 540))
        for s_ in (-1, 1):
            m.brazo(s_, alza=100 * abre, codo=10 * abre)
        m.parpadea(tt, cada=2.3)

    for k, t0 in enumerate(vuelos):
        a.sonido(t0 + 0.6, "carton-%d" % (k % 3), 0.2)


@animada("05d")
def a05d(s, a):
    """«Con la gente y los coches, lo mismo.» Brotan las personitas y los coches alrededor de la figurita."""
    T.ambiente(lampara=(-0.5, -0.35, 0.7), objetivo=(0, 0.0, 0.0), focos=0.6)
    T.losetas_cerca(1)
    t.camara(s, (0.0, -0.21, 0.15), (0.0, 0.02, 0.012), lente=28, foco=0.25, f=11)
    t_gente, t_coches, t_mismo = a.p("gente"), a.p("coches"), a.p("mismo")
    # en las calles de las losetas, donde no las tapan los edificios
    gente = []
    for q, (x, y, g, c) in enumerate([(0.004, 0.068, 200, P["coral"]), (-0.062, 0.0, 120, P["mostaza"]),
                                       (0.062, -0.04, 240, P["crema"])]):
        f = T.figura(x, y, g, nombre=f"gente{q}", escala=0.85, chamarra=c, gorra=P["turquesa"])
        f.location.z = 0.0046
        gente.append(f)
    autos = []
    for q, (x, y, g, c) in enumerate([(-0.062, 0.055, 90, P["turquesa"]), (0.0, -0.064, -90, P["mostaza"])]):
        co = t.coche(f"auto{q}", c, escala=0.7)
        co.location = (x, y, 0.0046)
        co.rotation_euler = (0, 0, math.radians(g))
        autos.append(co)
    for q, g in enumerate(gente):
        brota(a, g, t_gente + 0.12 * q, dura=0.45, tumba=0, vol=0.12)
    for q, c in enumerate(autos):
        brota(a, c, t_coches + 0.14 * q, dura=0.45, tumba=0, vol=0.14)
    by = [c.location.y for c in autos]

    @a.cada
    def _(tt):
        for q, c in enumerate(autos):
            c.location.y = by[q] + (0.012 if q == 0 else -0.01) * tramo(tt, t_coches + 0.5, a.dura + 0.5)
    m = muneco(a, 0, 0, -10, z=0.0046)

    @a.cada
    def _(tt):
        m.reposo()
        m.pon(0, 0, -10, 0.0046)
        enc = suave(tramo(tt, t_mismo - 0.15, t_mismo + 0.1))
        mira = suave(tramo(tt, t_gente, t_gente + 0.2))
        m.tronco(adelante=1.2 * onda(tt, 1.5))
        m.cabeza(giro=(30 * onda(tt, 1.4)) * mira * (1 - enc), inclina=14 * enc,
                 asiente=10 * math.sin(math.pi * tramo(tt, t_mismo + 0.15, t_mismo + 0.45)))
        hombros(m, enc)
        m.parpadea(tt, cada=2.1, fase=0.6)


# ---------------------------------------------------------------- escena 6: popote contra manguera

def canica_de_color(nombre, color):
    """La canica de vidrio sale casi negra con pocas muestras: en la animación va de plástico brillante de color."""
    o = bpy.data.objects[nombre]
    o.data.materials.clear()
    o.data.materials.append(t.plastico(color, 0.12, 0.8))
    for extra in (nombre + "-nucleo", nombre + "-n"):
        if extra in bpy.data.objects:
            bpy.data.objects[extra].hide_render = True
    return o


class Chorro:
    """Las canicas del chorro de la manguera (las mismas que pone piezas.manguera), corriendo por su arco."""

    def __init__(self, nombre="manguera", n=46, semilla=4):
        import random
        rng = random.Random(semilla)
        boca = Vector((0.058, -0.013, 0.044))
        self.dirb = (boca - Vector((0.045, -0.016, 0.02))).normalized()
        self.sal = boca + self.dirb * 0.032
        self.canicas = []
        cols = [P["turquesa"], P["coral"], P["mostaza"], P["crema"], "#5E8F4C"]
        for i in range(n):
            u = (i + rng.random() * 0.6) / n
            abre = 0.004 + 0.02 * u
            j = Vector((rng.uniform(-abre, abre), rng.uniform(-abre, abre), rng.uniform(-abre, abre))) / abre
            objs = [o for o in bpy.data.objects if o.name == f"{nombre}-can{i}"]
            canica_de_color(f"{nombre}-can{i}", cols[i % len(cols)])
            self.canicas.append((u, j, objs))

    def objetos(self):
        return [o for _, _, objs in self.canicas for o in objs]

    def pon(self, tt, vel=0.42, prende=None):
        """prende: segundo en que abre la llave (antes no sale nada; luego el chorro avanza desde la boquilla)."""
        for u0, j, objs in self.canicas:
            u = (u0 + vel * tt) % 1.0
            vis = True
            if prende is not None:
                frente = (tt - prende) * vel * 1.6
                u = (u0 + vel * max(0.0, tt - prende)) % 1.0
                vis = tt >= prende and u <= frente
            abre = 0.004 + 0.02 * u
            d = self.dirb
            p = self.sal + Vector((d.x * 0.45 * u, d.y * 0.45 * u, d.z * 0.45 * u - 0.18 * u * u)) + j * abre
            for o in objs:
                o.location = p
                o.hide_render = not vis


@animada("06a")
def a06a(s, a):
    """«El disco de una pe ese cinco lee cinco gigas y medio por segundo,» La manguera escupe canicas sin parar;
    brotan los letreros y la figurita se agarra la gorra."""
    T.ambiente(lampara=(-0.55, -0.35, 0.6), objetivo=(0.05, 0.12, 0.05), focos=0.7)
    T.ciudad_fondo(y=0.45)
    mg = pz.manguera()
    mg.location = (-0.02, 0.0, 0)
    ch = Chorro()
    a.actor(ch.objetos())
    T.letrero("PS5", -0.015, -0.075, ancho=0.042, palillo=0.03, giro=8, fondo=P["turquesa"], tinta=P["crema"])
    T.letrero("5.5 GB/s", -0.01, 0.03, ancho=0.075, palillo=0.13, giro=4)
    t.camara(s, (0.03, -0.34, 0.13), (0.04, 0.0, 0.10), lente=30, foco=0.31, f=9)
    brota(a, etq("PS5"), a.p("pe"), dura=0.5, vol=0.16)
    brota(a, etq("5.5 GB/s"), a.p("cinco", 1), dura=0.6, vol=0.22)
    a.completo = True
    m = muneco(a, 0.065, -0.045, -25)

    @a.cada
    def _(tt):
        ch.pon(tt)
        mg.location = (-0.02 + 0.0005 * onda(tt, 0.16), 0.0, 0)
        m.reposo()
        m.pon(0.065, -0.045, -25)
        m.tronco(adelante=-6 + 1.5 * onda(tt, 0.3), lado=3 * onda(tt, 0.45))
        m.brazo(1, adelante=150, alza=20, codo=110)  # se agarra la gorra
        m.brazo(-1, alza=35 + 8 * onda(tt, 0.3), codo=20)
        m.cabeza(giro=-55, asiente=-8, inclina=-6 * onda(tt, 0.6))
        m.asombro(0.7)
        m.parpadea(tt, cada=1.9)


@animada("06b")
def a06b(s, a):
    """«unas cien veces más que el de pe ese cuatro.» Del popote sale una sola canica, de a poquito, y cae en
    «cuatro»; la figurita la espera aburrida y le aplaude sin ganas."""
    T.ambiente(lampara=(-0.55, -0.35, 0.6), objetivo=(0, 0.02, 0.02), focos=0.7)
    T.ciudad_fondo(y=0.45)
    pp = pz.popote()
    pp.location = (0, -0.01, 0)
    pp.rotation_euler = (0, 0, math.radians(-20))
    T.letrero("PS4", -0.008, -0.03, ancho=0.04, palillo=0.025, giro=12, fondo=P["sombra"], tinta=P["crema"])
    T.letrero("~×100", 0.012, 0.045, ancho=0.06, palillo=0.05, giro=-10, fondo=P["mostaza"], tinta=P["sombra"])
    t.camara(s, (0.06, -0.2, 0.08), (0.005, 0.02, 0.03), lente=40, foco=0.22, f=9)
    brota(a, etq("~×100"), a.p("cien"), dura=0.6, vol=0.22)
    brota(a, etq("PS4"), a.p("pe", 1), dura=0.5, vol=0.14)
    can = [canica_de_color("popote-can", P["turquesa"])]
    a.actor(can)
    eje = Vector((0, math.sin(math.radians(80)), math.cos(math.radians(80))))
    salida = Vector((0, 0.075 * math.sin(math.radians(80)), 0.0165 + 0.075 * math.cos(math.radians(80))))
    borde = salida + Vector((0, 0.006, -0.0045))
    t_cuatro = a.p("cuatro")
    # más allá de la punta del popote, de frente: la canica rueda hacia ella
    xf, yf, gf = 0.027, 0.118, 8
    m = muneco(a, xf, yf, gf)

    @a.cada
    def _(tt):
        # se asoma a saltitos (cada 3 cuadros) y en «cuatro» cae al tapete y rueda tantito
        u = math.floor(tramo(tt, 0.1, t_cuatro - 0.05) * 7) / 7
        if tt < t_cuatro:
            p = (salida - eje * 0.012).lerp(borde, u)
        else:
            v = tramo(tt, t_cuatro, t_cuatro + 0.25)
            p = borde.lerp(Vector((0, borde.y + 0.008, 0.003)), v)
            p.z = borde.z - (borde.z - 0.003) * v * v
            w = tramo(tt, t_cuatro + 0.25, t_cuatro + 0.9)
            if w > 0:
                p = Vector((0, borde.y + 0.008 + 0.012 * sale(w), 0.003 + 0.0015 * abs(math.sin(math.pi * 3 * w)) * (1 - w)))
        for o in can:
            o.location = p
        m.reposo()
        m.pon(xf, yf, gf)
        cae = tramo(tt, t_cuatro + 0.1, t_cuatro + 0.3)
        aplaude = cae * (1 - tramo(tt, t_cuatro + 0.9, t_cuatro + 1.1))
        m.tronco(adelante=10 * (1 - cae) + 1.0 * onda(tt, 1.6))
        m.cabeza(asiente=18 * (1 - cae), giro=-15 * cae, inclina=8 * (1 - cae) * onda(tt, 1.8))
        for s_ in (-1, 1):
            m.brazo(s_, adelante=(10 + 50 * aplaude) , alza=-8 * aplaude, codo=(35 + 25 * abs(onda(tt, 0.34))) * aplaude,
                    gira=-25 * aplaude)
        m.ojos_(0.5 if cae < 1 else 1.0)

    a.sonido(t_cuatro + 0.25, "canica-1", 0.4)
    a.sonido(t_cuatro + 0.5, "canica-0", 0.2)


@animada("06c")
def a06c(s, a):
    """«Es pasar de un popote a una manguera de bomberos.» El popote suelta su canica en «popote» y en
    «manguera» se abre la llave: el chorro sale de golpe."""
    T.ambiente(lampara=(-0.55, -0.35, 0.6), objetivo=(0.05, 0.1, 0.03), focos=0.7)
    T.ciudad_fondo(y=0.5)
    pp = pz.popote(largo=0.12)
    pp.location = (-0.025, -0.075, 0)
    pp.rotation_euler = (0, 0, math.radians(-10))
    mg = pz.manguera()
    mg.location = (0.03, 0.02, 0)
    ch = Chorro()
    a.actor(ch.objetos())
    can = [canica_de_color("popote-can", P["turquesa"])]
    a.actor(can)
    t.camara(s, (0.02, -0.36, 0.15), (0.04, 0.0, 0.11), lente=30, foco=0.36, f=10)
    a.completo = True
    largo = 0.12
    eje = Vector((0, math.sin(math.radians(80)), math.cos(math.radians(80))))
    salida = Vector((0, largo / 2 * math.sin(math.radians(80)), 0.0165 + largo / 2 * math.cos(math.radians(80))))
    borde = salida + Vector((0, 0.006, -0.0045))
    t_popote, t_mang = a.p("popote"), a.p("manguera")

    @a.cada
    def _(tt):
        ch.pon(tt, prende=t_mang - 0.05)
        sacude = tramo(tt, t_mang, t_mang + 0.3)
        mg.location = (0.03 + 0.0007 * onda(tt, 0.15) * sacude, 0.02, 0)
        v = tramo(tt, t_popote - 0.1, t_popote + 0.2)
        p = (salida - eje * 0.006).lerp(borde, min(1, v * 2))
        if v > 0.5:
            w = (v - 0.5) * 2
            p = Vector((0, borde.y + 0.006 * w, borde.z - (borde.z - 0.003) * w * w))
        for o in can:
            o.location = p

    a.sonido(t_popote + 0.2, "canica-2", 0.3)
    a.sonido(t_mang - 0.05, "chorro", 0.22, dura=int((a.dura - t_mang + 0.6) * 30))


# ---------------------------------------------------------------- escena 7: la ventanita es la cámara

class Rejilla:
    """Las manzanas de tomas.ciudad_rejilla, cada una en dos versiones (pintada y de cartón crudo) para que lo
    pintado cambie en vivo según hacia dónde ve el marco."""

    def __init__(self, origen=(0.0, -0.05), semi=26.0):
        import random
        o = Vector(origen)
        rng = random.Random(9)
        self.semi = semi
        self.cuadras = []
        k = 0
        for y in (0.05, 0.13, 0.21, 0.29):
            for x in (-0.225, -0.15, -0.075, 0.0, 0.075, 0.15, 0.225):
                rel = Vector((x, y)) - o
                ang = math.degrees(math.atan2(rel.x, rel.y))
                es_alto = (x, y) == (0.0, 0.05)
                h = 0.2 if es_alto else rng.uniform(0.06, 0.12)
                col = P["coral"] if es_alto else [P["coral"], P["turquesa"]][k % 2]
                dx = rng.uniform(-0.004, 0.004)
                gz = rng.uniform(-3, 3)
                par = []
                for pinta in (True, False):
                    e = t.edificio(f"rej{k}" + ("" if pinta else "-c"), w=0.052, d=0.052, h=h, color=col,
                                   ventanas=(2, max(3, round(h / 0.03))), modo="completo", pintado=pinta,
                                   luz=1.0 if pinta else 0.0, tanque=False, techo_pintado=True)
                    e.location = (x + dx, y, 0)
                    e.rotation_euler = (0, 0, math.radians(gz))
                    par.append(e)
                self.cuadras.append(dict(pin=par[0], cru=par[1], ang=ang, dist=rel.length, alto=es_alto, h=h))
                k += 1
        for y in (0.01, 0.09, 0.17, 0.25):
            t.caja(f"calleH{y}", (0.5, 0.026, 0.0006), (0, y, 0.0003), t.cartulina("#4A484C"))
        for x in (-0.1875, -0.1125, -0.0375, 0.0375, 0.1125, 0.1875):
            t.caja(f"calleV{x}", (0.022, 0.32, 0.0006), (x, 0.17, 0.0003), t.cartulina("#4A484C"))

    def objetos(self):
        return [c[k] for c in self.cuadras for k in ("pin", "cru")]

    def pinta(self, c, direccion, ocultos=True, fuera=True):
        dentro = abs(c["ang"] - direccion) < self.semi
        tapado = ocultos and not c["alto"] and abs(c["ang"]) < 9 and c["dist"] > 0.1 and dentro
        return (dentro or not fuera) and not tapado

    def pon(self, c, pinta, brinco=0.0):
        ver(c["pin"], pinta)
        ver(c["cru"], not pinta)
        for e in (c["pin"], c["cru"]):
            e.location.z = 0.006 * brinco
            e.scale = (1 + 0.06 * brinco, 1 + 0.06 * brinco, 1 - 0.1 * brinco)


def marco_animado(a, origen=(0.0, -0.05)):
    mc = pz.marco()
    mc.location = (origen[0], origen[1], 0)
    a.actor(mc)
    return mc


LAMPARA_REJILLA = dict(lampara=(-0.55, -0.25, 0.6), objetivo=(0, 0.12, 0.03), focos=0.8)


@animada("07a")
def a07a(s, a):
    """«Y tampoco se dibuja todo. Asómate por una ventanita de cartón: esa es tu cámara.» La figurita mira a los
    lados, brinca al frente y la ventanita se levanta del piso como libro desplegable; en «cámara» la señala."""
    T.ambiente(**LAMPARA_REJILLA)
    rj = Rejilla()
    for c in rj.cuadras:
        rj.pon(c, True)
    mc = marco_animado(a)
    t.camara(s, (0.04, -0.25, 0.15), (0.0, -0.03, 0.0), lente=24, foco=0.2, f=9)
    t_todo, t_asom, t_vent, t_cam = a.p("todo"), a.p("Asomate"), a.p("ventanita"), a.p("camara")
    m = muneco(a, 0.0, -0.105, 180)

    @a.cada
    def _(tt):
        k = resorte(tramo(tt, t_vent - 0.1, t_vent + 0.5), 1.6, 4.5)
        mc.rotation_euler = (math.radians(-90 * (1 - k)), 0, 0)
        ver(mc, tt >= t_vent - 0.4)
        m.reposo()
        brincos(m, tt, [(0.0, -0.105), (0.0, -0.082)], [t_asom], dura=0.3, alto=0.006, giros=[180, 180])
        busca = tramo(tt, 0.1, t_todo + 0.5) * (1 - tramo(tt, t_todo + 0.5, t_todo + 0.7))
        asoma = suave(tramo(tt, t_vent + 0.3, t_vent + 0.6))
        sen = suave(tramo(tt, t_cam - 0.3, t_cam))
        m.tronco(adelante=1.2 * onda(tt, 1.5) + 12 * asoma * (1 - sen))
        m.cabeza(giro=45 * onda(tt, 1.3) * busca + 70 * sen, asiente=-6 * asoma)
        if sen > 0:
            m.brazo(-1, adelante=85 * sen, alza=-25 * sen, codo=8 * sen)
        m.parpadea(tt, cada=2.4)

    a.sonido(t_vent, "carton-0", 0.2)


@animada("07b")
def a07b(s, a):
    """«Lo que queda fuera, no se pinta.» Desde arriba: en «no se pinta» lo que queda fuera de la ventanita se
    despinta en ola, cada edificio con su brinquito."""
    T.ambiente(**LAMPARA_REJILLA)
    rj = Rejilla()
    mc = marco_animado(a)
    m = muneco(a, 0.0, -0.08, 180)
    a.actor(rj.objetos())
    a.completo = True
    t.camara(s, (0.0, -0.28, 0.42), (0.0, -0.02, 0.0), lente=26, foco=0.45, f=11)
    t_no = a.p("no")

    @a.cada
    def _(tt):
        for c in rj.cuadras:
            if rj.pinta(c, 0.0, ocultos=False):
                rj.pon(c, True)
                continue
            t0 = t_no + 0.012 * (abs(c["ang"]) - rj.semi)
            rj.pon(c, tt < t0, brinco=brinquito(tt, t0 - 0.05, 0.2))
        m.reposo()
        m.pon(0.0, -0.08, 180)

    a.sonido(t_no, "cinta", 0.14)
    a.sonido(t_no + 0.3, "carton-1", 0.16)


@animada("07c")
def a07c(s, a):
    """«Lo que tapa un edificio, tampoco.» El edificio alto se estira en «tapa» y los que quedan detrás se
    despintan uno por uno."""
    T.ambiente(**LAMPARA_REJILLA)
    rj = Rejilla()
    mc = marco_animado(a)
    m = muneco(a, 0.0, -0.08, 180)
    a.actor(rj.objetos())
    a.completo = True
    t.camara(s, (0.17, -0.14, 0.33), (0.0, 0.15, 0.03), lente=33, foco=0.45, f=11)
    t_tapa, t_tampoco = a.p("tapa"), a.p("tampoco", 1)
    alto = [c for c in rj.cuadras if c["alto"]][0]
    tapados = sorted([c for c in rj.cuadras if rj.pinta(c, 0.0, ocultos=False) and not rj.pinta(c, 0.0)],
                     key=lambda c: c["dist"])

    @a.cada
    def _(tt):
        for c in rj.cuadras:
            if c in tapados:
                t0 = t_tampoco + 0.12 * tapados.index(c)
                rj.pon(c, tt < t0, brinco=brinquito(tt, t0 - 0.05, 0.2))
            else:
                rj.pon(c, rj.pinta(c, 0.0, ocultos=False))
        k = resorte(tramo(tt, t_tapa - 0.05, t_tapa + 0.45), 1.6, 4.5)
        for e in (alto["pin"], alto["cru"]):
            st = 1 + 0.25 * math.sin(math.pi * k) if k < 1 else 1.0
            e.scale = (1 / math.sqrt(st), 1 / math.sqrt(st), st)
        m.reposo()
        m.pon(0.0, -0.08, 180)

    for k in range(len(tapados)):
        a.sonido(t_tampoco + 0.12 * k, "carton-%d" % (k % 3), 0.12)


@animada("07d")
def a07d(s, a):
    """«Y se recalcula unas treinta veces por segundo.» La figurita gira la ventanita de un lado a otro y lo
    pintado la sigue en cada cuadro."""
    T.ambiente(**LAMPARA_REJILLA)
    rj = Rejilla()
    mc = marco_animado(a)
    m = muneco(a, 0.0, -0.08, 180)
    a.actor(rj.objetos())
    a.completo = True
    T.letrero("30/s", -0.075, -0.075, ancho=0.07, palillo=0.05, giro=0, fondo=P["mostaza"], tinta=P["sombra"])
    brota(a, etq("30/s"), a.p("treinta"), dura=0.6, vol=0.22)
    t.camara(s, (0.0, -0.28, 0.42), (0.0, -0.02, 0.0), lente=26, foco=0.45, f=11)
    t_rec = a.p("recalcula")
    o = Vector((0.0, -0.05))

    @a.cada
    def _(tt):
        u = tramo(tt, t_rec, t_rec + 0.4)
        d = 24 * math.sin(2 * math.pi * max(0.0, tt - t_rec) / 1.5) * suave(u)
        r = math.radians(d)
        mc.rotation_euler = (0, 0, -r)
        for c in rj.cuadras:
            rj.pon(c, rj.pinta(c, d))
        m.reposo()
        m.pon(o.x - math.sin(r) * 0.03, o.y - math.cos(r) * 0.03, 180 - d)
        for s_ in (-1, 1):
            m.brazo(s_, adelante=60, codo=30)

    a.sonido(t_rec, "cinta", 0.1)


# ---------------------------------------------------------------- escena 8: lo lejano

def bloque_entero():
    """El bloque de cartón de carretera_lejana, parado en el tapete (no medio enterrado)."""
    b = bpy.data.objects.get("lejos")
    if b is not None and b.type == "MESH":
        b.location.z = 0.095
    return b


@animada("08a")
def a08a(s, a):
    """«¿Y lo lejano? Es como un anuncio de carretera: de lejos, perfecto;» La figurita se hace visera con la
    mano; el espectacular se levanta en «anuncio» y en «perfecto» la figurita da el visto bueno."""
    T.ambiente(lampara=(-0.6, -0.1, 0.5), objetivo=(0, 0.2, 0.03), focos=0.9)
    T.carretera_lejana(None, cerca=False, anuncio=True)
    an = bpy.data.objects["anuncio"]
    a.actor(an)
    t.camara(s, (0.02, -0.17, 0.035), (-0.05, 0.3, 0.075), lente=50, foco=0.48, f=11)
    t_lej, t_anuncio, t_perf = a.p("lejano"), a.p("anuncio"), a.p("perfecto")
    m = muneco(a, 0.012, -0.05, 190)
    rx, ry, rz = an.rotation_euler

    @a.cada
    def _(tt):
        k = resorte(tramo(tt, t_anuncio - 0.1, t_anuncio + 0.5), 1.6, 4.5)
        an.rotation_euler = (rx + math.radians(-90 * (1 - k)), ry, rz)
        ver(an, tt >= t_anuncio - 0.35)
        m.reposo()
        m.pon(0.012, -0.05, 190)
        vis = suave(tramo(tt, t_lej - 0.1, t_lej + 0.2)) * (1 - suave(tramo(tt, t_perf - 0.4, t_perf - 0.15)))
        ok = suave(tramo(tt, t_perf - 0.15, t_perf + 0.1))
        m.tronco(adelante=1.2 * onda(tt, 1.5) + 8 * vis)
        m.brazo(1, adelante=150 * vis, alza=25 * vis, codo=115 * vis)
        if ok > 0:
            m.brazo(-1, adelante=80 * ok, alza=20 * ok, codo=95 * ok)
        m.cabeza(giro=-15 * vis + 30 * ok + 10 * onda(tt, 1.7) * vis, asiente=-6 * vis + 10 * math.sin(math.pi * tramo(tt, t_perf, t_perf + 0.35)))
        m.parpadea(tt, cada=2.3)

    a.sonido(t_anuncio, "carton-0", 0.2)


@animada("08b")
def a08b(s, a):
    """«de cerca, puros puntitos.» La cámara se acerca al espectacular hasta ver los puntos de tinta."""
    T.ambiente(lampara=(-0.5, -0.4, 0.5), objetivo=(0, 0.0, 0.08), focos=0.9)
    an = pz.anuncio(puntos=True)
    an.location = (0, 0, 0)
    cam = t.camara(s, (0.012, -0.16, 0.088), (0.012, 0.0, 0.088), lente=50, foco=0.16, f=8)
    a.completo = True
    t_cerca, t_puros = a.p("cerca"), a.p("puros")

    @a.cada
    def _(tt):
        u = suave(tramo(tt, 0.0, t_puros + 0.35))
        y = mezcla(-0.16, -0.05, u)
        cam.location = (0.012 + 0.002 * u, y, 0.088)
        cam.data.dof.focus_distance = abs(y) - 0.001


@animada("08c")
def a08c(s, a):
    """«Ese edificio es casi un bloque.» La figurita lo señala; el bloque brinca en «bloque» y ella se encoge de
    hombros mirando a la cámara."""
    T.ambiente(lampara=(-0.6, -0.1, 0.5), objetivo=(0, 0.2, 0.03), focos=0.9)
    T.carretera_lejana("bloque")
    b = bloque_entero()
    a.actor(b)
    t.camara(s, (0.02, -0.16, 0.04), (0.0, 0.4, 0.08), lente=45, foco=0.6, f=11)
    t_ese, t_bloque = a.p("Ese"), a.p("bloque")
    m = muneco(a, 0.012, -0.05, 172)
    bz = b.location.z

    @a.cada
    def _(tt):
        h = brinquito(tt, t_bloque, 0.3)
        b.location.z = bz + 0.012 * h
        cae = tramo(tt, t_bloque + 0.3, t_bloque + 0.6)
        k = 0.12 * math.exp(-5 * cae) * math.cos(9 * cae) if cae > 0 else 0.0
        b.scale = (1 + 0.5 * k, 1 + 0.5 * k, 1 - k)
        m.reposo()
        m.pon(0.012, -0.05, 172)
        sen = suave(tramo(tt, t_ese - 0.05, t_ese + 0.2)) * (1 - suave(tramo(tt, t_bloque - 0.1, t_bloque + 0.15)))
        enc = suave(tramo(tt, t_bloque + 0.1, t_bloque + 0.35))
        m.tronco(adelante=1.2 * onda(tt, 1.5) + 3 * sen)
        m.brazo(1, adelante=88 * sen, alza=-6 * sen, codo=6 * sen)
        if enc > 0:
            hombros(m, enc)
        m.cabeza(inclina=14 * enc, asiente=-5 * sen)
        if tt > t_bloque - 0.1:
            m.salto(tt, t_bloque + 0.05, dura=0.32, alto=0.006, giro=(172, 352))
        m.parpadea(tt, cada=2.2, fase=0.4)

    a.sonido(t_bloque + 0.3, "carton-2", 0.2)


@animada("08d")
def a08d(s, a):
    """«Te acercas, y lo cambian por el bueno.» La cámara avanza con la figurita; en «cambian» el bloque se
    esfuma y el edificio bueno brota en su lugar."""
    T.ambiente(lampara=(-0.6, -0.1, 0.5), objetivo=(0, 0.3, 0.05), focos=0.9)
    T.carretera_lejana("bloque")
    b = bloque_entero()
    bueno = t.edificio("lejos-bueno", w=0.09, d=0.09, h=0.19, color=P["turquesa"], ventanas=(3, 6), modo="completo",
                       tanque=True)
    bueno.location = (0.0, 0.47, 0)
    a.actor(b, bueno)
    cam = t.camara(s, (0.03, -0.02, 0.045), (0.0, 0.45, 0.09), lente=35, foco=0.49, f=11)
    a.completo = True
    t_te, t_acercas, t_cambian, t_bueno = a.p("Te"), a.p("acercas"), a.p("cambian"), a.p("bueno")
    pts = [(0.012, 0.09), (0.012, 0.135), (0.012, 0.18), (0.012, 0.22), (0.012, 0.25)]
    saltos = [t_te + 0.05 + 0.26 * k for k in range(4)]
    m = muneco(a, *pts[0], 175)
    mira = Vector((0.0, 0.45, 0.09))

    @a.cada
    def _(tt):
        u = suave(tramo(tt, t_te, t_acercas + 0.7))
        pos = Vector((0.03, mezcla(-0.02, 0.15, u), 0.045))
        cam.location = pos
        cam.rotation_euler = (mira - pos).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = (mira - pos).length
        sale_ = tramo(tt, t_cambian - 0.05, t_cambian + 0.08)
        e = (1 + 0.15 * math.sin(math.pi * sale_)) * (1 - sale_) if sale_ < 1 else 0.0
        ver(b, e > 0.02)
        b.scale = (max(e, 0.02),) * 3
        k = resorte(tramo(tt, t_cambian + 0.04, t_cambian + 0.6), 2.0, 5.0)
        ver(bueno, tt >= t_cambian + 0.04)
        bueno.scale = (1 + 0.15 * (1 - k), 1 + 0.15 * (1 - k), max(0.02, k))
        m.reposo()
        brincos(m, tt, pts, saltos, dura=0.24, alto=0.006, giros=[175] * 5)
        ta = suave(tramo(tt, t_bueno - 0.05, t_bueno + 0.2))
        sus = suave(tramo(tt, t_cambian + 0.05, t_cambian + 0.25)) * (1 - ta)
        m.tronco(adelante=1.2 * onda(tt, 1.4) - 6 * sus)
        if ta > 0:
            tada(m, ta)
        elif sus > 0:
            for s_ in (-1, 1):
                m.brazo(s_, alza=60 * sus, codo=40 * sus)
        else:
            for s_ in (-1, 1):
                m.brazo(s_, adelante=25 * onda(tt, 0.5, 0.25 * s_), codo=25)
        m.cabeza(asiente=-10 * sus)
        if tt > t_bueno - 0.2:
            m.salto(tt, t_bueno - 0.05, dura=0.3, alto=0.006, desde=pts[-1], hasta=pts[-1], giro=(175, 355))

    a.sonido(t_cambian, "pop", 0.3)
    a.sonido(t_cambian + 0.1, "carton-1", 0.22)


# ---------------------------------------------------------------- escena 9: cuando falla

def palmera_que_brota(a, t0, x=0.058, y=0.03, final=(1, 1, 1), atora=False):
    """La palmera aparece de golpe: aplastada, estirada y luego tiembla como resorte.
    atora: se queda trabada a medio aparecer, como pop-in que se ve."""
    p = t.palmera("pop", alto=0.11, giro=0.4)
    p.location = (x, y, 0.0045)
    p.rotation_euler = (0, 0, math.pi)
    a.actor(p)

    @a.cada
    def _(tt):
        d = tt - t0
        ver(p, d >= 0)
        if d < 0:
            return
        if atora:
            pasos = [(0.3, 0.3, 0.45), (0.55, 0.55, 0.75), (0.45, 0.45, 0.6), (0.55, 0.55, 0.75)]
            p.scale = pasos[min(len(pasos) - 1, int(d / 0.17))] if d < 0.68 else pasos[-1]
            return
        if d < 0.085:
            p.scale = (1.35, 1.35, 0.5)
        elif d < 0.17:
            p.scale = (0.85, 0.85, 1.18)
        else:
            z = 1 + 0.16 * math.exp(-6 * (d - 0.17)) * math.cos(14 * (d - 0.17))
            p.scale = (1 / math.sqrt(z), 1 / math.sqrt(z), z)
    return p


@animada("09a")
def a09a(s, a):
    """«¿Y si un árbol sale de la nada?» La figurita pasea por la banqueta y en «nada» le brota una palmera al
    lado: brinca del susto."""
    T.ambiente(**T.LAMPARA_CALLE)
    T.ciudad_calle(coches=False)
    t.camara(s, (-0.03, -0.14, 0.05), (0.03, 0.02, 0.045), lente=35, foco=0.15, f=10)
    t_nada = a.p("nada")
    palmera_que_brota(a, t_nada)
    pts = [(0.006, -0.03), (0.012, -0.012), (0.018, 0.006), (0.018, 0.012)]
    saltos = [0.05, 0.38, 0.71]
    m = muneco(a, *pts[0], 165)

    @a.cada
    def _(tt):
        m.reposo()
        brincos(m, tt, pts, saltos, dura=0.28, alto=0.005, giros=[165, 165, 165, -40])
        sus = suave(tramo(tt, t_nada + 0.05, t_nada + 0.2))
        if tt > t_nada - 0.1:
            m.salto(tt, t_nada + 0.05, dura=0.32, alto=0.012, desde=pts[-1], hasta=pts[-1], giro=(-40, -70))
        m.tronco(adelante=1.2 * onda(tt, 1.4) - 8 * sus)
        for s_ in (-1, 1):
            m.brazo(s_, adelante=(1 - sus) * 25 * onda(tt, 0.66, 0.25 * s_), alza=110 * sus, codo=(20 + 30 * sus))
        m.cabeza(giro=(1 - sus) * 10 * onda(tt, 0.9) + 25 * sus, asiente=-10 * sus)
        m.asombro(sus)
        m.parpadea(tt, cada=2.0)

    a.sonido(t_nada, "pop", 0.5)


@animada("09b")
def a09b(s, a):
    """«El tren alcanzó al que ponía las vías.» El tren se pasa del último tramo y se clava de trompa; la figurita
    llega tarde con el tramo cargando, se espanta y se le cae."""
    T.ambiente(lampara=(-0.55, -0.3, 0.6), objetivo=(0, 0.05, 0.0), focos=0.7)
    T.ciudad_fondo(y=0.42)
    for i, y in enumerate([-0.075, 0.0, 0.075]):
        pz.tramo(f"tramo{i}", loc=(0, y, 0))
    tarde = pz.tramo("tramo-tarde", loc=(0.01, 0.17, 0.06), giro=math.radians(25))
    tr = pz.tren(loc=(0, 0.0, 0.0082), vagones=1)
    a.actor(tr, tarde)
    humo(a, tr, (0, 0.019, 0.05), cada=0.3)
    t.camara(s, (0.2, -0.12, 0.14), (0.0, 0.08, 0.02), lente=36, foco=0.27, f=10)
    t_tren, t_alcanzo, t_ponia, t_vias = a.p("tren"), a.p("alcanzo"), a.p("ponia"), a.p("vias")
    t_choca = t_alcanzo + 0.45
    # llega por la izquierda de donde se acaba la vía
    pts = [(-0.085, 0.225), (-0.06, 0.19), (-0.036, 0.152)]
    saltos = [t_tren - 0.1, t_tren + 0.22]
    m = muneco(a, *pts[0], 33)

    @a.cada
    def _(tt):
        u = tramo(tt, 0.0, t_choca)
        y = mezcla(0.0, 0.112, u ** 1.3)
        c = tramo(tt, t_choca, t_choca + 0.18)
        inc = -12 * sale(c)
        rb = tramo(tt, t_choca + 0.18, t_choca + 0.5)
        if rb > 0:
            inc += 2.5 * math.exp(-5 * rb) * math.sin(3 * math.pi * rb)
        tr.location = (0, y + 0.006 * sale(c), 0.0082 - 0.002 * sale(c) + (0.0005 * abs(onda(tt, 0.22)) if c == 0 else 0))
        tr.rotation_euler = (math.radians(inc), 0, math.radians(3 * sale(c)))
        m.reposo()
        brincos(m, tt, pts, saltos, dura=0.3, alto=0.006, giros=[33, 33, 40])
        sus = suave(tramo(tt, t_choca + 0.1, t_choca + 0.3))
        suelta = suave(tramo(tt, t_vias - 0.05, t_vias + 0.1))
        m.tronco(adelante=1.2 * onda(tt, 1.4) - 8 * sus)
        if suelta <= 0:
            brazos_arriba(m)
        else:
            for s_ in (-1, 1):
                m.brazo(s_, adelante=150 * suelta, alza=20 * suelta, codo=130 * suelta)  # manos a la cabeza
        m.asombro(sus)
        m.cabeza(giro=20 * sus, asiente=-6 * sus)
        # el tramo: cargando hasta «vías», luego cae al tapete y rebota
        bpy.context.view_layer.update()
        if suelta <= 0:
            carga(m, tarde, giro=90)
        else:
            x, yy, z = m.raiz.location
            v = tramo(tt, t_vias - 0.05, t_vias + 0.2)
            tarde.location = (x - 0.012 * v, yy + 0.004 * v, (z + 0.044) * (1 - v * v) + 0.0025 * brinquito(tt, t_vias + 0.2, 0.18))
            tarde.rotation_euler = (math.radians(14 * math.sin(math.pi * v)), 0,
                                    m.raiz.rotation_euler.z + math.radians(90 + 25 * v))
        m.parpadea(tt, cada=2.1)

    a.sonido(t_choca - 0.1, "freno", 0.3)
    a.sonido(t_choca + 0.15, "carton-1", 0.3)
    a.sonido(t_vias + 0.2, "carton-2", 0.24)


@animada("09c")
def a09c(s, a):
    """«Eso es el pop in.» La palmera se traba a medio aparecer; en «pop» termina de brotar y la figurita se
    encoge de hombros con la cámara."""
    T.ambiente(**T.LAMPARA_CALLE)
    T.ciudad_calle(coches=False)
    t.camara(s, (-0.01, -0.13, 0.06), (0.025, 0.01, 0.03), lente=35, foco=0.13, f=11)
    t_pop, t_in = a.p("pop"), a.p("in")
    p = palmera_que_brota(a, 0.0, x=0.045, y=0.0, atora=True)
    m = muneco(a, 0.005, 0.0, -60)

    @a.cada
    def _(tt):
        if tt >= t_pop:
            d = tt - t_pop
            z = 1 + 0.16 * math.exp(-6 * d) * math.cos(14 * d)
            e = mezcla(0.55, 1.0, sale(tramo(tt, t_pop, t_pop + 0.12)))
            p.scale = (e / math.sqrt(z), e / math.sqrt(z), e * z)
        m.reposo()
        m.pon(0.005, 0.0, -60)
        if tt > t_pop - 0.2:
            m.salto(tt, t_pop - 0.05, dura=0.28, alto=0.006, giro=(-60, -15))
        enc = suave(tramo(tt, t_in, t_in + 0.25))
        sor = 1 - suave(tramo(tt, t_pop, t_pop + 0.2))
        m.tronco(adelante=1.2 * onda(tt, 1.4))
        for s_ in (-1, 1):
            m.brazo(s_, alza=55 * sor, codo=40 * sor)
        if enc > 0:
            hombros(m, enc)
        m.cabeza(giro=-20 * sor, inclina=14 * enc)
        m.asombro(sor * 0.8)
        m.parpadea(tt, cada=2.2, fase=0.7)

    a.sonido(t_pop, "pop", 0.3)


# ---------------------------------------------------------------- escena 10: cierre

@animada("10a")
def a10a(s, a):
    """«Así que no recorres una ciudad terminada: te la arman enfrente, pieza por pieza.» La figurita avanza a
    brincos y cada fila de losetas cae del cielo justo antes de que la pise."""
    T.ambiente(lampara=(-0.5, -0.35, 0.7), objetivo=(0, 0.05, 0.0), focos=0.6)
    filas = [-0.124, -0.062, 0.0, 0.062, 0.124, 0.186, 0.248]
    q = 0
    caen = {}
    for r, y in enumerate(filas):
        for i in (-1, 0, 1):
            lo = pz.loseta(f"l10-{q}", lado=0.06, semilla=q * 5 + 2, loc=(i * 0.062, y, 0), contenido=i != 0)
            if r >= 3:
                caen.setdefault(r, []).append((lo, i))
                a.actor(lo)
            q += 1
    t.camara(s, (0.1, -0.33, 0.36), (0.0, 0.04, 0.0), lente=32, foco=0.5, f=11)
    t_rec, t_term, t_arman, t_p1, t_p2 = a.p("recorres"), a.p("terminada"), a.p("arman"), a.p("pieza"), a.p("pieza", 1)
    llega = {3: t_rec - 0.2, 4: t_term - 0.1, 5: t_arman, 6: t_p1}
    saltos = [t_rec + 0.15, t_term + 0.25, t_arman + 0.35, t_p2 + 0.1]
    zf = 0.0046
    pts = [(0.0, filas[2] + 0.062 * k) for k in range(5)]
    m = muneco(a, *pts[0], 180, z=zf)

    @a.cada
    def _(tt):
        for r, lst in caen.items():
            for lo, i in lst:
                t0 = llega[r] + 0.07 * (i + 1)
                y = filas[r]
                ver(lo, tt >= t0 - 0.25)
                v = tramo(tt, t0 - 0.25, t0)
                z = 0.08 * (1 - v * v)
                w = tramo(tt, t0, t0 + 0.25)
                if w > 0:
                    z = 0.004 * abs(math.sin(math.pi * 2 * w)) * (1 - w)
                g = math.radians(((i * 7 + r * 5) % 11 - 5) * (1 - v))
                lo.location = (i * 0.062, y, z)
                lo.rotation_euler = (0, 0, g)
        m.reposo()
        brincos(m, tt, pts, saltos, dura=0.3, alto=0.007, giros=[180] * 5, z=zf)
        m.tronco(adelante=4 + 1.2 * onda(tt, 1.4))
        for s_ in (-1, 1):
            m.brazo(s_, adelante=25 * onda(tt, 0.6, 0.25 * s_), codo=25)
        m.cabeza(giro=18 * onda(tt, 1.6), asiente=-6)
        m.parpadea(tt, cada=2.3)

    for r, t0 in llega.items():
        for i in (-1, 0, 1):
            a.sonido(t0 + 0.07 * (i + 1), "carton-%d" % ((r + i) % 3), 0.14)


@animada("10b")
def a10b(s, a):
    """«Sígueme, y te enseño el siguiente truco.» Se prenden el letrero y sus foquitos en carrera; la figurita
    hace señas, se va a brincos hacia el letrero y voltea a guiñar."""
    T.ambiente(**T.LAMPARA_CALLE)
    T.ciudad_calle(coches=False, palmeras=False)
    h = pz.letrero_hex(ancho=0.17, alto=0.05)
    h.location = (0, 0.31, 0.05)
    t.camara(s, (0.003, -0.2, 0.075), (0.0, 0.05, 0.022), lente=35, foco=0.25, f=11)
    focos = sorted([o for o in bpy.data.objects if o.name.startswith("hex-f")], key=lambda o: int(o.name[5:]))
    letras = bpy.data.objects["hex-letras"]
    prendido = focos[0].data.materials[0]
    apagado = t.plastico("#7A6648", 0.5, 0.2)
    letra_on = letras.data.materials[0]
    letra_off = t.plastico("#3E5A57", 0.5, 0.2)
    for o in focos:
        o.material_slots[0].link = "OBJECT"
    letras.material_slots[0].link = "OBJECT"
    a.actor(focos, letras)
    t_sig, t_ens, t_truco = a.p("Sigueme"), a.p("enseno"), a.p("truco")
    pts = [(0.0, 0.05), (0.0, 0.05), (-0.004, 0.085), (-0.008, 0.12)]
    saltos = [t_ens - 0.25, t_ens + 0.1, t_ens + 0.42]
    m = muneco(a, 0.0, 0.05, -8)

    @a.cada
    def _(tt):
        paso = math.floor(tt * 8)
        estado = []
        for k, o in enumerate(focos):
            on = tt >= t_sig + 0.035 * k and ((k + paso) % 4 != 0 or tt < t_sig + 0.6)
            o.material_slots[0].material = prendido if on else apagado
            estado.append(on)
        lon = tt >= t_sig + 0.05 and not (t_sig + 0.13 < tt < t_sig + 0.22)
        letras.material_slots[0].material = letra_on if lon else letra_off
        a.estado["focos"] = tuple(estado) + (lon,)
        m.reposo()
        brincos(m, tt, pts, saltos, dura=0.3, alto=0.006, giros=[-8, 180, 180, 180])
        voltea = suave(tramo(tt, t_truco - 0.1, t_truco + 0.15))
        senas = (1 - tramo(tt, t_ens - 0.4, t_ens - 0.3))
        m.tronco(adelante=1.2 * onda(tt, 1.4))
        m.brazo(1, adelante=60 * senas, alza=10 * senas, codo=(30 + 60 * abs(onda(tt, 0.5))) * senas)
        if tt > t_truco - 0.3:
            m.salto(tt, t_truco - 0.1, dura=0.3, alto=0.006, desde=pts[-1], hasta=pts[-1], giro=(180, 15))
        if voltea > 0:
            m.brazo(-1, alza=120 * voltea, codo=40 * voltea + 25 * onda(tt, 0.4) * voltea)
            m.ojos_(1.0)
            m.ojos[0].scale = (1, 1, 0.12 if tt > t_truco + 0.25 else 1)  # guiño
        else:
            m.parpadea(tt, cada=2.0)

    a.sonido(t_sig, "foco", 0.2)


# ---------------------------------------------------------------- correr

# cuánto sube la imagen (fracción del alto) para que lo importante quede arriba de los subtítulos
# y fuera de los botones de abajo; mueve el encuadre sin cambiar la perspectiva
SUBE = {"02c": 0.10, "03a": 0.06, "03b": 0.08, "04b": 0.08, "05a": 0.10, "05d": 0.12, "06a": 0.15, "06c": 0.15, "08a": 0.10, "08c": 0.10, "08d": 0.10, "09a": 0.10}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tomas", required=True)
    ap.add_argument("--calidad", default="anim-mini", choices=["anim-mini", "anim"])
    ap.add_argument("--salida", default=os.path.join(AQUI, "..", "out", "anim"))
    ap.add_argument("--cuadros", default="", help="solo estos cuadros (para revisar)")
    ap.add_argument("--blend", action="store_true")
    a = ap.parse_args(sys.argv[1:])
    plan = A.plan()
    ids = sorted(ANIMADAS) if a.tomas == "todas" else a.tomas.split(",")
    solo = {int(x) for x in a.cuadros.split(",") if x} or None
    for i in ids:
        t0 = time.time()
        t._mats.clear()
        s = t.limpia(a.calidad)
        toma = A.Toma(i, plan[i])
        ANIMADAS[i](s, toma)
        s.camera.data.shift_y -= SUBE.get(i, 0.0)
        carpeta = os.path.abspath(os.path.join(a.salida, a.calidad, i))
        if a.blend:
            os.makedirs(carpeta, exist_ok=True)
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(carpeta, "escena.blend"))
        meta = A.rodar(s, toma, carpeta, solo)
        print(f"ANIM {i} lista: {meta['n']} cuadros ({meta['renderizados']} renderizados) en {time.time() - t0:.0f} s",
              flush=True)


if __name__ == "__main__":
    main()
