"""Arma el video: cada toma dura lo que su frase, con un acercamiento lento, y la voz encima a −14 LUFS."""
import json, os, subprocess, sys
P = sys.argv[1]; FF = os.environ["FFMPEG"]
t = json.load(open(f"{P}/tiempos.json"))
fin = t[-1][0] + t[-1][1] + 0.4
partes = []
for i, (ini, dur, pausa) in enumerate(t):
    hasta = t[i + 1][0] if i + 1 < len(t) else fin
    d = hasta - ini; n = round(d * 30)
    z0, z1 = (1.0, 1.07) if i % 2 == 0 else (1.07, 1.0)   # acerca y aleja, alternado
    z = f"{z0}+({z1}-{z0})*on/{n}"
    out = f"{P}/parte{i+1}.mp4"
    subprocess.run([FF, "-y", "-loglevel", "error", "-loop", "1", "-i", f"{P}/tomas/final{i+1}-0001.png",
        "-vf", f"scale=2160:3840:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30,format=yuv420p",
        "-frames:v", str(n), "-c:v", "libx264", "-crf", "17", "-preset", "medium", out], check=True)
    partes.append(out)
open(f"{P}/lista.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{P}/lista.txt", "-i", f"{P}/voz.wav",
    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
    "-ar", "48000", "-t", f"{fin:.2f}", f"{P}/maqueta-miami.mp4"], check=True)
print("listo", round(fin, 2), "s")
