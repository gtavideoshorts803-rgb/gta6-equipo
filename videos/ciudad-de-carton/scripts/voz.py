#!/usr/bin/env python3
"""Voz por escena con Kokoro y el tiempo de cada palabra con Whisper local.

Uso (desde videos/ciudad-de-carton):
  npm run guion
  $MAQUETA_PY -I scripts/voz.py [--velocidad 1.0] [--rehacer]

Lee src/data/guion.json y deja:
- public/audio/voz/escena-XX.wav (24 kHz, mono)
- src/data/tiempos.json: duración de cada escena (voz + aire), cuándo se dice cada palabra
  y cuándo sale cada palabra del subtítulo.

Si existe public/audio/voz.mp3 (voz propia), la usa: la transcribe con Whisper y la parte por escenas.
Si existe public/audio/eleven/escena-XX.mp3 (voz de ElevenLabs de esa escena), la usa en lugar de Kokoro.
La duración de cada escena sale de la voz; nunca se fija a mano.
Si el total pasa de 120 s, sube la velocidad hasta 1.08 como máximo.
"""
import argparse, difflib, json, math, os, re, subprocess, sys, unicodedata

import numpy as np
import soundfile as sf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
SR = 24000


def normal(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def silabas(w):
    return max(1, len(re.findall(r"[aeiouáéíóúü]+", w.lower())))


def recortar(a):
    nz = np.where(np.abs(a) > 0.004)[0]
    if not len(nz):
        return a
    return a[max(nz[0] - int(SR * 0.10), 0): nz[-1] + int(SR * 0.15)]


def repartir(ps, t0, t1):
    """Reparte [t0, t1] entre palabras según sus sílabas."""
    pesos = np.array([silabas(p) + 0.35 for p in ps], dtype=float)
    b = t0 + np.concatenate([[0], np.cumsum(pesos)]) / pesos.sum() * max(t1 - t0, 0.05 * len(ps))
    return [(round(b[i], 3), round(b[i + 1], 3)) for i in range(len(ps))]


def tiempos_whisper(modelo, ruta, palabras, dur):
    """Tiempo (ini, fin) de cada palabra dicha, casándola con lo que oye Whisper."""
    pcm = subprocess.run([os.environ.get("FFMPEG", "ffmpeg"), "-loglevel", "error", "-i", ruta, "-f", "f32le",
                          "-ac", "1", "-ar", "16000", "-"], check=True, capture_output=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    nuestras = [normal(p) for p in palabras]

    def oir(prompt):
        segs, _ = modelo.transcribe(audio, language="es", word_timestamps=True, beam_size=5, initial_prompt=prompt)
        o = [(normal(w.word), w.start, w.end) for s in segs for w in (s.words or []) if normal(w.word)]
        sm = difflib.SequenceMatcher(a=nuestras, b=[x[0] for x in o], autojunk=False)
        return o, sm, sum(b.size for b in sm.get_matching_blocks())

    # Con el guion como pista casi siempre oye mejor; si no, se queda la que case más palabras.
    oidas, sm, _ = max((oir(" ".join(palabras)), oir(None)), key=lambda r: r[2])
    t = [None] * len(palabras)
    for bl in sm.get_matching_blocks():
        for j in range(bl.size):
            _, ini, fin = oidas[bl.b + j]
            t[bl.a + j] = (round(ini, 3), round(fin, 3))
    casadas = sum(x is not None for x in t)
    i = 0
    while i < len(t):  # lo que no oyó se reparte entre sus vecinas
        if t[i] is not None:
            i += 1
            continue
        j = i
        while j < len(t) and t[j] is None:
            j += 1
        t0 = t[i - 1][1] if i > 0 else 0.1
        t1 = t[j][0] if j < len(t) else dur - 0.1
        t[i:j] = repartir(palabras[i:j], t0, t1)
        i = j
    prev = 0.0
    for k in range(len(t)):  # en orden
        ini = max(t[k][0], prev)
        t[k] = (round(ini, 3), round(max(t[k][1], ini + 0.06), 3))
        prev = ini
    return t, casadas


def partir_voz_propia(modelo, ruta, g, carpeta):
    """Transcribe la voz propia completa y la corta por escenas en escena-XX-propia.wav."""
    wav = os.path.join(carpeta, "voz-propia.wav")
    subprocess.run([os.environ.get("FFMPEG", "ffmpeg"), "-y", "-loglevel", "error", "-i", ruta,
                    "-ar", str(SR), "-ac", "1", wav], check=True)
    y, _ = sf.read(wav, dtype="float32")
    todas, cuantas = [], []
    for e in g["escenas"]:
        ws = [w for p in e["piezas"] for w in p["voz"]]
        todas += ws
        cuantas.append(len(ws))
    t, casadas = tiempos_whisper(modelo, wav, todas, len(y) / SR)
    print(f"voz propia: whisper casó {casadas}/{len(todas)} palabras")
    i = 0
    for n, e in enumerate(g["escenas"]):
        ini = t[i][0]
        fin = t[i + cuantas[n] - 1][1]
        sig = t[i + cuantas[n]][0] if n + 1 < len(g["escenas"]) else len(y) / SR
        a0 = max(0, int((ini - 0.10) * SR))
        a1 = min(len(y), int(min(fin + 0.15, (fin + sig) / 2) * SR))
        sf.write(os.path.join(carpeta, f"escena-{e['id']:02d}-propia.wav"), y[a0:a1], SR, subtype="PCM_16")
        i += cuantas[n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--velocidad", type=float, default=None)
    ap.add_argument("--rehacer", action="store_true", help="vuelve a generar la voz aunque ya exista")
    ap.add_argument("--velocidad-propia", type=float, default=1.0,
                    help="velocidad de la voz propia o de ElevenLabs (Kokoro usa --velocidad)")
    a = ap.parse_args()

    g = json.load(open(os.path.join(RAIZ, "src/data/guion.json")))
    cfg = g["voz"]
    vel = a.velocidad or float(cfg.get("velocidad", 1.0))
    aire = int(cfg.get("aireCuadros", 8))
    pausa = float(cfg.get("pausaFrases", 0.4))
    carpeta = os.path.join(RAIZ, "public/audio/voz")
    os.makedirs(carpeta, exist_ok=True)

    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
    from faster_whisper import WhisperModel
    modelo = WhisperModel("small", device="cpu", compute_type="int8")

    propia = os.path.join(RAIZ, "public/audio/voz.mp3")
    if os.path.exists(propia):
        partir_voz_propia(modelo, propia, g, carpeta)
        a.rehacer = True  # rehace escena-XX.wav desde los cortes de la voz propia
    # voz de ElevenLabs por escena: se recorta el silencio (con margen) y queda como voz propia de esa escena
    for e in g["escenas"]:
        mp3 = os.path.join(RAIZ, f"public/audio/eleven/escena-{e['id']:02d}.mp3")
        orig = os.path.join(carpeta, f"escena-{e['id']:02d}-propia.wav")
        if os.path.exists(mp3) and (not os.path.exists(orig) or os.path.getmtime(mp3) > os.path.getmtime(orig)):
            tmp = orig + ".tmp.wav"
            subprocess.run([os.environ.get("FFMPEG", "ffmpeg"), "-y", "-loglevel", "error", "-i", mp3,
                            "-ar", str(SR), "-ac", "1", tmp], check=True)
            y, _ = sf.read(tmp, dtype="float32")
            os.remove(tmp)
            sf.write(orig, recortar(y), SR, subtype="PCM_16")
            print(f"escena {e['id']}: voz de ElevenLabs")

    def generar(v):
        """Deja escena-XX.wav a la velocidad v (Kokoro o, con voz propia, ffmpeg atempo)."""
        k = None
        durs = []
        for e in g["escenas"]:
            ruta = os.path.join(carpeta, f"escena-{e['id']:02d}.wav")
            orig = os.path.join(carpeta, f"escena-{e['id']:02d}-propia.wav")
            if os.path.exists(orig):
                if a.rehacer or not os.path.exists(ruta) or os.path.getmtime(orig) > os.path.getmtime(ruta):
                    vp = a.velocidad_propia
                    subprocess.run([os.environ.get("FFMPEG", "ffmpeg"), "-y", "-loglevel", "error", "-i", orig,
                                    "-af", f"atempo={vp}", "-ar", str(SR), "-ac", "1", ruta], check=True)
            elif a.rehacer or not os.path.exists(ruta):
                if k is None:
                    from kokoro_onnx import Kokoro
                    k = Kokoro(os.path.join(os.environ["KOKORO"], "kokoro-v1.0.onnx"),
                               os.path.join(os.environ["KOKORO"], "voices-v1.0.bin"))
                # Frase por frase, con una pausa natural entre frases.
                # es-419: español latino (con «es» sale la «z» de España).
                frases = re.findall(r"[^.?!]+[.?!]+", e["voz"]) or [e["voz"]]
                partes = []
                for n, f in enumerate(frases):
                    audio, _ = k.create(f.strip(), voice=cfg["voz"], speed=v, lang="es-419")
                    partes.append(recortar(np.asarray(audio, dtype=np.float32)))
                    if n < len(frases) - 1:
                        partes.append(np.zeros(int(SR * pausa), dtype=np.float32))
                sf.write(ruta, np.concatenate(partes), SR, subtype="PCM_16")
            durs.append(sf.info(ruta).duration)
        return durs

    durs = generar(vel)
    total = sum(math.ceil(d * FPS) + aire for d in durs) / FPS
    print(f"velocidad {vel}: {total:.1f} s")
    if total > 120 and vel < 1.08:
        voz_s = sum(durs)
        nueva = min(1.08, round(vel * voz_s / (120 - 0.5 - len(durs) * (aire + 1) / FPS), 3))
        print(f"pasa de 120 s: vuelvo a generar a {nueva}")
        a.rehacer = True
        vel = nueva
        durs = generar(vel)
        total = sum(math.ceil(d * FPS) + aire for d in durs) / FPS
    if total > 120:
        print("AVISO: aun a 1.08 pasa de 120 s")

    escenas, inicio = [], 0
    for e, d in zip(g["escenas"], durs):
        ruta = os.path.join(carpeta, f"escena-{e['id']:02d}.wav")
        palabras = [w for p in e["piezas"] for w in p["voz"]]
        tv, casadas = tiempos_whisper(modelo, ruta, palabras, d)
        voz, subs, i = [], [], 0
        for p in e["piezas"]:
            ts = tv[i:i + len(p["voz"])]
            for w, (ini, fin) in zip(p["voz"], ts):
                voz.append({"w": w, "ini": ini, "fin": fin})
            i += len(p["voz"])
            t0, t1 = ts[0][0], ts[-1][1]
            for w, (ini, fin) in zip(p["sub"], repartir(p["sub"], t0, t1)):
                subs.append({"w": w, "ini": ini, "fin": fin})
        dur = math.ceil(d * FPS) + aire
        escenas.append({"id": e["id"], "nombre": e["nombre"], "inicio": inicio, "duracion": dur,
                        "audio": f"audio/voz/escena-{e['id']:02d}.wav", "vozSeg": round(d, 3),
                        "voz": voz, "subs": subs})
        print(f"escena {e['id']:2d}: {d:5.2f} s voz, {dur} cuadros, whisper casó {casadas}/{len(palabras)}")
        inicio += dur

    datos = {"fps": FPS, "total": inicio, "velocidad": vel, "voz": cfg["voz"], "escenas": escenas}
    json.dump(datos, open(os.path.join(RAIZ, "src/data/tiempos.json"), "w"), ensure_ascii=False, indent=1)
    print(f"TOTAL {inicio} cuadros = {inicio / FPS:.2f} s")


if __name__ == "__main__":
    main()
