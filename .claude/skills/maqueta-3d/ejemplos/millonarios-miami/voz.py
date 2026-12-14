import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, sys.argv[1]); from lineas import L
from kokoro_onnx import Kokoro
k = Kokoro(sys.argv[2]+"/kokoro-v1.0.onnx", sys.argv[2]+"/voices-v1.0.bin")
out=[]; tiempos=[]; t=0.0; sr=24000
for i,(v,txt) in enumerate(L):
    a, sr = k.create(txt, voice=v, speed=1.08, lang="es")
    nz=np.where(np.abs(a)>0.004)[0]; a=a[max(nz[0]-2400,0):nz[-1]+2400]
    pausa = .45 if i < len(L)-1 else 0
    tiempos.append([round(t,3), round(len(a)/sr,3), pausa]); t += len(a)/sr + pausa
    out += [a, np.zeros(int(sr*pausa), dtype=a.dtype)]
sf.write(sys.argv[1]+"/voz.wav", np.concatenate(out), sr)
json.dump(tiempos, open(sys.argv[1]+"/tiempos.json","w")); print(tiempos, "total", round(t,2))
