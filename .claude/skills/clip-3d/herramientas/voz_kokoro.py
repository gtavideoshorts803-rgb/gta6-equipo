"""Voz con Kokoro en una sola toma. Corre con el Python de la voz: $VOZPY voz_kokoro.py <proyecto> <carpeta de modelos ($KOKORO)>
Lee lineas.py del proyecto (lista de (voz, texto)) y deja voz-kokoro.wav. Después: $PY $KIT/instalar/voz_propia.py <proyecto> <proyecto>/voz-kokoro.wav"""
import sys, numpy as np, soundfile as sf
sys.path.insert(0, sys.argv[1]); from lineas import L
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[2] + "/kokoro-v1.0.onnx", sys.argv[2] + "/voices-v1.0.bin")
# Cómo se le dice a Kokoro cada palabra difícil (el texto del guion no cambia).
REP = {"Jason": "Yéison", "IShowSpeed": "Ai Shou Spid", "GTA 6": "G T A seis", "GTA": "G T A", "TikTok": "Tic Toc", "Reels": "Rils", "streamer": "strímer"}
out = []; sr = 24000
for i, (v, t) in enumerate(L):
    for a_, b_ in REP.items(): t = t.replace(a_, b_)
    a, sr = k.create(t, voice=v, speed=1.12 if v == "em_alex" else 1.1, lang="es")
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(nz[0] - 1200, 0):nz[-1] + 2400]   # 50 ms antes: no se come la primera consonante
    out.append(a); out.append(np.zeros(int(sr * (.3 if i < len(L) - 1 else 0)), dtype=a.dtype))
    print(i, v, round(len(a) / sr, 2))
y = np.concatenate(out); sf.write(sys.argv[1] + "/voz-kokoro.wav", y, sr); print("total", round(len(y) / sr, 2))
