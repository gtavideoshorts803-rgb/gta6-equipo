#!/usr/bin/env python3
"""Edita un clip crudo de GTA 6 para redes (formato vertical).

Pasos, en este orden:
  1. Tramos sin acción de más de 3 segundos: van al doble de velocidad. No se corta nada.
  2. Corrección de color suave (contraste, saturación y nitidez).
  3. Vertical 1080x1920, recortado al centro.
  4. Narración de IA encima; el audio del juego baja mientras habla.
  5. Subtítulos en un archivo .srt aparte (nunca quemados en la imagen).

Prohibido (pedido del equipo, 11 de diciembre de 2026): nada del estilo "Misión HULK" ni "del tigre":
sin stickers, textos de grito, bip, subtítulos quemados, música ni cortes de pausas.

Uso:
  python3 editar.py --crudo c.mp4 --voz voz.mp3 --palabras palabras.json --salida editado.mp4
  (palabras.json: lista de {"text", "start", "end"} que da ElevenLabs con la narración)
"""
import argparse
import json
import subprocess
import sys

QUIETO_MIN = 3.0      # segundos sin acción para acelerar
UMBRAL = 0.005        # puntaje de cambio de escena por segundo, por debajo es "sin acción"
VELOCIDAD = 2.0       # tramos sin acción
COLOR = "eq=contrast=1.06:saturation=1.12:gamma=0.98,unsharp=5:5:0.4"
VERTICAL = "crop=ih*9/16:ih,scale=1080:1920:flags=lanczos,setsar=1"


def correr(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Falló: {' '.join(cmd[:4])}…\n{r.stderr[-2000:]}")
    return r


def duracion(ruta):
    r = correr(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta])
    return float(r.stdout.strip())


def movimiento_por_segundo(ruta):
    """Promedio del cambio entre cuadros, segundo por segundo (muestreo a 10 cuadros por segundo)."""
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", ruta, "-vf",
         "fps=10,select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file=-",
         "-f", "null", "-"], capture_output=True, text=True)
    sumas, cuentas, t = {}, {}, 0.0
    for linea in r.stdout.splitlines():
        if "pts_time:" in linea:
            t = float(linea.split("pts_time:")[1].split()[0])
        elif "scene_score=" in linea:
            s = int(t)
            sumas[s] = sumas.get(s, 0.0) + float(linea.split("=")[1])
            cuentas[s] = cuentas.get(s, 0) + 1
    return [sumas[s] / cuentas[s] for s in sorted(sumas)]


def tramos(ruta):
    """Lista de (inicio, fin, velocidad) que cubre todo el clip."""
    total = duracion(ruta)
    mov = movimiento_por_segundo(ruta)
    quietos, ini = [], None
    for s, m in enumerate(mov + [1.0]):
        if m < UMBRAL and ini is None:
            ini = s
        elif m >= UMBRAL and ini is not None:
            if s - ini >= QUIETO_MIN:
                quietos.append((ini, min(s, total)))
            ini = None
    out, pos = [], 0.0
    for a, b in quietos:
        if a > pos:
            out.append((pos, a, 1.0))
        out.append((a, b, VELOCIDAD))
        pos = b
    if pos < total:
        out.append((pos, total, 1.0))
    return out


def srt(palabras, ruta, max_letras=38):
    def ts(x):
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02}:{int(m):02}:{int(s):02},{int(round((s % 1) * 1000)):03}"
    lineas, actual = [], []
    for p in palabras:
        if p.get("type", "word") != "word":
            continue
        actual.append(p)
        texto = " ".join(x["text"] for x in actual)
        if len(texto) >= max_letras or p["text"][-1:] in ".?!":
            lineas.append(actual)
            actual = []
    if actual:
        lineas.append(actual)
    with open(ruta, "w", encoding="utf-8") as f:
        for i, l in enumerate(lineas, 1):
            f.write(f"{i}\n{ts(l[0]['start'])} --> {ts(l[-1]['end'])}\n{' '.join(x['text'] for x in l)}\n\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--crudo", required=True)
    ap.add_argument("--voz", required=True)
    ap.add_argument("--palabras", required=True)
    ap.add_argument("--salida", required=True)
    a = ap.parse_args()

    partes = tramos(a.crudo)
    filtros, etiquetas = [], []
    for i, (ini, fin, vel) in enumerate(partes):
        filtros.append(f"[0:v]trim={ini}:{fin},setpts=(PTS-STARTPTS)/{vel}[v{i}]")
        filtros.append(f"[0:a]atrim={ini}:{fin},asetpts=PTS-STARTPTS,atempo={vel}[a{i}]")
        etiquetas.append(f"[v{i}][a{i}]")
    filtros.append(f"{''.join(etiquetas)}concat=n={len(partes)}:v=1:a=1[vc][ac]")
    filtros.append(f"[vc]{COLOR},{VERTICAL},fps=30[vf]")
    # Audio del juego al 35% y bajando más mientras habla la narración.
    filtros.append("[ac]volume=0.35[juego]")
    filtros.append("[1:a]aresample=48000,volume=1.6,asplit=2[voz][llave]")
    filtros.append("[juego][llave]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[juegob]")
    filtros.append("[juegob][voz]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[af]")

    correr(["ffmpeg", "-v", "error", "-y", "-i", a.crudo, "-i", a.voz,
            "-filter_complex", ";".join(filtros), "-map", "[vf]", "-map", "[af]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", a.salida])

    with open(a.palabras, encoding="utf-8") as f:
        srt(json.load(f), a.salida.rsplit(".", 1)[0] + ".srt")

    print(json.dumps({"tramos": partes, "duracion_final": round(duracion(a.salida), 2)}))


if __name__ == "__main__":
    main()
