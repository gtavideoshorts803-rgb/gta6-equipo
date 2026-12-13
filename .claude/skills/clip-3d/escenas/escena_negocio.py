"""Escena «negocio»: por qué hay gente ganando millones (de vistas) con GTA 6. Recreación propia low-poly, sin modelos ni logos del juego.
Cinco bloques flotantes: D0 el cuarto del streamer · D1 Vice City en miniatura con su multitud · D2 el estudio del que hace clips ·
D3 la fábrica de contenido (noche) · D4 el cierre: uno juega, otro hace negocio, y la ciudad de neón.

  Blender -b --factory-startup -P escena_negocio.py -- <proyecto> <salida_dir> [--frames a-b] [--escala .5] [--samples 12] [--chequeo 1] [--camcheck 1]
"""
import math, random, sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from toon3d import Kit, clamp, seno, cub, back, rampa, lerp, pop, lin   # noqa: E402
from linea import Linea  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PROY, SAL = Path(argv[0]), Path(argv[1])
OPT = {argv[i][2:]: argv[i + 1] for i in range(2, len(argv) - 1, 2) if argv[i].startswith("--")}
REQ = ["negocio", "nijuegan", "gta", "lanz", "ocho", "vivo", "neg2", "directo", "sesenta", "locuras", "espect", "publico", "pero", "recortan", "suben",
       "viral", "ojo", "dinero", "monet", "patro", "colab", "fabrica", "fab2", "anos", "chk", "cierre", "unos", "otros", "lado"]
LN = Linea(PROY); E = LN.eventos(REQ); NF = LN.nf
CIELO = "#9FC9EE"
k = Kit(OPT, cielo=CIELO, sol_dir=(-.65, -.7, .55))
sc = k.sc; sc.render.use_freestyle = False
sc.eevee.taa_render_samples = int(OPT.get("samples", 12))
SOL = bpy.data.lights["sol"]; SOL.energy = 2.6; SOL.angle = math.radians(5); SOL.color = (1.0, .93, .84)
WORLD = sc.world.node_tree.nodes["Background"]; WORLD.inputs[1].default_value = 1.0
R = random.Random(31)
OX0, OX1, OX2, OX3, OX4 = 0.0, 220.0, 440.0, 660.0, 880.0


# ------------------------------------------------------------ utilidades (mismo look facetado que la escena «burro»)
def low(nombre, hexc):
    if nombre in k.MATS: return k.MATS[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
    out = n.new("ShaderNodeOutputMaterial"); dif = n.new("ShaderNodeBsdfDiffuse"); dif.inputs[0].default_value = (*lin(hexc), 1)
    m.node_tree.links.new(dif.outputs[0], out.inputs[0]); m.diffuse_color = (*lin(hexc), 1); k.MATS[nombre] = m; return m


def brillo(nombre, hexc, fuerza=3.0): return k.plano(nombre, hexc, fuerza)


def obj(nombre, me, mat):
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o)
    if mat: o.data.materials.append(mat)
    return o


def loft(nombre, anillos, mat, lados=8, jit=.02, parent=None):
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); filas = []; pts = [Vector(a[:3]) for a in anillos]; rj = random.Random(hash(nombre) & 0xffff)
    for i, a in enumerate(anillos):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))
        v = t.cross(u).normalized(); u = v.cross(t).normalized(); ry, rz = a[3], a[4]; fila = []
        for j in range(lados):
            an = 2 * math.pi * (j + .5 * (i % 2)) / lados; jj = 1 + rj.uniform(-jit, jit) * (0 < i < len(anillos) - 1)
            fila.append(bm.verts.new(pts[i] + u * (ry * jj * math.cos(an)) + v * (rz * jj * math.sin(an))))
        filas.append(fila)
    for A, B in zip(filas, filas[1:]):
        for j in range(lados):
            j2 = (j + 1) % lados
            try: bm.faces.new((A[j], A[j2], B[j2], B[j]))
            except ValueError: pass
    bm.faces.new(list(reversed(filas[0]))); bm.faces.new(filas[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = obj(nombre, me, mat); o.parent = parent; return o


def bola(nombre, r, mat, esc=(1, 1, 1), sub=1, loc=(0, 0, 0), parent=None, jit=.06):
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); rj = random.Random(hash(nombre) & 0xffff)
    for v in bm.verts: v.co *= 1 + rj.uniform(-jit, jit)
    bm.to_mesh(me); bm.free(); o = obj(nombre, me, mat); o.scale = esc; o.location = loc; o.parent = parent; return o


def cono(nombre, r1, r2, h, lados, mat, loc=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r1, radius2=r2, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts); bm.to_mesh(me); bm.free(); o = obj(nombre, me, mat); o.location = loc; o.parent = parent; return o


def caja(nombre, x0, y0, z0, x1, y1, z1, mat, bisel=True):
    return k.caja(nombre, x0, y0, z0, x1, y1, z1, mat, linea=True, bisel=bisel)


def cajap(nombre, c, d, mat, parent, bisel=True):
    """Caja con centro c y medidas d, hija de `parent` (coordenadas locales)."""
    o = k.caja(nombre, -d[0] / 2, -d[1] / 2, -d[2] / 2, d[0] / 2, d[1] / 2, d[2] / 2, mat, linea=True, bisel=bisel); o.parent = parent; o.location = c; return o


def vacio(nombre, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(nombre, None); sc.collection.objects.link(e); e.location = loc; e.parent = parent; e.rotation_mode = 'XYZ'; return e


def ver(o, v):
    for q in [o] + list(o.children_recursive): q.hide_render = not v; q.hide_viewport = not v


def facetar(o):
    for p in o.data.polygons: p.use_smooth = False


# ------------------------------------------------------------ personas (recreación propia, facetada)
ROPA = dict(
    streamer=dict(piel="#C99470", pelo="#1E1612", top="#2BB3A6", pant="#2A2F45", zap="#F2EDE4", tipo="gorra", barba=False, s=1.0),
    clipero=dict(piel="#B98260", pelo="#3A2418", top="#F2B33D", pant="#33435E", zap="#E9E4DA", tipo="corto", barba=True, s=.98),
    jugador=dict(piel="#D8A882", pelo="#5A3A22", top="#E0667A", pant="#3A3A48", zap="#F2EDE4", tipo="corto", barba=False, s=1.0),
    socia=dict(piel="#9C6A48", pelo="#141010", top="#7C5CE0", pant="#232A3A", zap="#F2EDE4", tipo="cola", barba=False, s=.94),
)
MILITAR = "#5E6B3A"; MILITAR2 = "#4C5730"; NARANJA = "#E8792A"; TIRANTES = "#F2F0EA"


def persona(nm, clave):
    P = ROPA[clave]; s = P["s"]
    mp, mpe, mt, mpa, mz = low(f"{nm}_piel", P["piel"]), low(f"{nm}_pelo", P["pelo"]), low(f"{nm}_top", P["top"]), low(f"{nm}_pant", P["pant"]), low(f"{nm}_zap", P["zap"])
    root = vacio(nm); root.scale = (s, s, s); mujer = P["tipo"] in ("cola", "chongo")
    hw = .1 if mujer else .11; sw = .19 if mujer else .22
    # cadera y torso
    pel = loft(f"{nm}_pelvis", [(0, 0, .84, .11, .15 if mujer else .16), (0, 0, .96, .12, .17), (0, 0, 1.04, .11, .15)], mpa, 8, .02, root)
    tor = loft(f"{nm}_torso", [(0, 0, 1.0, .115, .155), (0, 0, 1.16, .12, .15 if mujer else .16), (0, .0, 1.34, .135, .19 if mujer else .21),
                               (0, 0, 1.44, .12, .19 if mujer else .22), (0, 0, 1.5, .06, .09)], mt, 8, .02, root)
    cue = loft(f"{nm}_cuello", [(0, 0, 1.46, .05, .05), (0, 0, 1.6, .045, .045)], mp, 6, .01, root)
    cab = vacio(f"{nm}_cab", (0, 0, 1.6), root)
    bola(f"{nm}_cabeza", .108, mp, (.92, 1.0, 1.18), 2, (0, -.01, .1), cab, .03)
    bola(f"{nm}_nariz", .022, mp, (1, 1.3, 1.1), 1, (0, -.115, .09), cab, 0)
    mo = low("ojo", "#151210")
    for sg in (1, -1):
        bola(f"{nm}_ojo{sg}", .014, mo, (1, .6, 1), 1, (sg * .04, -.1, .125), cab, 0)
        bola(f"{nm}_ceja{sg}", .02, mpe, (1.6, .5, .4), 1, (sg * .042, -.098, .155), cab, 0)
        bola(f"{nm}_oreja{sg}", .025, mp, (.5, 1, 1.3), 1, (sg * .1, 0, .1), cab, 0)
    t = P["tipo"]
    if t in ("corto", "gorra"):
        bola(f"{nm}_pelo", .114, mpe, (.95, 1.04, .72), 2, (0, .012, .165), cab, .04)
        if t == "gorra":
            bola(f"{nm}_gorra", .118, low("gorra", "#2C3E50"), (.98, 1.05, .6), 2, (0, .005, .19), cab, .02)
            cajap(f"{nm}_visera", (0, .12, .19), (.16, .1, .015), low("gorra", "#2C3E50"), cab, False)
    else:
        bola(f"{nm}_pelo", .118, mpe, (.98, 1.06, .8), 2, (0, .02, .16), cab, .04)
        for sg in (1, -1): loft(f"{nm}_mecha{sg}", [(sg * .085, -.01, .19, .03, .03), (sg * .1, .02, .07, .035, .03), (sg * .095, .03, -.03, .02, .02)], mpe, 6, .02, cab)
        if t == "cola": loft(f"{nm}_cola", [(0, .1, .2, .04, .04), (0, .17, .1, .055, .05), (0, .2, -.08, .045, .04), (0, .19, -.2, .01, .01)], mpe, 7, .03, cab)
        else: bola(f"{nm}_chongo", .06, mpe, (1, 1, .9), 1, (0, .1, .25), cab, .05)
    boca = bola(f"{nm}_boca", .028, low("boca", "#4A1A1E"), (1.4, .5, .45), 1, (0, -.104, .045), cab, 0)
    if P["barba"]:
        loft(f"{nm}_barba", [(-.085, -.02, .06, .035, .03), (-.06, -.07, .015, .04, .03), (0, -.095, -.005, .045, .035), (.06, -.07, .015, .04, .03), (.085, -.02, .06, .035, .03)], mpe, 6, .02, cab)
    # piernas: cadera → rodilla → zapato
    PI = {}
    for sg in (1, -1):
        hip = vacio(f"{nm}_ph{sg}", (sg * hw, 0, .935), root)
        loft(f"{nm}_muslo{sg}", [(0, 0, .04, .085, .085), (0, 0, -.42, .065, .065)], mpa, 7, .02, hip)
        kn = vacio(f"{nm}_pk{sg}", (0, 0, -.43), hip)
        loft(f"{nm}_espin{sg}", [(0, 0, .03, .063, .063), (0, 0, -.4, .05, .05)], mpa, 7, .02, kn)
        loft(f"{nm}_zapato{sg}", [(0, .03, -.405, .055, .05), (0, -.06, -.44, .05, .06), (0, -.13, -.45, .03, .045)], mz, 6, .02, kn)
        PI[sg] = (hip, kn)
    # brazos: hombro → codo → mano
    BR = {}
    for sg in (1, -1):
        sh = vacio(f"{nm}_bh{sg}", (sg * sw, 0, 1.4), root)
        loft(f"{nm}_manga{sg}", [(0, 0, .04, .06, .06), (0, 0, -.15, .055, .055)], mt, 7, .02, sh)
        loft(f"{nm}_brazo{sg}", [(0, 0, -.12, .047, .047), (0, 0, -.29, .042, .042)], mp, 7, .02, sh)
        el = vacio(f"{nm}_bc{sg}", (0, 0, -.29), sh)
        loft(f"{nm}_antebr{sg}", [(0, 0, .02, .04, .04), (0, 0, -.24, .033, .033)], mp, 7, .02, el)
        bola(f"{nm}_mano{sg}", .045, mp, (.8, .6, 1.1), 1, (0, 0, -.28), el, .03)
        BR[sg] = (sh, el)
    return dict(root=root, nm=nm, cab=cab, boca=boca, pi=PI, br=BR, s=s, top=tor, mt=mt, mpa=mpa, pel=pel,
                mangas=[bpy.data.objects[f"{nm}_manga{sg}"] for sg in (1, -1)],
                piernas=[bpy.data.objects[f"{nm}_{p}{sg}"] for p in ("muslo", "espin") for sg in (1, -1)])


def vestir(A, top=None, pant=None, manga_piel=False):
    """Cambia la ropa por cuadro: top/pant = material o None (el original)."""
    mt = top or A["mt"]; mp = pant or A["mpa"]
    A["top"].data.materials[0] = mt
    for o in A["mangas"]: o.data.materials[0] = (bpy.data.materials[f"{A['nm']}_piel"] if manga_piel else mt)
    A["pel"].data.materials[0] = mp
    for o in A["piernas"]: o.data.materials[0] = mp


def pose(A, x, y, rumbo=0.0, fase=0.0, amp=0.0, brazos=None, cab=(0, 0), z=None, abre=.12):
    """rumbo 0 = mira a −Y (a cámara de frente). brazos = {sg: (adelante, afuera, codo)} para poses (pelear, saludo…)."""
    if z is None: z = 0.0
    A["root"].location = (x, y, z); A["root"].rotation_euler = (0, 0, rumbo)
    for sg, (hip, kn) in A["pi"].items():
        ph = fase + (0 if sg == 1 else math.pi); s = math.sin(ph)
        hip.rotation_euler = (-amp * s, 0, 0); kn.rotation_euler = (max(0, amp * 1.3 * math.sin(ph - 1.2)), 0, 0)
    for sg, (sh, el) in A["br"].items():
        if brazos and sg in brazos:
            ad, af, co = brazos[sg]; sh.rotation_euler = (-ad, -sg * af, 0); el.rotation_euler = (-co, 0, 0)
        else:
            ph = fase + (math.pi if sg == 1 else 0); sh.rotation_euler = (-amp * .8 * math.sin(ph), -sg * abre, 0); el.rotation_euler = (-.25 - amp * .4, 0, 0)
    A["cab"].rotation_euler = (cab[1], 0, cab[0])


def ruta(pts, f0, f1, f):
    u = seno(rampa(f, f0, f1 - f0)); L = [(Vector(a) - Vector(b)).length for a, b in zip(pts[1:], pts)]; tot = sum(L); d = u * tot; ac = 0; i = 0
    while i < len(L) - 1 and ac + L[i] < d: ac += L[i]; i += 1
    a, b = Vector(pts[i]), Vector(pts[i + 1]); t = (d - ac) / L[i] if L[i] else 0; p = a.lerp(b, t)
    r = math.atan2(b.x - a.x, -(b.y - a.y)); return p.x, p.y, r, (f0 <= f < f1)


# ------------------------------------------------------------ escenario
def bloque(nm, ox, arriba, S=7.0):
    cols = (arriba, "#C49C63", "#8E6A45", "#6E6256")
    for i, (c, z1, z0) in enumerate(zip(cols, (0, -.25, -.8, -1.35), (-.25, -.8, -1.35, -1.9))):
        caja(f"sl_{nm}{i}", ox - S, -S, z0, ox + S, S, z1, low(f"tierra_{nm}{i}", c), bisel=False)


def palmera(nm, x, y, s=1.0, inclina=.25):
    mt, mh, mh2 = low("palma_t", "#8A6A48"), low("palma_h", "#3F8F4A"), low("palma_h2", "#2F7A40")
    pts = [(x + inclina * s * (i / 6) ** 1.6 * 2.2, y, 4.6 * s * i / 6, (.16 - .06 * i / 6) * s, (.16 - .06 * i / 6) * s) for i in range(7)]
    loft(f"pr_palma_{nm}t", pts, mt, 7, .03); tx, ty, tz = pts[-1][0], y, pts[-1][2]
    for j in range(8):
        a = 2 * math.pi * j / 8 + .2; L = (1.5 + .3 * (j % 2)) * s; c, sn = math.cos(a), math.sin(a)
        loft(f"pr_palma_{nm}h{j}", [(tx, ty, tz, .05 * s, .05 * s), (tx + c * L * .5, ty + sn * L * .5, tz + .35 * s, .07 * s, .26 * s), (tx + c * L, ty + sn * L, tz - .25 * s, .02 * s, .06 * s)],
             mh if j % 2 else mh2, 4, .02)
    bola(f"pr_palma_{nm}coco", .16 * s, low("coco", "#6B4A2A"), (1, 1, 1), 1, (tx + .1, ty - .12, tz - .12), None, .05)


def edificio(nm, x0, x1, y0, y1, h, color, banda, neon):
    mc, mb, mv = low(f"ed_{nm}", color), low(f"edb_{nm}", banda), low("vidrio_ed", "#3D4A6B")
    caja(f"pr_ed_{nm}", x0, y0, 0, x1, y1, h, mc)
    for z in [1.2 + 1.25 * i for i in range(int((h - 1) / 1.25))]:
        caja(f"pr_edv_{nm}{z:.1f}", x0 + .25, y0 - .04, z, x1 - .25, y0 + .02, z + .55, mv)
        caja(f"pr_edb_{nm}{z:.1f}", x0 - .04, y0 - .08, z + .75, x1 + .04, y1 + .04, z + .85, mb)
    caja(f"pr_edt_{nm}", x0 + (x1 - x0) * .3, y0 + .2, h, x1 - (x1 - x0) * .3, y1 - .2, h + .7, mb)
    caja(f"pr_edn_{nm}", x0 - .02, y0 - .1, h - .25, x1 + .02, y0 - .04, h - .15, brillo(f"neon_{nm}", neon, 4.0), bisel=False)


def auto(nm, color, policia=False):
    root = vacio(nm); mc = low(f"{nm}_c", color); mn = low("llanta", "#1C1C20"); mr = low("rin", "#C9CED6"); mv = low("parab", "#9FD3E6"); mi = low("interior", "#5A3A2E")
    cajap(f"{nm}_bajo", (0, 0, .5), (3.9, 1.7, .5), mc, root)
    cajap(f"{nm}_cofre", (1.25, 0, .8), (1.4, 1.6, .14), mc, root); cajap(f"{nm}_cajuela", (-1.4, 0, .8), (1.1, 1.6, .14), mc, root)
    if policia:
        cajap(f"{nm}_cabina", (-.15, 0, 1.08), (1.9, 1.5, .62), low("pol_n", "#1D2130"), root)
        cajap(f"{nm}_puerta", (-.15, 0, .55), (1.9, 1.74, .36), low("pol_b", "#F4F4F2"), root)
        LUZ = [cajap(f"{nm}_luzR", (-.15, .32, 1.45), (.36, .5, .14), brillo(f"{nm}_r", "#FF2A3A", 5), root, False),
               cajap(f"{nm}_luzA", (-.15, -.32, 1.45), (.36, .5, .14), brillo(f"{nm}_a", "#2A6BFF", 5), root, False)]
    else:
        cajap(f"{nm}_parab", (.42, 0, 1.05), (.08, 1.5, .42), mv, root); cajap(f"{nm}_asiento", (-.35, 0, .9), (.9, 1.4, .3), mi, root); LUZ = []
        cajap(f"{nm}_resp", (-.72, 0, 1.12), (.18, 1.4, .36), mi, root)
    for sx in (1.25, -1.25):
        for sy in (.86, -.86):
            l_ = k.cil(f"{nm}_ll{sx}{sy}", 0, 0, 0, .36, .26, mn, seg=10, eje="y"); facetar(l_); l_.parent = root; l_.location = (sx, sy, .36)
            r_ = k.cil(f"{nm}_ri{sx}{sy}", 0, 0, 0, .2, .02, mr, seg=8, eje="y"); facetar(r_); r_.parent = root; r_.location = (sx, sy + (.135 if sy > 0 else -.135), .36)
    for sy in (.55, -.55):
        cajap(f"{nm}_faro{sy}", (1.96, sy, .6), (.04, .3, .14), brillo("faro", "#FFF3C4", 2.5), root, False)
    return dict(root=root, luz=LUZ)


def nube_sol():
    bola("sol_disco", 9, brillo("sol_d", "#FFD07A", 2.2), (1, .2, 1), 2, (OX0 + 18, 95, 8), None, 0)
    for j, (dx, z, s) in enumerate(((-30, 24, 1), (6, 30, .8), (34, 20, 1.2), (-52, 18, .9))):
        for q, (u, v, r) in enumerate(((0, 0, 4), (4, .6, 3), (-3.6, .4, 2.6))):
            bola(f"nube_{j}{q}", r * s, low("nube_b", "#FFE1CF"), (1, .5, .5), 1, (OX0 + dx + u * s, 80, z + v * s), None, .05)


def skyline(ox, tono="#7A5A93"):
    m, m2, mv = low("sky1", tono), low("sky2", "#694C82"), brillo("skyv", "#FFE6A3", 1.6)
    r_ = random.Random(int(ox) + 7)
    for j in range(22):
        x = ox - 60 + j * 5.7 + r_.uniform(-1, 1); h = r_.uniform(6, 22); w = r_.uniform(2.5, 4.5); y = r_.uniform(48, 58)
        caja(f"sky_{int(ox)}_{j}", x - w / 2, y, -12, x + w / 2, y + 3, h, m if j % 2 else m2, bisel=False)
        for q in range(int(h / 3)):
            if r_.random() < .55: caja(f"skyv_{int(ox)}_{j}_{q}", x - w / 2 + .5, y - .05, 1 + q * 3, x + w / 2 - .5, y + .05, 1.6 + q * 3, mv, bisel=False)



# ============================================================ piezas nuevas de esta escena
BLOQUES = {}
_antes = set()


def abre(nb):
    global _antes; _antes = set(bpy.data.objects.keys()); BLOQUES[nb] = []


def cierra(nb):
    BLOQUES[nb] = [bpy.data.objects[n] for n in set(bpy.data.objects.keys()) - _antes]


def mini(nm, x, y, col, s=1.0, tel=True, rumbo=0.0):
    """Persona chiquita de multitud (3 piezas): cuerpo, cabeza y celular que brilla."""
    root = vacio(nm, (x, y, 0)); root.scale = (s, s, s); root.rotation_euler = (0, 0, rumbo)
    loft(f"{nm}_c", [(0, 0, 0, .13, .1), (0, 0, .55, .16, .12), (0, 0, .95, .13, .1), (0, 0, 1.02, .05, .05)], low(f"mini_{col}", col), 7, .03, root)
    bola(f"{nm}_h", .12, low("mini_piel", "#C08A64"), (1, 1, 1.1), 1, (0, 0, 1.15), root, .04)
    if tel: cajap(f"{nm}_t", (0, -.2, .8), (.08, .02, .14), brillo("tel_luz", "#BFF6FF", 3.0), root, False)
    return root


def billete(nm, parent=None):
    o = vacio(nm, parent=parent)
    cajap(f"{nm}_b", (0, 0, 0), (.34, .16, .012), low("billete", "#6BBF59"), o, False)
    cajap(f"{nm}_c", (0, 0, .007), (.1, .1, .004), low("billete_c", "#E9F3D8"), o, False)
    return o


def pantalla(nm, c, w, h, color, fuerza=2.2, marco="#1C1E26", rot=0.0, prof=.08):
    """Pantalla con marco: el vidrio brilla. Mira a −Y (rot gira en Z)."""
    o = vacio(nm, c); o.rotation_euler = (0, 0, rot)
    cajap(f"{nm}_m", (0, 0, 0), (w + .1, prof, h + .1), low(f"marco_{nm}", marco), o)
    cajap(f"{nm}_v", (0, -prof / 2 - .006, 0), (w, .01, h), brillo(f"pv_{nm}", color, fuerza), o, False)
    return o


def silla(nm, x, y, rumbo=0.0, col="#2A2E3A", acento="#E0405A"):
    o = vacio(nm, (x, y, 0)); o.rotation_euler = (0, 0, rumbo); m = low(f"silla_{nm}", col); a = low(f"sillaa_{nm}", acento)
    cajap(f"{nm}_asi", (0, 0, .46), (.56, .52, .1), m, o); cajap(f"{nm}_resp", (0, .3, .95), (.54, .1, .9), m, o)
    cajap(f"{nm}_fr", (0, .25, 1.05), (.2, .02, .6), a, o, False)
    k.cil(f"{nm}_pie", 0, 0, .2, .05, .34, low("metal", "#3A3A40"), seg=8).parent = o
    for j in range(5):
        an = 2 * math.pi * j / 5; cajap(f"{nm}_pata{j}", (.2 * math.cos(an), .2 * math.sin(an), .05), (.08, .08, .06), low("metal", "#3A3A40"), o)
    return o


def escritorio(nm, x, y, w=2.6, d=.9, col="#2F3444"):
    o = vacio(nm, (x, y, 0)); m = low(f"esc_{nm}", col)
    cajap(f"{nm}_t", (0, 0, .74), (w, d, .06), m, o)
    for sx in (-w / 2 + .08, w / 2 - .08): cajap(f"{nm}_p{sx:.1f}", (sx, 0, .36), (.07, d - .1, .72), m, o)
    return o


def cuarto(nm, ox, piso="#5B5288", muro="#4F4880", neon1="#FF3FA4", neon2="#3FE6FF"):
    bloque(nm, ox, piso)
    caja(f"pr_muroA_{nm}", ox - 7, 4.0, 0, ox + 7, 4.6, 5.2, low(f"muro_{nm}", muro))
    caja(f"pr_muroB_{nm}", ox - 7, -7, 0, ox - 6.4, 4.0, 5.2, low(f"muro_{nm}", muro))
    caja(f"pr_ledA_{nm}", ox - 6.4, 3.92, 4.6, ox + 7, 4.0, 4.7, brillo(f"led1_{nm}", neon1, 5), bisel=False)
    caja(f"pr_ledB_{nm}", ox - 6.42, -7, 4.6, ox - 6.34, 3.92, 4.7, brillo(f"led2_{nm}", neon2, 5), bisel=False)
    caja(f"pr_tapete_{nm}", ox - 3.2, -2.8, 0, ox + 3.2, 2.4, .03, low(f"tapete_{nm}", "#7A6EB4"), bisel=False)


# ------------------------------------------------------------ D0 · el cuarto del streamer
abre("D0")
cuarto("D0", OX0)
ESC0 = escritorio("pr_esc0", OX0, -.55, 3.0, 1.0)
MON = [pantalla("pr_mon0l", (OX0 - 1.0, -.62, 1.14), .78, .46, "#3FE6FF", rot=math.pi + .75),
       pantalla("pr_mon0r", (OX0 + 1.0, -.62, 1.14), .78, .46, "#FF8C3A", rot=math.pi - .75)]
for j, o in enumerate(MON): cajap(f"pr_monpie{j}", (0, .12, -.42), (.08, .08, .3), low("metal", "#3A3A40"), o)
cajap("pr_tecl0", (OX0, -.35, .79), (.7, .22, .03), low("teclado", "#1C1E26"), None)
for j in range(6): cajap(f"pr_teclk{j}", (OX0 - .28 + j * .11, -.35, .81), (.08, .16, .01), brillo(f"tk{j % 3}", ("#FF3FA4", "#3FE6FF", "#F2C94C")[j % 3], 2.0), None, False)
MIC = vacio("pr_mic0", (OX0 - .55, -.25, .77))
k.cil("pr_mic0_b", 0, 0, .0, .09, .03, low("metal", "#3A3A40"), seg=10).parent = MIC
k.cil("pr_mic0_p", 0, 0, .2, .02, .4, low("metal", "#3A3A40"), seg=6).parent = MIC
bola("pr_mic0_c", .07, low("mic", "#20222A"), (1, 1, 1.5), 1, (0, 0, .48), MIC, .02)
PANTALLA_GRANDE = pantalla("pr_pg0", (OX0, 3.6, 2.6), 4.6, 2.6, "#26304F", 1.6, rot=0, prof=.12)
BAR = [cajap(f"pr_pgbar{j}", (-1.7 + j * .55, -.08, -.9), (.36, .02, .2), brillo(f"pgb{j % 2}", ("#3FE6FF", "#FF3FA4")[j % 2], 3.5), PANTALLA_GRANDE, False) for j in range(7)]
VIVO = bola("pr_vivo0", .16, brillo("vivo", "#FF2A3A", 6), (1, .2, 1), 1, (-1.9, -.1, .95), PANTALLA_GRANDE, 0)
for j, (x, y) in enumerate(((-5.2, 2.6), (5.3, 2.8))):
    pl = vacio(f"pr_planta{j}", (OX0 + x, y, 0)); k.cil(f"pr_maceta{j}", 0, 0, .3, .3, .6, low("maceta", "#D9CFC2"), seg=8).parent = pl
    for q in range(5): loft(f"pr_hoja{j}{q}", [(0, 0, .55, .04, .04), (.35 * math.cos(q * 1.3), .35 * math.sin(q * 1.3), 1.25, .06, .2), (.55 * math.cos(q * 1.3), .55 * math.sin(q * 1.3), 1.0, .02, .04)], low("hoja", "#3F8F4A"), 4, .02, pl)
SILLA0 = silla("pr_silla0", OX0, .35, 0)
STR = persona("ST", "streamer")
DIADEMA = loft("ST_diadema", [(-.125, 0, .08, .02, .03), (-.1, 0, .22, .02, .03), (0, 0, .27, .02, .03), (.1, 0, .22, .02, .03), (.125, 0, .08, .02, .03)], low("audif", "#1C1E26"), 6, 0, STR["cab"])
for sg in (1, -1): k.cil(f"ST_audif{sg}", sg * .125, 0, .09, .055, .04, low("audif2", "#FF3FA4"), seg=10, eje="x").parent = STR["cab"]
CTRL = cajap("ST_control", (0, -.05, -.3), (.2, .1, .05), low("control", "#F4F1EA"), bpy.data.objects["ST_bc1"])
CLI = persona("CL", "clipero")
TEL0 = cajap("CL_tel", (0, -.04, -.3), (.1, .03, .19), low("marco_tel", "#15161C"), bpy.data.objects["CL_bc1"])
cajap("CL_tel_v", (0, -.018, 0), (.085, .005, .16), brillo("vv0", "#FF3FA4", 2.4), TEL0, False)
BILL = [billete(f"pr_bill{j}") for j in range(46)]
VIEWS = [bola(f"pr_view{j}", .09, brillo(f"vw{j % 3}", ("#3FE6FF", "#FF3FA4", "#F2C94C")[j % 3], 4.0), (1, 1, 1), 1, (0, 0, 0), None, .05) for j in range(40)]
FOCO = cono("pr_foco", 1.6, .12, 5.2, 12, k.plano("foco", "#FFF1C4", 1.4, .16), (OX0, .2, 0))
PUB = [mini(f"M0_{j}", OX0 - 2.6 + (j % 7) * .86 + .2 * (j // 7 % 2), -3.6 - (j // 7) * .8, ("#E0667A", "#2BB3A6", "#F2B33D", "#7C5CE0", "#4FB6E0")[j % 5], .85, True, math.pi) for j in range(21)]
cierra("D0")

# ------------------------------------------------------------ D1 · Vice City en miniatura
abre("D1")
bloque("D1", OX1, "#E9D3A1")
caja("pr_mar1", OX1 - 7, -7, -.02, OX1 + 7, -5.6, .03, brillo("mar", "#3FB8C9", .9), bisel=False)
caja("pr_calle1", OX1 - 7, -1.6, 0, OX1 + 7, 1.2, .03, low("asfalto", "#3B3A45"), bisel=False)
for i in range(7): caja(f"pr_raya1{i}", OX1 - 6.5 + i * 2, -.25, .03, OX1 - 5.7 + i * 2, -.15, .045, low("raya", "#F2C94C"), bisel=False)
caja("pr_banq1", OX1 - 7, 1.2, 0, OX1 + 7, 2.0, .14, low("banqueta", "#D9CFC2"), bisel=False)
edificio("e1a", OX1 - 6.8, OX1 - 3.6, 2.4, 6.8, 7.4, "#F6B7C6", "#F4F1EA", "#FF5FA8")
edificio("e1b", OX1 - 3.2, OX1 - .2, 2.4, 6.8, 10.5, "#9FE3D6", "#F4F1EA", "#40E0F0")
edificio("e1c", OX1 + .2, OX1 + 3.4, 2.4, 6.8, 6.2, "#F8E1A0", "#F4F1EA", "#FF8C3A")
edificio("e1d", OX1 + 3.8, OX1 + 6.8, 2.4, 6.8, 8.6, "#C9B8F2", "#F4F1EA", "#B04DFF")
VALLA = pantalla("pr_valla", (OX1 - 1.7, 2.3, 12.6), 5.2, 2.9, "#26304F", 1.8, prof=.14)
VBAR = [cajap(f"pr_vbar{j}", (-1.9 + j * .62, -.09, -1.0), (.42, .02, .2), brillo(f"pgb{j % 2}", ("#3FE6FF", "#FF3FA4")[j % 2], 3.5), VALLA, False) for j in range(7)]
VVIVO = bola("pr_vvivo", .2, brillo("vivo", "#FF2A3A", 6), (1, .2, 1), 1, (-2.2, -.12, 1.05), VALLA, 0)
k.cil("pr_valla_p", OX1 - 1.7, 2.6, 11.0, .12, 1.4, low("metal2", "#5A5E66"), seg=8)
palmera("q0", OX1 - 5.8, -3.2, 1.0, .3); palmera("q1", OX1 + 5.9, -3.4, .95, -.3); palmera("q2", OX1 - 1.2, 1.6, .8, .2); palmera("q3", OX1 + 2.9, 1.65, .8, -.2)
AUT = [auto("A1", "#F4F1EA"), auto("A2", "#E0405A"), auto("A3", "#3FB8C9")]
HELI = vacio("pr_heli")
loft("pr_heli_c", [(0, -1.2, 0, .05, .05), (0, -.9, 0, .55, .5), (0, .2, 0, .6, .55), (0, .8, .05, .3, .3), (0, 2.4, .25, .08, .08)], low("heli", "#E9E4DA"), 8, .01, HELI)
cajap("pr_heli_v", (0, -.95, .05), (.7, .3, .4), low("parab", "#9FD3E6"), HELI)
for sx in (-.45, .45): cajap(f"pr_heli_patin{sx}", (sx, -.1, -.7), (.06, 1.6, .06), low("metal2", "#5A5E66"), HELI)
ROTOR = vacio("pr_heli_rot", (0, 0, .7), HELI); cajap("pr_heli_aspa", (0, 0, 0), (4.2, .16, .03), low("metal", "#3A3A40"), ROTOR, False)
cajap("pr_heli_aspb", (0, 0, 0), (.16, 4.2, .03), low("metal", "#3A3A40"), ROTOR, False)
HAZ = cono("pr_heli_haz", 1.4, .1, 9.0, 10, k.plano("haz", "#FFF6D8", 1.2, .12), (0, 0, 0), HELI); HAZ.rotation_euler = (math.pi, 0, 0); HAZ.location = (0, -.3, -.4)
GENTE = []
for j in range(96):
    fila = j // 16; col = j % 16
    x = OX1 - 6.3 + col * .82 + .3 * (fila % 2); y = -2.3 - fila * .62
    GENTE.append(mini(f"M1_{j}", x, y, ("#E0667A", "#2BB3A6", "#F2B33D", "#7C5CE0", "#4FB6E0", "#F4F1EA")[(j * 7) % 6], .62, True, 0.0))
nube_sol(); skyline(OX1)
cierra("D1")

# ------------------------------------------------------------ D2 · estudio del que hace clips
abre("D2")
cuarto("D2", OX2, "#4E6A86", "#40566E", "#3FE6FF", "#F2C94C")
ESC2 = escritorio("pr_esc2", OX2 - 2.6, -.4, 2.2, .9)
SILLA2 = silla("pr_silla2", OX2 - 2.6, .45, 0, acento="#F2C94C")
CL2 = persona("C2", "clipero")
LAP2 = vacio("pr_lap2", (OX2 - 2.6, -.55, .77))
cajap("pr_lap2_b", (0, 0, .015), (.5, .34, .03), low("lap", "#C9CED6"), LAP2)
cajap("pr_lap2_p", (0, -.17, .19), (.5, .02, .34), brillo("lap_p", "#7C5CE0", 2.2), LAP2, False).rotation_euler = (-.2, 0, 0)
HORI = pantalla("pr_hori", (OX2 + 1.5, 1.6, 2.4), 4.0, 2.25, "#7C5CE0", 2.0, prof=.12)
k.cil("pr_hori_p", OX2 + 1.5, 1.75, .6, .08, 1.2, low("metal2", "#5A5E66"), seg=8)
# el «streamer» dentro de la pantalla: siluetas planas que brillan
cajap("pr_hori_s1", (0, -.08, -.25), (.9, .01, 1.0), brillo("silueta", "#2BB3A6", 2.6), HORI, False)
bola("pr_hori_s2", .32, brillo("silueta", "#2BB3A6", 2.6), (1, .05, 1.1), 1, (0, -.08, .5), HORI, 0)
LASER = cajap("pr_laser", (0, -.12, 0), (.03, .01, 2.6), brillo("laser", "#FF2A3A", 8), HORI, False)
VERT_COL = ("#FF3FA4", "#B04DFF", "#FF2A3A")
VERT = []
for j in range(3):
    v = vacio(f"pr_vert{j}")
    cajap(f"pr_vert{j}_m", (0, 0, 0), (.78, .06, 1.38), low("marco_tel", "#15161C"), v)
    cajap(f"pr_vert{j}_v", (0, -.035, 0), (.68, .01, 1.24), brillo(f"vv{j}", VERT_COL[j], 2.4), v, False)
    cajap(f"pr_vert{j}_s", (0, -.045, -.1), (.3, .01, .45), brillo("silueta", "#2BB3A6", 2.6), v, False)
    VERT.append(v)
PED = []
for j in range(3):
    pe = vacio(f"pr_ped{j}", (OX2 - 2.2 + j * 2.2, -3.6, 0))
    k.cil(f"pr_ped{j}_c", 0, 0, .35, .55, .7, low("ped", "#E9E4DA"), seg=10).parent = pe
    k.cil(f"pr_ped{j}_a", 0, 0, .72, .58, .05, brillo(f"pa{j}", VERT_COL[j], 3.0), seg=10).parent = pe
    PED.append(pe)
TORRE_V = [bola(f"pr_tv{j}", .16, brillo(f"vw{j % 3}", ("#3FE6FF", "#FF3FA4", "#F2C94C")[j % 3], 4.0), (1, 1, 1), 1, (0, 0, 0), None, .05) for j in range(30)]
PILA_D = [billete(f"pr_pila{j}") for j in range(18)]
MAQ = vacio("pr_maq", (OX2 + 4.6, -1.4, 0))
cajap("pr_maq_c", (0, 0, .7), (.9, .7, 1.4), low("maq", "#F2C94C"), MAQ); cajap("pr_maq_r", (0, -.36, .9), (.5, .02, .12), low("ranura", "#1C1E26"), MAQ, False)
MONEDAS = [k.cil(f"pr_moneda{j}", 0, 0, 0, .12, .03, low("moneda", "#F2C94C"), seg=10) for j in range(10)]
REGALO = vacio("pr_regalo", (OX2 - 5.0, -1.6, 0))
cajap("pr_regalo_c", (0, 0, .4), (.8, .8, .8), low("regalo", "#7C5CE0"), REGALO); cajap("pr_regalo_l1", (0, 0, .4), (.82, .14, .82), low("liston", "#F2C94C"), REGALO, False)
cajap("pr_regalo_l2", (0, 0, .4), (.14, .82, .82), low("liston", "#F2C94C"), REGALO, False)
TAPA = vacio("pr_regalo_tapa", (0, 0, .8), REGALO); cajap("pr_regalo_t", (0, 0, .07), (.9, .9, .14), low("regalo2", "#9A7CF0"), TAPA)
SOCIA = persona("SO", "socia")
cierra("D2")

# ------------------------------------------------------------ D3 · la fábrica de contenido (noche)
abre("D3")
bloque("D3", OX3, "#6A7090")
FAB = vacio("pr_fab", (OX3 + .5, 2.6, 0))
cajap("pr_fab_c", (0, 0, 2.0), (7.0, 3.2, 4.0), low("fab", "#8C98C4"), FAB)
for j in range(4): cono(f"pr_fab_t{j}", 1.3, .05, 1.0, 4, low("fab_t", "#3E4560"), (-2.6 + j * 1.75, 0, 4.0), FAB).rotation_euler = (0, 0, math.pi / 4)
for j in range(5): cajap(f"pr_fab_v{j}", (-2.8 + j * 1.4, -1.62, 2.8), (.8, .03, .6), brillo("fab_v", "#FFE6A3", 2.4), FAB, False)
cajap("pr_fab_n", (0, -1.63, 3.65), (5.0, .03, .14), brillo("fab_n", "#FF3FA4", 6), FAB, False)
CHIM = [vacio(f"pr_chim{j}", (OX3 - 2.2 + j * 4.2, 3.4, 0)) for j in range(2)]
for j, c in enumerate(CHIM): k.cil(f"pr_chim{j}_c", 0, 0, 3.2, .4, 6.4, low("chim", "#4A5270"), seg=10).parent = c
BANDA = vacio("pr_banda", (OX3, -.6, 0))
cajap("pr_banda_c", (0, 0, .6), (11.0, 1.0, .14), low("banda", "#1C1E26"), BANDA)
for j in range(12): k.cil(f"pr_banda_r{j}", -5.2 + j * .94, 0, .5, .09, 1.02, low("metal2", "#5A5E66"), seg=8, eje="y").parent = BANDA
for sx in (-5.0, 0, 5.0): cajap(f"pr_banda_p{sx}", (sx, 0, .26), (.14, .8, .52), low("metal2", "#5A5E66"), BANDA)
PROD = []
for j in range(9):
    v = vacio(f"pr_prod{j}")
    cajap(f"pr_prod{j}_m", (0, 0, 0), (.5, .05, .9), low("marco_tel", "#15161C"), v)
    cajap(f"pr_prod{j}_v", (0, -.03, 0), (.44, .01, .8), brillo(f"vv{j % 3}", VERT_COL[j % 3], 2.4), v, False)
    PROD.append(v)
HUMO = [bola(f"pr_humo{j}", .22, brillo(f"vw{j % 3}", ("#3FE6FF", "#FF3FA4", "#F2C94C")[j % 3], 3.5), (1, 1, 1), 1, (0, 0, 0), None, .05) for j in range(24)]
skyline(OX3, "#2C2F52")
cierra("D3")

# ------------------------------------------------------------ D4 · el cierre: uno juega, otro hace negocio
abre("D4")
bloque("D4", OX4, "#5B5288")
caja("pr_tap4", OX4 - 4.6, -2.6, 0, OX4 + 4.6, 2.2, .03, low("tapete4", "#7A6EB4"), bisel=False)
SOFA = vacio("pr_sofa", (OX4 - 2.2, .2, 0))
cajap("pr_sofa_b", (0, 0, .25), (2.2, .9, .5), low("sofa", "#C24A5A"), SOFA); cajap("pr_sofa_r", (0, .4, .7), (2.2, .25, .8), low("sofa", "#C24A5A"), SOFA)
for sx in (-1.05, 1.05): cajap(f"pr_sofa_a{sx}", (sx, 0, .45), (.25, .9, .5), low("sofa2", "#A23A4A"), SOFA)
TELE = pantalla("pr_tele4", (OX4 - 2.2, -2.4, 1.3), 1.9, 1.07, "#FF8C3A", 2.2, rot=math.pi)
cajap("pr_mueble4", (OX4 - 2.2, -2.4, .3), (2.2, .5, .6), low("mueble", "#2F3444"), None)
ESC4 = escritorio("pr_esc4", OX4 + 2.3, -.8, 2.2, .9)
MON4 = pantalla("pr_mon4", (OX4 + 3.3, -.95, 1.14), .9, .52, "#7C5CE0", rot=math.pi - .75)
cajap("pr_mon4_pie", (OX4 + 3.3, -.95, .9), (.08, .08, .3), low("metal", "#3A3A40"), None)
SILLA4 = silla("pr_silla4", OX4 + 2.3, .15, 0, acento="#F2C94C")
JUG = persona("JG", "jugador"); ED = persona("ED", "clipero")
CTRL4 = cajap("JG_control", (0, -.05, -.3), (.2, .1, .05), low("control", "#F4F1EA"), bpy.data.objects["JG_bc1"])
VIEWS4 = [bola(f"pr_v4_{j}", .08, brillo(f"vw{j % 3}", ("#3FE6FF", "#FF3FA4", "#F2C94C")[j % 3], 4.0), (1, 1, 1), 1, (0, 0, 0), None, .05) for j in range(16)]
for j in range(4):
    edificio(f"n4{j}", OX4 - 30 + j * 15, OX4 - 25 + j * 15, 20, 26, 12 + 6 * (j % 3), ("#3A3060", "#2C3F5E", "#45305A", "#2E4A55")[j], "#5B5480", ("#FF3FA4", "#3FE6FF", "#F2C94C", "#B04DFF")[j])
skyline(OX4, "#2C2F52")
cierra("D4")

TODOS = {nb: v for nb, v in BLOQUES.items()}
CIELOS = (("D0", "#9FC9EE", 2.6), ("D1", "#F5B08C", 2.4), ("D2", "#9FC9EE", 2.6), ("D3", "#2E3570", 1.7), ("D4", "#2E3570", 1.7))


# ------------------------------------------------------------ cámara por tomas (corte seco)
def W(n): return E[n]


TOMAS = []
def toma(f0, f1, mira, az, el, d30, bl, lente=60, mira2=None, az2=None, el2=None, d2=None, rapida=False):
    TOMAS.append(dict(f0=int(f0), f1=int(f1), m=Vector(mira), az=az, el=el, d=d30, l=lente, m2=Vector(mira2 or mira), az2=az if az2 is None else az2,
                      el2=el if el2 is None else el2, d2=d30 if d2 is None else d2, bl=bl, rap=rapida))


CARA = Vector((OX0, .25, 1.18))
toma(0, 62, CARA, 8, 6, 10, "D0", d2=4.2, rapida=True)                                            # empuje rápido al streamer
toma(62, W("negocio"), (OX0, -.3, 1.1), 34, 14, 10, "D0", az2=24, d2=9)
toma(W("negocio"), W("nijuegan"), (OX0, -.2, 1.6), -14, -4, 9, "D0", az2=-6, d2=8)              # contrapicado: lluvia de billetes
toma(W("nijuegan"), W("gta"), (OX0 + 2.6, -1.4, 1.1), 26, 8, 6.5, "D0", d2=5.6)                  # el que ni juega
toma(W("gta"), W("lanz"), (OX1, 0, 3.0), 18, 34, 34, "D1", az2=8, d2=30)
toma(W("lanz"), W("ocho"), (OX1 - 1.7, 1.0, 5.5), -24, 14, 16, "D1", az2=-14, d2=14)               # a ras de calle
toma(W("ocho"), W("ocho") + 60, (OX1, -3.6, 1.2), 0, 26, 16, "D1", d2=14)
toma(W("ocho") + 60, W("neg2"), (OX1 - 2, -3.0, .7), -28, 10, 9, "D1", mira2=(OX1 + 2.5, -3.0, .7), az2=-18)
toma(W("neg2"), W("directo"), (OX0, -.4, .8), 6, 52, 22, "D0", az2=12, d2=19)
toma(W("directo"), W("sesenta"), (OX0, -.1, 1.15), -30, 10, 7.5, "D0", az2=-24, d2=6.8)
toma(W("sesenta"), W("locuras"), (OX0, .6, 1.7), 4, 2, 8, "D0", d2=6.8)                         # brinca + vistas
toma(W("locuras"), W("espect"), CARA + Vector((0, 0, .15)), -6, 4, 3.4, "D0", az2=6, d2=3.0)
toma(W("espect"), W("publico"), (OX0, -1.2, 1.2), 18, 20, 20, "D0", az2=10, d2=18)
toma(W("publico"), W("pero"), (OX0, -1.0, 1.2), -6, 8, 6.2, "D0", az2=6, d2=5.6)                 # desde atrás del público
toma(W("pero"), W("pero") + 70, (OX2 - .6, -.6, 1.4), 16, 24, 22, "D2", az2=8, d2=19)
toma(W("pero") + 70, W("recortan"), (OX2 - 2.6, -.3, 1.1), 30, 10, 6.4, "D2", az2=24, d2=5.8)
toma(W("recortan"), W("suben"), (OX2 + 1.5, 1.2, 2.3), 0, 4, 11, "D2", d2=9.6)
toma(W("suben"), W("viral"), (OX2, -2.4, 1.6), -18, 18, 17, "D2", az2=-6, d2=16)
toma(W("viral"), W("ojo"), (OX2, -3.6, 2.4), 10, -10, 12, "D2", d2=10.5)
toma(W("ojo"), W("dinero"), (OX2 + .2, -2.6, 1.3), -12, 12, 10.5, "D2", az2=-6, d2=9.6)
toma(W("dinero"), W("monet"), (OX2 + .2, -2.6, 1.3), 8, 22, 13, "D2", d2=12)
toma(W("monet"), W("patro"), (OX2 + 3.6, -2.0, 1.0), 28, 12, 7.5, "D2", d2=6.8)
toma(W("patro"), W("colab"), (OX2 - 5.0, -1.6, .9), 18, 12, 6.5, "D2", d2=5.8)
toma(W("colab"), W("fabrica"), (OX2 - 2.9, -5.0, 1.3), 10, 10, 6.0, "D2", d2=5.4)
toma(W("fabrica"), W("fab2"), (OX3, 1.0, 3.0), 14, 18, 34, "D3", az2=6, d2=30)
toma(W("fab2"), W("anos"), (OX3, -.6, 1.0), -40, 10, 9, "D3", mira2=(OX3 + 3, -.6, 1.0), az2=-30)
toma(W("anos"), W("chk"), (OX3, .6, 2.0), 0, 14, 14, "D3", d2=30)                                   # se aleja: «durante años»
toma(W("chk"), W("cierre"), (OX3, .8, 1.6), 8, 46, 32, "D3", az2=14, d2=33)
toma(W("cierre"), W("otros"), (OX4 - 2.2, .1, 1.0), -52, 12, 7, "D4", az2=-44, d2=6.3)
toma(W("otros"), W("lado"), (OX4 + 2.3, -.4, 1.2), 26, 10, 6.8, "D4", az2=20, d2=6.0)
toma(W("lado"), NF + 1, (OX4, -.2, 2.2), 0, 18, 14, "D4", el2=24, d2=36)                                     # se aleja: la ciudad de neón


def tomaen(f): return next((q for q in TOMAS if q["f0"] <= f < q["f1"]), TOMAS[-1])


def camara(f):
    t = tomaen(f)
    u = cub(rampa(f, t["f0"], 16)) if t["rap"] else seno(rampa(f, t["f0"], t["f1"] - t["f0"]))
    if t["f0"] == W("lado"): u = seno(rampa(f, t["f0"], 40))
    m = t["m"].lerp(t["m2"], u); az = lerp(t["az"], t["az2"], u); el = lerp(t["el"], t["el2"], u); d30 = lerp(t["d"], t["d2"], u); lente = t["l"]
    d = d30 * lente / 30; a, e = math.radians(az), math.radians(el)
    sac = Vector((math.sin(f * 1.9), 0, math.cos(f * 2.3))) * .02 * ((W("sesenta") <= f < W("sesenta") + 10) or (W("negocio") <= f < W("negocio") + 8))
    k.cam.location = m + d * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) + sac
    k.cam.rotation_euler = (m - k.cam.location).to_track_quat('-Z', 'Y').to_euler(); k.cam_d.lens = lente


# ------------------------------------------------------------ poses de esta escena
def sentar(A, x, y, rumbo=0.0, brazos=None, cab=(0, 0), z=0.0, brinco=0.0):
    pose(A, x, y, rumbo, brazos=brazos, cab=cab)
    s = A["s"]; A["root"].location = (x, y, -.395 * s + .02 + z + brinco)
    for sg, (hip, kn) in A["pi"].items(): hip.rotation_euler = (-math.pi / 2 + .05, 0, sg * .06); kn.rotation_euler = (math.pi / 2 - .05, 0, 0)


def boca(A, abierta):
    A["boca"].scale = (1.4 - .3 * abierta, .5, .45 + 1.2 * abierta)


JUEGA = {1: (.75, .18, .9), -1: (.75, .18, .9)}


def nube_bill(f, f0, cx, cy, cz, n0, n1, r0=.4, alto=3.2, dur=90, semilla=1):
    """Billetes que salen disparados de un punto y bajan girando. Función pura del cuadro."""
    rr = random.Random(semilla)
    for j in range(n0, n1):
        b = BILL[j]; d = (j * 3) % 11
        u = (f - f0 - d) / dur
        if u < 0 or u > 1: ver(b, False); continue
        ver(b, True); an = rr.uniform(0, 6.28); vel = rr.uniform(.7, 1.3); sp = rr.uniform(-1, 1)
        r = r0 + 2.4 * vel * cub(u); z = cz + alto * vel * math.sin(min(u * 1.4, 1) * math.pi * .55) - 1.6 * max(0, u - .55) ** 1.2
        b.location = (cx + r * math.cos(an + u * sp), cy + r * math.sin(an + u * sp), max(z, .05))
        b.rotation_euler = (u * 6 * sp, u * 4, an + u * 3 * sp)


def chispas(lista, f, f0, cx, cy, cz, alto=2.6, dur=70, semilla=3, radio=1.6):
    rr = random.Random(semilla)
    for j, o in enumerate(lista):
        u = (f - f0 - (j % 9) * 2) / dur
        if u < 0 or u > 1: o.hide_render = True; continue
        o.hide_render = False; an = rr.uniform(0, 6.28); v = rr.uniform(.6, 1.2)
        o.location = (cx + radio * v * cub(u) * math.cos(an), cy + radio * v * cub(u) * math.sin(an), cz + alto * v * cub(u))
        sc_ = .6 + .6 * math.sin(math.pi * min(u * 1.5, 1)); o.scale = (sc_,) * 3


FR = lambda f: f * .36


# ------------------------------------------------------------ actualizar (función pura del cuadro)
def update(f):
    camara(f); t = tomaen(f); bl = t["bl"]
    for nb, objs in TODOS.items():
        v = nb == bl
        for o in objs: o.hide_render = not v; o.hide_viewport = not v
    cie = next(c for c in CIELOS if c[0] == bl)
    WORLD.inputs[0].default_value = (*lin(cie[1]), 1); SOL.energy = cie[2]
    ver(FOCO, False)
    if bl == "D0":
        # ---- streamer
        celebra = W("sesenta") <= f < W("locuras") or W("negocio") <= f < W("nijuegan")
        g0 = W("sesenta") if f >= W("sesenta") else W("negocio")
        bri = .18 * abs(math.sin((f - g0) * .2)) if celebra else 0
        if celebra:
            sentar(STR, OX0, .38, 0, brazos={1: (2.5, -.75, .25), -1: (2.5, -.75, .25)}, cab=(0, -.15), brinco=bri)
        elif W("locuras") <= f < W("espect"):
            sentar(STR, OX0, .38, .08 * math.sin(f * .5), brazos={1: (1.2, 1.35, .35), -1: (1.2, 1.35, .35)}, cab=(.35 * math.sin(f * .55), -.1))
        else:
            sentar(STR, OX0, .38, 0, brazos=JUEGA, cab=(.06 * math.sin(f * .07), .05))
        boca(STR, (.9 if celebra or W("locuras") <= f < W("espect") else .15 + .1 * abs(math.sin(f * .6))))
        ver(CTRL, not celebra)
        # el que no juega: aparece en «ni siquiera»
        cl = W("nijuegan") <= f < W("gta")
        ver(CLI["root"], cl)
        if cl:
            e = pop(f, W("nijuegan"), 12)
            pose(CLI, OX0 + 2.5, -1.7, -.35, brazos={1: (.6, .25, 1.9), -1: (.15, .45, .3 + .3 * math.sin(f * .3))}, cab=(-.2, .2), z=.03)
            CLI["root"].scale = (max(e, .001) * CLI["s"],) * 3; boca(CLI, .2)
        # billetes
        for b in BILL: ver(b, False)
        if f < W("gta"):
            nube_bill(f, 6, OX0, -.6, 1.4, 0, 20, dur=95, semilla=5)
            nube_bill(f, W("negocio") - 4, OX0, -.6, 1.4, 20, 46, alto=3.8, dur=80, semilla=9)
        # vistas que explotan desde la pantalla grande
        chispas(VIEWS, f, W("sesenta") - 3, OX0, 3.2, 2.8, alto=3.0, dur=80, radio=2.6)
        crec = clamp((f - W("directo")) / max(W("locuras") - W("directo"), 1)) if f >= W("directo") else .25
        for j, b_ in enumerate(BAR): b_.scale = (1, 1, 1 + 6 * crec * (.4 + .6 * ((j * 5) % 7) / 6))
        for j, b_ in enumerate(BAR): b_.location.z = -.9 + .1 * (b_.scale.z - 1)
        VIVO.hide_render = (f // 12) % 2 == 1
        # espectáculo: foco y público
        es = W("espect") <= f < W("pero")
        ver(FOCO, es); FOCO.scale = (1, 1, max(clamp((f - W("espect")) / 6), .001)) if es else (1, 1, 1)
        for j, m_ in enumerate(PUB):
            vis = f >= W("espect") + (j % 7) * 2 and f < W("pero")
            ver(m_, vis)
            if vis:
                e = pop(f, W("espect") + (j % 7) * 2, 10); m_.scale = (max(e, .001) * .85,) * 3
                m_.location.z = .12 * abs(math.sin(f * .35 + j)) * (f >= W("publico"))
    elif bl == "D1":
        for j, A in enumerate(AUT):
            x = OX1 - 9 + ((f * (.09 + .03 * j) + j * 6) % 18)
            A["root"].location = (x if j != 1 else 2 * OX1 - x, -1.0 + .9 * (j == 1), 0); A["root"].rotation_euler = (0, 0, 0 if j != 1 else math.pi)
        a = f * .012; HELI.location = (OX1 + 4.5 * math.cos(a), -1.0 + 3.0 * math.sin(a), 9.5 + .3 * math.sin(f * .05)); HELI.rotation_euler = (.08, 0, a + math.pi)
        ROTOR.rotation_euler = (0, 0, f * .9)
        on = f >= W("lanz")
        bpy.data.objects["pr_valla_v"].data.materials[0].node_tree.nodes["Emission"].inputs[1].default_value = 2.4 if on else .4
        VVIVO.hide_render = not on or (f // 12) % 2 == 1
        crec = clamp((f - W("ocho")) / 90)
        for j, b_ in enumerate(VBAR): b_.scale = (1, 1, 1 + 7 * crec * (.4 + .6 * ((j * 5) % 7) / 6)); b_.location.z = -1.0 + .1 * (b_.scale.z - 1)
        for j, m_ in enumerate(GENTE):
            f0 = W("ocho") + (j // 16) * 7 + (j % 16)
            vis = f >= f0; ver(m_, vis)
            if vis:
                e = pop(f, f0, 10); m_.scale = (max(e, .001) * .62,) * 3; m_.location.z = .06 * abs(math.sin(f * .3 + j * .7)) * (f >= W("vivo"))
    elif bl == "D2":
        # el que recorta, en su escritorio
        if f < W("colab"): sentar(CL2, OX2 - 2.6, .48, 0, brazos={1: (.8, .15, .85 + .08 * math.sin(f * .9)), -1: (.8, .15, .85 + .08 * math.sin(f * .9 + 1))}, cab=(.0, .15))
        boca(CL2, .15)
        cort = f >= W("recortan")
        LASER.hide_render = not (W("recortan") <= f < W("recortan") + 30)
        LASER.location.x = lerp(-1.9, 1.9, rampa(f, W("recortan"), 26))
        for j, v in enumerate(VERT):
            if not cort: ver(v, False); continue
            ver(v, True); f0 = W("recortan") + 14 + j * 6
            sale = cub(rampa(f, f0, 14)); vuela = seno(rampa(f, W("suben") + j * 5, 26))
            p0 = Vector((OX2 + 1.5 + (j - 1) * 1.2, 1.6 - .2 - .8 * sale, 2.4)); p1 = PED[j].location + Vector((0, 0, 1.55))
            p = p0.lerp(p1, vuela) + Vector((0, 0, 1.6 * math.sin(math.pi * vuela)))
            v.location = p; v.rotation_euler = (0, 0, 6.283 * vuela)
            esc = max(sale, .001) * (1 + 1.2 * cub(rampa(f, W("viral"), 18)) * (j == 1) * (f < W("ojo")))
            v.scale = (esc,) * 3
        # torre de vistas (viral) y pila de dinero
        h = cub(rampa(f, W("viral") + 8, 50))
        for j, o in enumerate(TORRE_V):
            n = int(h * len(TORRE_V)); vis = j < n and f >= W("viral")
            o.hide_render = not vis; o.location = (OX2 + .55 + .25 * (j % 2), -2.2, .1 + .18 * j * (f < W("ojo")) + (.18 * j) * (f >= W("ojo")))
            if f >= W("ojo"): o.location = (OX2 - .9 + .25 * (j % 2), -2.0, .1 + .18 * j)
        for j, b_ in enumerate(PILA_D):
            n = 2 + int(14 * cub(rampa(f, W("dinero") + 6, W("fabrica") - W("dinero") - 20)))
            vis = f >= W("ojo") and j < n; ver(b_, vis)
            b_.location = (OX2 + 1.3, -2.0, .04 + .075 * j); b_.rotation_euler = (0, 0, .3 * math.sin(j * 1.7)); b_.scale = (2.6, 2.6, 2.6)
        # monetización: monedas que salen de la máquina
        for j, m_ in enumerate(MONEDAS):
            u = ((f - W("monet") - j * 5) % 40) / 40; act = W("monet") <= f < W("fabrica") and f - W("monet") >= j * 5
            m_.hide_render = not act
            if act: m_.location = (lerp(OX2 + 4.6, OX2 + 1.4, u), lerp(-1.8, -2.0, u), .9 + 1.2 * math.sin(math.pi * u)); m_.rotation_euler = (u * 9, 0, 0)
        # patrocinio: el regalo se abre
        TAPA.location.z = .8 + 1.2 * cub(rampa(f, W("patro") + 6, 14)); TAPA.rotation_euler = (0, .6 * cub(rampa(f, W("patro") + 6, 14)), 0)
        # colaboración: llega una socia y chocan las manos con el que recorta (de pie)
        so = f >= W("colab"); ver(SOCIA["root"], so)
        if so:
            x = lerp(OX2 - 7.5, OX2 - 3.35, seno(rampa(f, W("colab"), 26))); ch = f >= W("colab") + 24
            pose(SOCIA, x, -5.0, math.pi / 2, FR(f), .5 * (not ch), brazos={-1: (2.5, .1, .25)} if ch else None)
            pose(CL2, OX2 - 2.3, -5.0, -math.pi / 2, brazos={1: (2.5, .1, .25)} if ch else None, cab=(0, -.05)); boca(CL2, .6 if ch else .15)
    elif bl == "D3":
        for j, p in enumerate(PROD):
            u = ((f * .025 + j / len(PROD)) % 1.0)
            p.location = (OX3 - 5.2 + 10.4 * u, -.6, 1.15); p.rotation_euler = (0, 0, 0); p.scale = (min(1, u * 8, (1 - u) * 8),) * 3
        for j, o in enumerate(HUMO):
            c = CHIM[j % 2].location; u = ((f * .012 + j / len(HUMO)) % 1.0)
            o.location = (c.x + .8 * math.sin(u * 5 + j), c.y + .3 * math.cos(u * 4 + j), 6.6 + 7 * u); o.scale = ((1 - u) * 1.4 + .2,) * 3
    else:
        sentar(JUG, OX4 - 2.2, .1, 0, brazos=JUEGA, cab=(.05 * math.sin(f * .08), .08), z=.08)
        boca(JUG, .2 + .5 * abs(math.sin(f * .2)))
        sentar(ED, OX4 + 2.3, .18, 0, brazos={1: (.8, .15, .85 + .08 * math.sin(f * .9)), -1: (.8, .15, .85 + .08 * math.sin(f * .9 + 1))}, cab=(0, .12))
        boca(ED, .15)
        chispas(VIEWS4, f, W("otros") + 6, OX4 + 2.3, -1.1, 1.6, alto=1.8, dur=60, radio=1.2)


# ============================================================ chequeo / camcheck / render
if OPT.get("chequeo") == "1":
    aa = lambda p: (lambda o: o.name.startswith(p))
    gente = ["ST", "CL", "C2", "SO", "JG", "ED"]
    grupos = {g: aa(g + "_") for g in gente}; grupos.update(pr=aa("pr_"), sl=aa("sl_"))
    pares = [(g, "sl") for g in gente] + [("SO", "pr"), ("CL", "pr")]
    k.chequeo(NF, update, grupos, pares, int(OPT.get("muestras", 40)), PROY / "choques.json", [])
elif OPT.get("camcheck"):
    malos = {}
    for f in range(0, NF, 2):
        sc.frame_set(f); update(f); bpy.context.view_layer.update(); c = k.cam.matrix_world.translation
        for o in sc.objects:
            if o.type in ('MESH', 'CURVE') and not o.hide_render and not o.name.startswith(("sky", "nube", "sol_disco", "pr_foco", "pr_heli_haz")):
                bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
                if all(min(v[i] for v in bb) - .15 <= c[i] <= max(v[i] for v in bb) + .15 for i in range(3)): malos.setdefault(o.name, []).append(f)
    print("CAMARA DENTRO:", len(malos)); [print(" ", n, v[:8]) for n, v in malos.items()]
else:
    k.render(NF, SAL, update)
