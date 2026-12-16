"""Voz con Kokoro (em_alex) en una sola toma, y el tiempo real de cada palabra (faster-whisper).
Uso: python voz.py <carpeta de trabajo> [--gancho-b]
Deja voz.wav (24 kHz) y tiempos.json: frases con bloque, inicio, fin y palabras."""
import sys, os, re, json, difflib
import numpy as np, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "../../../editar-clips/herramientas"))
from comun import BASE, normal, silabas
from lineas import L, GANCHO_B, PRONUNCIA

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
frases = (GANCHO_B + [f for f in L if f[0] != "B1"]) if "--gancho-b" in sys.argv else L

def tts(t):
    if re.match(r"(A|Así|En) ", t): t = "… " + t   # si no, Kokoro se come la primera palabra
    for k in sorted(PRONUNCIA, key=len, reverse=True):
        t = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", PRONUNCIA[k], t)
    return t

from kokoro_onnx import Kokoro
k = Kokoro(f"{BASE}/modelos/kokoro-v1.0.onnx", f"{BASE}/modelos/voices-v1.0.bin")
partes, tiempos, t, sr = [], [], 0.0, 24000
for i, (b, txt, pausa) in enumerate(frases):
    tenso = b == "B4"
    a, sr = k.create(tts(txt), voice="em_alex", speed=0.97 if tenso else 1.1, lang="es")
    a = np.asarray(a, np.float32)
    nz = np.where(np.abs(a) > 0.004)[0]
    a = a[max(nz[0] - int(sr * .1), 0): nz[-1] + int(sr * .08)]
    if tenso: a *= 0.62          # más bajo: tensión
    d = len(a) / sr
    ws = [w for w in txt.split() if normal(w)]
    pes = np.array([silabas(w) + .35 for w in ws]); bo = np.concatenate([[0], np.cumsum(pes)]) / pes.sum() * d
    tiempos.append({"bloque": b, "texto": txt, "ini": round(t, 3), "fin": round(t + d, 3),
                    "palabras": [{"w": w, "ini": round(t + bo[j], 3), "fin": round(t + bo[j+1], 3)} for j, w in enumerate(ws)]})
    partes += [a, np.zeros(int(sr * pausa), np.float32)]; t += d + pausa
    print(f"{b:4s} {d:5.2f}s {txt}")
y = np.concatenate(partes); sf.write(f"{OUT}/voz.wav", y, sr)

from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(f"{OUT}/voz.wav", language="es", word_timestamps=True, beam_size=5,
                       initial_prompt=" ".join(tts(f[1]) for f in frases)[:800])
oidas = [(normal(w.word), w.start, w.end) for s in segs for w in (s.words or []) if normal(w.word)]
nuestras = [(fi, wi, normal(tts(p["w"]).lstrip("… ").split()[0])) for fi, fr in enumerate(tiempos) for wi, p in enumerate(fr["palabras"])]
sm = difflib.SequenceMatcher(a=[n for *_, n in nuestras], b=[o[0] for o in oidas], autojunk=False)
casadas = 0
for bl in sm.get_matching_blocks():
    for j in range(bl.size):
        fi, wi, _ = nuestras[bl.a + j]; _, i0, i1 = oidas[bl.b + j]; fr = tiempos[fi]
        if fr["ini"] - .3 <= i0 <= fr["fin"] + .3:
            fr["palabras"][wi].update(ini=round(i0, 3), fin=round(i1, 3), oida=True); casadas += 1
faltan = [p["w"] for fr in tiempos for p in fr["palabras"] if not p.get("oida")]
for fr in tiempos:   # orden dentro de la frase
    prev = fr["ini"]
    for p in fr["palabras"]:
        p["ini"] = round(max(p["ini"], prev), 3); p["fin"] = round(max(p["fin"], p["ini"] + .05), 3); prev = p["ini"]
json.dump({"dur": round(len(y) / sr, 3), "frases": tiempos}, open(f"{OUT}/tiempos.json", "w"), ensure_ascii=False, indent=1)
print(f"total {len(y)/sr:.2f}s · whisper casó {casadas}/{len(nuestras)} · no oídas: {faltan}")
