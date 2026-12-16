"""Música original y efectos, sintetizados aquí (sin muestras de nadie), y la mezcla final.

Uso: python audio.py <carpeta de trabajo> [--gancho-b]
Lee voz.wav y tiempos.json. Deja musica.wav, efectos.wav y mezcla.wav (o mezcla_b.wav):
voz + música (que baja cuando habla la voz) + efectos, a −14 LUFS y pico ≤ −1 dBTP.
Música: arranca con golpe, baja en B4, crece en B5, se corta en B7 y explota en B8.
Los efectos van en las acciones (impacto, billetes, grúas, contador, viento, subgrave);
en los cortes entre tomas no se pone ningún sonido.
"""
import sys, os, json, re, subprocess
import numpy as np, soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "../../../editar-clips/herramientas"))
from comun import normal  # noqa: E402

P = sys.argv[1]
B = "--gancho-b" in sys.argv
SR = 48000
TI = json.load(open(f"{P}/tiempos.json"))
FR = TI["frases"]
voz, sr0 = sf.read(f"{P}/voz.wav", dtype="float32")
if voz.ndim > 1:
    voz = voz.mean(1)
voz = np.interp(np.arange(int(len(voz) * SR / sr0)) / SR, np.arange(len(voz)) / sr0, voz).astype(np.float32)
FIN = FR[-1]["fin"] + 0.5
N = int(FIN * SR)
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
rng = np.random.default_rng(7)


def frase(sub):
    return next(f for f in FR if f["texto"].startswith(sub))


def T(sub, palabra=None, fin=False):
    f = frase(sub)
    if palabra is None:
        return f["fin"] if fin else f["ini"]
    p = next(p for p in f["palabras"] if normal(p["w"]).startswith(normal(palabra)))
    return p["fin"] if fin else p["ini"]


def bloque(b):
    fs = [f for f in FR if f["bloque"] == b]
    return fs[0]["ini"], fs[-1]["fin"]


def pon(dst, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(dst) or i + len(x) <= 0:
        return
    a, b = max(i, 0), min(i + len(x), len(dst))
    dst[a:b] += x[a - i:b - i] * g


def env(n, ataque=0.005, caida=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-t / caida)


def lp(x, corte):
    """Pasa-bajos de un polo."""
    a = np.exp(-2 * np.pi * corte / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y


def lp_rapido(x, corte):
    # pasa-bajos por FFT (para señales largas)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / corte) ** 4), len(x)).astype(np.float32)


def hp_rapido(x, corte):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (1 / (1 + (corte / np.maximum(f, 1)) ** 4)), len(x)).astype(np.float32)


# ---------------- instrumentos ----------------
def bombo(dur=0.45, f0=120, f1=42):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .16)).astype(np.float32)


def caja(dur=0.25):
    n = int(dur * SR)
    r = hp_rapido(rng.standard_normal(n).astype(np.float32), 1800) * env(n, .001, .07)
    t = np.arange(n) / SR
    return (r * 0.6 + np.sin(2 * np.pi * 190 * t) * env(n, .001, .05) * 0.5).astype(np.float32)


def plato(dur=0.08):
    n = int(dur * SR)
    return (hp_rapido(rng.standard_normal(n).astype(np.float32), 7000) * env(n, .001, .025)).astype(np.float32)


def nota(f, dur, forma="saw", caida=None, corte=None, det=0.0):
    n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    for d in ((0.0,) if not det else (-det, det)):
        ph = 2 * np.pi * f * (1 + d) * t
        if forma == "saw":
            out += (2 * ((f * (1 + d) * t) % 1) - 1)
        elif forma == "sq":
            out += np.sign(np.sin(ph))
        else:
            out += np.sin(ph)
    out /= (2 if det else 1)
    e = np.minimum(1, t / 0.01) * (np.exp(-t / caida) if caida else np.minimum(1, (dur - t) / 0.05).clip(0, 1))
    out *= e
    if corte:
        out = lp_rapido(out, corte)
    return out.astype(np.float32)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------- música ----------------
BPM = 100.0
BEAT = 60 / BPM
musica = np.zeros(N, np.float32)
# progresión original en Re menor: Dm - Bb - F - C (8 compases que se repiten)
ACORDES = [(50, 53, 57), (46, 50, 53), (53, 57, 60), (48, 52, 55)]
b1, b2, b3, b4, b5, b6, b7, b8, b9, b10 = (bloque(f"B{i}") for i in range(1, 11))


def nivel(t):
    """Qué tan llena va la música en cada momento (0 nada, 1 completa)."""
    if t < b4[0]:
        return 0.75
    if t < b5[0]:
        return 0.25          # B4: solo el colchón grave, tensión
    if t < b6[0]:
        return 0.35 + 0.65 * (t - b5[0]) / (b6[0] - b5[0])   # B5: crece
    if t < b7[0]:
        return 0.7
    if t < b8[0]:
        return 0.0           # B7: se corta
    if t < b9[0]:
        return 1.0           # B8: explota
    if t < b10[0]:
        return 0.7
    return 0.45


compas = 4 * BEAT
t = 0.0; k = 0
while t < FIN:
    lv = nivel(t + 0.01)
    if lv > 0:
        ac = ACORDES[k % 4]
        # colchón (pad)
        for m in ac:
            pon(musica, nota(hz(m + 12), compas, "saw", corte=1400 + 2600 * lv, det=0.006), t, 0.05)
        # bajo en corcheas
        if lv >= 0.3:
            for j in range(8):
                pon(musica, nota(hz(ac[0] - 12), BEAT / 2 * 0.9, "sq", caida=0.18, corte=500), t + j * BEAT / 2, 0.12 * min(1, lv * 1.3))
        # batería
        if lv >= 0.5:
            for j in range(4):
                pon(musica, bombo(), t + j * BEAT, 0.55)
                if j % 2 == 1:
                    pon(musica, caja(), t + j * BEAT, 0.22 * lv)
            for j in range(8 if lv < 0.9 else 16):
                pon(musica, plato(), t + j * (BEAT / 2 if lv < 0.9 else BEAT / 4), 0.10 * lv)
        elif lv > 0.2:
            pon(musica, bombo(0.6, 80, 38), t, 0.4)   # pulso grave
        # arpegio brillante cuando crece y explota
        if lv >= 0.6:
            for j in range(8):
                pon(musica, nota(hz(ac[j % 3] + 24 + (12 if j >= 4 else 0)), BEAT / 2, "sq", caida=0.12, corte=5000),
                    t + j * BEAT / 2, 0.035 * lv)
    t += compas; k += 1
# golpe de arranque y explosión de B8
for t0, g in ((0.0, 1.0), (b8[0], 1.3)):
    pon(musica, bombo(1.2, 160, 30), t0, 0.9 * g)
    n = int(1.8 * SR)
    pon(musica, lp_rapido(rng.standard_normal(n).astype(np.float32), 900) * env(n, .002, .5), t0, 0.35 * g)
    for m in ACORDES[0]:
        pon(musica, nota(hz(m), 2.0, "saw", caida=0.9, corte=3000, det=0.01), t0, 0.08 * g)
# subida (riser) al final de B5
n = int((b6[0] - b5[0] - 6) * SR)
if n > 0:
    r = hp_rapido(rng.standard_normal(n).astype(np.float32), 2500) * np.linspace(0, 1, n) ** 2
    pon(musica, r, b5[0] + 6, 0.12)
# silencio de B7: la música se corta en seco
musica[int(b7[0] * SR):int(b8[0] * SR)] = 0
# B4: «apilarla» y la caída del billete en silencio total
t_api = T("apilarla")
musica[int(t_api * SR):int(b5[0] * SR)] = 0
# final suave para que el loop no salte
fade = int(1.2 * SR); musica[-fade:] *= np.linspace(1, 0.35, fade)

# ---------------- efectos (solo acciones, nunca en los cortes) ----------------
fx = np.zeros(N, np.float32)


def impacto(t0, g=1.0, grave=1.0):
    pon(fx, bombo(1.6, 90, 26) * grave, t0, 0.9 * g)
    n = int(1.2 * SR)
    pon(fx, lp_rapido(rng.standard_normal(n).astype(np.float32), 600) * env(n, .003, .35), t0, 0.6 * g)
    n = int(2.5 * SR)
    pon(fx, lp_rapido(rng.standard_normal(n).astype(np.float32), 300) * env(n, .2, 1.0), t0 + 0.05, 0.18 * g)   # escombro


def billetes(t0, dur, g=1.0, dens=40):
    n = int(dur * SR); x = np.zeros(n, np.float32)
    for _ in range(int(dens * dur)):
        m = int(rng.uniform(0.02, 0.07) * SR); i = int(rng.uniform(0, max(1, n - m)))
        x[i:i + m] += hp_rapido(rng.standard_normal(m).astype(np.float32), 3500) * env(m, .002, .02) * rng.uniform(.3, 1)
    pon(fx, x, t0, 0.22 * g)


def viento(t0, dur, g=1.0):
    n = int(dur * SR)
    x = lp_rapido(rng.standard_normal(n).astype(np.float32), 500)
    mod = 0.6 + 0.4 * np.sin(np.linspace(0, 6, n))
    e = np.minimum(1, np.linspace(0, dur, n) / 1.0) * np.minimum(1, (dur - np.linspace(0, dur, n)) / 1.0)
    pon(fx, x * mod * e, t0, 0.28 * g)


def grua(t0):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in ((523, 6), (1187, 9), (1721, 12), (2390, 15)))
    pon(fx, (x * 0.25).astype(np.float32), t0, 0.12)


def contador(t0, t1, g=1.0):
    t = t0; paso = 0.11
    while t < t1:
        n = int(0.012 * SR)
        pon(fx, (np.sin(2 * np.pi * 2400 * np.arange(n) / SR) * env(n, .0005, .004)).astype(np.float32), t, 0.12 * g)
        t += paso; paso = max(0.035, paso * 0.93)
    n = int(0.25 * SR)
    pon(fx, nota(1568, 0.25, "sin", caida=0.12), t1, 0.15 * g)   # «ding» al llegar


def subgrave(t0, dur=2.5, g=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    pon(fx, (np.sin(2 * np.pi * (45 - 15 * tt / dur) * tt) * env(n, .01, dur / 2)).astype(np.float32), t0, 0.7 * g)


def caida_billete(t0):
    n = int(1.4 * SR)
    pon(fx, hp_rapido(rng.standard_normal(n).astype(np.float32), 4000) * env(n, .3, .4) * 0.4, t0, 0.15)


if B:
    billetes(T("y rebasó"), 2.4, 0.8)
    viento(0, b1[1], 0.8)
else:
    t_imp = T("construyes")
    pon(fx, hp_rapido(rng.standard_normal(int(2.6 * SR)).astype(np.float32), 1500) * np.linspace(0, 1, int(2.6 * SR)) ** 3, 0, 0.0)
    viento(0, t_imp + 0.2, 0.8)                 # el control cae
    impacto(t_imp - 0.02, 1.0)
    billetes(T("Y te sobra"), b2[0] - T("Y te sobra") + 0.5, 1.0, 60)
viento(b2[0], b2[1] - b2[0], 0.9)
for t0 in (b2[0] + 0.3, T("Ochocientos") + 0.5, T("Ciento") + 0.4):
    grua(t0)
contador(b2[0] + 0.3, T("Ochocientos", fin=True))
contador(T("Ciento"), T("Ciento", fin=True))
contador(T("Unos mil"), T("Unos mil", fin=True))
impacto(T("No tiene cemento") + 0.15, 0.35, 0.5)
impacto(T("No tiene acero") + 0.15, 0.35, 0.5)
caida_billete(T("apilarla"))
viento(b5[0], b5[1] - b5[0], 1.2)
billetes(b5[0], 2.5, 0.8)
impacto(T("Espera a ver", "diecinueve") - 0.05, 0.6, 0.6)    # cae el calendario
impacto(b8[0] + 0.03, 1.1); subgrave(b8[0], 3.0, 1.0)        # el suelo se abre
contador(T("En su primer", "vendió"), T("En su primer", fin=True), 1.2)
viento(T("Vuelve a apilar"), 5.5, 1.0)

# ---------------- mezcla ----------------
# la música baja cuando habla la voz (duck de unos 9 dB)
e = np.abs(voz)
w = int(0.12 * SR)
e = np.convolve(e, np.ones(w) / w, "same")
habla = (e > 0.01).astype(np.float32)
w2 = int(0.25 * SR)
habla = np.convolve(habla, np.ones(w2) / w2, "same")
duck = 1 - 0.65 * np.clip(habla * 1.5, 0, 1)
mix = voz * 1.0 + musica * 0.55 * duck + fx * 0.8
sf.write(f"{P}/musica.wav", musica, SR); sf.write(f"{P}/efectos.wav", fx, SR)
crudo = f"{P}/mezcla_cruda.wav"
sf.write(crudo, (mix / max(1e-6, np.abs(mix).max()) * 0.7).astype(np.float32), SR)
# sonoridad: compresor y limitador, luego ganancia fija a −14 LUFS y techo de −1.2 dBTP
pre = f"{P}/mezcla_pre.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", crudo, "-af",
                "acompressor=threshold=-20dB:ratio=3:attack=5:release=150:makeup=5,"
                "alimiter=limit=0.22:attack=1:release=80:level=false", "-ar", "48000", pre], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1.2:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True)
m = json.loads(r.stderr[r.stderr.rindex("{"):])
gan = -14.0 - float(m["input_i"])
salida = f"{P}/mezcla_b.wav" if B else f"{P}/mezcla.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pre, "-af",
                f"volume={gan:.2f}dB,alimiter=limit=0.87:attack=1:release=50:level=false", "-ar", "48000", salida], check=True)
print("listo", salida, round(FIN, 2), "s", "ganancia", round(gan, 2))
