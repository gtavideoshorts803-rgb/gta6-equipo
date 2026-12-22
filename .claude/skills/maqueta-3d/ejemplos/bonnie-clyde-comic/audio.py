"""Música original (western de cómic) y efectos, sintetizados aquí, y la mezcla a −14 LUFS.
Uso: python audio.py <carpeta de trabajo>. Lee voz.wav y tiempos.json; deja mezcla.wav.
Campana de box en cada round, «clac» de la cajuela, chimenea, caja registradora y los disparos de 1934.
En los cortes entre tomas no va ningún sonido.
"""
import sys, os, json, re, subprocess
import numpy as np, soundfile as sf

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "../../../editar-clips/herramientas"))
from comun import normal  # noqa: E402

P = sys.argv[1]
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



# ---------------- música: western de cómic, original (La menor, 112 BPM) ----------------
BPM = 112.0
BEAT = 60 / BPM
musica = np.zeros(N, np.float32)
ACORDES = [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 56, 59)]   # Am - F - G - E
MELO = [76, None, 74, 72, 71, None, 69, None, 72, None, 71, 69, 68, None, 64, None]


def bloque(b):
    fs = [f for f in FR if f["bloque"] == b]
    return fs[0]["ini"], fs[-1]["fin"]


B4, B5 = bloque("B4"), bloque("B5")
R1, R2, R3, B6 = bloque("R1"), bloque("R2"), bloque("R3"), bloque("B6")


def nivel(t):
    if t < B4[0]:
        return 0.7
    if t < B5[0]:
        return 0.35          # llamado a seguir: solo bajo
    if t < R1[0]:
        return 0.8
    if t < R3[0]:
        return 1.0           # los rounds
    if t < B6[0]:
        return 0.4           # el final: más quieto
    return 0.75


compas = 4 * BEAT
t = 0.0; k = 0
while t < FIN:
    lv = nivel(t + 0.01)
    ac = ACORDES[k % 4]
    for j in range(8):   # bajo de galope
        if j in (0, 3, 4, 7):
            pon(musica, nota(hz(ac[0] - 24), BEAT / 2 * .9, "sq", caida=0.14, corte=420), t + j * BEAT / 2, 0.16)
    for m in ac:         # acordes rasgueados (cuerda pulsada)
        for j in (1, 5):
            pon(musica, nota(hz(m), BEAT * .5, "saw", caida=0.09, corte=2200), t + j * BEAT / 2 + 0.008 * (m % 3), 0.03 * lv)
    if lv >= 0.6:
        for j in range(4):
            pon(musica, bombo(0.3, 110, 50), t + j * BEAT, 0.35)
            if j % 2:
                pon(musica, caja(), t + j * BEAT, 0.16 * lv)
        for j in range(8):
            pon(musica, plato(), t + j * BEAT / 2, 0.05 * lv)
    if lv >= 0.75 and k % 2 == 0:   # silbido de melodía (seno con vibrato)
        for j, m in enumerate(MELO):
            if m:
                n = int(BEAT / 2 * SR * 1.6); tt = np.arange(n) / SR
                x = np.sin(2 * np.pi * hz(m - 12) * tt + 0.4 * np.sin(2 * np.pi * 5.5 * tt)) * env(n, .03, .25)
                pon(musica, x.astype(np.float32), t + j * BEAT / 2, 0.05)
    t += compas; k += 1
fade = int(1.0 * SR); musica[-fade:] *= np.linspace(1, 0.4, fade)

# ---------------- efectos (en las acciones; nunca en los cortes) ----------------
fx = np.zeros(N, np.float32)


def golpe(t0, g=1.0):
    n = int(0.6 * SR)
    pon(fx, bombo(0.6, 150, 40), t0, 0.8 * g)
    pon(fx, lp_rapido(rng.standard_normal(n).astype(np.float32), 1200) * env(n, .001, .12), t0, 0.35 * g)


def campana(t0, g=1.0):
    """Campana de box: ¡din, din!"""
    for d in (0.0, 0.32):
        n = int(1.6 * SR); tt = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((1180, 1), (2950, .5), (4700, .25))) * env(n, .001, .45)
        pon(fx, x.astype(np.float32), t0 + d, 0.18 * g)


def clac(t0, g=1.0):
    for d, f in ((0, 2500), (0.07, 1600)):
        n = int(0.08 * SR)
        pon(fx, hp_rapido(rng.standard_normal(n).astype(np.float32), f) * env(n, .0005, .015), t0 + d, 0.6 * g)
    pon(fx, bombo(0.2, 180, 90), t0 + 0.07, 0.3 * g)


def crac(t0, g=1.0):
    for k_ in range(6):
        n = int(0.05 * SR)
        pon(fx, hp_rapido(rng.standard_normal(n).astype(np.float32), 1200) * env(n, .0005, .02), t0 + k_ * 0.035 + rng.uniform(0, .02), 0.5 * g)
    n = int(0.9 * SR)   # ceniza que cae
    pon(fx, hp_rapido(rng.standard_normal(n).astype(np.float32), 3500) * env(n, .2, .3), t0 + 0.1, 0.08 * g)


def metal(t0, g=1.0):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((1830, 1), (3410, .6), (5100, .3))) * env(n, .0005, .12)
    pon(fx, x.astype(np.float32), t0, 0.12 * g)


def caja_reg(t0, g=1.0):
    """Caja registradora (¡chin!)."""
    clac(t0, 0.5)
    n = int(1.2 * SR); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((2093, 1), (3136, .6), (4186, .3))) * env(n, .001, .35)
    pon(fx, x.astype(np.float32), t0 + 0.12, 0.14 * g)


def disparo(t0, g=1.0):
    n = int(0.5 * SR)
    r = rng.standard_normal(n).astype(np.float32)
    pon(fx, (lp_rapido(r, 2500) * env(n, .0005, .07) + bombo(0.5, 90, 35)[:n] * 0.6), t0, 0.55 * g)


def sello(t0, g=1.0):
    pon(fx, bombo(0.25, 120, 60), t0, 0.5 * g)
    n = int(0.1 * SR)
    pon(fx, lp_rapido(rng.standard_normal(n).astype(np.float32), 900) * env(n, .001, .03), t0, 0.4 * g)


def pop(t0, g=1.0):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    pon(fx, (np.sin(2 * np.pi * (500 + 900 * tt / tt[-1]) * tt) * env(n, .001, .04)).astype(np.float32), t0, 0.12 * g)


golpe(0.0, 1.0)                                         # arranque
pop(T("Bonnie y Clyde están", "Bonnie")); pop(T("y se pueden", "Jason"))
golpe(T("y se pueden", "enfrentar"), 0.7)               # aparece el «VS»
sello(T("Fueron", "ladrones"))
pop(T("Lleva a Jason", "noroeste"))
clac(T("Abre la cajuela"))
crac(T("Revisa la chimenea", "cae")); metal(T("Revisa la chimenea", "cae") + 0.55)
caja_reg(T("Lleva el carro", "paga"))
pop(T("Antes del duelo", "sígueme"), 1.4)
golpe(T("¡Frente a frente!"), 0.9)
for sub in ("Primer round", "Segundo round", "Tercer round"):
    campana(T(sub))
pop(T("Bonnie y Clyde asaltaban", "bancos")); pop(T("Bonnie y Clyde asaltaban", "gasolineras"))
pop(T("En el juego, Martha", "apuntándole"))
t_emb = T("En mil novecientos", "emboscó")
for k_ in range(9):
    disparo(t_emb + 0.45 + k_ * rng.uniform(0.09, 0.16) * (1 + k_ * 0.03), 0.6 + 0.4 * rng.uniform())
golpe(T("¿Quién gana"), 0.6)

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
salida = f"{P}/mezcla.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", pre, "-af",
                f"volume={gan:.2f}dB,alimiter=limit=0.87:attack=1:release=50:level=false", "-ar", "48000", salida], check=True)
print("listo", salida, round(FIN, 2), "s", "ganancia", round(gan, 2))
