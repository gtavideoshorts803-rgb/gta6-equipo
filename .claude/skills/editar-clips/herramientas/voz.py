#!/usr/bin/env python3
"""Narración con Kokoro (voz por IA, licencia Apache 2.0) y el tiempo de cada palabra.

Uso: voz.py <carpeta de trabajo> [--sin-whisper]
     voz.py <carpeta de trabajo> --audio <grabación>   (voz humana en lugar de Kokoro)

Lee plan.json (frases, voz, velocidad, pronuncia, pausa) y deja:
- voz.wav: toda la narración en una sola toma, a 24 kHz.
- tiempos.json: cuándo empieza y termina cada frase y cada palabra (para los subtítulos).

Los tiempos salen de faster-whisper sobre la propia voz. Si no está, se reparten por sílabas.
Nunca regeneres una voz que ya salió bien: si voz.wav existe, borra el archivo a propósito.

Con --audio, la grabación (m4a, mp3, wav…) se convierte aparte (voz-grabacion.wav, sin el silencio
del inicio) y whisper encuentra cada palabra del guion. Si menos de 6 de cada 10 palabras coinciden,
para y no toca voz.wav ni tiempos.json: la grabación no sigue el guion. Solo si pasa, la grabación
queda como voz.wav. Con voz humana, el post no declara IA en la voz.
"""
import sys, os, re, argparse, difflib, subprocess, copy
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from comun import BASE, leer_json, guardar_json, normal, silabas

# Cómo lo dice Kokoro (el subtítulo muestra el texto original).
PRONUNCIA = {"Jason": "Yéison", "GTA": "ge te a", "Lucia": "Lucía", "NPC": "ene pe ce",
             "Vice City": "Vais Siti", "Leonida": "Leónida", "Ok": "okey"}


def palabras(texto):
    return [w for w in texto.split() if normal(w) or re.search(r"\d", w)]


def para_tts(texto, extra):
    tabla = dict(PRONUNCIA)
    tabla.update(extra or {})
    for k in sorted(tabla, key=len, reverse=True):
        texto = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", tabla[k], texto)
    return texto


def recortar(a, sr):
    nz = np.where(np.abs(a) > 0.01)[0]
    if not len(nz):
        return a
    return a[max(nz[0] - int(sr * 0.01), 0): nz[-1] + int(sr * 0.08)]


def reparto(frases, total):
    """Tiempos aproximados por sílabas sobre una sola grabación (antes de whisper)."""
    ws = [(fi, w) for fi, f in enumerate(frases) for w in palabras(f["texto"])]
    pesos = np.array([silabas(w) + 0.35 for _, w in ws], dtype=float)
    b = np.concatenate([[0], np.cumsum(pesos)]) / pesos.sum() * total
    tiempos = [{"texto": f["texto"], "palabras": []} for f in frases]
    for j, (fi, w) in enumerate(ws):
        tiempos[fi]["palabras"].append({"w": w, "ini": round(b[j], 3), "fin": round(b[j + 1], 3)})
    t = 0.0
    for fr in tiempos:   # una frase sin palabras ("...") no ocupa tiempo
        if fr["palabras"]:
            fr["ini"], fr["fin"] = fr["palabras"][0]["ini"], fr["palabras"][-1]["fin"]
        else:
            fr["ini"] = fr["fin"] = round(t, 3)
        t = fr["fin"]
    return tiempos


def con_kokoro(plan, frases, carpeta):
    voz = plan.get("voz", "em_alex")
    vel = float(plan.get("velocidad_voz", 1.08))
    pausa = min(0.8, float(plan.get("pausa", 0.22)))
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(BASE, "modelos", "kokoro-v1.0.onnx"), os.path.join(BASE, "modelos", "voices-v1.0.bin"))

    partes, tiempos, t, sr = [], [], 0.0, 24000
    for i, f in enumerate(frases):
        audio, sr = k.create(para_tts(f["texto"], plan.get("pronuncia")), voice=voz, speed=vel, lang="es")
        audio = recortar(np.asarray(audio, dtype=np.float32), sr)
        d = len(audio) / sr
        ws = palabras(f["texto"])
        pesos = np.array([silabas(w) + 0.35 for w in ws] or [1.0], dtype=float)
        bordes = np.concatenate([[0], np.cumsum(pesos)]) / pesos.sum() * d
        tiempos.append({"texto": f["texto"], "ini": round(t, 3), "fin": round(t + d, 3),
                        "palabras": [{"w": w, "ini": round(t + bordes[j], 3), "fin": round(t + bordes[j + 1], 3)}
                                     for j, w in enumerate(ws)]})
        partes.append(audio)
        t += d
        if i < len(frases) - 1:
            hueco = float(f.get("pausa_despues", pausa))
            partes.append(np.zeros(int(sr * hueco), dtype=np.float32))
            t += hueco
        print(f"{i:02d} {d:5.2f}s  {f['texto']}")

    y = np.concatenate(partes)
    ruta = os.path.join(carpeta, "voz.wav")
    sf.write(ruta, y, sr)
    return ruta, tiempos, len(y) / sr, sr, voz


def con_grabacion(audio, frases, carpeta):
    # se convierte aparte: voz.wav no cambia hasta que la grabación pasa la revisión
    ruta = os.path.join(carpeta, "voz-grabacion.wav")
    sr = 24000
    # mono a 24 kHz, sin el silencio del inicio (deja 50 ms) ni el del final
    filtro = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
              "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio, "-af", filtro, "-ac", "1", "-ar", str(sr), ruta],
                   check=True)
    total = len(sf.read(ruta)[0]) / sr
    if total < 1:
        os.remove(ruta)
        raise SystemExit("La grabación quedó vacía: revisa el archivo.")
    print(f"grabación {total:.2f}s  {os.path.basename(audio)}")
    return ruta, reparto(frases, total), total, sr, "humana"


TASA = 0.2   # segundos por sílaba, más o menos, al hablar normal


def dura(ps):
    """Cuánto tarda en decirse una lista de palabras, aproximado."""
    return sum(silabas(p["w"]) + 0.35 for p in ps) * TASA


def alinear(ruta, frases, tiempos, ventana=True, total=None):
    """Pone el tiempo de cada palabra con faster-whisper. Regresa cuántas palabras coincidieron."""
    from faster_whisper import WhisperModel
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    # el nombre completo: "base" a secas abre una carpeta "base" si existe donde se corre
    m = WhisperModel("Systran/faster-whisper-base", device="cpu", compute_type="int8")
    # solo frases con palabras: un "..." en el prompt puede desviar toda la transcripción
    segs, _ = m.transcribe(ruta, language="es", word_timestamps=True, beam_size=1,
                           initial_prompt=" ".join(f["texto"] for f in frases if palabras(f["texto"]))[:800])
    oidas = [(normal(w.word), w.start, w.end) for s in segs for w in (s.words or []) if normal(w.word)]
    nuestras = [(fi, wi, normal(p["w"])) for fi, fr in enumerate(tiempos) for wi, p in enumerate(fr["palabras"])]
    sm = difflib.SequenceMatcher(a=[n for _, _, n in nuestras], b=[o[0] for o in oidas], autojunk=False)
    casadas, mudas = 0, []
    for bl in sm.get_matching_blocks():
        for j in range(bl.size):
            fi, wi, _ = nuestras[bl.a + j]
            _, ini, fin = oidas[bl.b + j]
            fr = tiempos[fi]
            if not ventana or fr["ini"] - 0.3 <= ini <= fr["fin"] + 0.3:
                fr["palabras"][wi]["ini"], fr["palabras"][wi]["fin"] = round(ini, 3), round(fin, 3)
                fr["palabras"][wi]["oida"] = True
                casadas += 1
    if not ventana:
        # Con una sola grabación, cada frase empieza en su primera palabra oída y acaba en la última.
        # Si whisper no oyó las primeras (o las últimas), se les deja su tiempo normal antes (o después),
        # sin chocar con la frase anterior ni con la siguiente palabra oída.
        prev_fin = 0.0
        for n, fr in enumerate(tiempos):
            ps = fr["palabras"]
            oid = [k for k, p in enumerate(ps) if p.get("oida")]
            sig = next((p["ini"] for f2 in tiempos[n + 1:] for p in f2["palabras"] if p.get("oida")), total)
            if oid:
                a, z = oid[0], oid[-1]
                fr["ini"] = max(prev_fin, ps[0]["ini"] if a == 0 else ps[a]["ini"] - dura(ps[:a]))
                if sig is None:
                    sig = ps[z]["fin"] + dura(ps[z + 1:])
                fr["fin"] = ps[z]["fin"] if z == len(ps) - 1 else max(ps[z]["fin"], min(sig, ps[z]["fin"] + dura(ps[z + 1:])))
            else:   # nada oído: queda el reparto, entre la frase anterior y la siguiente palabra oída
                if ps:
                    mudas.append(fr["texto"])
                fr["ini"] = max(fr["ini"], prev_fin)
                fr["fin"] = max(fr["ini"], min(fr["fin"], sig) if sig is not None else fr["fin"])
            prev_fin = fr["fin"]
    # las palabras que whisper no oyó se reparten entre sus vecinas que sí
    for fr in tiempos:
        ps = fr["palabras"]
        i = 0
        while i < len(ps):
            if ps[i].get("oida"):
                i += 1
                continue
            j = i
            while j < len(ps) and not ps[j].get("oida"):
                j += 1
            t0 = ps[i - 1]["fin"] if i > 0 else fr["ini"]
            t1 = ps[j]["ini"] if j < len(ps) else fr["fin"]
            pesos = np.array([silabas(p["w"]) + 0.35 for p in ps[i:j]], dtype=float)
            b = t0 + np.concatenate([[0], np.cumsum(pesos)]) / pesos.sum() * max(t1 - t0, 0.05 * (j - i))
            for k, p in enumerate(ps[i:j]):
                p["ini"], p["fin"] = round(b[k], 3), round(b[k + 1], 3)
            i = j
        for p in ps:
            p.pop("oida", None)
    # deja los tiempos en orden dentro de cada frase
    for fr in tiempos:
        prev = fr["ini"]
        for p in fr["palabras"]:
            p["ini"] = round(max(p["ini"], prev), 3)
            p["fin"] = round(max(p["fin"], p["ini"] + 0.05), 3)
            prev = p["ini"]
        if fr["palabras"]:
            fr["fin"] = round(max(fr["fin"], fr["palabras"][-1]["fin"]), 3)
    return casadas, len(nuestras), mudas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--sin-whisper", action="store_true")
    ap.add_argument("--audio", help="grabación de voz humana que reemplaza a Kokoro")
    a = ap.parse_args()
    plan = leer_json(os.path.join(a.carpeta, "plan.json"))
    frases = plan["frases"]

    if a.audio and a.sin_whisper:
        raise SystemExit("Con --audio hace falta whisper: quita --sin-whisper.")
    if not any(palabras(f["texto"]) for f in frases):
        raise SystemExit("plan.json no tiene ninguna frase con palabras.")

    if a.audio:
        ruta, tiempos, total, sr, voz = con_grabacion(a.audio, frases, a.carpeta)
    else:
        ruta, tiempos, total, sr, voz = con_kokoro(plan, frases, a.carpeta)

    metodo = "silabas"
    if not a.sin_whisper:
        respaldo = copy.deepcopy(tiempos)
        try:
            casadas, n, mudas = alinear(ruta, frases, tiempos, ventana=not a.audio, total=total)
            metodo = f"whisper ({casadas} de {n} palabras)"
            if a.audio and casadas < 0.6 * n:
                raise SystemExit(f"La grabación no sigue el guion: solo coinciden {casadas} de {n} palabras. "
                                 "Pide que la lean otra vez o corrige las frases de plan.json. "
                                 "voz.wav y tiempos.json no cambiaron.")
            if a.audio and mudas:
                raise SystemExit("No se oye en la grabación: " + " / ".join(f"«{t}»" for t in mudas) +
                                 ". Quita esas frases de plan.json (o pide que las lean) y vuelve a correrlo. "
                                 "voz.wav y tiempos.json no cambiaron.")
        except SystemExit:
            if a.audio and os.path.exists(ruta):
                os.remove(ruta)
            raise
        except Exception as e:  # sin whisper, se queda el reparto por sílabas
            if a.audio:
                os.remove(ruta)
                raise SystemExit(f"whisper no corrió y con voz humana hace falta: {e}")
            tiempos = respaldo
            print("whisper no corrió:", e)

    if a.audio:   # pasó la revisión: ahora sí, la grabación es la voz
        final = os.path.join(a.carpeta, "voz.wav")
        os.replace(ruta, final)
        ruta = final

    guardar_json(os.path.join(a.carpeta, "tiempos.json"),
                 {"dur": round(total, 3), "sr": sr, "voz": voz, "metodo": metodo, "frases": tiempos})
    print(f"voz.wav {total:.2f}s · tiempos por {metodo}")


if __name__ == "__main__":
    main()
