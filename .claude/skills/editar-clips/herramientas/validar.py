#!/usr/bin/env python3
"""Revisa una publicación antes de programarla en Metricool. Si falla, no se programa.

Uso: validar.py <post.json>
Sale con 0 si todo está bien y con 1 si hay algún error. Los avisos no detienen.

post.json lleva hasta tres partes:
- "post": el `info` que se le va a mandar a createScheduledPost (text, providers, publicationDate,
  draft, autoPublish, instagramData, tiktokData, youtubeData, facebookData…). La fecha y la hora
  que cuentan son las de post.publicationDate (dateTime y timezone): es lo que programa Metricool.
- "date": el `date` de createScheduledPost (AAAA-MM-DDTHH:MM:SS-06:00). Es obligatorio y debe decir lo mismo.
Se manda exactamente lo que se validó: info = el JSON de "post" y date = "date".
- "meta": lo que el post no dice solo.
    fecha, hora   opcionales: si vienen, deben ser iguales a las de publicationDate.
    duracion_s    duración del video final, en segundos.
    voz           "kokoro" (o cualquier voz de IA), "humana" o "juego" (solo el audio del juego).
    spoiler       true si muestra la historia, false si no. Es obligatorio cuando el texto dice
                  «misión» o «capítulo»: así alguien decide si es de la historia.
    ia_visual     true solo si alguna imagen del video la hizo una IA (con voz humana, así sí se declara).
    menciones_ok  lista de cuentas (@…) que sí se pueden nombrar (por ejemplo, la del propio canal).
    modo          "borrador" (por omisión) o "solo": "solo" solo cuando el dueño lo aprobó por escrito.
    ya_programados  lo que ya está programado en la marca (getScheduledPosts: solo da lo que todavía
                  no sale). Cada uno puede ser texto ("AAAA-MM-DDTHH:MM…") o el publicationDate
                  ({dateTime, timezone}) o el post entero. Va un clip por día, a las 8 p. m.
    clip          el id del clip. El agente solo programa el clip del día en su día ("d-AAAA-MM-DD").
                  El 3D va con "3d" y solo pasa en los días de FIESTAS. Lo demás no se programa
                  todavía: queda editado y se reporta (docs/monetizacion.md, decisión 17).

Las reglas salen de CLAUDE.md, CONTEXTO.md y docs/monetizacion.md (14 de diciembre de 2026).
"""
import json, re, sys, unicodedata
from datetime import date

AVISO = "AVISO DE SPOILER"
HORA = "20:00"
ZONA = "America/Mexico_City"
DESFASE = "-06:00"   # Ciudad de México no tiene horario de verano desde 2022
# Del 12 de diciembre al 2 de enero, jueves y sábado: versión de más de 1 minuto (TikTok paga desde 61 s).
LARGO_DESDE, LARGO_HASTA, LARGO_DIAS = "2026-12-12", "2027-01-02", (3, 5)   # date.weekday(): jueves 3, sábado 5
LARGO_MIN, LARGO_MAX = 61, 70   # el guion del agente; el corte de 61 a 75 de la tarea tiktok75 es otra cosa
CORTO_MIN, CORTO_MAX = 30, 40
# Miércoles a sábado el equipo sube el clip del día (tarea «Publicar» de api/_plan.js, dias [3, 4, 5, 6]).
DIAS_CLIP = (2, 3, 4, 5)   # date.weekday()
# Días de fiesta sin clip del día: propuesta de docs/monetizacion.md (palanca 9). La decide la junta del 17.
FIESTAS = {"2026-12-24", "2026-12-25", "2026-12-26", "2026-12-31", "2027-01-01", "2027-01-02"}

# Sobre el texto sin acentos y en minúsculas.
# Dicen que el video es de la historia: piden el aviso al inicio.
HISTORIA = [r"misi(on|ones)\s+(de\s+la\s+historia|principal(es)?)", r"historia\s+principal", r"cinematicas?",
            r"empantanado", r"lori", r"brian", r"trama", r"final\s+del\s+juego", r"jefe\s+final"]
# Pueden ser de la historia o no: piden que meta.spoiler lo diga (true o false).
DUDA = [r"misi(on|ones)(?!\s+secundarias?)", r"capitulos?"]
NO_HISTORIA = [r"entre\s+mision\s+y\s+mision"]
# Material de otras cuentas: nunca, aunque lleve crédito. Cualquier @cuenta cuenta como crédito,
# salvo las de meta.menciones_ok.
MENCION = r"(?<![\w.@])@([a-z0-9_.-]{2,30})"
AJENO = [r"cortesia\s+de", r"\bvia\s*:", r"imagen(es)?\s+via\b", r"(^|[.!?\n]\s*)creditos?\s*:",
         r"creditos?\s+(a|al|para)\s", r"\bcr\s*:"]
# Personajes y marcas de otros (regla del dueño: nada de otras marcas en los títulos).
MARCAS = ["hulk", "marvel", "mario", "pennywise", "tortugas ninja", "spider-man", "spiderman", "batman",
          "superman", "pokemon", "disney", "minecraft", "fortnite", "free fire", "roblox"]
IA_TEXTO = "voz generada con ia"


def plano(s):
    s = unicodedata.normalize("NFD", s or "")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def revisar(d):
    errores, avisos = [], []
    post, meta = d.get("post") or {}, d.get("meta") or {}
    texto = post.get("text") or ""
    redes = [str(p.get("network", p) if isinstance(p, dict) else p).lower() for p in post.get("providers") or []]
    yt = post.get("youtubeData") or {}
    titulo = yt.get("title") or ""
    tp, tit = plano(texto), plano(titulo)

    if not redes:
        errores.append("No dice en qué redes sale (providers).")
    if not texto.strip():
        errores.append("El texto está vacío.")

    # 1. Spoiler: si es de la historia, el aviso va al inicio del texto y del título.
    todo = tp + " " + tit
    sin_excepciones = todo
    for r in NO_HISTORIA:
        sin_excepciones = re.sub(r, " ", sin_excepciones)
    historia = [m.group(0) for r in HISTORIA for m in [re.search(rf"(?<!\w){r}(?!\w)", todo)] if m]
    duda = [m.group(0) for r in DUDA for m in [re.search(rf"(?<!\w){r}(?!\w)", sin_excepciones)] if m]
    spoiler = meta.get("spoiler")
    if spoiler is not None and not isinstance(spoiler, bool):
        errores.append("meta.spoiler va en true o false.")
    if duda and spoiler is None and not historia:
        errores.append(f"El texto dice «{', '.join(duda)}»: pon meta.spoiler en true (es de la historia) o en false (no lo es).")
    if spoiler is True or historia:
        if not texto.lstrip().upper().startswith(AVISO):
            motivo = "es de la historia" if spoiler is True else f"menciona: {', '.join(historia)}"
            errores.append(f"El texto no empieza con «{AVISO}» y {motivo}. Si no es de la historia, quita esas palabras.")
        if "youtube" in redes and not titulo.lstrip().upper().startswith(AVISO):
            errores.append(f"El título de YouTube no empieza con «{AVISO}».")

    # 2. Nada de otras cuentas.
    permitidas = {plano(str(x)).lstrip("@") for x in meta.get("menciones_ok") or []}
    for cuenta in sorted(set(re.findall(MENCION, todo))):
        if cuenta.rstrip(".-") not in permitidas:
            errores.append(f"Nombra a @{cuenta}: parece material o crédito de otra cuenta. Solo tomas propias, "
                           "aunque lleven crédito (si es la cuenta del canal, ponla en meta.menciones_ok).")
    for r in AJENO:
        m = re.search(r, todo)
        if m:
            errores.append(f"Parece material de otra cuenta («{m.group(0)}»). Solo tomas propias, aunque lleven crédito.")

    # 3. Marcas y personajes de otros en el título (el de YouTube y la primera línea del texto,
    #    que es el título en TikTok, Instagram y Facebook). En el resto del texto sí se pueden nombrar.
    primera = plano(texto.strip().split("\n")[0])
    for w in MARCAS:
        if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", tit + " " + primera):
            errores.append(f"El título lleva el nombre de otra marca o personaje: «{w}».")

    # 4. IA declarada en las cuatro redes cuando la voz es de IA.
    voz = plano(meta.get("voz") or "")
    banderas = [(post.get("instagramData") or {}).get("isAiGenerated"), (post.get("tiktokData") or {}).get("isAigc"),
                yt.get("isAiGeneratedContent")]
    if not voz:
        errores.append("Falta meta.voz: «kokoro», «humana» o «juego».")
    elif voz in ("humana", "juego"):
        if IA_TEXTO in tp:
            errores.append("La voz no es de IA, pero el texto dice «Voz generada con IA»: quítalo.")
        if not meta.get("ia_visual") and any(b is True for b in banderas):
            errores.append("La voz no es de IA, pero el post marca las casillas de IA: quítalas "
                           "(si una imagen la hizo una IA, pon meta.ia_visual: true).")
    if voz and (voz not in ("humana", "juego") or meta.get("ia_visual")):
        if "instagram" in redes and (post.get("instagramData") or {}).get("isAiGenerated") is not True:
            errores.append("Instagram: falta isAiGenerated: true.")
        if "tiktok" in redes and (post.get("tiktokData") or {}).get("isAigc") is not True:
            errores.append("TikTok: falta isAigc: true.")
        if "youtube" in redes and yt.get("isAiGeneratedContent") is not True:
            errores.append("YouTube: falta isAiGeneratedContent: true.")
        if voz not in ("humana", "juego") and IA_TEXTO not in tp:
            errores.append("El texto no dice «Voz generada con IA» (Facebook no tiene casilla; va en el texto).")

    # 5. Fecha y hora: las que de verdad programa Metricool (publicationDate), en la zona de la marca.
    pd = post.get("publicationDate") or {}
    dt = str(pd.get("dateTime") or "") if isinstance(pd, dict) else ""
    f, hora = None, ""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?", dt):
        errores.append("Falta post.publicationDate.dateTime (AAAA-MM-DDTHH:MM:SS).")
    else:
        try:
            f = date.fromisoformat(dt[:10])
        except ValueError:
            errores.append(f"La fecha «{dt[:10]}» no existe.")
        hora = dt[11:16]
    if isinstance(pd, dict) and pd.get("timezone") != ZONA:
        errores.append(f"post.publicationDate.timezone es «{pd.get('timezone')}»: va «{ZONA}», la zona de la marca.")
    fuera = d.get("date")
    if fuera is None:
        errores.append("Falta \"date\" (el date de createScheduledPost, AAAA-MM-DDTHH:MM:SS-06:00).")
    elif dt:
        fuera = str(fuera)
        if fuera[:16] != dt[:16] or not fuera.endswith(DESFASE):
            errores.append(f"El date de createScheduledPost («{fuera}») no es el mismo que publicationDate ({dt[:16]}{DESFASE}).")
    if meta.get("fecha") and f and str(meta["fecha"])[:10] != f.isoformat():
        errores.append(f"meta.fecha ({meta['fecha']}) y publicationDate ({f.isoformat()}) no coinciden.")
    if meta.get("hora") and hora and meta["hora"] != hora:
        errores.append(f"meta.hora ({meta['hora']}) y publicationDate ({hora}) no coinciden.")

    # 6. Duración según el día.
    dur = meta.get("duracion_s")
    if not isinstance(dur, (int, float)):
        errores.append("Falta meta.duracion_s.")
    elif f:
        largo = LARGO_DESDE <= f.isoformat() <= LARGO_HASTA and f.weekday() in LARGO_DIAS
        if largo and dur < LARGO_MIN:
            errores.append(f"Dura {dur:.1f} s y hoy toca más de 1 minuto: {LARGO_MIN} s o más (60 justos no cuentan).")
        elif largo and dur > LARGO_MAX:
            avisos.append(f"Dura {dur:.1f} s: el plan pide de {LARGO_MIN} a {LARGO_MAX}.")
        elif not largo and not CORTO_MIN - 2 <= dur <= CORTO_MAX + 5:
            avisos.append(f"Dura {dur:.1f} s: el plan pide de {CORTO_MIN} a {CORTO_MAX} este día.")

    # 7. Hora y un clip por día (los cortos de las 2 p. m. no cuentan: son otra cosa).
    if hora and hora != HORA:
        errores.append(f"La hora es «{hora}»: los clips salen a las {HORA} (8 p. m.).")
    if f:
        for x in meta.get("ya_programados") or []:
            if isinstance(x, dict):
                x = (x.get("publicationDate") or {}).get("dateTime") if isinstance(x.get("publicationDate"), dict) \
                    else x.get("dateTime")
            if not isinstance(x, str) or not re.match(r"\d{4}-\d{2}-\d{2}", x):
                errores.append(f"No se entiende un elemento de meta.ya_programados ({x!r}): va su dateTime.")
                continue
            if x[:10] == f.isoformat():
                h = x[11:16]
                if not h or h == HORA:
                    errores.append(f"Ya hay otro clip el {f.isoformat()} a las {HORA}: va uno por día.")
                else:
                    avisos.append(f"Ese día ya sale otra cosa a las {h} (¿los cortos?). No cuenta como clip.")

    # 7b. Qué clip es: un día de miércoles a sábado es del clip del día; lo demás todavía no se programa.
    clip = meta.get("clip")
    if f:
        dia = f.isoformat()
        if not isinstance(clip, str) or not clip.strip():
            errores.append(f'Falta meta.clip (el id del clip; el del día es "d-{dia}").')
        elif clip == f"d-{dia}":
            if f.weekday() not in DIAS_CLIP:
                errores.append(f"{clip} no cae de miércoles a sábado: ese día no lleva clip (el domingo a las 8 sale el TikTok del largo). Queda editado y se reporta.")
        elif clip == "3d" and dia in FIESTAS:
            avisos.append(f"{dia} es de fiesta: el 3D sale solo si la junta aprobó las fiestas sin clip del día.")
        elif clip == "3d":
            errores.append(f"El 3D solo sale en los días de fiesta sin clip del día; el {dia} no es uno.")
        elif re.fullmatch(r"d-\d{4}-\d{2}-\d{2}", clip):
            errores.append(f"{clip} no es el clip de ese día ({dia}): un clip del día solo se programa en su día. Si ya pasó, queda editado y se reporta.")
        else:
            errores.append(f"«{clip}» no es el clip del día: todavía no se programa. Queda editado y se reporta (docs/monetizacion.md, decisión 17).")

    # 8. Título y hashtags.
    if "youtube" in redes:
        if not titulo.strip():
            errores.append("Falta el título de YouTube.")
        elif len(titulo) > 100:
            errores.append(f"El título de YouTube tiene {len(titulo)} letras: 100 como máximo.")
    n = len(re.findall(r"#\w+", texto))
    if not 3 <= n <= 5:
        errores.append(f"Lleva {n} hashtags: van de 3 a 5.")

    # 9. Modo borrador: nada sale solo hasta que el dueño lo apruebe.
    modo = plano(meta.get("modo") or "borrador")
    if modo == "borrador" and not (post.get("draft") is True or post.get("autoPublish") is False):
        errores.append("Modo borrador: manda draft: true (o autoPublish: false) para que el dueño lo apruebe.")
    elif modo not in ("borrador", "solo"):
        errores.append("meta.modo es «borrador» o «solo».")

    # 10. TikTok sin música agregada (regla del canal).
    if "tiktok" in redes and (post.get("tiktokData") or {}).get("autoAddMusic") is not False:
        errores.append("TikTok: falta autoAddMusic: false (sin música).")
    return errores, avisos


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as fh:
        errores, avisos = revisar(json.load(fh))
    for a in avisos:
        print("AVISO:", a)
    for e in errores:
        print("ERROR:", e)
    print("NO SE PROGRAMA" if errores else "LISTO PARA PROGRAMAR")
    sys.exit(1 if errores else 0)


if __name__ == "__main__":
    main()
