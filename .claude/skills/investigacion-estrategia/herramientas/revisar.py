#!/usr/bin/env python3
"""Revisa un informe de la skill investigacion-estrategia antes de entregarlo.

Uso:
    python3 revisar.py <informe.md> [--hoy AAAA-MM-DD]

Sale con 0 si el informe está LISTO (puede traer avisos) y con 1 si NO SE ENTREGA.
Con 2, si no se pudo leer. Solo usa la biblioteca estándar de Python.

Qué revisa (la plantilla es ../plantilla.md y las reglas, ../SKILL.md):
- El nombre del archivo, el título con «?» y los datos de arriba (fecha de hoy, tipo, nivel, cuándo revisar de nuevo).
- Que estén todas las secciones de la plantilla y que no quede ningún hueco por llenar.
- La tabla de fuentes: nivel, si abrió, la fecha del dato y la fecha de consulta, que debe ser la del informe (un día de margen).
- Que la respuesta y las recomendaciones se sostengan en fuentes de hoy, no solo en el repo.
- Las citas [F#]: que existan en la tabla, que ninguna cite una fuente que no abrió y que cada cifra lleve la suya,
  en la misma frase o en la misma celda.
- Cada recomendación con todos sus campos, una fecha para revisarla y una confianza que sus fuentes sostienen
  (un «confirmado» pide una página oficial abierta completa y no vieja, o un dato propio).
- Que no haya datos personales, claves ni ids de Drive, Metricool o del canal.
"""

import datetime as dt
import os
import re
import sys
import unicodedata

NIVELES = ['oficial-especifica', 'oficial-general', 'propio', 'repo', 'guia', 'prensa', 'terceros', 'foro']
SIN_ENLACE = ['propio', 'repo']
ABRIO = {'si': 'si', 'sí': 'si', 'fragmento': 'fragmento', 'solo fragmento': 'fragmento', 'no abrio': 'no abrio', '—': '—', '-': '—', '–': '—'}

SECCIONES = [
    'respuesta en 5 lineas', 'recomendaciones', 'que dejar de hacer', 'por que importa para cobrar',
    'que ya sabemos (en el repo)', 'hipotesis', 'lo que encontramos', 'escalera hasta cobrar',
    'como se comprueba', 'riesgos', 'lo que sigue sin confirmar', 'que decide la junta', 'fuentes', 'como se hizo',
]
OPCIONALES = ['que dejar de hacer', 'escalera hasta cobrar']
DATOS = ['pidio', 'hizo', 'fecha', 'tipo', 'revisar de nuevo', 'nivel de la respuesta']
CAMPOS_REC = ['por que', 'acerca el cobro', 'costo', 'quien y cuando', 'se mide con', 'funciona si',
              'se revisa el', 'confianza', 'decide', 'cambiaria']
CONFIANZA = ['confirmado', 'probable', 'sin confirmar']
PASOS_ESCALERA = ['numeros', 'cuenta', 'papeles', 'reglas del contenido', 'revision', 'pago minimo',
                  'choque con rockstar', 'que lo puede bloquear']
# Secciones donde cada cifra necesita su cita (las recomendaciones se revisan campo por campo).
CON_CIFRAS = ['respuesta en 5 lineas', 'lo que encontramos', 'que dejar de hacer', 'escalera hasta cobrar', 'riesgos']

MESES = r'(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)'
CITA = re.compile(r'\[(F\d+(?:\s*[,;]\s*F\d+)*)\]')
CUENTA = re.compile(r'\[cuenta\]', re.I)
ISO = re.compile(r'(?<![\d-])(\d{4})-(\d{2})-(\d{2})(?![\d-])')
PERIODO = re.compile(r'(?<![\d-])(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?(?![\d-])')
ITEM = re.compile(r'^\s*(?:[-*+]|\d+[.)])\s+')
CAMPO = re.compile(r'^\s*[-*+]\s+(?:\*\*)?([^:*\n]+?)(?::(?:\*\*)?|\*\*:)\s*(.*)$')
DATO = re.compile(r'^\s*[-*+]\s+\*\*([^*:]+?)(?::\*\*|\*\*:)\s*(.*)$')

PRIVADO = [
    (re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'), 'un correo'),
    (re.compile(r'\b[A-ZÑ&]{3,4}\d{6}[A-Z\d]{3}\b'), 'algo con forma de RFC'),
    (re.compile(r'\b[A-Z][AEIOUX][A-Z]{2}\d{6}[HM][A-Z]{5}[A-Z\d]\d\b'), 'algo con forma de CURP'),
    (re.compile(r'(?<!\d)(?:\d{4}[ -]){3}\d{4}(?!\d)'), 'algo con forma de tarjeta'),
    (re.compile(r'(?<!\d)\d{3}[ -]?\d{3}[ -]?\d{11}[ -]?\d(?!\d)'), 'algo con forma de CLABE'),
    (re.compile(r'(?:drive|docs|script)(?:\.usercontent)?\.google\.com/', re.I), 'un enlace de Drive, Docs o Apps Script (lleva su id)'),
    (re.compile(r'(?<![\w-])(?:1[A-Za-z0-9_-]{32}|0B[A-Za-z0-9_-]{26})(?![\w-])'), 'algo con forma de id de Drive'),
    (re.compile(r'\b(?:blog|brand|user)[ _-]?id\b\W{0,5}\d{3,}', re.I), 'un id de Metricool'),
    (re.compile(r'app\.metricool\.com/\S*\d{4,}', re.I), 'un enlace de Metricool con id'),
    (re.compile(r'\bUC[0-9A-Za-z_-]{22}\b'), 'el id de un canal de YouTube'),
    (re.compile(r'\b(?:sk|pk)-[A-Za-z0-9_-]{16,}'), 'algo con forma de clave'),
    (re.compile(r'\bgh[pousr]_[A-Za-z0-9]{20,}'), 'algo con forma de token de GitHub'),
    (re.compile(r'\bbearer\s+[A-Za-z0-9._~+/-]{16,}', re.I), 'un token'),
    (re.compile(r'\bAIza[0-9A-Za-z_-]{30,}'), 'algo con forma de clave de Google'),
    (re.compile(r'vercel_blob_rw_\w+', re.I), 'el token de Blob'),
    (re.compile(r'(?:password|contrase(?:ñ|n)a)\s*[:=]\s*\S{6,}', re.I), 'una contraseña'),
    (re.compile(r'(?:clave|token|secreto|api[ _-]?key)\s*[:=]\s*(?=\S*\d)(?=\S*[A-Za-z])\S{8,}', re.I), 'una clave o un token'),
    (re.compile(r'\b(?:marca|brand|blog)\D{0,12}\d{6,}|metricool[^\d\n]{0,30}\d{6,}', re.I), 'un id de Metricool'),
    (re.compile(r'\b(?:clave|contrase(?:ñ|n)a|password|token)\b[^:=\n]{0,25}\bes\s+(?:la\s+|el\s+)?(?=\S*\d)(?=\S*[A-Za-z])\S{8,}', re.I), 'una contraseña o una clave'),
]
# Un número de 12 a 17 dígitos pegados (fuera de un enlace) tiene forma de id de Facebook, Drive o Metricool.
LARGO = re.compile(r'(?<!\d)(?<!\d[,.])\d{12,17}(?!\d|[,.]\d)')
TELEFONO = re.compile(r'(?<!\d)(?<!\d[,.])(?:\+?52[\s-]?)?(?:\(\d{2}\)\s?|\d{2}[\s.-]?)\d{4}[\s.-]?\d{4}(?!\d|[,.]\d)')


def norm(s):
    s = unicodedata.normalize('NFD', str(s).lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', s).strip()


def hoy_mexico():
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo('America/Mexico_City')).date()
    except Exception:  # sin tzdata: México ya no cambia de horario, es UTC-6 todo el año
        return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).date()


def fecha_iso(texto):
    m = ISO.search(texto or '')
    if not m or not 2000 <= int(m.group(1)) <= 2100:
        return None
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def periodos(texto):
    """Fechas de una celda («2026-12-05», «2026-11», «2025», un periodo) como (inicio, fin)."""
    out = []
    for m in PERIODO.finditer(texto):
        a, mes, dia = int(m.group(1)), m.group(2), m.group(3)
        try:
            if dia:
                d = dt.date(a, int(mes), int(dia))
                out.append((d, d))
            elif mes:
                ini = dt.date(a, int(mes), 1)
                sig = dt.date(a + (int(mes) == 12), int(mes) % 12 + 1, 1)
                out.append((ini, sig - dt.timedelta(days=1)))
            else:
                out.append((dt.date(a, 1, 1), dt.date(a, 12, 31)))
        except ValueError:
            return None
    return out


def sin_comentarios(texto):
    """Quita los comentarios <!-- --> de la plantilla sin mover los números de línea."""
    return re.sub(r'<!--.*?-->', lambda m: '\n' * m.group(0).count('\n'), texto, flags=re.S)


def tiene_cifra(texto):
    t = re.sub(r'`[^`]*`', ' ', texto)
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r' \1 ', t)  # el texto de un enlace sí cuenta
    t = re.sub(r'https?://\S+', ' ', t)
    t = re.sub(r'\[[^\]]*\]', ' ', t)
    t = re.sub(r'\d{4}-\d{2}(?:-\d{2})?', ' ', t)
    t = re.sub(r'\b\d{1,2}(?:\s*(?:,|y|al|a|-)\s*\d{1,2})*\s+de\s+' + MESES + r'(?:\s+del?\s+\d{4})?', ' ', t, flags=re.I)
    t = re.sub(r'\b' + MESES + r'\s+(?:de\s+)?\d{4}', ' ', t, flags=re.I)
    t = re.sub(r'\b(?:junta|reuni[oó]n|lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\s+(?:del?\s+)?\d{1,2}\b(?!\s*(?:%|:))', ' ', t, flags=re.I)
    t = re.sub(r'\b(?:19|20)\d{2}\b(?!\s*(?:%|h\b|horas?|vistas|suscriptores|seguidores|pesos|d[oó]lares|usd|mxn|minutos?|min\b|segundos?|s\b|videos?|shorts|reels|veces|personas))', ' ', t, flags=re.I)
    t = re.sub(r'\b(?:9:16|16:9|4:5|1:1)\b', ' ', t)
    t = re.sub(r'\btr[aá]iler\s+\d\b', ' ', t, flags=re.I)
    t = ITEM.sub(' ', t, count=1)
    t = re.sub(r'\bGTA\s*(?:VI|IV|V|6|5|4)\b', ' ', t, flags=re.I)
    t = re.sub(r'\bPS\s?[45]\b', ' ', t, flags=re.I)
    t = re.sub(r'\b(?:decisi[oó]n(?:es)?|palancas?|pasos?|recomendaci[oó]n(?:es)?|reglas?|secci[oó]n|l[ií]neas?|ayudas?|semanas?|fase|niveles?)\s+\d+(?:\s*(?:,|y|a|o)\s*\d+)*', ' ', t, flags=re.I)
    t = re.sub(r'\bF\d+\b', ' ', t)
    return bool(re.search(r'\d', t) or re.search(
        r'\b(?:un|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|veinte|treinta|cuarenta|cincuenta|cien|quinientos|mil)\s+(?:mil|mill[oó]n(?:es)?)\b'
        r'|\bpor ciento\b|\bmil\s+(?:vistas|horas|suscriptores|seguidores|pesos|d[oó]lares)\b', t, re.I))


ABREV = re.compile(r'\b(?:p\.\s?ej\.|ej\.|vs\.|EE\.\s?UU\.|[ap]\.\s?m\.|aprox\.|n[uú]m\.|p[aá]g\.|etc\.)', re.I)


def trozos(texto):
    """Una fila de tabla se revisa celda por celda; un párrafo, frase por frase."""
    if texto.lstrip().startswith('|'):
        return celdas(texto)
    t = ITEM.sub('', texto, count=1)
    t = ABREV.sub(lambda m: m.group(0).replace('.', '').replace(' ', ''), t)
    return re.split(r'(?<=[.;!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡«])', t)


def cifras_sin_marca(texto, extra, repo=False):
    # repo: en «Contradice al repo», la frase que dice qué dice el repo ya lleva su `archivo:línea`.
    return [x for x in trozos(texto) if tiene_cifra(x) and not tiene_marca(x, extra)
            and not (repo and re.search(r'`[^`\s]+:\d+`', x))]


def citas(texto):
    out = []
    for m in CITA.finditer(texto):
        out += [x.strip() for x in re.split(r'[,;]', m.group(1))]
    return out


def tiene_marca(texto, extra=()):
    if CITA.search(texto) or 'sin confirmar' in norm(texto):
        return True
    if '(estimado)' in extra and re.search(r'\(estimad[oa]s?\)', texto):
        return True
    return any(x in texto for x in extra)


def solo_repo(texto, fuentes):
    ids = [x for x in citas(texto) if x in fuentes]
    return bool(ids) and all(fuentes[x]['nivel'] == 'repo' for x in ids)


def confirma(texto):
    """Si la frase dice que algo está confirmado (no «sin confirmar» ni «no está confirmado»)."""
    return bool(re.search(r'(?<!sin )(?<!no )(?<!no esta )confirmad', norm(texto)))


def sostiene_confirmado(ids, fuentes):
    # Una fuente marcada «viejo» ya no sostiene un «confirmado».
    return any(((fuentes[x]['nivel'].startswith('oficial') and fuentes[x]['abrio'] == 'si') or fuentes[x]['nivel'] == 'propio')
               and not fuentes[x].get('viejo') for x in ids if x in fuentes)


def celdas(linea):
    s = linea.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|') and not s.endswith('\\|'):
        s = s[:-1]
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', s)]


def es_separador(linea):
    return bool(re.fullmatch(r'\s*\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*', linea)) or bool(
        re.fullmatch(r'\s*\|(?:\s*:?-+:?\s*\|)+\s*', linea))


def elementos(lineas):
    """Agrupa las líneas de una sección en elementos: viñetas (con sus líneas de abajo), filas de tabla y párrafos."""
    out, actual = [], None
    for n, l in lineas:
        if not l.strip() or l.lstrip().startswith('#'):
            actual = None
            continue
        if l.lstrip().startswith('|'):
            if not es_separador(l):
                out.append([n, l])
            actual = None
        elif ITEM.match(l) or actual is None:
            actual = [n, l]
            out.append(actual)
        else:
            actual[1] += ' ' + l.strip()
    return [(n, t) for n, t in out]


def tablas(lineas):
    """Tablas de una sección: listas de filas (número de línea, celdas), sin el encabezado ni el separador."""
    out, actual, previa = [], None, None
    for n, l in lineas:
        if l.lstrip().startswith('|'):
            if es_separador(l):
                actual = []
                out.append(actual)
            elif actual is not None:
                actual.append((n, celdas(l)))
            previa = l
        else:
            actual = None
            previa = None
    return out


def revisar(ruta, hoy):
    errores, avisos = [], []
    try:
        with open(ruta, encoding='utf-8-sig') as f:
            crudo = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f'No se pudo leer {ruta}: {e}')
        return 2

    # Datos personales: en el texto tal cual, comentarios incluidos.
    for n, l in enumerate(crudo.splitlines(), 1):
        for rx, que in PRIVADO:
            if rx.search(l):
                errores.append(f'línea {n}: hay {que}. Nunca va en el repo: escribe solo «listo» o «falta».')
        if LARGO.search(re.sub(r'(?:https?://)?(?:[\w-]+\.)+[a-z]{2,}/\S*', ' ', l, flags=re.I)):
            errores.append(f'línea {n}: hay un número largo con forma de id (Facebook, Drive o Metricool). Nunca va en el repo.')
        if TELEFONO.search(l):
            avisos.append(f'línea {n}: parece un teléfono. Si lo es, quítalo.')

    if crudo.count('<!--') != crudo.count('-->'):
        errores.append('hay un comentario «<!--» sin cerrar: todo lo de abajo no se ve en GitHub.')
    texto = sin_comentarios(crudo)
    lineas = texto.splitlines()

    # Nombre del archivo y título.
    nombre = os.path.basename(ruta)
    m_nombre = re.fullmatch(r'(\d{4}-\d{2}-\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md', nombre)
    if not m_nombre:
        errores.append(f'el archivo se llama «{nombre}»: debe ser AAAA-MM-DD-tema-corto.md, en minúsculas y con guiones.')
    if os.path.basename(os.path.dirname(os.path.abspath(ruta))) != 'investigacion':
        avisos.append('el informe no está en docs/investigacion/.')
    titulo = next(((i + 1, l) for i, l in enumerate(lineas) if l.strip()), (0, ''))
    if not re.match(r'^# (?!#)', titulo[1]):
        errores.append('la primera línea debe ser el título: «# La pregunta?».')
    elif not titulo[1].rstrip().rstrip('»').endswith('?'):
        errores.append(f'línea {titulo[0]}: el título es la pregunta y termina en «?».')

    # Secciones.
    secc, orden, datos_lineas, actual = {}, [], [], None
    for i, l in enumerate(lineas, 1):
        m = re.match(r'^## (?!#)(.+?)\s*$', l)
        if m:
            actual = norm(m.group(1))
            if actual in secc:
                errores.append(f'línea {i}: la sección «{m.group(1)}» está dos veces.')
            secc.setdefault(actual, [])
            orden.append(actual)
            continue
        if actual is None:
            datos_lineas.append((i, l))
        else:
            secc[actual].append((i, l))
    for s in SECCIONES:
        if s not in secc and s not in OPCIONALES:
            errores.append(f'falta la sección «## {s}» (copia los títulos de plantilla.md tal cual).')
    for s in orden:
        if s not in SECCIONES:
            avisos.append(f'la sección «{s}» no está en la plantilla.')
    en_plantilla = [s for s in orden if s in SECCIONES]
    if en_plantilla != sorted(en_plantilla, key=SECCIONES.index):
        avisos.append('las secciones no van en el orden de la plantilla.')
    for s in SECCIONES:
        if s in secc and not any(l.strip() for _, l in secc[s]):
            errores.append(f'la sección «{s}» está vacía.')

    # Huecos de la plantilla.
    for i, l in enumerate(lineas, 1):
        sin_codigo = re.sub(r'`[^`]*`', ' ', l)
        if 'AAAA' in sin_codigo:
            errores.append(f'línea {i}: quedó «AAAA» de la plantilla.')
        for m in re.finditer(r'\[(?!F\d)(?!cuenta\])(?!…\])(?!\.\.\.\])([^\]\n]+)\](?!\()', sin_codigo):
            errores.append(f'línea {i}: quedó un hueco de la plantilla: «[{m.group(1)[:50]}]».')

    # Datos de arriba.
    datos = {}
    for i, l in datos_lineas:
        m = DATO.match(l)
        if m:
            datos[norm(m.group(1))] = (i, m.group(2).strip())
    for d in DATOS:
        if d not in datos or not datos[d][1]:
            errores.append(f'arriba falta «- **{d.capitalize()}:** …».')
    fecha = fecha_iso(datos.get('fecha', (0, ''))[1])
    if 'fecha' in datos and not fecha:
        errores.append(f'línea {datos["fecha"][0]}: la fecha va como AAAA-MM-DD y debe existir.')
    if fecha:
        if fecha > hoy + dt.timedelta(days=1):
            errores.append(f'la fecha del informe ({fecha}) es futura: hoy es {hoy} en la Ciudad de México.')
        if fecha < hoy - dt.timedelta(days=1):
            errores.append(f'la fecha del informe ({fecha}) no es la de hoy ({hoy} en la Ciudad de México): sácala con «TZ=America/Mexico_City date +%F» y vuelve a abrir las fuentes. Para revisar un informe viejo, usa --hoy {fecha}.')
        if m_nombre and m_nombre.group(1) != fecha.isoformat():
            errores.append(f'el nombre del archivo dice {m_nombre.group(1)} y la fecha dice {fecha}: deben ser iguales.')
    base = fecha or hoy
    revisar_de_nuevo = fecha_iso(datos.get('revisar de nuevo', (0, ''))[1])
    if 'revisar de nuevo' in datos:
        if not revisar_de_nuevo:
            errores.append('«Revisar de nuevo» lleva una fecha AAAA-MM-DD.')
        elif revisar_de_nuevo <= base:
            errores.append('«Revisar de nuevo» debe ser una fecha después de la del informe.')
        elif revisar_de_nuevo > base + dt.timedelta(days=90):
            avisos.append('«Revisar de nuevo» está a más de 90 días: las reglas de las redes cambian antes.')
    tipo = norm(datos.get('tipo', (0, ''))[1])
    if 'nivel de la respuesta' in datos and datos['nivel de la respuesta'][1]:
        if not any(norm(datos['nivel de la respuesta'][1]).startswith(x) for x in CONFIANZA):
            errores.append(f'línea {datos["nivel de la respuesta"][0]}: el nivel de la respuesta es confirmado, probable o sin confirmar.')

    # Fuentes.
    fuentes = {}
    sin_conf = ' '.join(l for _, l in secc.get('lo que sigue sin confirmar', []))
    filas = [f for t in tablas(secc.get('fuentes', [])) for f in t]
    for n, c in filas:
        if len(c) != 7:
            errores.append(f'línea {n}: la tabla de fuentes lleva 7 columnas (#, Nivel, Fuente, Abrió, Fecha del dato, Consultada, Qué dice); esta fila tiene {len(c)}.')
            continue
        fid, nivel, fuente, abrio, fdato, consultada, dice = c
        if not re.fullmatch(r'F\d+', fid):
            errores.append(f'línea {n}: el número de la fuente va como F1, F2…; dice «{fid}».')
            continue
        if fid in fuentes:
            errores.append(f'línea {n}: {fid} está dos veces en la tabla.')
        nv = norm(nivel).strip('`')
        ab = ABRIO.get(norm(abrio).strip('`'))
        fuentes[fid] = {'n': n, 'nivel': nv, 'abrio': ab, 'viejo': 'viejo' in norm(fdato)}
        if nv not in NIVELES:
            errores.append(f'línea {n}: {fid} tiene el nivel «{nivel}»; los que valen: {", ".join(NIVELES)} (con o sin acento).')
        if ab is None:
            errores.append(f'línea {n}: {fid}: en «Abrió» va sí, fragmento, no abrió o —.')
        elif ab == '—' and nv not in SIN_ENLACE:
            errores.append(f'línea {n}: {fid}: «—» en «Abrió» solo va en datos propios o del repo.')
        if nv not in SIN_ENLACE and not re.search(r'https?://', fuente):
            errores.append(f'línea {n}: {fid}: la fuente lleva el enlace completo.')
        if nv == 'repo' and '`' not in fuente:
            errores.append(f'línea {n}: {fid}: una fuente del repo lleva el archivo entre comillas invertidas, con su línea.')
        if not dice.strip():
            errores.append(f'línea {n}: {fid}: falta «Qué dice».')
        fd = norm(fdato)
        if fd.startswith('sin fecha'):
            if nv == 'propio':
                errores.append(f'línea {n}: {fid} es un dato propio: lleva su periodo (ej. «2026-12-05 a 2026-12-13») o el día de la captura.')
            elif nv == 'repo':
                errores.append(f'línea {n}: {fid} es del repo: lleva la fecha que trae el dato, o la del commit (git log -1 --format=%cs -- archivo).')
            elif nv in ('guia', 'prensa', 'terceros', 'foro') and not re.search(r'\b' + fid + r'\b', sin_conf):
                avisos.append(f'línea {n}: {fid} es de {nv} y no trae fecha: busca una con fecha o dilo en «Lo que sigue sin confirmar».')
        else:
            p = periodos(fdato)
            if not p:
                errores.append(f'línea {n}: {fid}: «Fecha del dato» va como AAAA-MM-DD, AAAA-MM, AAAA, un periodo o «sin fecha».')
            else:
                fin = max(x[1] for x in p)
                ini = min(x[0] for x in p)
                viejo = fin < base - dt.timedelta(days=365) and 'viejo' not in fd and 'vigente' not in fd and ab != 'no abrio'
                if viejo and nv.startswith('oficial'):
                    avisos.append(f'línea {n}: {fid} es oficial pero de {fdato}: si sigue en vigor, escribe «vigente» en «Fecha del dato»; si no, «viejo».')
                elif viejo:
                    errores.append(f'línea {n}: {fid} es de hace más de un año ({fdato}). Busca una más nueva o márcala «viejo».')
                if nv == 'propio' and fin < base - dt.timedelta(days=7):
                    avisos.append(f'línea {n}: {fid} es un dato propio de hace más de 7 días ({fdato}): pide una captura nueva.')
                if len(p) == 1 and re.fullmatch(r'\D*\d{4}\D*', fdato) and ini < base - dt.timedelta(days=365) and fin >= base - dt.timedelta(days=365) and 'viejo' not in fd and 'vigente' not in fd and ab != 'no abrio':
                    avisos.append(f'línea {n}: {fid} solo trae el año ({fdato}): si el dato es de antes del {base - dt.timedelta(days=365)}, márcalo «viejo».')
                if ini > base:
                    avisos.append(f'línea {n}: {fid} trae una fecha futura ({fdato}). Si es cuando entra en vigor, dilo en «Qué dice».')
        fc = fecha_iso(consultada)
        if not fc or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', consultada.strip().strip('`')):
            errores.append(f'línea {n}: {fid}: «Consultada» es la fecha en que la abriste, como AAAA-MM-DD.')
        else:
            if abs((fc - base).days) > 1:
                errores.append(f'línea {n}: {fid} se consultó el {fc}, y el informe es del {base}: no es de esta investigación. Vuelve a abrirla hoy.')
            if fc > hoy + dt.timedelta(days=1):
                errores.append(f'línea {n}: {fid} dice que se consultó en el futuro ({fc}).')
    if len(fuentes) < 2:
        errores.append('la tabla de fuentes tiene menos de 2 fuentes.')
    web = [f for f in fuentes.values() if f['nivel'] not in SIN_ENLACE and f['abrio'] in ('si', 'fragmento')]
    if fuentes and not web:
        errores.append('ninguna fuente es de la web: siempre se busca en fuentes de hoy.')
    elif web and not any(f['abrio'] == 'si' for f in web):
        avisos.append('ninguna fuente de la web abrió completa: nada puede quedar «confirmado» salvo con datos propios.')

    # Citas en todo el informe, fuera de la tabla de fuentes.
    fuera = [(i, l) for s in orden if s not in ('fuentes',) for i, l in secc[s]] + list(datos_lineas)
    citadas = set()
    for i, l in fuera:
        for fid in citas(l):
            citadas.add(fid)
            if fid not in fuentes:
                errores.append(f'línea {i}: cita {fid}, que no está en la tabla de fuentes.')
    for i, l in [(i, l) for s in orden if s not in ('fuentes', 'como se hizo') for i, l in secc[s]]:
        for fid in citas(l):
            if fid in fuentes and fuentes[fid]['abrio'] == 'no abrio':
                errores.append(f'línea {i}: cita {fid}, que no abrió. Una fuente que no abrió no sostiene nada.')
    for fid, f in fuentes.items():
        if fid not in citadas and f['abrio'] != 'no abrio':
            avisos.append(f'línea {f["n"]}: {fid} no se cita en ninguna parte.')

    importa = [l for s in ('respuesta en 5 lineas', 'lo que encontramos', 'recomendaciones') for _, l in secc.get(s, [])]
    if web and not any(x in fuentes and fuentes[x] in web for l in importa for x in citas(l)):
        errores.append('ninguna fuente de la web de hoy se cita en la Respuesta, en Lo que encontramos ni en las Recomendaciones.')
    REPO_MSG = 'solo cita al repo; el repo no es fuente de hoy. Búscala hoy o pásala a «Qué ya sabemos» y a «Lo que sigue sin confirmar».'

    def terceros(n, t):
        if any(fuentes.get(x, {}).get('nivel') == 'terceros' for x in citas(t)) and 'terceros' not in norm(t):
            avisos.append(f'línea {n}: cita una fuente de terceros: marca la cifra como «(terceros)».')

    # Cada cifra lleva su cita.
    for s in CON_CIFRAS:
        for n, t in elementos(secc.get(s, [])):
            if CUENTA.search(t) and not CITA.search(t):
                errores.append(f'línea {n}: [cuenta] va con las fuentes de sus números, ej. [cuenta][F1][F3].')
            terceros(n, t)
            m = DATO.match(t)
            for x in cifras_sin_marca(t, ('(estimado)', '(meta)'), repo=bool(m and norm(m.group(1)) == 'contradice al repo')):
                errores.append(f'línea {n}: hay una cifra sin cita: «{x.strip()[:90]}». Ponle [F#], [cuenta][F#], (estimado), (meta) o «sin confirmar» en esa misma frase o celda.')

    # Respuesta en 5 líneas.
    resp = [e for e in elementos(secc.get('respuesta en 5 lineas', [])) if ITEM.match(e[1])]
    if 'respuesta en 5 lineas' in secc and not resp:
        errores.append('«Respuesta en 5 líneas» va en una lista numerada.')
    if len(resp) > 5:
        errores.append(f'«Respuesta en 5 líneas» tiene {len(resp)} líneas: son 5 como máximo.')
    for n, t in resp:
        if confirma(t) and not sostiene_confirmado(citas(t), fuentes):
            errores.append(f'línea {n}: dice «confirmado», pero no cita una página oficial abierta completa ni un dato propio.')
        if tiene_cifra(t) and solo_repo(t, fuentes) and 'sin confirmar' not in norm(t):
            errores.append(f'línea {n}: {REPO_MSG}')

    # Recomendaciones.
    bloques, b = [], None
    for n, l in secc.get('recomendaciones', []):
        if re.match(r'^\d+[.)]\s+', l):
            b = {'n': n, 'titulo': re.sub(r'^\d+[.)]\s+', '', l).strip(), 'campos': {}, 'ultimo': None, 'sangria': 0}
            bloques.append(b)
        elif b is not None:
            m = CAMPO.match(l)
            if m and norm(m.group(1)) in CAMPOS_REC:
                k = norm(m.group(1))
                if k in b['campos']:
                    errores.append(f'línea {n}: la recomendación {len(bloques)} tiene «{m.group(1)}» dos veces.')
                b['campos'][k] = [n, m.group(2).strip()]
                b['ultimo'] = k
                b['sangria'] = len(l) - len(l.lstrip())
            elif l.strip() and b['ultimo'] and (not ITEM.match(l) or len(l) - len(l.lstrip()) > b['sangria']):
                b['campos'][b['ultimo']][1] += ' ' + l.strip()
            elif l.strip() and ITEM.match(l):
                avisos.append(f'línea {n}: en la recomendación {len(bloques)} hay una viñeta que no es de la plantilla.')
                b['ultimo'] = None
    if 'recomendaciones' in secc and not bloques:
        errores.append('no hay recomendaciones: van numeradas («1. **Qué hacer.**») con sus campos abajo.')
    if len(bloques) > 7:
        avisos.append(f'hay {len(bloques)} recomendaciones: con 7 basta. Quédate con las que mueven un paso de la escalera.')
    for k, b in enumerate(bloques, 1):
        c = b['campos']
        if tiene_cifra(b['titulo']) and not tiene_marca(b['titulo'], ('(estimado)', '(meta)')):
            errores.append(f'línea {b["n"]}: el título de la recomendación {k} tiene una cifra sin cita: ponle [F#], (estimado), (meta) o «sin confirmar».')
        for campo in c:
            terceros(c[campo][0], c[campo][1])
        faltan = [x for x in CAMPOS_REC if x not in c or not c[x][1].strip()]
        if faltan:
            errores.append(f'línea {b["n"]}: a la recomendación {k} le falta: {", ".join(faltan)}.')
        if 'por que' in c and not CITA.search(c['por que'][1]):
            errores.append(f'línea {c["por que"][0]}: el «Por qué» de la recomendación {k} lleva su cita [F#].')
        elif 'por que' in c and solo_repo(c['por que'][1], fuentes):
            errores.append(f'línea {c["por que"][0]}: el «Por qué» de la recomendación {k} {REPO_MSG}')
        if 'acerca el cobro' in c:
            t = c['acerca el cobro'][1]
            if tiene_cifra(t) and solo_repo(t, fuentes) and 'sin confirmar' not in norm(t):
                errores.append(f'línea {c["acerca el cobro"][0]}: «Acerca el cobro» de la recomendación {k} {REPO_MSG}')
        for campo, extra in (('acerca el cobro', ('(estimado)',)), ('costo', ('(estimado)',)), ('funciona si', ('(meta)',))):
            if campo in c:
                n, t = c[campo]
                if CUENTA.search(t) and not CITA.search(t):
                    errores.append(f'línea {n}: [cuenta] va con las fuentes de sus números, ej. [cuenta][F1][F3].')
                if cifras_sin_marca(t, extra):
                    errores.append(f'línea {n}: «{campo}» de la recomendación {k} tiene una cifra sin cita: ponle [F#], [cuenta][F#] o {" o ".join(extra)}.')
        if 'se revisa el' in c:
            f = fecha_iso(c['se revisa el'][1])
            if not f:
                errores.append(f'línea {c["se revisa el"][0]}: «Se revisa el» lleva una fecha AAAA-MM-DD.')
            elif f < base:
                errores.append(f'línea {c["se revisa el"][0]}: la recomendación {k} se revisaría antes de la fecha del informe.')
        conf = None
        if 'confianza' in c:
            v = norm(c['confianza'][1])
            conf = next((x for x in CONFIANZA if v.startswith(x)), None)
            if not conf:
                errores.append(f'línea {c["confianza"][0]}: la confianza es confirmado, probable o sin confirmar.')
        if 'quien y cuando' in c and re.search(r'\b(?:emiliano|fernando|hugo)\b', norm(c['quien y cuando'][1])):
            errores.append(f'línea {c["quien y cuando"][0]}: en «Quién y cuándo» va el papel del tablero o «el dueño de la cuenta», no una persona: las tareas se escogen.')
        if conf == 'confirmado' and 'por que' in c:
            if not sostiene_confirmado(citas(c['por que'][1]), fuentes):
                errores.append(f'línea {c["confianza"][0]}: la recomendación {k} dice «confirmado», pero su «Por qué» no cita una página oficial abierta completa ni un dato propio.')
        if 'decide' in c and not re.search(r'junta|dato', norm(c['decide'][1])):
            errores.append(f'línea {c["decide"][0]}: «Decide» dice junta o es un dato.')

    # Lo que encontramos: cada subpregunta con respuesta, nivel y si contradice al repo.
    subs, s = [], None
    for n, l in secc.get('lo que encontramos', []):
        if l.startswith('### '):
            s = {'n': n, 'campos': {}, 'ultimo': None}
            subs.append(s)
        elif s is not None:
            m = DATO.match(l)
            if m:
                s['ultimo'] = norm(m.group(1))
                s['campos'][s['ultimo']] = [n, m.group(2).strip()]
            elif l.strip() and s['ultimo'] and not ITEM.match(l):
                s['campos'][s['ultimo']][1] += ' ' + l.strip()
            else:
                s['ultimo'] = None
    if 'lo que encontramos' in secc and not subs:
        errores.append('«Lo que encontramos» lleva un «### » por cada subpregunta.')
    for s in subs:
        c = s['campos']
        for k in ('respuesta', 'nivel', 'contradice al repo'):
            if k not in c or not c[k][1]:
                errores.append(f'línea {s["n"]}: a la subpregunta le falta «{k}».')
        if 'respuesta' in c and c['respuesta'][1] and not tiene_marca(c['respuesta'][1]):
            errores.append(f'línea {c["respuesta"][0]}: la respuesta lleva su cita [F#] o dice «sin confirmar».')
        if 'nivel' in c and c['nivel'][1] and not any(norm(c['nivel'][1]).startswith(x) for x in CONFIANZA):
            errores.append(f'línea {c["nivel"][0]}: el nivel es confirmado, probable o sin confirmar.')
        if 'respuesta' in c and solo_repo(c['respuesta'][1], fuentes) and 'sin confirmar' not in norm(c['respuesta'][1]):
            errores.append(f'línea {c["respuesta"][0]}: la respuesta {REPO_MSG}')
        if 'nivel' in c and norm(c['nivel'][1]).startswith('confirmado') and not sostiene_confirmado(citas(c.get('respuesta', [0, ''])[1] + ' ' + c['nivel'][1]), fuentes):
            errores.append(f'línea {c["nivel"][0]}: la subpregunta dice «confirmado», pero su respuesta no cita una página oficial abierta completa ni un dato propio. Un fragmento, una guía o un foro dan «probable».')

    # Escalera hasta cobrar.
    if 'requisito' in tipo and 'escalera hasta cobrar' not in secc:
        errores.append('el tipo es requisito de cobro: falta «## Escalera hasta cobrar».')
    if 'escalera hasta cobrar' in secc and not any(tablas(secc['escalera hasta cobrar'])):
        errores.append('«Escalera hasta cobrar» lleva una tabla por red con sus 8 pasos (cópiala de plantilla.md).')
    for t in tablas(secc.get('escalera hasta cobrar', [])):
        hay = [norm(c[0]).strip('*` ') for _, c in t if c]
        faltan = [p for p in PASOS_ESCALERA if not any(h.startswith(p) for h in hay)]
        if faltan:
            errores.append(f'línea {t[0][0] if t else 0}: a la escalera le faltan los pasos: {", ".join(faltan)}.')

    # Qué ya sabemos: con archivo y línea.
    for n, t in elementos(secc.get('que ya sabemos (en el repo)', [])):
        if '`' not in t:
            avisos.append(f'línea {n}: en «Qué ya sabemos» cada punto lleva su archivo y su línea entre comillas invertidas.')

    # Cómo se hizo.
    hizo = {norm(m.group(1)): m.group(2) for _, l in secc.get('como se hizo', [])
            for m in [DATO.match(l)] if m}
    for k in ('busquedas', 'no abrio', 'herramientas', 'verificacion'):
        if not hizo.get(k, '').strip():
            errores.append(f'en «Cómo se hizo» falta «{k}».')
    if any(f['abrio'] == 'no abrio' for f in fuentes.values()) and norm(hizo.get('no abrio', '')).startswith('nada'):
        avisos.append('hay fuentes que no abrieron, pero «No abrió» dice «nada».')

    # Resultado.
    print(f'Revisión de {ruta} (hoy: {hoy}, Ciudad de México)')
    if errores:
        print('NO SE ENTREGA. Arregla esto:')
        for e in dict.fromkeys(errores):
            print('- ' + e)
    else:
        print(f'LISTO. {len(fuentes)} fuentes, {len(citadas)} citadas, {len(bloques)} recomendaciones.')
    if avisos:
        print('Avisos (no frenan, pero revísalos):')
        for a in dict.fromkeys(avisos):
            print('- ' + a)
    return 1 if errores else 0


def main(argv):
    args = list(argv[1:])
    hoy = hoy_mexico()
    if '--hoy' in args:
        i = args.index('--hoy')
        try:
            hoy = dt.date.fromisoformat(args[i + 1])
        except (IndexError, ValueError):
            print('Uso: python3 revisar.py <informe.md> [--hoy AAAA-MM-DD]')
            return 2
        del args[i:i + 2]
    if len(args) != 1:
        print('Uso: python3 revisar.py <informe.md> [--hoy AAAA-MM-DD]')
        return 2
    return revisar(args[0], hoy)


if __name__ == '__main__':
    sys.exit(main(sys.argv))
