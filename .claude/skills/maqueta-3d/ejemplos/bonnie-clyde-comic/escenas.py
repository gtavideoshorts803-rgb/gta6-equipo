"""Escenas 3D del video «Bonnie y Clyde en GTA VI», estilo cómic: colores planos y tinta (Freestyle).
Todo es modelado aquí (nada del juego). Luego comic.py le pone tramas de puntos y contraste.
Uso: $MAQUETA_PY escenas.py <carpeta de salida> [escena ...] [--borrador]
"""
import math, os, random, sys
import bpy
from mathutils import Vector, Matrix

OUT = sys.argv[1]
PEDIDAS = [a for a in sys.argv[2:] if not a.startswith("--")]
BORRADOR = "--borrador" in sys.argv
os.makedirs(OUT, exist_ok=True)


# ---------------- básicos ----------------
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"
    s.cycles.samples = 8 if BORRADOR else 20
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = (540, 960) if BORRADOR else (1188, 2112)
    s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"
    s.render.use_freestyle = True
    s.render.line_thickness_mode = "ABSOLUTE"
    s.render.line_thickness = 1.6 if BORRADOR else 3.4
    vl = s.view_layers[0]; vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("tinta")
    ls.select_by_visibility = True
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.linestyle = ls.linestyle or bpy.data.linestyles.new("tinta")
    ls.linestyle.color = (0.04, 0.01, 0.06); ls.linestyle.thickness = 1.0
    fs.crease_angle = math.radians(128)
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    return s


def mat(nombre, color, emit=0.0, rough=0.8, metal=0.0):
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def oxido(nombre, a, b, escala=6.0):
    """Pintura con manchas de óxido (ruido)."""
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; b0 = nt.nodes["Principled BSDF"]; b0.inputs["Roughness"].default_value = 0.9
    tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = escala
    tx.inputs["Detail"].default_value = 3
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (*a, 1)
    cr.color_ramp.elements[1].position = 0.52; cr.color_ramp.elements[1].color = (*b, 1)
    nt.links.new(tx.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b0.inputs["Base Color"])
    return m


def poner(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    return o


def cubo(loc, tam, m, rot=(0, 0, 0), bisel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (tam[0] / 2, tam[1] / 2, tam[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bisel:
        md = o.modifiers.new("b", "BEVEL"); md.width = bisel; md.segments = 2
    return poner(o, m)


def cil(loc, r, h, m, v=24, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    return poner(bpy.context.object, m)


def esfera(loc, r, m, esc=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=10)
    o = bpy.context.object; o.scale = esc; bpy.ops.object.shade_smooth()
    return poner(o, m)


def grupo(objs, loc=(0, 0, 0), rot=0.0, esc=1.0):
    e = bpy.data.objects.new("g", None); bpy.context.collection.objects.link(e)
    for o in objs:
        o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, rot); e.scale = (esc, esc, esc)
    return e


def camara(s, loc, mira, lente=35):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object; c.data.lens = lente; c.data.clip_end = 3000
    c.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.camera = c
    return c


def sol(rot, energia=3.0, color=(1.0, 0.72, 0.5)):
    bpy.ops.object.light_add(type="SUN", rotation=rot)
    l = bpy.context.object; l.data.energy = energia; l.data.color = color; l.data.angle = math.radians(2)
    return l


def foco(loc, mira, energia, color=(1, .85, .6), tam=0.6, tipo="SPOT", cono=40):
    bpy.ops.object.light_add(type=tipo, location=loc)
    l = bpy.context.object; l.data.energy = energia; l.data.color = color
    l.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if tipo == "SPOT":
        l.data.spot_size = math.radians(cono); l.data.spot_blend = 0.15; l.data.shadow_soft_size = tam
    elif tipo == "AREA":
        l.data.size = tam
    else:
        l.data.shadow_soft_size = tam
    return l


def cielo(s, arriba=(0.16, 0.05, 0.32), medio=(0.85, 0.18, 0.42), abajo=(1.0, 0.62, 0.22), fuerza=1.0):
    """Cielo de atardecer en bandas (como de cómic) y un sol grande de disco."""
    nt = s.world.node_tree; n = nt.nodes; n.clear()
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mp = n.new("ShaderNodeMapRange"); mp.inputs["From Min"].default_value = 0.49; mp.inputs["From Max"].default_value = 0.6
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"
    e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*abajo, 1)
    e[1].position = 0.18; e[1].color = (*[(a + b) / 2 for a, b in zip(abajo, medio)], 1)
    for p, c in ((0.36, medio), (0.6, [(a + b) / 2 for a, b in zip(medio, arriba)]), (0.8, arriba)):
        x = e.new(p); x.color = (*c, 1)
    nt.links.new(mp.outputs["Result"], cr.inputs["Fac"])
    bg = n.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = fuerza
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    o = n.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], o.inputs[0])


def noche(s, color=(0.02, 0.012, 0.035)):
    nt = s.world.node_tree; bg = nt.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1); bg.inputs["Strength"].default_value = 1.0


def disco_sol(loc, r, mira):
    """El sol de atardecer: un disco con rayas (como los pósters de los 80)."""
    m = mat("sol", (1.0, 0.82, 0.25), emit=2.2)
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=r, fill_type="NGON", location=loc)
    o = bpy.context.object; poner(o, m)
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("Z", "Y").to_euler()
    o["sinlinea"] = True
    return o


def suelo(m, tam=600):
    bpy.ops.mesh.primitive_plane_add(size=tam, location=(0, 0, 0))
    return poner(bpy.context.object, m)


def carretera(largo=600, ancho=8, x=0.0):
    asf = mat("asfalto", (0.09, 0.07, 0.12))
    raya = mat("raya", (1.0, 0.82, 0.2), emit=0.4)
    cubo((x, 0, 0.01), (ancho, largo, 0.02), asf)
    for y in range(-int(largo / 2), int(largo / 2), 8):
        cubo((x, y, 0.025), (0.22, 3.4, 0.01), raya)


def palmera(x, y, alto=9.0, semilla=1):
    rnd = random.Random(semilla)
    tronco = mat("tronco", (0.18, 0.08, 0.14)); hoja = mat("hoja", (0.06, 0.03, 0.1))
    ps = []
    for i in range(8):
        z = alto * i / 8
        ps.append(cil((x + math.sin(i * 0.3) * 0.25, y, z + alto / 16), 0.32 - i * 0.02, alto / 8 + 0.05, tronco, v=10))
    for k in range(8):
        a = k / 8 * math.tau + rnd.uniform(-.2, .2)
        cubo((x + math.cos(a) * 1.8, y + math.sin(a) * 1.8, alto - 0.3), (3.8, 0.6, 0.08), hoja,
             rot=(0, -0.45, a))
    return ps


def cactus(x, y, alto=3.0):
    v = mat("cactus", (0.14, 0.3, 0.22))
    cil((x, y, alto / 2), 0.32, alto, v, v=12)
    cil((x + 0.6, y, alto * 0.55), 0.22, 1.1, v, v=10); cil((x + 0.36, y, alto * 0.38), 0.18, 0.6, v, v=8, rot=(0, math.pi / 2, 0))
    cil((x - 0.55, y, alto * 0.7), 0.2, 0.9, v, v=10); cil((x - 0.33, y, alto * 0.55), 0.16, 0.55, v, v=8, rot=(0, math.pi / 2, 0))


def cerros(semilla=4, color=(0.24, 0.07, 0.24), dist=220, n=14):
    m = mat("cerro", color)
    rnd = random.Random(semilla)
    for i in range(n):
        a = -1.0 + 2.0 * i / n
        x, y = math.sin(a) * dist, math.cos(a) * dist
        h = rnd.uniform(12, 34)
        cil((x, y, h / 2 - 2), rnd.uniform(30, 55), h, m, v=7, r2=rnd.uniform(4, 12))


# ---------------- objetos ----------------
def rueda(loc, r=0.42, ancho=0.26, m=None, rin=None):
    m = m or mat("llanta", (0.03, 0.02, 0.04))
    rin = rin or mat("rin", (0.75, 0.72, 0.8), rough=0.3, metal=0.6)
    a = cil(loc, r, ancho, m, v=24, rot=(0, math.pi / 2, 0))
    b = cil((loc[0] + (ancho / 2 + 0.01) * (1 if loc[0] > 0 else -1), loc[1], loc[2]), r * 0.5, 0.03, rin, v=16, rot=(0, math.pi / 2, 0))
    return [a, b]


def carro30(pintura, oxidado=False, cajuela_abierta=False, balazos=False, faros=True):
    """Sedán de los años 30 (diseño propio): cofre largo, cabina alta, salpicaderas redondas."""
    if oxidado:
        base = tuple(pintura.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3])
        pintura = oxido("pintura_oxido", base, (0.55, 0.2, 0.06), 5.0)
    neg = mat("negro_carro", (0.03, 0.02, 0.04)); cromo = mat("cromo", (0.85, 0.82, 0.9), rough=0.25, metal=0.8)
    vid = mat("vidrio30", (0.12, 0.2, 0.32), rough=0.15)
    luz = mat("faro30", (1.0, 0.92, 0.6), emit=6.0 if faros else 0.0)
    ps = []
    ps.append(cubo((0, 0, 0.62), (1.55, 4.3, 0.5), pintura, bisel=0.08))            # carrocería baja
    ps.append(cubo((0, 1.15, 0.98), (1.15, 1.6, 0.48), pintura, bisel=0.1))         # cofre
    ps.append(cubo((0, 2.0, 0.92), (0.95, 0.1, 0.58), cromo))                       # parrilla
    ps.append(cubo((0, -0.55, 1.35), (1.45, 2.2, 0.95), pintura, bisel=0.12))       # cabina
    for sx in (-1, 1):
        ps.append(cubo((sx * 0.735, -0.55, 1.45), (0.02, 1.9, 0.5), vid))            # ventanas
    ps.append(cubo((0, 0.56, 1.45), (1.25, 0.02, 0.48), vid, rot=(0.35, 0, 0)))      # parabrisas
    if cajuela_abierta:
        ps.append(cubo((0, -1.62, 1.78), (1.3, 0.06, 0.95), pintura, rot=(0.18, 0, 0)))  # tapa levantada
        ps.append(cubo((0, -1.95, 0.82), (1.25, 0.65, 0.35), neg))                       # hueco
    else:
        ps.append(cubo((0, -1.95, 0.95), (1.3, 0.75, 0.55), pintura, rot=(-0.35, 0, 0), bisel=0.1))
    for sx in (-1, 1):
        for sy in (1.35, -1.45):
            ps.append(cil((sx * 0.72, sy, 0.62), 0.55, 0.42, pintura, v=24, rot=(0, math.pi / 2, 0)))  # salpicaderas
            ps += rueda((sx * 0.72, sy, 0.44))
        ps.append(cubo((sx * 0.86, -0.05, 0.38), (0.28, 2.0, 0.05), neg))          # estribo
        ps.append(esfera((sx * 0.5, 2.05, 1.08), 0.17, cromo))
        ps.append(cil((sx * 0.5, 2.18, 1.08), 0.12, 0.03, luz, v=20, rot=(math.pi / 2, 0, 0)))
    ps.append(cubo((0, 2.18, 0.45), (1.6, 0.12, 0.12), cromo))                       # defensas
    ps.append(cubo((0, -2.18, 0.45), (1.6, 0.12, 0.12), cromo))
    if not cajuela_abierta:
        ps += rueda((0, -2.32, 0.95), r=0.4, ancho=0.2)                              # llanta de refacción
        ps[-2].rotation_euler = (math.pi / 2, 0, 0); ps[-1].location = (0, -2.44, 0.95); ps[-1].rotation_euler = (math.pi / 2, 0, 0)
    if balazos:
        hoyo = mat("hoyo", (0.01, 0.0, 0.01))
        rnd = random.Random(7)
        for _ in range(110):
            sx = rnd.choice((-1, 1)); y = rnd.uniform(-1.9, 1.9); z = rnd.uniform(0.45, 1.75)
            if z > 1.0 and abs(y) > 1.6:
                continue
            x = sx * (0.79 if z < 0.9 else 0.74)
            if 0.9 < z < 1.0:
                x = sx * 0.6
            o = cil((x, y, z), rnd.uniform(0.025, 0.05), 0.03, hoyo, v=8, rot=(0, math.pi / 2, 0)); o["sinlinea"] = True
            ps.append(o)
    return ps


def muscle(pintura):
    """Coupé deportivo moderno (diseño propio): bajo, ancho, con cofre largo."""
    neg = mat("negro_carro", (0.03, 0.02, 0.04)); vid = mat("vidrio", (0.08, 0.1, 0.2), rough=0.1)
    luz = mat("faro", (1.0, 0.95, 0.85), emit=8.0); roja = mat("calavera", (1.0, 0.08, 0.15), emit=5.0)
    raya = mat("raya_carro", (1.0, 1.0, 1.0))
    ps = []
    ps.append(cubo((0, 0, 0.55), (1.95, 4.7, 0.55), pintura, bisel=0.14))
    ps.append(cubo((0, 1.1, 0.86), (1.85, 2.0, 0.12), pintura, bisel=0.05))
    ps.append(cubo((0, -0.5, 1.05), (1.55, 1.9, 0.5), pintura, bisel=0.18))
    ps.append(cubo((0, 0.42, 1.05), (1.45, 0.05, 0.42), vid, rot=(-0.95, 0, 0)))
    for sx in (-1, 1):
        ps.append(cubo((sx * 0.78, -0.5, 1.07), (0.02, 1.5, 0.32), vid))
        ps.append(cubo((sx * 0.22, 0.3, 0.84), (0.16, 4.2, 0.02), raya))
        for sy in (1.45, -1.5):
            ps += rueda((sx * 0.92, sy, 0.38), r=0.38, ancho=0.32)
        ps.append(cubo((sx * 0.68, 2.36, 0.66), (0.42, 0.04, 0.12), luz))
        ps.append(cubo((sx * 0.62, -2.36, 0.72), (0.5, 0.04, 0.1), roja))
    ps.append(cubo((0, 2.37, 0.48), (1.1, 0.04, 0.16), neg))
    return ps


def revolver(m=None, brillo=False):
    m = m or mat("acero", (0.55, 0.56, 0.62), rough=0.3, metal=0.9)
    cach = mat("cacha", (0.4, 0.18, 0.07))
    ps = [cil((0, 0.32, 0), 0.035, 0.55, m, v=12, rot=(math.pi / 2, 0, 0)),
          cil((0, 0.0, 0), 0.085, 0.16, m, v=12, rot=(math.pi / 2, 0, 0)),
          cubo((0, -0.1, 0.0), (0.06, 0.12, 0.13), m),
          cubo((0, -0.2, -0.12), (0.07, 0.12, 0.26), cach, rot=(0.35, 0, 0)),
          cil((0, -0.04, -0.09), 0.04, 0.01, m, v=12, rot=(0, math.pi / 2, 0))]
    return ps


def pistola(m=None):
    m = m or mat("acero_osc", (0.4, 0.4, 0.46), rough=0.35, metal=0.9)
    cach = mat("cacha", (0.4, 0.18, 0.07))
    ps = [cubo((0, 0.05, 0.0), (0.07, 0.46, 0.1), m, bisel=0.012),
          cil((0, 0.3, -0.01), 0.022, 0.06, m, v=10, rot=(math.pi / 2, 0, 0)),
          cubo((0, -0.12, -0.16), (0.07, 0.12, 0.27), cach, rot=(-0.3, 0, 0)),
          cubo((0, 0.0, -0.1), (0.025, 0.012, 0.09), m)]
    bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.01, location=(0, 0.0, -0.1), rotation=(0, math.pi / 2, 0))
    ps.append(poner(bpy.context.object, m))
    return ps


def garaje(con_puerta_luz=True):
    mad = oxido("madera", (0.36, 0.2, 0.12), (0.22, 0.12, 0.08), 3.0)
    techo = mat("lamina", (0.3, 0.22, 0.28), rough=0.6, metal=0.3)
    osc = mat("oscuro", (0.02, 0.01, 0.02))
    luz = mat("rendija", (1.0, 0.75, 0.35), emit=4.0)
    ps = [cubo((-3.2, 0, 2.0), (0.25, 7.5, 4.0), mad), cubo((3.2, 0, 2.0), (0.25, 7.5, 4.0), mad),
          cubo((0, -3.7, 2.0), (6.6, 0.25, 4.0), mad), cubo((0, 3.7, 3.3), (6.6, 0.25, 1.4), mad)]
    for sx in (-1, 1):   # portones cerrados con tablas cruzadas
        ps.append(cubo((sx * 1.55, 3.75, 1.3), (3.0, 0.15, 2.6), mad))
        ps.append(cubo((sx * 1.55, 3.86, 1.3), (3.2, 0.08, 0.22), mad, rot=(0, sx * 0.7, 0)))
    ps.append(techo2aguas(7.2, 8.0, 1.5, 4.0, techo))
    ps.append(cubo((3.33, 1.6, 1.15), (0.06, 1.0, 2.1), luz if con_puerta_luz else osc))   # puerta del lado
    ps.append(cubo((3.36, 2.18, 1.15), (0.08, 0.1, 2.3), mad))
    return ps


def casa_abandonada():
    mad = oxido("madera_casa", (0.34, 0.28, 0.32), (0.2, 0.16, 0.2), 2.5)
    techo = mat("techo_casa", (0.16, 0.08, 0.14))
    tabla = mat("tabla", (0.5, 0.32, 0.18)); osc = mat("oscuro", (0.02, 0.01, 0.02))
    ladr = mat("ladrillo", (0.45, 0.16, 0.1))
    ps = [cubo((0, 0, 2.2), (7.0, 6.0, 4.4), mad)]
    t = techo2aguas(6.8, 7.6, 2.2, 4.4, techo); t.rotation_euler = (0, 0, math.pi / 2); ps.append(t)
    ps.append(cubo((2.4, 1.2, 5.4), (0.9, 0.9, 3.0), ladr))                         # chimenea
    for x in (-2.2, 2.2):   # ventanas tapadas con tablas
        ps.append(cubo((x, -3.02, 2.6), (1.3, 0.05, 1.3), osc))
        ps.append(cubo((x, -3.08, 2.6), (1.7, 0.06, 0.2), tabla, rot=(0, 0.75, 0)))
        ps.append(cubo((x, -3.09, 2.6), (1.7, 0.06, 0.2), tabla, rot=(0, -0.75, 0)))
    ps.append(cubo((0, -3.02, 1.2), (1.1, 0.05, 2.3), osc))                         # puerta
    ps.append(cubo((0, -3.08, 1.2), (1.4, 0.06, 0.2), tabla, rot=(0, 0.9, 0)))
    ps.append(cubo((0, -3.09, 1.2), (1.4, 0.06, 0.2), tabla, rot=(0, -0.9, 0)))
    ps.append(cubo((-2.0, -3.6, 0.25), (1.8, 1.4, 0.1), tabla, rot=(-0.5, 0, 0)))  # puerta del sótano
    ps.append(cubo((-2.0, -3.6, 0.36), (0.1, 1.3, 0.06), osc, rot=(-0.5, 0, 0)))
    return ps


def fachada_oeste(x, y, ancho, alto, color, rot=0.0, semilla=1):
    rnd = random.Random(semilla)
    m = oxido(f"fach{semilla}", color, [c * 0.6 for c in color], 2.2)
    osc = mat("oscuro", (0.02, 0.01, 0.02)); tabla = mat("tabla", (0.5, 0.32, 0.18))
    ps = [cubo((0, 0, alto / 2), (ancho, 3.0, alto), m),
          cubo((0, -1.55, alto + 0.6), (ancho, 0.2, 1.4), m),                          # frente falso
          cubo((0, -2.4, 2.6), (ancho, 1.8, 0.1), tabla, rot=(0.12, 0, 0))]            # alero
    for k in range(int(ancho // 2.2)):
        xx = -ancho / 2 + 1.2 + k * 2.2
        ps.append(cubo((xx, -1.52, alto * 0.62), (0.9, 0.05, 1.1), osc))
    ps.append(cubo((0, -1.52, 1.1), (1.0, 0.05, 2.1), osc))
    for sx in (-1, 1):
        ps.append(cil((sx * (ancho / 2 - 0.2), -3.1, 1.3), 0.08, 2.6, tabla, v=6))
    return grupo(ps, (x, y, 0), rot)


def taller_pintura():
    pared = mat("pared_taller", (0.75, 0.72, 0.8)); neon = mat("neon_rosa", (1.0, 0.15, 0.6), emit=8.0)
    neon2 = mat("neon_aqua", (0.25, 0.95, 0.9), emit=6.0); osc = mat("interior", (0.35, 0.06, 0.3), emit=0.6)
    ps = [cubo((-4.4, 0, 2.6), (1.4, 8, 5.2), pared), cubo((4.4, 0, 2.6), (1.4, 8, 5.2), pared),
          cubo((0, 0, 5.8), (10.2, 8.2, 1.2), pared), cubo((0, 4.0, 2.6), (7.4, 0.2, 5.2), osc)]
    ps.append(cubo((0, -4.12, 5.5), (8.6, 0.08, 0.16), neon)); ps.append(cubo((0, -4.12, 5.15), (8.6, 0.08, 0.1), neon2))
    ps.append(cubo((0, -4.15, 6.05), (5.0, 0.08, 0.6), mat("letrero", (1.0, 0.85, 0.95), emit=2.5)))
    return ps


def techo2aguas(ancho, largo, alto, z, m):
    """Techo de dos aguas: un prisma triangular (cumbrera a lo largo de Y)."""
    a, l = ancho / 2, largo / 2
    vs = [(-a, -l, 0), (a, -l, 0), (0, -l, alto), (-a, l, 0), (a, l, 0), (0, l, alto)]
    fs = [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]
    me = bpy.data.meshes.new("techo"); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new("techo", me); bpy.context.collection.objects.link(o)
    o.location = (0, 0, z)
    return poner(o, m)


def billete_suelto(loc, rot):
    m = mat("billete", (0.55, 0.85, 0.5))
    return cubo(loc, (0.5, 0.22, 0.004), m, rot=rot)


# ---------------- escenas ----------------
def desierto(s, sol_dir=(0, 1, 0.12), con_palmas=True, cer=True):
    cielo(s)
    suelo(mat("arena", (0.62, 0.3, 0.28)))
    if cer:
        cerros()
    disco_sol((sol_dir[0] * 400, sol_dir[1] * 400, 40), 55, (0, 0, 20))
    sol((math.radians(80), 0, math.radians(180)), 2.4, (1.0, 0.6, 0.45))
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(30)))
    l = bpy.context.object; l.data.energy = 1.2; l.data.color = (0.5, 0.45, 1.0)
    if con_palmas:
        for i, (x, y) in enumerate([(-9, 18), (11, 26), (-14, 40), (16, 55), (-20, 70), (8, 90)]):
            palmera(x, y, 9 + i % 3 * 2, i)
        for x, y in [(-6, 8), (7, 12), (-11, 30), (13, 38)]:
            cactus(x, y, 2.6)


def duelo():
    s = limpia(); desierto(s)
    carretera(600)
    grupo(carro30(mat("azul30", (0.12, 0.16, 0.38))), (-1.0, 3.6, 0), math.radians(-8))
    grupo(muscle(mat("rojo", (0.85, 0.06, 0.12), rough=0.35)), (1.4, 11.0, 0), math.radians(172))
    foco((-1.3, 4.5, 1.0), (1.4, 11, 0.6), 400, (1, .9, .6), cono=30)
    foco((1.4, 8.4, 0.8), (-1.3, 2, 0.6), 400, (0.9, 0.95, 1.0), cono=30)
    camara(s, (3.6, -6.4, 2.6), (-0.6, 7.0, 1.0), 30)


def duelo_cerca():
    s = limpia(); desierto(s)
    carretera(600)
    grupo(carro30(mat("azul30", (0.12, 0.16, 0.38))), (-1.4, 6.0, 0), math.radians(-160))
    grupo(muscle(mat("rojo", (0.85, 0.06, 0.12), rough=0.35)), (1.6, 13.0, 0), math.radians(10))
    camara(s, (-3.6, -1.0, 0.6), (0.4, 10.0, 1.4), 24)


def pueblo():
    s = limpia(); desierto(s, con_palmas=False)
    tierra = mat("tierra", (0.55, 0.3, 0.24))
    cubo((0, 30, 0.01), (10, 140, 0.02), tierra)
    cols = [(0.5, 0.3, 0.2), (0.42, 0.28, 0.34), (0.55, 0.38, 0.22), (0.38, 0.24, 0.2)]
    for i in range(5):
        fachada_oeste(-9.5, 6 + i * 7.5, 6.5, 4.5 + (i % 2) * 1.5, cols[i % 4], math.radians(90), i)
        fachada_oeste(9.5, 9 + i * 7.5, 6.0, 4.0 + ((i + 1) % 2) * 2, cols[(i + 2) % 4], math.radians(-90), i + 10)
    for x, y in [(-2, 10), (3, 18), (-1, 30)]:
        esfera((x, y, 0.45), 0.45, mat("rastrojo", (0.45, 0.25, 0.12)), (1, 1, 0.8))
    camara(s, (0, -6, 2.0), (0, 30, 3.0), 30)


def garaje_ext():
    s = limpia(); desierto(s, con_palmas=False)
    grupo(garaje(), (0, 0, 0), math.radians(-25))
    cactus(-7, -1, 2.8); cactus(8, 6, 3.4)
    camara(s, (11.0, -9.0, 2.0), (0.8, 0.2, 2.2), 30)


def garaje_int():
    s = limpia(); noche(s)
    suelo(mat("piso_tierra", (0.3, 0.18, 0.14)))
    mad = oxido("madera", (0.36, 0.2, 0.12), (0.22, 0.12, 0.08), 3.0)
    cubo((0, 4.5, 2.5), (12, 0.3, 5), mad); cubo((-4.5, 0, 2.5), (0.3, 12, 5), mad)
    grupo(carro30(mat("azul_viejo", (0.15, 0.18, 0.34)), oxidado=True, faros=False), (0, 0.8, 0), math.radians(-25))
    foco((5.5, -3.5, 3.2), (0, 0.8, 0.6), 2600, (1.0, 0.72, 0.4), cono=34, tam=0.2)   # el rayo de la puerta
    bpy.ops.object.light_add(type="POINT", location=(-2, -4, 4)); bpy.context.object.data.energy = 60
    bpy.context.object.data.color = (0.5, 0.4, 1.0)
    camara(s, (3.2, -3.6, 1.7), (0, 0.9, 0.9), 30)


def cajuela():
    s = limpia(); noche(s)
    suelo(mat("piso_tierra", (0.3, 0.18, 0.14)))
    grupo(carro30(mat("azul_viejo", (0.15, 0.18, 0.34)), oxidado=True, cajuela_abierta=True, faros=False), (0, 0, 0), 0)
    rv = grupo(revolver(), (0, -1.95, 1.06), math.radians(70)); rv.rotation_euler = (0, math.pi / 2, math.radians(70))
    rv.scale = (1.4, 1.4, 1.4)
    foco((0, -2.0, 2.6), (0, -1.95, 1.0), 220, (1.0, 0.85, 0.45), cono=40, tam=0.1)
    bpy.ops.object.light_add(type="POINT", location=(0, -1.9, 1.2)); bpy.context.object.data.energy = 12
    bpy.context.object.data.color = (1, .8, .4)
    bpy.ops.object.light_add(type="POINT", location=(-3, -5, 3)); bpy.context.object.data.energy = 80
    bpy.context.object.data.color = (0.55, 0.45, 1.0)
    camara(s, (0.6, -4.2, 3.0), (0, -1.9, 0.95), 36)


def casa():
    s = limpia(); desierto(s, con_palmas=False)
    grupo(casa_abandonada(), (0, 0, 0), math.radians(18))
    cactus(-8, 2, 3.0)
    for x, y in [(6, -6), (-5, -7)]:
        esfera((x, y, 0.4), 0.4, mat("rastrojo", (0.45, 0.25, 0.12)), (1, 1, 0.8))
    foco((-4.5, -7.5, 1.6), (-2.6, -3.6, 0.2), 160, (1, .7, .4), cono=40)
    camara(s, (5.5, -15.0, 2.2), (-0.4, 0, 2.4), 30)


def chimenea():
    s = limpia(); noche(s, (0.03, 0.015, 0.03))
    suelo(mat("piso_madera", (0.3, 0.18, 0.12)))
    ladr = oxido("ladrillo_int", (0.5, 0.2, 0.12), (0.32, 0.12, 0.08), 9.0)
    pared = oxido("pared_int", (0.3, 0.22, 0.3), (0.2, 0.14, 0.2), 2.0)
    cubo((0, 1.2, 2.5), (8, 0.2, 5), pared)
    cubo((0, 0.8, 2.5), (2.6, 0.7, 5), ladr)
    cubo((0, 0.42, 0.75), (1.5, 0.1, 1.3), mat("hogar", (0.01, 0.0, 0.0)))
    cubo((0, 0.25, 1.55), (2.9, 0.6, 0.18), mat("repisa", (0.3, 0.16, 0.1)))
    for i in range(3):   # brasas
        esfera((-0.3 + i * 0.3, 0.55, 0.12), 0.12, mat("brasa", (1.0, 0.35, 0.05), emit=8.0))
    p = grupo(pistola(), (0.05, 0.05, 1.0), 0); p.rotation_euler = (Matrix.Rotation(-0.45, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z")).to_euler(); p.scale = (2.6, 2.6, 2.6)
    foco((0.8, -1.5, 1.6), (0.05, 0.05, 1.0), 120, (1.0, 0.85, 0.6), cono=25, tam=0.1)
    for k in range(10):   # ceniza que cae con la pistola
        esfera((random.uniform(-.5, .5), random.uniform(0, .3), random.uniform(.6, 1.3)), 0.015, mat("ceniza", (0.6, 0.55, 0.6)))
    bpy.ops.object.light_add(type="POINT", location=(0, 0.45, 0.3)); bpy.context.object.data.energy = 90
    bpy.context.object.data.color = (1, 0.45, 0.15)
    foco((-2.5, -3.5, 3.0), (0, 0.4, 0.9), 900, (0.6, 0.5, 1.0), cono=40)
    camara(s, (0.6, -3.6, 1.1), (0, 0.4, 0.95), 32)


def taller():
    s = limpia(); cielo(s, (0.08, 0.03, 0.2), (0.5, 0.1, 0.4), (0.9, 0.35, 0.3), 0.8)
    suelo(mat("asfalto", (0.09, 0.07, 0.12)))
    grupo(taller_pintura(), (0, 0, 0), 0)
    grupo(carro30(mat("azul_nuevo", (0.1, 0.2, 0.55), rough=0.3)), (0, -1.5, 0), math.radians(180))
    bpy.ops.object.light_add(type="AREA", location=(0, 0, 5)); l = bpy.context.object
    l.data.energy = 900; l.data.size = 5; l.data.color = (1.0, 0.4, 0.8)
    foco((0, -12, 4), (0, -2, 1), 900, (0.6, 0.9, 1.0), cono=45)
    for x, y in [(-9, 4), (10, 6)]:
        palmera(x, y, 9, int(abs(x)))
    camara(s, (3.6, -13.0, 1.6), (0, -1.5, 2.2), 30)


def emboscada():
    s = limpia(); cielo(s, (0.3, 0.26, 0.24), (0.6, 0.48, 0.36), (0.9, 0.7, 0.45), 0.9)
    suelo(mat("pasto", (0.32, 0.36, 0.22)))
    cubo((0, 0, 0.01), (6, 300, 0.02), mat("terraceria", (0.55, 0.45, 0.35)))
    tronco = mat("tronco_pino", (0.2, 0.14, 0.12)); copa = mat("copa", (0.12, 0.22, 0.14))
    rnd = random.Random(3)
    for i in range(40):
        x = rnd.choice((-1, 1)) * rnd.uniform(6, 22); y = rnd.uniform(-10, 90)
        h = rnd.uniform(6, 11)
        cil((x, y, h / 2), 0.25, h, tronco, v=8); cil((x, y, h * 0.75), rnd.uniform(1.5, 2.4), h * 0.6, copa, v=8, r2=0.1)
    grupo(carro30(mat("gris30", (0.42, 0.42, 0.46)), balazos=True, faros=False), (0.8, 4, 0), math.radians(-12))
    sol((math.radians(50), 0, math.radians(140)), 2.6, (1.0, 0.95, 0.85))
    camara(s, (5.2, -2.6, 1.6), (0.6, 4.2, 0.95), 30)


ESCENAS = {"duelo": duelo, "duelo_cerca": duelo_cerca, "pueblo": pueblo, "garaje_ext": garaje_ext,
           "garaje_int": garaje_int, "cajuela": cajuela, "casa": casa, "chimenea": chimenea,
           "taller": taller, "emboscada": emboscada}


def sin_linea():
    """Lo que brilla (sol, hoyos) no lleva tinta."""
    pass   # (la tinta de los objetos chicos se limpia en comic.py)


if __name__ == "__main__":
    import time
    for n in PEDIDAS or ESCENAS:
        t = time.time()
        random.seed(5)
        ESCENAS[n]()
        sin_linea()
        s = bpy.context.scene
        s.render.filepath = os.path.join(OUT, n + ".png")
        bpy.ops.render.render(write_still=True)
        print(f"{n}: {time.time() - t:.0f}s", flush=True)
