"""Maqueta 3D de «El videojuego más caro que un rascacielos»: un .blend por imagen.

Escala real en metros: la torre mide 828 m, la Torre Eiffel 330 m y cada pila de billetes mide
lo que da la cuenta (0.10922 mm por billete). La pila va ensanchada para que se vea.
Uso: $MAQUETA_PY maqueta.py <carpeta de salida> <textura del billete> [toma ...]
"""
import math, os, random, sys
import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "../../../blender-time-of-day/scripts"))
import scene_mood  # noqa: E402

OUT, TEX = sys.argv[1], sys.argv[2]
PEDIDAS = sys.argv[3:]
BILLETE_MM = 0.10922
ALTO = {"2000": 20e6 * BILLETE_MM / 1000, "265": 2.65e6 * BILLETE_MM / 1000, "3790": 37.9e6 * BILLETE_MM / 1000}
PILA_X, PILA_Y = 46.0, 20.0          # pila ensanchada (un billete real mide 156 × 66 mm)
BURJ = 828.0


# ---------------- básicos ----------------
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = 1188, 2112
    s.render.fps = 30
    s.unit_settings.system = "METRIC"
    return s


def mat(nombre, color, rough=0.5, metal=0.0, emit=None, fuerza=0.0, transm=0.0, alfa=1.0, coat=0.0):
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if transm:
        b.inputs["Transmission Weight"].default_value = transm
    if alfa < 1:
        b.inputs["Alpha"].default_value = alfa
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = fuerza
    return m


def poner(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    return o


def cubo(loc, tam, m, rot=(0, 0, 0), bisel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (tam[0] / 2, tam[1] / 2, tam[2] / 2)
    if bisel:
        bpy.ops.object.transform_apply(scale=True)
        md = o.modifiers.new("b", "BEVEL"); md.width = bisel; md.segments = 3
    return poner(o, m)


def cil(loc, r, h, m, v=32, rot=(0, 0, 0), r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; bpy.ops.object.shade_smooth()
    return poner(o, m)


def esfera(loc, r, m, esc=(1, 1, 1), sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object; o.scale = esc; bpy.ops.object.shade_smooth()
    return poner(o, m)


def camara(s, loc, mira, lente=35, fstop=None, foco=None):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    c.data.lens = lente; c.data.clip_start = 0.05; c.data.clip_end = 60000
    c.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
        c.data.dof.focus_distance = foco or (Vector(mira) - Vector(loc)).length
    s.camera = c
    despeja(Vector(loc), Vector(mira))
    return c


def despeja(cam, mira):
    """Quita los edificios bajos que taparían la cámara (cerca de ella o en su línea de vista)."""
    a, b = cam.xy, mira.xy
    ab = b - a
    for o in list(bpy.data.objects):
        if not o.get("edif"):
            continue
        p = o.location.xy
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-6)))
        if (p - (a + ab * t)).length < 110 or (p - a).length < 300:
            bpy.data.objects.remove(o)


def luz_relleno(s, frio=(0.45, 0.75, 1.0), fuerza=1.2, contorno=True):
    """Relleno frío y luz de contorno (la principal cálida la pone scene_mood)."""
    c = s.camera
    f = c.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    bpy.ops.object.light_add(type="SUN", rotation=(Vector((-f.x, -f.y, 0.6))).to_track_quat("-Z", "Y").to_euler())
    l = bpy.context.object; l.data.energy = fuerza; l.data.color = frio; l.data.angle = math.radians(20)
    l.name = "Relleno"
    if contorno:
        bpy.ops.object.light_add(type="SUN", rotation=(Vector((f.x, f.y, 0.25))).to_track_quat("Z", "Y").to_euler())
        r = bpy.context.object; r.data.energy = fuerza * 1.6; r.data.color = (0.75, 0.55, 1.0); r.name = "Contorno"


def ambiente(s, hora="sunset", niebla=9000, estrellas=None, rumbo=None, elev=None):
    if hora == "sunset" and elev is None:      # atardecer con el sol un poco más alto: más luz y sombras largas
        hora, elev = "golden", 5
    kw = dict(time=hora, fog_visibility=niebla * 3 if niebla else None, fog_height=250 if niebla else None,
              heading=rumbo, elevation=elev)
    if estrellas is not None:
        kw["stars"] = estrellas
    r = scene_mood.run(**{k: v for k, v in kw.items() if v is not None})
    s.view_settings.look = "AgX - Medium High Contrast"
    if hora in ("golden", "sunrise"):
        cielo_tropical(s, 1.0 if hora != "sunrise" else 0.8)
    return r


def cielo_alto(s, fuerza=0.7):
    """Cielo de gran altura: violeta oscuro en el horizonte, azul noche arriba y estrellas."""
    w = bpy.data.worlds.new("Alto"); w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.1; mr.inputs["From Max"].default_value = 0.6
    cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].color = (1.0, 0.42, 0.38, 1); el[1].color = (0.01, 0.015, 0.06, 1)
    for pos, c in ((0.12, (0.62, 0.3, 0.6, 1)), (0.35, (0.12, 0.1, 0.32, 1))):
        e = el.new(pos); e.color = c
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "LESS_THAN"; gt.inputs[1].default_value = 0.035
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"]); nt.links.new(vo.outputs["Distance"], gt.inputs[0])
    nt.links.new(gt.outputs[0], mul.inputs[0]); nt.links.new(mr.outputs["Result"], mul.inputs[1])
    ad = nt.nodes.new("ShaderNodeMix"); ad.data_type = "RGBA"; ad.blend_type = "ADD"
    ad.inputs["B"].default_value = (3, 3, 3.4, 1)
    nt.links.new(mul.outputs[0], ad.inputs["Factor"]); nt.links.new(cr.outputs["Color"], ad.inputs["A"])
    nt.links.new(ad.outputs["Result"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = fuerza
    s.world = w


def cielo_tropical(s, fuerza=1.0):
    """Cielo propio de atardecer tropical: coral en el horizonte, durazno, violeta y azul arriba.
    Se queda el sol de scene_mood; solo cambia el color del cielo."""
    nt = s.world.node_tree
    bg = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.02; mr.inputs["From Max"].default_value = 0.75
    cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position, el[0].color = 0.0, (1.0, 0.36, 0.28, 1)
    el[1].position, el[1].color = 1.0, (0.06, 0.1, 0.32, 1)
    for pos, c in ((0.07, (1.0, 0.62, 0.42, 1)), (0.2, (0.95, 0.48, 0.55, 1)), (0.45, (0.42, 0.28, 0.66, 1))):
        e = el.new(pos); e.color = c
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = fuerza


def oscuro(s, color=(0.006, 0.004, 0.012)):
    w = bpy.data.worlds.new("Oscuro"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*color, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    s.world = w
    s.view_settings.look = "AgX - Medium High Contrast"


def foco(loc, mira, energia, color=(1, .8, .6), tam=2.0, tipo="AREA"):
    bpy.ops.object.light_add(type=tipo, location=loc)
    l = bpy.context.object; l.data.energy = energia; l.data.color = color
    if tipo == "AREA":
        l.data.size = tam
    l.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return l


# ---------------- materiales ----------------
def VIDRIO(lit=False):
    nombre = "vidrio_lit" if lit else "vidrio"
    m = bpy.data.materials.get(nombre)
    if m:
        return m
    m = mat(nombre, (0.32, 0.5, 0.62), 0.07, 0.85)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    # franjas de pisos: ventanas un poco más claras y, de noche, encendidas
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    wave = nt.nodes.new("ShaderNodeMath"); wave.operation = "SINE"
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 1.6
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.35
    nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mul.inputs[0])
    nt.links.new(mul.outputs[0], wave.inputs[0]); nt.links.new(wave.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.32, 0.5, 0.62, 1); mix.inputs["B"].default_value = (0.75, 0.82, 0.88, 1)
    nt.links.new(gt.outputs[0], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    if lit:
        no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 0.08
        g2 = nt.nodes.new("ShaderNodeMath"); g2.operation = "GREATER_THAN"; g2.inputs[1].default_value = 0.52
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
        nt.links.new(tc.outputs["Object"], no.inputs["Vector"]); nt.links.new(no.outputs["Fac"], g2.inputs[0])
        nt.links.new(g2.outputs[0], m2.inputs[0]); nt.links.new(gt.outputs[0], m2.inputs[1])
        b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.4, 1)
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 6.0
        nt.links.new(m2.outputs[0], mm.inputs[0]); nt.links.new(mm.outputs[0], b.inputs["Emission Strength"])
    return m


def DINERO():
    """Canto de la pila: miles de billetes vistos de lado (franjas finas doradas y menta)."""
    m = bpy.data.materials.get("dinero")
    if m:
        return m
    m = mat("dinero", (0.95, 0.74, 0.3), 0.38, 0.35, coat=0.3)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 0.9
    wv.inputs["Distortion"].default_value = 1.5; wv.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.55, 0.38, 0.12, 1); cr.color_ramp.elements[1].color = (1.0, 0.82, 0.38, 1)
    e = cr.color_ramp.elements.new(0.7); e.color = (0.7, 0.85, 0.62, 1)
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1.0, 0.7, 0.25, 1); b.inputs["Emission Strength"].default_value = 0.08
    return m


def BILLETE():
    m = bpy.data.materials.get("billete")
    if m:
        return m
    m = mat("billete", (1, 1, 1), 0.45, coat=0.2)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEX)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


ARENA = lambda: mat("arena", (0.78, 0.55, 0.42), 0.85)
MAR = lambda: mat("mar", (0.03, 0.4, 0.45), 0.04, coat=0.6)
CALLE = lambda: mat("calle", (0.12, 0.11, 0.13), 0.75)
CONCRETO = lambda: mat("concreto", (0.62, 0.6, 0.6), 0.8)
CORAL = lambda: mat("coral", (1.0, 0.42, 0.36), 0.35)
TURQ = lambda: mat("turq", (0.1, 0.78, 0.74), 0.3)
VIOLETA = lambda: mat("violeta", (0.3, 0.16, 0.52), 0.32, coat=0.5)
NEGRO = lambda: mat("negro", (0.025, 0.025, 0.03), 0.4)
NUBE = lambda: mat("nube", (1.0, 0.9, 0.88), 0.9, emit=(1.0, 0.62, 0.55), fuerza=0.06)


# ---------------- piezas ----------------
def burj(x=0.0, y=0.0, z0=0.0, frac=1.0, gruas=False, lit=False, rot=0.0):
    """Torre de 828 m, propia: tres alas que se escalonan en espiral, núcleo y aguja."""
    v, al = VIDRIO(lit), mat("aluminio", (0.82, 0.84, 0.88), 0.25, 1.0)
    tope = frac * BURJ
    seg = 24.0
    for k in range(int(600 / seg)):
        z = k * seg
        if z >= tope:
            break
        for w in range(3):
            paso = (k - w * 3) / 25.0
            largo = max(0.0, 62 * (1 - paso)) if k >= w * 3 else 62
            if largo < 6:
                continue
            a = rot + w * math.tau / 3
            c = Vector((math.cos(a), math.sin(a), 0)) * (largo / 2 + 8)
            cubo((x + c.x, y + c.y, z0 + z + seg / 2), (largo + 16, 30, seg - 1.2), v, rot=(0, 0, a))
            cubo((x + c.x, y + c.y, z0 + z + seg - 0.6), (largo + 16.5, 30.5, 1.2), al, rot=(0, 0, a))
    if tope > 0:
        h = min(tope, 640)
        cil((x, y, z0 + h / 2), 22, h, v, v=24)
    if tope > 640:
        h = min(tope, BURJ) - 640
        cil((x, y, z0 + 640 + h / 2), 14, h, al, v=16, r2=max(0.6, 14 * (1 - h / 188)))
    if gruas and tope < BURJ:
        for i, a in enumerate((0.4, 2.5, 4.6)):
            c = Vector((math.cos(a), math.sin(a), 0)) * 20
            grua(x + c.x, y + c.y, z0 + tope, a + 1.2)
    return tope


def grua(x, y, z, a):
    o = mat("grua", (1.0, 0.45, 0.2), 0.4)
    cubo((x, y, z + 30), (4, 4, 60), o)
    d = Vector((math.cos(a), math.sin(a), 0))
    cubo((x + d.x * 28, y + d.y * 28, z + 60), (80, 3, 3), o, rot=(0, 0, a))
    cubo((x - d.x * 14, y - d.y * 14, z + 56), (10, 5, 5), CONCRETO(), rot=(0, 0, a))
    esfera((x, y, z + 63), 1.6, mat("luz_roja", (1, .1, .1), emit=(1, .1, .05), fuerza=60), sub=2)
    cubo((x + d.x * 50, y + d.y * 50, z + 35), (0.5, 0.5, 50), NEGRO())   # cable
    cubo((x + d.x * 50, y + d.y * 50, z + 9), (8, 8, 4), al_mat())


def al_mat():
    return mat("aluminio", (0.82, 0.84, 0.88), 0.25, 1.0)


def ciudad(semilla=3, radio=1500, n=170, lit=False, sin=((0, 0, 140),)):
    """Barrio bajo alrededor de la torre: bloques, calles, autos y la costa."""
    random.seed(semilla)
    bpy.ops.mesh.primitive_plane_add(size=60000, location=(0, 0, 0)); poner(bpy.context.object, ARENA())
    bpy.ops.mesh.primitive_plane_add(size=30000, location=(17500, 4000, 0.5)); poner(bpy.context.object, MAR())
    for i in range(-6, 7):
        cubo((i * 260, 0, 0.3), (14, 2 * radio + 600, 0.6), CALLE())
        cubo((0, i * 260, 0.3), (2 * radio + 600, 14, 0.6), CALLE())
    edif = [mat("edif%d" % i, c, 0.6) for i, c in enumerate(((0.92, 0.82, 0.74), (0.86, 0.66, 0.6), (0.75, 0.78, 0.8), (0.95, 0.9, 0.85)))]
    for _ in range(n):
        x, y = random.uniform(-radio, radio), random.uniform(-radio, radio)
        if any(math.hypot(x - a, y - b) < r for a, b, r in sin):
            continue
        h = random.choice((18, 25, 35, 50, 70, 110)) * random.uniform(.8, 1.2)
        w = random.uniform(30, 70)
        o = cubo((x, y, h / 2), (w, w * random.uniform(.7, 1.3), h), VIDRIO(lit) if h > 60 else random.choice(edif))
        o["edif"] = 1
    luces = mat("faro", (1, .9, .7), emit=(1, .85, .6), fuerza=25)
    roj = mat("cola", (1, .1, .1), emit=(1, .1, .05), fuerza=20)
    for _ in range(140):   # autos en las calles
        i = random.randint(-5, 5); t = random.uniform(-radio, radio)
        x, y = (i * 260 + random.choice((-3, 3)), t) if random.random() < .5 else (t, i * 260 + random.choice((-3, 3)))
        cubo((x, y, 1.4), (4.5, 4.5, 1.8), random.choice((luces, roj, edif[2], CORAL(), TURQ())))


def nubes(z, n, centro=(0, 0), radio=2500, tam=(60, 160), semilla=5, hueco=0):
    random.seed(semilla)
    m = NUBE()
    for _ in range(n):
        a = random.uniform(0, math.tau); r = random.uniform(hueco, radio)
        cx, cy = centro[0] + math.cos(a) * r, centro[1] + math.sin(a) * r
        base = random.uniform(*tam)
        for j in range(random.randint(4, 8)):
            esfera((cx + random.uniform(-1.2, 1.2) * base, cy + random.uniform(-.6, .6) * base, z + random.uniform(-.2, .35) * base),
                   base * random.uniform(.5, 1.0), m, esc=(1.4, 1, .55), sub=2)


def aves(centro, n=14, radio=60, semilla=9, tam=3.0):
    random.seed(semilla)
    m = NEGRO()
    for _ in range(n):
        p = Vector(centro) + Vector((random.uniform(-radio, radio), random.uniform(-radio, radio), random.uniform(-radio, radio) * .3))
        a = random.uniform(0, math.tau)
        for s in (-1, 1):
            cubo(p + Vector((math.cos(a + s * 1.2), math.sin(a + s * 1.2), .3)) * tam * .5, (tam, tam * .18, tam * .06), m,
                 rot=(0, s * .35, a + s * 1.2))


def pila(x, y, h, z0=0.0):
    o = cubo((x, y, z0 + h / 2), (PILA_X, PILA_Y, h), DINERO())
    cubo((x, y, z0 + h + 0.15), (PILA_X * .98, PILA_Y * .98, 0.3), BILLETE())   # el billete de arriba
    return o


def billete(loc, rot, tam=1.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (tam * 1.0, tam * 0.426, 1)
    md = o.modifiers.new("curva", "SIMPLE_DEFORM"); md.deform_method = "BEND"; md.angle = random.uniform(-.6, .6)
    o.modifiers.new("sub", "SUBSURF").levels = 2
    md2 = o.modifiers.new("g", "SOLIDIFY"); md2.thickness = tam * 0.004
    return poner(o, BILLETE())


def lluvia_billetes(centro, n, radio, tam, semilla=11):
    random.seed(semilla)
    for _ in range(n):
        p = Vector(centro) + Vector([random.uniform(-1, 1) * r for r in radio])
        billete(p, (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)), tam * random.uniform(.8, 1.2))


def control(loc, tam=300.0, rot=(0, 0, 0)):
    """Control de videojuego gigante, diseño propio: cuerpo violeta, botones coral y turquesa."""
    bpy.ops.object.empty_add(location=loc, rotation=rot); raiz = bpy.context.object
    piezas = []
    k = tam / 300.0
    cuerpo = cubo((0, 0, 0), (200 * k, 95 * k, 42 * k), VIOLETA(), bisel=18 * k); piezas.append(cuerpo)
    for s in (-1, 1):
        piezas.append(esfera((s * 88 * k, -38 * k, -4 * k), 52 * k, VIOLETA(), esc=(0.8, 1.25, 0.62)))
        piezas.append(cil((s * 45 * k, -10 * k, 24 * k), 15 * k, 12 * k, NEGRO()))           # palancas
        piezas.append(cil((s * 45 * k, -10 * k, 33 * k), 19 * k, 6 * k, mat("goma", (.08, .08, .1), .9)))
        piezas.append(cubo((s * 80 * k, 44 * k, 14 * k), (55 * k, 14 * k, 14 * k), NEGRO(), bisel=5 * k))  # gatillos
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):                                         # cruceta
        piezas.append(cubo((-75 * k + dx * 10 * k, 18 * k + dy * 10 * k, 21 * k), (11 * k, 11 * k, 6 * k), NEGRO(), bisel=2 * k))
    for (dx, dy), m in zip(((0, 1), (0, -1), (1, 0), (-1, 0)), (CORAL(), TURQ(), mat("blanco", (.95, .95, .95), .3), CORAL())):
        piezas.append(cil((75 * k + dx * 15 * k, 18 * k + dy * 15 * k, 22 * k), 8 * k, 6 * k, m))
    piezas.append(cubo((0, 20 * k, 21.5 * k), (40 * k, 22 * k, 2 * k), mat("panel", (.08, .1, .14), .2,
                       emit=(.1, .8, .75), fuerza=3)))
    for p in piezas:
        p.parent = raiz
    return raiz


def eiffel(x, y):
    """Torre de 330 m de celosía (modelo propio y simplificado)."""
    m = mat("hierro", (0.42, 0.26, 0.17), 0.55, 0.6)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=88, radius2=30, depth=115, location=(x, y, 57.5), rotation=(0, 0, math.radians(45)))
    o = bpy.context.object; bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode="OBJECT")
    o.modifiers.new("w", "WIREFRAME").thickness = 1.8; poner(o, m)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=30, radius2=6, depth=161, location=(x, y, 115 + 80.5), rotation=(0, 0, math.radians(45)))
    o = bpy.context.object; bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=8); bpy.ops.object.mode_set(mode="OBJECT")
    o.modifiers.new("w", "WIREFRAME").thickness = 1.2; poner(o, m)
    for z, r in ((57, 52), (115, 34), (276, 9)):
        cubo((x, y, z), (r * 1.6, r * 1.6, 3), m)
    cil((x, y, 276 + 27), 3, 54, m, v=8, r2=0.6)


def ciudad_neon(cx, cy, cz, esc=1.0, apagada=False, semilla=21):
    """Ciudad costera de neón, propia, a escala de maqueta (encima de la pantalla de un celular)."""
    random.seed(semilla)
    neones = [mat("neon%d" % i, c, 0.3, emit=c, fuerza=0 if apagada else 9) for i, c in
              enumerate(((1.0, 0.35, 0.45), (0.1, 0.95, 0.9), (0.65, 0.3, 1.0), (1.0, 0.6, 0.3)))]
    cuerpo = mat("noche", (0.05, 0.05, 0.08), 0.35, 0.4)
    cubo((cx, cy - 0.022 * esc, cz + 0.0015 * esc), (0.066 * esc, 0.03 * esc, 0.003 * esc),
         mat("agua_neon", (0.02, 0.1, 0.14), 0.05, emit=(0.05, 0.5, 0.6), fuerza=0 if apagada else 1.2))
    for i in range(46):
        x = cx + random.uniform(-0.03, 0.03) * esc
        y = cy + random.uniform(-0.004, 0.065) * esc
        h = random.uniform(0.006, 0.05) * esc * (1.6 if abs(x - cx) < 0.01 * esc else 1)
        w = random.uniform(0.004, 0.009) * esc
        b = cubo((x, y, cz + h / 2), (w, w, h), cuerpo)
        f = cubo((x, y, cz + h / 2), (w * 1.02, w * 1.02, h * 1.0), random.choice(neones))
        md = f.modifiers.new("w", "WIREFRAME"); md.thickness = 0.0006 * esc
    for j in range(7):   # palmeras de neón en la costa
        x = cx + (-0.03 + j * 0.01) * esc
        cil((x, cy - 0.004 * esc, cz + 0.006 * esc), 0.0005 * esc, 0.012 * esc, neones[1], v=6)
        esfera((x, cy - 0.004 * esc, cz + 0.013 * esc), 0.003 * esc, neones[0], esc=(1, 1, .4), sub=1)


def celular(x, y, z, apagado=False):
    cubo((x, y, z + 0.004), (0.075, 0.16, 0.008), mat("cel", (0.03, 0.03, 0.04), 0.15, 0.6, coat=1), bisel=0.006)
    cubo((x, y, z + 0.0082), (0.069, 0.152, 0.0004), mat("pantalla", (0.02, 0.02, 0.05), 0.05,
         emit=(0.25, 0.3, 0.9), fuerza=0 if apagado else 4))


def bloque_roto(x, y, z, lado, m, semilla, viga=False):
    """Un bloque que se desintegra: la mitad entera y los pedazos que salen volando."""
    random.seed(semilla)
    if viga:   # viga de acero en I
        cubo((x, y, z + lado * .9), (lado * 2.2, lado * .9, lado * .14), m)
        cubo((x, y, z + lado * .1), (lado * 2.2, lado * .9, lado * .14), m)
        cubo((x, y, z + lado * .5), (lado * 2.2, lado * .14, lado * .8), m)
    else:
        cubo((x, y, z + lado / 2), (lado * 1.2, lado, lado), m, bisel=lado * .02)
    for i in range(70):
        d = Vector((random.uniform(.6, 2.2), random.uniform(-.8, .8), random.uniform(-.3, 1.4))) * lado
        t = lado * random.uniform(.03, .16) * (1.2 - d.length / (3 * lado))
        cubo((x + lado * .7 + d.x * .8, y + d.y, z + lado * .5 + d.z * .6), (t, t, t), m,
             rot=(random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)))
    brillo = mat("chispa", (1, .6, .4), emit=(1, .55, .4), fuerza=25)
    for i in range(40):
        d = Vector((random.uniform(.9, 2.6), random.uniform(-.9, .9), random.uniform(-.2, 1.6))) * lado
        esfera((x + lado * .7 + d.x, y + d.y, z + lado * .5 + d.z * .7), lado * .006, brillo, sub=1)


def mesa_oscura(z=0.0, color=(0.05, 0.045, 0.06)):
    bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, z)); poner(bpy.context.object, mat("mesa_o", color, 0.25, coat=0.6))


def calendario(x, y, z, tam=1.0, rot=0.0):
    m_hoja = mat("hoja", (0.96, 0.94, 0.9), 0.6)
    cubo((x, y, z + tam * .6), (tam, tam * .12, tam * 1.2), m_hoja, rot=(0, 0, rot), bisel=tam * .03)
    cubo((x, y, z + tam * 1.12), (tam * 1.01, tam * .13, tam * .26), CORAL(), rot=(0, 0, rot), bisel=tam * .02)
    for s in (-1, 1):
        cil((x + s * tam * .28, y, z + tam * 1.27), tam * .03, tam * .18, al_mat(), v=12)
    for txt, zz, t, m in (("19", z + tam * .5, tam * .62, mat("tinta", (0.1, 0.08, 0.1), .5)),
                          ("NOV", z + tam * 1.06, tam * .2, mat("blanco", (.95, .95, .95), .3))):
        bpy.ops.object.text_add(location=(x, y - tam * .07, zz), rotation=(math.radians(90), 0, rot))
        o = bpy.context.object; o.data.body = txt; o.data.size = t; o.data.extrude = tam * .01
        o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
        o.data.font = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-Black.otf")
        o.data.materials.append(m)


def grietas(cx, cy, radio, semilla=31):
    random.seed(semilla)
    for i in range(26):
        a = i / 26 * math.tau + random.uniform(-.1, .1)
        r = radio * random.uniform(.9, 2.6)
        d = Vector((math.cos(a), math.sin(a), 0))
        cubo((cx + d.x * r, cy + d.y * r, random.uniform(2, 12)), (radio * random.uniform(.5, 1.1), radio * .35, 6), ARENA(),
             rot=(random.uniform(-.5, .5), random.uniform(-.5, .5), a))
    for i in range(60):   # escombro en el aire
        a = random.uniform(0, math.tau); r = radio * random.uniform(.3, 1.5)
        t = random.uniform(2, 9)
        cubo((cx + math.cos(a) * r, cy + math.sin(a) * r, random.uniform(10, 260)), (t, t, t), ARENA(),
             rot=(random.uniform(0, 3), random.uniform(0, 3), 0))
    polvo = mat("polvo", (0.85, 0.62, 0.5), 1.0, alfa=0.35)
    for i in range(22):
        a = random.uniform(0, math.tau); r = radio * random.uniform(.6, 1.8)
        esfera((cx + math.cos(a) * r, cy + math.sin(a) * r, random.uniform(5, 40)), random.uniform(25, 60), polvo, esc=(1.3, 1.3, .6), sub=2)


def polvo_impacto(cx, cy, radio, semilla=41):
    random.seed(semilla)
    polvo = mat("polvo", (0.85, 0.62, 0.5), 1.0, alfa=0.35)
    for i in range(34):
        a = i / 34 * math.tau; r = radio * random.uniform(.8, 1.4)
        esfera((cx + math.cos(a) * r, cy + math.sin(a) * r, random.uniform(5, 30)), random.uniform(20, 45), polvo, esc=(1.6, 1.6, .55), sub=2)


def guarda(n):
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/{n}.blend")


# ---------------- tomas ----------------
T = {}


def toma(f):
    T[f.__name__] = f
    return f


@toma
def t01a():   # B1: el control cae del cielo junto a la torre
    s = limpia(); ciudad(); burj(); nubes(560, 22, radio=3000, hueco=500)
    control((-250, -330, 590), 320, rot=(math.radians(55), math.radians(-25), math.radians(18)))
    lluvia_billetes((-250, -330, 420), 18, (140, 140, 160), 9)
    aves((-60, -700, 260), 12, 90, tam=4)
    camara(s, (-110, -1050, 70), (-170, -200, 470), 18)
    ambiente(s, "sunset", 12000); luz_relleno(s)


@toma
def t01b():   # B1: impacto, el suelo se sacude
    s = limpia(); ciudad(); burj(); nubes(560, 18, radio=3000, hueco=500)
    control((-330, -120, 40), 380, rot=(math.radians(8), math.radians(-6), math.radians(14)))
    polvo_impacto(-330, -120, 200); grietas(-330, -120, 70, semilla=33)
    camara(s, (-170, -700, 30), (-230, -100, 160), 24)
    ambiente(s, "sunset", 9000); luz_relleno(s)


@toma
def t01c():   # B1: lluvia de billetes hacia la cámara
    s = limpia(); ciudad(); burj(); nubes(560, 18, radio=3000, hueco=500)
    control((-330, -120, 40), 380, rot=(math.radians(8), math.radians(-6), math.radians(14)))
    random.seed(4)
    for i in range(70):
        d = random.uniform(2.5, 30)
        p = Vector((-170, -700, 30)) + Vector((random.uniform(-.45, .45) * d, d, random.uniform(-.7, .8) * d))
        billete(p, (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)), random.uniform(.8, 1.6) * (1 + d / 20))
    camara(s, (-170, -700, 30), (-230, -100, 170), 24, fstop=2.0, foco=14)
    ambiente(s, "sunset", 9000); luz_relleno(s)


def b2(frac, cam, mira, lente, nombre, gruas=True, lit=False, nub=True):
    s = limpia(); ciudad(lit=lit); burj(frac=frac, gruas=gruas, lit=lit)
    if nub:
        nubes(560, 26, radio=2600, hueco=520, semilla=6)
    aves((cam[0] * .7, cam[1] * .7, cam[2] + 20), 10, 50, tam=3)
    camara(s, cam, mira, lente)
    ambiente(s, "sunset", 14000); luz_relleno(s)


@toma
def t02a():   # B2: la obra empieza, cámara pegada a la fachada
    b2(0.28, (160, -150, 120), (0, 0, 230), 22, "t02a")


@toma
def t02b():
    b2(0.55, (-170, -140, 330), (0, 0, 470), 22, "t02b")


@toma
def t02c():   # atraviesa las nubes
    b2(0.82, (120, 170, 560), (0, 0, 700), 22, "t02c")


@toma
def t02d():   # la aguja sobre las nubes
    b2(1.0, (-150, -220, 760), (0, 0, 800), 24, "t02d", gruas=False)


@toma
def t02e():   # toda la torre con la ciudad y las luces
    b2(1.0, (900, -2600, 140), (0, 0, 380), 32, "t02e", gruas=False, lit=True, nub=False)


def b3_base(apagado=False):
    s = limpia(); oscuro(s); mesa_oscura()
    celular(0, 0, 0, apagado)
    return s


@toma
def t03a():   # B3: oscuridad, se prende el celular
    s = b3_base(); ciudad_neon(0, -0.05, 0.0086, esc=0.55)
    camara(s, (0.05, -0.32, 0.16), (0, 0, 0.02), 45, fstop=2.8)
    foco((0.3, 0.3, 0.4), (0, 0, 0), 2, (0.6, 0.4, 1.0), 0.3)


@toma
def t03b():   # la ciudad brota de la pantalla
    s = b3_base(); ciudad_neon(0, -0.04, 0.0086, esc=1.0)
    camara(s, (0.07, -0.2, 0.06), (0, 0, 0.03), 32, fstop=2.2)
    foco((0.3, 0.3, 0.4), (0, 0, 0), 2, (0.6, 0.4, 1.0), 0.3)


@toma
def t03c():   # no tiene cemento
    s = limpia(); oscuro(s); mesa_oscura()
    bloque_roto(-0.05, 0, 0, 0.1, CONCRETO(), 51)
    camara(s, (0.06, -0.55, 0.12), (0.05, 0, 0.07), 40, fstop=3.5)
    foco((-0.4, -0.3, 0.5), (0, 0, 0.05), 8, (1, .75, .6), .5); foco((0.5, 0.4, 0.2), (0, 0, .05), 6, (.4, .8, 1), .4)


@toma
def t03d():   # no tiene acero
    s = limpia(); oscuro(s); mesa_oscura()
    bloque_roto(-0.06, 0, 0, 0.09, mat("acero", (0.55, 0.57, 0.6), 0.22, 1.0), 52, viga=True)
    camara(s, (0.06, -0.55, 0.12), (0.05, 0, 0.06), 40, fstop=3.5)
    foco((-0.4, -0.3, 0.5), (0, 0, 0.05), 8, (1, .75, .6), .5); foco((0.5, 0.4, 0.2), (0, 0, .05), 6, (.4, .8, 1), .4)


@toma
def t03e():   # no lo puedes tocar: la ciudad es solo luz
    s = b3_base(); ciudad_neon(0, -0.04, 0.0086, esc=1.0)
    holo = mat("holo", (0.2, 0.9, 1.0), 0.1, emit=(0.2, 0.85, 1.0), fuerza=2.5, alfa=0.12)
    o = cubo((0, -0.005, 0.045), (0.075, 0.085, 0.075), holo)
    o.modifiers.new("w", "WIREFRAME").thickness = 0.0004
    camara(s, (-0.09, -0.19, 0.08), (0, 0, 0.035), 32, fstop=2.2)


@toma
def t03f():   # toda la ciudad de neón (para la cifra)
    s = b3_base(); ciudad_neon(0, -0.04, 0.0086, esc=1.0)
    camara(s, (0, -0.24, 0.13), (0, 0, 0.03), 35, fstop=4)
    foco((0.3, 0.3, 0.4), (0, 0, 0), 2, (0.6, 0.4, 1.0), 0.3)


@toma
def t04b():   # B4: el primer billete cae en silencio
    s = limpia(); oscuro(s, (0.01, 0.008, 0.02)); mesa_oscura(color=(0.03, 0.025, 0.035))
    random.seed(2); billete((0, 0, 0.35), (math.radians(20), math.radians(-12), math.radians(30)), 0.156)
    camara(s, (0, -0.42, 0.4), (0, 0, 0.33), 50, fstop=2.0, foco=0.43)
    foco((0, 0, 1.4), (0, 0, 0.3), 30, (1, .85, .65), .4, "SPOT").data.spot_size = math.radians(30)


def b5(h, cam, mira, lente, estrellas=None, hora="sunset", elev=None, nub=True, lit=False, n=26):
    s = limpia(); ciudad(lit=lit, sin=((0, 0, 140), (-260, -120, 80), (-480, -280, 140)))
    burj(); eiffel(-480, -280); pila(-260, -120, h)
    if nub:
        nubes(560, n, radio=3400, hueco=200, semilla=8)
    random.seed(12)
    for i in range(24):   # billetes sueltos que vuelan alrededor de la cima
        billete((-260 + random.uniform(-90, 90), -120 + random.uniform(-90, 90), h + random.uniform(-40, 50)),
                (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3)), random.uniform(5, 9))
    camara(s, cam, mira, lente)
    if hora == "blue_hour":
        ambiente(s, "golden", 0, elev=2); cielo_alto(s)
    else:
        ambiente(s, hora, 16000, elev=elev)
    luz_relleno(s)


@toma
def t05a():   # la pila empieza junto a la torre
    b5(40, (-190, -420, 14), (-260, -120, 45), 24)


@toma
def t05b():   # 330 m: alcanza la Torre Eiffel
    b5(330, (-260, -980, 320), (-370, -200, 300), 26)


@toma
def t05c():   # 828 m: rebasa la torre (cámara lenta)
    b5(836, (-120, -580, 850), (-120, -60, 800), 24)


@toma
def t05d():   # 1 km, arriba de las nubes
    b5(1000, (-60, -560, 1040), (-260, -120, 840), 24)


@toma
def t05e():   # 1.5 km, el cielo se oscurece
    b5(1500, (-80, -620, 1560), (-260, -120, 1380), 24, hora="blue_hour", estrellas=0.6, lit=True)


@toma
def t05f():   # 2,184 m: cielo casi estrellado y la torre allá abajo
    b5(ALTO["2000"], (-40, -480, 2300), (-260, -120, 1950), 22, hora="blue_hour", estrellas=1.0, lit=True, elev=-6)


@toma
def t06a():   # B6: 265 M contra 2,000 M, a escala
    s = limpia(); ciudad(sin=((0, 0, 260),)); pila(-110, 0, ALTO["265"]); pila(110, 0, ALTO["2000"])
    camara(s, (0, -6150, 1092), (0, 0, 505), 45)   # las dos pilas arriba de los subtítulos
    ambiente(s, "sunset", 20000); luz_relleno(s)


@toma
def t06b():   # mirando hacia arriba desde la pila chica
    s = limpia(); ciudad(sin=((0, 0, 200),)); pila(-60, 0, ALTO["265"]); pila(60, 0, ALTO["2000"])
    camara(s, (-150, -360, 30), (20, 0, 520), 20)
    ambiente(s, "sunset", 20000); luz_relleno(s)


@toma
def t07a():   # B7: la ciudad de neón se apaga
    s = b3_base(apagado=True); ciudad_neon(0, -0.04, 0.0086, esc=1.0, apagada=True)
    camara(s, (0, -0.24, 0.13), (0, 0, 0.03), 35, fstop=4)
    foco((0.3, 0.3, 0.4), (0, 0, 0), 5, (0.45, 0.4, 0.9), 0.3); foco((-0.3, 0.3, 0.1), (0, 0, 0.03), 3, (0.3, 0.6, 1), 0.3)


@toma
def t07b():   # el calendario cae: 19 NOV
    s = limpia(); oscuro(s); mesa_oscura()
    ciudad_neon(0.05, 0.05, 0.0, esc=1.6, apagada=True)
    calendario(-0.03, -0.06, 0, 0.09, rot=math.radians(-8))
    polvo = mat("polvo_m", (0.6, 0.55, 0.6), 1.0, alfa=0.25)
    random.seed(3)
    for i in range(14):
        a = i / 14 * math.tau
        esfera((-0.03 + math.cos(a) * .07, -0.06 + math.sin(a) * .03, 0.005), 0.012, polvo, esc=(1.6, 1.6, .5), sub=2)
    camara(s, (0.02, -0.42, 0.09), (-0.03, -0.06, 0.06), 45, fstop=3.0)
    foco((-0.3, -0.4, 0.6), (-0.03, -0.06, 0.05), 14, (1, .8, .65), .4, "SPOT").data.spot_size = math.radians(35)
    foco((0.4, 0.3, 0.2), (0, 0, .05), 3, (.5, .4, 1), .3)


@toma
def t08a():   # B8: el suelo se abre y la pila sale disparada
    s = limpia(); ciudad(sin=((0, 0, 140), (-260, -120, 160)))
    burj(lit=True); pila(-260, -120, 700, z0=-5); grietas(-260, -120, 60)
    camara(s, (-30, -820, 12), (-240, -120, 330), 20)
    ambiente(s, "sunset", 9000); luz_relleno(s)


def b8(cam, mira, lente, hora="sunset", estrellas=None):
    s = limpia(); ciudad(lit=True, sin=((0, 0, 140), (260, 0, 140)))
    pila(0, 0, ALTO["3790"])
    for i in range(5):   # cinco torres, una sobre otra, como bloques
        burj(260, 0, z0=i * BURJ, lit=True, rot=i * .25)
    nubes(560, 22, radio=3800, hueco=600, semilla=10)
    camara(s, cam, mira, lente)
    ambiente(s, "golden", 0, elev=2); cielo_alto(s, 0.8); luz_relleno(s)


@toma
def t08b():   # pila de 4,139 m y cinco torres apiladas
    b8((130, -11500, 2300), (130, 0, 2080), 42, "blue_hour", 0.7)


@toma
def t08c():   # la cima: la quinta torre sobresale apenas
    b8((130, -480, 4160), (130, 0, 4110), 26, "blue_hour", 1.0)


@toma
def t09r():   # B9 derecha: un solo amanecer sobre la ciudad
    s = limpia(); ciudad(lit=True); burj(lit=True); nubes(400, 16, radio=4000, hueco=1200, semilla=12)
    camara(s, (-1800, -2400, 120), (2500, 2600, 300), 30)
    ambiente(s, "sunrise", 15000, rumbo=45); luz_relleno(s, fuerza=.6)


@toma
def t10a():   # B10: torre y control frente a frente, la cámara entre los dos
    s = limpia(); ciudad(sin=((0, 0, 140), (-520, 0, 200))); burj()
    control((-520, -40, 200), 400, rot=(math.radians(75), 0, math.radians(-60)))
    nubes(560, 20, radio=3000, hueco=500)
    camara(s, (-260, -650, 90), (-260, 0, 270), 14)
    ambiente(s, "sunset", 12000); luz_relleno(s)


for nombre, f in T.items():
    if PEDIDAS and nombre not in PEDIDAS:
        continue
    f(); guarda(nombre); print("lista", nombre, flush=True)
