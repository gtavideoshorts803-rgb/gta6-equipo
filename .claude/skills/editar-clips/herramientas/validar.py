#!/usr/bin/env python3
"""Revisa una publicación antes de programarla en Metricool. Si falla, no se programa.

Uso: validar.py <post.json>
Sale con 0 si todo está bien y con 1 si hay algún error. Los avisos no detienen.

post.json lleva dos partes:
- "post": lo mismo que se le va a mandar a createScheduledPost (text, providers, publicationDate,
  draft, autoPublish, instagramData, tiktokData, youtubeData, facebookData…).
- "meta": lo que el post no dice solo.
    fecha         "AAAA-MM-DD", día de publicación (hora de Ciudad de México).
    hora          "HH:MM".
    duracion_s    duración del video final, en segundos.
    voz           "kokoro" (o cualquier voz de IA), "humana" o "juego" (solo el audio del juego).
    spoiler       true si muestra la historia (misiones, cinemáticas, personajes de la historia).
    modo          "borrador" (por omisión) o "solo": "solo" solo cuando el dueño lo aprobó por escrito.
    ya_programados  lista de fechas ("AAAA-MM-DD…") de lo que ya está programado o publicado
                  en la marca (de getScheduledPosts), para que salga un post por día.

Las reglas salen de CLAUDE.md, CONTEXTO.md y docs/monetizacion.md (14 de diciembre de 2026).
"""
import json, re, sys, unicodedata
from datetime import date

AVISO = "AVISO DE SPOILER"
HORA = "20:00"
# Del 12 de diciembre al 2 de enero, jueves y sábado: versión de más de 1 minuto (TikTok paga desde 61 s).
LARGO_DESDE, LARGO_HASTA, LARGO_DIAS = "2026-12-12", "2027-01-02", (3, 5)   # date.weekday(): jueves 3, sábado 5
LARGO_MIN, LARGO_MAX = 61, 75
CORTO_MIN, CORTO_MAX = 30, 40

# Palabras que dicen que el video es de la historia: piden el aviso al inicio.
HISTORIA = ["mision", "empantanado", "cinematica", "lori", "brian", "trama", "historia principal",
            "capitulo", "final del juego", "jefe final"]
# Material de otras cuentas: nunca, aunque lleve crédito.
AJENO = [r"v[ií]a\s*@", r"im[aá]genes?\s+(de|v[ií]a)\b", r"cr[eé]ditos?\s*(a|:)", r"cortes[ií]a\s+de",
         r"clip\s+de\s*@", r"video\s+de\s*@", r"fuente\s*:\s*@", r"\bcr\s*:\s*@"]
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
    historia = [w for w in HISTORIA if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", tp + " " + tit)]
    if meta.get("spoiler") or historia:
        if not texto.lstrip().upper().startswith(AVISO):
            motivo = "es de la historia" if meta.get("spoiler") else f"menciona: {', '.join(historia)}"
            errores.append(f"El texto no empieza con «{AVISO}» y {motivo}. Si no es de la historia, quita esas palabras.")
        if "youtube" in redes and not titulo.lstrip().upper().startswith(AVISO):
            errores.append(f"El título de YouTube no empieza con «{AVISO}».")

    # 2. Nada de otras cuentas.
    for r in AJENO:
        m = re.search(r, texto + " " + titulo, re.I)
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
    if not voz:
        errores.append("Falta meta.voz: «kokoro», «humana» o «juego».")
    elif voz not in ("humana", "juego"):
        if "instagram" in redes and (post.get("instagramData") or {}).get("isAiGenerated") is not True:
            errores.append("Instagram: falta isAiGenerated: true.")
        if "tiktok" in redes and (post.get("tiktokData") or {}).get("isAigc") is not True:
            errores.append("TikTok: falta isAigc: true.")
        if "youtube" in redes and yt.get("isAiGeneratedContent") is not True:
            errores.append("YouTube: falta isAiGeneratedContent: true.")
        if IA_TEXTO not in tp:
            errores.append("El texto no dice «Voz generada con IA» (Facebook no tiene casilla; va en el texto).")

    # 5. Duración según el día.
    try:
        f = date.fromisoformat(str(meta.get("fecha"))[:10])
    except ValueError:
        f = None
        errores.append("Falta meta.fecha (AAAA-MM-DD).")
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

    # 6. Hora y un post por día.
    if (meta.get("hora") or "") != HORA:
        errores.append(f"La hora es «{meta.get('hora')}»: los clips salen a las {HORA} (8 p. m.).")
    if f and any(str(x)[:10] == f.isoformat() for x in meta.get("ya_programados") or []):
        errores.append(f"Ya hay otro post el {f.isoformat()}: va un post por día como máximo.")

    # 7. Título y hashtags.
    if "youtube" in redes:
        if not titulo.strip():
            errores.append("Falta el título de YouTube.")
        elif len(titulo) > 100:
            errores.append(f"El título de YouTube tiene {len(titulo)} letras: 100 como máximo.")
    n = len(re.findall(r"#\w+", texto))
    if not 3 <= n <= 5:
        errores.append(f"Lleva {n} hashtags: van de 3 a 5.")

    # 8. Modo borrador: nada sale solo hasta que el dueño lo apruebe.
    modo = plano(meta.get("modo") or "borrador")
    if modo == "borrador" and not (post.get("draft") is True or post.get("autoPublish") is False):
        errores.append("Modo borrador: manda draft: true (o autoPublish: false) para que el dueño lo apruebe.")
    elif modo not in ("borrador", "solo"):
        errores.append("meta.modo es «borrador» o «solo».")

    # 9. TikTok sin música agregada (regla del canal).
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
