"""Arma las 7 tomas de «¿Por qué los millonarios viven en Miami?» y guarda un .blend por toma.
Uso: $MAQUETA_PY maqueta.py <carpeta de salida>
"""
import math, random, sys
import bpy
from mathutils import Vector

OUT = sys.argv[1]
random.seed(7)


def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.render.fps = 30
    return s


def mat(nombre, color, rough=0.5, metal=0.0, emit=None, emit_fuerza=0.0, transm=0.0):
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if transm:
        b.inputs["Transmission Weight"].default_value = transm
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_fuerza
    return m


def poner(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def cubo(loc, esc, m, bisel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.scale = esc
    if bisel:
        bpy.ops.object.transform_apply(scale=True)
        md = o.modifiers.new("b", "BEVEL"); md.width = bisel; md.segments = 2
    return poner(o, m)


def cilindro(loc, r, h, m, v=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    return poner(o, m)


def palmera(x, y, z, h=1.2):
    tronco = mat("tronco", (0.35, 0.22, 0.12), 0.8)
    hoja = mat("hoja", (0.08, 0.38, 0.12), 0.6)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.07, radius2=0.04, depth=h, location=(x, y, z + h / 2))
    poner(bpy.context.object, tronco)
    for i in range(7):
        a = i / 7 * math.tau
        bpy.ops.mesh.primitive_cube_add(location=(x + math.cos(a) * 0.32, y + math.sin(a) * 0.32, z + h - 0.05))
        o = bpy.context.object
        o.scale = (0.36, 0.08, 0.015)
        o.rotation_euler = (0, math.radians(22), a)
        poner(o, hoja)


def torre(x, y, ancho, fondo, alto, base_z=0.0, noche=False, color=(0.85, 0.88, 0.9)):
    cuerpo = mat("torre%.2f" % color[0], color, 0.25)
    vidrio = mat("vidrio_noche" if noche else "vidrio", (0.25, 0.45, 0.6), 0.05, 0.6,
                 emit=(1.0, 0.75, 0.4) if noche else None, emit_fuerza=6.0 if noche else 0.0)
    cubo((x, y, base_z + alto / 2), (ancho / 2, fondo / 2, alto / 2), cuerpo)
    pisos = max(3, int(alto / 0.35))
    for p in range(pisos):
        z = base_z + 0.25 + p * (alto - 0.4) / pisos
        cubo((x, y - fondo / 2 - 0.006, z), (ancho / 2 * 0.86, 0.008, 0.06), vidrio)


def mesa():
    """Mesa grande debajo de todo, para que nunca se vea el fondo negro."""
    bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -0.7))
    poner(bpy.context.object, mat("mesa", (0.42, 0.4, 0.37), 0.7))


def maqueta(noche=False):
    """La maqueta de Miami: base de madera; al frente el mar y la isla de playa, atrás la bahía con las torres."""
    mesa()
    agua = mat("agua", (0.02, 0.32, 0.42), 0.05)
    arena = mat("arena", (0.86, 0.75, 0.55), 0.9)
    pasto = mat("pasto", (0.22, 0.45, 0.2), 0.9)
    calle = mat("calle", (0.18, 0.18, 0.2), 0.8)
    cubo((0, 0, -0.35), (5.2, 5.2, 0.35), MADERA(), bisel=0.06)
    cubo((0, -1.7, 0.02), (5.0, 3.3, 0.04), agua)
    cubo((0, 2.6, 0.06), (5.0, 2.4, 0.06), pasto)
    cubo((0, 0.45, 0.075), (5.0, 0.3, 0.02), arena)
    cubo((0, 2.0, 0.125), (5.0, 0.1, 0.005), calle)
    cubo((0.4, -3.3, 0.07), (3.8, 0.5, 0.05), arena)
    for x in (-3.0, -1.8, -0.6, 0.6, 1.8, 3.0):
        palmera(x, -3.4, 0.12, 0.8)
    for x in (-4.2, 4.3):
        palmera(x, 0.6, 0.12, 1.0)
    random.seed(3)
    for x in [-3.4, -2.5, -1.6, -0.7, 0.3, 1.3, 2.3, 3.2]:
        torre(x, 1.2 + random.uniform(0, .6), 0.62, 0.62, random.uniform(1.6, 3.6), 0.12, noche)


def camara(s, loc, mira, lente=50):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    c.data.lens = lente
    d = Vector(mira) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    s.camera = c
    return c


def texto(cuerpo, loc, tam, m, rot=(math.radians(90), 0, 0), grosor=0.08):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object
    t.data.body = cuerpo
    t.data.size = tam
    t.data.extrude = grosor
    t.data.bevel_depth = 0.01
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.materials.append(m)
    return t


def monedas(x, y, n, z0=0.12, r=0.32, m=None):
    oro = m or mat("oro", (1.0, 0.72, 0.25), 0.25, 1.0)
    for i in range(n):
        cilindro((x + random.uniform(-.015, .015), y + random.uniform(-.015, .015), z0 + 0.05 + i * 0.1), r, 0.09, oro)


def AQUA():
    return mat("aqua", (0.49, 0.91, 0.87), 0.3, emit=(0.49, 0.91, 0.87), emit_fuerza=1.5)


def MADERA():
    return mat("madera", (0.32, 0.2, 0.11), 0.55)


def guarda(n):
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/toma{n}.blend")


def base_chica():
    mesa()
    cubo((0, 0, -0.35), (3.0, 2.4, 0.35), MADERA(), bisel=0.06)


# 1 · Gancho: la maqueta completa al atardecer, desde el mar
s = limpia(); maqueta()
camara(s, (0, -15.5, 8.0), (0, 0.2, 0.9), 40)
guarda(1)

# 2 · Florida: 0 % de impuesto estatal sobre lo que ganas
s = limpia(); maqueta()
texto("0%", (0, 1.4, 4.9), 2.2, AQUA(), grosor=0.25)
camara(s, (0, -13.5, 5.0), (0, 0.5, 3.2), 40)
guarda(2)

# 3 · Comparación: una pila pierde una parte, la otra queda entera
s = limpia(); base_chica()
rojo = mat("rojo", (0.85, 0.12, 0.1), 0.35, emit=(0.85, 0.12, 0.1), emit_fuerza=0.3)
monedas(-0.85, 0, 13, 0.0, 0.34)
for i in range(3):
    cilindro((-0.55, -0.15, 1.75 + i * 0.12), 0.34, 0.09, rojo, rot=(0, math.radians(-20), 0))
monedas(0.85, 0, 16, 0.0, 0.34)
texto("-10%", (-0.85, 0, 2.55), 0.5, rojo, grosor=0.05)
texto("0%", (0.85, 0, 2.15), 0.55, AQUA(), grosor=0.05)
camara(s, (0, -7.6, 2.3), (0, 0, 1.35), 42)
guarda(3)

# 4 · Herencia: una pila de monedas pasa entera de la casa a la siguiente pila
s = limpia(); base_chica()
casa = mat("casa", (0.95, 0.93, 0.88), 0.5)
techo = mat("techo", (0.75, 0.33, 0.22), 0.6)
cubo((0, 1.2, 0.5), (1.1, 0.7, 0.5), casa, bisel=0.02)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.55, depth=0.75, location=(0, 1.2, 1.37), rotation=(0, 0, math.radians(45)))
o = bpy.context.object; o.scale = (1.0, 0.66, 1.0); poner(o, techo)
monedas(-0.95, -0.7, 10, 0.0, 0.3)
monedas(0.95, -0.7, 10, 0.0, 0.3)
flecha = mat("flecha", (0.49, 0.91, 0.87), 0.3, emit=(0.49, 0.91, 0.87), emit_fuerza=1.2)
cubo((-0.08, -0.7, 0.55), (0.32, 0.05, 0.05), flecha)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.16, depth=0.3, location=(0.38, -0.7, 0.55), rotation=(0, math.radians(90), 0))
poner(bpy.context.object, flecha)
palmera(-2.4, 1.4, 0, 1.4); palmera(2.4, 1.5, 0, 1.2)
camara(s, (0, -7.4, 2.6), (0, 0, 1.0), 40)
guarda(4)

# 5 · Citadel se muda: una torre de vidrio nueva en la orilla de la bahía, con el año
s = limpia(); maqueta()
cristal = mat("cristal", (0.55, 0.75, 0.85), 0.04, 0.9)
cubo((0.0, 0.8, 2.55), (0.5, 0.5, 2.45), cristal, bisel=0.03)
texto("2022", (0.0, 0.3, 5.6), 0.8, mat("oro_txt", (1.0, 0.72, 0.25), 0.3, 1.0, emit=(1.0, 0.7, 0.25), emit_fuerza=0.8), grosor=0.08)
camara(s, (0.6, -10.5, 3.2), (0, 0.6, 3.3), 40)
guarda(5)

# 6 · 78 % más millonarios en diez años: dos torres de monedas, antes y después
s = limpia(); base_chica()
monedas(-0.85, 0, 8, 0.0, 0.4)
monedas(0.85, 0, 15, 0.0, 0.4)
texto("+78%", (0.85, 0, 2.05), 0.5, AQUA(), grosor=0.05)
camara(s, (0, -7.6, 2.2), (0, 0, 1.2), 42)
guarda(6)

# 7 · Cierre: la maqueta de noche, con las ventanas prendidas
s = limpia(); maqueta(noche=True)
camara(s, (-2.5, -13.0, 4.5), (0, 0.6, 1.6), 38)
guarda(7)
print("tomas listas")
