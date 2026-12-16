"""El taller de «La ciudad de cartón» en Blender 5.3: materiales, mesa, luz, fondo y piezas.

Todo está a escala real de maqueta, en metros: un edificio mide de 12 a 30 cm y la figurita 4 cm.
Así el desenfoque de la cámara sale como en una foto macro de verdad.
Lo usa tomas.py; no se corre solo.
"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(AQUI, "texturas")
FUENTE = os.path.join(AQUI, "fuentes", "Baloo2-ExtraBold.ttf")
FUENTE_MARCA = os.path.join(AQUI, "fuentes", "Orbitron-ExtraBold.ttf")

# Paleta del video (sRGB) y su versión lineal para Blender.
PALETA = {
    "carton": "#C49A6C",
    "crema": "#F3E6CF",
    "coral": "#F0785A",
    "turquesa": "#3FA7A0",
    "mostaza": "#E8B04A",
    "sombra": "#2B2420",
}


def lin(hexa):
    """Color sRGB «#rrggbb» a lineal (lo que espera Blender)."""
    h = hexa.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)


# ---------------------------------------------------------------- escena y render

def limpia(calidad="prueba"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    r = s.render
    r.engine = "CYCLES"
    r.fps = 30
    r.resolution_x, r.resolution_y = {"final": (1188, 2112), "prueba": (594, 1056), "mini": (360, 640),
                                      "anim": (900, 1600), "anim-mini": (360, 640)}[calidad]
    r.resolution_percentage = 100
    r.film_transparent = False
    r.image_settings.file_format = "PNG"
    r.image_settings.color_depth = "8"
    c = s.cycles
    c.device = "CPU"
    c.samples = {"final": 40, "anim": 10, "anim-mini": 6}.get(calidad, 12)
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02 if calidad == "final" else 0.06
    if calidad.startswith("anim"):
        # para animar, un cuarto más rápido sin que se note: pocas luces, sin árbol de luces
        c.use_light_tree = False
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 6
    c.diffuse_bounces = 3
    c.glossy_bounces = 3
    c.transmission_bounces = 6
    c.transparent_max_bounces = 8
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 1.0
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = os.environ.get("MAQ_LOOK", "AgX - Punchy")
    s.view_settings.exposure = float(os.environ.get("MAQ_EXPO", "-0.3"))
    mundo = bpy.data.worlds.new("taller")
    mundo.use_nodes = True
    fondo = mundo.node_tree.nodes["Background"]
    fondo.inputs["Color"].default_value = (0.006, 0.0045, 0.0035, 1)
    fondo.inputs["Strength"].default_value = 1.0
    s.world = mundo
    random.seed(7)
    return s


def render(s, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    s.render.filepath = ruta
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- materiales

_mats = {}


def _nodos(nombre):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes, nt.links, nt.nodes["Principled BSDF"]


def _coord(nodes, links, escala=1.0):
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (escala, escala, escala)
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _ruido(nodes, links, vec, escala, detalle=6.0, rugo=0.55):
    n = nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = escala
    n.inputs["Detail"].default_value = detalle
    n.inputs["Roughness"].default_value = rugo
    links.new(vec, n.inputs["Vector"])
    return n


def _mezcla_color(nodes, links, fac, a, b):
    mx = nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    links.new(fac, mx.inputs["Factor"])
    mx.inputs["A"].default_value = a
    mx.inputs["B"].default_value = b
    return mx.outputs["Result"]


def carton(variante="cara", tono=None):
    """Cartón corrugado: color con fibras y manchas, y las ondas del corrugado marcadas por debajo.
    variante: «cara» (por fuera), «crudo» (por dentro, más claro y gris), «oscuro» (pestañas, techo)."""
    k = f"carton-{variante}-{tono}"
    if k in _mats:
        return _mats[k]
    base = {"cara": "#C49A6C", "crudo": "#C9AE88", "oscuro": "#A87E55"}[variante]
    if tono:
        base = tono
    m, nt, nodes, links, b = _nodos(k)
    v = _coord(nodes, links)
    fibras = _ruido(nodes, links, v, 140.0, 8.0, 0.6)
    manchas = _ruido(nodes, links, v, 9.0, 4.0, 0.5)
    rampa = nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].position = 0.35
    rampa.color_ramp.elements[1].position = 0.75
    links.new(manchas.outputs["Fac"], rampa.inputs["Fac"])
    c0 = lin(base)
    c1 = tuple(x * 0.78 for x in c0[:3]) + (1,)
    col = _mezcla_color(nodes, links, rampa.outputs["Color"], c1, c0)
    fino = nodes.new("ShaderNodeMix")
    fino.data_type = "RGBA"
    fino.blend_type = "MULTIPLY"
    fino.inputs["Factor"].default_value = 0.18
    links.new(col, fino.inputs["A"])
    links.new(fibras.outputs["Color"], fino.inputs["B"])
    links.new(fino.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    # las ondas del corrugado se notan por debajo del papel (cada 4.5 mm, en vertical)
    ola = nodes.new("ShaderNodeTexWave")
    ola.wave_type = "BANDS"
    ola.bands_direction = "X"
    ola.inputs["Scale"].default_value = 0.314 / 0.0045
    ola.inputs["Distortion"].default_value = 0.4
    links.new(v, ola.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.0004
    suma = nodes.new("ShaderNodeMath")
    suma.operation = "MULTIPLY_ADD"
    links.new(fibras.outputs["Fac"], suma.inputs[0])
    suma.inputs[1].default_value = 0.35
    links.new(ola.outputs["Fac"], suma.inputs[2])
    links.new(suma.outputs["Value"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _mats[k] = m
    return m


def canto():
    """El corte del cartón: dos caras de papel y en medio la onda del corrugado."""
    k = "canto"
    if k in _mats:
        return _mats[k]
    m, nt, nodes, links, b = _nodos(k)
    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # a lo largo del corte: x + z (sirve igual en los cantos de arriba y de los lados)
    largo = nodes.new("ShaderNodeMath")
    largo.operation = "ADD"
    links.new(sep.outputs["X"], largo.inputs[0])
    links.new(sep.outputs["Z"], largo.inputs[1])
    fase = nodes.new("ShaderNodeMath")
    fase.operation = "MULTIPLY"
    links.new(largo.outputs["Value"], fase.inputs[0])
    fase.inputs[1].default_value = 2 * math.pi / 0.0045
    seno = nodes.new("ShaderNodeMath")
    seno.operation = "SINE"
    links.new(fase.outputs["Value"], seno.inputs[0])
    onda = nodes.new("ShaderNodeMath")
    onda.operation = "MULTIPLY"
    links.new(seno.outputs["Value"], onda.inputs[0])
    onda.inputs[1].default_value = 0.0010
    dist = nodes.new("ShaderNodeMath")
    dist.operation = "SUBTRACT"
    links.new(sep.outputs["Y"], dist.inputs[0])
    links.new(onda.outputs["Value"], dist.inputs[1])
    absd = nodes.new("ShaderNodeMath")
    absd.operation = "ABSOLUTE"
    links.new(dist.outputs["Value"], absd.inputs[0])
    linea = nodes.new("ShaderNodeMath")
    linea.operation = "LESS_THAN"
    links.new(absd.outputs["Value"], linea.inputs[0])
    linea.inputs[1].default_value = 0.00028
    col = _mezcla_color(nodes, links, linea.outputs["Value"], lin("#D7B98F"), lin("#8C6A45"))
    links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    _mats[k] = m
    return m


def cartulina(color):
    """Cartulina pintada pegada sobre el cartón: color mate con fibra fina."""
    k = f"cartulina-{color}"
    if k in _mats:
        return _mats[k]
    m, nt, nodes, links, b = _nodos(k)
    v = _coord(nodes, links)
    fibras = _ruido(nodes, links, v, 220.0, 6.0, 0.6)
    manchas = _ruido(nodes, links, v, 14.0, 3.0, 0.5)
    c0 = lin(color)
    c1 = tuple(x * 0.86 for x in c0[:3]) + (1,)
    col = _mezcla_color(nodes, links, manchas.outputs["Fac"], c1, c0)
    fino = nodes.new("ShaderNodeMix")
    fino.data_type = "RGBA"
    fino.blend_type = "MULTIPLY"
    fino.inputs["Factor"].default_value = 0.1
    links.new(col, fino.inputs["A"])
    links.new(fibras.outputs["Color"], fino.inputs["B"])
    links.new(fino.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.78
    ola = nodes.new("ShaderNodeTexWave")
    ola.wave_type = "BANDS"
    ola.bands_direction = "X"
    ola.inputs["Scale"].default_value = 0.314 / 0.0045
    ola.inputs["Distortion"].default_value = 0.3
    links.new(v, ola.inputs["Vector"])
    suma = nodes.new("ShaderNodeMath")
    suma.operation = "MULTIPLY_ADD"
    links.new(fibras.outputs["Fac"], suma.inputs[0])
    suma.inputs[1].default_value = 0.3
    links.new(ola.outputs["Fac"], suma.inputs[2])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.1
    bump.inputs["Distance"].default_value = 0.0003
    links.new(suma.outputs["Value"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _mats[k] = m
    return m


def plastico(color, rugo=0.42, capa=0.35):
    """Plástico pintado a mano (figuritas, coches de juguete)."""
    k = f"plastico-{color}-{rugo}"
    if k in _mats:
        return _mats[k]
    m, nt, nodes, links, b = _nodos(k)
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rugo
    b.inputs["Coat Weight"].default_value = capa
    b.inputs["Coat Roughness"].default_value = 0.25
    _mats[k] = m
    return m


def metal(color, rugo=0.35):
    k = f"metal-{color}-{rugo}"
    if k in _mats:
        return _mats[k]
    m, nt, nodes, links, b = _nodos(k)
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rugo
    _mats[k] = m
    return m


def madera(tono="#9A6B43", escala=6.0, nombre=None):
    """Madera con veta (mesa, trenecito, palitos)."""
    k = nombre or f"madera-{tono}-{escala}"
    if k in _mats:
        return _mats[k]
    m, nt, nodes, links, b = _nodos(k)
    v = _coord(nodes, links)
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (escala * 0.25, escala * 4, escala * 4)
    links.new(v, mp.inputs["Vector"])
    veta = nodes.new("ShaderNodeTexWave")
    veta.wave_type = "RINGS"
    veta.inputs["Scale"].default_value = 2.0
    veta.inputs["Distortion"].default_value = 6.0
    veta.inputs["Detail"].default_value = 4.0
    links.new(mp.outputs["Vector"], veta.inputs["Vector"])
    c0 = lin(tono)
    c1 = tuple(x * 0.62 for x in c0[:3]) + (1,)
    col = _mezcla_color(nodes, links, veta.outputs["Fac"], c0, c1)
    links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Coat Weight"].default_value = 0.15
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    links.new(veta.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _mats[k] = m
    return m


def imagen(nombre, ruta, rugo=0.8, coat=0.0):
    """Material con una imagen (tapete, mapas de papel, anuncio, etiquetas)."""
    k = f"img-{nombre}"
    if k in _mats:
        return _mats[k]
    m, nt, nodes, links, b = _nodos(k)
    t = nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(ruta, check_existing=True)
    t.interpolation = "Cubic"
    links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rugo
    b.inputs["Coat Weight"].default_value = coat
    _mats[k] = m
    return m


def luz_calida(fuerza=3.0, color="#FFC27A", variar=False):
    """Luz detrás de las ventanas (papel albanene iluminado). variar: unas ventanas más prendidas que otras."""
    k = f"luz-{fuerza}-{color}-{variar}"
    if k in _mats:
        return _mats[k]
    m, nt, nodes, links, b = _nodos(k)
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Emission Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = 1.0
    if variar:
        v = _coord(nodes, links, 34.0)
        vor = nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Randomness"].default_value = 0.0
        links.new(v, vor.inputs["Vector"])
        rampa = nodes.new("ShaderNodeValToRGB")
        rampa.color_ramp.elements[0].position = 0.3
        rampa.color_ramp.elements[0].color = (0.08, 0.08, 0.08, 1)
        rampa.color_ramp.elements[1].position = 0.45
        sep = nodes.new("ShaderNodeSeparateColor")
        links.new(vor.outputs["Color"], sep.inputs["Color"])
        links.new(sep.outputs["Red"], rampa.inputs["Fac"])
        mul = nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        links.new(rampa.outputs["Color"], mul.inputs[0])
        mul.inputs[1].default_value = fuerza
        links.new(mul.outputs["Value"], b.inputs["Emission Strength"])
    else:
        b.inputs["Emission Strength"].default_value = fuerza
    _mats[k] = m
    return m


def pegamento():
    k = "pegamento"
    if k in _mats:
        return _mats[k]
    m, nt, nodes, links, b = _nodos(k)
    b.inputs["Base Color"].default_value = lin("#E6DCC4")
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Transmission Weight"].default_value = 0.6
    b.inputs["Coat Weight"].default_value = 1.0
    _mats[k] = m
    return m


# ---------------------------------------------------------------- utilidades de malla

def _obj(nombre, malla, mats=()):
    o = bpy.data.objects.new(nombre, malla)
    bpy.context.scene.collection.objects.link(o)
    for mt in mats:
        o.data.materials.append(mt)
    return o


def suave(o, angulo=35):
    for p in o.data.polygons:
        p.use_smooth = True
    md = o.modifiers.new("suave", "SMOOTH_BY_ANGLE") if hasattr(bpy.types, "SmoothByAngleModifier") else None
    if md is None:
        try:
            o.data.set_sharp_from_angle(angle=math.radians(angulo))
        except Exception:
            pass
    return o


def caja(nombre, tam, loc=(0, 0, 0), mat=None, bisel=0.0, rot=(0, 0, 0), segmentos=3):
    """Caja de tamaño real (sin escala de objeto) con bisel opcional."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= tam[0]
        v.co.y *= tam[1]
        v.co.z *= tam[2]
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nombre, me, [mat] if mat else [])
    o.location = loc
    o.rotation_euler = rot
    if bisel:
        md = o.modifiers.new("bisel", "BEVEL")
        md.width = bisel
        md.segments = segmentos
        md.limit_method = "ANGLE"
        md.harden_normals = False
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def cilindro(nombre, r, h, loc=(0, 0, 0), mat=None, v=32, rot=(0, 0, 0), bisel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r, depth=h)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nombre, me, [mat] if mat else [])
    o.location = loc
    o.rotation_euler = rot
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    if bisel:
        md = o.modifiers.new("bisel", "BEVEL")
        md.width = bisel
        md.segments = 3
        md.limit_method = "ANGLE"
    return o


def esfera(nombre, r, loc=(0, 0, 0), mat=None, sub=3, escala=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co.x *= escala[0]
        v.co.y *= escala[1]
        v.co.z *= escala[2]
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nombre, me, [mat] if mat else [])
    o.location = loc
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def capsula(nombre, r, largo, a, b_, mat):
    """Cápsula entre los puntos a y b (brazos, piernas de la figurita)."""
    a, b_ = Vector(a), Vector(b_)
    d = b_ - a
    o = cilindro(nombre, r, d.length, loc=(a + b_) / 2, mat=mat, v=20)
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    esfera(nombre + "-a", r, a, mat, 2)
    esfera(nombre + "-b", r, b_, mat, 2)
    return o


def padre(hijos, nombre, loc=(0, 0, 0), rot=(0, 0, 0), escala=1.0):
    """Agrupa objetos bajo un vacío para moverlos juntos."""
    e = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(e)
    for h in hijos:
        h.parent = e
    e.location = loc
    e.rotation_euler = rot
    e.scale = (escala, escala, escala)
    return e


# ---------------------------------------------------------------- texturas pintadas (PIL)

def _pil():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    return Image, ImageDraw, ImageFont, ImageFilter


def tex_tapete():
    """Tapete de corte verde: cuadrícula de 1 cm y 5 cm, números en la orilla y marcas de cúter."""
    ruta = os.path.join(TEX, "tapete.png")
    if os.path.exists(ruta):
        return ruta
    Image, ImageDraw, ImageFont, ImageFilter = _pil()
    os.makedirs(TEX, exist_ok=True)
    W, H = 4096, 3072  # 60 x 45 cm
    px = W / 60.0
    rng = np.random.default_rng(3)
    base = np.zeros((H, W, 3), np.float32)
    base[:] = (36, 88, 68)
    n = rng.normal(0, 1, (H // 16, W // 16)).astype(np.float32)
    img = Image.fromarray(np.uint8(np.clip(128 + n * 30, 0, 255))).resize((W, H), Image.BICUBIC)
    var = (np.asarray(img, np.float32) - 128) / 128
    base *= (1 + var[..., None] * 0.06)
    im = Image.fromarray(np.uint8(np.clip(base, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(61):
        x = i * px
        fuerte = i % 5 == 0
        d.line([(x, 0), (x, H)], fill=(225, 238, 222, 150 if fuerte else 70), width=4 if fuerte else 2)
    for j in range(46):
        y = j * px
        fuerte = j % 5 == 0
        d.line([(0, y), (W, y)], fill=(225, 238, 222, 150 if fuerte else 70), width=4 if fuerte else 2)
    try:
        f = ImageFont.truetype(FUENTE, 44)
        for i in range(0, 61, 5):
            d.text((i * px + 8, 10), str(i), font=f, fill=(225, 238, 222, 170))
    except OSError:
        pass
    for _ in range(140):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        a = rng.uniform(0, math.pi)
        l = rng.uniform(40, 420)
        d.line([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)], fill=(18, 48, 38, 120), width=2)
    im.save(ruta)
    return ruta


def tex_etiqueta(texto, ancho_cm, alto_cm, fondo="#F3E6CF", tinta="#2B2420", nombre=None):
    """Etiqueta de papel con orilla rasgada y letra Baloo 2 (con acentos)."""
    nombre = nombre or "".join(c if c.isalnum() else "_" for c in texto)
    ruta = os.path.join(TEX, f"etiqueta-{nombre}-{fondo[1:]}.png")
    if os.path.exists(ruta):
        return ruta
    Image, ImageDraw, ImageFont, ImageFilter = _pil()
    os.makedirs(TEX, exist_ok=True)
    W = int(ancho_cm * 160)
    H = int(alto_cm * 160)
    rng = np.random.default_rng(len(texto) * 7 + W)
    c = tuple(int(fondo[i:i + 2], 16) for i in (1, 3, 5))
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., :3] = c
    arr[..., 3] = 255
    fib = rng.normal(0, 1, (H, W)) * 5
    arr[..., :3] = np.clip(arr[..., :3] + fib[..., None], 0, 255)
    # orilla rasgada: se recorta un borde irregular
    m = 10
    for x in range(W):
        t = int(m * (0.4 + 0.6 * rng.random()))
        b = int(m * (0.4 + 0.6 * rng.random()))
        arr[:t, x, 3] = 0
        arr[H - b:, x, 3] = 0
    for y in range(H):
        l = int(m * (0.4 + 0.6 * rng.random()))
        r = int(m * (0.4 + 0.6 * rng.random()))
        arr[y, :l, 3] = 0
        arr[y, W - r:, 3] = 0
    im = Image.fromarray(arr, "RGBA")
    d = ImageDraw.Draw(im)
    tam = int(H * 0.62)
    f = ImageFont.truetype(FUENTE, tam)
    while d.textlength(texto, font=f) > W * 0.86 and tam > 10:
        tam -= 4
        f = ImageFont.truetype(FUENTE, tam)
    tw = d.textlength(texto, font=f)
    asc, desc = f.getmetrics()
    tinta_c = tuple(int(tinta[i:i + 2], 16) for i in (1, 3, 5))
    d.text(((W - tw) / 2, (H - asc - desc) / 2 + tam * 0.08), texto, font=f, fill=tinta_c + (255,))
    im.save(ruta)
    return ruta


def tex_calle(largo_cm=50, ancho_cm=9, cruce=(0.30,), nombre="calle"):
    """Calle de papel gris pintada a mano: línea punteada al centro, orillas y pasos de cebra."""
    ruta = os.path.join(TEX, f"{nombre}.png")
    if os.path.exists(ruta):
        return ruta
    Image, ImageDraw, ImageFont, ImageFilter = _pil()
    os.makedirs(TEX, exist_ok=True)
    ppc = 70  # pixeles por cm
    W, H = int(ancho_cm * ppc), int(largo_cm * ppc)
    rng = np.random.default_rng(5)
    base = np.zeros((H, W, 3), np.float32)
    base[:] = (60, 58, 62)
    gr = rng.normal(0, 1, (H, W)) * 6
    n = rng.normal(0, 1, (H // 24 + 1, W // 24 + 1)).astype(np.float32)
    man = np.asarray(Image.fromarray(np.uint8(np.clip(128 + n * 40, 0, 255))).resize((W, H), Image.BICUBIC), np.float32)
    base += gr[..., None] + ((man - 128) / 128 * 7)[..., None]
    im = Image.fromarray(np.uint8(np.clip(base, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    pintura = (236, 226, 204, 225)
    # línea punteada al centro (trazos de 1.6 cm cada 3.2 cm)
    y = 0
    while y < H:
        d.rectangle([W / 2 - 0.12 * ppc, y, W / 2 + 0.12 * ppc, y + 1.6 * ppc], fill=pintura)
        y += 3.2 * ppc
    # orillas
    for x in (0.35 * ppc, W - 0.35 * ppc):
        d.rectangle([x - 0.08 * ppc, 0, x + 0.08 * ppc, H], fill=pintura)
    # pasos de cebra
    for c in cruce:
        y0 = c * H
        for k in range(8):
            x0 = 0.8 * ppc + k * (W - 1.6 * ppc) / 8
            d.rectangle([x0, y0, x0 + (W - 1.6 * ppc) / 16, y0 + 2.2 * ppc], fill=pintura)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(ruta)
    return ruta


def calle(nombre="calle", largo=0.5, ancho=0.09, banqueta=0.026, loc=(0, 0, 0), giro=0.0, cruce=(0.30,)):
    """Tira de calle de papel con sus dos banquetas de cartulina crema. Corre a lo largo de Y."""
    ruta = tex_calle(largo * 100, ancho * 100, cruce, nombre)
    piso = caja(nombre + "-papel", (ancho, largo, 0.0006), (0, 0, 0.0003), imagen(nombre, ruta, rugo=0.85))
    uv = piso.data.uv_layers.new(name="uv")
    for poly in piso.data.polygons:
        for li in poly.loop_indices:
            vv = piso.data.vertices[piso.data.loops[li].vertex_index].co
            uv.data[li].uv = (vv.x / ancho + 0.5, vv.y / largo + 0.5)
    piezas = [piso]
    for s in (-1, 1):
        piezas.append(caja(nombre + f"-banqueta{s}", (banqueta, largo, 0.0045),
                           (s * (ancho / 2 + banqueta / 2), 0, 0.00225), carton("cara", PALETA["crema"]), bisel=0.0006))
    return padre(piezas, nombre, loc=loc, rot=(0, 0, giro))


# ---------------------------------------------------------------- mesa, tapete y taller

def mesa(tapete=True, utiles=True):
    """Mesa de madera, tapete de corte verde y útiles en la orilla."""
    me = bpy.data.meshes.new("mesa")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2.0)
    bm.to_mesh(me)
    bm.free()
    o = _obj("mesa", me, [madera("#7A5234", 3.0, "mesa")])
    o.location = (0, 0, -0.002)
    if tapete:
        t = caja("tapete", (0.60, 0.45, 0.002), (0, 0.02, -0.001), None)
        t.rotation_euler = (0, 0, math.radians(1.5))
        mt = imagen("tapete", tex_tapete(), rugo=0.62, coat=0.05)
        t.data.materials.append(mt)
        # proyección de arriba para la imagen
        uv = t.data.uv_layers.new(name="uv")
        for poly in t.data.polygons:
            for li in poly.loop_indices:
                vv = t.data.vertices[t.data.loops[li].vertex_index].co
                uv.data[li].uv = (vv.x / 0.60 + 0.5, vv.y / 0.45 + 0.5)
    if utiles:
        regla(( 0.02, -0.255, 0.0012), giro=math.radians(-2))
        lapiz((0.33, -0.12, 0.004), giro=math.radians(-35))
        cuter((-0.36, -0.14, 0.0), giro=math.radians(28))
        bote((-0.42, 0.22, 0), PALETA["coral"])
        bote((-0.34, 0.31, 0), PALETA["turquesa"], h=0.07)
        bote((0.43, 0.26, 0), PALETA["mostaza"], h=0.065)
        cinta_rollo((0.38, 0.05, 0))
    return o


def regla(loc, giro=0.0, largo=0.5):
    Image, ImageDraw, ImageFont, ImageFilter = _pil()
    ruta = os.path.join(TEX, "regla.png")
    if not os.path.exists(ruta):
        os.makedirs(TEX, exist_ok=True)
        W, H = 4000, 240
        im = Image.new("RGB", (W, H), (233, 223, 198))
        d = ImageDraw.Draw(im)
        for i in range(0, 501):
            x = 20 + i * (W - 40) / 500
            l = 90 if i % 10 == 0 else 60 if i % 5 == 0 else 34
            d.line([(x, 0), (x, l)], fill=(43, 36, 32), width=4)
        f = ImageFont.truetype(FUENTE, 64)
        for i in range(0, 51, 5):
            d.text((20 + i * (W - 40) / 50 - 14, 100), str(i), font=f, fill=(43, 36, 32))
        im.save(ruta)
    o = caja("regla", (largo, 0.035, 0.0022), loc, None, bisel=0.0006, rot=(0, 0, giro))
    o.data.materials.append(imagen("regla", ruta, rugo=0.35))
    uv = o.data.uv_layers.new(name="uv")
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            vv = o.data.vertices[o.data.loops[li].vertex_index].co
            uv.data[li].uv = (vv.x / largo + 0.5, vv.y / 0.035 + 0.5)
    return o


def lapiz(loc, giro=0.0):
    hex_ = cilindro("lapiz", 0.0042, 0.16, mat=plastico(PALETA["mostaza"], 0.5), v=6, rot=(0, math.radians(90), 0))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0042, radius2=0.0008, depth=0.016)
    me = bpy.data.meshes.new("cono")
    bm.to_mesh(me)
    bm.free()
    cono = _obj("lapiz-cono", me, [madera("#E3C9A0", 30)])
    cono.location = (0.088, 0, 0)
    cono.rotation_euler = (0, math.radians(90), 0)
    goma = cilindro("lapiz-goma", 0.0044, 0.012, (-0.086, 0, 0), plastico(PALETA["coral"], 0.7), rot=(0, math.radians(90), 0))
    return padre([hex_, cono, goma], "lapiz", loc=(loc[0], loc[1], 0.0042), rot=(0, 0, giro))


def cuter(loc, giro=0.0):
    cuerpo = caja("cuter", (0.11, 0.019, 0.011), (0, 0, 0.0055), plastico(PALETA["mostaza"], 0.35), bisel=0.003)
    hoja = caja("cuter-hoja", (0.03, 0.012, 0.0008), (0.068, 0, 0.005), metal("#C9CCD0", 0.18))
    boton = caja("cuter-boton", (0.016, 0.009, 0.004), (0.02, 0, 0.012), plastico("#3B3B3B", 0.6), bisel=0.0015)
    return padre([cuerpo, hoja, boton], "cuter", loc=loc, rot=(0, 0, giro))


def bote(loc, color, h=0.08):
    vidrio = cilindro("bote", 0.026, h, (0, 0, h / 2), None, v=40, bisel=0.002)
    m, nt, nodes, links, b = _nodos(f"bote-vidrio-{color}")
    b.inputs["Base Color"].default_value = lin("#EEE8DC")
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.45
    vidrio.data.materials.append(m)
    pintura = cilindro("bote-pintura", 0.0245, h * 0.62, (0, 0, h * 0.31 + 0.002), plastico(color, 0.3), v=40)
    tapa = cilindro("bote-tapa", 0.027, 0.012, (0, 0, h + 0.006), plastico(color, 0.45), v=40, bisel=0.002)
    return padre([vidrio, pintura, tapa], "bote", loc=loc)


def cinta_rollo(loc):
    """Rollo de cinta masking acostado: anillo de cinta y alma de cartón (con su hueco de verdad)."""
    m, nt, nodes, links, b = _nodos("cinta-rollo-mat")
    b.inputs["Base Color"].default_value = lin("#E8D9B0")
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Transmission Weight"].default_value = 0.3

    def anillo(nombre, r1, r2, h, mat):
        bm = bmesh.new()
        n = 48
        abajo_e = [bm.verts.new((r1 * math.cos(i / n * math.tau), r1 * math.sin(i / n * math.tau), 0)) for i in range(n)]
        abajo_i = [bm.verts.new((r2 * math.cos(i / n * math.tau), r2 * math.sin(i / n * math.tau), 0)) for i in range(n)]
        arriba_e = [bm.verts.new((v.co.x, v.co.y, h)) for v in abajo_e]
        arriba_i = [bm.verts.new((v.co.x, v.co.y, h)) for v in abajo_i]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((abajo_e[i], abajo_e[j], arriba_e[j], arriba_e[i]))
            bm.faces.new((arriba_i[i], arriba_i[j], abajo_i[j], abajo_i[i]))
            bm.faces.new((arriba_e[i], arriba_e[j], arriba_i[j], arriba_i[i]))
            bm.faces.new((abajo_i[i], abajo_i[j], abajo_e[j], abajo_e[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(nombre)
        bm.to_mesh(me)
        bm.free()
        o = _obj(nombre, me, [mat])
        for p in me.polygons:
            p.use_smooth = abs(p.normal.z) < 0.5
        return o

    ext = anillo("cinta-ext", 0.03, 0.0205, 0.018, m)
    alma = anillo("cinta-alma", 0.0205, 0.017, 0.018, carton("cara"))
    return padre([ext, alma], "cinta", loc=loc)


def taller(profundo=1.4, alto_focos=1.05):
    """Detrás de la mesa: pared de tablero perforado, repisas con frascos y una tira de foquitos.
    Siempre queda fuera de foco: solo da formas y círculos de luz cálidos."""
    pared = caja("pared", (4.0, 0.02, 2.4), (0, profundo, 1.0), None)
    m, nt, nodes, links, b = _nodos("tablero")
    v = _coord(nodes, links)
    # perforaciones cada 2.5 cm
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (40, 40, 40)
    links.new(v, mp.inputs["Vector"])
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "F1"
    vor.inputs["Randomness"].default_value = 0.0
    links.new(mp.outputs["Vector"], vor.inputs["Vector"])
    hoyo = nodes.new("ShaderNodeMath")
    hoyo.operation = "LESS_THAN"
    links.new(vor.outputs["Distance"], hoyo.inputs[0])
    hoyo.inputs[1].default_value = 0.16
    col = _mezcla_color(nodes, links, hoyo.outputs["Value"], lin("#4A3526"), lin("#140E0A"))
    links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    pared.data.materials.append(m)
    piezas = [pared]
    rng = random.Random(11)
    for i, (x, z) in enumerate([(-0.9, 0.35), (0.15, 0.55), (1.0, 0.3), (-0.3, 0.85)]):
        piezas.append(caja(f"repisa{i}", (0.7, 0.16, 0.02), (x, profundo - 0.09, z), madera("#5C3B24", 3)))
        for k in range(4):
            hh = rng.uniform(0.06, 0.16)
            c = rng.choice([PALETA["coral"], PALETA["turquesa"], PALETA["mostaza"], PALETA["crema"], "#7A5A3C"])
            piezas.append(cilindro(f"frasco{i}{k}", rng.uniform(0.03, 0.05), hh, (x - 0.25 + k * 0.17, profundo - 0.09, z + 0.01 + hh / 2),
                                   plastico(c, 0.35), v=24))
    # foquitos (salen como círculos de luz)
    foco = luz_calida(18.0, "#FFB868")
    for i in range(26):
        x = -1.5 + i * 0.12
        z = alto_focos + 0.08 * math.sin(i * 0.9)
        piezas.append(esfera(f"foquito{i}", 0.012, (x, profundo - 0.05, z), foco, 2))
    return piezas


# ---------------------------------------------------------------- luz

def luces(objetivo=(0, 0, 0.05), fuerza=1.0, lampara=(-0.55, -0.45, 0.75), cono=70, relleno=6, contra=18):
    """Lámpara de escritorio cálida arriba a la izquierda (un foco suave que deja la orilla oscura),
    relleno frío débil y un contraluz cálido."""
    def apunta(o, loc):
        o.location = loc
        d = Vector(objetivo) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(o)
        return o

    l = bpy.data.lights.new("lampara", "SPOT")
    l.energy = 230 * fuerza
    l.color = (1.0, 0.84, 0.64)
    l.shadow_soft_size = 0.07
    l.spot_size = math.radians(cono)
    l.spot_blend = 0.65
    apunta(bpy.data.objects.new("lampara", l), lampara)

    def area(nombre, loc, color, potencia, tam, forma="DISK"):
        a = bpy.data.lights.new(nombre, "AREA")
        a.shape = forma
        a.size = tam
        a.color = color
        a.energy = potencia
        return apunta(bpy.data.objects.new(nombre, a), loc)

    area("relleno", (0.75, -0.6, 0.35), (0.62, 0.74, 1.0), relleno * fuerza, 0.9, "RECTANGLE")
    area("contraluz", (0.25, 0.9, 0.45), (1.0, 0.86, 0.7), contra * fuerza, 0.35)


def camara(s, loc, mira, lente=40, foco=None, f=4.0, nombre="camara"):
    """Cámara macro: lente en mm, foco en metros (o un objeto), apertura f."""
    cd = bpy.data.cameras.new(nombre)
    cd.lens = lente
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.clip_start = 0.005
    cd.clip_end = 30
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = f
    cd.dof.aperture_blades = 7
    c = bpy.data.objects.new(nombre, cd)
    s.collection.objects.link(c)
    c.location = loc
    d = Vector(mira) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if isinstance(foco, bpy.types.Object):
        cd.dof.focus_object = foco
    else:
        cd.dof.focus_distance = foco if foco else d.length
    s.camera = c
    return c


# ---------------------------------------------------------------- piezas de cartón

T = 0.003  # grueso del cartón: 3 mm


def pared_carton(nombre, w, h, frente, ventanas=None, dentro=None):
    """Pared de cartón de w x h (en el plano XZ, de frente hacia -Y) con ventanas recortadas de verdad.
    ventanas: (cols, filas) o None. El canto del corte enseña el corrugado."""
    xs = [-w / 2, w / 2]
    zs = [0, h]
    huecos = set()
    if ventanas:
        cols, filas = ventanas
        mx, arriba, abajo = w * 0.16, h * 0.1, h * 0.14
        aw = (w - 2 * mx) / cols
        ah = (h - arriba - abajo) / filas
        vw, vh = aw * 0.52, ah * 0.5
        xs = [-w / 2]
        for c in range(cols):
            x0 = -w / 2 + mx + c * aw + (aw - vw) / 2
            xs += [x0, x0 + vw]
        xs.append(w / 2)
        zs = [0]
        for f in range(filas):
            z0 = abajo + f * ah + (ah - vh) / 2
            zs += [z0, z0 + vh]
        zs.append(h)
        for c in range(cols):
            for f in range(filas):
                huecos.add((1 + 2 * c, 1 + 2 * f))
    bm = bmesh.new()
    vs = [[bm.verts.new((x, 0, z)) for z in zs] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            if (i, j) in huecos:
                continue
            bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    for v in [v for v in bm.verts if not v.link_faces]:
        bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:  # el frente mira hacia -Y
        if p.normal.y > 0:
            p.flip()
    o = _obj(nombre, me, [frente, dentro or carton("crudo"), canto()])
    so = o.modifiers.new("grueso", "SOLIDIFY")
    so.thickness = T
    so.offset = 1.0
    so.material_offset = 1
    so.material_offset_rim = 2
    so.use_even_offset = True
    return o


def cinta_trozo(nombre, w, h, loc, rot=(0, 0, 0)):
    """Trozo de cinta masking (detrás de las fachadas)."""
    m = _mats.get("masking")
    if m is None:
        m, nt, nodes, links, b = _nodos("masking")
        v = _coord(nodes, links)
        r = _ruido(nodes, links, v, 300.0, 4.0, 0.6)
        col = _mezcla_color(nodes, links, r.outputs["Fac"], lin("#E9D9AE"), lin("#D8C38F"))
        links.new(col, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.55
        b.inputs["Transmission Weight"].default_value = 0.15
        _mats["masking"] = m
    return caja(nombre, (w, h, 0.0003), loc, m, rot=rot)


def edificio(nombre, w=0.12, d=0.10, h=0.22, color=None, ventanas=(3, 5), luz=1.0, techo=True,
             tanque=None, toldo=None, pintado=True, modo="completo", vuelta=0.03, techo_pintado=False):
    """Edificio de cartón con ventanas recortadas de verdad y luz cálida adentro. Origen al pie, al centro;
    el frente mira hacia -Y.
    modo «completo»: cuatro paredes y techo. modo «fachada»: solo el frente y dos vueltas cortas (vuelta, en m),
    sin techo ni espalda; por detrás lo sostienen palitos con cinta y una hoja de albanene tapa las ventanas."""
    frente = cartulina(color) if (color and pintado) else carton("cara")
    cols, filas = ventanas
    piezas = []
    pf = pared_carton(nombre + "-frente", w, h, frente, (cols, filas))
    pf.location = (0, -d / 2, 0)
    piezas.append(pf)
    if modo == "completo":
        pa = pared_carton(nombre + "-atras", w, h, frente, (cols, filas))
        pa.location = (0, d / 2, 0)
        pa.rotation_euler = (0, 0, math.pi)
        pi = pared_carton(nombre + "-izq", d, h, frente, (max(1, cols - 1), filas))
        pi.location = (-w / 2, 0, 0)
        pi.rotation_euler = (0, 0, -math.pi / 2)
        pd = pared_carton(nombre + "-der", d, h, frente, (max(1, cols - 1), filas))
        pd.location = (w / 2, 0, 0)
        pd.rotation_euler = (0, 0, math.pi / 2)
        piezas += [pa, pi, pd]
        if techo:
            arriba = cartulina(color) if (techo_pintado and color and pintado) else carton("oscuro")
            piezas.append(caja(nombre + "-techo", (w - 0.004, d - 0.004, T), (0, 0, h - T * 1.5), arriba))
            piezas.append(caja(nombre + "-cornisa", (w + 0.006, d + 0.006, 0.006), (0, 0, h - 0.003), arriba,
                               bisel=0.0008))
        if luz > 0 and pintado:
            piezas.append(caja(nombre + "-luz", (w - 0.016, d - 0.016, h - 0.02), (0, 0, h / 2), luz_calida(1.6 * luz, variar=True)))
        if (tanque if tanque is not None else random.random() < 0.45) and techo:
            r = min(0.016, w * 0.13)
            piezas.append(cilindro(nombre + "-tanque", r, r * 2.2, ((random.random() - 0.5) * w * 0.4, 0, h + r * 1.1),
                                   cartulina(PALETA["crema"]), v=28, bisel=0.001))
    else:
        y0 = -d / 2
        for s, nom in ((-1, "izq"), (1, "der")):
            pv = pared_carton(nombre + "-vuelta-" + nom, vuelta, h, frente, None)
            pv.location = (s * w / 2, y0 + vuelta / 2, 0)
            pv.rotation_euler = (0, 0, s * math.pi / 2)
            piezas.append(pv)
        piezas.append(caja(nombre + "-cornisa", (w + 0.006, 0.008, 0.006), (0, y0 + 0.001, h - 0.003), carton("oscuro"),
                           bisel=0.0008))
        if luz > 0 and pintado:
            # hoja de albanene pegada por dentro: brilla tras las ventanas
            piezas.append(caja(nombre + "-albanene", (w - 0.01, 0.0005, h - 0.02), (0, y0 + T + 0.004, h / 2),
                               luz_calida(1.5 * luz, variar=True)))
        # palitos que la detienen por detrás, con cinta en las dos puntas
        for k, s in enumerate((-1, 1)):
            x = s * w * 0.28
            largo = h * 0.78
            ang = math.radians(34)
            zc = largo / 2 * math.cos(ang)
            yc = y0 + T + largo / 2 * math.sin(ang)
            piezas.append(caja(nombre + f"-palito{k}", (0.004, 0.002, largo), (x, yc, zc), madera("#D9B98A", 40),
                               rot=(ang, 0, 0)))
            piezas.append(cinta_trozo(nombre + f"-cinta{k}a", 0.016, 0.024, (x, y0 + T + 0.0004, largo * math.cos(ang) - 0.004),
                                      rot=(math.radians(90), 0, 0)))
            piezas.append(cinta_trozo(nombre + f"-cinta{k}b", 0.014, 0.022, (x, y0 + T + largo * math.sin(ang) + 0.004, 0.0003)))
    # pestaña doblada al pie del frente y gotitas de pegamento
    piezas.append(caja(nombre + "-pestana", (w * 0.96, 0.012, 0.0012), (0, -d / 2 - 0.0075, 0.0006), carton("oscuro")))
    for s in (-1, 1):
        piezas.append(esfera(nombre + f"-gota{s}", 0.0022, (s * (w / 2 - 0.005), -d / 2 - 0.004, 0.0004), pegamento(), 2,
                             (1, 1, 0.35)))
    if toldo:
        piezas.append(caja(nombre + "-toldo", (w * 0.8, 0.028, 0.002), (0, -d / 2 - 0.012, h * 0.17),
                           cartulina(toldo), rot=(math.radians(18), 0, 0)))
    return padre(piezas, nombre)


def figurita(nombre="figurita", chamarra=None, gorra=None, pose="quieto", escala=1.0):
    """Figurita de plástico pintada a mano, 4 cm: gorra mostaza, chamarra turquesa con cierre, jeans y tenis.
    Origen al pie; mira hacia -Y."""
    # Bajo la lámpara cálida y con AgX, los colores claros se lavan: la gorra salía durazno (como la piel)
    # y la chamarra verde menta. Se pintan más hondos y saturados para que en cámara se vean como la paleta.
    chamarra = chamarra or "#2A8C93"
    gorra = gorra or "#B0860E"
    piel = plastico("#D9A07A", 0.5, 0.2)
    jean = plastico("#3D4A5C", 0.55, 0.15)
    ch = plastico(chamarra, 0.42)
    ch_osc = plastico("#1F6A70", 0.45)
    tenis = plastico("#F3E6CF", 0.45)
    suela = plastico("#4A4038", 0.6, 0.1)
    oscuro = plastico("#1E1A17", 0.3)
    pelo = plastico("#3A2A20", 0.6, 0.1)
    g = plastico(gorra, 0.5, 0.12)
    n = nombre
    p = []
    p.append(cilindro(n + "-base", 0.0105, 0.0022, (0, 0, 0.0011), plastico("#4A4038", 0.4), v=48, bisel=0.0006))
    for s_ in (-1, 1):
        x = s_ * 0.0028
        p.append(caja(n + f"-suela{s_}", (0.0047, 0.0079, 0.0012), (x, -0.0009, 0.0028), suela, bisel=0.0005))
        p.append(caja(n + f"-tenis{s_}", (0.0043, 0.0074, 0.0027), (x, -0.0008, 0.0042), tenis, bisel=0.0012, segmentos=4))
        p.append(capsula(n + f"-pierna{s_}", 0.0022, 0, (x, 0, 0.0055), (x * 0.95, 0, 0.0162), jean))
    p.append(caja(n + "-cadera", (0.0102, 0.0062, 0.0034), (0, 0, 0.0172), jean, bisel=0.0014, segmentos=4))
    p.append(caja(n + "-torso", (0.0118, 0.0074, 0.0118), (0, 0, 0.0238), ch, bisel=0.0034, segmentos=5))
    p.append(caja(n + "-resorte", (0.0121, 0.0077, 0.0016), (0, 0, 0.0184), ch_osc, bisel=0.0007))
    p.append(caja(n + "-cierre", (0.0006, 0.0004, 0.0108), (0, -0.0037, 0.0238), plastico("#F3E6CF", 0.3)))
    p.append(cilindro(n + "-cuello-ch", 0.0038, 0.0022, (0, 0, 0.0301), ch_osc, v=32, bisel=0.0008))
    p.append(cilindro(n + "-cuello", 0.0022, 0.002, (0, 0, 0.0315), piel, v=24))
    brazos = {
        "quieto": {-1: ((0.0077, -0.0005, 0.0222), (0.0073, -0.0018, 0.0172)), 1: ((0.0077, -0.0005, 0.0222), (0.0073, -0.0018, 0.0172))},
        "saluda": {-1: ((0.0077, -0.0005, 0.0222), (0.0073, -0.0018, 0.0172)), 1: ((0.0108, -0.0008, 0.0322), (0.0112, -0.0014, 0.0388))},
        "carga": {-1: ((0.0088, -0.0012, 0.0332), (0.0052, -0.0016, 0.0408)), 1: ((0.0088, -0.0012, 0.0332), (0.0052, -0.0016, 0.0408))},
        "sorpresa": {-1: ((0.0106, -0.0004, 0.0312), (0.0128, -0.0012, 0.0372)), 1: ((0.0106, -0.0004, 0.0312), (0.0128, -0.0012, 0.0372))},
        "senala": {-1: ((0.0077, -0.0005, 0.0222), (0.0073, -0.0018, 0.0172)), 1: ((0.0082, -0.0045, 0.0262), (0.0088, -0.0098, 0.0276))},
    }[pose]
    for s_ in (-1, 1):
        (cx, cy, cz), (mx, my, mz) = brazos[s_]
        hombro, codo, muneca = (s_ * 0.0064, 0, 0.0278), (s_ * cx, cy, cz), (s_ * mx, my, mz)
        p.append(capsula(n + f"-brazo{s_}", 0.0021, 0, hombro, codo, ch))
        p.append(capsula(n + f"-antebrazo{s_}", 0.0019, 0, codo, muneca, ch))
        d = Vector(muneca) - Vector(codo)
        mano = Vector(muneca) + d.normalized() * 0.0014
        p.append(esfera(n + f"-mano{s_}", 0.0017, tuple(mano), piel, 2, (0.95, 1, 1.05)))
    p.append(esfera(n + "-cabeza", 0.0047, (0, 0, 0.0352), piel, 3, (1, 0.96, 1.06)))
    p.append(esfera(n + "-pelo", 0.0048, (0, 0.0012, 0.0347), pelo, 3, (1.02, 1, 0.86)))
    for s_ in (-1, 1):
        p.append(esfera(n + f"-oreja{s_}", 0.0011, (s_ * 0.0046, 0.0003, 0.0347), piel, 2, (0.5, 0.9, 1.1)))
        p.append(esfera(n + f"-ojo{s_}", 0.00048, (s_ * 0.0017, -0.0043, 0.0357), oscuro, 2))
        p.append(caja(n + f"-ceja{s_}", (0.0014, 0.0004, 0.00035), (s_ * 0.0017, -0.0042, 0.0365), pelo,
                      rot=(0, s_ * math.radians(-8), 0)))
    p.append(esfera(n + "-nariz", 0.0007, (0, -0.0047, 0.0347), piel, 2))
    p.append(caja(n + "-boca", (0.0017, 0.0004, 0.0003), (0, -0.0043, 0.0334), plastico("#8A4636", 0.4)))
    p.append(esfera(n + "-gorra", 0.0052, (0, 0.0003, 0.0381), g, 3, (1.0, 1.02, 0.66)))
    p.append(caja(n + "-visera", (0.0072, 0.0056, 0.0008), (0, -0.0056, 0.0372), g, bisel=0.00035,
                  rot=(math.radians(-8), 0, 0)))
    p.append(esfera(n + "-boton", 0.0006, (0, 0.0003, 0.0415), g, 2))
    todos = [o for o in bpy.context.scene.objects if o.name.startswith(n + "-") and o.parent is None]
    return padre(todos, n, escala=escala)


def semaforo(nombre, alto=0.055):
    """Semáforo de palillo y cajita de cartón pintada, con tres chaquiras (la de abajo prendida)."""
    poste = cilindro(nombre + "-poste", 0.0012, alto, (0, 0, alto / 2), plastico("#2B2420", 0.4), v=12)
    caja_ = caja(nombre + "-caja", (0.0062, 0.005, 0.0165), (0, -0.0028, alto - 0.002), cartulina(PALETA["sombra"]),
                 bisel=0.0007)
    p = [poste, caja_]
    for k, (c, f) in enumerate([("#F0785A", 0.3), ("#E8B04A", 0.3), ("#3FA7A0", 7.0)]):
        p.append(esfera(nombre + f"-luz{k}", 0.0017, (0, -0.0054, alto + 0.0035 - k * 0.0054),
                        luz_calida(f, c), 2))
    p.append(cilindro(nombre + "-base", 0.0025, 0.002, (0, 0, 0.001), plastico("#2B2420", 0.4), v=16))
    return padre(p, nombre)


def farol(nombre, alto=0.07, brillo=6.0):
    """Farol de palillo con un foquito de chaquira."""
    poste = cilindro(nombre + "-poste", 0.0011, alto, (0, 0, alto / 2), plastico("#2B2420", 0.4), v=12)
    brazo = cilindro(nombre + "-brazo", 0.0009, 0.012, (0.005, 0, alto - 0.001), plastico("#2B2420", 0.4), v=12,
                     rot=(0, math.radians(90), 0))
    foco = esfera(nombre + "-foco", 0.0028, (0.011, 0, alto - 0.004), luz_calida(brillo, "#FFD08A"), 2)
    base = cilindro(nombre + "-base", 0.0025, 0.002, (0, 0, 0.001), plastico("#2B2420", 0.4), v=16)
    return padre([poste, brazo, foco, base], nombre)


def palmera(nombre="palmera", alto=0.12, giro=0.0, hojas=8):
    """Palmera de alambre forrado de papel y hojas de papel recortado."""
    tronco = []
    curva = bpy.data.curves.new(nombre + "-c", "CURVE")
    curva.dimensions = "3D"
    sp = curva.splines.new("BEZIER")
    sp.bezier_points.add(2)
    pts = [(0, 0, 0), (0.006, 0, alto * 0.5), (0.016, 0, alto)]
    for bp, co in zip(sp.bezier_points, pts):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    curva.bevel_depth = 0.0028
    curva.bevel_resolution = 4
    curva.resolution_u = 16
    t = bpy.data.objects.new(nombre + "-tronco", curva)
    bpy.context.scene.collection.objects.link(t)
    m, nt, nodes, links, b = _nodos(nombre + "-tronco-mat")
    v = _coord(nodes, links)
    ola = nodes.new("ShaderNodeTexWave")
    ola.bands_direction = "Z"
    ola.inputs["Scale"].default_value = 0.314 / 0.004
    links.new(v, ola.inputs["Vector"])
    col = _mezcla_color(nodes, links, ola.outputs["Fac"], lin("#7A5A3C"), lin("#A6835C"))
    links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    curva.materials.append(m)
    tronco.append(t)
    hoja_m = cartulina("#5E8F4C")
    for i in range(hojas):
        a = i / hojas * math.tau + giro
        bm = bmesh.new()
        n = 10
        filas = []
        for k in range(n + 1):
            u = k / n
            ancho = math.sin(min(1, u * 1.1) * math.pi) * 0.011 + 0.001
            diente = 1 - 0.35 * (k % 2)
            y = u * 0.06
            z = -u * u * 0.028
            filas.append((bm.verts.new((-ancho * diente, y, z + 0.004 * abs(diente - 1))),
                          bm.verts.new((0, y, z + 0.003)),
                          bm.verts.new((ancho * diente, y, z + 0.004 * abs(diente - 1)))))
        for k in range(n):
            a0, b0, c0 = filas[k]
            a1, b1, c1 = filas[k + 1]
            bm.faces.new((a0, b0, b1, a1))
            bm.faces.new((b0, c0, c1, b1))
        me = bpy.data.meshes.new(nombre + f"-hoja{i}")
        bm.to_mesh(me)
        bm.free()
        h = _obj(nombre + f"-hoja{i}", me, [hoja_m])
        sol = h.modifiers.new("g", "SOLIDIFY")
        sol.thickness = 0.0004
        h.location = (0.016, 0, alto)
        h.rotation_euler = (math.radians(-12 + 10 * (i % 2)), 0, a - math.pi / 2)
        for pp in h.data.polygons:
            pp.use_smooth = True
        tronco.append(h)
    return padre(tronco, nombre)


def coche(nombre="coche", color=None, escala=1.0):
    """Coche de juguete de metal fundido: carrocería redondeada, vidrios, faros y llantas."""
    color = color or PALETA["coral"]
    pin = plastico(color, 0.25, 0.6)
    vid = plastico("#26343B", 0.08, 0.8)
    p = [caja(nombre + "-cuerpo", (0.064, 0.03, 0.013), (0, 0, 0.0115), pin, bisel=0.004, segmentos=4),
         caja(nombre + "-cabina", (0.034, 0.026, 0.011), (-0.004, 0, 0.0215), pin, bisel=0.004, segmentos=4),
         caja(nombre + "-parabrisas", (0.002, 0.022, 0.008), (0.0128, 0, 0.0212), vid, rot=(0, math.radians(-35), 0)),
         caja(nombre + "-vidrio-lado", (0.024, 0.0262, 0.0062), (-0.004, 0, 0.0222), vid, bisel=0.0015)]
    for s in (-1, 1):
        p.append(esfera(nombre + f"-faro{s}", 0.0018, (0.032, s * 0.009, 0.012), luz_calida(1.5, "#FFF1C9"), 2))
    llanta = plastico("#1E1B19", 0.6, 0)
    rin = metal("#C8C8C4", 0.25)
    for x in (-0.02, 0.02):
        for y in (-0.0145, 0.0145):
            p.append(cilindro(nombre + f"-llanta{x}{y}", 0.0065, 0.005, (x, y, 0.0065), llanta, v=28,
                              rot=(math.radians(90), 0, 0), bisel=0.0012))
            p.append(cilindro(nombre + f"-rin{x}{y}", 0.0034, 0.0053, (x, y, 0.0065), rin, v=20, rot=(math.radians(90), 0, 0)))
    o = padre(p, nombre)
    o.scale = (escala, escala, escala)
    return o


def etiqueta(texto, ancho=0.05, alto=None, fondo=None, tinta=None, palillo=0.0, nombre=None):
    """Etiqueta de papel con letra (y palillo de madera si lleva). Mira hacia -Y, origen al pie."""
    fondo = fondo or PALETA["crema"]
    tinta = tinta or PALETA["sombra"]
    alto = alto or ancho * 0.42
    nombre = nombre or "etq-" + "".join(c if c.isalnum() else "_" for c in texto)
    ruta = tex_etiqueta(texto, ancho * 100, alto * 100, fondo, tinta, nombre)
    m, nt, nodes, links, b = _nodos(nombre + "-mat")
    t = nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(ruta, check_existing=True)
    links.new(t.outputs["Color"], b.inputs["Base Color"])
    links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.8
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=8, y_segments=4, size=0.5)
    for v in bm.verts:
        v.co = Vector((v.co.x * ancho, 0.0, (v.co.y + 0.5) * alto))
        v.co.y = 0.0008 * math.sin(v.co.x / ancho * 5)  # el papel no queda plano
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    o = _obj(nombre, me, [m])
    uv = me.uv_layers.new(name="uv")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vv = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (vv.x / ancho + 0.5, vv.z / alto)
    for poly in me.polygons:
        if poly.normal.y > 0:
            poly.flip()
    sol = o.modifiers.new("g", "SOLIDIFY")
    sol.thickness = 0.0003
    o.location = (0, 0, palillo)
    p = [o]
    if palillo:
        p.append(cilindro(nombre + "-palillo", 0.0011, palillo + alto * 0.5, (0, 0.0012, (palillo + alto * 0.5) / 2),
                          madera("#D9B98A", 40), v=10))
    return padre(p, nombre + "-g")
